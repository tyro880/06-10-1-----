from datetime import datetime
from pydantic import BaseModel


class ReportGenerateRequest(BaseModel):
    diagnosis_id: int


class ReportResponse(BaseModel):
    id: int
    diagnosis_id: int
    user_id: int
    content_json: dict
    pdf_url: str | None
    generated_at: datetime

    model_config = {"from_attributes": True}


class ReportListResponse(BaseModel):
    items: list[ReportResponse]
    total: int
