def test_admin_endpoints_reject_standard_user(client, auth_as_user):
    resp = client.get("/api/v1/admin/overview", headers={"Authorization": "Bearer user.jwt"})
    assert resp.status_code == 403


def test_admin_endpoints_allow_admin_role(client, auth_as_admin):
    overview = client.get("/api/v1/admin/overview", headers={"Authorization": "Bearer admin.jwt"})
    assert overview.status_code == 200
    assert overview.json()["counts"]["blog_posts"] == 7

    created = client.post(
        "/api/v1/admin/blog",
        headers={"Authorization": "Bearer admin.jwt"},
        json={
            "slug": "sindhi-ocr-benchmark",
            "title": "Sindhi OCR Benchmark Notes",
            "h1": "Sindhi OCR Benchmark Notes",
            "excerpt": "Practical notes on evaluating Arabic-script OCR accuracy.",
            "meta_description": "Practical notes on evaluating Sindhi OCR models across print scans.",
            "body_html": "<p>Detailed benchmark observations for Sindhi OCR quality control.</p>",
            "category_slugs": ["language-ai-nlp"],
        },
    )
    assert created.status_code == 201
    assert created.json()["slug"] == "sindhi-ocr-benchmark"
