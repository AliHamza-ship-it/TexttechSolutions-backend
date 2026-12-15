from fastapi import APIRouter, BackgroundTasks, status

from app.database.repositories import repository
from app.schemas.newsletter import NewsletterStatusResponse, NewsletterSubscribeRequest
from app.services import crm_sync, form_mail
from app.services.smtp_service import smtp_service

router = APIRouter(prefix="/newsletter", tags=["Newsletter"])


@router.post("/subscribe", response_model=NewsletterStatusResponse, status_code=status.HTTP_201_CREATED)
async def subscribe_newsletter(payload: NewsletterSubscribeRequest, background: BackgroundTasks):
    rec, already_confirmed = await repository.subscribe_newsletter(
        email=str(payload.email),
        first_name=payload.first_name.strip(),
    )
    if already_confirmed:
        return NewsletterStatusResponse(
            email=rec["email"],
            status="confirmed",
            message="You are already subscribed to Text Tech Ai innovations updates.",
        )

    background.add_task(
        form_mail.send_and_log,
        smtp_service.send_newsletter_confirmation,
        email=rec["email"],
        confirm_token=str(rec.get("confirmation_token", "")),
        unsub_token=str(rec.get("unsubscribe_token", "")),
    )
    return NewsletterStatusResponse(
        email=rec["email"],
        status="pending",
        message="Please check your email inbox to confirm your newsletter subscription.",
    )


@router.get("/confirm", response_model=NewsletterStatusResponse)
async def confirm_newsletter(token: str, background: BackgroundTasks):
    rec = await repository.confirm_newsletter(token)
    background.add_task(form_mail.send_and_log, smtp_service.send_newsletter_confirmed_notice, rec["email"])
    background.add_task(crm_sync.sync_newsletter, rec["email"])
    return NewsletterStatusResponse(
        email=rec["email"],
        status="confirmed",
        message="Subscription confirmed. Thank you for subscribing to Text Tech Ai innovations.",
    )


@router.get("/unsubscribe", response_model=NewsletterStatusResponse)
async def unsubscribe_newsletter(token: str):
    rec = await repository.unsubscribe_newsletter(token)
    return NewsletterStatusResponse(
        email=rec["email"],
        status="unsubscribed",
        message="You have been unsubscribed from future newsletter updates.",
    )
