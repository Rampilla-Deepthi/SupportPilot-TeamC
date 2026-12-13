# SupportPilot – AI-Powered Telecom Support Platform

**Milestone 3 | Multi-Agent Workflows & Integrations | Team C**

SupportPilot classifies telecom complaints, evaluates severity and priority, coordinates specialized agents to generate troubleshooting guidance, validates resolution confidence, and routes low-confidence tickets for human support.

## Milestone 3 features

- **Diagnosis Agent:** Uses the existing telecom classifier's category and confidence to produce a structured diagnosis.
- **Retrieval Agent:** Searches a JSON knowledge base with TF-IDF and cosine similarity.
- **Resolution Agent:** Converts the matched knowledge article into a contextual response and ordered troubleshooting steps.
- **Validation Agent:** Calculates resolution confidence using diagnosis confidence (40%), retrieval similarity (40%), and resolution completeness (20%).
- **Escalation Agent:** Sends cases below the 70% resolution-confidence threshold to Jira.
- **Jira integration:** Creates an issue with the complaint, diagnosis, knowledge article, resolution steps, confidence and mapped priority.
- **Email automation:** Sends the generated resolution and confidence to the customer for auto-resolved tickets when an email address is supplied.
- **Dashboard:** Displays agent output, workflow decision, suggested steps and Jira/email integration results.
- **Ticket history:** Stores workflow and integration outcomes in SQLite and shows them on each ticket's detail page.

> Integrations are optional for local development. If credentials are not configured, the workflow still runs and reports that the external integration needs setup; it does not pretend an email or Jira issue was created.

## Technology stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Complaint classification | Scikit-learn, TF-IDF, Logistic Regression model |
| Knowledge retrieval | TF-IDF, cosine similarity |
| Multi-agent architecture | Python classes |
| Database | SQLite |
| Jira | Jira Cloud REST API v3 |
| Email | SMTP |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Charts | Chart.js |

## Project structure

```text
SupportPilot/
├── app.py
├── agents.py
├── classifier.py
├── severity.py
├── database.py
├── jira_service.py
├── email_service.py
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
├── models/
│   └── telecom_classifier_augmented.pkl
├── knowledge_base/
│   └── knowledge.json
├── templates/
│   ├── index.html
│   └── ticket_details.html
└── static/
    └── css/
        └── style.css
```

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Ensure the trained classifier exists at `models/telecom_classifier_augmented.pkl`.

4. Copy `.env.example` to `.env` and enter the credentials for the integrations you want to enable. Keep `.env` private and never commit real credentials.

5. Start the application:

   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000`.

## Workflow

1. A customer submits a telecom complaint and optionally provides an email address.
2. The existing classifier predicts a category and classification confidence. Severity and priority are calculated by the existing severity rules.
3. The Diagnosis Agent structures the predicted category and confidence.
4. The Retrieval Agent finds the closest article in `knowledge_base/knowledge.json`.
5. The Resolution Agent generates a response and step-by-step troubleshooting instructions.
6. The Validation Agent computes:

   `confidence = (diagnosis × 0.40 + retrieval similarity × 0.40 + completeness × 0.20) × 100`

7. If resolution confidence is **70% or higher**, the ticket is marked Resolved and an email is sent if a recipient and SMTP credentials are available.
8. If confidence is **below 70%**, the ticket is marked Escalated and a Jira issue is created if Jira credentials are available.
9. Ticket, workflow, and integration results are saved to SQLite.

## Configuration

### Jira

Create a Jira API token and configure `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`, and `JIRA_PROJECT_KEY` in `.env`. The Jira account must have permission to create issues in that project. Priority names must exist in the Jira project.

### Email

Configure SMTP host, port, sender email, and password in `.env`. For Gmail, use an app password when two-step verification is enabled. The customer email is supplied in the ticket form. Emails are sent only for auto-resolved tickets.

## Existing project components

The existing telecom classifier, severity rules, dashboard analytics, ticket search/filtering, SQLite ticket records, and ticket-status management are retained. The original database is migrated automatically with the Milestone 3 workflow columns.

## Important limitations

- Diagnosis confidence is inherited from the existing trained classifier; it is not an independent LLM diagnosis.
- Knowledge retrieval is local TF-IDF/cosine similarity, not a hosted vector database or generative RAG service.
- Resolution text is assembled from the matched knowledge article; it is not generated by a hosted generative model.
- The validation score is a heuristic confidence score and should not be interpreted as a calibrated probability of successful resolution.
- Jira and SMTP actions require valid external credentials and network access.

