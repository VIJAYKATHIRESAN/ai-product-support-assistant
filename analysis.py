import json
import pandas as pd
import matplotlib.pyplot as plt


# Supporting batch account-health analysis

with open("accounts.json", "r", encoding="utf-8") as file:
    accounts = json.load(file)

with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

accounts_df = pd.DataFrame(accounts)
tickets_df = pd.DataFrame(tickets)


# Clean account data

accounts_df["customer_since"] = pd.to_datetime(
    accounts_df["customer_since"],
    errors="coerce"
)

accounts_df["health_status"] = (
    accounts_df["health_status"]
    .fillna("Unknown")
)

licensed_seats = accounts_df[
    "seats_licensed"
].replace(0, pd.NA)

accounts_df["seat_utilization"] = (
    accounts_df["seats_active"]
    / licensed_seats
    * 100
).fillna(0)


# Aggregate ticket activity by account

ticket_counts = (
    tickets_df.groupby("account_id")
    .agg(
        total_tickets=(
            "ticket_id",
            "count"
        ),
        urgent_tickets=(
            "urgency",
            lambda urgency: (
                urgency.astype(str)
                .str.upper()
                .isin(["P1", "P2"])
                .sum()
            )
        )
    )
    .reset_index()
)


# Join using account_id because it is the documented dataset relationship.
# Some synthetic records may not have matching account IDs, so unmatched
# accounts remain in the analysis with zero aggregated ticket activity.

account_health = accounts_df.merge(
    ticket_counts,
    on="account_id",
    how="left"
)

account_health["total_tickets"] = (
    account_health["total_tickets"]
    .fillna(0)
    .astype(int)
)

account_health["urgent_tickets"] = (
    account_health["urgent_tickets"]
    .fillna(0)
    .astype(int)
)


# Calculate an explainable account-priority score

def calculate_risk(account):
    risk_score = 0

    health_status = str(
        account["health_status"]
    ).strip().title()

    if health_status == "Churning":
        risk_score += 50
    elif health_status == "At Risk":
        risk_score += 30

    if account["seat_utilization"] < 50:
        risk_score += 25
    elif account["seat_utilization"] < 75:
        risk_score += 10

    risk_score += (
        account["urgent_tickets"] * 10
    )

    if account["total_tickets"] > 5:
        risk_score += 15

    if account["arr_usd"] >= 200000:
        risk_score += 15

    return risk_score


account_health["risk_score"] = (
    account_health.apply(
        calculate_risk,
        axis=1
    )
)


# Sort accounts by priority

priority_accounts = (
    account_health.sort_values(
        by=[
            "risk_score",
            "arr_usd",
            "urgent_tickets"
        ],
        ascending=[
            False,
            False,
            False
        ]
    )
)


# Identify the most common support issue

issue_counts = (
    tickets_df.groupby(
        [
            "product",
            "category"
        ]
    )
    .size()
    .reset_index(
        name="ticket_count"
    )
    .sort_values(
        by=[
            "ticket_count",
            "product"
        ],
        ascending=[
            False,
            True
        ]
    )
)

top_issue = issue_counts.iloc[0]


# Export account-level analysis

account_health.to_csv(
    "account_health_summary.csv",
    index=False
)

priority_accounts.to_csv(
    "priority_risk_accounts.csv",
    index=False
)


# Generate chart for top-risk accounts

top_risk_accounts = (
    priority_accounts
    .head(10)
    .sort_values(
        "arr_usd",
        ascending=True
    )
)

plt.figure(
    figsize=(10, 5)
)

plt.barh(
    top_risk_accounts["company"],
    top_risk_accounts["arr_usd"]
)

plt.xlabel(
    "ARR (USD)"
)

plt.ylabel(
    "Company"
)

plt.title(
    "ARR of Top 10 Highest-Risk Accounts"
)

plt.tight_layout()

plt.savefig(
    "top_risk_accounts.png",
    dpi=300
)

plt.close()


# Generate executive Markdown report

report = """# Customer Health and Retention Report

## Top Priority Accounts

| Company | ARR (USD) | Health Status | Seat Utilization | Total Tickets | Urgent Tickets | Risk Score |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
"""

for _, account in (
    priority_accounts
    .head(10)
    .iterrows()
):
    report += (
        f"| {account['company']} "
        f"| ${account['arr_usd']:,.0f} "
        f"| {account['health_status']} "
        f"| {account['seat_utilization']:.1f}% "
        f"| {account['total_tickets']} "
        f"| {account['urgent_tickets']} "
        f"| {account['risk_score']} |\n"
    )


report += f"""

## Main Support Issue

The highest ticket concentration is **{top_issue['category']}**
for **{top_issue['product']}**, with **{top_issue['ticket_count']} tickets**.

## Recommended Actions

1. Prioritize outreach to Churning and At Risk accounts with urgent ticket activity.
2. Review low-utilisation accounts and identify adoption opportunities.
3. Investigate recurring **{top_issue['product']} / {top_issue['category']}** support issues.

## Data Quality Note

The supplied synthetic account and ticket datasets contain limited overlap
between some account identifiers. Account-level ticket aggregation therefore
uses the documented `account_id` relationship and retains unmatched accounts
with zero aggregated ticket activity rather than inferring or fabricating
account mappings.
"""


with open(
    "Executive_Summary.md",
    "w",
    encoding="utf-8"
) as file:
    file.write(report)


print(
    "Account-health analysis completed."
)

print(
    "Generated:"
)

print(
    "- account_health_summary.csv"
)

print(
    "- priority_risk_accounts.csv"
)

print(
    "- top_risk_accounts.png"
)

print(
    "- Executive_Summary.md"
)