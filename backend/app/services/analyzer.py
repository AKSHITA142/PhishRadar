import json
import re
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session

# Import ONLY the single ML stub entrypoint
from ml.common.predict import predict

from ..db import Submission
from ..schemas import AnalyzeRequest, AnalyzeResponse, SignalItem
from .ocr_qr import extract_text_and_qr
from .validation import validate_image_payload

# Configurable verdict thresholds (tune here)
SAFE_MAX_SCORE = 39.0
SUSPICIOUS_MAX_SCORE = 69.0
# 70.0 to 100.0 is phishing

ADVICE_TEMPLATES = {
    "phishing": (
        "Do not open the link or enter any details. If you already did, change that account's password "
        "and contact the service through its official app or website."
    ),
    "suspicious": (
        "Some signs match phishing. Do not enter personal details. Check with the sender through another channel."
    ),
    "safe": (
        "No warning signs found. Still be careful with links or messages you did not expect."
    ),
}


def compute_verdict(score: float) -> str:
    if score <= SAFE_MAX_SCORE:
        return "safe"
    elif score <= SUSPICIOUS_MAX_SCORE:
        return "suspicious"
    else:
        return "phishing"


def combine_scores(scores: List[float]) -> float:
    """Combines multiple risk scores leaning toward the highest risk score."""
    if not scores:
        return 0.0
    if len(scores) == 1:
        return scores[0]

    max_score = max(scores)
    avg_score = sum(scores) / len(scores)
    # Blend: 70% weighted toward the most dangerous component, 30% average
    combined = (0.7 * max_score) + (0.3 * avg_score)
    return round(min(max(combined, 0.0), 100.0), 1)


def _prefix_signal(signal: dict, prefix: str, *, source: Optional[str] = None) -> dict:
    """Add component context without discarding model-attribution metadata."""
    result = {
        "name": f"{prefix}: {signal['name']}",
        "explanation": signal["explanation"],
        "impact": signal["impact"],
    }
    for key in ("code", "direction", "contribution"):
        if key in signal:
            result[key] = signal[key]
    if source or signal.get("source"):
        result["source"] = source or signal["source"]
    return result


def analyze_submission(request: AnalyzeRequest, db: Session) -> AnalyzeResponse:
    submission_type = request.type
    content = request.content
    all_signals: List[dict] = []
    collected_scores: List[float] = []
    preview = ""

    if submission_type == "url":
        preview = content[:200]
        res = predict("url", content)
        collected_scores.append(res.get("score", 0.0))
        all_signals.extend(res.get("signals", []))

    elif submission_type == "text":
        preview = content[:200]
        kind = request.text_kind if request.text_kind in ("email", "sms") else "email"

        # 1. Evaluate text content with the language model
        text_res = predict(kind, content)
        collected_scores.append(text_res.get("score", 0.0))
        all_signals.extend(text_res.get("signals", []))

        # 2. Extract any embedded hyperlinks in the text
        embedded_urls = re.findall(
            r'https?://[^\s<>"]+|www\.[^\s<>"]+|\b[a-zA-Z0-9-]+\.(?:com|org|net|in|co|ly|io|xyz|top|me|info|biz|site|online)\b(?:/[^\s<>"\'()]*)?',
            content,
            re.IGNORECASE,
        )
        # Unique list, preserving order, capped at 5
        seen_urls = set()
        unique_urls = []
        for u in embedded_urls:
            cleaned_u = u.rstrip(".,;!?)")
            if cleaned_u not in seen_urls:
                seen_urls.add(cleaned_u)
                unique_urls.append(cleaned_u)
            if len(unique_urls) >= 5:
                break

        # 3. Analyze each embedded link through the trained URL model
        for raw_link in unique_urls:
            link = raw_link if "://" in raw_link else f"https://{raw_link}"
            url_res = predict("url", link)
            url_score = url_res.get("score", 0.0)
            collected_scores.append(url_score)

            display_link = link if len(link) <= 35 else f"{link[:32]}..."
            for sig in url_res.get("signals", []):
                all_signals.append(_prefix_signal(
                    sig,
                    f"Embedded link ({display_link})",
                    source="embedded_url_model",
                ))

    elif submission_type == "image":
        # Decode and run OCR/QR stub
        image_bytes = validate_image_payload(content)
        extracted = extract_text_and_qr(image_bytes)

        extracted_text = extracted.get("text", "")
        qr_urls = extracted.get("qr_urls", [])

        if extracted_text:
            text_res = predict("email", extracted_text)
            collected_scores.append(text_res.get("score", 0.0))
            for sig in text_res.get("signals", []):
                all_signals.append(_prefix_signal(sig, "Screenshot text"))

        for qr_url in qr_urls:
            url_res = predict("url", qr_url)
            collected_scores.append(url_res.get("score", 0.0))
            for sig in url_res.get("signals", []):
                all_signals.append(_prefix_signal(sig, f"QR destination ({qr_url[:40]}...)", source="embedded_url_model"))

        preview = (f"[Image: {len(image_bytes)} bytes] " + (extracted_text or ""))[:200]

    final_score = combine_scores(collected_scores)
    verdict = compute_verdict(final_score)
    advice = ADVICE_TEMPLATES.get(verdict, ADVICE_TEMPLATES["safe"])

    # Persist in DB (storing first 200 characters only; never full raw images or sensitive credentials)
    db_submission = Submission(
        type=submission_type,
        content_preview=preview,
        verdict=verdict,
        risk_score=final_score,
        signals_json=json.dumps(all_signals),
    )
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)

    signal_objects = [SignalItem(**s) for s in all_signals]

    return AnalyzeResponse(
        submission_id=db_submission.id,
        verdict=verdict,
        risk_score=final_score,
        signals=signal_objects,
        advice=advice,
    )
