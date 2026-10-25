"""Smoke tests for the email model. Run from the repo root: python -m pytest tests -q"""
from ml.text.infer import friendly_explanation, predict_email

SPAM = (
    "Subject: Limited time offer - save up to 70% today only!\n"
    "Exclusive flash sale! Get incredible discounts on watches, apparel, and "
    "electronic accessories. Our stock is clearing out fast, so visit our site now "
    "to claim your discount coupon. Click here to view items and place your order "
    "immediately. To stop receiving these notifications, reply with remove."
)
PHISH = (
    "URGENT: Your bank account has been locked due to suspicious login attempts. "
    "Click here immediately to verify your identity and secure your account."
)
NORMAL = (
    "Hi Alex, attached is the revised project roadmap for next month. Please check "
    "the deadlines for the backend delivery and let me know if anything looks off."
)


def test_contract_shape():
    result = predict_email(PHISH)
    assert set(result) == {"score", "signals"}
    assert 0 <= result["score"] <= 100
    for s in result["signals"]:
        assert set(s) == {"name", "explanation", "impact"}
        assert s["impact"] in {"high", "medium", "low"}


def test_spam_and_phish_score_high_with_signals():
    for text in (SPAM, PHISH):
        result = predict_email(text)
        assert result["score"] >= 70
        assert 1 <= len(result["signals"]) <= 5


def test_normal_email_scores_low_without_signals():
    result = predict_email(NORMAL)
    assert result["score"] < 40
    assert result["signals"] == []


def test_empty_and_huge_input_do_not_crash():
    assert predict_email("") == {"score": 0.0, "signals": []}
    assert predict_email(None) == {"score": 0.0, "signals": []}  # type: ignore[arg-type]
    assert 0 <= predict_email("click here " * 50000)["score"] <= 100


def test_friendly_matching_is_whole_word():
    assert "bank" in friendly_explanation("your bank").lower()
    assert "bankruptcy" in friendly_explanation("bankruptcy")  # generic fallback, not the bank line
