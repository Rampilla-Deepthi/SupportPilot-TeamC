"""Specialized agents and orchestration for SupportPilot Milestone 3."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

KNOWLEDGE_PATH = Path(__file__).resolve().parent / "knowledge_base" / "knowledge.json"

DEFAULT_KNOWLEDGE = [
    {"id": 1, "title": "Network Connectivity Troubleshooting", "category": "Network Connectivity",
     "content": "Check whether the modem or router has power. Inspect network cables and indicator lights. Restart the router and wait for it to reconnect. Check for a local service outage. Test the connection on another device. If connectivity is still unavailable, record the modem status and escalate to the network support team."},
    {"id": 2, "title": "Billing and Payment Issues", "category": "Billing & Payments",
     "content": "Review the latest invoice and itemized charges. Compare the billed plan with the subscribed plan. Check payment transaction status and reference number. Avoid making a duplicate payment while a transaction is pending. Contact the billing team with the invoice and transaction details if the discrepancy remains."},
    {"id": 3, "title": "Slow Internet Speed", "category": "Internet Speed",
     "content": "Run a speed test near the router. Restart the router. Disconnect unused devices and pause large downloads. Test using a wired connection where possible. Compare the measured speed with the subscribed plan. If speed remains below the plan, share speed-test results with network support."},
    {"id": 4, "title": "Data Usage and Data Cap", "category": "Data Caps & Usage",
     "content": "Check current data usage in the customer account portal. Review the billing cycle and data allowance. Check connected devices and background downloads. Secure the Wi-Fi network and update its password if unknown devices are present. Contact the data usage team if recorded usage appears incorrect."},
    {"id": 5, "title": "Customer Service and Account Support", "category": "Customer Service",
     "content": "Confirm the registered contact details and account number. Record the previous interaction or reference number. Clearly document the requested change and any error message. Verify account ownership before sharing account information. Route unresolved account requests to the customer care team."},
    {"id": 6, "title": "General Telecom Service Troubleshooting", "category": "Other / Human Review",
     "content": "Record the affected service, location, device and time the issue started. Restart the affected device if safe to do so. Check for a service announcement or outage. Capture any error messages and steps already attempted. Escalate to technical support when the issue cannot be identified from the available information."}
]

def load_knowledge_base(path=KNOWLEDGE_PATH):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DEFAULT_KNOWLEDGE, indent=2), encoding="utf-8")
    with path.open(encoding="utf-8") as handle:
        articles = json.load(handle)
    if not isinstance(articles, list) or not articles:
        articles = DEFAULT_KNOWLEDGE
    valid_articles = [
        article for article in articles
        if isinstance(article, dict) and str(article.get("content", "")).strip()
    ]
    return valid_articles or DEFAULT_KNOWLEDGE

class DiagnosisAgent:
    def analyze(self, complaint, classification):
        return {
            "category": classification.get("category", "Other / Human Review"),
            "diagnosis": f"Ticket classified as {classification.get('category', 'Other / Human Review')}",
            "confidence": max(0.0, min(1.0, float(classification.get("confidence", 0)) / 100)),
            "reason": "Category and initial confidence supplied by the telecom complaint classifier."
        }

class RetrievalAgent:
    def __init__(self, articles=None):
        self.articles = articles if articles is not None else load_knowledge_base()
        self.documents = [
            f"{a.get('title', '')} {a.get('category', '')} {a.get('content', '')}".strip()
            for a in self.articles
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        try:
            self.matrix = self.vectorizer.fit_transform(self.documents)
        except ValueError:
            self.articles = DEFAULT_KNOWLEDGE
            self.documents = [f"{a['title']} {a['category']} {a['content']}" for a in self.articles]
            self.matrix = self.vectorizer.fit_transform(self.documents)

    def search(self, query):
        if not isinstance(query, str) or not query.strip():
            query = "general telecom service support"
        vector = self.vectorizer.transform([query])
        scores = cosine_similarity(vector, self.matrix)[0]
        index = int(scores.argmax())
        return {"article": self.articles[index], "similarity": float(scores[index])}

class ResolutionAgent:
    def generate(self, diagnosis, article):
        content = article.get("content", "")
        steps = [part.strip().rstrip(".") + "." for part in content.split(".") if part.strip()]
        response = (
            f"We reviewed your {diagnosis['category'].lower()} complaint. "
            f"The following guidance is based on our knowledge article: {article.get('title', 'Support guidance')}."
        )
        return {"response": response, "steps": steps, "article_title": article.get("title", "")}

class ValidationAgent:
    THRESHOLD = 70.0

    def validate(self, diagnosis_confidence, retrieval_similarity, number_of_steps):
        completeness = min(number_of_steps / 6, 1.0)
        confidence = round((diagnosis_confidence * 0.40 + retrieval_similarity * 0.40 + completeness * 0.20) * 100, 2)
        return {
            "confidence": confidence,
            "completeness": round(completeness * 100, 2),
            "threshold": self.THRESHOLD,
            "status": "AUTO_RESOLVE" if confidence >= self.THRESHOLD else "ESCALATE"
        }

class EscalationAgent:
    def should_escalate(self, validation):
        return validation.get("status") == "ESCALATE"

class SupportPilot:
    def __init__(self):
        self.diagnosis_agent = DiagnosisAgent()
        self.retrieval_agent = RetrievalAgent()
        self.resolution_agent = ResolutionAgent()
        self.validation_agent = ValidationAgent()
        self.escalation_agent = EscalationAgent()

    def process_ticket(self, complaint, classification):
        diagnosis = self.diagnosis_agent.analyze(complaint, classification)
        retrieval = self.retrieval_agent.search(complaint)
        resolution = self.resolution_agent.generate(diagnosis, retrieval["article"])
        validation = self.validation_agent.validate(
            diagnosis["confidence"], retrieval["similarity"], len(resolution["steps"])
        )
        return {
            "diagnosis": diagnosis,
            "retrieval": retrieval,
            "resolution": resolution,
            "validation": validation,
            "escalation": self.escalation_agent.should_escalate(validation),
            "activity": [
                f"Diagnosis Agent: identified {diagnosis['category']}.",
                f"Retrieval Agent: matched {retrieval['article']['title']} ({retrieval['similarity']:.2f}).",
                f"Resolution Agent: generated {len(resolution['steps'])} troubleshooting steps.",
                f"Validation Agent: confidence {validation['confidence']}%; {validation['status']}."
            ]
        }
