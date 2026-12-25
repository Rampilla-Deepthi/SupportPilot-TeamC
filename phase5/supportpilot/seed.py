"""Fills the database up to 2000 demo tickets. Run once: python seed.py
Categories and scores are real workflow output. Complaints, dates and
follow-up statuses are made-up sample data."""
import random
import secrets
from datetime import datetime, timedelta, timezone
from agents.orchestrator import process
from app import create_app
from database.db import db
from database.models import CATEGORIES, Ticket, User
from ml.classifier import rows
from tickets.sla import LIMITS

OPENERS = ["", "Hello, ", "Please help, ", "Hi team, ", "Urgent: "]
ENDINGS = ["", " since yesterday", " for 3 days", " sometimes", " at my home", " again today",
           " and I need this fixed soon", " even after restarting my phone"]
HARD = ["Something is wrong please help me", "Whenever I ring my mother the line goes dead halfway",
        "Movies take forever to stream on our home connection", "I paid yet my pack still shows expired",
        "The shop gave me a card but it does nothing", "Nothing works the way it should lately"]
NAMES = ["Asha", "Ravi", "Meena", "Kiran", "Farah", "John", "Priya", "Vikram", "Neha", "Arjun",
         "Sita", "Imran", "Divya", "Rahul", "Anita", "Suresh", "Lakshmi", "David", "Pooja", "Manoj"]

def seed(total=2000):
    needed = total - Ticket.query.filter_by(is_demo=True).count()
    if needed <= 0:
        return 0
    owner = User.query.filter_by(email="demo.data@example.com").first()
    if not owner:
        owner = User(name="Demo Data", email="demo.data@example.com")
        owner.set_password(secrets.token_urlsafe(24))
        db.session.add(owner)
        db.session.commit()
    rng, now, examples = random.Random(42), datetime.now(timezone.utc), rows()
    ages = sorted((rng.uniform(1, 90 * 24) for _ in range(needed)), reverse=True)  # oldest first
    for n, age in enumerate(ages, 1):
        example = rng.choice(examples)
        category = example["category"]
        if rng.random() < 0.12:
            core, category = rng.choice(HARD), rng.choice(CATEGORIES)
        else:
            core = example["text"]
        text = rng.choice(OPENERS) + core + rng.choice(ENDINGS) + "."
        name = rng.choice(NAMES)
        t = Ticket(user_id=owner.id, customer_name=f"{name} (Demo)", email=f"{name.lower()}@example.com",
                   phone="0000000000", subject=(core[0].upper() + core[1:])[:60], description=text,
                   category=category, created_at=now - timedelta(hours=age), is_demo=True)
        db.session.add(t)
        db.session.commit()
        process(t)
        created = now - timedelta(hours=age)
        if t.status == "Auto-Resolved":
            t.resolved_at = created + timedelta(minutes=rng.randint(1, 5))
        elif age > 72 and rng.random() < 0.85:  # older escalations handled by staff
            t.status = "Resolved"
            t.resolved_at = created + timedelta(hours=min(rng.uniform(0.2, 1.3) * LIMITS[t.priority], age))
        elif rng.random() < 0.4:
            t.status = "In Progress"
        if n % 200 == 0:
            print(f"{n} of {needed} done...", flush=True)
    db.session.commit()
    return needed

if __name__ == "__main__":
    with create_app().app_context():
        print(f"Added {seed()} demo tickets.")
