import os, smtplib, ssl
from email.message import EmailMessage
from flask import current_app
from database.db import db
from database.models import Email

def send(t, steps):
    body = "\n".join([
        f"Ticket: {t.code}", f"Category: {t.predicted_category or t.category}",
        f"Status: {t.status}", f"AI confidence: {t.confidence}%", "",
        "Our team will review your ticket." if t.status in ("Escalated", "In Progress")
        else "Your ticket is resolved. If the problem continues, reopen it or contact support.",
        "", "Troubleshooting steps:", *[f"{i}. {s}" for i, s in enumerate(steps, 1)]])
    record = Email(ticket_id=t.id, recipient=t.email, body=body, status="Simulated",
                   subject=f"{t.code}: {t.status}")
    host = os.getenv("SMTP_HOST")
    if host and not (current_app.testing or t.is_demo):
        message = EmailMessage()
        message["From"], message["To"], message["Subject"] = os.getenv("SMTP_USER"), t.email, record.subject
        message.set_content(body)
        try:
            with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"))
                smtp.send_message(message)
            record.status = "Sent"
        except Exception:
            current_app.logger.exception("Email failed")
            record.status = "Failed"
    db.session.add(record)
    db.session.commit()
