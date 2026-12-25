import re
from flask import Blueprint, abort, current_app, jsonify, render_template, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from sqlalchemy import func
from database.db import db
from database.models import CATEGORIES, Analysis, Email, Ticket, User
from agents.orchestrator import process
from integrations.notify import notify
from auth.decorators import role_required
from datetime import datetime, timezone

bp = Blueprint("tickets", __name__)
LATER = {"dashboard": ("Dashboard", 5), "analytics": ("Analytics", 5),
         "escalations": ("Escalation Monitoring", 5), "sla": ("SLA Monitoring", 5)}

def visible():
    """Admins see every ticket; customers see only their own."""
    if get_jwt()["role"] == "admin":
        return Ticket.query
    return Ticket.query.filter_by(user_id=int(get_jwt_identity()))

@bp.get("/overview")
@jwt_required()
def overview():
    q = visible()
    def count(*where):
        return q.filter(*where).count()
    average = q.with_entities(func.avg(Ticket.confidence)).scalar()
    metrics = [
        ("Total tickets", q.count(), "ticket-detailed"),
        ("Auto-classified", count(Ticket.predicted_category.isnot(None)), "check-circle"),
        ("Human review", count(Ticket.status.in_(["Escalated", "In Progress"])), "person-exclamation"),
        ("Critical · P1", count(Ticket.priority == "P1"), "exclamation-octagon"),
        ("Open tickets", count(Ticket.status.notin_(["Resolved", "Auto-Resolved"])), "folder2-open"),
        ("Resolved tickets", count(Ticket.status.in_(["Resolved", "Auto-Resolved"])), "check2-all"),
        ("Escalated tickets", count(Ticket.status == "Escalated"), "exclamation-triangle"),
        ("Average confidence", "—" if average is None else f"{average:.1f}%", "speedometer2"),
    ]
    return render_template("overview.html", metrics=metrics, active="overview", title="Overview")

@bp.get("/tickets/new")
@jwt_required()
def new_ticket():
    user = db.session.get(User, int(get_jwt_identity())) or abort(401)
    return render_template("create_ticket.html", account=user, categories=CATEGORIES,
                           active="new", title="Create Ticket")

STATUSES = ["New", "Auto-Resolved", "Escalated", "In Progress", "Resolved"]
SORTS = {"created": Ticket.id, "priority": Ticket.priority, "confidence": Ticket.confidence,
         "status": Ticket.status, "customer": Ticket.customer_name}

@bp.get("/tickets")
@jwt_required()
def queue():
    f = {k: request.args.get(k, "").strip() for k in ("q", "category", "priority", "status", "sort", "dir")}
    query = visible()
    if f["q"]:
        code = re.fullmatch(r"(?i)tkt-?(\d{1,9})", f["q"])
        if code:
            query = query.filter(Ticket.id == int(code[1]))
        else:
            query = query.filter(db.or_(*[c.icontains(f["q"], autoescape=True) for c in
                                          (Ticket.customer_name, Ticket.subject, Ticket.description)]))
    for key in ("category", "priority", "status"):
        if f[key]:
            query = query.filter(getattr(Ticket, key) == f[key])
    column = SORTS.get(f["sort"], Ticket.id)
    order = column.asc() if f["dir"] == "asc" else column.desc()
    return render_template("ticket_queue.html", tickets=query.order_by(order.nulls_last()).all(), f=f,
                           categories=CATEGORIES, statuses=STATUSES, sorts=SORTS,
                           active="queue", title="Ticket Queue")

@bp.post("/api/tickets/<int:ticket_id>/status")
@role_required("admin")
def set_status(ticket_id):
    ticket = db.session.get(Ticket, ticket_id) or abort(404)
    new = (request.get_json(silent=True) or {}).get("status")
    if ticket.status == "New" or new not in STATUSES[2:]:
        return jsonify(errors={"form": "That status change is not allowed."}), 409
    if new != ticket.status:
        ticket.status = new
        ticket.resolved_at = datetime.now(timezone.utc) if new == "Resolved" else None
        db.session.commit()
        if new != "In Progress":
            notify(ticket)
    return jsonify(ok=True)

@bp.post("/api/tickets/<int:ticket_id>/jira")
@role_required("admin")
def file_jira(ticket_id):
    ticket = db.session.get(Ticket, ticket_id) or abort(404)
    if ticket.status != "Escalated" or ticket.jira_id:
        return jsonify(errors={"form": "No Jira issue is needed."}), 409
    notify(ticket)
    if not ticket.jira_id:
        return jsonify(errors={"form": "Jira failed. Check the terminal."}), 502
    return jsonify(ok=True)

@bp.get("/tickets/<int:ticket_id>")
@jwt_required()
def detail(ticket_id):
    ticket = visible().filter(Ticket.id == ticket_id).first_or_404()
    return render_template("ticket_detail.html", t=ticket, a=db.session.get(Analysis, ticket.id), emails=Email.query.filter_by(ticket_id=ticket.id).all(), active="queue", title=ticket.code)

@bp.post("/api/tickets")
@jwt_required()
def create():
    body = request.get_json(silent=True)
    body = body if isinstance(body, dict) else {}
    data = {k: str(body.get(k) or "").strip() for k in
            ("customer_name", "email", "phone", "subject", "description", "category")}
    rules = {
        "customer_name": (2 <= len(data["customer_name"]) <= 100, "Enter the customer name."),
        "email": (len(data["email"]) <= 150 and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]), "Enter a valid email address."),
        "phone": (re.fullmatch(r"\+?[\d \-]{7,18}", data["phone"]) and 7 <= len(re.sub(r"\D", "", data["phone"])) <= 15, "Enter a valid phone number."),
        "subject": (5 <= len(data["subject"]) <= 150, "Use 5 to 150 characters."),
        "description": (15 <= len(data["description"]) <= 2000, "Use 15 to 2000 characters."),
        "category": (data["category"] in CATEGORIES, "Choose a category."),
    }
    errors = {k: message for k, (ok, message) in rules.items() if not ok}
    if errors:
        return jsonify(errors=errors), 400
    ticket = Ticket(user_id=int(get_jwt_identity()), **data)
    db.session.add(ticket)
    db.session.commit()
    try:
        process(ticket)
    except Exception:  # the saved ticket can be re-run from its page
        db.session.rollback()
        current_app.logger.exception("AI workflow failed")
    return jsonify(ticket_id=ticket.code, redirect=f"/tickets/{ticket.id}"), 201

@bp.post("/api/tickets/<int:ticket_id>/<any(run, reopen):action>")
@jwt_required()
def act(ticket_id, action):
    ticket = visible().filter(Ticket.id == ticket_id).first_or_404()
    if action == "run" and ticket.status == "New":
        process(ticket)
    elif action == "reopen" and ticket.status == "Auto-Resolved":
        ticket.status, ticket.assigned_agent, ticket.resolved_at = "Escalated", "Escalation Agent", None
        db.session.commit()
        notify(ticket)
    else:
        return jsonify(errors={"form": "That action is no longer available."}), 409
    return jsonify(ok=True)

@bp.get("/<any(dashboard, analytics, escalations, sla):page>")
@jwt_required()
def later(page):
    if page in ("analytics", "escalations") and get_jwt()["role"] != "admin":
        abort(403)
    title, phase = LATER[page]
    return render_template("later.html", phase=phase, active=page, title=title)
