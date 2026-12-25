# SupportPilot (TelcoAssist), Phases 1-3: authentication, dashboard, tickets, AI workflow

## Run on Windows (VS Code terminal, PowerShell)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    copy .env.example .env
    .venv\Scripts\python app.py

Open http://127.0.0.1:5000. Demo admin: the ADMIN_EMAIL and ADMIN_PASSWORD in .env.
Change JWT_SECRET_KEY before first run. Bootstrap and fonts load from the internet.

## Test
    .venv\Scripts\python -m unittest discover -s tests -t .
