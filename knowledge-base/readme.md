# AI Engineer - Product Support Assessment

## Overview

This project implements an AI-assisted product support workflow using the
provided synthetic customer accounts, support tickets, and product
knowledge-base files.

The solution contains:

- Task 1: Intelligent Ticket Triage Agent
- Task 2: TAM Account Health Summariser
- Task 3: Evaluation Harness
- Task 4: Production Design Note
- Bonus: Customer Health and Retention Analysis

---

## Project Structure

.
├── triage.py
├── tam_summariser.py
├── eval_harness.py
├── analysis.py
├── accounts.json
├── tickets.json
├── knowledge-base/
├── eval_report.md
├── Executive_Summary.md
├── account_health_summary.csv
├── priority_risk_accounts.csv
├── top_risk_accounts.png
├── .env.example
└── README.md

---

## Setup

### 1. Create a virtual environment

python3 -m venv .venv

### 2. Activate the virtual environment

macOS / Linux:

source .venv/bin/activate

Windows:

.venv\Scripts\activate

### 3. Install dependencies

pip install google-genai pydantic python-dotenv pandas matplotlib

### 4. Configure the Gemini API key

Create a local `.env` file:

GEMINI_API_KEY=your_api_key_here

Optional:

GEMINI_MODEL=gemini-3.6-flash

The real `.env` file should not be committed to source control.

---

# Task 1 - Intelligent Ticket Triage Agent

File:

triage.py

The triage agent accepts a free-text support request and produces a structured
support classification.

It determines:

- Product
- Product area
- Issue category
- P1-P4 urgency
- Reasoning
- Ticket summary
- Known-issue match
- Relevant knowledge-base document
- Recommended responder team
- Remediation steps
- Draft first response

The supplied Markdown knowledge base is searched before the LLM call.
Error-code matches, filename/product matches, and keyword overlap are used
to select relevant context.

Structured output validation is performed using Pydantic.

### Run

python triage.py

---

# Task 2 - TAM Account Health Summariser

File:

tam_summariser.py

The TAM summariser accepts an account ID and combines information from:

- accounts.json
- tickets.json

Only tickets belonging to the requested account within the dataset's last
90-day window are considered.

The output contains exactly three sections:

1. executive_summary
2. open_risks
3. recommended_talking_points

Seat utilisation is calculated deterministically in Python.

Potential churn and escalation tickets are pre-screened before the LLM call.
Generated risk evidence is validated against the original ticket to ensure
that the ticket ID, status, and evidence quote are grounded in the supplied
dataset.

### Run

python tam_summariser.py

---

# Task 3 - Evaluation Harness

File:

eval_harness.py

The evaluation harness tests the Task 1 and Task 2 implementations.

It includes normal and adversarial cases such as:

- Product classification
- Issue-category classification
- Urgency classification
- Knowledge-base retrieval
- Ambiguous support tickets
- Prompt injection
- Valid TAM summaries
- Invalid account IDs
- Malformed account input
- Empty account input
- Deterministic same-input behaviour

The harness generates:

eval_report.md

Each completed test is reported with a PASS/FAIL result and quality score.

External Gemini quota or rate-limit failures are reported separately as
BLOCKED because no model output is available to evaluate.

### Run

python eval_harness.py

---

# Bonus - Customer Health Analysis

File:

analysis.py

The analysis combines the supplied account and ticket datasets to create
account-level health and retention outputs.

Generated files include:

- account_health_summary.csv
- priority_risk_accounts.csv
- top_risk_accounts.png
- Executive_Summary.md

The analysis calculates seat utilisation, support-ticket counts and a
deterministic risk score to identify priority customer accounts.

### Run

python analysis.py

---

# Task 4 - Production Design Considerations

The production design review covers four areas:

## Failure Modes

The main production risks considered are:

1. Incorrect LLM classification or hallucination
2. Incorrect or irrelevant knowledge retrieval
3. External LLM API failures

Potential mitigations include structured schemas, evidence validation,
human-review rules, improved semantic retrieval, retries, caching and
graceful failure handling.

## Latency vs Quality

Knowledge-base retrieval adds processing time but improves grounding and
reduces unsupported remediation guidance.

For latency-sensitive production workloads, retrieval could be pre-indexed,
frequent results cached, context reduced, and deterministic rules used for
obvious cases.

## Data Sensitivity

Only the minimum required ticket and account information should be sent to
the external model.

API credentials are stored in environment variables rather than source code.

Production systems should additionally use PII redaction, access control,
secure logging, encryption and appropriate retention policies.

## Scaling

At approximately 10x ticket volume, external LLM latency and API quota are
likely to become important bottlenecks.

Potential improvements include:

- Request queues
- Stateless workers
- Rate limiting
- Bounded retries
- Caching
- Pre-indexed knowledge retrieval
- Database-backed account/ticket queries
- Monitoring and autoscaling

---

# Known Limitations

- The supplied account and ticket data are synthetic.
- The solution depends on an external Gemini API for AI-generated outputs.
- API quota or rate limits can prevent some evaluation cases from completing.
- Knowledge-base retrieval currently uses deterministic lexical matching
  rather than a production vector database or embedding-based retrieval.
- Static JSON files are appropriate for this assessment but would normally
  be replaced by indexed persistent storage in production.

---

# Example Execution

Task 1:

python triage.py

Task 2:

python tam_summariser.py

Task 3:

python eval_harness.py

Bonus analysis:

python analysis.py

---

# Security

The Gemini API key must be stored only in the local `.env` file.

Do not commit `.env` or any real API credentials to the repository.

The `.env.example` file should contain only placeholder configuration.

Example:

GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.6-flash

---

# Submission Notes

The implementation prioritises:

- Grounded AI responses
- Structured output
- Deterministic preprocessing
- Input validation
- Knowledge-base retrieval
- Evidence validation
- Adversarial testing
- Graceful external API failure handling
- Clear separation between deterministic Python logic and LLM reasoning