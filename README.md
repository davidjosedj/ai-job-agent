# 🤖 AI Job Application Agent with RAG

Fully automated AI-powered job application system using **RAG (Retrieval Augmented Generation)** and **Vector Search**.

## Features
- 🔍 Scrapes jobs from LinkedIn, Indeed & Naukri
- 🧬 **RAG Pipeline**: Converts jobs to vector embeddings
- 🔎 **Semantic Search**: ChromaDB vector similarity search
- 🧠 AI-powered job matching using Groq (Llama 3.1)
- 📝 Auto-generates custom cover letters per job
- 🚀 **AUTO-APPLY**: Automatically submits applications
- 📧 Email notifications after each application
- 💾 Tracks all applications in database
- 🎯 Only applies to top-quality jobs (80+ score)
- ⚡ **Token Optimization**: RAG reduces LLM calls by 85%

## Architecture

```
Scraper → Embeddings → ChromaDB → Vector Search → Top 20 → LLM Scoring → Auto-apply
         (sentence-transformers)  (semantic)     (RAG)    (Groq AI)
```

### RAG Pipeline Explained

1. **Embedding**: Convert 141 jobs → 384-dimensional vectors
2. **Vector Store**: Store in ChromaDB (persistent)
3. **Semantic Search**: Find top 20 most similar jobs (cosine similarity)
4. **LLM Scoring**: Score only 20 jobs instead of 141 (85% token savings)
5. **Apply**: Auto-apply to best matches

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Groq API Key (Free)
1. Go to https://console.groq.com
2. Sign up (free)
3. Create API key
4. Copy the key

### 3. Get Gmail App Password
1. Go to https://myaccount.google.com/apppasswords
2. Sign in to Gmail
3. Create app password for "Mail"
4. Copy the 16-character password

### 4. Configure Your Profile

**Copy the example config:**
```bash
cp config.example.json config.json
```

**Then edit `config.json`:**
- Add your Groq API key
- Add your Gmail app password
- Add LinkedIn credentials (for auto-apply)
- Update your name, email, phone
- Add your skills
- Set preferred roles and locations
- Set `rag_top_k` (default: 20 for vector search)

### 5. Add Your Resume
Place your resume PDF:
```
C:\Job scrapper \resume.pdf
```

## ⚠️ SECURITY WARNING

**NEVER share your config.json file!**

It contains:
- LinkedIn password
- Gmail app password
- Groq API key

**Change your LinkedIn password after setup to something unique for this tool.**

## Usage

### Run the Agent
```bash
python main.py
```

### What Happens Automatically

✅ Scrapes 141 jobs from 3 platforms
✅ Converts to vector embeddings (384 dimensions)
✅ Stores in ChromaDB vector database
✅ Semantic search finds top 20 similar jobs
✅ AI scores only top 20 (saves 85% tokens)
✅ Logs into LinkedIn automatically
✅ Fills application forms
✅ Uploads resume
✅ Generates custom cover letter
✅ Submits application
✅ Emails you confirmation
✅ Tracks in database

### Safety Features

- Max 10 applications per day
- Only applies to 80+ score jobs
- Rate limiting to avoid detection
- Duplicate prevention
- Email confirmations

## Configuration

### RAG Settings

```json
"rag_top_k": 20  // Number of jobs to retrieve from vector search
```

- **10-15**: Very selective (fastest)
- **20-30**: Balanced (recommended)
- **40+**: Comprehensive (slower)

### Auto-Apply Settings

```json
"auto_apply": {
  "enabled": true,
  "max_applications_per_day": 10,
  "min_match_score": 80,
  "require_approval": false
}
```

### Match Threshold

- **90+** = Very strict
- **80-89** = High quality (recommended)
- **70-79** = Moderate
- **50-69** = Relaxed

## Files

```
C:\check\
├── main.py              # Main application with RAG pipeline
├── scraper.py           # Scrapes jobs
├── embedder.py          # Vector embeddings (sentence-transformers)
├── vector_store.py      # ChromaDB vector database
├── matcher.py           # AI matching (Groq)
├── applicator.py        # Auto-applies
├── email_notifier.py    # Email confirmations
├── database.py          # SQLite database
├── config.json          # Configuration
├── resume.pdf           # Your resume
├── jobs.db              # SQLite database
└── chroma_db/           # ChromaDB vector store (persistent)
```

## Tech Stack

**RAG & Vector Search:**
- ChromaDB (vector database)
- sentence-transformers (embeddings)
- all-MiniLM-L6-v2 (384-dim model)
- Cosine similarity search

**AI & LLM:**
- Groq API (Llama 3.1 8B Instant)
- Prompt engineering
- Token optimization

**Automation:**
- Selenium WebDriver
- SQLite
- SMTP

## Troubleshooting

**"LinkedIn login failed"**
- Check credentials in config.json
- May require 2FA verification

**"Email notification failed"**
- Verify Gmail app password
- Check internet connection

**"Application failed"**
- Some jobs require external applications
- CAPTCHA may be present

## Legal & Ethics

⚠️ **Important:**

1. Automated applications may violate LinkedIn/Indeed terms
2. Your account may be suspended
3. For personal use only
4. No guarantees of job offers
5. Use responsibly

**Recommendations:**
- Start with 5-10 applications per day
- Monitor your email for responses
- Review applications regularly

## Privacy

- All data stored locally
- Credentials in plain text in config.json
- Only job descriptions sent to Groq API
- No third-party data sharing

## License
MIT - Use freely, modify as needed
