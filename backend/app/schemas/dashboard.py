from pydantic import BaseModel


class OverviewStats(BaseModel):
    total_users: int
    total_diagnoses: int
    total_devices: int
    active_alerts: int
    high_risk_regions: int
    consultations_today: int


class RegionalRisk(BaseModel):
    region: str
    risk_level: float
    dominant_disease: str | None
    device_count: int


class DiagnosisTrend(BaseModel):
    date: str
    count: int
    top_disease: str | None


class SensorStatusSummary(BaseModel):
    total_devices: int
    online: int
    offline: int
    maintenance: int
