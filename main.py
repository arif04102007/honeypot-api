from fastapi import FastAPI, Header, HTTPException
from typing import Optional
import time
import re

app = FastAPI()

# API Key
API_KEY = "arif123"

# In-memory session store
sessions = {}

# Basic scam keywords
SCAM_KEYWORDS = [
    "blocked", "verify", "urgent", "suspended",
    "otp", "upi", "account", "freeze", "kyc"
]


def is_scam(text: str) -> bool:
    text = text.lower()
    return any(word in text for word in SCAM_KEYWORDS)


def get_session(session_id: str):
    if session_id not in sessions:
        sessions[session_id] = {
            "start_time": time.time(),
            "history": [],
            "messages": 0,
            "scam": False
        }
    return sessions[session_id]


def generate_reply(message: str) -> str:
    """
    Simple human-like replies for engagement
    (No external AI to avoid quota issues)
    """

    message = message.lower()

    if "blocked" in message or "suspended" in message:
        return "Why is my account being suspended?"

    if "otp" in message:
        return "I already received an OTP. What should I do next?"

    if "upi" in message:
        return "Can you please send your UPI ID again?"

    if "link" in message:
        return "Is this link safe to open?"

    return "I am confused. Can you explain again?"


@app.post("/honeypot")
def honeypot_endpoint(
    data: dict,
    x_api_key: Optional[str] = Header(None)
):

    # API Key validation
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    # Get session ID
    session_id = data.get("sessionId", "default")

    # Get message text
    message = data.get("message", {}).get("text", "")

    # Load session
    session = get_session(session_id)

    session["messages"] += 1
    session["history"].append(message)

    # Detect scam
    if is_scam(message):
        session["scam"] = True

    # Generate reply
    reply = generate_reply(message)

    # REQUIRED FORMAT (IMPORTANT)
    return {
        "status": "success",
        "reply": reply
    }
