import os
import sys
import json
import streamlit as st
import pandas as pd

# Add project root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from nlp_engine.extractor import extract_text_from_file
from nlp_engine.entity_recognizer import ResumeEntityExtractor
from nlp_engine.recommender import JobRecommender
from nlp_engine.matcher import JobMatcher

# Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer & Job Recommender",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Academic & Professional UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 12px;
    }
    .skill-tag {
        display: inline-block;
        background-color: #EEF2FF;
        color: #4F46E5;
        padding: 4px 10px;
        margin: 3px 4px;
        border-radius: 16px;
        font-size: 0.85rem;
        font-weight: 500;
        border: 1px solid #C7D2FE;
    }
    .matched-skill {
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
    }
    .missing-req-skill {
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
    }
    .missing-pref-skill {
        background-color: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
    }
    .match-score-pill {
        font-size: 1.8rem;
        font-weight: 800;
        padding: 8px 16px;
        border-radius: 8px;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_nlp_modules():
    extractor = ResumeEntityExtractor()
    recommender = JobRecommender()
    matcher = JobMatcher()
    return extractor, recommender, matcher

extractor, recommender, matcher = load_nlp_modules()

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=70)
    st.title("NLP Major Project")
    st.markdown("**Intelligent Resume Analyzer & Job Recommendation System**")
    st.markdown("---")
    
    navigation = st.radio(
        "Navigation",
        ["🔍 Resume Analyzer & Recommender", "🎯 Custom Job Matcher", "📐 NLP Architecture & Viva Guide"],
        index=0
    )
    
    st.markdown("---")
    st.markdown("### 👥 Project Group Members")
    st.markdown("""
    * **Member 1:** Preprocessing & Ingestion
    * **Member 2:** Entity Extraction (NER)
    * **Member 3:** TF-IDF & Cosine Similarity
    * **Member 4:** Web UI & Visualizations
    * **Member 5:** Testing & Documentation
    """)
    st.caption("Powered by Python, spaCy, NLTK & Scikit-Learn")

# ----------------- MAIN VIEW 1: ANALYZER -----------------
if navigation == "🔍 Resume Analyzer & Recommender":
    st.markdown('<div class="main-header">📄 Intelligent Resume Analyzer & Job Recommendation System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Upload a resume to extract entities, analyze skill match rates, and receive AI-driven job recommendations.</div>', unsafe_allow_html=True)
    
    # Input options: File Upload or Pre-loaded Sample
    col_input1, col_input2 = st.columns([2, 1])
    
    with col_input1:
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt"],
            help="Upload your academic or professional CV"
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

    # Determine input source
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

    # Process and Display
    if raw_text:
        with st.spinner("Running NLP Preprocessing & Information Extraction Pipeline..."):
            parsed_data = extractor.parse(raw_text)
            job_recommendations = recommender.evaluate_all_jobs(raw_text, parsed_data["skills"])

        st.success(f"Successfully processed document: **{filename}** ({len(raw_text.split())} words extracted)")

        # Section 1: Candidate Profile Overview
        st.markdown("### 👤 Extracted Candidate Profile")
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

        # Section 2: Categorized Skills
        st.markdown("#### 🏷️ Extracted Skills by Domain")
        if parsed_data["categorized_skills"]:
            tabs = st.tabs([k.replace("_", " ").title() for k in parsed_data["categorized_skills"].keys()])
            for idx, (cat_name, skills) in enumerate(parsed_data["categorized_skills"].items()):
                with tabs[idx]:
                    badges_html = "".join([f'<span class="skill-tag">{s.title()}</span>' for s in skills])
                    st.markdown(badges_html, unsafe_allow_html=True)
        else:
            st.info("No standardized technical skills detected in the document.")

        st.markdown("---")

        # Section 3: Job Recommendations & Ranking
        st.markdown("### 🎯 Recommended Job Roles & Match Scores")
        
        # Display top 3 roles as comparison cards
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

        # Section 4: Deep Dive Skill Gap Analysis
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
            else:
                st.write("No matching skills found for this role.")

        with col_gap2:
            st.markdown(f"#### ⚠️ Missing Required Skills ({len(gap['missing_required_skills'])})")
            if gap["missing_required_skills"]:
                badges = "".join([f'<span class="skill-tag missing-req-skill">✗ {s.title()}</span>' for s in gap["missing_required_skills"]])
                st.markdown(badges, unsafe_allow_html=True)
                st.caption("Adding these to your resume after learning will substantially increase your ATS score.")
            else:
                st.success("You possess 100% of the core required skills for this job!")

            if gap["missing_preferred_skills"]:
                st.markdown(f"##### 💡 Missing Preferred Skills ({len(gap['missing_preferred_skills'])})")
                badges_pref = "".join([f'<span class="skill-tag missing-pref-skill">• {s.title()}</span>' for s in gap["missing_preferred_skills"]])
                st.markdown(badges_pref, unsafe_allow_html=True)

        # Section 5: Upskilling & Course Recommendations
        if selected_job["learning_resources"]:
            st.markdown("#### 📚 Curated Learning Roadmap for This Role")
            for res in selected_job["learning_resources"]:
                st.markdown(f"- **{res['skill'].upper()}:** [{res['resource']}]({res['url']})")

    else:
        st.info("👆 Please upload a PDF/DOCX/TXT resume or select one of the pre-loaded samples above to begin analysis.")

# ----------------- MAIN VIEW 2: CUSTOM JOB MATCH -----------------
elif navigation == "🎯 Custom Job Matcher":
    st.markdown('<div class="main-header">🎯 Match Resume with Any Custom Job Description</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Paste a target job posting from LinkedIn, Indeed, or Glassdoor to calculate immediate ATS fit and missing keywords.</div>', unsafe_allow_html=True)

    col_res, col_desc = st.columns(2)

    with col_res:
        st.markdown("#### Step 1: Your Resume")
        custom_resume_text = st.text_area(
            "Paste Resume Text or Skills (or select sample)",
            height=260,
            placeholder="Paste raw resume text or candidate bio here..."
        )
        if st.button("Load Alex Johnson (Data Scientist Sample)"):
            sample_path = os.path.join(BASE_DIR, "data", "sample_resumes", "sample_data_scientist_resume.txt")
            with open(sample_path, "r", encoding="utf-8") as f:
                custom_resume_text = f.read()
            st.rerun()

    with col_desc:
        st.markdown("#### Step 2: Target Job Posting")
        custom_job_title = st.text_input("Job Title", value="Senior Machine Learning Specialist")
        custom_job_text = st.text_area(
            "Paste Full Job Description",
            height=200,
            value="We are hiring a Senior Machine Learning Specialist. Core competencies include Python, TensorFlow, PyTorch, Scikit-learn, SQL, Docker, and Natural Language Processing. Candidate must have experience building scalable predictive models, Git version control, and deploying on AWS.",
            placeholder="Paste job description here..."
        )

    if st.button("🚀 Calculate Match Score & Skill Gap", type="primary"):
        if not custom_resume_text.strip() or not custom_job_text.strip():
            st.warning("Please provide both resume text and job description.")
        else:
            with st.spinner("Analyzing text with TF-IDF Vectorizer and Entity Matcher..."):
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
            st.markdown(f"### Results for: **{custom_job_title}**")

            res_c1, res_c2, res_c3 = st.columns(3)
            with res_c1:
                st.metric("Overall ATS Score", f"{custom_result['ats_match_score']}%")
            with res_c2:
                st.metric("Cosine Similarity", f"{custom_result['cosine_similarity']}%")
            with res_c3:
                st.metric("Skill Overlap", f"{custom_result['skill_gap']['required_match_percentage']}%")

            gap = custom_result["skill_gap"]
            c_mat, c_miss = st.columns(2)
            with c_mat:
                st.markdown("#### ✅ Matching Keywords")
                if gap["matched_skills"]:
                    st.markdown("".join([f'<span class="skill-tag matched-skill">✓ {s.title()}</span>' for s in gap["matched_skills"]]), unsafe_allow_html=True)
                else:
                    st.write("No matching keywords found.")
            with c_miss:
                st.markdown("#### ❌ Missing Keywords from Job Posting")
                if gap["missing_required_skills"]:
                    st.markdown("".join([f'<span class="skill-tag missing-req-skill">✗ {s.title()}</span>' for s in gap["missing_required_skills"]]), unsafe_allow_html=True)
                else:
                    st.write("All required keywords are present!")

# ----------------- MAIN VIEW 3: NLP ARCHITECTURE & VIVA -----------------
elif navigation == "📐 NLP Architecture & Viva Guide":
    st.markdown('<div class="main-header">📐 NLP Architecture & Viva Examination Guide</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Technical concepts, formulas, and workflow explanations for project viva & final presentation.</div>', unsafe_allow_html=True)

    with st.expander("1. End-to-End System Pipeline", expanded=True):
        st.markdown("""
        1. **Document Ingestion:** PyMuPDF (`fitz`) and `python-docx` extract raw text streams from multi-page PDFs and DOCX files.
        2. **Preprocessing:** 
           - Case normalization (lowercase).
           - Regex removal of non-alphanumeric noise, URLs, and formatting markers.
           - Stopword filtering using English stopword dictionary.
           - Lemmatization to reduce words to root morphological forms.
        3. **Named Entity Recognition & Information Extraction:**
           - Regex patterns for Contact Info (RFC 5322 Email & E.164 Phone).
           - Domain-specific phrase matching against 1500+ classified skills across 6 technical sectors.
           - Education and degree pattern mining (B.Tech, B.S., M.S., Ph.D., GPA).
        4. **Feature Vectorization:**
           - Scikit-Learn `TfidfVectorizer` with n-gram range `(1, 2)` to capture unigrams (*"python"*) and bigrams (*"machine learning"*).
        5. **Similarity & Scoring:**
           - Cosine similarity between normalized vector representations.
           - Set-theoretic intersection for skill coverage and gap detection.
        """)

    with st.expander("2. Mathematical Formulation (Viva Questions)", expanded=True):
        st.markdown(r"""
        #### **A. Term Frequency - Inverse Document Frequency (TF-IDF)**
        $$\text{TF}(t, d) = \frac{f_{t, d}}{\sum_{t' \in d} f_{t', d}}$$
        $$\text{IDF}(t, D) = \ln\left(\frac{1 + |D|}{1 + |\{d \in D : t \in d\}|}\right) + 1$$
        $$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$
        
        #### **B. Cosine Similarity Metric**
        $$\text{Cosine Similarity}(\mathbf{A}, \mathbf{B}) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \|\mathbf{B}\|_2} = \frac{\sum_{i=1}^n A_i B_i}{\sqrt{\sum_{i=1}^n A_i^2} \sqrt{\sum_{i=1}^n B_i^2}}$$

        #### **C. Hybrid ATS Score Formulation**
        $$\text{ATS Score} = (0.40 \times \text{Cosine Sim}) + (0.45 \times \text{Required Skill Coverage}) + (0.15 \times \text{Preferred Skill Coverage})$$
        """)

    with st.expander("3. Frequently Asked Questions by External Examiners"):
        st.markdown("""
        * **Q1: Why use TF-IDF instead of simple word count?**
          * *Ans:* Word count suffers from bias towards frequently occurring words (like "experience", "work"). TF-IDF penalizes common words and boosts domain-specific keywords like "PyTorch" or "Docker".
        * **Q2: How does the system handle multi-word skills like 'Natural Language Processing'?**
          * *Ans:* The preprocessor and vectorizer use bi-grams `ngram_range=(1,2)`, and the Skill Taxonomy sorts phrases by token length descending to match composite phrases first.
        * **Q3: What makes this better than a simple keyword search?**
          * *Ans:* Keyword search gives binary Yes/No matches. Our system calculates vector-space semantic cosine similarity, distinguishes between required vs preferred skills, and provides structured gap analysis with educational recommendations.
        """)
