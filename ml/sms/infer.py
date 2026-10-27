"""SMS phishing (smishing) inference pipeline for PhishRadar."""
from __future__ import annotations

import __main__
from functools import lru_cache
from pathlib import Path
import re
from typing import Optional, Dict, Any, List

import joblib
import pandas as pd

from .features import SMSFeatureExtractor, is_trusted_authority_domain

# Ensure __main__ has SMSFeatureExtractor so joblib.load can unpickle seamlessly
if not hasattr(__main__, "SMSFeatureExtractor"):
    __main__.SMSFeatureExtractor = SMSFeatureExtractor

ARTIFACTS_DIR = Path(__file__).resolve().parents[1] / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "phishguard_sms_lr_model.joblib"
EXTRACTOR_PATH = ARTIFACTS_DIR / "phishguard_sms_extractor.joblib"

TRUSTED_DLT_HEADERS = [
    "MORTH", "RAPIDO", "HDFCBK", "SBIINB", "AXISBK", "ICICIB", "PARIVH", "GOVTRA"
]


@lru_cache(maxsize=1)
def load_sms_model():
    """Loads the trained Logistic Regression model pipeline once per process."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"SMS model artifact not found at: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_sms_extractor() -> SMSFeatureExtractor:
    """Loads the feature extractor artifact, falling back to standard class if needed."""
    if EXTRACTOR_PATH.exists():
        try:
            return joblib.load(EXTRACTOR_PATH)
        except Exception:
            pass
    return SMSFeatureExtractor(q33=42.0, q66=101.0)


def predict_sms(text: str, sender_header: Optional[str] = None) -> Dict[str, Any]:
    """
    Score an SMS message for phishing/smishing risk using the trained PhishGuard SMS pipeline.

    Returns:
        dict with:
            "score": float (0.0 to 100.0)
            "verdict": "Safe" | "Suspicious" | "Phishing/Spam"
            "signals": list of {"name": str, "explanation": str, "impact": "high"|"medium"|"low"}
    """
    if not isinstance(text, str) or len(text.strip()) == 0:
        return {"score": 0.0, "verdict": "Safe", "signals": []}

    raw_input = text[:1000]
    signals: List[Dict[str, str]] = []

    # Rule 1: DLT Senders
    if sender_header and any(h in sender_header.upper() for h in TRUSTED_DLT_HEADERS):
        if not re.search(r"https?://(bit\.ly|tinyurl|t\.co|goo\.gl)", raw_input, re.I):
            return {
                "score": 0.0,
                "verdict": "Safe",
                "signals": [
                    {
                        "name": "Verified DLT Sender Header",
                        "explanation": f"SMS originates from verified telecom sender header '{sender_header}'.",
                        "impact": "low",
                    }
                ],
            }

    # Rule 2: Government Domain Gate
    if is_trusted_authority_domain(raw_input):
        return {
            "score": 0.0,
            "verdict": "Safe",
            "signals": [
                {
                    "name": "Verified Government Domain",
                    "explanation": "Official .gov.in or .nic.in domain verified in message body.",
                    "impact": "low",
                }
            ],
        }

    # Rule 3: Transactional OTP / 2FA Gate
    has_link = bool(re.search(r"https?://|\b\w+\.(com|in|org|net|xyz|biz|info|site|online|ly|co|me|top|app|live)\b", raw_input, re.I))
    is_otp_pattern = bool(re.search(r"\b(otp|verification code|one time password|secret code)\b", raw_input, re.I))
    if is_otp_pattern and not has_link:
        return {
            "score": 5.0,
            "verdict": "Safe",
            "signals": [
                {
                    "name": "Standard Authentication Code",
                    "explanation": "Legitimate verification code format with no external hyperlinks.",
                    "impact": "low",
                }
            ],
        }

    # Rule 4: Clean SMS Retriever Hash
    clean_text = re.sub(r"^<#>\s*", "", raw_input)
    clean_text = re.sub(r"\b[A-Za-z0-9]{11}\b$", "", clean_text).strip()

    # ML Inference
    model = load_sms_model()
    extractor = load_sms_extractor()

    meta_features = extractor.transform([clean_text])
    row_df = pd.concat([pd.DataFrame([{"clean_text": clean_text}]), meta_features.reset_index(drop=True)], axis=1)

    proba = float(model.predict_proba(row_df)[0, 1])
    score = round(proba * 100.0, 1)

    # Rule 5: Actionable Vector Gate
    has_long_num = bool(meta_features["has_long_num"].iloc[0]) if "has_long_num" in meta_features else False
    has_phone_callback = bool(re.search(r"\b(call|dial|contact|ring)\b", raw_input, re.I) and has_long_num)
    if not has_link and not has_phone_callback and score > 35.0:
        score = 35.0

    verdict = "Safe" if score < 40.0 else ("Suspicious" if score < 70.0 else "Phishing/Spam")

    # Generate descriptive explanation signals
    if has_link:
        is_shortener = bool(re.search(r"https?://(bit\.ly|tinyurl|t\.co|goo\.gl|is\.gd|rb\.gy)|\b(bit\.ly|tinyurl\.com|t\.co|is\.gd|rb\.gy)\b", raw_input, re.I))
        if is_shortener:
            signals.append({
                "name": "Obfuscated Short URL (Smishing Risk)",
                "explanation": "SMS contains a shortened hyperlink commonly leveraged to conceal malicious destinations.",
                "impact": "high",
            })
        else:
            signals.append({
                "name": "External Web Link in SMS",
                "explanation": "Message prompts clicking an external destination link.",
                "impact": "medium",
            })

    if has_phone_callback:
        signals.append({
            "name": "Suspicious Phone Callback Demand",
            "explanation": "Message urges calling a phone number directly for unverified account resolution.",
            "impact": "high",
        })

    has_curr = bool(meta_features["has_currency"].iloc[0]) if "has_currency" in meta_features else False
    if has_curr:
        signals.append({
            "name": "Financial / Currency Bait",
            "explanation": "SMS references monetary rewards, prizes, or cash amounts.",
            "impact": "medium",
        })

    upper_ratio = float(meta_features["upper_ratio"].iloc[0]) if "upper_ratio" in meta_features else 0.0
    urgent_keywords = bool(re.search(r"\b(urgent|immediately|suspended|blocked|deactivate|alert)\b", raw_input, re.I))
    if urgent_keywords or upper_ratio > 0.25:
        signals.append({
            "name": "High Urgency / Coercive Language",
            "explanation": "Message uses aggressive urgency or threats to provoke an impulsive reaction.",
            "impact": "high" if urgent_keywords else "medium",
        })

    if not signals:
        if score < 40.0:
            signals.append({
                "name": "Standard Conversational Message",
                "explanation": "No fraudulent lures, deceptive links, or urgent callback demands identified.",
                "impact": "low",
            })
        else:
            signals.append({
                "name": "Statistical Anomaly in SMS Structure",
                "explanation": "Character frequency and vocabulary match patterns frequently observed in smishing campaigns.",
                "impact": "medium",
            })

    return {"score": score, "verdict": verdict, "signals": signals}
