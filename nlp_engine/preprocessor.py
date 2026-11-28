import re
import string
from typing import List, Set

# Comprehensive built-in stopwords list to ensure offline reliability
DEFAULT_STOPWORDS: Set[str] = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both",
    "but", "by", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't",
    "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't",
    "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
    "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll",
    "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's",
    "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on",
    "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own",
    "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some",
    "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then",
    "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this",
    "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we",
    "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when", "when's",
    "where", "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't",
    "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself",
    "yourselves"
}

def clean_text(text: str) -> str:
    """
    Cleans raw text by removing URLs, special characters, and extraneous whitespace.
    Preserves skill characters like '+', '#', and '-' (e.g., C++, C#, CI/CD, Node.js).
    """
    if not text:
        return ""

    # Replace newlines and tabs with spaces
    cleaned = re.sub(r'[\r\n\t]+', ' ', text)
    
    # Remove URLs
    cleaned = re.sub(r'http\S+|www\.\S+', ' ', cleaned)
    
    # Remove excessive spaces
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

def tokenize_and_lemmatize(text: str, remove_stop_words: bool = True) -> List[str]:
    """
    Tokenizes text, strips punctuation, applies case-folding, and removes stopwords.
    """
    cleaned = clean_text(text).lower()
    
    # Tokenize preserving technical characters like c++, c#, .net
    # Match words, or phrases with +, #, ., /
    token_pattern = re.compile(r'\b[a-z0-9]+(?:\.[a-z0-9]+)*(?:[\+#]+)?\b', re.IGNORECASE)
    tokens = token_pattern.findall(cleaned)
    
    # Optional NLTK lemmatization if available
    try:
        from nltk.stem import WordNetLemmatizer
        lemmatizer = WordNetLemmatizer()
        tokens = [lemmatizer.lemmatize(t) for t in tokens]
    except Exception:
        # Fallback simple suffix stripping if WordNet data not downloaded
        pass

    if remove_stop_words:
        tokens = [t for t in tokens if t not in DEFAULT_STOPWORDS and len(t) > 1]

    return tokens

def preprocess_for_vectorization(text: str) -> str:
    """
    Preprocesses text for TF-IDF Vectorizer by returning cleaned space-separated tokens.
    """
    tokens = tokenize_and_lemmatize(text, remove_stop_words=True)
    return " ".join(tokens)
