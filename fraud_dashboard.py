
import streamlit as st
import pandas as pd
from datetime import datetime
import random
import uuid
from meko_client import get_shared_knowledge

st.set_page_config(page_title="Remember the Attacker", page_icon="🛡️", layout="wide")

st.title("🛡️ Remember the Attacker")
st.subheader("AI-Powered Account Takeover Detection")
st.caption("ContextCon Hackathon | Meko Cloud Shared Memory Demo")

# Live Meko Cloud shared knowledge
st.header("Meko Cloud Memory")

if st.button("CONNECT TO MEKO CLOUD - LOAD SHARED MEMORY", type="primary", use_container_width=True):
    try:
        with st.spinner("Retrieving shared knowledge from Meko..."):
            st.session_state.meko_knowledge = get_shared_knowledge()
        st.session_state.meko_error = None
    except Exception as e:
        st.session_state.meko_error = str(e)
        st.session_state.meko_knowledge = []

if "meko_knowledge" in st.session_state:
    if st.session_state.meko_knowledge:
        st.success(
            f"Meko connected: {len(st.session_state.meko_knowledge)} chunks retrieved"
        )
    else:
        st.warning("No shared knowledge retrieved.")

if st.session_state.get("meko_error"):
    st.info("Live Meko Cloud memory is not configured in this deployment. Fraud detection continues using local rules.")

with st.expander("View Meko Shared Knowledge"):
    for chunk in st.session_state.get("meko_knowledge", []):
        st.markdown(chunk)
        st.divider()


FRAUD_RULES = {
    "HIGH": "BLOCK_TRANSACTION",
    "MEDIUM": "REVIEW_TRANSACTION",
    "LOW": "APPROVE_TRANSACTION"
}

if "events" not in st.session_state:
    st.session_state.events = []

if "device_accounts" not in st.session_state:
    st.session_state.device_accounts = {}

def analyze_event(event):
    risk = 0
    reasons = []

    if event["new_device"]:
        risk += 30
        reasons.append("New or unknown device")
    if event["unusual_location"]:
        risk += 30
        reasons.append("Unusual login location")
    if event["failed_logins"] >= 3:
        risk += 20
        reasons.append("Multiple failed login attempts")
    if event["password_reset"]:
        risk += 20
        reasons.append("Recent password reset")
    if event.get("support_request", False):
        risk += 20
        reasons.append("Suspicious support or account recovery request")
    if event.get("new_payee", False):
        risk += 30
        reasons.append("Transaction to a newly added payee")

    level = "HIGH" if risk >= 60 else "MEDIUM" if risk >= 30 else "LOW"
    return risk, level, reasons

def run_agents(event):
    risk, level, reasons = analyze_event(event)

    # Apply local correlation rules informed by Meko shared knowledge.
    correlation_matches = []

    # Track synthetic device fingerprints across customer accounts.
    device_id = event.get("device_id")
    if event.get("new_device") and device_id:
        registry = st.session_state.device_accounts
        previous_accounts = registry.setdefault(device_id, [])

        if any(account != event["customer"] for account in previous_accounts):
            risk += 30
            match = "Same suspicious device reused across multiple customer accounts"
            correlation_matches.append(match)

        if event["customer"] not in previous_accounts:
            previous_accounts.append(event["customer"])

    if event["password_reset"] and event["new_device"]:
        risk += 20
        correlation_matches.append(
            "Password/MFA reset followed by new-device login"
        )

    if (
        event["new_device"]
        and event["unusual_location"]
        and event.get("amount", 0) >= 5000
    ):
        risk += 20
        correlation_matches.append(
            "New-device login + unusual location + high-value transaction"
        )

    if (
        event["failed_logins"] >= 3
        and event.get("new_payee", False)
        and event.get("support_request", False)
    ):
        risk += 20
        correlation_matches.append(
            "Repeated failed logins + recovery request + new payee"
        )

    level = "HIGH" if risk >= 60 else "MEDIUM" if risk >= 30 else "LOW"

    for match in correlation_matches:
        reasons.append("Local correlation rule: " + match)

    login_status = (
        "SUSPICIOUS"
        if event["new_device"] or event["unusual_location"]
        else "NORMAL"
    )
    behavior_status = (
        "SUSPICIOUS"
        if event["failed_logins"] >= 3 or event["password_reset"]
        else "NORMAL"
    )

    transaction_recovery_status = (
        "SUSPICIOUS"
        if event.get("support_request", False) or event.get("new_payee", False)
        else "NORMAL"
    )

    # Find relevant evidence in live Meko shared knowledge.
    knowledge = st.session_state.get("meko_knowledge", [])
    relevant_pattern = None

    search_terms = []
    if event["new_device"]:
        search_terms.extend(["new device", "unknown device"])
    if event["unusual_location"]:
        search_terms.extend(["unusual location", "location"])
    if event["failed_logins"] >= 3:
        search_terms.extend(["failed login", "failed logins"])
    if event["password_reset"]:
        search_terms.extend(["password reset", "reset"])
    if event.get("support_request", False):
        search_terms.extend(["recovery", "support request", "account recovery"])
    if event.get("new_payee", False):
        search_terms.extend(["new payee", "new beneficiary", "transaction"])

    # Normalize punctuation so "new-device" matches "new device".
    import re

    def normalize_text(value):
        return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()

    normalized_terms = [normalize_text(term) for term in search_terms]
    best_score = 0

    for chunk in knowledge:
        normalized_chunk = normalize_text(chunk)
        score = sum(
            1 for term in normalized_terms
            if term and term in normalized_chunk
        )

        if score > best_score:
            best_score = score
            relevant_pattern = chunk[:1000]

    # Search every retrieved Meko chunk for the promoted attacker pattern.
    promoted_pattern = next(
        (chunk for chunk in knowledge
         if "SYNTHETIC TEST PATTERN" in chunk),
        None
    )

    if (
        promoted_pattern
        and event["new_device"]
        and event["password_reset"]
        and event["unusual_location"]
    ):
        relevant_pattern = promoted_pattern[:1000]
        memory_match = (
            "Retrieved Meko promoted attacker pattern matched: "
            "new device + password reset + unusual location"
        )
        correlation_matches.append(memory_match)
        reasons.append("Meko shared-memory evidence: " + memory_match)

    event_id = event.get("event_id", "EVT-" + uuid.uuid4().hex[:10].upper())

    return {
        "event_id": event_id,
        "risk": risk,
        "level": level,
        "reasons": reasons,
        "correlation_matches": correlation_matches,
        "login_agent": login_status,
        "behavior_agent": behavior_status,
        "transaction_recovery_agent": transaction_recovery_status,
        "decision": FRAUD_RULES[level],
        "shared_pattern": relevant_pattern or "No matching shared pattern retrieved",
        "source_agents": [
            "Login Monitor Agent",
            "Behavior Monitor Agent",
            "Transaction & Recovery Agent",
            "Risk Decision Agent"
        ],
        "explanation": (
            f"{level} risk because {', '.join(reasons)}."
            if reasons else "No suspicious activity signals detected."
        )
    }

st.sidebar.header("Fraud Simulation")
customer = st.sidebar.text_input("Customer ID", "USER-1001")
new_device = st.sidebar.checkbox("New device")
device_id = st.sidebar.text_input("Device Fingerprint ID", "DEVICE-ATTACK-001")
unusual_location = st.sidebar.checkbox("Unusual location")
failed_logins = st.sidebar.slider("Failed login attempts", 0, 10, 0)
password_reset = st.sidebar.checkbox("Recent password reset")
support_request = st.sidebar.checkbox("Suspicious support / recovery request")
new_payee = st.sidebar.checkbox("Transaction to a new payee")
amount = st.sidebar.number_input("Transaction amount ($)", 1, 100000, 500)

if st.sidebar.button("Analyze Activity"):
    event = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "customer": customer,
        "new_device": new_device,
        "device_id": device_id if new_device else f"KNOWN-{customer}",
        "unusual_location": unusual_location,
        "failed_logins": failed_logins,
        "password_reset": password_reset,
        "support_request": support_request,
        "new_payee": new_payee,
        "amount": amount
    }
    event.update(dict(zip(["risk", "level", "reasons"], analyze_event(event))))
    event.update(run_agents(event))
    st.session_state.events.insert(0, event)

if st.sidebar.button("Generate Attack Scenario"):
    event = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "customer": f"USER-{random.randint(1000,9999)}",
        "new_device": True,
        "device_id": "DEVICE-ATTACK-001",
        "unusual_location": True,
        "failed_logins": 5,
        "password_reset": True,
        "support_request": True,
        "new_payee": True,
        "amount": 5000
    }
    event.update(run_agents(event))
    st.session_state.events.insert(0, event)

if st.sidebar.button("Clear Demo Events"):
    st.session_state.events = []
    st.session_state.device_accounts = {}


# Generate synthetic fraud events
if st.sidebar.button("Generate 2,000 Test Events"):
    generated_events = []
    st.session_state.device_accounts = {}

    for i in range(2000):
        attack = random.random() < 0.15

        event = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "customer": f"USER-ATTACK-{i}" if attack else f"USER-{random.randint(1000, 9999)}",
            "new_device": True if attack else random.random() < 0.10,
            "device_id": "DEVICE-SHARED-001" if attack else f"DEVICE-{i}",
            "unusual_location": False if attack else random.random() < 0.08,
            "failed_logins": 0 if attack else random.randint(0, 2),
            "password_reset": False if attack else random.random() < 0.05,
            "support_request": False if attack else random.random() < 0.04,
            "new_payee": False if attack else random.random() < 0.06,
            "amount": random.randint(100, 10000),
            "is_attack": attack
        }

        baseline_risk, baseline_level, _ = analyze_event(event)
        event["baseline_risk"] = baseline_risk
        event["baseline_level"] = baseline_level

        event.update(run_agents(event))
        generated_events.append(event)

    st.session_state.events = generated_events
    st.success("Generated 2,000 synthetic fraud detection events.")

events = st.session_state.events

high = sum(e["level"] == "HIGH" for e in events)
medium = sum(e["level"] == "MEDIUM" for e in events)
blocked = sum(e["decision"] == "BLOCK_TRANSACTION" for e in events)

labeled_events = [e for e in events if "is_attack" in e]

tp = sum(e["is_attack"] and e["level"] == "HIGH" for e in labeled_events)
fp = sum(not e["is_attack"] and e["level"] == "HIGH" for e in labeled_events)
fn = sum(e["is_attack"] and e["level"] != "HIGH" for e in labeled_events)
tn = sum(not e["is_attack"] and e["level"] != "HIGH" for e in labeled_events)

baseline_tp = sum(e["is_attack"] and e["baseline_level"] == "HIGH" for e in labeled_events)
baseline_fp = sum(not e["is_attack"] and e["baseline_level"] == "HIGH" for e in labeled_events)
baseline_fn = sum(e["is_attack"] and e["baseline_level"] != "HIGH" for e in labeled_events)
baseline_tn = sum(not e["is_attack"] and e["baseline_level"] != "HIGH" for e in labeled_events)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Events Analyzed", len(events))
c2.metric("High Risk", high)
c3.metric("Medium Risk", medium)
c4.metric("Transactions Blocked", blocked)

st.subheader("Detection Performance")
m1, m2, m3, m4 = st.columns(4)
m1.metric("True Positives", tp)
m2.metric("False Positives", fp)
m3.metric("Missed Attacks", fn)
m4.metric("True Negatives", tn)

st.subheader("Shared Memory vs. Baseline")
st.caption("Baseline uses local scoring only. Shared-memory results include cross-account correlation rules.")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Baseline — No cross-account memory**")
    st.metric("True Positives", baseline_tp)
    st.metric("False Positives", baseline_fp)
    st.metric("Missed Attacks", baseline_fn)
    st.metric("True Negatives", baseline_tn)

with col2:
    st.markdown("**With shared-memory correlation**")
    st.metric("True Positives", tp)
    st.metric("False Positives", fp)
    st.metric("Missed Attacks", fn)
    st.metric("True Negatives", tn)

cross_account_detected = sum(
    e["is_attack"]
    and any("Same suspicious device reused across multiple customer accounts" in match
            for match in e.get("correlation_matches", []))
    for e in labeled_events
)

first_use_missed = sum(
    e["is_attack"]
    and e["level"] != "HIGH"
    and not e.get("correlation_matches")
    for e in labeled_events
)

st.subheader("Early Attack Detection")
x, y = st.columns(2)
x.metric("Attacks Detected Through Device Reuse", cross_account_detected)
y.metric("First-Use Attacks Not Yet Blocked", first_use_missed)
st.caption("Sequence-based synthetic test. This measures cross-account detection, not elapsed time.")

st.divider()
st.header("Multi-Agent Detection")

a, b, c, d = st.columns(4)
a.info("**Login Monitor Agent**\n\nDetects new devices and unusual locations.")
b.info("**Behavior Monitor Agent**\n\nDetects failed logins and password resets.")
c.info("**Transaction & Recovery Agent**\n\nDetects suspicious support requests and new payees.")
d.info("**Risk Decision Agent**\n\nCombines signals and applies fraud rules.")

st.divider()
st.header("Meko Shared Memory Rules")
st.write("Prepared from your AI_Fraud_Detection datapack knowledge.")
st.write("HIGH → BLOCK_TRANSACTION")
st.write("MEDIUM → REVIEW_TRANSACTION")
st.write("LOW → APPROVE_TRANSACTION")
st.caption("Meko Cloud integration is available when configured. Detection decisions currently use the local rule engine.")

st.divider()
st.header("Detection Results")

if events:
    for e in events:
        with st.expander(f"{e['customer']} | {e['level']} RISK | {e['decision']}"):
            st.metric("Risk Points", e["risk"])
            st.write("Transaction amount: $", e["amount"])
            st.write("Login Agent:", e["login_agent"])
            st.write("Behavior Agent:", e["behavior_agent"])
            st.write("Transaction & Recovery Agent:", e.get("transaction_recovery_agent", "Not available"))
            st.write("Event ID:", e.get("event_id", "Not available"))
            st.write("Source agents:", ", ".join(e.get("source_agents", [])))
            st.write("Final decision:", e["decision"])
            st.write("Explanation:", e.get("explanation", "Not available"))
            st.write("Reasons:", ", ".join(e["reasons"]) if e["reasons"] else "No suspicious signals")
            st.write("Retrieved shared pattern:", e.get("shared_pattern", "None"))

            st.write("Meko Correlation Rules Matched:")
            matches = e.get("correlation_matches", [])
            if matches:
                for match in matches:
                    st.success(match)
            else:
                st.write("No cross-signal correlation rule matched.")

            st.write("Outcome:", "Pending confirmation" if "is_attack" not in e else ("Confirmed fraud (synthetic label)" if e["is_attack"] else "False positive (synthetic label)"))
            st.caption("Analyzed at " + e["time"])

    st.subheader("Event History")
    st.dataframe(pd.DataFrame(events), use_container_width=True)
else:
    st.info("Use the sidebar to analyze activity or generate an attack scenario.")

st.caption("Remember the Attacker | ContextCon Hackathon | Synthetic demo data")
