from datetime import datetime
from pydantic import BaseModel
from app.models.diagnosis import DiagnosisStatus


class DiagnosisResponse(BaseModel):
    id: int
    user_id: int
    image_url: str
    original_filename: str
    status: DiagnosisStatus
    top1_disease: str | None
    top1_confidence: float | None
    top2_disease: str | None
    top2_confidence: float | None
    top3_disease: str | None
    top3_confidence: float | None
    inference_time_ms: int | None
    model_version: str | None
    ab_group: str | None
    is_unknown: bool = False
    fusion_model_used: bool = False
    environmental_context: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DiagnosisListResponse(BaseModel):
    items: list[DiagnosisResponse]
    total: int
    page: int
    page_size: int


class DiagnosisFeedback(BaseModel):
    is_correct: bool
    correct_disease: str | None = None
