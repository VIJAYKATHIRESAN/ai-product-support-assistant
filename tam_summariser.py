import json
import os
import re
import warnings
import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(override=True)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
DETERMINISTIC_SEED = 42
LAST_90_DAYS = 90
TAM_PROMPT_VERSION = "v1.0"

print("Using Gemini model:", MODEL_NAME)

warnings.filterwarnings("ignore", message=".*Direct use of automatic function calling.*")
logging.getLogger("google.genai").setLevel(logging.ERROR)
logging.getLogger("google_genai").setLevel(logging.ERROR)

CHURN_AND_ESCALATION_PATTERNS = [
    "cancel", "cancellation", "non-renew", "non renewal", "not renew",
    "competitor", "competing vendor", "alternative vendor", "pricing review",
    "procurement", "frustrat", "unhappy", "dissatisfied", "poor support",
    "response time", "escalat", "executive", "data loss", "security incident",
    "outage", "critical", "blocked", "downtime", "sla"
]

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "executive_summary": {"type": "string"},
        "open_risks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "risk": {"type": "string"},
                    "severity": {
                        "type": "string",
                        "enum": ["High", "Medium", "Low"]
                    },
                    "ticket_id": {"type": "string"},
                    "ticket_status": {"type": "string"},
                    "evidence_quote": {"type": "string"},
                    "explanation": {"type": "string"}
                },
                "required": [
                    "risk",
                    "severity",
                    "ticket_id",
                    "ticket_status",
                    "evidence_quote",
                    "explanation"
                ]
            }
        },
        "recommended_talking_points": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "executive_summary",
        "open_risks",
        "recommended_talking_points"
    ]
}

def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add the real API key to your local .env file."
        )

    return genai.Client(api_key=api_key)

def load_json_file(filename: str) -> List[Dict[str, Any]]:
    if not os.path.exists(filename):
        raise FileNotFoundError(f"{filename} was not found.")

    try:
        with open(filename, "r", encoding="utf-8") as file:
            records = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{filename} contains invalid JSON."
        ) from error

    if not isinstance(records, list):
        raise ValueError(
            f"{filename} must contain a JSON list."
        )

    return records

def parse_ticket_date(date_value: Any) -> Optional[datetime]:
    if date_value is None:
        return None

    date_text = str(date_value).strip()

    if not date_text:
        return None

    try:
        parsed_date = datetime.fromisoformat(
            date_text.replace("Z", "+00:00")
        )

        if parsed_date.tzinfo is None:
            parsed_date = parsed_date.replace(
                tzinfo=timezone.utc
            )

        return parsed_date

    except ValueError:
        pass

    fallback_formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d-%m-%Y",
        "%m/%d/%Y"
    ]

    for date_format in fallback_formats:
        try:
            return datetime.strptime(
                date_text,
                date_format
            ).replace(
                tzinfo=timezone.utc
            )
        except ValueError:
            continue

    return None

def get_dataset_reference_date(
    support_tickets: List[Dict[str, Any]]
) -> datetime:
    valid_dates = [
        parsed_date
        for ticket in support_tickets
        if (
            parsed_date := parse_ticket_date(
                ticket.get("created_at")
            )
        ) is not None
    ]

    if not valid_dates:
        raise ValueError(
            "No valid created_at dates were found in tickets.json."
        )

    return max(valid_dates)

def get_last_90_day_tickets(
    support_tickets: List[Dict[str, Any]],
    account_id: str,
    reference_date: datetime
) -> List[Dict[str, Any]]:
    cutoff_date = reference_date - timedelta(
        days=LAST_90_DAYS
    )

    normalized_account_id = str(
        account_id
    ).strip()

    account_tickets = []

    for ticket in support_tickets:
        ticket_account_id = str(
            ticket.get("account_id") or ""
        ).strip()

        if ticket_account_id != normalized_account_id:
            continue

        created_at = parse_ticket_date(
            ticket.get("created_at")
        )

        if (
            created_at is not None
            and cutoff_date <= created_at <= reference_date
        ):
            account_tickets.append(ticket)

    account_tickets.sort(
        key=lambda ticket: (
            parse_ticket_date(
                ticket.get("created_at")
            )
            or datetime.min.replace(
                tzinfo=timezone.utc
            ),
            str(
                ticket.get("ticket_id") or ""
            )
        )
    )

    return account_tickets

def prepare_account_context(
    account: Dict[str, Any]
) -> Dict[str, Any]:
    account_context = dict(account)

    try:
        licensed_seats = float(
            account.get("seats_licensed") or 0
        )

        active_seats = float(
            account.get("seats_active") or 0
        )

        seat_utilization = (
            round(
                (active_seats / licensed_seats) * 100,
                1
            )
            if licensed_seats > 0
            else None
        )

    except (TypeError, ValueError):
        seat_utilization = None

    account_context[
        "calculated_seat_utilization_percent"
    ] = seat_utilization

    return account_context

def detect_candidate_risk_tickets(
    account_tickets: List[Dict[str, Any]]
) -> List[str]:
    candidate_ticket_ids = []

    for ticket in account_tickets:
        subject = str(
            ticket.get("subject") or ""
        )

        body = str(
            ticket.get("body") or ""
        )

        ticket_text = (
            f"{subject} {body}"
        ).lower()

        contains_risk_signal = any(
            pattern in ticket_text
            for pattern in CHURN_AND_ESCALATION_PATTERNS
        )

        urgency = str(
            ticket.get("urgency") or ""
        ).upper()

        issue_category = str(
            ticket.get("category") or ""
        ).lower()

        if (
            contains_risk_signal
            or urgency in {"P1", "P2"}
            or issue_category == "data loss"
        ):
            ticket_id = str(
                ticket.get("ticket_id") or ""
            ).strip()

            if ticket_id:
                candidate_ticket_ids.append(
                    ticket_id
                )

    return sorted(
        set(candidate_ticket_ids)
    )

def build_prompt(
    account_context: Dict[str, Any],
    account_tickets: List[Dict[str, Any]],
    reference_date: datetime
) -> str:
    candidate_risk_ticket_ids = (
        detect_candidate_risk_tickets(
            account_tickets
        )
    )

    return f"""
You are a Technical Account Management AI assistant.
    Prompt Version: {TAM_PROMPT_VERSION}
Generate a concise and actionable QBR account brief using ONLY:
1. the supplied ACCOUNT DATA
2. the supplied LAST 90 DAYS OF TICKETS

Do not use external information.
Do not invent customer statements, incidents, ticket IDs, metrics,
technical fixes, sentiment, commitments, timelines or business risks.

DATASET REFERENCE DATE
----------------------
{reference_date.date().isoformat()}

ACCOUNT DATA
------------
{json.dumps(account_context, indent=2, sort_keys=True)}

LAST 90 DAYS OF TICKETS
-----------------------
{json.dumps(account_tickets, indent=2, sort_keys=True)}

PRE-SCREENED POSSIBLE RISK TICKET IDS
-------------------------------------
{json.dumps(candidate_risk_ticket_ids)}

REQUIRED OUTPUT
---------------

Return exactly these three top-level sections:

1. executive_summary

Write exactly 3 to 5 concise sentences.

Use only supplied information. Where available, consider:
- ARR
- account health
- seat utilization
- usage trend
- recent ticket volume and severity
- renewal context
- escalation context

Do not invent missing or null information.

When referring to primary_contact, describe that person only as the
primary contact. Do not infer that they lead or own the account.

2. open_risks

Include current risks and recent ticket-level issues that remain
relevant to account health or the QBR.

A ticket may be flagged for:
- cancellation or non-renewal risk
- competitor evaluation
- customer frustration
- pricing or procurement concerns
- severe or repeated incidents
- data loss or security concerns
- major outages or blocked users
- SLA or response-time complaints
- executive escalation

Each item must contain:
- risk
- severity
- ticket_id
- ticket_status
- evidence_quote
- explanation

Rules:
- ticket_status must exactly match the source ticket.
- evidence_quote must be copied VERBATIM from the subject or body
  of the same ticket.
- Do not paraphrase evidence_quote.
- Do not invent ticket IDs.
- Pre-screened IDs are only candidates.
- P1/P2 alone does not automatically mean churn risk.
- Closed or Resolved tickets must be described as recent flagged
  issues or historical account-risk signals, not unresolved tickets.
- Ordinary how-to or feature-request tickets should not be flagged
  without genuine churn or escalation evidence.
- Return an empty list when no legitimate ticket-level risk exists.

3. recommended_talking_points

Return exactly 3 or 4 concise, actionable QBR talking points.

Use only supplied account and ticket data and prioritize:
- customer risks
- adoption or usage concerns
- outstanding support issues
- recent material incidents
- renewal readiness
- executive alignment
- next actions

Do not attribute escalation notes to a named person unless the data
explicitly says that person made the statement.

Do not invent technical fixes, commitments, deadlines or business facts.

Return JSON only.
""".strip()

def call_gemini(
    prompt: str
) -> Dict[str, Any]:
    gemini_client = get_gemini_client()

    try:
        response = gemini_client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                seed=DETERMINISTIC_SEED,
                response_mime_type="application/json",
                response_json_schema=RESPONSE_SCHEMA
            )
        )

    except Exception as error:
        error_text = str(error)

        if (
            "429" in error_text
            or "RESOURCE_EXHAUSTED" in error_text
        ):
            raise RuntimeError(
                f"Gemini API quota exceeded for {MODEL_NAME}. "
                "Try again when quota is available."
            ) from error

        if (
            "404" in error_text
            or "NOT_FOUND" in error_text
        ):
            raise RuntimeError(
                f"Gemini model '{MODEL_NAME}' is not available."
            ) from error

        raise RuntimeError(
            f"Gemini API request failed: {error}"
        ) from error

    if not response.text:
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    try:
        return json.loads(
            response.text
        )

    except json.JSONDecodeError as error:
        raise RuntimeError(
            "Gemini returned invalid JSON."
        ) from error

def count_sentences(
    text: str
) -> int:
    cleaned_text = re.sub(
        r"\s+",
        " ",
        str(text)
    ).strip()

    if not cleaned_text:
        return 0

    sentences = re.split(
        r"(?<=[.!?])\s+",
        cleaned_text
    )

    return len([
        sentence
        for sentence in sentences
        if sentence.strip()
    ])

def validate_brief(
    tam_account_brief: Dict[str, Any],
    account_tickets: List[Dict[str, Any]]
) -> bool:
    if not isinstance(
        tam_account_brief,
        dict
    ):
        raise ValueError(
            "Generated TAM brief must be a JSON object."
        )

    required_sections = {
        "executive_summary",
        "open_risks",
        "recommended_talking_points"
    }

    missing_sections = (
        required_sections
        - tam_account_brief.keys()
    )

    if missing_sections:
        raise ValueError(
            f"Missing sections: {sorted(missing_sections)}"
        )

    executive_summary = (
        tam_account_brief[
            "executive_summary"
        ]
    )

    if not isinstance(
        executive_summary,
        str
    ):
        raise ValueError(
            "executive_summary must be a string."
        )

    sentence_count = count_sentences(
        executive_summary
    )

    if not 3 <= sentence_count <= 5:
        raise ValueError(
            f"executive_summary must contain 3 to 5 sentences; "
            f"found {sentence_count}."
        )

    open_risks = (
        tam_account_brief[
            "open_risks"
        ]
    )

    if not isinstance(
        open_risks,
        list
    ):
        raise ValueError(
            "open_risks must be a list."
        )

    ticket_lookup = {
        str(
            ticket.get("ticket_id")
        ).strip(): ticket
        for ticket in account_tickets
        if ticket.get("ticket_id")
    }

    required_risk_fields = {
        "risk",
        "severity",
        "ticket_id",
        "ticket_status",
        "evidence_quote",
        "explanation"
    }

    for risk in open_risks:
        if not isinstance(
            risk,
            dict
        ):
            raise ValueError(
                "Every open_risks item must be an object."
            )

        missing_fields = (
            required_risk_fields
            - risk.keys()
        )

        if missing_fields:
            raise ValueError(
                f"Risk item missing fields: "
                f"{sorted(missing_fields)}"
            )

        ticket_id = str(
            risk.get("ticket_id") or ""
        ).strip()

        severity = str(
            risk.get("severity") or ""
        ).strip()

        generated_status = str(
            risk.get("ticket_status") or ""
        ).strip()

        evidence_quote = str(
            risk.get("evidence_quote") or ""
        )

        if not str(
            risk.get("risk") or ""
        ).strip():
            raise ValueError(
                f"Risk {ticket_id} has an empty description."
            )

        if severity not in {
            "High",
            "Medium",
            "Low"
        }:
            raise ValueError(
                f"Invalid severity: {severity}"
            )

        if ticket_id not in ticket_lookup:
            raise ValueError(
                f"Risk references an invalid or "
                f"out-of-window ticket ID: {ticket_id}"
            )

        if not evidence_quote.strip():
            raise ValueError(
                f"Risk {ticket_id} has an empty evidence quote."
            )

        if not str(
            risk.get("explanation") or ""
        ).strip():
            raise ValueError(
                f"Risk {ticket_id} has an empty explanation."
            )

        source_ticket = (
            ticket_lookup[
                ticket_id
            ]
        )

        actual_status = str(
            source_ticket.get("status") or ""
        ).strip()

        if generated_status != actual_status:
            raise ValueError(
                f"Ticket status mismatch for {ticket_id}. "
                f"Expected '{actual_status}', "
                f"received '{generated_status}'."
            )

        subject = str(
            source_ticket.get("subject") or ""
        )

        body = str(
            source_ticket.get("body") or ""
        )

        if (
            evidence_quote not in subject
            and evidence_quote not in body
        ):
            raise ValueError(
                f"Evidence quote was not copied verbatim "
                f"from ticket {ticket_id}: "
                f"'{evidence_quote}'"
            )

    talking_points = (
        tam_account_brief[
            "recommended_talking_points"
        ]
    )

    if not isinstance(
        talking_points,
        list
    ):
        raise ValueError(
            "recommended_talking_points must be a list."
        )

    if not 3 <= len(
        talking_points
    ) <= 4:
        raise ValueError(
            "recommended_talking_points must contain 3 or 4 items."
        )

    if not all(
        isinstance(point, str)
        and point.strip()
        for point in talking_points
    ):
        raise ValueError(
            "Every talking point must be a non-empty string."
        )

    return True

def generate_tam_brief(
    account_id: str,
    accounts_file: str = "accounts.json",
    tickets_file: str = "tickets.json"
) -> Dict[str, Any]:
    normalized_account_id = str(
        account_id or ""
    ).strip()

    if not normalized_account_id:
        raise ValueError(
            "account_id cannot be empty."
        )

    customer_accounts = load_json_file(
        accounts_file
    )

    support_tickets = load_json_file(
        tickets_file
    )

    account = next(
        (
            customer_account
            for customer_account in customer_accounts
            if str(
                customer_account.get(
                    "account_id"
                ) or ""
            ).strip()
            == normalized_account_id
        ),
        None
    )

    if account is None:
        return {
            "status": "NOT_FOUND",
            "account_id": normalized_account_id,
            "message": (
                f"Account ID {normalized_account_id} "
                "was not found in accounts.json."
            )
        }

    reference_date = (
        get_dataset_reference_date(
            support_tickets
        )
    )

    last_90_day_tickets = (
        get_last_90_day_tickets(
            support_tickets,
            normalized_account_id,
            reference_date
        )
    )

    account_context = (
        prepare_account_context(
            account
        )
    )

    prompt = build_prompt(
        account_context,
        last_90_day_tickets,
        reference_date
    )

    tam_account_brief = (
        call_gemini(
            prompt
        )
    )

    validate_brief(
        tam_account_brief,
        last_90_day_tickets
    )

    return tam_account_brief

def main() -> None:
    customer_accounts = load_json_file(
        "accounts.json"
    )

    if not customer_accounts:
        raise ValueError(
            "accounts.json contains no accounts."
        )

    sample_account_id = str(
        customer_accounts[0].get(
            "account_id"
        ) or ""
    ).strip()

    if not sample_account_id:
        raise ValueError(
            "The first account has no account_id."
        )

    print(
        "\n==============================================\n"
        "TASK 2 - TAM ACCOUNT HEALTH SUMMARISER\n"
        "=============================================="
    )

    print(
        f"\nGenerating TAM Brief for Account: "
        f"{sample_account_id}\n"
    )

    tam_account_brief = (
        generate_tam_brief(
            sample_account_id
        )
    )

    print(
        json.dumps(
            tam_account_brief,
            indent=2,
            ensure_ascii=False
        )
    )

if __name__ == "__main__":
    main()