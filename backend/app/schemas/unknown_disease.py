from datetime import datetime
from pydantic import BaseModel


class UnknownDiseaseSubmit(BaseModel):
    diagnosis_id: int
    proposed_name: str | None = None
    description: str | None = None


class UnknownDiseaseResponse(BaseModel):
    id: int
    diagnosis_id: int
    submitted_by: int
    proposed_name: str | None
    description: str | None
    expert_notes: str | None
    status: str
    reviewed_by: int | None
    created_at: datetime
    reviewed_at: datetime | None

    model_config = {"from_attributes": True}


class UnknownDiseaseReview(BaseModel):
    status: str
    expert_notes: str | None = None


class UnknownDiseaseListResponse(BaseModel):
    items: list[UnknownDiseaseResponse]
    total: int
