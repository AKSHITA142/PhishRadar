import re
from urllib.parse import urlparse

# Well-known reputable root domains for the stub
REPUTABLE_DOMAINS = {
    "google.com",
    "github.com",
    "apple.com",
    "microsoft.com",
    "amazon.com",
    "wikipedia.org",
    "python.org",
    "fastapi.tiangolo.com",
    "stackoverflow.com",
    "nytimes.com",
    "gov.uk",
    "irs.gov",
}

SUSPICIOUS_URL_KEYWORDS = [
    "login",
    "verify",
    "verification",
    "signin",
    "sign-in",
    "secure",
    "security-update",
    "update-account",
    "wallet",
    "banking",
    "recover",
    "password",
    "authenticate",
]

TYPOSQUAT_PATTERNS = [
    (r"paypa[l1i]", "paypa1"),
    (r"g[o0]{2}gle", "g00gle"),
    (r"micr[o0]s[o0]ft", "micros0ft"),
    (r"app[l1i]e", "app1e"),
    (r"amaz[o0]n", "amaz0n"),
    (r"netf[l1i]x", "netf1ix"),
]

SUSPICIOUS_TLDS = {".xyz", ".top", ".tk", ".ml", ".cf", ".gq", ".work", ".click"}


def _predict_url(url: str) -> dict:
    url_lower = url.lower()
    signals = []
    base_score = 15.0

    parsed = urlparse(url_lower if "://" in url_lower else f"http://{url_lower}")
    hostname = parsed.hostname or ""

    # Check for known reputable domains
    for rep_domain in REPUTABLE_DOMAINS:
        if hostname == rep_domain or hostname.endswith("." + rep_domain):
            return {
                "score": 8.0,
                "signals": [
                    {
                        "name": "Recognized legitimate domain",
                        "explanation": f"Domain '{rep_domain}' matches a recognized, high-reputation organization.",
                        "impact": "low",
                    },
                    {
                        "name": "Valid secure protocol format",
                        "explanation": "No suspicious subdomains or deceptive credential prompts detected.",
                        "impact": "low",
                    },
                ],
            }

    # Check for raw IP address as host
    if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", hostname):
        base_score += 50.0
        signals.append({
            "name": "Direct IP address host",
            "explanation": "URL uses a raw numerical IP address instead of a standard verified domain name.",
            "impact": "high",
        })

    # Check typosquatting / digit-for-letter substitution
    for pattern, name in TYPOSQUAT_PATTERNS:
        if re.search(pattern, hostname) and not any(r in hostname for r in ["google.com", "apple.com", "microsoft.com", "amazon.com", "netflix.com", "paypal.com"]):
            base_score += 45.0
            signals.append({
                "name": "Potential typosquatting / character substitution",
                "explanation": f"Domain appears to mimic a known brand using deceptive characters (matched '{name}').",
                "impact": "high",
            })
            break

    # Check suspicious keywords in path or hostname
    found_keywords = [kw for kw in SUSPICIOUS_URL_KEYWORDS if kw in url_lower]
    if found_keywords:
        base_score += 35.0
        signals.append({
            "name": "Credential harvesting keywords",
            "explanation": f"URL contains keywords frequently associated with phishing forms: {', '.join(found_keywords[:3])}.",
            "impact": "high",
        })

    # Check suspicious TLDs
    if any(hostname.endswith(tld) for tld in SUSPICIOUS_TLDS):
        base_score += 25.0
        signals.append({
            "name": "High-risk top-level domain",
            "explanation": f"The domain uses an extension ({hostname.split('.')[-1]}) commonly leveraged in disposable phishing campaigns.",
            "impact": "medium",
        })

    # Check excessive subdomains or hyphens
    subdomain_parts = hostname.split(".")
    if len(subdomain_parts) > 3 or hostname.count("-") >= 2:
        base_score += 20.0
        signals.append({
            "name": "Deceptive subdomain structure",
            "explanation": "The hostname contains multiple levels or hyphens designed to obfuscate the real destination.",
            "impact": "medium",
        })

    # Default fallback signals if clean
    if not signals:
        signals.append({
            "name": "Unverified domain",
            "explanation": "No prominent phishing indicators found, but domain lacks established reputation history.",
            "impact": "low",
        })

    final_score = min(max(base_score, 0.0), 96.0)
    return {"score": round(final_score, 1), "signals": signals}


def _predict_email(content: str) -> dict:
    content_lower = content.lower()
    signals = []
    base_score = 15.0

    urgent_triggers = [
        "urgent",
        "immediately",
        "within 24 hours",
        "action required",
        "account suspended",
        "unauthorized access",
        "locked out",
        "critical alert",
    ]
    credential_triggers = [
        "password",
        "verify your identity",
        "confirm your credentials",
        "click here to login",
        "update payment method",
        "social security",
        "ssn",
    ]
    financial_triggers = [
        "wire transfer",
        "invoice attached",
        "crypto",
        "gift card",
        "bitcoin",
        "tax refund",
        "overdue payment",
    ]

    matched_urgent = [t for t in urgent_triggers if t in content_lower]
    if matched_urgent:
        base_score += 35.0
        signals.append({
            "name": "Urgent coercion tactics",
            "explanation": f"Email employs pressure language to prompt impulsive reaction: '{matched_urgent[0]}'.",
            "impact": "high",
        })

    matched_cred = [t for t in credential_triggers if t in content_lower]
    if matched_cred:
        base_score += 35.0
        signals.append({
            "name": "Credential harvesting pretext",
            "explanation": f"Message requests verification of sensitive login or identity details ('{matched_cred[0]}').",
            "impact": "high",
        })

    matched_fin = [t for t in financial_triggers if t in content_lower]
    if matched_fin:
        base_score += 25.0
        signals.append({
            "name": "Financial or payment diversion indicator",
            "explanation": f"Message mentions high-risk financial transfers or gift cards ('{matched_fin[0]}').",
            "impact": "medium",
        })

    if not signals:
        signals.append({
            "name": "Standard conversational tone",
            "explanation": "No coercive language, urgency threats, or credential harvesting patterns detected.",
            "impact": "low",
        })

    final_score = min(max(base_score, 5.0), 95.0)
    return {"score": round(final_score, 1), "signals": signals}


def _predict_sms(content: str) -> dict:
    content_lower = content.lower()
    signals = []
    base_score = 15.0

    smishing_delivery = ["usps", "fedex", "ups", "package", "parcel", "delivery failed", "undelivered"]
    smishing_bank = ["fraud alert", "bank alert", "card locked", "suspended", "unrecognized charge"]
    shortened_links = ["bit.ly", "tinyurl.com", "t.co", "is.gd", "rb.gy"]

    if any(k in content_lower for k in smishing_delivery):
        base_score += 40.0
        signals.append({
            "name": "Package delivery smishing pretext",
            "explanation": "Message mimics postal or courier services claiming failed parcel delivery.",
            "impact": "high",
        })

    if any(k in content_lower for k in smishing_bank):
        base_score += 45.0
        signals.append({
            "name": "Impersonated financial urgency",
            "explanation": "SMS simulates urgent bank fraud alert urging recipient to take unverified action.",
            "impact": "high",
        })

    if any(k in content_lower for k in shortened_links):
        base_score += 25.0
        signals.append({
            "name": "Obfuscated short URL",
            "explanation": "Uses a generic URL shortener that conceals the true landing page destination.",
            "impact": "medium",
        })

    if not signals:
        signals.append({
            "name": "Neutral SMS content",
            "explanation": "No common smishing lures or concealed hyperlinks identified.",
            "impact": "low",
        })

    final_score = min(max(base_score, 5.0), 95.0)
    return {"score": round(final_score, 1), "signals": signals}


def predict(kind: str, content: str) -> dict:
    """
    kind: "url" | "email" | "sms"
    returns: {
      "score": float,   # 0-100 phishing risk
      "signals": [ {"name": str, "explanation": str, "impact": "high"|"medium"|"low"} ]
    }
    """
    normalized_kind = (kind or "").strip().lower()

    if normalized_kind == "url":
        try:
            try:
                from ..url.infer import predict_url
            except (ImportError, ValueError):
                from ml.url.infer import predict_url
            return predict_url(content)
        except Exception:
            # Fallback to heuristic URL evaluator if artifact loading fails
            return _predict_url(content)
    elif normalized_kind == "email":
        try:
            try:
                from ..text.infer import predict_email
            except (ImportError, ValueError):
                from ml.text.infer import predict_email
            return predict_email(content)
        except Exception:
            # Fallback to heuristic email evaluator if artifact loading fails
            return _predict_email(content)
    elif normalized_kind == "sms":
        try:
            try:
                from ..sms.infer import predict_sms
            except (ImportError, ValueError):
                from ml.sms.infer import predict_sms
            return predict_sms(content)
        except Exception:
            # Fallback to heuristic SMS evaluator if artifact loading fails
            return _predict_sms(content)
    else:
        # Fallback to email/text model for general text
        try:
            try:
                from ..text.infer import predict_email
            except (ImportError, ValueError):
                from ml.text.infer import predict_email
            return predict_email(content)
        except Exception:
            return _predict_email(content)
