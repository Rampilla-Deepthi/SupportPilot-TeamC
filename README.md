# SupportPilot â€“ AI-Powered Customer Support Platform

**Telecom Domain | Team C | Milestones 1 and 2**

SupportPilot is an AI-powered customer support platform designed for the telecommunications sector. It helps support teams classify customer complaints, identify severity and priority, manage support tickets, retrieve relevant troubleshooting knowledge, and generate AI-assisted resolution recommendations.

The system combines machine learning, information retrieval, Retrieval-Augmented Generation (RAG), and an LLM to support more organized and informed customer complaint handling.

---

## 1. Project Overview

Telecom customers frequently experience problems such as network interruptions, slow internet, billing issues, data usage concerns, and unresolved service complaints.

Traditional support processes often require agents to manually identify the issue, search for troubleshooting documentation, and prepare responses.

SupportPilot addresses these challenges through two major components:

- **Milestone 1 â€“ Intelligent Ticket Management:** Complaint classification, confidence-based human review, severity analysis, priority assignment, and ticket management.
- **Milestone 2 â€“ AI-Powered Resolution Assistance:** Telecom knowledge-base retrieval, context building, Groq LLM integration, and automated troubleshooting response generation.

## 2. Key Features

### Milestone 1 â€“ Intelligent Ticket Management

- **AI Complaint Classification:** Uses TF-IDF and Logistic Regression to categorize customer complaints.
- **Confidence-Based Review:** Flags predictions below the 70% confidence threshold for human review.
- **Severity Analysis:** Uses keyword-based rules to identify complaint severity.
- **Priority Assignment:** Maps severity levels to P1, P2, P3, and P4 priorities.
- **Ticket Management:** Stores tickets in an SQLite database.
- **Dashboard:** Displays ticket statistics and category, severity, and status charts.
- **Ticket Details:** Allows support agents to view individual ticket information.
- **Search and Filters:** Helps locate tickets using complaint text, category, severity, and priority.
- **Status Management:** Supports ticket status updates.

### Milestone 2 â€“ RAG-Based Resolution Assistance

- **Telecom Knowledge Base:** Contains seven troubleshooting articles covering common telecom complaints.
- **Knowledge Retrieval:** Uses TF-IDF vectorization and cosine similarity to identify relevant articles.
- **Context Building:** Organizes retrieved articles into contextual information for the LLM.
- **Groq LLM Integration:** Uses an LLM to generate structured troubleshooting recommendations.
- **Grounded Responses:** Instructs the LLM to use retrieved knowledge rather than invent technical procedures.
- **Knowledge-Based Fallback:** Uses a template-based response if the Groq API is unavailable.
- **Human Review Handling:** Routes unclear complaints to human support instead of generating unsupported technical instructions.
- **Source References:** Displays the knowledge article IDs used to generate recommendations.
- **Flask Integration:** Generates resolutions directly from individual ticket details.

---

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Classification Algorithm | Logistic Regression |
| Similarity Measurement | Cosine Similarity |
| LLM Provider | Groq |
| LLM SDK | Groq Python SDK |
| LLM Model | `openai/gpt-oss-120b` (configurable) |
| Knowledge Base | Python-based article repository |
| Database | SQLite |
| Data Processing | Pandas, NumPy |
| Model Storage | Joblib |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Charts | Chart.js |
| Environment Configuration | python-dotenv |

---

## 4. Dataset

The project uses the Comcast Telecom Consumer Complaints dataset obtained from Kaggle.

- Original dataset size: 2,224 complaints.
- Complaint text is used for classification.
- Complaint categories are assigned using keyword-based rules.
- Supplementary examples were added to improve representation of underrepresented categories.

### Classification Categories

1. Network Connectivity
2. Billing & Payments
3. Internet Speed
4. Data Caps & Usage
5. Customer Service
6. Other / Human Review

**Dataset limitation:** The original dataset does not contain verified complaint-category or severity labels. Therefore, keyword-generated categories are used for training, and severity and priority are determined using heuristic rules.

## 5. Model Evaluation

The baseline and augmented classification models were evaluated using a held-out test set.

| Metric | Baseline | Augmented |
|---|---:|---:|
| Accuracy | 86.97% | 87.19% |
| Macro F1-score | 0.8279 | 0.8317 |

The augmented model also achieved 100% accuracy on a small set of 15 manually labelled examples. This is an exploratory result, not evidence of production-level accuracy.

---

## 6. Milestone 2 â€“ RAG Architecture

The Milestone 2 implementation follows a Retrieval-Augmented Generation workflow.

### RAG Workflow

1. **Ticket Analysis:** The customer complaint and predicted category are obtained from the ticket.
2. **Knowledge Retrieval:** The retriever searches the telecom knowledge base using TF-IDF and cosine similarity.
3. **Context Building:** Relevant article content is assembled into contextual information.
4. **LLM Processing:** The complaint and retrieved articles are sent to the Groq LLM.
5. **Resolution Generation:** The LLM generates a structured troubleshooting recommendation.
6. **Fallback Handling:** If LLM generation fails, the system uses the knowledge-based fallback generator.
7. **Agent Review:** The generated recommendation and knowledge sources are displayed on the ticket details page.

### Architecture Diagram

```text
             Customer Complaint
                     |
                     v
             Ticket Classification
                     |
                     v
              Ticket Management
                     |
                     v
              RAG Pipeline
                     |
                     v
           Knowledge Base Retriever
                     |
             TF-IDF Vectorization
                     |
             Cosine Similarity
                     |
                     v
          Relevant Telecom Articles
                     |
                     v
               Context Builder
                     |
                     v
                Groq LLM
                     |
             +-------+-------+
             |               |
          Success          Failure
             |               |
             v               v
        LLM Response    Knowledge-Based
                         Fallback
             |               |
             +-------+-------+
                     |
                     v
           Generated Resolution
                     |
                     v
             Support Agent Review
```

### Knowledge Base

The system currently contains seven generic telecom troubleshooting articles.

| Article ID | Category | Article |
|---|---|---|
| TEL001 | Network Connectivity | Basic Internet Connectivity Troubleshooting |
| TEL002 | Internet Speed | Slow Internet Speed Troubleshooting |
| TEL003 | Billing & Payments | Duplicate Billing or Payment Issue |
| TEL004 | Data Caps & Usage | Data Limit Exhaustion |
| TEL005 | Customer Service | Unresolved Customer Complaint |
| TEL006 | Network Connectivity | Intermittent Network Disconnection |
| TEL007 | Other / Human Review | Unclassified or Unclear Complaint |

These articles provide generic starter troubleshooting guidance and are not verified operator-specific procedures.

### Knowledge Retrieval

The retriever uses:

- `TfidfVectorizer` to convert article content and customer complaints into numerical vectors.
- Cosine similarity to measure similarity between the complaint and available knowledge articles.
- Ranking to identify the most relevant articles.
- A minimum similarity threshold to filter weak matches.

The retriever returns article IDs, categories, titles, content, and relevance scores.

For complaints classified as `Other / Human Review`, the system routes retrieval to TEL007 rather than providing unrelated technical instructions.

### Context Building

The context builder organizes retrieved article information, including:

- Article ID
- Category
- Title
- Relevance score
- Troubleshooting content

This information is supplied to the resolution-generation component.

### Groq LLM Integration

The system uses the Groq API to generate troubleshooting recommendations based on the customer complaint and retrieved knowledge articles.

The LLM is instructed to:

- Use the retrieved articles as its technical evidence.
- Avoid inventing unsupported troubleshooting procedures.
- Avoid requesting sensitive customer information.
- Avoid claiming that an issue has been resolved without confirmation.
- Provide structured complaint summaries, troubleshooting steps, and escalation guidance.
- Reference the knowledge articles used.

The LLM model is configurable through environment variables.

### Fallback Mechanism

If the Groq API key is unavailable or the API request fails, the system automatically switches to a knowledge-based fallback generator.

The fallback constructs a troubleshooting response directly from retrieved articles without requiring an external LLM service.

Unclear complaints are routed for human review.

**Note:** Prompt-based grounding reduces unsupported responses but does not guarantee that all generated information is factually correct. Support agents should verify recommendations before sharing them with customers.

---

## 7. Project Structure

```text
SupportPilot-TeamC/
|
|-- app.py
|-- classifier.py
|-- database.py
|-- severity.py
|
|-- knowledge_base/
|   |-- __init__.py
|   |-- telecom_articles.py
|   |-- retriever.py
|   |-- context_builder.py
|   |-- resolution_generator.py
|   |-- rag_pipeline.py
|
|-- data/
|   |-- Comcast.csv
|   |-- Comcast_cleaned.csv
|   |-- telecom_ml_dataset.csv
|   |-- telecom_supplementary_examples.csv
|
|-- models/
|   |-- telecom_classifier_baseline.pkl
|   |-- telecom_classifier_augmented.pkl
|
|-- templates/
|   |-- index.html
|   |-- ticket_details.html
|
|-- static/
|   |-- css/
|       |-- style.css
|
|-- requirements.txt
|-- .env
|-- .gitignore
|-- README.md
```

The `.env` file is local configuration and should not be committed to the repository.

---

## 8. Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Rampilla-Deepthi/SupportPilot-TeamC.git
cd SupportPilot-TeamC
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows:**

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Groq API

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your own API key.

**Security:** Never upload the `.env` file or expose your API key in source code, screenshots, or public repositories.

### 6. Run the application

```bash
python app.py
```

### 7. Open the dashboard

Visit:

```text
http://127.0.0.1:5000
```

The application loads the trained classifier from the `models/` directory. The trained model files should be present before starting the application.

---

## 9. Application Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Displays the dashboard |
| `/classify` | POST | Classifies and saves a customer complaint |
| `/health` | GET | Checks application status |
| `/dashboard-stats` | GET | Returns dashboard statistics |
| `/ticket/<ticket_id>` | GET | Displays individual ticket details |
| `/update-ticket-status/<ticket_id>` | POST | Updates ticket status |
| `/generate-resolution/<ticket_id>` | POST | Runs the RAG pipeline and generates a resolution |

The resolution endpoint retrieves the selected ticket, passes its complaint and category to the RAG pipeline, and returns the generated response and source references.

---

## 10. Testing and Validation

The following functional checks have been performed during Milestone 2 development:

| Test | Expected Behaviour | Result |
|---|---|---|
| Network Connectivity complaint | Retrieves relevant connectivity articles | Passed |
| Internet Speed complaint | Retrieves speed troubleshooting article | Passed |
| Billing complaint | Retrieves billing knowledge | Passed |
| Data Usage complaint | Retrieves data-limit knowledge | Passed |
| Customer Service complaint | Retrieves complaint-handling knowledge | Passed |
| Unclear complaint | Routes to TEL007 and human review | Passed |
| Groq API integration | Generates an LLM response | Passed |
| Invalid API key | Switches to knowledge-based fallback | Passed |
| Flask resolution endpoint | Returns generated resolution | Passed |
| Ticket details integration | Displays resolution and knowledge sources | Passed |

These are functional development tests, not a formal evaluation of retrieval accuracy or LLM factuality.

---

## 11. Severity and Priority Mapping

| Severity | Priority |
|---|---|
| Critical | P1 |
| High | P2 |
| Medium | P3 |
| Low | P4 |

Severity is currently determined through keyword-based rules rather than a separately trained severity model.

---

## 12. Current Limitations

- Classification labels are primarily keyword-generated and require further validation with manually verified data.
- The knowledge base contains generic starter articles, not operator-approved troubleshooting documentation.
- Retrieval quality depends on the available article content and similarity threshold.
- LLM-generated responses require human verification.
- Groq API usage depends on network availability, model availability, and account rate limits.
- The fallback generator assembles knowledge-based responses rather than generating new LLM responses.
- The system is a prototype and has not been validated for production telecom operations.

---

## 13. Future Enhancements

- Expand the knowledge base with verified telecom operator documentation.
- Improve retrieval using semantic embeddings and hybrid search.
- Add retrieval and response-quality evaluation.
- Integrate Jira for escalation and ticket tracking.
- Add SMTP-based automatic email notifications.
- Implement SLA monitoring and alerts.
- Improve authentication and role-based access control.
- Add feedback collection from support agents to improve resolution quality.

---

**Project:** SupportPilot AI-Powered Customer Support Platform
**Domain:** Telecommunications
**Team:** Team C
**Milestones:** Milestone 1 Intelligent Ticket Management; Milestone 2  RAG-Based Resolution Assistance
