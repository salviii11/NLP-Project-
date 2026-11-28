import os
import json
from typing import Dict, List, Any, Optional
from .matcher import JobMatcher

class JobRecommender:
    """
    Ranks benchmark job positions for a given candidate resume and generates
    personalized upskilling recommendations.
    """

    def __init__(self, job_db_path: Optional[str] = None):
        if job_db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            job_db_path = os.path.join(base_dir, "data", "job_descriptions.json")
            
        self.jobs = self._load_job_db(job_db_path)
        self.matcher = JobMatcher()

    def _load_job_db(self, path: str) -> List[Dict[str, Any]]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def get_all_jobs(self) -> List[Dict[str, Any]]:
        return self.jobs

    def evaluate_all_jobs(
        self,
        resume_text: str,
        candidate_skills: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Ranks all database jobs against the resume.
        """
        results = []
        for job in self.jobs:
            score_data = self.matcher.compute_match_score(resume_text, candidate_skills, job)
            results.append(score_data)

        # Sort descending by ATS Match Score
        results.sort(key=lambda x: x["ats_match_score"], reverse=True)
        return results

    def evaluate_custom_job(
        self,
        resume_text: str,
        candidate_skills: List[str],
        custom_job_title: str,
        custom_job_desc: str,
        custom_required_skills: List[str],
        custom_preferred_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Evaluates a candidate resume against a user-pasted custom job description.
        """
        custom_job = {
            "id": "custom_job",
            "title": custom_job_title or "Target Role",
            "category": "Custom Job",
            "description": custom_job_desc,
            "required_skills": custom_required_skills,
            "preferred_skills": custom_preferred_skills or [],
            "course_recommendations": []
        }
        return self.matcher.compute_match_score(resume_text, candidate_skills, custom_job)
