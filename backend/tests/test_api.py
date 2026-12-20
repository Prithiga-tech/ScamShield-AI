import io

from PIL import Image


def png_bytes(size=(120, 60)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, "white").save(buf, "PNG")
    return buf.getvalue()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_empty_message_rejected_without_echo(client):
    r = client.post("/api/analyze/message", json={"text": "   "})
    assert r.status_code == 422
    assert "input" not in r.text


def test_missing_field_rejected(client):
    assert client.post("/api/analyze/message", json={}).status_code == 422


def test_oversized_message_rejected(client):
    assert client.post("/api/analyze/message", json={"text": "a" * 5001}).status_code == 422


def test_oversized_json_body_rejected_413(client):
    r = client.post("/api/analyze/message", content=b"x" * 70000, headers={"content-type": "application/json"})
    assert r.status_code == 413


def test_message_analysis_saved_and_retrievable(client):
    r = client.post("/api/analyze/message", json={"text": "URGENT: your account will be blocked. Share your OTP now."})
    assert r.status_code == 200
    body = r.json()
    assert body["saved"] and body["case_id"]
    d = client.get(f"/api/history/{body['case_id']}")
    assert d.status_code == 200 and d.json()["analysis_type"] == "message"
    assert d.json()["result"]["findings"]


def test_url_analysis_and_malformed_url(client):
    ok = client.post("/api/analyze/url", json={"url": "http://paypa1-login.com/verify"})
    assert ok.status_code == 200 and ok.json()["result"]["analysis_type"] == "url"
    assert client.post("/api/analyze/url", json={"url": "javascript:alert(1)"}).status_code == 422
    assert client.post("/api/analyze/url", json={"url": ""}).status_code == 422


def test_history_search_filter_pagination(client):
    client.post("/api/analyze/url", json={"url": "https://example.org/"})
    page = client.get("/api/history", params={"type": "url", "limit": 1})
    assert page.status_code == 200
    j = page.json()
    assert j["total"] >= 2 and len(j["items"]) == 1 and j["items"][0]["analysis_type"] == "url"
    assert all(i["analysis_type"] == "message" for i in client.get("/api/history", params={"type": "message"}).json()["items"])
    hit = client.get("/api/history", params={"q": "paypa1"}).json()
    assert hit["total"] >= 1
    assert client.get("/api/history", params={"category": "Bogus"}).status_code == 422
    assert client.get("/api/history", params={"limit": 1000}).status_code == 422


def test_history_missing_case_404(client):
    assert client.get("/api/history/999999").status_code == 404
    assert client.get("/api/reports/999999/pdf").status_code == 404


def test_pdf_report(client):
    cid = client.post("/api/analyze/message", json={"text": "Win a free iPhone! Claim your prize now: bit.ly/x"}).json()["case_id"]
    r = client.get(f"/api/reports/{cid}/pdf")
    assert r.status_code == 200 and r.content.startswith(b"%PDF") and r.headers["content-type"] == "application/pdf"


def test_metrics_shape_and_not_evaluated_when_missing(client, monkeypatch, tmp_path):
    from app.core.config import get_settings
    from app.services import ml_service
    m = client.get("/api/metrics").json()
    assert {"total_analyses", "suspicious_detections", "risk_distribution", "activity", "model", "ocr"} <= set(m)
    monkeypatch.setattr(get_settings(), "model_dir", tmp_path)
    ml_service.reset_cache()
    try:
        m = client.get("/api/metrics").json()
        assert m["model"]["available"] is False
        assert m["model"]["evaluation"] == {"status": "not_evaluated"}
        r = client.post("/api/analyze/message", json={"text": "hello there"})
        assert r.status_code == 200
        assert any(c["status"] == "unavailable" for c in r.json()["result"]["components"])
    finally:
        monkeypatch.undo()
        ml_service.reset_cache()


def test_image_upload_rejects_bad_type_and_content(client):
    assert client.post("/api/analyze/image", files={"file": ("x.txt", b"hello", "text/plain")}).status_code == 415
    assert client.post("/api/analyze/image", files={"file": ("x.png", b"not really a png", "image/png")}).status_code == 415
    assert client.post("/api/analyze/image", files={"file": ("x.png", b"", "image/png")}).status_code == 400
    exe = b"MZ" + b"\x00" * 100
    assert client.post("/api/analyze/image", files={"file": ("evil.png", exe, "image/png")}).status_code == 415


def test_image_upload_oversized_rejected(client, monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), "max_upload_bytes", 1000)
    r = client.post("/api/analyze/image", files={"file": ("big.png", png_bytes((400, 400)), "image/png")})
    assert r.status_code == 413


def test_image_upload_ocr_unavailable_fallback(client, monkeypatch):
    from app.services import ocr_service
    monkeypatch.setattr(ocr_service, "ocr_status", lambda: {"available": False, "reason": "Tesseract OCR engine was not found.", "languages": []})
    r = client.post("/api/analyze/image", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 200
    j = r.json()
    assert j["ocr_available"] is False and j["text"] == "" and "Tesseract" in j["warning"]


def test_image_upload_valid_returns_reviewable_text_shape(client):
    r = client.post("/api/analyze/image", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 200
    assert set(r.json()) >= {"ocr_available", "text", "language", "notice"}


def test_cors_only_allows_local_frontend(client):
    ok = client.options("/api/analyze/message", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    bad = client.options("/api/analyze/message", headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in bad.headers
