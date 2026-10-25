import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import joblib
import pandas as pd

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


def _generate_feature_signals(features: Dict[str, Any], phishing_prob: float) -> List[Dict[str, str]]:
    """Generates truthful, feature-supported explanations based strictly on extracted URL properties."""
    signals = []

    # 1. IP address in domain
    if features.get("is_domain_ip") == 1:
        signals.append({
            "name": "Host is an IP address",
            "explanation": "The URL host is a raw numerical IP address rather than a registered domain name.",
            "impact": "high",
        })

    # 2. Obfuscation (@ symbol or percent encoding)
    if features.get("has_at_symbol") == 1:
        signals.append({
            "name": "Userinfo '@' token in authority",
            "explanation": "URL contains an '@' delimiter in the authority component, commonly used to conceal the actual destination host.",
            "impact": "high",
        })
    elif features.get("percent_encoding_count", 0) > 0:
        count = features["percent_encoding_count"]
        signals.append({
            "name": "Percent-encoded characters",
            "explanation": f"URL contains {count} percent-encoded escape sequence(s) (%XX) which can be used to obfuscate suspicious keywords.",
            "impact": "medium",
        })

    # 3. Subdomain depth
    subdomains = features.get("num_subdomains", 0)
    if subdomains >= 3:
        signals.append({
            "name": "Excessive subdomain hierarchy",
            "explanation": f"URL contains {subdomains} subdomain levels, often used to simulate legitimate brand domains.",
            "impact": "medium",
        })

    # 4. Special character density
    special_count = features.get("num_special_chars", 0)
    special_ratio = features.get("special_char_ratio", 0.0)
    if special_count > 12 or special_ratio > 0.20:
        signals.append({
            "name": "High special character density",
            "explanation": f"URL contains {special_count} special characters ({special_ratio:.1%} of string), typical of complex tracking or deceptive URL patterns.",
            "impact": "medium",
        })

    # 5. Long or complex URL structure
    url_len = features.get("url_length", 0)
    if url_len > 90:
        signals.append({
            "name": "Abnormally long URL length",
            "explanation": f"URL length is {url_len} characters. Phishing and credential redirection links frequently use long paths to hide destinations.",
            "impact": "low" if phishing_prob < 0.6 else "medium",
        })

    # 6. Fallback if few signals triggered
    if not signals:
        if phishing_prob < 0.30:
            signals.append({
                "name": "Standard structural profile",
                "explanation": "Feature extraction indicates normal domain length, standard character distribution, and absence of IP or '@' obfuscation.",
                "impact": "low",
            })
        else:
            signals.append({
                "name": "Statistical risk pattern",
                "explanation": "Extracted character and subdomain ratios align statistically with patterns observed in trained phishing samples.",
                "impact": "medium",
            })

    return signals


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

    # Derive feature-grounded signals
    signals = _generate_feature_signals(features, phishing_prob)

    threshold = float(config.get("threshold", 0.30))
    is_phishing = phishing_prob >= threshold

    return {
        "score": risk_score,
        "signals": signals,
        "raw_probability": round(phishing_prob, 4),
        "threshold": threshold,
        "model_decision": "phishing" if is_phishing else "legitimate",
    }
