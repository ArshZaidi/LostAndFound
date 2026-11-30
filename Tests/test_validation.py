import io
from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app

client = TestClient(app)


def _png_bytes(color=(255, 0, 0), size=(64, 64)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_text_requires_fields():
    r = client.post("/api/matching/text", json={"lost_item": {"description": "x"}})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_photo_rejects_non_image():
    r = client.post(
        "/api/matching/photo",
        files={"image_a": ("a.txt", b"not an image", "text/plain"), "image_b": ("b.png", _png_bytes(), "image/png")},
    )
    assert r.status_code == 400


def test_photo_accepts_valid_images():
    r = client.post(
        "/api/matching/photo",
        files={"image_a": ("a.png", _png_bytes((255, 0, 0)), "image/png"),
               "image_b": ("b.png", _png_bytes((255, 0, 0)), "image/png")},
    )
    assert r.status_code == 200
    body = r.json()
    assert 0.0 <= body["similarity"] <= 1.0
    assert "limitations" in body


def test_ocr_returns_demo_or_unavailable():
    r = client.post("/api/verification/ocr", files={"image": ("id.png", _png_bytes(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["demo_verification"] is True