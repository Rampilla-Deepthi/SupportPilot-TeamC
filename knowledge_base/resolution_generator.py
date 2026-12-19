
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
                "Complaint Summary:\n"
                f"{complaint}\n\n"
                "Recommended Troubleshooting Steps:\n"
                "No sufficiently relevant knowledge article was found.\n\n"
                "Escalation Guidance:\n"
                "Please assign this complaint to a human support agent "
                "for further investigation."
            ),
            "sources": [],
            "generation_mode": "Human Review"
        }

    resolution = (
        "Complaint Summary:\n"
        f"{complaint}\n\n"
        "Recommended Troubleshooting Steps:\n"
    )

    for article in retrieved_articles:
        resolution += (
            f"\n{article['title']} "
            f"(Source: {article['id']})\n"
        )
        resolution += article["content"].strip() + "\n"

    resolution += (
        "\nEscalation Guidance:\n"
        "If the supplied troubleshooting information is insufficient "
        "or the issue remains unresolved, assign the ticket to the "
        "appropriate human support team for further investigation."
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

Your task is to prepare a clear recommendation for a
human support agent using ONLY the supplied knowledge articles.

STRICT GROUNDING RULES:

1. Every technical recommendation must be explicitly
   supported by the supplied articles.

2. Do not invent websites, tools, waiting periods,
   numerical values, technical settings, procedures,
   policies or troubleshooting steps.

3. Do not expand general instructions into additional
   technical instructions.

4. Do not assume symptoms that the customer has not reported.

5. Check whether each retrieved article actually applies
   to the customer's complaint.

6. If an article is unrelated or does not address the issue,
   explicitly state that it does not provide relevant guidance.
   Do not use it as evidence for a recommendation.

7. If the knowledge base does not provide specific
   troubleshooting steps, clearly state that further
   investigation is required.

8. Do not invent escalation destinations such as security,
   fraud, billing or network teams unless the supplied
   articles explicitly specify them.

9. If no escalation procedure is documented, state that
   the complaint should be referred for human investigation
   according to the organization's internal process.
   Do not invent that process.

10. Never promise a refund or claim that an issue is resolved.

11. Never request passwords, OTPs, full card numbers
    or banking credentials.

12. Do not recommend factory resets without authorization.

13. Do not claim that a troubleshooting action has
    already been performed.

14. Mention only article IDs that actually support
    the recommendations.

OUTPUT FORMATTING:

Use plain text headings without Markdown symbols.

Complaint Summary:
Briefly restate the reported complaint without assumptions.

Recommended Troubleshooting Steps:
List only relevant, supported steps.
If none are available, say so clearly.

Escalation Guidance:
Only provide documented escalation instructions.
If none are available, recommend human investigation
without inventing a specific team or procedure.

Knowledge Sources:
Mention only articles that actually support the response.
If no article applies, state that no relevant source was found.

Do not use **, ##, or other Markdown formatting markers.

Do not fill knowledge gaps with general technical knowledge.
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
