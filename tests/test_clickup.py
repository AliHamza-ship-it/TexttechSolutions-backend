import hashlib
import hmac
import json
from unittest.mock import AsyncMock

import pytest

from app.core.config import get_settings
from app.database.repositories import memory_store
from app.services.clickup_service import clickup_service


@pytest.fixture
def clickup_on(monkeypatch):
    monkeypatch.setenv("CLICKUP_API_TOKEN", "pk_test")
    monkeypatch.setenv("CLICKUP_LIST_ID", "123")
    monkeypatch.setenv("CLICKUP_WEBHOOK_SECRET", "s3cret")
    get_settings.cache_clear()
    mock = AsyncMock(return_value={"id": "abc123", "url": "https://app.clickup.com/t/abc123"})
    monkeypatch.setattr(clickup_service, "create_task", mock)
    yield mock
    get_settings.cache_clear()


def test_contact_creates_clickup_task_and_links_it(client, mock_smtp, clickup_on):
    r = client.post("/api/v1/contact", json={
        "full_name": "Ayesha Khan", "service": "Website development",
        "message": "Need a site for my shop", "phone": "+923001234567", "email": "a@example.com",
    })
    assert r.status_code == 201
    clickup_on.assert_awaited_once()
    kwargs = clickup_on.await_args.kwargs
    assert kwargs["list_id"] == "123" and "Ayesha Khan" in kwargs["name"]
    assert memory_store.contact_enquiries[0]["clickup_task_id"] == "abc123"


def test_forms_still_work_when_clickup_is_off(client, mock_smtp):
    r = client.post("/api/v1/contact", json={
        "full_name": "Ayesha Khan", "service": "Other", "message": "Hello there", "phone": "+923001234567",
    })
    assert r.status_code == 201


def test_webhook_rejects_bad_signature(client, clickup_on):
    r = client.post("/api/v1/integrations/clickup/webhook", content=b"{}", headers={"X-Signature": "nope"})
    assert r.status_code == 401


def test_webhook_mirrors_status(client, mock_smtp, clickup_on):
    client.post("/api/v1/contact", json={
        "full_name": "Ayesha Khan", "service": "Other", "message": "Hello there", "phone": "+923001234567",
    })
    body = json.dumps({"event": "taskStatusUpdated", "task_id": "abc123",
                       "history_items": [{"after": {"status": "in progress"}}]}).encode()
    sig = hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    r = client.post("/api/v1/integrations/clickup/webhook", content=body, headers={"X-Signature": sig})
    assert r.status_code == 200 and r.json()["changed"]["status"] == "reviewed"
    assert memory_store.contact_enquiries[0]["status"] == "reviewed"


# ---------------- change-request pipeline ----------------
@pytest.fixture
def pipeline_on(monkeypatch, clickup_on):
    for k, v in {"CLICKUP_CHANGE_LIST_ID": "900", "GITHUB_DISPATCH_TOKEN": "ghp",
                 "GITHUB_FRONTEND_REPO": "me/fe", "CI_CALLBACK_SECRET": "cb-secret"}.items():
        monkeypatch.setenv(k, v)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _signed(payload: dict):
    body = json.dumps(payload).encode()
    return body, {"X-Signature": hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()}


def test_approved_change_request_dispatches(client, pipeline_on, monkeypatch):
    from app.api.v1 import clickup as mod
    task = {"id": "t1", "name": "Make hero button green", "markdown_description": "colour", "url": "u", "list": {"id": "900"}}
    monkeypatch.setattr(mod.clickup_service, "get_task", AsyncMock(return_value=task))
    monkeypatch.setattr(mod.clickup_service, "set_status", AsyncMock(return_value=True))
    monkeypatch.setattr(mod.clickup_service, "add_comment", AsyncMock(return_value=True))
    disp = AsyncMock(return_value=True)
    monkeypatch.setattr(mod.github_dispatch, "dispatch_change_request", disp)
    body, hdr = _signed({"event": "taskStatusUpdated", "task_id": "t1", "history_items": [{"after": {"status": "approved for ai"}}]})
    r = client.post("/api/v1/integrations/clickup/webhook", content=body, headers=hdr)
    assert r.json()["change_request"] == "dispatched"
    disp.assert_awaited_once()
    assert disp.await_args.kwargs["task_id"] == "t1"


def test_change_task_in_other_status_is_ignored(client, pipeline_on, monkeypatch):
    from app.api.v1 import clickup as mod
    monkeypatch.setattr(mod.clickup_service, "get_task", AsyncMock(return_value={"id": "t1", "list": {"id": "900"}}))
    disp = AsyncMock(return_value=True)
    monkeypatch.setattr(mod.github_dispatch, "dispatch_change_request", disp)
    body, hdr = _signed({"event": "taskStatusUpdated", "task_id": "t1", "history_items": [{"after": {"status": "to do"}}]})
    r = client.post("/api/v1/integrations/clickup/webhook", content=body, headers=hdr)
    assert r.json()["change_request"] == "ignored-status"
    disp.assert_not_awaited()


def test_approved_status_in_wrong_list_never_dispatches(client, pipeline_on, monkeypatch):
    from app.api.v1 import clickup as mod
    monkeypatch.setattr(mod.clickup_service, "get_task", AsyncMock(return_value={"id": "t1", "list": {"id": "OTHER"}}))
    disp = AsyncMock(return_value=True)
    monkeypatch.setattr(mod.github_dispatch, "dispatch_change_request", disp)
    body, hdr = _signed({"event": "taskStatusUpdated", "task_id": "t1", "history_items": [{"after": {"status": "approved for ai"}}]})
    client.post("/api/v1/integrations/clickup/webhook", content=body, headers=hdr)
    disp.assert_not_awaited()


def test_ci_callback_requires_secret_and_updates_task(client, pipeline_on, monkeypatch):
    from app.api.v1 import clickup as mod
    setter = AsyncMock(return_value=True)
    monkeypatch.setattr(mod.clickup_service, "set_status", setter)
    monkeypatch.setattr(mod.clickup_service, "add_comment", AsyncMock(return_value=True))
    payload = {"task_id": "t1", "stage": "pr_opened", "pr_url": "https://github.com/me/fe/pull/1"}
    assert client.post("/api/v1/integrations/clickup/ci-callback", json=payload).status_code == 401
    ok = client.post("/api/v1/integrations/clickup/ci-callback", json=payload, headers={"X-Callback-Secret": "cb-secret"})
    assert ok.status_code == 200
    setter.assert_awaited_with("t1", "in review")
