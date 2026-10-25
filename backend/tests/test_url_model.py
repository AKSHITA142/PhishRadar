import pytest
from ml.url.features import extract_url_features
from ml.url.infer import predict_url, load_artifacts


def test_model_and_config_loading():
    model, config = load_artifacts()
    assert model is not None
    assert config is not None
    assert config["model_type"] == "LogisticRegression"
    assert config["threshold"] == 0.3
    assert config["phishing_label"] == 0
    assert len(config["feature_columns"]) == 17


def test_feature_extraction_order_and_count():
    model, config = load_artifacts()
    features = extract_url_features("https://example.com/test?id=1")

    # Verify all 17 feature columns are present in extracted dictionary
    for col in config["feature_columns"]:
        assert col in features, f"Missing feature column: {col}"


def test_normal_https_url():
    result = predict_url("https://www.google.com")
    assert "score" in result
    assert "signals" in result
    assert isinstance(result["score"], (int, float))
    assert 0.0 <= result["score"] <= 100.0
    assert result["model_decision"] in ("phishing", "legitimate")
    # Clean Google homepage should have low phishing score
    assert result["score"] < 40.0


def test_url_without_scheme():
    result = predict_url("example.com/verify?account=test")
    assert "score" in result
    assert 0.0 <= result["score"] <= 100.0


def test_ip_address_url():
    result = predict_url("http://192.168.1.50/admin/login.php")
    assert result["score"] >= 70.0
    assert any("ip address" in s["name"].lower() for s in result["signals"])


def test_url_with_at_symbol_obfuscation():
    result = predict_url("http://legitimate-brand.com@evil-phishing-host.xyz/auth")
    assert result["score"] >= 70.0
    assert any("@" in s["name"] or "userinfo" in s["name"].lower() for s in result["signals"])


def test_url_with_percent_encoding():
    result = predict_url("https://example.com/%20%20%20%2F%3Ftest")
    assert any("percent-encoded" in s["name"].lower() for s in result["signals"])


def test_empty_and_whitespace_url():
    with pytest.raises(ValueError):
        predict_url("")

    with pytest.raises(ValueError):
        predict_url("   ")


def test_consistent_output_schema():
    result = predict_url("https://github.com/torvalds/linux")
    assert isinstance(result["score"], float)
    assert isinstance(result["signals"], list)
    assert isinstance(result["raw_probability"], float)
    assert isinstance(result["threshold"], float)
    assert result["model_decision"] in ("phishing", "legitimate")

    for s in result["signals"]:
        assert "name" in s
        assert "explanation" in s
        assert s["impact"] in ("high", "medium", "low")


def test_model_loading_failure(monkeypatch):
    import ml.url.infer as infer_mod
    monkeypatch.setattr(infer_mod, "_MODEL_PATH", infer_mod._ARTIFACTS_DIR / "non_existent_model.joblib")
    monkeypatch.setattr(infer_mod, "_loaded_model", None)
    with pytest.raises(FileNotFoundError):
        infer_mod.load_artifacts()
