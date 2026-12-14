from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.deps import RequestAuthContext, get_optional_user
from app.core.config import get_settings
from app.database.repositories import repository
from app.schemas.enquiries import (
    EnquiryResponse,
    ProductWaitlistRequest,
    ProjectEnquiryRequest,
)
from app.services import crm_sync
from app.services.email_templates import render_email_template
from app.services.smtp_service import smtp_service

router = APIRouter(prefix="/projects", tags=["Projects & Waitlists"])


@router.post("", response_model=EnquiryResponse, status_code=status.HTTP_201_CREATED)
async def submit_project_enquiry(
    payload: ProjectEnquiryRequest,
    background: BackgroundTasks,
    ctx: RequestAuthContext | None = Depends(get_optional_user),
):
    if payload.website_hp.strip():
        return EnquiryResponse(id="ignored", status="received", message="Project request received.")

    data = payload.model_dump(exclude={"website_hp"})
    created = await repository.create_project_enquiry(data, user_id=ctx.user.user_id if ctx else None)
    mail_result = await smtp_service.send_project_notification(data)
    await repository.log_email(
        recipient=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Project] {payload.full_name}",
        template_name="project_notification",
        result=mail_result,
    )
    background.add_task(crm_sync.sync_project, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. We have received your project request and will send scope options soon.",
    )


@router.post("/waitlist", response_model=EnquiryResponse, status_code=status.HTTP_201_CREATED)
async def submit_product_waitlist(
    payload: ProductWaitlistRequest,
    background: BackgroundTasks,
    ctx: RequestAuthContext | None = Depends(get_optional_user),
):
    if payload.website_hp.strip():
        return EnquiryResponse(id="ignored", status="received", message="Request received.")

    data = payload.model_dump(exclude={"website_hp"})
    created = await repository.create_waitlist_request(data, user_id=ctx.user.user_id if ctx else None)
    plain, html = render_email_template(
        title=f"New Product Access Request: {payload.product_slug}",
        intro="A visitor requested access or updates for a Text Tech Ai innovations product.",
        rows=[
            ("Product", payload.product_slug),
            ("Name", payload.full_name),
            ("Business", payload.business or "—"),
            ("Email", str(payload.email)),
            ("Phone / WhatsApp", payload.phone or "—"),
            ("Use Case / Tracking", payload.use_case or payload.lead_tracking or "—"),
            ("Notes", payload.notes or "—"),
        ],
    )
    mail_result = await smtp_service.send_email(
        to_email=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Product] {payload.product_slug} — {payload.full_name}",
        plain_text=plain,
        html_body=html,
        template_name="product_waitlist",
    )
    await repository.log_email(
        recipient=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Product] {payload.product_slug}",
        template_name="product_waitlist",
        result=mail_result,
    )
    background.add_task(crm_sync.sync_waitlist, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. Your early-access request has been recorded.",
    )
