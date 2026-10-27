"""Unit and integration tests for SMS phishing (smishing) model inference."""
import pytest
from fastapi import status
from ml.sms.infer import predict_sms, load_sms_model, load_sms_extractor


def test_sms_model_and_extractor_loading():
    """Verify that the model and extractor artifacts load without errors."""
    model = load_sms_model()
    extractor = load_sms_extractor()
    assert model is not None
    assert extractor is not None
    assert hasattr(extractor, "q33_")
    assert hasattr(extractor, "q66_")


def test_sms_contract_shape():
    """Verify return format conforms to {score, verdict, signals}."""
    res = predict_sms("Hello, are we still having lunch today?")
    assert "score" in res
    assert "verdict" in res
    assert "signals" in res
    assert isinstance(res["score"], float)
    assert 0.0 <= res["score"] <= 100.0
    assert res["verdict"] in ("Safe", "Suspicious", "Phishing/Spam")
    assert isinstance(res["signals"], list)


def test_sms_transactional_otp_gate():
    """Transactional OTPs without external links should be recognized as safe."""
    res = predict_sms("Your OTP for transaction at SBI netbanking is 392810. Do not share.")
    assert res["score"] <= 10.0
    assert res["verdict"] == "Safe"
    assert any("authentication code" in s["name"].lower() or "otp" in s["name"].lower() for s in res["signals"])


def test_sms_verified_gov_domain_gate():
    """Messages linking solely to official government domains (.gov.in/.nic.in) should be safe."""
    res = predict_sms("E-Challan issued. View and pay your fine at https://echallan.parivahan.gov.in")
    assert res["score"] == 0.0
    assert res["verdict"] == "Safe"
    assert any("government domain" in s["name"].lower() for s in res["signals"])


def test_sms_dlt_sender_gate():
    """Messages from verified DLT headers without obfuscated shorteners should be safe."""
    res = predict_sms("Your ride OTP is 4920", sender_header="RAPIDO")
    assert res["score"] == 0.0
    assert res["verdict"] == "Safe"


def test_sms_smishing_with_link():
    """Smishing messages with fake verification links should score high."""
    res = predict_sms(
        "URGENT: Your SBI bank account will be blocked today! Verify your PAN now at http://sbi-pan-kyc.xyz"
    )
    assert res["score"] >= 70.0
    assert res["verdict"] == "Phishing/Spam"
    assert any("link" in s["name"].lower() or "urgency" in s["name"].lower() for s in res["signals"])


def test_sms_smishing_phone_callback():
    """Electricity disconnection scams with phone callbacks should be flagged."""
    res = predict_sms(
        "Dear consumer your electricity power will be disconnected at 9:30pm. Immediately call officer at 9876543210."
    )
    assert res["score"] >= 70.0
    assert res["verdict"] == "Phishing/Spam"
    assert any("callback" in s["name"].lower() or "urgency" in s["name"].lower() for s in res["signals"])


def test_sms_empty_and_whitespace_input():
    """Empty and whitespace inputs should return zero score safely without crashing."""
    assert predict_sms("") == {"score": 0.0, "verdict": "Safe", "signals": []}
    assert predict_sms("   \n\t  ") == {"score": 0.0, "verdict": "Safe", "signals": []}


def test_sms_api_end_to_end(client):
    """Verify end-to-end API response for SMS analysis."""
    payload = {
        "type": "text",
        "text_kind": "sms",
        "content": "ALERT: Your account was debited Rs 25,000. If unauthorized, call 9876543210 immediately.",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["verdict"] in ("suspicious", "phishing")
    assert data["risk_score"] >= 40.0
    assert len(data["signals"]) > 0
