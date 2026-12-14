from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.deps import RequestAuthContext, get_optional_user
from app.core.config import get_settings
from app.database.repositories import repository
from app.schemas.enquiries import ContactEnquiryRequest, EnquiryResponse
from app.services import crm_sync
from app.services.smtp_service import smtp_service

router = APIRouter(prefix="/contact", tags=["Contact"])


@router.post("", response_model=EnquiryResponse, status_code=status.HTTP_201_CREATED)
async def submit_contact_enquiry(
    payload: ContactEnquiryRequest,
    background: BackgroundTasks,
    ctx: RequestAuthContext | None = Depends(get_optional_user),
):
    if payload.website_hp.strip():
        # Silent honeypot rejection to deter spam bots
        return EnquiryResponse(id="ignored", status="received", message="Thank you. Your message has been received.")

    data = payload.model_dump(exclude={"website_hp"})
    created = await repository.create_contact_enquiry(data, user_id=ctx.user.user_id if ctx else None)
    mail_result = await smtp_service.send_contact_notification(data)
    await repository.log_email(
        recipient=get_settings().ADMIN_NOTIFICATION_EMAIL,
        subject=f"[Text Tech Contact] {payload.service}",
        template_name="contact_notification",
        result=mail_result,
    )
    background.add_task(crm_sync.sync_contact, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. Your message has been received and our team will respond shortly.",
    )
