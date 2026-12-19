import re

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

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        self.document_vectors = self.vectorizer.fit_transform(
            self.documents
        )

    @staticmethod
    def find_keyword_matches(complaint, keywords):

        complaint = complaint.lower()
        matches = []

        for keyword in keywords:

            escaped = re.escape(keyword.lower())
            escaped = escaped.replace(r"\ ", r"\s+")

            pattern = r"(?<!\w)" + escaped + r"(?!\w)"

            if re.search(pattern, complaint):
                matches.append(keyword)

        return matches

    def retrieve(
        self,
        complaint,
        category=None,
        top_k=3,
        min_score=0.12
    ):

        if not isinstance(complaint, str) or not complaint.strip():
            return []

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

        query_vector = self.vectorizer.transform([complaint])

        similarity_scores = cosine_similarity(
            query_vector,
            self.document_vectors
        )[0]

        results = []

        for index, article in enumerate(self.articles):

            matches = self.find_keyword_matches(
                complaint,
                article["keywords"]
            )

            complaint_lower = complaint.lower()

            mobile_terms = [
                "mobile", "call drop", "call drops",
                "dropped calls", "voice call",
                "mobile signal", "mobile coverage",
                "poor signal", "weak signal"
            ]

            broadband_terms = [
                "broadband", "router", "modem",
                "wifi", "wi-fi", "internet connection"
            ]

            is_mobile_issue = any(
                term in complaint_lower for term in mobile_terms
            )

            is_broadband_issue = any(
                term in complaint_lower for term in broadband_terms
            )

            if is_mobile_issue and article["id"] in ["TEL001", "TEL006"]:
                continue

            if is_broadband_issue and article["id"] == "TEL008":
                continue

            keyword_score = min(
                len(matches) / 2,
                1.0
            )

            similarity_score = float(similarity_scores[index])

            # Combine text similarity and direct keyword matches.
            final_score = (
                0.65 * similarity_score +
                0.35 * keyword_score
            )

            # Category is supporting evidence, not the main signal.
            if category and article["category"] == category:
                final_score += 0.03

            final_score = min(final_score, 1.0)

            # Avoid returning unrelated articles just because
            # they have a similar general category.
            if not matches and similarity_score < 0.15:
                continue

            if final_score < min_score:
                continue

            results.append({
                "id": article["id"],
                "category": article["category"],
                "title": article["title"],
                "content": article["content"],
                "relevance_score": round(final_score, 4)
            })

        results.sort(
            key=lambda item: item["relevance_score"],
            reverse=True
        )

        return results[:top_k]


retriever = KnowledgeRetriever()
