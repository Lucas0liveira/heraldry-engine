from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_render_ok():
    body = client.get("/api/render", params={"blazon": "Gules, a chevron Argent"}).json()
    assert body["ok"] is True
    assert body["arms"] == {"field": "gules", "ordinary": {"kind": "chevron", "tincture": "argent"}}
    assert body["svg"].startswith("<svg")


def test_render_error():
    r = client.get("/api/render", params={"blazon": "Gules, a griffin Or"})
    assert r.status_code == 400
    body = r.json()
    assert body["ok"] is False
    assert "griffin" in body["error"]
    assert body["position"] == 9
