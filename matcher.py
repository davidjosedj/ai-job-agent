from groq import Groq
import json

class JobMatcher:
    def __init__(self, api_key):
        self.client = Groq(api_key=api_key)
    
    def match_job(self, job_description, profile):
        prompt = f"""
You are a job matching AI. Analyze if this job matches the candidate's profile.

CANDIDATE PROFILE:
- Skills: {', '.join(profile['skills'])}
- Experience: {profile['experience_years']} years
- Preferred Roles: {', '.join(profile['preferred_roles'])}
- Preferred Locations: {', '.join(profile['preferred_locations'])}

JOB DESCRIPTION:
{job_description}

Respond ONLY with a JSON object in this exact format:
{{"score": 85, "reason": "Strong match because candidate has required Python and AWS skills"}}

Score from 0-100. Be strict - only score high if it's a genuine match.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            result = response.choices[0].message.content
            # Extract JSON from response
            if "{" in result and "}" in result:
                json_str = result[result.find("{"):result.rfind("}")+1]
                data = json.loads(json_str)
                return data["score"], data["reason"]
            return 0, "Failed to parse response"
        
        except Exception as e:
            print(f"Error matching job: {e}")
            return 0, str(e)
    
    def generate_cover_letter(self, job_title, company, job_description, profile):
        prompt = f"""
Write a professional cover letter for this job application.

Job: {job_title} at {company}
Candidate: {profile['name']}
Skills: {', '.join(profile['skills'])}
Experience: {profile['experience_years']} years

Job Description:
{job_description[:500]}

Write a concise, professional cover letter (max 200 words). Be specific about relevant skills.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating cover letter: {e}"
