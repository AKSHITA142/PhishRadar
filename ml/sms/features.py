"""Feature extraction and domain validation for SMS phishing detection."""
from __future__ import annotations

import re
from urllib.parse import urlparse
import numpy as np
import pandas as pd


class SMSFeatureExtractor:
    """Extracts meta and statistical features from SMS text matching the trained model."""

    def __init__(self, q33: float = 42.0, q66: float = 101.0):
        self.q33_ = q33
        self.q66_ = q66

    def transform(self, texts: list[str]) -> pd.DataFrame:
        records = []
        for text in texts:
            if not isinstance(text, str):
                text = str(text) if text is not None else ""
            
            char_len = len(text)
            words = text.split()
            word_count = len(words)
            digits = sum(c.isdigit() for c in text)
            digit_ratio = digits / max(char_len, 1)
            upper_ratio = sum(c.isupper() for c in text) / max(char_len, 1)
            exclamations = text.count("!")
            special_chars = len(re.findall(r"[^a-zA-Z0-9\s]", text))

            # Length bucket categorical feature
            if char_len <= self.q33_:
                length_bucket = "short"
            elif char_len <= self.q66_:
                length_bucket = "medium"
            else:
                length_bucket = "long"

            # Binary indicators
            has_url = 1 if re.search(r"https?://|\b\w+\.(com|in|org|net|xyz|biz|info|site|online|ly|co|me|top|app|live)\b", text, re.I) else 0
            has_long_num = 1 if re.search(r"\b\d{7,}\b", text) else 0
            has_currency = 1 if re.search(r"[$€£₹¥]|\b(rs\.?|inr|usd|eur)\b", text, re.I) else 0

            records.append({
                "char_len_log": float(np.log1p(char_len)),
                "word_count_log": float(np.log1p(word_count)),
                "digit_count_log": float(np.log1p(digits)),
                "digit_ratio": float(digit_ratio),
                "upper_ratio": float(upper_ratio),
                "exclamation_count_log": float(np.log1p(exclamations)),
                "special_char_count_log": float(np.log1p(special_chars)),
                "has_url": has_url,
                "has_long_num": has_long_num,
                "has_currency": has_currency,
                "length_bucket": length_bucket,
            })
        return pd.DataFrame(records)


def is_trusted_authority_domain(text: str) -> bool:
    """Checks whether the text contains exclusively legitimate government domains (.gov.in / .nic.in)."""
    if not isinstance(text, str):
        return False
    url_pattern = r"(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?"
    found_urls = re.findall(url_pattern, text, re.IGNORECASE)
    if not found_urls:
        return False

    trusted_root_suffixes = ("gov.in", "nic.in")
    for raw_url in found_urls:
        candidate = raw_url if re.match(r"^https?://", raw_url, re.I) else f"http://{raw_url}"
        parsed = urlparse(candidate)
        netloc = (parsed.netloc or "").lower().split(":")[0]
        if not any(netloc == root or netloc.endswith("." + root) for root in trusted_root_suffixes):
            return False
    return True
