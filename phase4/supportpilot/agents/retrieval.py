from knowledge.retriever import retrieve

def run(c):
    article, c["similarity"] = retrieve(c["text"])
    c["article"] = article["title"] if article else None
    c["source_steps"] = article["steps"] if article else []
    return f"{c['article'] or 'No matching article'} ({c['similarity']:.0%})"
