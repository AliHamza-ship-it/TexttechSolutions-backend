from fastapi import APIRouter

from app.schemas.genie import GenieChatRequest, GenieChatResponse
from app.services.genie_service import answer_genie_question

router = APIRouter(prefix="/genie", tags=["Text Tech Genie"])


@router.post("/chat", response_model=GenieChatResponse)
async def chat_with_genie(payload: GenieChatRequest):
    result = await answer_genie_question(payload.message)
    return GenieChatResponse(**result)
