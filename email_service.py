import os
import smtplib
from email.message import EmailMessage

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.email = os.getenv("SMTP_EMAIL")
        self.password = os.getenv("SMTP_PASSWORD")

    @property
    def configured(self):
        return bool(self.email and self.password)

    def send_email(self, recipient, subject, body):
        if not self.configured:
            return {"success": False, "configured": False, "message": "SMTP is not configured. Add SMTP_EMAIL and SMTP_PASSWORD to .env."}
        if not recipient or "@" not in recipient:
            return {"success": False, "configured": True, "message": "A valid recipient email address is required."}
        message = EmailMessage()
        message["From"] = self.email
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=20) as server:
                server.starttls()
                server.login(self.email, self.password)
                server.send_message(message)
            return {"success": True, "configured": True, "message": "Email sent successfully."}
        except (OSError, smtplib.SMTPException) as exc:
            return {"success": False, "configured": True, "message": f"Email delivery failed: {exc}"}
