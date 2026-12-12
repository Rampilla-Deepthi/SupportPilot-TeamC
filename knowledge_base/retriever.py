from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from knowledge_base.telecom_articles import TELECOM_ARTICLES


class KnowledgeRetriever:

    def __init__(self):
        self.articles = TELECOM_ARTICLES

        self.documents = [
            (
                article["title"] + " " +
                article["category"] + " " +
                " ".join(article["keywords"]) + " " +
                article["content"]
            )
            for article in self.articles
        ]

        self.vectorizer = TfidfVectorizer(stop_words="english")

        self.document_vectors = self.vectorizer.fit_transform(
            self.documents
        )

    def retrieve(self, complaint, category=None, top_k=3, min_score=0.10):

        if not isinstance(complaint, str) or not complaint.strip():
            return []

        # Human review complaints should retrieve only TEL007
        if category == "Other / Human Review":

            for article in self.articles:
                if article["id"] == "TEL007":
                    return [{
                        "id": article["id"],
                        "category": article["category"],
                        "title": article["title"],
                        "content": article["content"],
                        "relevance_score": 1.0
                    }]

            return []

        search_text = complaint.strip()

        if category:
            search_text += " " + category

        query_vector = self.vectorizer.transform([search_text])

        scores = cosine_similarity(
            query_vector,
            self.document_vectors
        )[0]

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:

            if scores[index] < min_score:
                continue

            article = self.articles[index]

            results.append({
                "id": article["id"],
                "category": article["category"],
                "title": article["title"],
                "content": article["content"],
                "relevance_score": round(float(scores[index]), 4)
            })

            if len(results) == top_k:
                break

        return results


retriever = KnowledgeRetriever()
