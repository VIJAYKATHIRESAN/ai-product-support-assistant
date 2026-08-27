import streamlit as st

from triage import triage_ticket
from tam_summariser import generate_tam_brief

st.set_page_config(
    page_title="AI Product Support Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("AI Product Support Assistant")
st.write("Ticket triage and TAM account health summarisation demo.")

task1_tab, task2_tab = st.tabs([
    "Task 1 - Ticket Triage",
    "Task 2 - TAM Account Brief"
])

with task1_tab:
    st.subheader("Intelligent Ticket Triage Agent")

    subject = st.text_input(
        "Ticket Subject",
        placeholder="New users cannot authenticate through SSO"
    )

    body = st.text_area(
        "Ticket Description",
        placeholder="Paste the support request here...",
        height=180
    )

    if st.button("Run Ticket Triage"):
        if not subject.strip() and not body.strip():
            st.warning("Please enter a ticket subject or description.")
        else:
            with st.spinner("Analysing ticket..."):
                result = triage_ticket(
                    subject=subject,
                    body=body
                )

            if result.get("triage_status") == "SUCCESS":
                st.success("Ticket triage completed.")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Product",
                    result.get("product", "Unknown")
                )

                col2.metric(
                    "Issue Category",
                    result.get("issue_category", "Unknown")
                )

                col3.metric(
                    "Urgency",
                    result.get("urgency", "Unknown")
                )

                st.subheader("Product Area")
                st.write(result.get("product_area", ""))

                st.subheader("Summary")
                st.write(result.get("summary", ""))

                st.subheader("Reasoning")
                st.write(result.get("reasoning", ""))

                st.subheader("Known Issue")
                st.write(
                    result.get("known_issue")
                    or "No confirmed known issue."
                )

                st.subheader("Matched KB Document")
                st.write(
                    result.get("matched_kb_doc")
                    or "No KB document matched."
                )

                st.subheader("Recommended Responder Team")
                st.write(
                    result.get("recommended_responder_team", "")
                )

                st.subheader("Remediation Steps")
                st.write(
                    result.get("remediation_steps", "")
                )

                st.subheader("Draft First Response")
                st.write(
                    result.get("draft_first_response", "")
                )

                with st.expander("View Full JSON"):
                    st.json(result)

            else:
                st.error(
                    result.get(
                        "error",
                        "Ticket triage failed."
                    )
                )

with task2_tab:
    st.subheader("TAM Account Health Summariser")

    account_id = st.text_input(
        "Account ID",
        placeholder="ACC-3336"
    )

    if st.button("Generate TAM Brief"):
        if not account_id.strip():
            st.warning("Please enter an account ID.")
        else:
            try:
                with st.spinner("Generating account brief..."):
                    brief = generate_tam_brief(account_id)

                if brief.get("status") == "NOT_FOUND":
                    st.warning(
                        brief.get(
                            "message",
                            "Account not found."
                        )
                    )
                else:
                    st.success("TAM account brief generated.")

                    st.subheader("Executive Summary")
                    st.write(
                        brief.get("executive_summary", "")
                    )

                    st.subheader("Open Risks")

                    risks = brief.get("open_risks", [])

                    if risks:
                        for risk in risks:
                            with st.expander(
                                f"{risk.get('severity', '')} - "
                                f"{risk.get('risk', '')}"
                            ):
                                st.write(
                                    "Ticket ID:",
                                    risk.get("ticket_id", "")
                                )
                                st.write(
                                    "Status:",
                                    risk.get("ticket_status", "")
                                )
                                st.write(
                                    "Evidence:",
                                    risk.get("evidence_quote", "")
                                )
                                st.write(
                                    "Explanation:",
                                    risk.get("explanation", "")
                                )
                    else:
                        st.info(
                            "No legitimate ticket-level risks were identified."
                        )

                    st.subheader("Recommended Talking Points")

                    for point in brief.get(
                        "recommended_talking_points",
                        []
                    ):
                        st.write(f"- {point}")

                    with st.expander("View Full JSON"):
                        st.json(brief)

            except Exception as error:
                st.error(str(error))