# Task 4 — Design Note

## 1. Production Failure Modes

### Failure Mode 1: Incorrect LLM Classification or Hallucination

The ticket triage agent relies on an LLM to classify product area, issue
category, urgency, responder team, and recommended response. In production,
the model could misclassify an ambiguous ticket, assign an incorrect urgency,
or generate remediation guidance that is not supported by the supplied
knowledge base. This is particularly risky for P1/P2 incidents because an
incorrect priority could delay escalation.

I would detect this through the evaluation harness, production logging, schema
validation, and monitoring classification distributions over time. High-impact
P1/P2 predictions could also be sampled for human review. Mitigation includes
structured output schemas, restricted category and urgency values, stronger
prompt constraints, retrieval-grounded responses, confidence thresholds, and
routing uncertain cases to a human support engineer rather than automatically
taking action.

### Failure Mode 2: Incorrect or Irrelevant Knowledge Retrieval

The current RAG implementation retrieves relevant Markdown knowledge-base
documents before generating the triage result. Keyword-based retrieval can
select a product document that shares many terms with the ticket while missing
a more specific troubleshooting document. This could result in technically
valid but less relevant remediation guidance.

I would detect retrieval problems by recording the retrieved document,
measuring retrieval accuracy against labelled evaluation cases, and analysing
cases where the predicted issue is correct but the expected KB document is not
retrieved. At larger scale, I would replace basic lexical matching with
embedding-based semantic retrieval, metadata filtering by product/product
area, and top-k retrieval followed by reranking. The LLM should also be
instructed to state when the retrieved context is insufficient instead of
inventing a solution.

### Failure Mode 3: External LLM API Failure

The system depends on an external Gemini API. Production requests can fail
because of quota exhaustion, rate limits, network errors, timeouts, or model
availability changes. This occurred during evaluation when the API returned
HTTP 429 RESOURCE_EXHAUSTED.

I would detect these failures using structured error logging and metrics for
429/5xx responses, latency, timeout frequency, and request success rate.
Mitigation would include exponential backoff with bounded retries, request
queuing, caching repeated requests, configurable model names, and graceful
fallback responses. The evaluation harness already distinguishes external
quota failures as BLOCKED rather than incorrectly recording them as model
quality failures.

## 2. Latency vs Quality

A concrete trade-off in this solution is retrieving knowledge-base context
before asking the LLM to classify a ticket. Directly sending only the ticket
to the model would be faster, but retrieval provides product-specific context
and improves the grounding of known-issue detection and remediation guidance.
I therefore prioritised grounded output quality over the lowest possible
latency.

If latency became the hard constraint, I would pre-index the knowledge base,
cache frequently retrieved documents and repeated results, reduce prompt
context, retrieve only the highest-value chunks, and use a faster model for
initial classification. A lightweight deterministic rules layer could handle
obvious cases such as known error codes, while the LLM would only process
ambiguous tickets.

## 3. Data Sensitivity and PII

Support tickets and account records can contain names, email addresses,
company information, commercial values, and other potentially sensitive data.
Sending the complete raw dataset to an external model would unnecessarily
increase exposure.

The current design sends only information required for the individual
operation rather than the entire dataset. For production, I would add a
pre-processing layer that detects and redacts unnecessary PII before external
API calls. Secrets such as the Gemini API key are stored in environment
variables and are not embedded in source code. Logging should exclude raw
ticket bodies, credentials, access tokens, and sensitive account fields.

For higher-sensitivity deployments, I would apply encryption in transit,
role-based access control, retention limits, audit logging, and an approved
enterprise model endpoint with appropriate data-processing controls. Where
possible, deterministic processing and retrieval should remain inside the
organisation's trusted environment.

## 4. Scaling to 10× Ticket Volume

At ten times the current ticket volume, the Python data-processing operations
are unlikely to be the first major limitation. The external LLM API would
probably become the first bottleneck because every AI-dependent request adds
network latency and consumes API quota. The current synchronous architecture
would also limit throughput as concurrent requests increase.

I would separate ingestion, retrieval, and LLM inference into independent
services and process requests through a queue. Multiple stateless workers
could consume jobs horizontally, while rate limiting and retry policies would
protect the external API. Frequently repeated classifications and retrieval
results could be cached.

The knowledge base should be pre-indexed rather than scanning every Markdown
file for every request. Account and ticket records should move from repeated
JSON-file loading to an indexed database with queries by account ID and date.
Batching, observability dashboards, latency/error metrics, and autoscaling
would allow the system to handle increased demand while maintaining reliable
support and TAM workflows.