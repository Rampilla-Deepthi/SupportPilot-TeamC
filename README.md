# SupportPilot – AI-Powered Customer Support Platform

**Milestone 1 | Telecom Domain | Team C**

SupportPilot is an AI-powered customer support prototype designed for the telecommunications sector. It helps classify customer complaints, identify severity and priority, and manage support tickets through a centralized dashboard.

## Project Overview

Telecom customers frequently experience problems such as network interruptions, slow internet, billing issues and data usage concerns. SupportPilot aims to make complaint handling more organized by using machine learning and automated ticket management.

## Key Features

- **AI Complaint Classification:** Uses TF-IDF and Logistic Regression to categorize customer complaints.
- **Confidence-Based Review:** Flags predictions below the 70% confidence threshold for human review.
- **Severity Analysis:** Uses keyword-based rules to identify complaint severity.
- **Priority Assignment:** Maps severity levels to P1, P2, P3 and P4 priorities.
- **Ticket Management:** Stores tickets in an SQLite database.
- **Dashboard:** Displays ticket statistics and category, severity and status charts.
- **Ticket Details:** Allows users to view individual ticket information.
- **Search and Filters:** Helps locate tickets using complaint text, category, severity and priority.
- **Status Management:** Supports Open, In Progress, Resolved and Escalated ticket statuses.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Classification Algorithm | Logistic Regression |
| Database | SQLite |
| Data Processing | Pandas, NumPy |
| Model Storage | Joblib |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Charts | Chart.js |

## Dataset

This project uses the Comcast Telecom Consumer Complaints dataset obtained from Kaggle.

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

## Model Evaluation

The baseline and augmented models were evaluated using a held-out test set.

| Metric | Baseline | Augmented |
|---|---:|---:|
| Accuracy | 86.97% | 87.19% |
| Macro F1-score | 0.8279 | 0.8317 |

The augmented model also achieved 100% accuracy on a small set of 15 manually labelled examples. This is an exploratory result, not evidence of production-level accuracy.

## Severity and Priority Mapping

| Severity | Priority |
|---|---|
| Critical | P1 |
| High | P2 |
| Medium | P3 |
| Low | P4 |

Severity is currently determined through keyword-based rules rather than a separately trained severity model.

## Project Structure

```text
SupportPilot-TeamC/
│
├── app.py
├── classifier.py
├── database.py
├── severity.py
├── train_model.py
├── train_classifier.py
│
├── data/
│   ├── Comcast.csv
│   ├── Comcast_cleaned.csv
│   ├── telecom_ml_dataset.csv
│   └── telecom_supplementary_examples.csv
│
├── models/
│   ├── telecom_classifier.pkl
│   ├── telecom_classifier_baseline.pkl
│   └── telecom_classifier_augmented.pkl
│
├── templates/
│   ├── index.html
│   └── ticket_details.html
│
├── static/
│   └── css/
│       └── style.css
│
├── requirements.txt
└── README.md
```

## Installation and Setup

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

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

### 6. Open the dashboard

Visit:

```text
http://127.0.0.1:5000
```

The application loads the trained classifier from the `models/` directory. The trained model files should be present before starting the application.

## Current Project Scope

Milestone 1 currently includes:

- Telecom complaint classification.
- Confidence-based human review.
- Rule-based severity and priority assignment.
- Flask web application.
- SQLite ticket storage.
- Dashboard analytics.
- Ticket search, filtering and status updates.

Advanced diagnosis, knowledge-base retrieval, automated resolution, Jira integration and email notifications are planned extensions and are not part of the currently implemented Milestone 1 functionality.

## Future Enhancements

- Knowledge-base-based solution retrieval.
- AI-powered complaint diagnosis.
- Automated ticket resolution.
- Jira integration for escalated tickets.
- Email notifications.
- Improved classification using manually verified training data.

---

**Project:** SupportPilot – AI-Powered Customer Support Platform  
**Domain:** Telecommunications  
**Milestone:** 1  
**Team:** Team C
