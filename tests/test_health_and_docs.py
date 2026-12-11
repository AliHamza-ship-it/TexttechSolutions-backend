def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "texttech-backend"


def test_openapi_docs_available(client):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    schema = resp.json()
    assert schema["info"]["title"] == "Text Tech Ai innovations API"
    assert "/api/v1/auth/login" in schema["paths"]
    assert "/api/v1/contact" in schema["paths"]
