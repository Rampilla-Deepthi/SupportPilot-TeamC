
import traceback
import time
from datetime import datetime, timedelta
from functools import wraps
from collections import Counter

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import (
    initialize_database,
    save_ticket,
    get_all_tickets,
    get_ticket_by_id,
    get_ticket_queue,
    get_dashboard_stats,
    get_analytics_stats,
    get_escalated_tickets,
    update_ticket_status,
    update_resolution_details,
    update_escalation_details,
    update_ticket_metrics,
    get_sla_monitoring_data,
    get_sla_stats,
    mark_first_response,
    refresh_sla_statuses,
    create_user,
    get_user_by_email,
    get_user_by_id
)

from classifier import classify_complaint
from severity import analyze_severity
from knowledge_base.rag_pipeline import run_rag_pipeline
from agents.orchestrator import supportpilot_orchestrator


# =========================================================
# FLASK CONFIGURATION
# =========================================================

app = Flask(__name__)

app.secret_key = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_KEY"

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

initialize_database()


# =========================================================
# AUTHENTICATION DECORATOR
# =========================================================

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))

        return func(*args, **kwargs)

    return wrapper


# =========================================================
# COMMON HELPERS
# =========================================================

def to_dict(value):

    if value is None:
        return {}

    if isinstance(value, dict):
        return value

    if hasattr(value, "to_dict"):
        return value.to_dict()

    if hasattr(value, "__dict__"):
        return vars(value)

    return {}


def normalize_result(result):

    if isinstance(result, dict):
        return result

    if isinstance(result, str):
        return {"result": result}

    return to_dict(result)


def get_classification_result(complaint):

    result = classify_complaint(complaint)

    result = normalize_result(result)

    category = (
        result.get("category")
        or result.get("predicted_category")
        or result.get("classification")
        or "General"
    )

    confidence = result.get("confidence", 0)

    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0

    if confidence > 1:
        confidence = confidence / 100

    confidence = max(0, min(confidence, 1))

    return category, confidence, result


def get_priority_result(complaint, category):

    result = analyze_severity(complaint)

    result = normalize_result(result)

    priority = (
        result.get("priority")
        or result.get("severity")
        or result.get("level")
        or "Medium"
    )

    priority = str(priority).title()

    if priority not in ["Critical", "High", "Medium", "Low"]:
        priority = "Medium"

    return priority, result


def get_ticket_date(ticket):

    value = ticket.get("created_at")

    if not value:
        return None

    try:
        return datetime.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


def get_remaining_time(deadline):

    if not deadline:
        return None

    try:
        end = datetime.fromisoformat(str(deadline))
        remaining = (end - datetime.now()).total_seconds()

        return int(remaining)

    except (ValueError, TypeError):
        return None


def create_dashboard_chart_data(tickets):

    daily_data = {}

    for ticket in tickets:

        created = get_ticket_date(ticket)

        if not created:
            continue

        day = created.strftime("%Y-%m-%d")

        if day not in daily_data:
            daily_data[day] = {
                "total": 0,
                "resolved": 0
            }

        daily_data[day]["total"] += 1

        if str(ticket.get("status", "")).lower() == "resolved":
            daily_data[day]["resolved"] += 1

    dates = sorted(daily_data.keys())

    return {
        "labels": dates,
        "total": [
            daily_data[day]["total"]
            for day in dates
        ],
        "resolved": [
            daily_data[day]["resolved"]
            for day in dates
        ]
    }


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember")

        if not email or not password:
            flash("Please enter your email and password.", "danger")

            return render_template("login.html")

        user = get_user_by_email(email)

        if not user or not check_password_hash(
            user["password_hash"],
            password
        ):

            flash("Invalid email address or password.", "danger")

            return render_template("login.html")

        session.clear()

        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]

        session.permanent = bool(remember)

        flash("Login successful. Welcome back!", "success")

        return redirect(url_for("dashboard"))

    return render_template("login.html")


# =========================================================
# SIGN UP
# =========================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password or not confirm_password:

            flash("Please fill in all required fields.", "danger")

            return render_template("signup.html")

        if len(full_name) < 2:

            flash("Please enter a valid full name.", "danger")

            return render_template("signup.html")

        if len(password) < 8:

            flash("Password must contain at least 8 characters.", "danger")

            return render_template("signup.html")

        if password != confirm_password:

            flash("Passwords do not match.", "danger")

            return render_template("signup.html")

        existing_user = get_user_by_email(email)

        if existing_user:

            flash("An account with this email already exists.", "danger")

            return render_template("signup.html")

        password_hash = generate_password_hash(password)

        try:

            create_user(
                full_name,
                email,
                password_hash
            )

            flash(
                "Account created successfully. Please login.",
                "success"
            )

            return redirect(url_for("login"))

        except Exception:

            app.logger.exception("Registration failed")

            flash(
                "Unable to create account. Please try again.",
                "danger"
            )

            return render_template("signup.html")

    return render_template("signup.html")


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("login"))


# =========================================================
# FORGOT PASSWORD PAGE
# =========================================================

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        flash(
            "Password reset is not configured yet. Contact your administrator.",
            "info"
        )

    return render_template("forgot_password.html")


# =========================================================
# HOME
# =========================================================

@app.route("/")
def index():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        stats=get_dashboard_stats(),
        active_page="overview"
    )


# =========================================================
# CLASSIFY COMPLAINT
# =========================================================

@app.route("/classify", methods=["POST"])
@login_required
def classify():

    start_time = time.time()

    try:

        complaint = request.form.get(
            "complaint",
            ""
        ).strip()

        customer_requested_human = (
            request.form.get("customer_requested_human") == "on"
        )

        if not complaint:

            flash("Please enter a complaint.", "danger")

            return redirect(url_for("index"))

        category, confidence, classification = (
            get_classification_result(complaint)
        )

        priority, severity_result = get_priority_result(
            complaint,
            category
        )

        escalation_reasons = []

        if priority == "Critical":
            escalation_reasons.append("Critical priority")

        if confidence < 0.70:
            escalation_reasons.append("Low AI confidence")

        if customer_requested_human:
            escalation_reasons.append("Customer requested human support")

        status = (
            "Escalated"
            if escalation_reasons
            else "Open"
        )

        ticket_data = {

            "complaint": complaint,
            "category": category,
            "priority": priority,
            "confidence": confidence,
            "status": status,

            "customer_requested_human": customer_requested_human,

            "escalation_reason": (
                ", ".join(escalation_reasons)
                if escalation_reasons
                else None
            ),

            "attempts": 0
        }

        ticket_id = save_ticket(ticket_data)

        if escalation_reasons:

            update_escalation_details(
                ticket_id,
                ", ".join(escalation_reasons),
                customer_requested_human
            )

        flash(
            f"Ticket #{ticket_id} created successfully.",
            "success"
        )

        return redirect(
            url_for(
                "ticket_details",
                ticket_id=ticket_id
            )
        )

    except Exception:

        app.logger.exception("Complaint classification failed")

        flash(
            "Unable to classify the complaint. Please try again.",
            "danger"
        )

    return render_template(
        "index.html",
        stats=get_dashboard_stats(),
        active_page="overview"
    )


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
@login_required
def dashboard():

    stats = get_dashboard_stats()

    tickets = get_all_tickets()

    chart_data = create_dashboard_chart_data(tickets)

    escalated_tickets = get_escalated_tickets()

    return render_template(
        "dashboard.html",
        stats=stats,
        analytics=stats,
        analytics_data=stats,
        tickets=tickets,
        escalated_tickets=escalated_tickets,
        chart_data=chart_data,
        active_page="dashboard"
    )


# =========================================================
# DASHBOARD DATA API
# =========================================================

@app.route("/dashboard-data")
@login_required
def dashboard_data():

    tickets = get_all_tickets()

    return jsonify({
        "stats": get_dashboard_stats(),
        "chart_data": create_dashboard_chart_data(tickets)
    })


@app.route("/dashboard-stats")
@login_required
def dashboard_stats():

    return jsonify(get_dashboard_stats())


# =========================================================
# TICKET QUEUE
# =========================================================

@app.route("/tickets")
@login_required
def tickets():

    period = request.args.get("period", "all")

    ticket_list = get_ticket_queue(period)

    return render_template(
        "tickets.html",
        tickets=ticket_list,
        active_page="tickets"
    )


# =========================================================
# ANALYTICS
# =========================================================

@app.route("/analytics")
@login_required
def analytics():

    analytics_data = get_analytics_stats()

    tickets = get_all_tickets()

    return render_template(
        "analytics.html",
        analytics=analytics_data,
        analytics_data=analytics_data,
        tickets=tickets,
        active_page="analytics"
    )


# =========================================================
# ESCALATION MONITORING
# =========================================================

@app.route("/escalations")
@login_required
def escalations():

    escalated_tickets = get_escalated_tickets()

    return render_template(
        "escalations.html",
        tickets=escalated_tickets,
        escalated_tickets=escalated_tickets,
        active_page="escalations"
    )


# =========================================================
# SLA MONITORING
# =========================================================

@app.route("/sla-monitoring")
@login_required
def sla_monitoring():

    refresh_sla_statuses()

    tickets = get_sla_monitoring_data()

    sla_stats = get_sla_stats()

    return render_template(
        "sla_monitoring.html",
        tickets=tickets,
        sla_stats=sla_stats,
        active_page="sla"
    )


@app.route("/sla-data")
@login_required
def sla_data():

    refresh_sla_statuses()

    return jsonify({
        "stats": get_sla_stats(),
        "tickets": get_sla_monitoring_data()
    })


# =========================================================
# TICKET DETAILS
# =========================================================

@app.route("/ticket/<int:ticket_id>")
@login_required
def ticket_details(ticket_id):

    ticket = get_ticket_by_id(ticket_id)

    if not ticket:

        flash("Ticket not found.", "danger")

        return redirect(url_for("tickets"))

    return render_template(
        "ticket_details.html",
        ticket=ticket,
        active_page="tickets"
    )


# =========================================================
# UPDATE TICKET STATUS
# =========================================================

@app.route(
    "/update-ticket-status/<int:ticket_id>",
    methods=["POST"]
)
@login_required
def update_status(ticket_id):

    status = request.form.get("status", "").strip()

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved",
        "Escalated"
    ]

    if status not in allowed_statuses:

        return jsonify({
            "success": False,
            "message": "Invalid ticket status."
        }), 400

    ticket = get_ticket_by_id(ticket_id)

    if not ticket:

        return jsonify({
            "success": False,
            "message": "Ticket not found."
        }), 404

    update_ticket_status(ticket_id, status)

    return jsonify({
        "success": True,
        "message": "Ticket status updated successfully."
    })


# =========================================================
# GENERATE AI RESOLUTION
# =========================================================

@app.route(
    "/generate-resolution/<int:ticket_id>",
    methods=["POST"]
)
@login_required
def generate_resolution(ticket_id):

    try:

        ticket = get_ticket_by_id(ticket_id)

        if not ticket:

            return jsonify({
                "success": False,
                "message": "Ticket not found."
            }), 404

        start_time = time.time()

        mark_first_response(ticket_id)

        result = run_rag_pipeline(
            ticket["complaint"]
        )

        result = normalize_result(result)

        resolution = (
            result.get("answer")
            or result.get("response")
            or result.get("resolution")
            or result.get("result")
            or str(result)
        )

        response_time = time.time() - start_time

        success = bool(resolution and str(resolution).strip())

        update_resolution_details(
            ticket_id,
            resolution,
            success,
            response_time
        )

        return jsonify({
            "success": success,
            "resolution": resolution,
            "response_time": round(response_time, 2)
        })

    except Exception:

        app.logger.exception("AI resolution failed")

        return jsonify({
            "success": False,
            "message": "Unable to generate AI resolution."
        }), 500


# =========================================================
# AI AGENT WORKFLOW
# =========================================================

@app.route(
    "/run-agent-workflow/<int:ticket_id>",
    methods=["POST"]
)
@login_required
def run_agent_workflow(ticket_id):

    try:

        ticket = get_ticket_by_id(ticket_id)

        if not ticket:

            return jsonify({
                "success": False,
                "message": "Ticket not found."
            }), 404

        result = supportpilot_orchestrator(ticket)

        result = normalize_result(result)

        return jsonify({
            "success": True,
            "result": result
        })

    except Exception:

        app.logger.exception("Agent workflow failed")

        return jsonify({
            "success": False,
            "message": "Agent workflow failed."
        }), 500


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "healthy",
        "application": "SupportPilot",
        "timestamp": datetime.now().isoformat()
    })


# =========================================================
# ROUTE DEBUGGING
# =========================================================

@app.route("/routes")
@login_required
def routes():

    route_list = []

    for rule in app.url_map.iter_rules():

        route_list.append({
            "endpoint": rule.endpoint,
            "methods": sorted(rule.methods),
            "path": str(rule)
        })

    return jsonify(route_list)


# =========================================================
# ERROR HANDLERS
# =========================================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


@app.errorhandler(500)
def internal_server_error(error):

    app.logger.error(traceback.format_exc())

    return "Internal Server Error", 500


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )