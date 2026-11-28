import os
import sys
import json
import streamlit as st
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from nlp_engine.extractor import extract_text_from_file
from nlp_engine.entity_recognizer import ResumeEntityExtractor
from nlp_engine.recommender import JobRecommender
from nlp_engine.matcher import JobMatcher

st.set_page_config(
    page_title="AI Resume Analyzer & Job Recommender",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1E293B; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1.05rem; color: #64748B; margin-bottom: 1.5rem; }
    .metric-card { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 12px; }
    .skill-tag { display: inline-block; background-color: #EEF2FF; color: #4F46E5; padding: 4px 10px; margin: 3px 4px; border-radius: 16px; font-size: 0.85rem; font-weight: 500; border: 1px solid #C7D2FE; }
    .matched-skill { background-color: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; }
    .missing-req-skill { background-color: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
    .missing-pref-skill { background-color: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_nlp_modules():
    extractor = ResumeEntityExtractor()
    recommender = JobRecommender()
    matcher = JobMatcher()
    return extractor, recommender, matcher

extractor, recommender, matcher = load_nlp_modules()

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=70)
    st.title("ResumeAI")
    st.markdown("**Intelligent Resume Analyzer & Job Recommender**")
    st.markdown("---")
    
    navigation = st.radio(
        "Navigation",
        ["🔍 Resume Analyzer & Recommender", "🎯 Custom Job Matcher"],
        index=0
    )
    st.caption("Powered by Python, NLTK & Scikit-Learn")

if navigation == "🔍 Resume Analyzer & Recommender":
    st.markdown('<div class="main-header">📄 Resume Analyzer & Job Recommender</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Upload a resume to extract entities, analyze skill match rates, and receive AI-driven job recommendations.</div>', unsafe_allow_html=True)
    
    col_input1, col_input2 = st.columns([2, 1])
    with col_input1:
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt"],
            help="Upload your CV"
        )
    with col_input2:
        st.markdown("**Or Test with Sample Resumes:**")
        sample_choice = st.selectbox(
            "Select Pre-loaded Candidate Resume",
            [
                "None (Use Uploaded File)",
                "Sample: Alex Johnson (Data Scientist / NLP)",
                "Sample: Priya Sharma (Full Stack Developer)"
            ]
        )

    raw_text = ""
    filename = ""

    if uploaded_file is not None:
        filename = uploaded_file.name
        with st.spinner("Extracting text from document..."):
            raw_text = extract_text_from_file(uploaded_file, filename=filename)
    elif sample_choice != "None (Use Uploaded File)":
        sample_file_map = {
            "Sample: Alex Johnson (Data Scientist / NLP)": "sample_data_scientist_resume.txt",
            "Sample: Priya Sharma (Full Stack Developer)": "sample_full_stack_resume.txt"
        }
        sample_path = os.path.join(BASE_DIR, "data", "sample_resumes", sample_file_map[sample_choice])
        if os.path.exists(sample_path):
            with open(sample_path, "r", encoding="utf-8") as f:
                raw_text = f.read()
            filename = sample_file_map[sample_choice]

    if raw_text:
        with st.spinner("Processing document..."):
            parsed_data = extractor.parse(raw_text)
            job_recommendations = recommender.evaluate_all_jobs(raw_text, parsed_data["skills"])

        st.success(f"Processed document: **{filename}**")

        st.markdown("### 👤 Candidate Profile")
        col_c1, col_c2, col_c3, col_c4 = st.columns(4)
        with col_c1:
            st.metric("Candidate Name", parsed_data["name"])
            st.caption(f"📧 {parsed_data['email'] or 'Not detected'}")
        with col_c2:
            st.metric("Contact Phone", parsed_data["phone"] or "Not detected")
            if parsed_data["linkedin"]:
                st.caption(f"🔗 [LinkedIn]({parsed_data['linkedin']})")
        with col_c3:
            deg_names = [d["degree"] for d in parsed_data["education"]["degrees"]]
            st.metric("Highest Degree", deg_names[0] if deg_names else "Degree Identified")
            st.caption(f"GPA / Score: {parsed_data['education']['detected_gpa']}")
        with col_c4:
            st.metric("Detected Skills", parsed_data["total_skills"])
            st.caption(f"Experience: {parsed_data['experience']}")

        st.markdown("#### 🏷️ Extracted Skills by Domain")
        if parsed_data["categorized_skills"]:
            tabs = st.tabs([k.replace("_", " ").title() for k in parsed_data["categorized_skills"].keys()])
            for idx, (cat_name, skills) in enumerate(parsed_data["categorized_skills"].items()):
                with tabs[idx]:
                    badges_html = "".join([f'<span class="skill-tag">{s.title()}</span>' for s in skills])
                    st.markdown(badges_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🎯 Recommended Job Roles & Match Scores")
        
        top_cols = st.columns(min(3, len(job_recommendations)))
        for i, col in enumerate(top_cols):
            job = job_recommendations[i]
            score = job["ats_match_score"]
            color = "#10B981" if score >= 70 else ("#F59E0B" if score >= 45 else "#EF4444")
            
            with col:
                st.markdown(f"""
                <div class="metric-card" style="border-top: 4px solid {color};">
                    <div style="font-size: 0.85rem; color: #6B7280; text-transform: uppercase; font-weight: 600;">Rank #{i+1}</div>
                    <div style="font-size: 1.15rem; font-weight: 700; margin: 4px 0 10px 0;">{job['job_title']}</div>
                    <div style="display: flex; align-items: baseline; gap: 8px;">
                        <span style="font-size: 2rem; font-weight: 800; color: {color};">{score}%</span>
                        <span style="font-size: 0.85rem; color: #6B7280;">ATS Match</span>
                    </div>
                    <div style="font-size: 0.85rem; margin-top: 8px; color: #374151;"><b>Cosine Similarity:</b> {job['cosine_similarity']}%</div>
                    <div style="font-size: 0.85rem; color: #374151;"><b>Required Skills Matched:</b> {job['skill_gap']['required_match_percentage']}%</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("### 🔬 In-Depth Skill Gap & Learning Roadmap")
        job_titles = [j["job_title"] for j in job_recommendations]
        selected_role_name = st.selectbox("Select Role to Inspect Skill Gap:", job_titles, index=0)
        selected_job = next(j for j in job_recommendations if j["job_title"] == selected_role_name)
        gap = selected_job["skill_gap"]

        col_gap1, col_gap2 = st.columns(2)
        with col_gap1:
            st.markdown(f"#### ✅ Matched Skills ({len(gap['matched_skills'])})")
            if gap["matched_skills"]:
                badges = "".join([f'<span class="skill-tag matched-skill">✓ {s.title()}</span>' for s in gap["matched_skills"]])
                st.markdown(badges, unsafe_allow_html=True)
        with col_gap2:
            st.markdown(f"#### ⚠️ Missing Required Skills ({len(gap['missing_required_skills'])})")
            if gap["missing_required_skills"]:
                badges = "".join([f'<span class="skill-tag missing-req-skill">✗ {s.title()}</span>' for s in gap["missing_required_skills"]])
                st.markdown(badges, unsafe_allow_html=True)
            else:
                st.success("Candidate possesses 100% of core required skills!")

        if selected_job["learning_resources"]:
            st.markdown("#### 📚 Curated Learning Roadmap for This Role")
            for res in selected_job["learning_resources"]:
                st.markdown(f"- **{res['skill'].upper()}:** [{res['resource']}]({res['url']})")

elif navigation == "🎯 Custom Job Matcher":
    st.markdown('<div class="main-header">🎯 Match Resume with Any Custom Job Description</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Paste a target job posting to calculate immediate ATS fit and missing keywords.</div>', unsafe_allow_html=True)

    col_res, col_desc = st.columns(2)
    with col_res:
        st.markdown("#### Step 1: Your Resume")
        custom_resume_text = st.text_area("Paste Resume Text or Skills", height=260)
    with col_desc:
        st.markdown("#### Step 2: Target Job Posting")
        custom_job_title = st.text_input("Job Title", value="Senior Machine Learning Specialist")
        custom_job_text = st.text_area("Paste Full Job Description", height=200, value="We are hiring a Senior Machine Learning Specialist. Core competencies include Python, TensorFlow, PyTorch, Scikit-learn, SQL, Docker, and Natural Language Processing.")

    if st.button("🚀 Calculate Match Score & Skill Gap", type="primary"):
        if custom_resume_text.strip() and custom_job_text.strip():
            parsed_res = extractor.parse(custom_resume_text)
            parsed_job = extractor.parse(custom_job_text)
            custom_result = recommender.evaluate_custom_job(
                resume_text=custom_resume_text,
                candidate_skills=parsed_res["skills"],
                custom_job_title=custom_job_title,
                custom_job_desc=custom_job_text,
                custom_required_skills=parsed_job["skills"]
            )
            st.markdown("---")
            st.metric("Overall ATS Score", f"{custom_result['ats_match_score']}%")
            gap = custom_result["skill_gap"]
            st.markdown("#### ✅ Matching Keywords")
            st.write(", ".join(gap["matched_skills"]) or "None")
            st.markdown("#### ❌ Missing Keywords")
            st.write(", ".join(gap["missing_required_skills"]) or "None")
