from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.deps import RequestAuthContext, get_optional_user
from app.core.config import get_settings
from app.database.repositories import repository
from app.schemas.enquiries import EnquiryResponse, FeedbackSubmissionRequest
from app.services import crm_sync
from app.services.email_templates import render_email_template
from app.services.smtp_service import smtp_service

router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post("", response_model=EnquiryResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    payload: FeedbackSubmissionRequest,
    background: BackgroundTasks,
    ctx: RequestAuthContext | None = Depends(get_optional_user),
):
    if payload.website_hp.strip():
        return EnquiryResponse(id="ignored", status="received", message="Thank you for your feedback.")

    data = payload.model_dump(exclude={"website_hp"})
    created = await repository.create_feedback(data, user_id=ctx.user.user_id if ctx else None)
    plain, html = render_email_template(
        title="New Client Feedback Submitted",
        intro="A visitor submitted feedback via /feedback/.",
        rows=[
            ("Name", payload.full_name),
            ("Business", payload.business or "—"),
            ("Website", payload.website or "—"),
            ("Service", payload.service),
            ("Rating", payload.rating),
            ("Publish Permission", payload.publish_ok),
            ("Email", str(payload.email)),
            ("Feedback", payload.feedback),
        ],
    )
    mail_result = await smtp_service.send_email(
        to_email=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Feedback] {payload.service} — {payload.rating}",
        plain_text=plain,
        html_body=html,
        template_name="client_feedback",
    )
    await repository.log_email(
        recipient=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Feedback] {payload.service}",
        template_name="client_feedback",
        result=mail_result,
    )
    background.add_task(crm_sync.sync_feedback, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. Your feedback has been submitted to Text Tech Ai innovations.",
    )
