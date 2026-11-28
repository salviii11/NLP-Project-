import math
from typing import Dict, List, Any
from .preprocessor import preprocess_for_vectorization

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class PurePythonTfidfEngine:
    """
    Pure-Python mathematical implementation of TF-IDF and Cosine Similarity.
    Matches Scikit-Learn TfidfVectorizer with smooth_idf=True and L2 normalization.
    """
    @staticmethod
    def _extract_ngrams(tokens: List[str]) -> List[str]:
        ngrams = list(tokens)
        for i in range(len(tokens) - 1):
            ngrams.append(f"{tokens[i]} {tokens[i+1]}")
        return ngrams

    @classmethod
    def compute_similarity(cls, doc1_tokens: List[str], doc2_tokens: List[str]) -> float:
        terms1 = cls._extract_ngrams(doc1_tokens)
        terms2 = cls._extract_ngrams(doc2_tokens)
        
        if not terms1 or not terms2:
            return 0.0

        vocab = sorted(list(set(terms1).union(set(terms2))))
        
        # Document frequencies across the 2 documents
        N = 2
        df = {}
        for term in vocab:
            count = (1 if term in terms1 else 0) + (1 if term in terms2 else 0)
            df[term] = count

        # Smooth IDF: ln((1 + N) / (1 + df)) + 1
        idf = {term: math.log((1 + N) / (1 + df[term])) + 1.0 for term in vocab}

        # Raw Term Frequencies
        def get_tfidf_vector(terms):
            tf = {}
            for t in terms:
                tf[t] = tf.get(t, 0) + 1
            
            vec = []
            for term in vocab:
                term_tf = tf.get(term, 0)
                # sublinear tf scaling: 1 + log(tf) if tf > 0 else 0
                scaled_tf = (1.0 + math.log(term_tf)) if term_tf > 0 else 0.0
                vec.append(scaled_tf * idf[term])
            
            # L2 normalization
            norm = math.sqrt(sum(x * x for x in vec))
            if norm > 0:
                vec = [x / norm for x in vec]
            return vec

        vec1 = get_tfidf_vector(terms1)
        vec2 = get_tfidf_vector(terms2)

        # Cosine similarity = dot product of L2-normalized vectors
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        return max(0.0, min(1.0, dot_product))


class JobMatcher:
    """
    Computes semantic similarity and skill gap between candidate resume and job descriptions.
    Uses TF-IDF Vectorization, Cosine Similarity, and Set-Theoretic Skill Coverage.
    """

    def __init__(self):
        if SKLEARN_AVAILABLE:
            self.vectorizer = TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
                sublinear_tf=True
            )
        else:
            self.vectorizer = None

    def calculate_cosine_similarity(self, resume_text: str, job_text: str) -> float:
        """
        Calculates cosine similarity between preprocessed resume and job description.
        """
        clean_resume = preprocess_for_vectorization(resume_text)
        clean_job = preprocess_for_vectorization(job_text)

        if not clean_resume.strip() or not clean_job.strip():
            return 0.0

        if SKLEARN_AVAILABLE:
            try:
                tfidf_matrix = self.vectorizer.fit_transform([clean_resume, clean_job])
                sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
                return float(sim)
            except Exception:
                pass

        # Pure Python fallback
        tokens1 = clean_resume.split()
        tokens2 = clean_job.split()
        return PurePythonTfidfEngine.compute_similarity(tokens1, tokens2)

    def analyze_skill_gap(
        self,
        candidate_skills: List[str],
        required_skills: List[str],
        preferred_skills: List[str]
    ) -> Dict[str, Any]:
        """
        Performs detailed set-based skill gap detection.
        """
        cand_set = {s.lower() for s in candidate_skills}
        req_set = {s.lower() for s in required_skills}
        pref_set = {s.lower() for s in preferred_skills}
        all_job_skills = req_set.union(pref_set)

        matched_required = sorted(list(cand_set.intersection(req_set)))
        missing_required = sorted(list(req_set.difference(cand_set)))

        matched_preferred = sorted(list(cand_set.intersection(pref_set)))
        missing_preferred = sorted(list(pref_set.difference(cand_set)))

        all_matched = sorted(list(cand_set.intersection(all_job_skills)))

        # Ratios
        req_ratio = len(matched_required) / len(req_set) if req_set else 1.0
        pref_ratio = len(matched_preferred) / len(pref_set) if pref_set else 1.0
        total_coverage = len(all_matched) / len(all_job_skills) if all_job_skills else 1.0

        return {
            "matched_skills": all_matched,
            "matched_required_skills": matched_required,
            "missing_required_skills": missing_required,
            "matched_preferred_skills": matched_preferred,
            "missing_preferred_skills": missing_preferred,
            "required_match_percentage": round(req_ratio * 100, 1),
            "preferred_match_percentage": round(pref_ratio * 100, 1),
            "total_skill_coverage_percentage": round(total_coverage * 100, 1)
        }

    def compute_match_score(
        self,
        resume_text: str,
        candidate_skills: List[str],
        job: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculates a comprehensive ATS score combining:
        - TF-IDF Cosine Similarity (Context & terminology match)
        - Required Skills Coverage (Essential requirement)
        - Preferred Skills Coverage (Bonus qualification)
        """
        job_description = job.get("description", "")
        required_skills = job.get("required_skills", [])
        preferred_skills = job.get("preferred_skills", [])

        # 1. Cosine Similarity (0 to 1)
        cosine_sim = self.calculate_cosine_similarity(resume_text, job_description)

        # 2. Skill Gap Analysis
        gap_analysis = self.analyze_skill_gap(candidate_skills, required_skills, preferred_skills)

        req_score = gap_analysis["required_match_percentage"] / 100.0
        pref_score = gap_analysis["preferred_match_percentage"] / 100.0

        # Weighted ATS formula: 40% Cosine Similarity + 45% Required Skills + 15% Preferred Skills
        raw_ats_score = (0.40 * cosine_sim) + (0.45 * req_score) + (0.15 * pref_score)
        
        # Scale to 0-100%
        ats_percentage = round(min(100.0, max(0.0, raw_ats_score * 100)), 1)

        # Readiness classification
        if ats_percentage >= 70:
            readiness_label = "Strong Match (Ready to Apply)"
            readiness_color = "green"
        elif ats_percentage >= 45:
            readiness_label = "Moderate Match (Bridging Required)"
            readiness_color = "orange"
        else:
            readiness_label = "Low Match (Skill Gap High)"
            readiness_color = "red"

        return {
            "job_id": job.get("id"),
            "job_title": job.get("title"),
            "category": job.get("category"),
            "ats_match_score": ats_percentage,
            "cosine_similarity": round(cosine_sim * 100, 1),
            "readiness_label": readiness_label,
            "readiness_color": readiness_color,
            "skill_gap": gap_analysis,
            "learning_resources": job.get("course_recommendations", [])
        }
