from pydantic import BaseModel, Field


class GenieChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    history: list[dict[str, str]] = Field(default_factory=list)


class GenieChatResponse(BaseModel):
    reply_html: str
    chips: list[str] = []
    show_whatsapp: bool = False
    source: str = "verified-kb"
