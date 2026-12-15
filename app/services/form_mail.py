"""Run a form's emails after the visitor already got their answer, and write every delivery to the email log.

Sending happens in the background on purpose: if the mail server is slow or unreachable, the contact / project /
newsletter forms still answer instantly instead of hanging for the SMTP timeout.
"""
import logging
from collections.abc import Awaitable, Callable

from app.database.repositories import repository

logger = logging.getLogger(__name__)


async def send_and_log(sender: Callable[..., Awaitable[list[dict]]], *args, **kwargs) -> None:
    try:
        for delivery in await sender(*args, **kwargs):
            await repository.log_email(**delivery)
    except Exception:  # never let a mail problem surface as a server error
        logger.exception("Form email delivery crashed")
