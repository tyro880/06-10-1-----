from datetime import datetime
from pydantic import BaseModel


class SpreadSimulationRun(BaseModel):
    disease_id: int
    source_region: str
    days: int = 14
    wind_factor: float = 1.0
    humidity_factor: float = 1.0


class SpreadSimulationResponse(BaseModel):
    id: int
    disease_id: int
    source_region: str
    simulation_params: dict
    result_timeline: dict
    prevention_recommendations: dict | list
    created_at: datetime
    created_by: int

    model_config = {"from_attributes": True}


class SpreadSimulationListResponse(BaseModel):
    items: list[SpreadSimulationResponse]
    total: int
