def build_context(retrieved_articles):

    if not retrieved_articles:
        return "No relevant knowledge articles were found."

    context = []

    for article in retrieved_articles:

        context.append(
            f"""
Knowledge Article ID: {article['id']}
Category: {article['category']}
Title: {article['title']}
Relevance Score: {article['relevance_score']}

Troubleshooting Information:
{article['content']}
"""
        )

    return "\n".join(context)
