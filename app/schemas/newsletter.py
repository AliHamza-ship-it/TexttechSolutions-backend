from pydantic import BaseModel, EmailStr, Field


class NewsletterSubscribeRequest(BaseModel):
    email: EmailStr
    first_name: str = Field(default="", max_length=100)


class NewsletterStatusResponse(BaseModel):
    email: str
    status: str
    message: str
