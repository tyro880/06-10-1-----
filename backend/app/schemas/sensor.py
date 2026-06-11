from datetime import datetime
from pydantic import BaseModel, Field
from app.models.sensor import DeviceStatus


class DeviceCreate(BaseModel):
    device_name: str = Field(max_length=100)
    device_type: str = Field(max_length=50)
    location_lat: float | None = None
    location_lng: float | None = None
    region: str | None = None


class DeviceResponse(BaseModel):
    id: int
    user_id: int
    device_name: str
    device_type: str
    location_lat: float | None
    location_lng: float | None
    region: str | None
    status: DeviceStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class ReadingCreate(BaseModel):
    device_id: int
    temperature: float | None = None
    humidity: float | None = None
    soil_moisture: float | None = None
    light_intensity: float | None = None
    wind_speed: float | None = None
    rainfall: float | None = None
    timestamp: datetime | None = None


class ReadingBatchCreate(BaseModel):
    readings: list[ReadingCreate]


class ReadingResponse(BaseModel):
    id: int
    device_id: int
    temperature: float | None
    humidity: float | None
    soil_moisture: float | None
    light_intensity: float | None
    wind_speed: float | None
    rainfall: float | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class ReadingListResponse(BaseModel):
    items: list[ReadingResponse]
    total: int
