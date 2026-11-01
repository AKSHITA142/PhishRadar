"""
Preprocess and Inference Module for PhishGuard Email Risk Classifier.
Contains standard text cleaning and the standalone predict_email function.
"""

import re
import numpy as np
from ..attribution import attribution_signals, linear_attributions

def clean_email_text(text: str) -> str:
    """Standardizes whitespace, limits character count to 20k to avoid DoS."""
    if not isinstance(text, str):
        return ""
    text = text[:20000]
    return re.sub(r'\s+', ' ', text).strip()

def predict_email(text: str, model_pipeline) -> dict:
    """
    Returns risk score (0-100), verdict (safe/suspicious/phishing), and top word signals.
    """
    cleaned_text = clean_email_text(text)
    if not cleaned_text or len(cleaned_text) < 5:
        return {"score": 0.0, "verdict": "safe", "signals": []}
    
    prob = model_pipeline.predict_proba([cleaned_text])[0, 1]
    score = round(float(prob * 100.0), 1)
    
    if score >= 70.0:
        verdict = "phishing"
    elif score >= 40.0:
        verdict = "suspicious"
    else:
        verdict = "safe"
        
    vectorizer = model_pipeline.named_steps['tfidf']
    clf = model_pipeline.named_steps['clf']
    feature_names = np.array(vectorizer.get_feature_names_out())

    tfidf_vec = vectorizer.transform([cleaned_text])
    contributions = linear_attributions(clf, tfidf_vec, feature_names, target_label=1)
    signals = attribution_signals(
        contributions,
        source="email_model",
        describe_feature=lambda term: f'Text feature “{term}”',
    )

    res = {"score": score, "verdict": verdict, "signals": signals}
    if 40.0 <= score <= 69.9:
        res["note"] = "This looks promotional or spam-style, not necessarily phishing. Avoid clicking links unless you trust the sender."
    return res
