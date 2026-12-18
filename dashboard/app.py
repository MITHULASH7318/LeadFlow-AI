
import os
import requests
import streamlit as st
import pandas as pd
from datetime import datetime

# ---------------- CONFIG ----------------
API_URL = os.getenv(
    "LEADFLOW_API_URL",
    "https://leadflow-ai-kzpb.onrender.com"
).rstrip("/")

st.set_page_config(
    page_title="LeadFlow AI | CRM",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- SESSION STATE ----------------
if "leads" not in st.session_state:
    st.session_state.leads = []

if "api_status" not in st.session_state:
    st.session_state.api_status = None


# ---------------- API ----------------
def check_api():
    try:
        response = requests.get(f"{API_URL}/health", timeout=30)
        return response.status_code == 200
    except requests.RequestException:
        return False


def submit_lead(payload, source):
    endpoint = f"{API_URL}/api/v1/webhooks/{source}"

    try:
        response = requests.post(
            endpoint,
            json=payload,
            timeout=90
        )

        try:
            result = response.json()
        except ValueError:
            result = {"detail": response.text}

        return response.status_code, result

    except requests.RequestException as exc:
        return 0, {"error": str(exc)}


# ---------------- STYLING ----------------
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    .block-container {
        padding-top: 2rem;
    }
    div[data-testid="stMetric"] {
        background: #192333;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #29394d;
    }
    .hero {
        padding: 24px;
        border-radius: 15px;
        background: linear-gradient(120deg, #14283d, #173d50);
        margin-bottom: 22px;
    }
    .hero h1 {
        color: #ffffff;
        margin-bottom: 5px;
    }
    .hero p {
        color: #c5d8e8;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>⚡ LeadFlow AI</h1>
    <p>Intelligent Lead Qualification & Automated Workflow Management</p>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.title("⚡ LeadFlow AI")
    st.caption("AI-powered CRM")

    page = st.radio(
        "Navigation",
        ["Dashboard", "Submit Lead", "Lead Management", "About"]
    )

    st.divider()

    if st.button("Check Backend Connection", use_container_width=True):
        st.session_state.api_status = check_api()

    if st.session_state.api_status is True:
        st.success("Backend Connected")
    elif st.session_state.api_status is False:
        st.error("Backend Unavailable")
    else:
        st.info("Connection not checked")

    st.caption("Powered by FastAPI + Groq")


# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.subheader("Dashboard Overview")

    leads = st.session_state.leads

    total = len(leads)
    hot = sum(x["score"] == "Hot" for x in leads)
    warm = sum(x["score"] == "Warm" for x in leads)
    cold = sum(x["score"] == "Cold" for x in leads)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Leads", total)
    c2.metric("Hot Leads", hot)
    c3.metric("Warm Leads", warm)
    c4.metric("Cold Leads", cold)

    st.divider()

    st.subheader("Recent Lead Activity")

    if leads:
        df = pd.DataFrame(leads)
        st.dataframe(
            df[[
                "lead_id",
                "name",
                "source",
                "score",
                "score_value",
                "status",
                "action"
            ]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info(
            "No dashboard submissions yet. "
            "Go to Submit Lead to create your first lead."
        )

    st.caption(
        "Dashboard statistics represent submissions made "
        "during this browser session."
    )


# ---------------- SUBMIT LEAD ----------------
elif page == "Submit Lead":

    st.subheader("Capture a New Lead")
    st.write("Submit a synthetic lead to the live LeadFlow AI backend.")

    with st.form("lead_submission_form"):

        source = st.selectbox(
            "Lead Source",
            ["website", "instagram"]
        )

        full_name = st.text_input("Full Name", placeholder="Ananya Rao")
        email = st.text_input("Email", placeholder="ananya@example.com")
        phone = st.text_input("Phone", placeholder="+919876543210")

        message = st.text_area(
            "Customer Message",
            height=150,
            placeholder=(
                "We need an AI chatbot for our business. "
                "Our budget is $5000 and we want to launch next month."
            )
        )

        submitted = st.form_submit_button(
            "🚀 Qualify Lead",
            use_container_width=True
        )

    if submitted:

        if not message.strip():
            st.error("Please enter the customer's message.")
        else:
            payload = {
                "source": source,
                "source_event_id": (
                    f"dashboard-{source}-"
                    f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
                ),
                "message": message.strip(),
                "full_name": full_name.strip() or None,
                "email": email.strip() or None,
                "phone": phone.strip() or None
            }

            with st.spinner(
                "AI is qualifying and scoring your lead..."
            ):
                status_code, result = submit_lead(payload, source)

            if status_code == 200 and result.get("success"):

                st.success("Lead processed successfully!")

                record = {
                    "lead_id": result.get("lead_id"),
                    "name": full_name or "Unknown",
                    "source": result.get("source", source),
                    "score": result.get("score", "Unknown"),
                    "score_value": result.get("score_value", 0),
                    "confidence": result.get("confidence", 0),
                    "status": result.get("status", "Unknown"),
                    "action": result.get("action", "None"),
                    "message": result.get("message", ""),
                    "reason": result.get("reason", ""),
                    "missing_fields": result.get("missing_fields", []),
                    "clarifying_questions": result.get(
                        "clarifying_questions", []
                    )
                }

                if not result.get("duplicate_event"):
                    st.session_state.leads.insert(0, record)

                st.subheader("Qualification Results")

                a, b, c = st.columns(3)
                a.metric("Lead Score", record["score"])
                b.metric("Score Value", record["score_value"])
                c.metric(
                    "Confidence",
                    f"{record['confidence']:.0%}"
                )

                st.write("**Lead ID:**", record["lead_id"])
                st.write("**Source:**", record["source"])
                st.write("**Workflow Status:**", record["status"])
                st.write("**Action:**", record["action"])
                st.write("**Reason:**", record["reason"])

                st.subheader("Generated Follow-up")
                st.info(record["message"])

                if record["missing_fields"]:
                    st.warning(
                        "Missing information: "
                        + ", ".join(record["missing_fields"])
                    )

                if record["clarifying_questions"]:
                    st.subheader("Clarifying Questions")
                    for question in record["clarifying_questions"]:
                        st.write(f"- {question}")

                st.caption(
                    "Follow-up delivery is simulated. "
                    "No external message was sent."
                )

            elif status_code == 200 and result.get("duplicate_event"):
                st.warning("Duplicate webhook event detected.")
                st.json(result)

            else:
                st.error(f"Lead processing failed (HTTP {status_code}).")
                st.json(result)


# ---------------- LEAD MANAGEMENT ----------------
elif page == "Lead Management":

    st.subheader("Lead Management")

    leads = st.session_state.leads

    if not leads:
        st.info("No leads submitted through this dashboard session yet.")
    else:
        df = pd.DataFrame(leads)

        selected_score = st.selectbox(
            "Filter by Lead Category",
            ["All", "Hot", "Warm", "Cold"]
        )

        if selected_score != "All":
            df = df[df["score"] == selected_score]

        st.dataframe(
            df[[
                "lead_id",
                "name",
                "source",
                "score",
                "score_value",
                "confidence",
                "status",
                "action"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Lead Details")

        available_ids = [
            str(item["lead_id"])
            for item in leads
        ]

        selected_id = st.selectbox(
            "Select Lead ID",
            available_ids
        )

        selected = next(
            item for item in leads
            if str(item["lead_id"]) == selected_id
        )

        st.json(selected)


# ---------------- ABOUT ----------------
elif page == "About":

    st.subheader("About LeadFlow AI")

    st.markdown("""
    LeadFlow AI is an AI-assisted lead qualification and routing system.

    **Workflow**

    1. Capture — Website and Instagram-style webhooks.
    2. Qualify — LLM-based structured information extraction.
    3. Store — SQL database persistence.
    4. Score — Deterministic Hot, Warm and Cold scoring.
    5. Act — Automated follow-up generation or human review.

    **Technology Stack**

    - Python
    - FastAPI
    - Streamlit
    - Groq LLM
    - Pydantic
    - SQLAlchemy
    - SQLite

    **Note:** Follow-up delivery is simulated in this assignment demo.
    """)
