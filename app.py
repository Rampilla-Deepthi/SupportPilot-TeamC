from knowledge_base.rag_pipeline import run_rag_pipeline
from flask import Flask, render_template, request, jsonify

from classifier import classify_complaint
from severity import analyze_severity
from database import (
    initialize_database,
    save_ticket,
    get_dashboard_stats,
    get_ticket_by_id,
    update_ticket_status
)

app = Flask(__name__)

# Initialize database when application starts
initialize_database()


@app.route("/")
def home():
    stats = get_dashboard_stats()
    return render_template("index.html", stats=stats)


@app.route("/classify", methods=["POST"])
def classify_ticket():

    complaint = request.form.get("complaint", "").strip()

    if not complaint:
        return jsonify({
            "success": False,
            "error": "Please enter a complaint."
        }), 400

    result = classify_complaint(complaint)
    severity_result = analyze_severity(complaint)

    result["severity"] = severity_result["severity"]
    result["priority"] = severity_result["priority"]

    if not result["success"]:
        return jsonify(result), 400

    # Save classified complaint in SQLite
    ticket_id = save_ticket(result)

    result["ticket_id"] = ticket_id

    return jsonify(result)


@app.route("/health")
def health():
    return jsonify({
        "status": "running",
        "application": "SupportPilot Telecom"
    })


@app.route("/dashboard-stats")
def dashboard_stats():
    return jsonify(get_dashboard_stats())

@app.route("/ticket/<int:ticket_id>")
def ticket_details(ticket_id):
    ticket = get_ticket_by_id(ticket_id)

    if ticket is None:
        return "Ticket not found", 404

    return render_template("ticket_details.html", ticket=ticket)
@app.route("/update-ticket-status/<int:ticket_id>", methods=["POST"])
def change_ticket_status(ticket_id):
    new_status = request.form.get("ticket_status", "")

    updated = update_ticket_status(ticket_id, new_status)

    if not updated:
        return jsonify({
            "success": False,
            "error": "Invalid status or ticket not found."
        }), 400

    return jsonify({
        "success": True,
        "ticket_id": ticket_id,
        "ticket_status": new_status
    })

@app.route("/generate-resolution/<int:ticket_id>", methods=["POST"])
def generate_ticket_resolution(ticket_id):

    ticket = get_ticket_by_id(ticket_id)

    if ticket is None:
        return jsonify({
            "success": False,
            "error": "Ticket not found."
        }), 404

    result = run_rag_pipeline(
        complaint=ticket["complaint"],
        category=ticket["category"]
    )

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
