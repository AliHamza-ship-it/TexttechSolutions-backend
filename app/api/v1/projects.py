from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.deps import RequestAuthContext, get_optional_user
from app.database.repositories import repository
from app.schemas.enquiries import (
    EnquiryResponse,
    ProductWaitlistRequest,
    ProjectEnquiryRequest,
)
from app.services import crm_sync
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
    for delivery in await smtp_service.send_project_notification(data):
        await repository.log_email(**delivery)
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
    for delivery in await smtp_service.send_waitlist_notification(data):
        await repository.log_email(**delivery)
    background.add_task(crm_sync.sync_waitlist, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. Your early-access request has been recorded.",
    )
