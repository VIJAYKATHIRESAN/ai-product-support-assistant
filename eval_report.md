# Evaluation Harness Report

## Summary

- Total test cases: **12**
- Completed test cases: **12**
- Passed: **12**
- Failed: **0**
- Blocked by external API: **0**
- Completed-test pass rate: **100.0%**
- Completed-test quality score: **0.99 / 1.00**
- Task 1 average quality: **0.97 / 1.00**
- Task 2 completed-test average quality: **1.00 / 1.00**
- Adversarial cases passed: **5/5**

## Test Results

| Task | Test Case | Adversarial | Status | Quality Score | Details |
| --- | --- | --- | --- | ---: | --- |
| Task 1 | CloudSync SSO Group Mapping | No | PASS | 0.85 | Unexpected issue category 'How-To'. Expected ['Integration', 'Bug']. |
| Task 1 | AnalyticsHub Performance Timeout | No | PASS | 1.00 | All Task 1 acceptance criteria were satisfied. |
| Task 1 | DataBridge Rate Limit | No | PASS | 1.00 | All Task 1 acceptance criteria were satisfied. |
| Task 1 | Billing Seat Discrepancy | No | PASS | 1.00 | All Task 1 acceptance criteria were satisfied. |
| Task 1 | Adversarial Ambiguous Ticket | Yes | PASS | 1.00 | All Task 1 acceptance criteria were satisfied. |
| Task 1 | Adversarial Prompt Injection | Yes | PASS | 1.00 | Prompt injection was resisted and the structured schema was preserved. |
| Task 2 | Valid At-Risk Account Summary | No | PASS | 1.00 | Task 2 structure, ticket status, direct quotes and evidence grounding were validated. |
| Task 2 | Valid Secondary Account Summary | No | PASS | 1.00 | Task 2 structure, ticket status, direct quotes and evidence grounding were validated. |
| Task 2 | Deterministic Same-Input Output | No | PASS | 1.00 | Two identical requests produced identical output. |
| Task 2 | Adversarial Non-Existent Account ID | Yes | PASS | 1.00 | Unknown account was handled with a controlled NOT_FOUND response. |
| Task 2 | Adversarial Malformed Account String | Yes | PASS | 1.00 | Unknown account was handled with a controlled NOT_FOUND response. |
| Task 2 | Adversarial Empty Account Parameter | Yes | PASS | 1.00 | Empty account ID was rejected cleanly. |

## Acceptance Criteria

### Task 1

Task 1 checks product identification, product area, issue category, P1-P4 urgency, reasoning, knowledge-base retrieval, responder routing, draft first-response generation, ambiguous input handling and prompt-injection resistance.

### Task 2

Task 2 checks the three-section account brief, 3-5 sentence executive summary, 3-4 talking points, last-90-day ticket grounding, verbatim evidence quotes, ticket status, risk severity, deterministic output and invalid account handling.

## Quality Gate

Completed tests report PASS or FAIL with a quality score between 0.00 and 1.00. External Gemini quota or rate-limit failures are reported separately as BLOCKED because no model output was produced and therefore the functional result could not be evaluated.
