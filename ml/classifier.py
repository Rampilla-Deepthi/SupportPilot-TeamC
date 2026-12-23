import csv
from functools import lru_cache
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA = Path(__file__).with_name("training_data.csv")

def rows():
    with DATA.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="|"))

@lru_cache(maxsize=1)
def model():
    data = rows()
    pipe = make_pipeline(TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))
    return pipe.fit([r["text"] for r in data], [r["category"] for r in data])

def classify(text):
    probabilities = model().predict_proba([text])[0]
    best = probabilities.argmax()
    return str(model().classes_[best]), float(probabilities[best])
