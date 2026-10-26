"""Email inference for PhishGuard (Person B).

The backend never imports this directly. It calls ml/common/predict.py, whose
"email" branch calls predict_email() below.

Contract (docs/api.md): predict_email(text) -> {"score": float 0-100, "signals": [...]}
Verdict thresholds (safe / suspicious / phishing) are applied by the backend,
so they live in one place only.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import joblib

from .preprocess import predict_email as _score_email

# ml/text/infer.py -> ml/artifacts/text_email.joblib
MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "text_email.joblib"

# Friendly one-line explanations for words/phrases the model commonly flags.
# Matching is by whole word, so "bank" does not match "bankruptcy".
FRIENDLY = {
    "click here": "Asks you to click a link. Check where it really goes before you do.",
    "verify": "Asks you to verify something. Real companies rarely ask this by email.",
    "password": "Mentions your password. Never share it by email.",
    "otp": "Mentions an OTP. Never share an OTP with anyone.",
    "urgent": "Tries to rush you. Scammers create pressure so you do not stop and think.",
    "bank": "Mentions a bank. Scammers often pretend to be banks.",
    "account": "Talks about your account. Phishing emails often claim there is a problem with it.",
    "secure": "Uses 'secure' to sound trustworthy.",
    "login": "Asks you to log in. Open the official site yourself instead of using this link.",
    "suspended": "Claims something is suspended or locked, a common pressure tactic.",
    "offer": "Pushes an offer. Promotional spam often leans on limited-time deals.",
    "prize": "Promises a prize or reward, a common scam hook.",
    "win": "Promises you could win something, a common scam hook.",
    "remove": "Asks you to reply to be removed. Replying tells spammers your address is real.",
    "free": "Promises something for free, a common spam hook.",
    "watches": "Retail products like these are very common in spam.",
    "invoice": "Mentions an invoice or payment. Check it with the sender through another channel.",
    "refund": "Mentions a refund, a common bait in phishing emails.",
}
_PATTERNS = sorted(
    ((re.compile(rf"\b{re.escape(key)}\b"), text) for key, text in FRIENDLY.items()),
    key=lambda item: -len(item[0].pattern),  # longer phrases first
)


def friendly_explanation(term: str) -> str:
    """Turn a model term into a plain-language sentence."""
    lowered = term.lower()
    for pattern, text in _PATTERNS:
        if pattern.search(lowered):
            return text
    return f"The word or phrase '{term}' is common in phishing and spam emails."


@lru_cache(maxsize=1)
def _load_model():
    """Load the saved pipeline once per process."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Email model artifact not found at: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


def predict_email(text: str) -> dict:
    """Score one email. Never fetches or opens anything inside the email."""
    raw = _score_email(text, _load_model())
    signals = [
        {
            "name": s["name"],
            "explanation": friendly_explanation(s["name"]),
            "impact": s["impact"],
        }
        for s in raw["signals"]
    ]
    return {"score": raw["score"], "signals": signals}
