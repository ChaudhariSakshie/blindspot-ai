import streamlit as st
import subprocess
import json
import os
from datetime import datetime

# -----------------------------
# FILE PATH SAFETY (RAILWAY SAFE)
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")

# -----------------------------
# DATA PERSISTENCE
# -----------------------------
def save_decision(username, decision, analysis, ai_output):
    record = {
        "user": username,
        "decision": decision,
        "analysis": analysis,
        "ai_output": ai_output,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)

    with open(HISTORY_FILE, "r+") as f:
        data = json.load(f)
        data.append(record)
        f.seek(0)
        json.dump(data, f, indent=2)


def load_history(username):
    if not os.path.exists(HISTORY_FILE):
        return []

    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)

    return [d for d in data if d["user"] == username]


# -----------------------------
# ANALYTICAL ENGINE
# -----------------------------
def analytical_engine(decision):
    return {
        "Intent": f"Desire to change current situation related to: {decision[:60]}",
        "Hidden Assumption": "Assumes effort guarantees positive outcome.",
        "Second Order Effect": "Short-term relief may convert into long-term pressure.",
        "Human Bias Detected": "Optimism bias and overconfidence.",
        "System Risk": "Failure may cascade across finances, health, and reputation.",
        "Time Risk": "Current urgency may not matter long-term.",
        "Blind Spot": "Emotional endurance is underestimated."
    }


# -----------------------------
# LOCAL AI REASONING (OLLAMA)
# -----------------------------
def local_ai_reasoning(decision):
    prompt = f"""
You are a decision risk analyst.

Identify concisely:
1. Biggest hidden risk
2. One cognitive bias involved
3. One long-term consequence

Decision:
{decision}

Limit response to 6–8 lines.
"""

    result = subprocess.run(
        ["ollama", "run", "mistral", prompt],
        capture_output=True,
        text=True
    )

    return result.stdout


# -----------------------------
# STREAMLIT UI
# -----------------------------
st.set_page_config(page_title="BlindSpot AI", layout="centered")

st.title("🧠 BlindSpot AI")
st.caption(
    "BlindSpot AI helps users uncover hidden risks, biases, "
    "and second-order effects using structured reasoning + local AI."
)

# -----------------------------
# USER AUTH (PROTOTYPE)
# -----------------------------
st.sidebar.title("🔐 User Login")
username = st.sidebar.text_input("Enter your name")

if not username:
    st.warning("Please enter your name to continue.")
    st.stop()

# -----------------------------
# MAIN INPUT
# -----------------------------
decision = st.text_area(
    "Enter a decision you are considering:",
    placeholder="e.g., Should I quit my stable job to start a startup?"
)

if st.button("🔍 Analyze Decision"):

    if not decision.strip():
        st.warning("Please enter a decision.")
        st.stop()

    # Structured Analysis
    st.subheader("📊 Structured BlindSpot Analysis")
    analysis = analytical_engine(decision)
    st.json(analysis)

    # AI Reasoning
    st.subheader("🤖 AI Deep Reasoning")
    with st.spinner("AI is analyzing hidden risks (local & privacy-safe)..."):
        ai_output = local_ai_reasoning(decision)

    if ai_output and ai_output.strip():
        st.write(ai_output)
    else:
        st.error("AI engine did not respond. Ensure Ollama is installed.")

    # Save Result
    save_decision(username, decision, analysis, ai_output)

    # Verdict
    st.subheader("🧠 Final BlindSpot Verdict")
    st.info(
        "⚠️ This decision carries moderate-to-high uncertainty. "
        "Primary blind spot: long-term emotional and systemic pressure."
    )

# -----------------------------
# HISTORY
# -----------------------------
st.subheader("📜 Your Past Decisions")
history = load_history(username)

if history:
    for item in reversed(history[-5:]):
        st.markdown(f"**🕒 {item['timestamp']}**")
        st.markdown(f"**Decision:** {item['decision']}")
        st.markdown("---")
else:
    st.info("No past decisions found.")
