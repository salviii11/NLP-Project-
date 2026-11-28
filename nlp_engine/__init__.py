"""
NLP Engine for Intelligent Resume Analyzer and Job Recommendation System.
Contains modules for document extraction, text preprocessing, entity recognition,
similarity matching, and job recommendation.
"""

from .extractor import extract_text_from_file
from .preprocessor import clean_text, tokenize_and_lemmatize
from .entity_recognizer import ResumeEntityExtractor
from .matcher import JobMatcher
from .recommender import JobRecommender

__all__ = [
    "extract_text_from_file",
    "clean_text",
    "tokenize_and_lemmatize",
    "ResumeEntityExtractor",
    "JobMatcher",
    "JobRecommender",
]
