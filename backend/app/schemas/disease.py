from datetime import datetime
from pydantic import BaseModel, Field


class DiseaseCreate(BaseModel):
    name: str = Field(max_length=200)
    disease_code: str = Field(max_length=20)
    category: str = Field(max_length=100)
    symptoms: str
    affected_crops: str
    prevention: str
    treatment: str
    images: dict | None = None
    severity_level: int = Field(ge=1, le=5, default=1)
    spread_vector: str | None = None
    optimal_temp_min: float | None = None
    optimal_temp_max: float | None = None
    optimal_humidity_min: float | None = None
    optimal_humidity_max: float | None = None
    incubation_days: int | None = None


class DiseaseResponse(BaseModel):
    id: int
    name: str
    disease_code: str
    category: str
    symptoms: str
    affected_crops: str
    prevention: str
    treatment: str
    images: dict | None
    severity_level: int
    spread_vector: str | None
    optimal_temp_min: float | None
    optimal_temp_max: float | None
    optimal_humidity_min: float | None
    optimal_humidity_max: float | None
    incubation_days: int | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DiseaseListResponse(BaseModel):
    items: list[DiseaseResponse]
    total: int
    page: int
    page_size: int
