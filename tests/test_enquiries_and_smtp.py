def test_contact_and_project_submissions_trigger_smtp(client, mock_smtp):
    c_resp = client.post(
        "/api/v1/contact",
        json={
            "full_name": "Sana Khan",
            "business": "Clifton Clinic",
            "service": "AI & Automation (Chatbots / WhatsApp)",
            "message": "We need WhatsApp appointment reminders.",
            "phone": "+92 300 1234567",
            "email": "sana@clinic.pk",
        },
    )
    assert c_resp.status_code == 201
    assert c_resp.json()["status"] == "received"
    assert mock_smtp.call_count >= 1

    p_resp = client.post(
        "/api/v1/projects",
        json={
            "enquiry_type": "I want a new project / quote",
            "services": ["Website / Online Store", "AI & WhatsApp Automation"],
            "project_details": "Full clinic portal with appointment reminders.",
            "full_name": "Sana Khan",
            "phone": "+92 300 1234567",
            "email": "sana@clinic.pk",
            "contact_pref": "WhatsApp",
            "consent_accepted": True,
        },
    )
    assert p_resp.status_code == 201


def test_waitlist_and_feedback_endpoints(client, mock_smtp):
    w_resp = client.post(
        "/api/v1/projects/waitlist",
        json={
            "product_slug": "an1-crm",
            "full_name": "Kamran Ali",
            "business": "Karachi Motors",
            "email": "kamran@motors.pk",
            "phone": "+923012223344",
            "team_size": "5–20",
        },
    )
    assert w_resp.status_code == 201

    f_resp = client.post(
        "/api/v1/feedback",
        json={
            "full_name": "Kamran Ali",
            "business": "Karachi Motors",
            "service": "Website development",
            "rating": "5 — Excellent",
            "feedback": "Fast handover and clear mobile layout.",
            "publish_ok": "Yes, with my name and business",
            "email": "kamran@motors.pk",
        },
    )
    assert f_resp.status_code == 201
