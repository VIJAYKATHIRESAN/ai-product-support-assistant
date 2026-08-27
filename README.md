# AI Product Support & TAM Assistant

Production-grade AI tooling for Technical Support and Technical Account Management workflows. The project implements intelligent support-ticket triage, TAM account health summarisation, systematic LLM evaluation, and a lightweight Streamlit interface.

## Features

- Intelligent support ticket classification and routing
- Knowledge-base retrieval for known issues
- P1-P4 urgency classification
- Recommended responder team and draft first response
- TAM account health summarisation
- Last-90-day ticket analysis
- Churn and escalation risk detection
- Deterministic structured outputs
- Automated evaluation harness with adversarial tests
- Streamlit user interface
- GitHub Actions CI
- Prompt version tracking

## Project Structure

```text
analysis.py                 Account health analysis
triage.py                   Task 1 ticket triage agent
tam_summariser.py           Task 2 TAM account summariser
eval_harness.py             Task 3 evaluation harness
eval_report.md              Evaluation results
design_note.md               Task 4 production design note
app.py                      Streamlit UI
accounts.json               Mock account dataset
tickets.json                Mock support ticket dataset
knowledge-base/             Product knowledge base
requirements.txt            Python dependencies
.env.example                Environment variable template
.github/workflows/          GitHub Actions CI
```

## Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/VIJAYKATHIRESAN/ai-product-support-assistant.git
cd ai-product-support-assistant
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local `.env` file based on `.env.example`:

```text
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

The real `.env` file is excluded from Git and must never be committed.

## Task 1 — Intelligent Ticket Triage Agent

Task 1 accepts a support ticket and produces structured output containing:

- Product
- Product area
- Issue category
- Urgency tier
- Summary and reasoning
- Known issue
- Matched knowledge-base document
- Recommended responder team
- Remediation steps
- Draft first response

Run:

```bash
python triage.py
```

Example classification:

```text
Product: CloudSync
Issue Category: Integration
Urgency: P2
Product Area: Permissions / SSO Integration
Matched KB Document: cloudsync.md
Recommended Responder Team: Identity and Access Management / Support Team
```

The pipeline retrieves relevant information from the supplied Markdown knowledge base and constrains the LLM to structured output.

## Task 2 — TAM Account Health Summariser

Task 2 accepts an account ID and generates a three-section TAM brief using account information and the last 90 days of support-ticket history.

Run:

```bash
python tam_summariser.py
```

Example:

```text
Account: ACC-3336

Executive Summary:
Omni Consumer Products has an ARR of $500,000, a health status of At Risk,
and a renewal date of 2026-08-19.

Open Risks:
Ticket-level churn and escalation risks are identified when supported by
evidence.

Recommended Talking Points:
- Review recent P1 incidents and currently open tickets.
- Discuss competitive-vendor evaluation ahead of renewal.
- Review product usage and seat-utilisation trends.
```

Risk flags are grounded in ticket evidence, including direct quotes where applicable. Output generation is configured for deterministic behaviour for identical inputs.

## Task 3 — Evaluation Harness

The evaluation harness systematically evaluates Tasks 1 and 2 using normal and adversarial cases.

Run:

```bash
python eval_harness.py
```

Latest evaluation:

```text
Total test cases: 12
Completed test cases: 12
Passed: 12
Failed: 0
Blocked by external API: 0
Completed-test pass rate: 100.0%
Completed-test quality score: 0.99 / 1.00
Adversarial cases passed: 5/5
```

Detailed results are available in [eval_report.md](eval_report.md).

The harness checks classification, routing, urgency, knowledge retrieval, structured output, account summarisation, risk grounding, deterministic behaviour, invalid inputs and prompt-injection resistance.

## Task 4 — Design Note

Production considerations including failure modes, latency versus quality, data sensitivity/PII handling, and scaling to 10× ticket volume are documented in:

[design_note.md](design_note.md)

## Streamlit Demo

A lightweight interface is provided for non-technical users to interact with Task 1 and Task 2.

Run:

```bash
python -m streamlit run app.py
```

The interface provides:

- Ticket triage
- Structured classification results
- TAM account brief generation
- Risk and talking-point presentation

## Continuous Integration

GitHub Actions automatically runs the evaluation harness on repository pushes and pull requests.

Workflow:

```text
.github/workflows/evaluation.yml
```

The CI pipeline:

1. Checks out the repository
2. Sets up Python
3. Installs project dependencies
4. Runs `eval_harness.py`
5. Reports workflow success or failure

## Prompt Versioning

Task 1 and Task 2 prompts use explicit version identifiers so prompt changes can be tracked independently from application logic.

Current versions:

```text
TRIAGE_PROMPT_VERSION = "v1.0"
TAM_PROMPT_VERSION = "v1.0"
```

Prompt changes are documented in `PROMPT_CHANGELOG.md`.

## Security

- API credentials are loaded from environment variables.
- `.env` is excluded through `.gitignore`.
- `.env.example` contains placeholders only.
- Support-ticket content is treated as untrusted input.
- Prompt-injection instructions inside tickets are not followed.
- LLM responses use structured schemas.
- Only the supplied mock datasets and knowledge base are used.

## Technologies

Python, Google Gemini API, Pydantic, Pandas, Matplotlib, Streamlit and GitHub Actions.

## Evaluation Summary

The current evaluation harness completes all 12 test cases with a 100% completed-test pass rate and a quality score of 0.99/1.00.