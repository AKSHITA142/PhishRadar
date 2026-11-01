import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import joblib
import pandas as pd

from ..attribution import attribution_signals, linear_attributions
from .features import extract_url_features

# Resolve artifact paths relative to project ml directory, not cwd
_ML_DIR = Path(__file__).resolve().parent.parent
_ARTIFACTS_DIR = _ML_DIR / "artifacts"
_MODEL_PATH = _ARTIFACTS_DIR / "phishguard_model.joblib"
_CONFIG_PATH = _ARTIFACTS_DIR / "phishguard_config.json"
if not _CONFIG_PATH.exists():
    _CONFIG_PATH = _ARTIFACTS_DIR / "config.json"

_loaded_model = None
_loaded_config = None


def load_artifacts() -> tuple:
    """Loads and caches the model and config artifacts. Raises RuntimeError on failure."""
    global _loaded_model, _loaded_config
    if _loaded_model is not None and _loaded_config is not None:
        return _loaded_model, _loaded_config

    if not _MODEL_PATH.exists():
        raise FileNotFoundError(f"Model artifact not found at: {_MODEL_PATH}")
    if not _CONFIG_PATH.exists():
        raise FileNotFoundError(f"Model config not found at: {_CONFIG_PATH}")

    try:
        model = joblib.load(_MODEL_PATH)
    except Exception as exc:
        raise RuntimeError(f"Failed to load URL model artifact: {exc}") from exc

    try:
        with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
            config = json.load(f)
    except Exception as exc:
        raise RuntimeError(f"Failed to load URL model configuration: {exc}") from exc

    _loaded_model = model
    _loaded_config = config
    return _loaded_model, _loaded_config


_FEATURE_LABELS = {
    "url_length": "URL length",
    "domain_length": "Host name length",
    "is_domain_ip": "Host is a numeric IP address",
    "tld_length": "Top-level domain length",
    "num_subdomains": "Number of subdomains",
    "num_letters": "Letter count",
    "letter_ratio": "Letter ratio",
    "num_digits": "Digit count",
    "digit_ratio": "Digit ratio",
    "num_equals": "Equals sign count",
    "num_question_marks": "Question mark count",
    "num_ampersands": "Ampersand count",
    "num_special_chars": "Special character count",
    "special_char_ratio": "Special character ratio",
    "has_at_symbol": "At sign in URL authority",
    "percent_encoding_count": "Percent-encoded character count",
    "has_obfuscation": "URL obfuscation feature",
}


def _describe_url_feature(feature: str, features: Dict[str, Any]) -> str:
    label = _FEATURE_LABELS.get(feature, feature.replace("_", " ").capitalize())
    value = features.get(feature)
    if feature in {"is_domain_ip", "has_at_symbol", "has_obfuscation"}:
        observed = "present" if value else "absent"
    elif feature in {"letter_ratio", "digit_ratio", "special_char_ratio"}:
        observed = f"{float(value):.1%}"
    else:
        observed = str(value)
    return f"{label} (observed: {observed})"


def predict_url(url: str) -> Dict[str, Any]:
    """Runs inference with the trained PhishGuard URL LogisticRegression pipeline."""
    model, config = load_artifacts()

    # Extract exactly the required features
    features = extract_url_features(url)
    feature_columns = config["feature_columns"]

    # Select exactly the 17 feature columns in order
    df = pd.DataFrame([features]).reindex(columns=feature_columns)

    # Obtain class probabilities
    classes = list(model.classes_)
    phishing_label = config.get("phishing_label", 0)
    if phishing_label not in classes:
        raise ValueError(f"Configured phishing label '{phishing_label}' not found in model classes {classes}")

    phishing_idx = classes.index(phishing_label)
    probabilities = model.predict_proba(df)[0]
    phishing_prob = float(probabilities[phishing_idx])

    # Convert probability to risk score (0-100)
    risk_score = round(min(max(phishing_prob * 100.0, 0.0), 100.0), 1)

    # Explain the same scaled feature row and classifier that produced this score.
    if hasattr(model, "steps"):
        classifier = model.steps[-1][1]
        transformed = model[:-1].transform(df)
    else:
        classifier = model
        transformed = df.to_numpy()
    contributions = linear_attributions(
        classifier,
        transformed,
        feature_columns,
        target_label=phishing_label,
    )
    signals = attribution_signals(
        contributions,
        source="url_model",
        describe_feature=lambda feature: _describe_url_feature(feature, features),
    )

    threshold = float(config.get("threshold", 0.30))
    is_phishing = phishing_prob >= threshold

    return {
        "score": risk_score,
        "signals": signals,
        "raw_probability": round(phishing_prob, 4),
        "threshold": threshold,
        "model_decision": "phishing" if is_phishing else "legitimate",
    }
