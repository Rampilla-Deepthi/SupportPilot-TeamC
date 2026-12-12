import os
from dotenv import load_dotenv

load_dotenv()

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def generate_fallback_resolution(complaint, retrieved_articles):

    if not retrieved_articles:
        return {
            "success": False,
            "resolution": (
                "No sufficiently relevant knowledge article was found. "
                "Please assign this ticket to a human support agent."
            ),
            "sources": [],
            "generation_mode": "Human Review"
        }

    resolution = f"Customer Complaint:\n{complaint}\n\n"
    resolution += "Recommended Troubleshooting Steps:\n"

    for article in retrieved_articles:
        resolution += (
            f"\n{article['title']} "
            f"(Source: {article['id']})\n"
        )
        resolution += article["content"].strip() + "\n"

    resolution += (
        "\nIf these steps do not resolve the issue, "
        "escalate the ticket to the appropriate support team."
    )

    return {
        "success": True,
        "resolution": resolution,
        "sources": [
            {
                "id": article["id"],
                "title": article["title"],
                "relevance_score": article["relevance_score"]
            }
            for article in retrieved_articles
        ],
        "generation_mode": "Knowledge-Based Fallback"
    }


def generate_resolution(complaint, retrieved_articles):

    if not retrieved_articles:
        return generate_fallback_resolution(
            complaint, retrieved_articles
        )

    # Unclear complaints must always go to human review.
    if any(
        article["id"] == "TEL007"
        for article in retrieved_articles
    ):
        result = generate_fallback_resolution(
            complaint, retrieved_articles
        )
        result["generation_mode"] = (
            "Human Review - Knowledge-Based Fallback"
        )
        return result

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return generate_fallback_resolution(
            complaint, retrieved_articles
        )

    try:
        from groq import Groq

        client = Groq(
            api_key=api_key,
            timeout=30.0,
            max_retries=1
        )

        knowledge_context = ""

        for article in retrieved_articles:
            knowledge_context += (
                f"\nArticle ID: {article['id']}\n"
                f"Category: {article['category']}\n"
                f"Title: {article['title']}\n"
                f"Content:\n{article['content']}\n"
            )

        messages = [
            {
                "role": "system",
                "content": """
You are a telecom support resolution assistant.

Generate troubleshooting recommendations for a human
support agent using ONLY the supplied knowledge articles.

STRICT GROUNDING RULES:

1. Every technical recommendation must be explicitly
   supported by the supplied articles.

2. Do not invent websites, tools, waiting periods,
   numerical values, technical settings, procedures,
   policies or troubleshooting steps.

3. Do not expand a general instruction into additional
   technical instructions.

4. Do not assume symptoms that the customer has not reported.

5. If the articles do not contain enough information,
   clearly state that further investigation is required.

6. Never promise a refund or claim that an issue is resolved.

7. Never request passwords, OTPs, full card numbers
   or banking credentials.

8. Do not recommend factory resets without authorization.

9. Do not treat retrieved information as proof that
   a troubleshooting action has already been performed.

10. Mention only the article IDs that actually support
    the recommendations you provide.

OUTPUT FORMAT:

Complaint Summary:
Briefly restate the reported complaint without adding assumptions.

Recommended Troubleshooting Steps:
List only the supported steps from the supplied articles.

Escalation Guidance:
Explain when escalation is appropriate according to the articles.

Knowledge Sources:
Mention the article IDs used.

If the knowledge is insufficient, clearly say so.
Do not fill gaps with general technical knowledge.
"""
            },
            {
                "role": "user",
                "content": (
                    f"Customer complaint:\n{complaint}\n\n"
                    f"Retrieved knowledge articles:\n"
                    f"{knowledge_context}\n\n"
                    "Generate a grounded support recommendation."
                )
            }
        ]

        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_completion_tokens=1200
        )

        generated_text = (
            completion.choices[0].message.content or ""
        ).strip()

        if not generated_text:
            raise ValueError("Groq returned an empty response.")

        return {
            "success": True,
            "resolution": generated_text,
            "sources": [
                {
                    "id": article["id"],
                    "title": article["title"],
                    "relevance_score": article["relevance_score"]
                }
                for article in retrieved_articles
            ],
            "generation_mode": "Groq LLM"
        }

    except Exception:
        return generate_fallback_resolution(
            complaint, retrieved_articles
        )
