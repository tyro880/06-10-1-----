from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sensor import SensorDevice, SensorReading
from app.models.anomaly import AnomalyAlert, AnomalySeverity
from app.models.user import User
from app.model_service.mock_inference import AnomalyDetector
from app.core.exceptions import NotFoundException

detector = AnomalyDetector(window_size=24, z_threshold=2.5)


async def create_device(db: AsyncSession, user: User, data: dict) -> SensorDevice:
    device = SensorDevice(user_id=user.id, **data)
    db.add(device)
    await db.flush()
    await db.refresh(device)
    return device


async def get_user_devices(db: AsyncSession, user: User) -> list[SensorDevice]:
    result = await db.execute(select(SensorDevice).where(SensorDevice.user_id == user.id))
    return list(result.scalars().all())


async def create_readings(db: AsyncSession, readings_data: list[dict]) -> list[SensorReading]:
    readings = []
    for data in readings_data:
        reading = SensorReading(**data)
        db.add(reading)
        readings.append(reading)
    await db.flush()
    for r in readings:
        await db.refresh(r)
    return readings


async def get_readings(
    db: AsyncSession, device_id: int, start: datetime | None = None, end: datetime | None = None, limit: int = 100
) -> tuple[list[SensorReading], int]:
    query = select(SensorReading).where(SensorReading.device_id == device_id)
    count_query = select(func.count()).select_from(SensorReading).where(SensorReading.device_id == device_id)
    if start:
        query = query.where(SensorReading.timestamp >= start)
        count_query = count_query.where(SensorReading.timestamp >= start)
    if end:
        query = query.where(SensorReading.timestamp <= end)
        count_query = count_query.where(SensorReading.timestamp <= end)
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    result = await db.execute(query.order_by(SensorReading.timestamp.desc()).limit(limit))
    return list(result.scalars().all()), total


async def get_latest_readings(db: AsyncSession, user: User) -> list[SensorReading]:
    devices = await get_user_devices(db, user)
    latest = []
    for device in devices:
        result = await db.execute(
            select(SensorReading)
            .where(SensorReading.device_id == device.id)
            .order_by(SensorReading.timestamp.desc())
            .limit(1)
        )
        reading = result.scalar_one_or_none()
        if reading:
            latest.append(reading)
    return latest


async def run_anomaly_detection(db: AsyncSession, device_id: int) -> list[AnomalyAlert]:
    result = await db.execute(
        select(SensorReading)
        .where(SensorReading.device_id == device_id)
        .order_by(SensorReading.timestamp.desc())
        .limit(48)
    )
    readings = list(result.scalars().all())
    if not readings:
        return []
    readings_dicts = [
        {
            "temperature": r.temperature,
            "humidity": r.humidity,
            "soil_moisture": r.soil_moisture,
            "light_intensity": r.light_intensity,
            "wind_speed": r.wind_speed,
            "rainfall": r.rainfall,
        }
        for r in reversed(readings)
    ]
    anomalies_raw = detector.detect(readings_dicts)
    alerts = []
    for a in anomalies_raw:
        severity_map = {
            "critical": AnomalySeverity.CRITICAL,
            "high": AnomalySeverity.HIGH,
            "medium": AnomalySeverity.MEDIUM,
            "low": AnomalySeverity.LOW,
        }
        alert = AnomalyAlert(
            device_id=device_id,
            reading_id=readings[0].id,
            anomaly_type=f"{a['field']}_anomaly",
            severity=severity_map.get(a["severity"], AnomalySeverity.MEDIUM),
            description=f"{a['field']} value {a['value']} deviates {a['z_score']}σ from mean {a['mean']}",
        )
        db.add(alert)
        alerts.append(alert)
    await db.flush()
    return alerts
