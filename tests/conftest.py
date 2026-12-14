from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.app import create_app
from app.core.security import AuthenticatedUser, jwt_verifier
from app.database.repositories import memory_store
from app.services.smtp_service import smtp_service


@pytest.fixture(autouse=True)
def reset_memory_store():
    memory_store.profiles.clear()
    memory_store.roles.clear()
    memory_store.contact_enquiries.clear()
    memory_store.project_enquiries.clear()
    memory_store.waitlist.clear()
    memory_store.feedback.clear()
    memory_store.newsletter.clear()
    memory_store.email_logs.clear()
    from app.database.repositories import DEFAULT_BLOG_POSTS
    memory_store.blog_posts[:] = [dict(p) for p in DEFAULT_BLOG_POSTS]
    yield


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as tc:
        yield tc


@pytest.fixture
def mock_smtp(monkeypatch):
    mock_send = AsyncMock(return_value={"status": "sent", "reason": ""})
    monkeypatch.setattr(smtp_service, "send_email", mock_send)
    return mock_send


@pytest.fixture
def auth_as_user(monkeypatch):
    uid = "11111111-1111-1111-1111-111111111111"
    memory_store.profiles[uid] = {
        "id": uid,
        "full_name": "Standard Client",
        "email": "client@example.com",
        "company_name": "Karachi Retail",
        "phone": "+923001112233",
        "email_verified": True,
    }
    memory_store.roles[uid] = "user"
    monkeypatch.setattr(
        jwt_verifier,
        "verify_access_token",
        lambda token, require_verified_email=True: AuthenticatedUser(
            user_id=uid,
            email="client@example.com",
            email_verified=True,
            role="user",
            claims={"sub": uid, "email": "client@example.com"},
        ),
    )
    return uid


@pytest.fixture
def auth_as_admin(monkeypatch):
    uid = "99999999-9999-9999-9999-999999999999"
    memory_store.profiles[uid] = {
        "id": uid,
        "full_name": "Aakash Admin",
        "email": "admin@texttechsolutions.com",
        "company_name": "Text Tech Ai innovations",
        "phone": "+923053492108",
        "email_verified": True,
    }
    memory_store.roles[uid] = "admin"
    monkeypatch.setattr(
        jwt_verifier,
        "verify_access_token",
        lambda token, require_verified_email=True: AuthenticatedUser(
            user_id=uid,
            email="admin@texttechsolutions.com",
            email_verified=True,
            role="admin",
            claims={"sub": uid, "email": "admin@texttechsolutions.com"},
        ),
    )
    return uid
