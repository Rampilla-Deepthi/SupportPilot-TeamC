from knowledge_base.rag_pipeline import run_rag_pipeline
from flask import Flask, render_template, request, jsonify
from agents.orchestrator import supportpilot_orchestrator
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

    # Collect customer information
    customer_details = {
        "customer_name": request.form.get("customer_name", "").strip(),
        "customer_phone": request.form.get("customer_phone", "").strip(),
        "customer_email": request.form.get("customer_email", "").strip(),
        "service_type": request.form.get("service_type", "").strip(),
        "customer_location": request.form.get("customer_location", "").strip()
    }

    complaint = request.form.get("complaint", "").strip()

    # Validate required fields
    required_fields = {
        "Customer name": customer_details["customer_name"],
        "Mobile number": customer_details["customer_phone"],
        "Service type": customer_details["service_type"],
        "Location": customer_details["customer_location"],
        "Complaint": complaint
    }

    for field, value in required_fields.items():
        if not value:
            return jsonify({
                "success": False,
                "error": f"{field} is required."
            }), 400

    # Validate Indian mobile number
    phone_digits = "".join(
        character for character in customer_details["customer_phone"]
        if character.isdigit()
    )

    if len(phone_digits) == 12 and phone_digits.startswith("91"):
        phone_digits = phone_digits[2:]

    if len(phone_digits) != 10 or phone_digits[0] not in "6789":
        return jsonify({
            "success": False,
            "error": "Please enter a valid 10-digit mobile number."
        }), 400

    # Validate service type
    allowed_services = ["Mobile", "Broadband", "DTH", "Landline"]

    if customer_details["service_type"] not in allowed_services:
        return jsonify({
            "success": False,
            "error": "Please select a valid service type."
        }), 400

    # Classify complaint using the existing ML model
    result = classify_complaint(complaint)
    severity_result = analyze_severity(complaint)

    result["severity"] = severity_result["severity"]
    result["priority"] = severity_result["priority"]

    if not result["success"]:
        return jsonify(result), 400

    # Save complaint and customer details in SQLite
    ticket_id = save_ticket(result, customer_details)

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

@app.route("/run-agent-workflow/<int:ticket_id>", methods=["POST"])
def run_agent_workflow(ticket_id):

    # Get existing ticket
    ticket = get_ticket_by_id(ticket_id)

    if ticket is None:
        return jsonify({
            "success": False,
            "error": "Ticket not found."
        }), 404

    # Run all five agents through the Orchestrator
    result = supportpilot_orchestrator.run(
        ticket["complaint"]
    )

    if not result.get("success"):
        return jsonify(result), 500

    # Update ticket status when escalation is recommended
    if result["final_decision"] == "ESCALATE":

        update_ticket_status(ticket_id, "Escalated")

    # Do not mark a ticket resolved until email integration
    # is implemented and the required workflow is completed.

    result["ticket_id"] = ticket_id
    result["ticket_status_updated"] = (
        "Escalated"
        if result["final_decision"] == "ESCALATE"
        else ticket["ticket_status"]
    )

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
