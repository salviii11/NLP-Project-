import os
import re
import json
from typing import Dict, List, Any, Optional

class ResumeEntityExtractor:
    """
    Extracts structured entities from unstructured resume text:
    - Contact Information (Email, Phone, LinkedIn, GitHub)
    - Candidate Name
    - Categorized Technical & Soft Skills
    - Education (Degrees, GPA)
    - Experience Years
    """

    def __init__(self, taxonomy_path: Optional[str] = None):
        if taxonomy_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            taxonomy_path = os.path.join(base_dir, "data", "skills_taxonomy.json")
            
        self.skills_taxonomy = self._load_taxonomy(taxonomy_path)
        # Flatten all skills and sort descending by length so multi-word matches take precedence
        self.all_skills = []
        for category, skills in self.skills_taxonomy.items():
            for skill in skills:
                self.all_skills.append((skill.lower(), category))
        self.all_skills.sort(key=lambda x: len(x[0]), reverse=True)

    def _load_taxonomy(self, path: str) -> Dict[str, List[str]]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "programming_languages": ["python", "java", "c++", "c", "javascript", "typescript", "sql"],
            "machine_learning_and_ai": ["machine learning", "nlp", "deep learning", "tensorflow", "pytorch", "pandas"],
            "web_development": ["html", "css", "react", "node.js", "django", "flask", "fastapi"],
            "cloud_and_devops": ["aws", "docker", "kubernetes", "git", "linux"]
        }

    def extract_email(self, text: str) -> Optional[str]:
        pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
        matches = re.findall(pattern, text)
        return matches[0] if matches else None

    def extract_phone(self, text: str) -> Optional[str]:
        pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        matches = re.findall(pattern, text)
        return matches[0] if matches else None

    def extract_links(self, text: str) -> Dict[str, Optional[str]]:
        linkedin_match = re.search(r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9-_]+', text, re.IGNORECASE)
        github_match = re.search(r'(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9-_]+', text, re.IGNORECASE)
        
        return {
            "linkedin": linkedin_match.group(0) if linkedin_match else None,
            "github": github_match.group(0) if github_match else None
        }

    def extract_name(self, text: str) -> str:
        """
        Extracts candidate name by analyzing the first few non-empty lines of the resume.
        """
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        blacklisted_words = {
            "resume", "curriculum", "vitae", "cv", "page", "profile", "contact",
            "summary", "experience", "education", "skills", "projects", "objective"
        }
        
        for line in lines[:5]:
            # Clean non-alpha except spaces
            clean_line = re.sub(r'[^a-zA-Z\s]', '', line).strip()
            words = clean_line.split()
            if 2 <= len(words) <= 4:
                if not any(w.lower() in blacklisted_words for w in words):
                    # Check if capitalized words
                    if all(w[0].isupper() for w in words if w):
                        return clean_line
        
        # Fallback to first line if reasonably short
        if lines:
            first_line = lines[0].split("|")[0].strip()
            if len(first_line.split()) <= 4:
                return first_line
        return "Candidate"

    def extract_skills(self, text: str) -> Dict[str, Any]:
        """
        Matches text against the skill taxonomy. Returns both a list of unique skills
        and a categorized breakdown.
        """
        normalized_text = " " + text.lower() + " "
        found_skills = set()
        categorized_skills: Dict[str, List[str]] = {cat: [] for cat in self.skills_taxonomy.keys()}

        # Match multi-word and single-word skills with word-boundary awareness
        for skill, category in self.all_skills:
            # Escape regex special characters (e.g. c++, c#, .net)
            escaped_skill = re.escape(skill)
            # Use lookbehind/lookahead or boundary to prevent matching substrings (e.g., 'c' in 'cat')
            pattern = rf'(?<![a-zA-Z0-9_]){escaped_skill}(?![a-zA-Z0-9_])'
            if re.search(pattern, normalized_text):
                if skill not in found_skills:
                    found_skills.add(skill)
                    categorized_skills[category].append(skill)

        # Remove empty categories
        categorized_skills = {k: v for k, v in categorized_skills.items() if v}

        return {
            "total_skills_count": len(found_skills),
            "skills_list": sorted(list(found_skills)),
            "categorized_skills": categorized_skills
        }

    def extract_education(self, text: str) -> List[Dict[str, str]]:
        degree_patterns = [
            (r'\b(b\.?tech|b\.?e\.?|bachelor of technology|bachelor of engineering)\b', "Bachelor of Technology / Engineering"),
            (r'\b(b\.?s\.?|b\.?sc\.?|bachelor of science)\b', "Bachelor of Science"),
            (r'\b(m\.?tech|m\.?e\.?|master of technology)\b', "Master of Technology"),
            (r'\b(m\.?s\.?|m\.?sc\.?|master of science)\b', "Master of Science"),
            (r'\b(m\.?b\.?a\.?|master of business administration)\b', "MBA"),
            (r'\b(b\.?c\.?a\.?|m\.?c\.?a\.?)\b', "Computer Applications Degree"),
            (r'\b(ph\.?d\.?|doctor of philosophy)\b', "Doctorate (Ph.D.)")
        ]

        found_degrees = []
        for pattern, degree_label in degree_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found_degrees.append({"degree": degree_label})

        # GPA detection
        gpa_match = re.search(r'\b(?:gpa|cgpa|score)[:\s]*([0-9]+(?:\.[0-9]+)?(?:\s*/\s*[0-9]+(?:\.[0-9]+)?)?)', text, re.IGNORECASE)
        gpa_val = gpa_match.group(1) if gpa_match else "Not specified"

        return {
            "degrees": found_degrees,
            "detected_gpa": gpa_val
        }

    def extract_experience_years(self, text: str) -> str:
        exp_pattern = re.search(r'(\d+(?:\.\d+)?)\s*(?:\+|plus)?\s*(?:years?|yrs?)(?:\s+of)?\s+experience', text, re.IGNORECASE)
        if exp_pattern:
            return f"{exp_pattern.group(1)}+ years"
        
        # Check for year ranges e.g. 2021 – Present or 2019 - 2023
        year_ranges = re.findall(r'\b(20[0-2][0-9])\s*[-–—to]+\s*(present|current|20[0-2][0-9])\b', text, re.IGNORECASE)
        if year_ranges:
            return f"Approx. {len(year_ranges)} positions / tenure recorded"
        
        return "Entry Level / Academic"

    def parse(self, raw_text: str) -> Dict[str, Any]:
        """
        Orchestrates full entity extraction on the raw text.
        """
        skills_data = self.extract_skills(raw_text)
        links = self.extract_links(raw_text)
        
        return {
            "name": self.extract_name(raw_text),
            "email": self.extract_email(raw_text),
            "phone": self.extract_phone(raw_text),
            "linkedin": links.get("linkedin"),
            "github": links.get("github"),
            "education": self.extract_education(raw_text),
            "experience": self.extract_experience_years(raw_text),
            "skills": skills_data["skills_list"],
            "total_skills": skills_data["total_skills_count"],
            "categorized_skills": skills_data["categorized_skills"],
            "raw_text_length": len(raw_text)
        }
