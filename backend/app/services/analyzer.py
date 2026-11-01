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

ACTION_GUIDANCE = {
    "phishing": {
        "url": "Do not open this URL or enter information. Reach the service through its official app or a web address you type yourself. If you already entered a password, change it through the official service.",
        "text": "Do not click links, reply, or share passwords or verification codes. Contact the claimed sender through a known official channel. If you already shared credentials, change them through the official service.",
    },
    "suspicious": "Pause before acting. Do not use links or contact details in the message; verify it through the organization's official app, website, or a number you already trust.",
    "safe": "This check found no strong phishing indicators, but that does not prove the item is legitimate. If it was unexpected, verify through an official channel before acting.",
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


def build_advice(verdict: str, submission_type: str, signals: List[dict]) -> str:
    """Combine observed model evidence with a curated action policy."""
    source_labels = {
        "email_model": "email model",
        "url_model": "URL model",
        "embedded_url_model": "embedded URL model",
        "sms_model": "SMS model",
        "sms_policy": "SMS policy",
    }

    def evidence_for(direction: str) -> List[str]:
        candidates = [signal for signal in signals if signal.get("direction") == direction]
        # Component scores are comparable; contributions from different feature
        # spaces are not. Prefer evidence from the component most responsible
        # for the final blended score, then take its strongest listed feature.
        candidates.sort(key=lambda signal: signal.get("component_score", -1.0), reverse=True)
        evidence = []
        seen_components = set()
        for signal in candidates:
            component = signal.get("component") or signal.get("source") or "model"
            if component in seen_components:
                continue
            feature = str(signal.get("name", "")).replace("\n", " ").strip()
            source = source_labels.get(signal.get("source"), signal.get("source", "model"))
            if feature:
                evidence.append(f"{component} ({source}): {feature}")
                seen_components.add(component)
            if len(evidence) == 3:
                break
        return evidence

    evidence_parts = []
    raised = evidence_for("raises_risk")
    lowered = evidence_for("lowers_risk")
    if raised:
        evidence_parts.append("Features that raised the model score: " + "; ".join(raised) + ".")
    if lowered:
        evidence_parts.append("Features that lowered it: " + "; ".join(lowered) + ".")

    # Heuristic fallback signals do not have linear-model directions, but they
    # are direct matches from the rule that produced the score.
    if not evidence_parts:
        matched_rules = [str(signal.get("name", "")).strip() for signal in signals if signal.get("name")]
        if matched_rules:
            evidence_parts.append("Matched indicators: " + "; ".join(matched_rules[:3]) + ".")
        else:
            evidence_parts.append("The model did not return a single feature-level reason for this result.")

    if verdict == "phishing":
        action = ACTION_GUIDANCE["phishing"]["url" if submission_type == "url" else "text"]
    else:
        action = ACTION_GUIDANCE.get(verdict, ACTION_GUIDANCE["suspicious"])

    return " ".join([*evidence_parts, action])


def _prefix_signal(
    signal: dict,
    prefix: str,
    *,
    source: Optional[str] = None,
    component: Optional[str] = None,
    component_score: Optional[float] = None,
) -> dict:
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
    if component:
        result["component"] = component
    if component_score is not None:
        result["component_score"] = component_score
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
        component_score = res.get("score", 0.0)
        collected_scores.append(component_score)
        all_signals.extend(
            _prefix_signal(sig, "Submitted URL", component="Submitted URL", component_score=component_score)
            for sig in res.get("signals", [])
        )

    elif submission_type == "text":
        preview = content[:200]
        kind = request.text_kind if request.text_kind in ("email", "sms") else "email"

        # 1. Evaluate text content with the language model
        text_res = predict(kind, content)
        text_score = text_res.get("score", 0.0)
        collected_scores.append(text_score)
        all_signals.extend(
            _prefix_signal(sig, "Message text", component="Message text", component_score=text_score)
            for sig in text_res.get("signals", [])
        )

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
                    component=f"Embedded URL {display_link}",
                    component_score=url_score,
                ))

    elif submission_type == "image":
        # Decode and run OCR/QR stub
        image_bytes = validate_image_payload(content)
        extracted = extract_text_and_qr(image_bytes)

        extracted_text = extracted.get("text", "")
        qr_urls = extracted.get("qr_urls", [])

        if extracted_text:
            text_res = predict("email", extracted_text)
            text_score = text_res.get("score", 0.0)
            collected_scores.append(text_score)
            for sig in text_res.get("signals", []):
                all_signals.append(_prefix_signal(sig, "Screenshot text", component="Screenshot text", component_score=text_score))

        for qr_url in qr_urls:
            url_res = predict("url", qr_url)
            url_score = url_res.get("score", 0.0)
            collected_scores.append(url_score)
            for sig in url_res.get("signals", []):
                all_signals.append(_prefix_signal(
                    sig,
                    f"QR destination ({qr_url[:40]}...)",
                    source="embedded_url_model",
                    component=f"QR URL {qr_url[:40]}",
                    component_score=url_score,
                ))

        preview = (f"[Image: {len(image_bytes)} bytes] " + (extracted_text or ""))[:200]

    final_score = combine_scores(collected_scores)
    verdict = compute_verdict(final_score)
    advice = build_advice(verdict, submission_type, all_signals)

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
