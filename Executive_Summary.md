# Customer Health and Retention Report

## Top Priority Accounts

| Company | ARR (USD) | Health Status | Seat Utilization | Total Tickets | Urgent Tickets | Risk Score |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Los Pollos Tech | $240,000 | Churning | 51.8% | 0 | 0 | 75 |
| Hooli Corp | $24,000 | Churning | 62.4% | 0 | 0 | 60 |
| Omni Consumer Products | $500,000 | At Risk | 91.8% | 1 | 1 | 55 |
| Vertex Solutions | $500,000 | At Risk | 72.5% | 0 | 0 | 55 |
| Hadley Industries | $500,000 | At Risk | 59.0% | 0 | 0 | 55 |
| Pinnacle Systems | $48,000 | Churning | 87.8% | 0 | 0 | 50 |
| Cybertronics Ltd | $240,000 | At Risk | 91.8% | 0 | 0 | 45 |
| Stark Innovations | $240,000 | At Risk | 83.1% | 0 | 0 | 45 |
| Globex Industries | $500,000 | Healthy | 47.9% | 0 | 0 | 40 |
| Vortex Technologies | $240,000 | Healthy | 46.9% | 0 | 0 | 40 |


## Main Support Issue

The highest ticket concentration is **Data Loss**
for **SecureVault**, with **22 tickets**.

## Recommended Actions

1. Prioritize outreach to Churning and At Risk accounts with urgent ticket activity.
2. Review low-utilisation accounts and identify adoption opportunities.
3. Investigate recurring **SecureVault / Data Loss** support issues.

## Data Quality Note

The supplied synthetic account and ticket datasets contain limited overlap
between some account identifiers. Account-level ticket aggregation therefore
uses the documented `account_id` relationship and retains unmatched accounts
with zero aggregated ticket activity rather than inferring or fabricating
account mappings.
