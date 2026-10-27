import base64
from fastapi import status


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


def test_analyze_phishing_url(client):
    payload = {
        "type": "url",
        "content": "https://paypa1-account-login.com/verify-credentials",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "submission_id" in data
    assert data["verdict"] == "phishing"
    assert data["risk_score"] >= 70.0
    assert len(data["signals"]) >= 1
    assert "Do not open the link" in data["advice"]

    # Verify signal format
    first_signal = data["signals"][0]
    assert "name" in first_signal
    assert "explanation" in first_signal
    assert first_signal["impact"] in ("high", "medium", "low")


def test_analyze_safe_url(client):
    payload = {
        "type": "url",
        "content": "https://google.com/search?q=weather",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["verdict"] == "safe"
    assert data["risk_score"] <= 39.0
    assert "No warning signs found" in data["advice"]


def test_analyze_email_text(client):
    payload = {
        "type": "text",
        "content": "URGENT: Your account has been suspended! Please confirm your credentials immediately to avoid penalties.",
        "text_kind": "email",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["verdict"] in ("phishing", "suspicious")
    assert len(data["signals"]) > 0


def test_email_with_embedded_phishing_url(client):
    # Polite text containing a malicious IP address link
    payload = {
        "type": "text",
        "content": "Good morning, please review the revised project budget at http://192.168.1.100/login.php?user=admin. Thank you!",
        "text_kind": "email",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["verdict"] == "phishing"
    assert data["risk_score"] >= 70.0
    assert any("embedded link" in s["name"].lower() for s in data["signals"])


def test_analyze_sms_text(client):
    payload = {
        "type": "text",
        "content": "USPS: Your package delivery failed. Please update delivery address at bit.ly/usps-resched",
        "text_kind": "sms",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["risk_score"] >= 40.0
    assert any("smishing" in s["name"].lower() or "short url" in s["name"].lower() for s in data["signals"])


def test_validation_empty_url(client):
    payload = {"type": "url", "content": "   "}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "cannot be empty" in response.json()["detail"].lower()


def test_validation_invalid_scheme(client):
    payload = {"type": "url", "content": "ftp://files.example.com/data"}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "scheme" in response.json()["detail"].lower()


def test_validation_url_length(client):
    long_url = "https://example.com/" + ("a" * 2050)
    payload = {"type": "url", "content": long_url}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "maximum" in response.json()["detail"].lower()


def test_validation_empty_text(client):
    payload = {"type": "text", "content": " "}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "cannot be empty" in response.json()["detail"].lower()


def test_validation_too_short_text(client):
    payload = {"type": "text", "content": "abc"}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "too short" in response.json()["detail"].lower()


def test_validation_text_length(client):
    long_text = "x" * 10005
    payload = {"type": "text", "content": long_text}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422
    assert "maximum" in response.json()["detail"].lower()


def test_feedback_flow(client):
    # 1. Analyze an item
    analyze_resp = client.post(
        "/api/analyze",
        json={"type": "url", "content": "https://suspicious-verify.com/login"},
    )
    assert analyze_resp.status_code == status.HTTP_200_OK
    submission_id = analyze_resp.json()["submission_id"]

    # 2. Submit feedback
    feedback_resp = client.post(
        "/api/feedback",
        json={"submission_id": submission_id, "user_label": "phishing"},
    )
    assert feedback_resp.status_code == status.HTTP_200_OK
    assert feedback_resp.json() == {"ok": True}

    # 3. Verify it is reflected in history
    history_resp = client.get("/api/history")
    assert history_resp.status_code == status.HTTP_200_OK
    items = history_resp.json()
    assert len(items) == 1
    assert items[0]["submission_id"] == submission_id
    assert items[0]["feedback"] == "phishing"


def test_feedback_non_existent_submission(client):
    response = client.post(
        "/api/feedback",
        json={"submission_id": 999999, "user_label": "phishing"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "does not exist" in response.json()["detail"]


def test_history_preview_truncation(client):
    long_preview_content = "https://example.com/test-path?" + ("param=value&" * 30)
    assert len(long_preview_content) > 200

    client.post("/api/analyze", json={"type": "url", "content": long_preview_content})
    history_resp = client.get("/api/history?limit=10")
    items = history_resp.json()
    assert len(items) == 1
    assert len(items[0]["preview"]) <= 200


def test_rate_limiting(client):
    # Burst 30 requests within limit
    for i in range(30):
        resp = client.post(
            "/api/analyze",
            json={"type": "url", "content": f"https://example.com/page{i}"},
        )
        assert resp.status_code == status.HTTP_200_OK

    # 31st request triggers 429
    exceeded_resp = client.post(
        "/api/analyze",
        json={"type": "url", "content": "https://example.com/page-exceeded"},
    )
    assert exceeded_resp.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "rate limit exceeded" in exceeded_resp.json()["detail"].lower()
