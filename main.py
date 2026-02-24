import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
from database import JobDatabase
from matcher import JobMatcher
from scraper import JobScraper
from applicator import JobApplicator
from email_notifier import EmailNotifier
from embedder import JobEmbedder
from vector_store import VectorStore
import time

def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

def main():
    print("AI Job Application Agent Starting...\n")
    
    # Load configuration
    config = load_config()
    profile = config['profile']
    auto_apply_config = config.get('auto_apply', {})
    email_config = config.get('email_notifications', {})
    
    # Initialize components
    db = JobDatabase()
    matcher = JobMatcher(config['groq_api_key'])
    embedder = JobEmbedder()  # RAG: Initialize embedding model
    vector_store = VectorStore()  # RAG: Initialize ChromaDB
    scraper = JobScraper(
        linkedin_email=config.get('linkedin_credentials', {}).get('email'),
        linkedin_password=config.get('linkedin_credentials', {}).get('password')
    )
    
    # Initialize applicator if auto-apply enabled
    applicator = None
    if auto_apply_config.get('enabled', False):
        linkedin_creds = config.get('linkedin_credentials', {})
        applicator = JobApplicator(
            scraper.driver,
            linkedin_creds.get('email'),
            linkedin_creds.get('password')
        )
    
    # Initialize email notifier
    email_notifier = None
    if email_config.get('enabled', False):
        email_notifier = EmailNotifier(
            email_config['smtp_server'],
            email_config['smtp_port'],
            email_config['sender_email'],
            email_config['sender_password']
        )
    
    print("Current Stats:")
    stats = db.get_stats()
    print(f"   Applied: {stats['applied']} | Pending: {stats['pending']}\n")
    
    # Step 1: Scrape jobs with location priority
    print("Scraping jobs from LinkedIn, Indeed, and Naukri...")
    all_jobs = []
    
    # Location priority: Chennai > Coimbatore > Bengaluru > Hyderabad
    location_limits = {
        "Chennai": 10,     # LinkedIn:10, Naukri:9, Indeed:5 = 24 total
        "Coimbatore": 6,   # LinkedIn:6, Naukri:5, Indeed:3 = 14 total
        "Bengaluru": 6,    # LinkedIn:6, Naukri:5, Indeed:3 = 14 total
        "Hyderabad": 4     # LinkedIn:4, Naukri:3, Indeed:2 = 9 total
    }
    
    for role in profile['preferred_roles']:
        for location in profile['preferred_locations']:
            max_jobs = location_limits.get(location, 5)
            print(f"   Searching: {role} in {location} (LinkedIn:{max_jobs}, Naukri:{max_jobs-1}, Indeed:{max_jobs//2})")
            
            # LinkedIn (highest priority)
            linkedin_jobs = scraper.scrape_linkedin(role, location, max_jobs=max_jobs)
            all_jobs.extend(linkedin_jobs)
            print(f"      LinkedIn: {len(linkedin_jobs)} jobs")
            time.sleep(2)
            
            # Naukri (one less than LinkedIn)
            naukri_jobs = scraper.scrape_naukri(role, location, max_jobs=max_jobs-1)
            all_jobs.extend(naukri_jobs)
            print(f"      Naukri: {len(naukri_jobs)} jobs")
            time.sleep(2)
            
            # Indeed (lowest priority)
            indeed_jobs = scraper.scrape_indeed(role, location, max_jobs=max_jobs//2)
            all_jobs.extend(indeed_jobs)
            print(f"      Indeed: {len(indeed_jobs)} jobs")
            time.sleep(2)
    
    print(f"\nFound {len(all_jobs)} jobs total\n")
    
    # Step 2: RAG Pipeline - Embed jobs and store in vector database
    print("=== RAG PIPELINE: Embedding & Vector Search ===")
    print("Converting jobs to vector embeddings...")
    
    if len(all_jobs) > 0:
        # Batch embed all jobs (faster than one-by-one)
        embeddings = embedder.embed_batch(all_jobs)
        print(f"Generated {len(embeddings)} embeddings (384 dimensions each)")
        
        # Store in ChromaDB
        vector_store.add_jobs(all_jobs, embeddings)
        
        # Embed user profile for semantic search
        print("\nEmbedding user profile for semantic search...")
        profile_embedding = embedder.embed_profile(profile)
        
        # Semantic search: Find top 20 most similar jobs
        print(f"Performing vector similarity search (cosine similarity)...")
        top_k = config.get('rag_top_k', 20)  # Retrieve top 20 for LLM scoring
        similar_jobs = vector_store.search_similar_jobs(profile_embedding, top_k=top_k)
        
        print(f"\nRAG Retrieved {len(similar_jobs)} most relevant jobs:")
        for i, job in enumerate(similar_jobs[:5], 1):
            print(f"   {i}. {job['title']} at {job['company']} (similarity: {job['similarity_score']:.3f})")
        
        print(f"\n=== Token Optimization: Scoring only {len(similar_jobs)} jobs instead of {len(all_jobs)} ===")
        print(f"Token savings: ~{((len(all_jobs) - len(similar_jobs)) / len(all_jobs) * 100):.0f}%\n")
    else:
        print("No jobs found to embed\n")
        similar_jobs = []
    
    # Step 3: LLM Scoring - Score only RAG-retrieved jobs
    print("Analyzing top RAG candidates with LLM...")
    matched_jobs = []
    
    for job in similar_jobs:
        print(f"   Analyzing: {job['title']} at {job['company']} [{job['source']}]")
        score, reason = matcher.match_job(job['description'], profile)
        
        if score >= config['match_threshold']:
            job['match_score'] = score
            job['reason'] = reason
            matched_jobs.append(job)
            print(f"   MATCH: {score}/100 - {reason[:50]}...")
            
            # Save to database
            db.add_job(
                job['title'], 
                job['company'], 
                job['location'], 
                job['description'], 
                job['url'],
                job['source'],
                score
            )
        else:
            print(f"   Skip: {score}/100")
        
        time.sleep(1)  # Rate limiting
    
    print(f"\nFound {len(matched_jobs)} matching jobs (RAG + LLM pipeline)\n")
    
    # Step 4: Auto-apply to jobs
    applications_today = []
    failed_applications = []
    
    if applicator and auto_apply_config.get('enabled', False):
        print("Auto-applying to matched jobs...\n")
        
        # Sort by match score and limit applications
        max_apps = auto_apply_config.get('max_applications_per_day', 10)
        min_score = auto_apply_config.get('min_match_score', 80)
        
        jobs_to_apply = sorted(
            [j for j in matched_jobs if j['match_score'] >= min_score],
            key=lambda x: (
                x['match_score'] + (5 if x['source'] == 'LinkedIn' else 2 if x['source'] == 'Naukri' else 0),
                x['match_score']
            ),
            reverse=True
        )[:max_apps]
        
        print(f"   Applying to top {len(jobs_to_apply)} jobs (score >= {min_score})\n")
        
        for i, job in enumerate(jobs_to_apply, 1):
            print(f"\n{'='*70}")
            print(f"   [{i}/{len(jobs_to_apply)}] JOB REVIEW")
            print(f"{'='*70}")
            print(f"   Title: {job['title']}")
            print(f"   Company: {job['company']}")
            print(f"   Location: {job['location']}")
            print(f"   Source: {job['source']}")
            print(f"   Match Score: {job['match_score']}/100")
            print(f"   Reason: {job['reason']}")
            print(f"   URL: {job['url']}")
            print(f"{'='*70}")
            
            # Generate custom cover letter
            cover_letter = matcher.generate_cover_letter(
                job['title'],
                job['company'],
                job['description'],
                profile
            )
            
            print(f"\nCOVER LETTER PREVIEW:")
            print(f"{'-'*70}")
            print(cover_letter[:300] + "...")
            print(f"{'-'*70}")
            
            # Ask for approval if required
            if auto_apply_config.get('require_approval', False):
                approval = input("\nApply to this job? (y/n/q to quit): ").strip().lower()
                
                if approval == 'q':
                    print("\nStopping application process...")
                    break
                
                if approval != 'y':
                    print("   Skipped")
                    continue
            
            print(f"\n   Applying...")
            
            # Apply to job
            success, message = applicator.apply_to_job(job, profile, cover_letter)
            
            if success:
                print(f"   SUCCESS: {message}")
                
                # Mark as applied in database
                db.mark_applied(job.get('id'))
                
                # Send email notification
                if email_notifier:
                    job['applicant_name'] = profile['name']
                    email_notifier.send_application_confirmation(
                        profile['email'],
                        job,
                        job['match_score'],
                        cover_letter
                    )
                
                applications_today.append(job)
            else:
                print(f"   FAILED: {message}")
                job['reason'] = message
                failed_applications.append(job)
            
            time.sleep(3)  # Rate limiting
        
        print(f"\nApplied to {len(applications_today)} jobs successfully")
        print(f"Failed: {len(failed_applications)} applications\n")
        
        # Send daily summary
        if email_notifier and applications_today:
            email_notifier.send_daily_summary(
                profile['email'],
                applications_today,
                failed_applications
            )
    
    # Step 5: Show top matches
    print("Top Matches:")
    for i, job in enumerate(sorted(matched_jobs, key=lambda x: x['match_score'], reverse=True)[:5], 1):
        print(f"\n{i}. {job['title']} at {job['company']}")
        print(f"   Score: {job['match_score']}/100")
        print(f"   Location: {job['location']}")
        print(f"   Source: {job['source']}")
        print(f"   Reason: {job['reason']}")
        print(f"   URL: {job['url']}")
    
    # Step 6: Generate cover letter for top match (if not auto-applied)
    if matched_jobs and not auto_apply_config.get('enabled', False):
        print("\nGenerating cover letter for top match...")
        top_job = max(matched_jobs, key=lambda x: x['match_score'])
        cover_letter = matcher.generate_cover_letter(
            top_job['title'],
            top_job['company'],
            top_job['description'],
            profile
        )
        print("\n" + "="*60)
        print(cover_letter)
        print("="*60)
    
    # Cleanup
    scraper.close()
    db.close()
    
    print("\nJob agent completed!")
    if auto_apply_config.get('enabled', False):
        print(f"{len(applications_today)} applications submitted. Check your email for confirmations.")
    else:
        print(f"All jobs saved to database with source tracking (LinkedIn/Indeed/Naukri).")

if __name__ == "__main__":
    main()
