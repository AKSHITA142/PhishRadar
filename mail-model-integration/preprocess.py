"""
Preprocess and Inference Module for PhishGuard Email Risk Classifier.
Contains standard text cleaning and the standalone predict_email function.
"""

import re
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Fixed impact thresholds calculated from validation phishing email distributions
THRESH_LOW_MED = 0.1440
THRESH_MED_HIGH = 0.2479

CUSTOM_STOP_WORDS = set(ENGLISH_STOP_WORDS).union({
    "you", "your", "yours", "our", "ours", "we", "us", "my", "me", "i"
})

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
        
    if score < 40.0:
        return {"score": score, "verdict": verdict, "signals": []}
        
    vectorizer = model_pipeline.named_steps['tfidf']
    clf = model_pipeline.named_steps['clf']
    feature_names = np.array(vectorizer.get_feature_names_out())
    
    tfidf_vec = vectorizer.transform([cleaned_text])
    feature_indices = tfidf_vec.indices
    tfidf_values = tfidf_vec.data
    weights = clf.coef_[0, feature_indices]
    
    contributions = tfidf_values * weights
    valid_mask = (contributions > 0.1) & (tfidf_values > 0.0)
    
    candidates = []
    for idx, contrib in zip(feature_indices[valid_mask], contributions[valid_mask]):
        term = str(feature_names[idx])
        tokens = term.split()
        if term not in CUSTOM_STOP_WORDS and not all(t in CUSTOM_STOP_WORDS for t in tokens):
            candidates.append({"term": term, "contrib": float(contrib)})
            
    candidates.sort(key=lambda x: x["contrib"], reverse=True)
    
    selected_terms = []
    for cand in candidates:
        term = cand["term"]
        tokens = term.split()
        if len(tokens) == 1 and any(term in b.split() for b in selected_terms if len(b.split()) > 1):
            continue
        selected_terms.append(term)
        if len(tokens) > 1:
            for token in tokens:
                if token in selected_terms:
                    selected_terms.remove(token)
        if len(selected_terms) >= 5:
            break
            
    final_candidates = [c for c in candidates if c["term"] in selected_terms][:5]
    
    signals = []
    for cand in final_candidates:
        contrib = cand["contrib"]
        impact = "high" if contrib >= THRESH_MED_HIGH else ("medium" if contrib >= THRESH_LOW_MED else "low")
        signals.append({
            "name": cand["term"],
            "explanation": cand["term"],
            "impact": impact
        })
        
    res = {"score": score, "verdict": verdict, "signals": signals}
    if 40.0 <= score <= 69.9:
        res["note"] = "This looks promotional or spam-style, not necessarily phishing. Avoid clicking links unless you trust the sender."
    return res
