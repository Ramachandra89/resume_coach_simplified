# ResumeCoach AI

**AI-powered resume analysis & career coaching with Nebius API**

A lightweight Streamlit app that uses Nebius LLM to analyze resumes, suggest improvements, generate cover letters, and prepare for interviews.

## Features

✨ **Resume Analysis**
- Overall fit score & ATS compatibility score
- Gap analysis with actionable recommendations
- Strengths highlighting

🎯 **One-Click Optimize**
- Rewrites resume for ATS compatibility
- Emphasizes keyword matches
- Download optimized version

💌 **Cover Letter Generator**
- Tailored to job description
- Professional tone
- Download ready

🎤 **Interview Preparation**
- Likely interview questions
- Answer tips
- Questions to ask interviewer
- Key talking points

## Quick Start

### Prerequisites

- Python 3.11+
- Nebius API key (free at https://console.api.neb.us)

### Installation (5 minutes)

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ramachandra89/resume_coach_simplified.git
   cd resume_coach_simplified
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate          # macOS/Linux
   # or
   venv\Scripts\activate             # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**
   ```bash
   cp .env.example .env
   ```

5. **Get your Nebius API Key**
   - Visit https://console.api.neb.us
   - Sign up (free, no credit card needed)
   - Create a project
   - Generate an API key
   - Copy to `.env`

6. **Run the app**
   ```bash
   streamlit run streamlit_app.py
   ```

7. **Open in browser**
   ```
   http://localhost:8501
   ```

## How to Use

1. **Paste your resume** (text format)
2. **Paste the job description** you're applying for
3. **Choose an action:**
   - 📊 **Analyze** — Get fit scores and gaps
   - ✨ **Optimize** — Rewrite for ATS
   - 💌 **Cover Letter** — Generate tailored letter
   - 🎯 **Interview Prep** — Prepare for interviews

4. **Download results** as text files

## Troubleshooting

### "NEBIUS_API_KEY not configured"
- Check `.env` file exists
- Verify you have valid API key from https://console.api.neb.us
- Restart the app

### API errors
- Verify your Nebius API key is active
- Check internet connection
- Try again in a moment

### Installation errors
Make sure virtual environment is activated:
```bash
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows
```

Then reinstall:
```bash
pip install -r requirements.txt
```

## Architecture

```
streamlit_app.py
    ├── Load environment (.env)
    ├── Initialize Nebius API client (LangChain)
    ├── Define LLM prompts
    └── Streamlit UI with 4 tabs
```

## Configuration

All configuration is in `.env`:
```
NEBIUS_API_KEY=sk-your-key-here
```

That's it! No database, no backend server, no AWS. Just Streamlit + Nebius API.

## Dependencies

- `streamlit` — Web UI
- `langchain` — LLM orchestration
- `langchain-openai` — Nebius API integration
- `python-dotenv` — Environment configuration

## Files

```
.
├── streamlit_app.py       # Main application
├── requirements.txt       # Dependencies
├── .env.example          # Config template
├── .env                  # Your config (git-ignored)
└── README.md            # This file
```

## Performance

Typical response times:
- **Analyze:** 10-15 seconds
- **Optimize:** 15-20 seconds
- **Cover Letter:** 10-15 seconds
- **Interview Prep:** 10-15 seconds

## Cost

Very cheap or free:
- Nebius API: Pay-as-you-go (~$0.10-0.50 per 1M tokens)
- One analysis: ~$0.001-0.005

## Deploy to Streamlit Cloud (Optional)

1. Push code to GitHub (this repo)
2. Go to https://streamlit.io/cloud
3. Connect your GitHub repo
4. Add `NEBIUS_API_KEY` to Streamlit Secrets
5. Deploy!

Your app will be live at: `https://your-username-resume-coach.streamlit.app`

## License

MIT License — use and modify freely

## Support

- **GitHub Issues:** Report bugs here
- **Nebius Docs:** https://docs.api.neb.us
- **Streamlit Docs:** https://docs.streamlit.io/

---

**Built with ❤️ using Nebius API & Streamlit**

Ready to start? Add your Nebius API key to `.env` and run `streamlit run streamlit_app.py` 🚀
