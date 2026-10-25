# PhishGuard URL Model Integration

## Overview
The URL detection engine in PhishGuard uses a trained scikit-learn `Pipeline` (StandardScaler + LogisticRegression) saved in `ml/artifacts/phishguard_model.joblib` and configured by `ml/artifacts/phishguard_config.json`.

---

## Model Artifacts
- **Model File:** `ml/artifacts/phishguard_model.joblib`
- **Config File:** `ml/artifacts/phishguard_config.json`
- **Classes:** `0` = Phishing, `1` = Legitimate
- **Configured Binary Threshold:** `0.30`

---

## 17 URL Feature Columns
Features are extracted purely from the URL string without visiting or resolving the host:

1. `url_length`: Total character length of URL.
2. `domain_length`: Character length of the parsed hostname.
3. `is_domain_ip`: `1` if hostname is an IPv4 or IPv6 address, else `0`.
4. `tld_length`: Length of the top-level domain suffix.
5. `num_subdomains`: Count of dot-delimited subdomains.
6. `num_letters`: Count of alphabetical characters.
7. `letter_ratio`: Alphabetical character count / total URL length.
8. `num_digits`: Count of numerical digit characters.
9. `digit_ratio`: Numerical digit count / total URL length.
10. `num_equals`: Count of `=` characters.
11. `num_question_marks`: Count of `?` characters.
12. `num_ampersands`: Count of `&` characters.
13. `num_special_chars`: Count of characters in `!#$%&'()*+,-./:;=?@[]_~`.
14. `special_char_ratio`: Special character count / total URL length.
15. `has_at_symbol`: `1` if `@` is present in the netloc / authority, else `0`.
16. `percent_encoding_count`: Count of `%XX` hex escape sequences.
17. `has_obfuscation`: `1` if `@` or percent-encoding is present, else `0`.

---

## Inference Architecture
- `ml/url/features.py`: Implements `extract_url_features(url)` using Python standard library and `tldextract`.
- `ml/url/infer.py`: Implements `predict_url(url)` which caches the model in memory, extracts the 17 features in exact order, evaluates `predict_proba()`, maps class `0` probability to a 0–100 risk score, and derives feature-supported explanatory signals.
- `ml/common/predict.py`: Shared interface `predict(kind, content)` routes `kind="url"` to `predict_url(content)` while preserving teammate email and SMS implementations.
