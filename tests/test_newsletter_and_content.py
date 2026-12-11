from app.database.repositories import memory_store


def test_newsletter_double_opt_in_flow(client, mock_smtp):
    sub = client.post(
        "/api/v1/newsletter/subscribe",
        json={"email": "reader@example.com", "first_name": "Nadia"},
    )
    assert sub.status_code == 201
    assert sub.json()["status"] == "pending"

    rec = memory_store.newsletter["reader@example.com"]
    confirm = client.get(f"/api/v1/newsletter/confirm?token={rec['confirmation_token']}")
    assert confirm.status_code == 200
    assert confirm.json()["status"] == "confirmed"

    unsub = client.get(f"/api/v1/newsletter/unsubscribe?token={rec['unsubscribe_token']}")
    assert unsub.status_code == 200
    assert unsub.json()["status"] == "unsubscribed"


def test_catalog_and_blog_endpoints(client):
    services = client.get("/api/v1/services")
    assert services.status_code == 200
    assert len(services.json()) == 4

    products = client.get("/api/v1/products")
    assert products.status_code == 200
    assert len(products.json()) == 5

    blog = client.get("/api/v1/blog")
    assert blog.status_code == 200
    assert blog.json()["total"] == 7

    genie = client.post("/api/v1/genie/chat", json={"message": "Tell me about PetroA"})
    assert genie.status_code == 200
    assert "PetroA" in genie.json()["reply_html"]
