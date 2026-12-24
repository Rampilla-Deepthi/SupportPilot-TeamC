# SupportPilot (TelcoAssist)
Flask, SQLite, scikit-learn, five agents, JWT, Jira and SMTP. Prototype for demonstration.

## Run on Windows (PowerShell, inside this folder)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    copy .env.example .env          # first time only; then set JWT_SECRET_KEY
    .venv\Scripts\python seed.py    # optional: 20 demo tickets
    .venv\Scripts\python app.py

Open http://127.0.0.1:5000. Demo admin: ADMIN_EMAIL / ADMIN_PASSWORD from .env.

## How it decides
Confidence = 0.4 x diagnosis + 0.4 x similarity + 0.2 x completeness.
70% or more auto-resolves; less escalates. Jira and email are simulated until configured.

## Folders
auth, tickets, ml, knowledge, agents, integrations, analytics, database, templates, static, tests

## Limitations
Small hand-written training set; reworded complaints are often misclassified.
One article per category. SLA limits are demo values. No Jira status sync.

## Test
    .venv\Scripts\python -m unittest discover -s tests -t .
