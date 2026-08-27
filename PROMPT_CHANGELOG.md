# Prompt Changelog

This file tracks prompt versions used by the AI components of the project.

## v1.0 — Ticket Triage Prompt

**Component:** `triage.py`  
**Version:** `TRIAGE_PROMPT_VERSION = "v1.0"`

Initial production prompt for the intelligent ticket triage agent.

Key behaviour:
- Classifies product, product area, issue category and P1-P4 urgency.
- Uses retrieved knowledge-base context for grounding.
- Produces structured output using a defined response schema.
- Treats customer ticket content as untrusted input.
- Includes prompt-injection resistance instructions.
- Prevents unsupported fixes, commitments and external information.

## v1.0 — TAM Account Health Prompt

**Component:** `tam_summariser.py`  
**Version:** `TAM_PROMPT_VERSION = "v1.0"`

Initial production prompt for TAM account health summarisation.

Key behaviour:
- Generates a three-section TAM account brief.
- Uses account information and relevant ticket history.
- Identifies churn and escalation risks from available evidence.
- Requires evidence grounding for ticket-level risks.
- Produces structured JSON output.
- Uses deterministic generation settings for consistent results.

## Versioning Policy

Prompt behaviour changes should increment the relevant prompt version and be recorded in this changelog so that evaluation results can be associated with the prompt version that produced them.