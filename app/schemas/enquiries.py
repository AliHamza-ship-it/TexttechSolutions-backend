from pydantic import BaseModel, EmailStr, Field


class ContactEnquiryRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    business: str = Field(default="", max_length=160)
    service: str = Field(..., min_length=2, max_length=120)
    message: str = Field(..., min_length=5, max_length=4000)
    phone: str = Field(..., min_length=5, max_length=40)
    email: EmailStr | str = Field(default="")
    source_page: str = Field(default="/contact/", max_length=120)
    website_hp: str = Field(default="", max_length=100)  # Honeypot field


class ProjectEnquiryRequest(BaseModel):
    enquiry_type: str = Field(..., min_length=2, max_length=120)
    services: list[str] = Field(default_factory=list)
    order_ref: str = Field(default="", max_length=160)
    project_details: str = Field(..., min_length=10, max_length=6000)
    budget: str = Field(default="", max_length=120)
    timeline: str = Field(default="", max_length=120)
    files_link: str = Field(default="", max_length=500)
    full_name: str = Field(..., min_length=2, max_length=120)
    business: str = Field(default="", max_length=160)
    phone: str = Field(..., min_length=5, max_length=40)
    email: EmailStr | str = Field(default="")
    city: str = Field(default="", max_length=120)
    contact_pref: str = Field(default="WhatsApp", max_length=40)
    consent_accepted: bool = Field(default=True)
    website_hp: str = Field(default="", max_length=100)


class ProductWaitlistRequest(BaseModel):
    product_slug: str = Field(..., min_length=2, max_length=60)
    full_name: str = Field(..., min_length=2, max_length=120)
    business: str = Field(default="", max_length=160)
    email: EmailStr
    phone: str = Field(default="", max_length=40)
    lead_tracking: str = Field(default="", max_length=160)
    team_size: str = Field(default="", max_length=60)
    use_case: str = Field(default="", max_length=160)
    notes: str = Field(default="", max_length=2000)
    website_hp: str = Field(default="", max_length=100)


class FeedbackSubmissionRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    business: str = Field(default="", max_length=160)
    website: str = Field(default="", max_length=300)
    service: str = Field(..., min_length=2, max_length=120)
    rating: str = Field(..., min_length=1, max_length=60)
    feedback: str = Field(..., min_length=10, max_length=4000)
    publish_ok: str = Field(..., min_length=2, max_length=160)
    email: EmailStr
    website_hp: str = Field(default="", max_length=100)


class EnquiryResponse(BaseModel):
    id: str
    status: str = "received"
    message: str
