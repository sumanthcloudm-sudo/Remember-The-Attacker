# Remember the Attacker
## AI-Powered Account Takeover Detection

**ContextCon Hackathon - Challenge 03**

## 1. Project Overview

Remember the Attacker is an AI-assisted account takeover detection demonstration.

It detects suspicious activity by correlating multiple signals across login, behavior, transaction, and account recovery events.

The project uses Meko Cloud shared memory to retrieve previously stored fraud patterns and support explainable risk decisions.

## 2. Project Objectives

- Implement multiple logical detection agents.
- Share fraud knowledge through Meko Cloud.
- Retrieve previously stored attacker patterns.
- Correlate suspicious signals across channels.
- Explain decisions through event traces.
- Compare shared-correlation detection against a baseline.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Detection logic |
| Streamlit | Interactive dashboard |
| Meko Cloud | Shared memory and knowledge retrieval |
| MCP | Meko communication |
| Pandas | Data processing |
| Pillow | Evidence image generation |

## 4. Application Architecture

The application contains four logical agents:

1. Login Monitor Agent - detects new devices and unusual locations.
2. Behavior Monitor Agent - detects failed logins and password resets.
3. Transaction and Recovery Agent - detects suspicious support requests and new payees.
4. Risk Decision Agent - combines signals and determines the final decision.

Meko Cloud supplies shared knowledge. Python code applies local detection and correlation rules.

## 5. Risk Scoring

| Suspicious signal | Risk points |
|---|---:|
| New or unknown device | 30 |
| Unusual login location | 30 |
| Three or more failed logins | 20 |
| Recent password reset | 20 |
| Suspicious support or recovery request | 20 |
| Newly added payee | 30 |

### Risk decisions

| Risk score | Risk level | Decision |
|---|---|---|
| 0-29 | LOW | APPROVE_TRANSACTION |
| 30-59 | MEDIUM | REVIEW_TRANSACTION |
| 60 or above | HIGH | BLOCK_TRANSACTION |

## 6. Meko Cloud Integration

Datapack: AI_Fraud_Detection

Datapack ID: 4428131a-20eb-426c-9efb-3071d7fc804f

MCP endpoint: https://mcp.mekodata.ai/mcp

The application retrieves shared knowledge using:

- knowledgebase_search
- memory_search

A promoted synthetic attacker pattern demonstrates how a new-device login, password or MFA reset, and unusual-location transaction can indicate account takeover.

This is simulated knowledge, not a confirmed real fraud incident.

## 7. Prerequisites

- Ubuntu or Ubuntu WSL
- Python 3.14 or compatible version
- Internet connection
- Meko Cloud account and API key

## 8. Installation

From the project directory:

    cd /mnt/c/Users/skmak/IdeaProjects/untitled
    source .venv/bin/activate
    pip install -r requirements.txt

## 9. Configure Meko Cloud

Set your API key privately in the Ubuntu terminal:

    read -rsp "Enter your Meko API key: " MEKO_API_KEY
    echo
    export MEKO_API_KEY

Never publish your API key or commit it to GitHub.

## 10. Run the Dashboard

    python -m streamlit run fraud_dashboard.py --server.port 8502

Open http://localhost:8502

Click CONNECT TO MEKO CLOUD - LOAD SHARED MEMORY.

## 11. Demo Scenarios

### Test 1 - Full Account Takeover

Click Generate Attack Scenario.

Expected result:
- Multiple suspicious signals detected.
- Correlation rules matched.
- Meko promoted attacker pattern retrieved and matched.
- HIGH risk.
- BLOCK_TRANSACTION.

### Test 2 - Normal Activity

Use Analyze Activity with no suspicious signals.

Expected result:
- LOW risk.
- Agents report NORMAL.
- APPROVE_TRANSACTION.

### Test 3 - Medium Risk

Analyze an event with a new device only.

Expected result:
- Risk score: 30.
- MEDIUM risk.
- REVIEW_TRANSACTION.

## 12. Synthetic 2,000-Event Simulation

Click Clear Demo Events, then Generate 2,000 Test Events.

The dashboard generates synthetic normal events and planted account takeover attempts.

It displays event totals, blocked transactions, true positives, false positives, missed attacks, true negatives, baseline comparison, and early detection results.

Previously recorded synthetic results:

| Metric | Shared correlation | Baseline |
|---|---:|---:|
| True positives | 310 | 0 |
| False positives | 31 | 26 |
| Missed attacks | 1 | 311 |
| True negatives | 1,658 | 1,663 |
| Accuracy | 98.40% | 83.15% |

These are results from a recorded synthetic run, not real-world performance.

## 13. Successful Meko Attack Walkthrough

| Field | Result |
|---|---|
| Event ID | EVT-E209DA2364 |
| Risk points | 210 |
| Transaction amount | $5,000 |
| Login Agent | SUSPICIOUS |
| Behavior Agent | SUSPICIOUS |
| Transaction and Recovery Agent | SUSPICIOUS |
| Final decision | BLOCK_TRANSACTION |

Meko promoted attacker pattern matched:

**New device + password reset + unusual location**

Three local correlation rules also matched:
1. Password/MFA reset followed by new-device login.
2. New-device login + unusual location + high-value transaction.
3. Repeated failed logins + recovery request + new payee.

### Evidence files

- attack-trace.txt - recorded full attack trace.
- attack-trace.png - formatted visual evidence report.
- create_evidence.py - evidence image generator.

Regenerate the image:

    python create_evidence.py

## 14. Important Demo Notes

- All customer and attack data are synthetic.
- The four agents are logical components within one Streamlit application, not four independently deployed services.
- Meko Cloud provides shared knowledge retrieval; Python applies local correlation rules.
- Decisions are simulated. No real financial transactions are executed.
- Pending confirmation means no external transaction system has confirmed the outcome.

## 15. Project Files

| File | Purpose |
|---|---|
| fraud_dashboard.py | Main dashboard and detection logic |
| meko_client.py | Meko Cloud MCP integration |
| meko_test.py | Meko connectivity test |
| test_dashboard.py | Dashboard test file |
| requirements.txt | Python dependencies |
| attack-trace.txt | Successful attack trace |
| attack-trace.png | Visual evidence report |
| create_evidence.py | Evidence image generator |
| .gitignore | Excludes virtual environments and secrets |

---

**Project:** Remember the Attacker  
**Challenge:** ContextCon Hackathon - Challenge 03  
**Focus:** Multi-agent fraud detection, shared memory, cross-signal correlation, and explainable decisions.

## 16. Final Validation and Live Demo Checklist

### Python Validation

Validate the main application and supporting Python files:

    ./.venv/bin/python -m py_compile fraud_dashboard.py meko_client.py meko_test.py create_evidence.py

No output indicates successful Python syntax validation.

### Project File Validation

Confirm the important project files exist:

    ls -lh README.md fraud_dashboard.py meko_client.py requirements.txt attack-trace.png attack-trace.txt

### Streamlit Application Validation

Start the main dashboard:

    ./.venv/bin/python -m streamlit run fraud_dashboard.py --server.port 8502

Open the application:

    http://localhost:8502

### Meko Cloud Validation

1. Open the Meko Cloud Memory section.
2. Click CONNECT TO MEKO CLOUD - LOAD SHARED MEMORY.
3. Confirm that shared knowledge chunks are retrieved.
4. Confirm that the promoted synthetic attacker pattern is available.

### Live Demo Checklist

- [ ] Dashboard launches successfully.
- [ ] Meko Cloud connection succeeds.
- [ ] Shared knowledge is retrieved.
- [ ] Generate the full attack scenario.
- [ ] Verify the risk score and agent decisions.
- [ ] Verify the BLOCK_TRANSACTION decision for the high-risk scenario.
- [ ] Verify the Meko promoted attacker pattern match.
- [ ] Demonstrate the medium-risk scenario.
- [ ] Demonstrate the normal/low-risk scenario.
- [ ] Show the synthetic 2,000-event simulation.
- [ ] Explain the baseline comparison and detection metrics.
- [ ] Show attack-trace.png and attack-trace.txt as supporting evidence.

### Important Notes

This project uses simulated account activity and does not execute real financial transactions. Detection agents are logical components implemented in the application. Meko Cloud provides shared knowledge retrieval, while local Python logic performs risk scoring and correlation.

Simulation metrics are based on synthetic test data and should not be interpreted as real-world fraud detection accuracy.

Never include API keys, passwords, or other secrets in the README or source control.
