"""
ResumeCoach AI - Streamlit Frontend
Direct Nebius API integration for resume analysis and coaching
"""

import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import json
import re

# Load environment variables
load_dotenv()

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ResumeCoach AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
    background-color: #f5f5f7;
    color: #1d1d1f;
}

#MainMenu, footer { visibility: hidden; }

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1000px;
}

.main-title {
    font-size: 2.5rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
    color: #1d1d1f;
}

.subtitle {
    font-size: 1rem;
    color: #86868b;
    margin-bottom: 2rem;
    font-weight: 400;
}

.tab-content {
    padding: 2rem;
    background: white;
    border-radius: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.score-badge {
    font-size: 2rem;
    font-weight: 700;
    color: #0071e3;
    padding: 1rem;
    background: #f5f5f7;
    border-radius: 8px;
    text-align: center;
}

.strength {
    padding: 1rem;
    background: #f0f8f0;
    border-left: 4px solid #34c759;
    border-radius: 4px;
    margin-bottom: 0.5rem;
}

.gap {
    padding: 1rem;
    background: #fff0f0;
    border-left: 4px solid #ff3b30;
    border-radius: 4px;
    margin-bottom: 0.5rem;
}

.info-box {
    padding: 1.5rem;
    background: #f5f5f7;
    border-radius: 8px;
    margin-bottom: 1rem;
}

button {
    background-color: #0071e3;
    color: white;
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    cursor: pointer;
}

button:hover {
    background-color: #0077ed;
}

textarea {
    border: 1px solid #d5d5d7;
    border-radius: 6px;
    padding: 0.75rem;
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# INITIALIZE NEBIUS CLIENT
# ─────────────────────────────────────────────
@st.cache_resource
def get_llm():
    api_key = os.getenv("NEBIUS_API_KEY")
    if not api_key:
        return None

    return ChatOpenAI(
        model="meta-llama/Llama-3.1-70B-Instruct",
        api_key=api_key,
        base_url="https://api.nebius.ai/v1",
        temperature=0.3,
    )

# ─────────────────────────────────────────────
# PROMPTS
# ─────────────────────────────────────────────
ANALYSIS_PROMPT = PromptTemplate(
    input_variables=["resume", "job_description"],
    template="""Analyze the resume against the job description and provide a detailed coaching report.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

Provide a JSON response with the following structure:
{{
    "overall_fit_score": <0-100>,
    "fit_verdict": "<Strong Match|Good Match|Moderate Match|Weak Match>",
    "ats_score": <0-100>,
    "gaps": [
        {{"gap": "<skill gap>", "severity": "<Critical|Moderate|Minor>", "mitigation": "<advice>"}}
    ],
    "strengths": [
        {{"strength": "<strength>", "emphasis": "<how to emphasize>"}}
    ],
    "missing_keywords": ["<keyword1>", "<keyword2>"],
    "coaching_recommendations": ["<rec1>", "<rec2>"]
}}

Respond ONLY with valid JSON, no other text."""
)

OPTIMIZE_PROMPT = PromptTemplate(
    input_variables=["resume", "job_description"],
    template="""Rewrite this resume to be ATS-optimized and better match the job description.

ORIGINAL RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

Provide an optimized resume that:
1. Uses exact keywords from the job description
2. Emphasizes matching skills
3. Quantifies achievements where possible
4. Uses ATS-friendly formatting (no tables, graphics, or columns)

Return ONLY the rewritten resume text, no explanations."""
)

COVER_LETTER_PROMPT = PromptTemplate(
    input_variables=["resume", "job_description"],
    template="""Write a compelling, tailored cover letter based on this resume and job description.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

Write a professional cover letter that:
1. Addresses specific requirements from the JD
2. Highlights relevant experience
3. Shows genuine interest
4. Is 3-4 paragraphs long

Return ONLY the cover letter text."""
)

INTERVIEW_PREP_PROMPT = PromptTemplate(
    input_variables=["resume", "job_description"],
    template="""Create an interview preparation guide for this role.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

Provide a JSON response with:
{{
    "likely_questions": ["<question1>", "<question2>", ...],
    "answer_tips": ["<tip1>", "<tip2>", ...],
    "questions_to_ask": ["<question1>", "<question2>", ...],
    "key_talking_points": ["<point1>", "<point2>", ...]
}}

Respond ONLY with valid JSON."""
)

# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────
def extract_json(text):
    """Extract JSON from LLM response"""
    try:
        # Try direct JSON parse
        return json.loads(text)
    except:
        # Try to find JSON in the response
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                return None
    return None

def run_analysis(resume_text, job_description):
    """Run resume analysis"""
    llm = get_llm()
    if not llm:
        st.error("❌ NEBIUS_API_KEY not configured. Add it to .env file.")
        return None

    chain = LLMChain(llm=llm, prompt=ANALYSIS_PROMPT)
    response = chain.run(resume=resume_text, job_description=job_description)
    return extract_json(response)

def optimize_resume(resume_text, job_description):
    """Optimize resume for ATS"""
    llm = get_llm()
    if not llm:
        st.error("❌ NEBIUS_API_KEY not configured. Add it to .env file.")
        return None

    chain = LLMChain(llm=llm, prompt=OPTIMIZE_PROMPT)
    return chain.run(resume=resume_text, job_description=job_description)

def generate_cover_letter(resume_text, job_description):
    """Generate cover letter"""
    llm = get_llm()
    if not llm:
        st.error("❌ NEBIUS_API_KEY not configured. Add it to .env file.")
        return None

    chain = LLMChain(llm=llm, prompt=COVER_LETTER_PROMPT)
    return chain.run(resume=resume_text, job_description=job_description)

def interview_prep(resume_text, job_description):
    """Generate interview prep guide"""
    llm = get_llm()
    if not llm:
        st.error("❌ NEBIUS_API_KEY not configured. Add it to .env file.")
        return None

    chain = LLMChain(llm=llm, prompt=INTERVIEW_PREP_PROMPT)
    response = chain.run(resume=resume_text, job_description=job_description)
    return extract_json(response)

# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────
st.markdown("<div class='main-title'>✦ ResumeCoach AI</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>AI-powered resume analysis & career coaching</div>", unsafe_allow_html=True)

# Input section
st.subheader("📋 Your Information")

col1, col2 = st.columns(2)

with col1:
    st.write("**Resume**")
    resume_text = st.text_area("Paste your resume (text format):", height=200, key="resume")

with col2:
    st.write("**Job Description**")
    jd_text = st.text_area("Paste the job description:", height=200, key="jd")

st.divider()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Analyze", "✨ Optimize", "💌 Cover Letter", "🎯 Interview Prep"])

with tab1:
    st.subheader("Resume Analysis")
    if st.button("🔍 Analyze Resume", key="analyze"):
        if not resume_text.strip() or not jd_text.strip():
            st.error("❌ Please provide both resume and job description")
        else:
            with st.spinner("🤖 Analyzing..."):
                result = run_analysis(resume_text, jd_text)

                if result:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"<div class='score-badge'>Fit Score<br>{result.get('overall_fit_score', 'N/A')}/100</div>", unsafe_allow_html=True)
                    with col2:
                        st.markdown(f"<div class='score-badge'>ATS Score<br>{result.get('ats_score', 'N/A')}/100</div>", unsafe_allow_html=True)

                    st.write(f"**Verdict:** {result.get('fit_verdict', 'N/A')}")

                    st.write("**💪 Strengths**")
                    for strength in result.get('strengths', []):
                        st.markdown(f"<div class='strength'><b>{strength.get('strength')}</b><br>{strength.get('emphasis')}</div>", unsafe_allow_html=True)

                    st.write("**⚠️ Gaps**")
                    for gap in result.get('gaps', []):
                        st.markdown(f"<div class='gap'><b>{gap.get('gap')}</b> ({gap.get('severity')})<br>💡 {gap.get('mitigation')}</div>", unsafe_allow_html=True)

                    st.write("**📌 Recommendations**")
                    for rec in result.get('coaching_recommendations', []):
                        st.info(rec)

                    st.session_state['last_analysis'] = result
                else:
                    st.error("❌ Failed to analyze resume. Check your Nebius API key.")

with tab2:
    st.subheader("Resume Optimization")
    if st.button("✨ Optimize Resume", key="optimize"):
        if not resume_text.strip() or not jd_text.strip():
            st.error("❌ Please provide both resume and job description")
        else:
            with st.spinner("🤖 Optimizing..."):
                optimized = optimize_resume(resume_text, jd_text)
                if optimized:
                    st.success("✅ Resume optimized!")
                    st.text_area("Optimized Resume:", value=optimized, height=400, disabled=True)
                    st.download_button(
                        label="📥 Download Optimized Resume",
                        data=optimized,
                        file_name="resume_optimized.txt",
                        mime="text/plain"
                    )
                else:
                    st.error("❌ Failed to optimize resume.")

with tab3:
    st.subheader("Cover Letter Generator")
    if st.button("💌 Generate Cover Letter", key="cover"):
        if not resume_text.strip() or not jd_text.strip():
            st.error("❌ Please provide both resume and job description")
        else:
            with st.spinner("🤖 Writing..."):
                cover_letter = generate_cover_letter(resume_text, jd_text)
                if cover_letter:
                    st.success("✅ Cover letter generated!")
                    st.text_area("Cover Letter:", value=cover_letter, height=400, disabled=True)
                    st.download_button(
                        label="📥 Download Cover Letter",
                        data=cover_letter,
                        file_name="cover_letter.txt",
                        mime="text/plain"
                    )
                else:
                    st.error("❌ Failed to generate cover letter.")

with tab4:
    st.subheader("Interview Preparation")
    if st.button("🎯 Generate Interview Prep", key="interview"):
        if not resume_text.strip() or not jd_text.strip():
            st.error("❌ Please provide both resume and job description")
        else:
            with st.spinner("🤖 Preparing..."):
                prep = interview_prep(resume_text, jd_text)
                if prep:
                    st.success("✅ Interview prep guide generated!")

                    st.write("**🎤 Likely Interview Questions**")
                    for i, q in enumerate(prep.get('likely_questions', []), 1):
                        st.write(f"{i}. {q}")

                    st.write("**💡 Answer Tips**")
                    for tip in prep.get('answer_tips', []):
                        st.info(tip)

                    st.write("**❓ Questions to Ask**")
                    for q in prep.get('questions_to_ask', []):
                        st.write(f"• {q}")

                    st.write("**🔑 Key Talking Points**")
                    for point in prep.get('key_talking_points', []):
                        st.write(f"• {point}")
                else:
                    st.error("❌ Failed to generate interview prep.")

# Footer
st.divider()
st.caption("🚀 ResumeCoach AI | Powered by Nebius API & LangChain")
