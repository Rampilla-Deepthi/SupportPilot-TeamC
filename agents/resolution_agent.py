
from knowledge_base.resolution_generator import generate_resolution


class ResolutionAgent:

    def run(self, complaint, retrieved_articles):

        # Validate complaint
        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "success": False,
                "error": "A valid complaint is required."
            }

        # Validate retrieved knowledge
        if not isinstance(retrieved_articles, list):
            return {
                "success": False,
                "error": "Retrieved articles must be a list."
            }

        # Generate resolution using the existing generator
        result = generate_resolution(
            complaint=complaint,
            retrieved_articles=retrieved_articles
        )

        return {
            "success": result["success"],
            "agent": "Resolution Agent",
            "resolution": result["resolution"],
            "sources": result["sources"],
            "generation_mode": result["generation_mode"]
        }


# Create a reusable Resolution Agent
resolution_agent = ResolutionAgent()
