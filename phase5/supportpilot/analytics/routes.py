from collections import Counter
from datetime import datetime, timedelta, timezone
from flask import Blueprint, render_template, request
from flask_jwt_extended import jwt_required
from auth.decorators import role_required
from database.db import db
from database.models import Analysis, Ticket
from tickets.routes import visible
from tickets.sla import LIMITS, evaluate, utc

bp = Blueprint("analytics", __name__)

@bp.get("/dashboard")
@jwt_required()
def dashboard():
    tickets = visible().order_by(Ticket.created_at.desc()).all()
    recent = tickets[:8]
    activity = [(t, db.session.get(Analysis, t.id)) for t in recent]
    charts = [{"title": title, "type": kind, "labels": list(data), "values": list(data.values())}
              for title, kind, data in [
                  ("Ticket status", "pie", Counter(t.status for t in tickets)),
                  ("Tickets by category", "bar", Counter(t.category for t in tickets)),
                  ("Tickets by priority", "bar", dict(sorted(Counter(t.priority or "Unassigned" for t in tickets).items()))),
                  ("Daily tickets (UTC)", "line", dict(sorted(Counter(utc(t.created_at).strftime("%Y-%m-%d") for t in tickets).items())))]]
    return render_template("dashboard.html", charts=charts, activity=activity, counts=Counter(t.status for t in tickets),
                           active="dashboard", title="Dashboard")

@bp.get("/analytics")
@role_required("admin")
def analytics():
    tickets = Ticket.query.all()
    def chart(title, counts, kind="bar"):
        return {"title": title, "type": kind, "labels": list(counts), "values": list(counts.values())}
    scores = {}
    for t in tickets:
        if t.confidence is not None:
            scores.setdefault(t.predicted_category, []).append(t.confidence)
    charts = [
        chart("Tickets by category", Counter(t.category for t in tickets)),
        chart("Tickets by priority", dict(sorted(Counter(t.priority or "Unassigned" for t in tickets).items()))),
        chart("Resolved vs escalated", Counter(
            "Resolved" if "Resolved" in t.status else "Escalated or in review"
            for t in tickets if t.status != "New"), "doughnut"),
        chart("Daily ticket trend (UTC)", dict(sorted(Counter(utc(t.created_at).strftime("%Y-%m-%d") for t in tickets).items())), "line"),
        chart("AI category vs customer choice", Counter(
            "Match" if t.category == t.predicted_category else "Different"
            for t in tickets if t.predicted_category), "doughnut"),
        chart("Average confidence (%) by AI category", {k: round(sum(v) / len(v), 1) for k, v in scores.items()}),
    ]
    return render_template("analytics.html", charts=charts, active="analytics", title="Analytics")

@bp.get("/escalations")
@role_required("admin")
def escalations():
    tickets = Ticket.query.filter(db.or_(Ticket.status.in_(["Escalated", "In Progress"]),
                                         Ticket.jira_id.isnot(None))).order_by(Ticket.id.desc()).all()
    return render_template("escalations.html", tickets=tickets, active="escalations", title="Escalation Monitoring")

@bp.get("/sla")
@jwt_required()
def sla():
    ranges = {"24h": ("Last 24 hours", 24), "48h": ("Last 48 hours", 48),
              "week": ("Last 1 week", 168), "all": ("All", None)}
    selected = request.args.get("range", "all")
    if selected not in ranges:
        selected = "all"
    query, hours = visible(), ranges[selected][1]
    if hours:
        since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=hours)
        query = query.filter(Ticket.created_at >= since)
    rows = [(t, evaluate(t)) for t in query.order_by(Ticket.created_at.desc()).all()]
    return render_template("sla.html", ranges=ranges, selected=selected, rows=rows, limits=LIMITS, active="sla", title="SLA Monitoring",
                           counts=Counter(r["state"] for _, r in rows))
