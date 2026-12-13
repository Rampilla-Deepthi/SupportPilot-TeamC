import json
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify

from classifier import classify_complaint
from severity import analyze_severity
from agents import SupportPilot
from jira_service import JiraService
from email_service import EmailService
from database import (
    initialize_database, save_ticket, get_dashboard_stats,
    get_ticket_by_id, update_ticket_status
)

load_dotenv(Path(__file__).resolve().parent / ".env")
app = Flask(__name__)
ALLOWED_STATUSES = {"open", "in_progress", "resolved", "escalated"}
initialize_database()

support_pilot = SupportPilot()
jira_service = JiraService()
email_service = EmailService()

def _get_input_value(key: str, default: str = "") -> str:
    if request.form and key in request.form:
        value = request.form.get(key, default)
    else:
        value = (request.get_json(silent=True) or {}).get(key, default)
    return value.strip() if isinstance(value, str) else default

def _priority_for_jira(priority):
    return {"P1": "Highest", "P2": "High", "P3": "Medium", "P4": "Low"}.get(priority, "High")

@app.route("/")
def home():
    return render_template(
        "index.html", stats=get_dashboard_stats(),
        jira_configured=jira_service.configured,
        email_configured=email_service.configured
    )

@app.route("/classify", methods=["POST"])
def classify_ticket():
    complaint = _get_input_value("complaint")
    user_email = _get_input_value("email")
    if not complaint:
        return jsonify({"success": False, "error": "Please enter a complaint."}), 400

    classification = classify_complaint(complaint)
    if not isinstance(classification, dict) or not classification.get("success"):
        message = classification.get("error", "Unable to classify complaint.") if isinstance(classification, dict) else "Unable to classify complaint."
        return jsonify({"success": False, "error": message}), 400

    severity_result = analyze_severity(complaint)
    workflow = support_pilot.process_ticket(complaint, classification)
    validation = workflow["validation"]
    workflow_status = validation["status"]
    priority = severity_result.get("priority", "P4")

    result = {
        **classification,
        "severity": severity_result.get("severity", "Low"),
        "priority": priority,
        "diagnosis": workflow["diagnosis"],
        "retrieval": {
            "article": workflow["retrieval"]["article"],
            "similarity": round(workflow["retrieval"]["similarity"] * 100, 2)
        },
        "resolution": workflow["resolution"],
        "validation": validation,
        "workflow_status": workflow_status,
        "activity": workflow["activity"],
        "jira": None,
        "email": None
    }

    # High-confidence cases are marked resolved and emailed when an address is supplied.
    if workflow_status == "AUTO_RESOLVE":
        ticket_status = "Resolved"
        if user_email:
            body = (
                workflow["resolution"]["response"] + "\\n\\n" +
                "\\n".join(f"{i + 1}. {step}" for i, step in enumerate(workflow["resolution"]["steps"])) +
                f"\\n\\nResolution confidence: {validation['confidence']}%\\n\\nRegards,\\nSupportPilot AI"
            )
            result["email"] = email_service.send_email(user_email, "SupportPilot - Support Ticket Resolution", body)
        else:
            result["email"] = {"success": False, "configured": email_service.configured,
                               "message": "No user email supplied; resolution email was not sent."}
    else:
        ticket_status = "Escalated"
        jira_description = (
            f"Customer complaint: {complaint}\\n\\n"
            f"AI diagnosis: {workflow['diagnosis']['diagnosis']}\\n"
            f"Category: {workflow['diagnosis']['category']}\\n"
            f"Resolution confidence: {validation['confidence']}%\\n"
            f"Retrieved article: {workflow['retrieval']['article']['title']}\\n\\n"
            f"Suggested troubleshooting steps:\\n" +
            "\\n".join(f"{i + 1}. {step}" for i, step in enumerate(workflow["resolution"]["steps"]))
        )
        result["jira"] = jira_service.create_ticket(
            summary=f"SupportPilot escalation: {workflow['diagnosis']['category']}",
            description=jira_description,
            priority=_priority_for_jira(priority)
        )

    # Persist the workflow and integration outcomes with the original ticket.
    db_result = {
        **classification,
        "severity": result["severity"],
        "priority": priority,
        "ticket_status": ticket_status,
        "workflow_confidence": validation["confidence"],
        "workflow_status": workflow_status,
        "diagnosis": workflow["diagnosis"]["diagnosis"],
        "knowledge_article": workflow["retrieval"]["article"]["title"],
        "resolution_steps": json.dumps(workflow["resolution"]["steps"]),
        "jira_key": (result["jira"] or {}).get("ticket_id"),
        "jira_url": (result["jira"] or {}).get("url"),
        "jira_message": (result["jira"] or {}).get("message"),
        "email_status": ("Sent" if result["email"] and result["email"].get("success") else "Not sent"),
        "email_message": (result["email"] or {}).get("message")
    }
    ticket_id = save_ticket(db_result)
    result["ticket_id"] = ticket_id
    result["ticket_status"] = ticket_status
    result["success"] = True
    return jsonify(result), 200

@app.route("/health")
def health():
    return jsonify({"status": "running", "application": "SupportPilot Telecom", "milestone": 3}), 200

@app.route("/dashboard-stats")
def dashboard_stats():
    return jsonify(get_dashboard_stats()), 200

@app.route("/ticket/<int:ticket_id>")
def ticket_details(ticket_id):
    ticket = get_ticket_by_id(ticket_id)
    if ticket is None:
        return jsonify({"success": False, "error": "Ticket not found."}), 404
    try:
        ticket["resolution_steps_list"] = json.loads(ticket.get("resolution_steps") or "[]")
    except (TypeError, json.JSONDecodeError):
        ticket["resolution_steps_list"] = []
    return render_template("ticket_details.html", ticket=ticket)

@app.route("/update-ticket-status/<int:ticket_id>", methods=["POST"])
def change_ticket_status(ticket_id):
    new_status = _get_input_value("ticket_status").lower()
    if new_status not in ALLOWED_STATUSES:
        return jsonify({"success": False, "error": "Invalid ticket status."}), 400
    updated = update_ticket_status(ticket_id, new_status)
    if not updated:
        return jsonify({"success": False, "error": "Ticket not found or status could not be updated."}), 404
    canonical_status = {
        "open": "Open", "in_progress": "In Progress",
        "resolved": "Resolved", "escalated": "Escalated"
    }[new_status]
    return jsonify({"success": True, "ticket_id": ticket_id, "ticket_status": canonical_status}), 200

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
