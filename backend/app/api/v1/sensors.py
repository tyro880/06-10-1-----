from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.sensor import DeviceCreate, DeviceResponse, ReadingBatchCreate, ReadingResponse, ReadingListResponse
from app.services import sensor_service

router = APIRouter()


@router.post("/devices", response_model=DeviceResponse, status_code=201)
async def create_device(
    data: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await sensor_service.create_device(db, current_user, data.model_dump())


@router.get("/devices", response_model=list[DeviceResponse])
async def list_devices(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await sensor_service.get_user_devices(db, current_user)


@router.post("/readings", response_model=list[ReadingResponse], status_code=201)
async def submit_readings(
    data: ReadingBatchCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    readings_data = [r.model_dump() for r in data.readings]
    return await sensor_service.create_readings(db, readings_data)


@router.get("/readings", response_model=ReadingListResponse)
async def get_readings(
    device_id: int,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = Query(default=100, le=1000),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await sensor_service.get_readings(db, device_id, start, end, limit)
    return ReadingListResponse(items=items, total=total)


@router.get("/readings/latest", response_model=list[ReadingResponse])
async def get_latest(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await sensor_service.get_latest_readings(db, current_user)
