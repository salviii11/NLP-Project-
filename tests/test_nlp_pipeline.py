import unittest
import os
import sys

# Ensure root directory is on path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from nlp_engine.preprocessor import clean_text, tokenize_and_lemmatize
from nlp_engine.entity_recognizer import ResumeEntityExtractor
from nlp_engine.matcher import JobMatcher
from nlp_engine.recommender import JobRecommender

class TestNLPPipeline(unittest.TestCase):
    
    def setUp(self):
        self.extractor = ResumeEntityExtractor()
        self.matcher = JobMatcher()
        self.recommender = JobRecommender()
        self.sample_resume = (
            "Alex Smith\n"
            "Email: alex.smith@test.com | Phone: (555) 123-4567\n"
            "LinkedIn: linkedin.com/in/alexsmith\n"
            "Summary: Experienced Data Scientist with 3+ years experience.\n"
            "Skills: Python, Machine Learning, NLP, Natural Language Processing, SQL, Pandas, NumPy, Scikit-learn, PyTorch.\n"
            "Education: Bachelor of Science in Computer Science, GPA: 3.9 / 4.0\n"
        )

    def test_text_cleaning(self):
        dirty = "Check this URL: https://example.com/test with \n\n extra spaces!"
        cleaned = clean_text(dirty)
        self.assertNotIn("https://", cleaned)
        self.assertEqual(cleaned, "Check this URL: with extra spaces!")

    def test_tokenization_and_stopwords(self):
        tokens = tokenize_and_lemmatize("This is a simple test for NLP tokenization in Python")
        self.assertIn("nlp", tokens)
        self.assertIn("python", tokens)
        self.assertNotIn("is", tokens)
        self.assertNotIn("a", tokens)
        self.assertNotIn("for", tokens)

    def test_entity_extraction_contact(self):
        parsed = self.extractor.parse(self.sample_resume)
        self.assertEqual(parsed["email"], "alex.smith@test.com")
        self.assertEqual(parsed["phone"], "(555) 123-4567")
        self.assertTrue("linkedin.com/in/alexsmith" in (parsed["linkedin"] or ""))

    def test_skill_extraction(self):
        skills_data = self.extractor.extract_skills(self.sample_resume)
        skills = skills_data["skills_list"]
        self.assertIn("python", skills)
        self.assertIn("machine learning", skills)
        self.assertIn("nlp", skills)
        self.assertIn("sql", skills)
        self.assertIn("pytorch", skills)

    def test_cosine_similarity(self):
        doc1 = "Python machine learning and natural language processing pipelines"
        doc2 = "Looking for a Python developer with machine learning and NLP knowledge"
        sim = self.matcher.calculate_cosine_similarity(doc1, doc2)
        self.assertGreater(sim, 0.15)
        self.assertLessEqual(sim, 1.0)

    def test_skill_gap_analysis(self):
        candidate_skills = ["python", "machine learning", "sql"]
        required = ["python", "machine learning", "docker", "aws"]
        preferred = ["git"]
        gap = self.matcher.analyze_skill_gap(candidate_skills, required, preferred)
        self.assertEqual(gap["matched_required_skills"], ["machine learning", "python"])
        self.assertEqual(gap["missing_required_skills"], ["aws", "docker"])
        self.assertEqual(gap["required_match_percentage"], 50.0)

    def test_job_recommendation_ranking(self):
        parsed = self.extractor.parse(self.sample_resume)
        results = self.recommender.evaluate_all_jobs(self.sample_resume, parsed["skills"])
        self.assertTrue(len(results) > 0)
        # Highest match should logically be Data Scientist / NLP
        top_job = results[0]
        self.assertIn("Data Scientist", top_job["job_title"])
        self.assertGreater(top_job["ats_match_score"], 40.0)

if __name__ == "__main__":
    unittest.main()
