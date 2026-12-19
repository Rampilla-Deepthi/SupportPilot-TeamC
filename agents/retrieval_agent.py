
from knowledge_base.retriever import retriever


class RetrievalAgent:

    def run(self, complaint, category=None):

        # Validate the complaint
        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "success": False,
                "error": "A valid complaint is required."
            }

        # Retrieve relevant knowledge articles
        articles = retriever.retrieve(
            complaint=complaint,
            category=category,
            top_k=3
        )

        # Get the highest relevance score
        retrieval_score = 0.0

        if articles:
            retrieval_score = max(
                article["relevance_score"]
                for article in articles
            )

        return {
            "success": True,
            "agent": "Retrieval Agent",
            "retrieved_count": len(articles),
            "retrieved_articles": articles,
            "retrieval_score": round(retrieval_score * 100, 2)
        }


# Create a reusable Retrieval Agent
retrieval_agent = RetrievalAgent()
