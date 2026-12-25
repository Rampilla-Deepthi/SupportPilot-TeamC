import json
from functools import lru_cache
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from ml.classifier import rows

ARTICLES = json.loads(Path(__file__).with_name("articles.json").read_text(encoding="utf-8"))

@lru_cache(maxsize=1)
def index():
    data = rows()
    vectorizer = TfidfVectorizer(stop_words="english")
    return data, vectorizer, vectorizer.fit_transform([r["text"] for r in data])

def retrieve(text):
    """Best cosine match between the complaint and each article's symptom phrases."""
    data, vectorizer, matrix = index()
    scores = cosine_similarity(vectorizer.transform([text]), matrix)[0]
    best = scores.argmax()
    score = min(float(scores[best]), 1.0)
    if score == 0:
        return None, 0.0
    return ARTICLES[data[best]["category"]], score
