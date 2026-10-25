import re
import joblib
import pandas as pd
from urllib.parse import urlparse

# Load saved artifacts
model = joblib.load("phishguard_lr_model.joblib")
extractor = joblib.load("phishguard_extractor.joblib")

def is_trusted_authority_domain(text: str) -> bool:
    if not isinstance(text, str):
        return False
    url_pattern = r'(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?'
    found_urls = re.findall(url_pattern, text, re.IGNORECASE)
    if not found_urls:
        return False

    trusted_root_suffixes = ("gov.in", "nic.in")
    for raw_url in found_urls:
        candidate = raw_url if re.match(r'^https?://', raw_url, re.I) else f"http://{raw_url}"
        parsed = urlparse(candidate)
        netloc = (parsed.netloc or "").lower().split(':')[0]
        if not any(netloc == root or netloc.endswith("." + root) for root in trusted_root_suffixes):
            return False
    return True

def predict_sms(text: str, sender_header: str = None) -> dict:
    if not isinstance(text, str) or len(text.strip()) == 0:
        return {"score": 0.0, "verdict": "Safe", "signals": []}

    raw_input = text[:1000]

    # Rule 1: DLT Senders
    trusted_headers = ["MORTH", "RAPIDO", "HDFCBK", "SBIINB", "AXISBK", "ICICIB", "PARIVH", "GOVTRA"]
    if sender_header and any(h in sender_header.upper() for h in trusted_headers):
        if not re.search(r"https?://(bit\.ly|tinyurl|t\.co|goo\.gl)", raw_input, re.I):
            return {"score": 0.0, "verdict": "Safe", "signals": []}

    # Rule 2: Government Domain Gate
    if is_trusted_authority_domain(raw_input):
        return {"score": 0.0, "verdict": "Safe", "signals": [{"name": "verified_gov_domain", "explanation": "Official .gov.in/.nic.in domain verified", "impact": "low"}]}

    # Rule 3: Transactional OTP / 2FA Gate
    has_link = bool(re.search(r"https?://|\b\w+\.(com|in|org|net|xyz|biz|info|site|online)\b", raw_input, re.I))
    is_otp_pattern = bool(re.search(r"\b(otp|verification code|one time password|secret code)\b", raw_input, re.I))
    if is_otp_pattern and not has_link:
        return {"score": 5.0, "verdict": "Safe", "signals": [{"name": "trusted_otp", "explanation": "Verification code without external links", "impact": "low"}]}

    # Rule 4: Clean SMS Retriever Hash
    clean_text = re.sub(r"^<#>\s*", "", raw_input)
    clean_text = re.sub(r"\b[A-Za-z0-9]{11}\b$", "", clean_text).strip()

    # ML Inference
    meta_features = extractor.transform([clean_text])
    row_df = pd.concat([pd.DataFrame([{"clean_text": clean_text}]), meta_features.reset_index(drop=True)], axis=1)

    proba = float(model.predict_proba(row_df)[0, 1])
    score = round(proba * 100.0, 1)

    # Rule 5: Actionable Vector Gate
    has_phone_callback = bool(re.search(r"\b(call|dial|contact|ring)\b", raw_input, re.I) and meta_features["has_long_num"].iloc[0])
    if not has_link and not has_phone_callback and score > 35.0:
        score = 35.0

    verdict = "Safe" if score < 40.0 else ("Suspicious" if score < 70.0 else "Phishing/Spam")
    return {"score": score, "verdict": verdict}
