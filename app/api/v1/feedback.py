from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.deps import RequestAuthContext, get_optional_user
from app.database.repositories import repository
from app.schemas.enquiries import EnquiryResponse, FeedbackSubmissionRequest
from app.services import crm_sync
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
    for delivery in await smtp_service.send_feedback_notification(data):
        await repository.log_email(**delivery)
    background.add_task(crm_sync.sync_feedback, created, data)
    return EnquiryResponse(
        id=str(created.get("id", "")),
        status="received",
        message="Thank you. Your feedback has been submitted to Text Tech Ai innovations.",
    )
