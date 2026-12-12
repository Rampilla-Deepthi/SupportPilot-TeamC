from knowledge_base.retriever import retriever
from knowledge_base.context_builder import build_context
from knowledge_base.resolution_generator import generate_resolution


def run_rag_pipeline(complaint, category=None):

    # Step 1: Validate complaint
    if not isinstance(complaint, str) or not complaint.strip():
        return {
            "success": False,
            "error": "A valid customer complaint is required."
        }

    # Step 2: Retrieve relevant knowledge articles
    retrieved_articles = retriever.retrieve(
        complaint=complaint,
        category=category,
        top_k=3
    )

    # Step 3: Build context from retrieved articles
    context = build_context(retrieved_articles)

    # Step 4: Generate troubleshooting resolution
    result = generate_resolution(
        complaint=complaint,
        retrieved_articles=retrieved_articles
    )

    # Step 5: Return complete pipeline result
    return {
        "success": result["success"],
        "complaint": complaint,
        "category": category,
        "retrieved_count": len(retrieved_articles),
        "retrieved_articles": retrieved_articles,
        "context": context,
        "resolution": result["resolution"],
        "sources": result["sources"],
        "generation_mode": result["generation_mode"]
    }
