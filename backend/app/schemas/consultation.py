from datetime import datetime
from pydantic import BaseModel, Field
from app.models.consultation import ConsultationStatus, MessageType


class ConsultationCreate(BaseModel):
    expert_id: int | None = None
    topic: str = Field(max_length=200)
    diagnosis_id: int | None = None
    scheduled_at: datetime | None = None


class ConsultationResponse(BaseModel):
    id: int
    farmer_id: int
    expert_id: int | None
    status: ConsultationStatus
    topic: str
    diagnosis_id: int | None
    auto_assigned: bool = False
    assignment_score: float | None = None
    disease_category: str | None = None
    priority: int = 0
    scheduled_at: datetime | None
    started_at: datetime | None
    ended_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConsultationStatusUpdate(BaseModel):
    status: ConsultationStatus


class MessageResponse(BaseModel):
    id: int
    consultation_id: int
    sender_id: int
    content: str
    message_type: MessageType
    created_at: datetime

    model_config = {"from_attributes": True}


class ConsultationListResponse(BaseModel):
    items: list[ConsultationResponse]
    total: int
