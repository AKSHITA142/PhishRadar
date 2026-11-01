"""Email inference for PhishGuard (Person B).

The backend never imports this directly. It calls ml/common/predict.py, whose
"email" branch calls predict_email() below.

Contract (docs/api.md): predict_email(text) -> {"score": float 0-100, "signals": [...]}
Verdict thresholds (safe / suspicious / phishing) are applied by the backend,
so they live in one place only.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib

from .preprocess import predict_email as _score_email

# ml/text/infer.py -> ml/artifacts/text_email.joblib
MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "text_email.joblib"


def friendly_explanation(term: str) -> str:
    """Compatibility helper; live predictions use model attributions directly."""
    return f"Model feature {term!r}; see its attribution direction to tell whether it raised or lowered risk."


@lru_cache(maxsize=1)
def _load_model():
    """Load the saved pipeline once per process."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Email model artifact not found at: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


def predict_email(text: str) -> dict:
    """Score one email. Never fetches or opens anything inside the email."""
    raw = _score_email(text, _load_model())
    return {"score": raw["score"], "signals": raw["signals"]}
