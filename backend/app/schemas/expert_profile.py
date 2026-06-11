from datetime import datetime
from pydantic import BaseModel


class ExpertProfileResponse(BaseModel):
    id: int
    user_id: int
    specialization_tags: list
    regions_served: list
    max_concurrent: int
    avg_response_minutes: float
    avg_resolution_minutes: float
    total_consultations: int
    satisfaction_score: float
    is_available: bool
    last_active_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ExpertProfileUpdate(BaseModel):
    specialization_tags: list | None = None
    regions_served: list | None = None
    max_concurrent: int | None = None
    is_available: bool | None = None


class ConsultationRating(BaseModel):
    rating: int
    feedback: str | None = None
