"""Adds 20 demo tickets. Scores are real workflow output; creation times are backdated."""
import secrets
from datetime import datetime, timedelta, timezone
from agents.orchestrator import process
from app import create_app
from database.db import db
from database.models import CATEGORIES, Ticket, User

COMPLAINTS = [  # four per category, same order as CATEGORIES
 "My mobile network is not working.", "There is no signal on my phone since yesterday.", "Network coverage is very poor at home.", "Phone shows no service in the entire village.",
 "My calls are disconnecting frequently.", "Calls get cut in the middle of a conversation.", "Poor voice quality during calls and they drop.", "Whenever I ring my mother the line goes dead.",
 "My broadband speed is very slow.", "Videos keep buffering on my broadband connection.", "Mobile data internet is slow in the evening.", "Movies take forever to stream lately.",
 "My recharge amount was deducted but the plan was not activated.", "I was charged twice for one recharge yesterday.", "Unexpected charges appeared on my postpaid bill.", "I paid yet my pack still shows expired.",
 "My SIM card is not getting activated.", "New SIM shows invalid SIM on my phone.", "Replacement SIM is not working yet after two days.", "The QR code for my eSIM does nothing."]
NAMES = ["Asha", "Ravi", "Meena", "Kiran", "Farah", "John", "Priya", "Vikram", "Neha", "Arjun"]

def seed():
    if Ticket.query.filter_by(is_demo=True).first():
        return 0
    owner = User.query.filter_by(email="demo.data@example.com").first()
    if not owner:
        owner = User(name="Demo Data", email="demo.data@example.com")
        owner.set_password(secrets.token_urlsafe(24))
        db.session.add(owner)
        db.session.commit()
    now = datetime.now(timezone.utc)
    for i, text in enumerate(COMPLAINTS):
        name = NAMES[i % 10]
        t = Ticket(user_id=owner.id, customer_name=f"{name} (Demo)", email=f"{name.lower()}@example.com",
                   phone="0000000000", subject=text[:60], description=text, category=CATEGORIES[i // 4],
                   created_at=now - timedelta(hours=(i * 7) % 160 + 1), is_demo=True)
        db.session.add(t)
        db.session.commit()
        process(t)
        if t.status == "Auto-Resolved":
            t.resolved_at = t.created_at + timedelta(minutes=2)
    db.session.commit()
    return len(COMPLAINTS)

if __name__ == "__main__":
    with create_app().app_context():
        print(f"Added {seed()} demo tickets.")
