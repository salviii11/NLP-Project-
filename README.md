# Intelligent Resume Analyzer and Job Recommendation System
**Natural Language Processing (NLP) Major Project**

An end-to-end NLP and Machine Learning web application that parses unstructured candidate resumes, performs Named Entity Recognition (NER), extracts domain-specific skills, calculates semantic match scores against benchmark job descriptions using TF-IDF and Cosine Similarity, and generates personalized skill-gap reports and learning roadmaps.

---

## 🌟 Key Features
* **Multi-Format Document Ingestion:** Supports PDF, DOCX, and TXT files using PyMuPDF and python-docx.
* **NLP Preprocessing Pipeline:** Cleans noise, normalizes text, tokenizes, removes stopwords, and lemmatizes tokens.
* **Information Extraction (NER):** Extracts candidate name, email, phone number, LinkedIn/GitHub links, education degrees, GPA, and years of experience.
* **Hierarchical Skill Taxonomy:** Matches 1,500+ skills across Programming Languages, AI/ML, Web Development, Cloud & DevOps, Databases, and Tools.
* **TF-IDF & Cosine Similarity Engine:** Computes vector-space semantic similarity between candidate resumes and job postings.
* **Skill Gap Analysis:** Highlights exact matching skills, missing required skills, and missing preferred skills.
* **Upskilling Roadmap:** Recommends free, high-quality learning resources to bridge skill gaps.
* **Custom Job Description Matcher:** Paste any live job posting to calculate an instant ATS score and keyword fit.
* **Academic Viva & Examination Guide:** Built-in interactive tab explaining the math, architecture, and common viva questions.

---

## 🏗️ System Architecture
```
Unstructured Resume (PDF / DOCX)
          │
          ▼
Text Extraction (PyMuPDF / python-docx)
          │
          ▼
Text Preprocessing (Cleaning, Tokenization, Stopwords)
          │
          ▼
Entity Recognition (Name, Contacts, Education, Skills Taxonomy)
          │
          ▼
Feature Vectorization (TF-IDF N-Grams: Unigrams & Bigrams)
          │
          ▼
Cosine Similarity & Skill Coverage Engine
          │
          ▼
Streamlit Interactive Dashboard (Match %, Skill Gaps, Roadmap)
```

---

## 👥 Group Members & Division of Work
1. **Member 1 (Data Engineering & Ingestion):** Sourced job datasets, built PDF/DOCX extractors, text cleaning, and tokenization.
2. **Member 2 (Entity Recognition & Taxonomy):** Built the multi-domain skill taxonomy and regex/NER extraction rules.
3. **Member 3 (Matching Engine & Algorithms):** Implemented TF-IDF vectorizer, Cosine Similarity, and weighted ATS scoring formulas.
4. **Member 4 (Web Application & UI):** Developed the interactive Streamlit web dashboard and data visualizations.
5. **Member 5 (Testing & Documentation):** Created the unit test suite, evaluated test cases, and drafted the Project Report & PPT.

---

## 🚀 How to Run the Project

### 1. Activate the Virtual Environment
```bash
cd /Users/salviparmar/.gemini/antigravity/scratch/resume-analyzer-nlp
source venv/bin/activate
```

### 2. Run the Unit Tests
```bash
python -m unittest discover tests
```

### 3. Launch the Web Application
```bash
streamlit run web_app/app.py
```
Open your browser at: `http://localhost:8501`

---

## 📊 Core Mathematical Formulations

### 1. TF-IDF (Term Frequency - Inverse Document Frequency)
$$\text{TF}(t, d) = \frac{f_{t, d}}{\sum_{t' \in d} f_{t', d}}$$
$$\text{IDF}(t, D) = \ln\left(\frac{1 + |D|}{1 + |\{d \in D : t \in d\}|}\right) + 1$$
$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

### 2. Cosine Similarity
$$\text{Cosine Similarity}(\mathbf{A}, \mathbf{B}) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \|\mathbf{B}\|_2} = \frac{\sum_{i=1}^n A_i B_i}{\sqrt{\sum_{i=1}^n A_i^2} \sqrt{\sum_{i=1}^n B_i^2}}$$

### 3. Weighted ATS Match Formula
$$\text{ATS Score} = (0.40 \times \text{Cosine Sim}) + (0.45 \times \text{Required Skill Match}) + (0.15 \times \text{Preferred Skill Match})$$
