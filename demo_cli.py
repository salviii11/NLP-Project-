#!/usr/bin/env python3
"""
CLI Demonstration Tool for Intelligent Resume Analyzer & Job Recommendation System.
Allows testing via terminal for rapid evaluation and viva demonstration.
"""

import os
import sys
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from nlp_engine.extractor import extract_text_from_file
from nlp_engine.entity_recognizer import ResumeEntityExtractor
from nlp_engine.recommender import JobRecommender

def run_cli_demo(file_path: str):
    print("=" * 70)
    print("   AI RESUME ANALYZER & JOB RECOMMENDATION SYSTEM (CLI DEMO)")
    print("=" * 70)

    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' does not exist.")
        sys.exit(1)

    print(f"\n[1] Ingesting and extracting text from: {file_path}")
    raw_text = extract_text_from_file(file_path)
    print(f"    -> Extracted {len(raw_text.split())} words, {len(raw_text)} characters.")

    print("\n[2] Performing Named Entity Recognition (NER) & Skill Extraction...")
    extractor = ResumeEntityExtractor()
    parsed = extractor.parse(raw_text)

    print(f"    • Candidate Name  : {parsed['name']}")
    print(f"    • Email           : {parsed['email']}")
    print(f"    • Phone           : {parsed['phone']}")
    print(f"    • LinkedIn        : {parsed['linkedin']}")
    print(f"    • Education       : {[d['degree'] for d in parsed['education']['degrees']]}")
    print(f"    • Experience      : {parsed['experience']}")
    print(f"    • Detected Skills : {parsed['total_skills']} skills identified")

    print("\n    Breakdown by Domain:")
    for cat, skills in parsed["categorized_skills"].items():
        print(f"      - {cat.replace('_', ' ').title():<25}: {', '.join(skills)}")

    print("\n[3] Computing TF-IDF Vectorization & Cosine Similarity vs Job Database...")
    recommender = JobRecommender()
    recommendations = recommender.evaluate_all_jobs(raw_text, parsed["skills"])

    print("\n" + "-" * 70)
    print(f"{'Rank':<5} | {'Job Title':<32} | {'ATS Match':<10} | {'Cosine Sim':<10}")
    print("-" * 70)
    for idx, job in enumerate(recommendations, 1):
        print(f"#{idx:<4} | {job['job_title']:<32} | {job['ats_match_score']:>6.1f}%   | {job['cosine_similarity']:>6.1f}%")
    print("-" * 70)

    # Top recommendation deep dive
    top_job = recommendations[0]
    gap = top_job["skill_gap"]
    print(f"\n[4] Top Recommended Role Deep Dive: '{top_job['job_title']}'")
    print(f"    • Status               : {top_job['readiness_label']}")
    print(f"    • Matched Skills       : {', '.join(gap['matched_skills'])}")
    print(f"    • Missing Core Skills  : {', '.join(gap['missing_required_skills']) or 'None (All acquired!)'}")
    print(f"    • Missing Bonus Skills : {', '.join(gap['missing_preferred_skills']) or 'None'}")

    if top_job["learning_resources"]:
        print("\n[5] Targeted Upskilling Roadmap:")
        for res in top_job["learning_resources"]:
            print(f"    • {res['skill'].upper():<12}: {res['resource']} ({res['url']})")

    print("\n" + "=" * 70)
    print("Demo completed successfully.")
    print("=" * 70)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Resume Analyzer CLI Demo")
    parser.add_argument(
        "--resume",
        type=str,
        default=os.path.join(BASE_DIR, "data", "sample_resumes", "sample_data_scientist_resume.pdf"),
        help="Path to resume file (PDF, DOCX, TXT)"
    )
    args = parser.parse_args()
    run_cli_demo(args.resume)
