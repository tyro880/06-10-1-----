from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.diagnosis import Diagnosis
from app.models.sensor import SensorDevice, DeviceStatus
from app.models.anomaly import AnomalyAlert
from app.models.prediction import RiskPrediction
from app.models.consultation import Consultation
from app.schemas.dashboard import OverviewStats, RegionalRisk, DiagnosisTrend, SensorStatusSummary

router = APIRouter()


@router.get("/overview", response_model=OverviewStats)
async def get_overview(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar()
    total_diagnoses = (await db.execute(select(func.count()).select_from(Diagnosis))).scalar()
    total_devices = (await db.execute(select(func.count()).select_from(SensorDevice))).scalar()
    active_alerts = (await db.execute(
        select(func.count()).select_from(AnomalyAlert).where(AnomalyAlert.is_acknowledged == False)
    )).scalar()
    today = date.today()
    high_risk = (await db.execute(
        select(func.count(func.distinct(RiskPrediction.region)))
        .where(RiskPrediction.target_date >= today, RiskPrediction.predicted_risk_level > 0.7)
    )).scalar()
    consult_today = (await db.execute(
        select(func.count()).select_from(Consultation)
        .where(func.cast(Consultation.created_at, func.date) == today) if hasattr(func, 'date') else select(func.count()).select_from(Consultation)
    )).scalar()
    return OverviewStats(
        total_users=total_users or 0,
        total_diagnoses=total_diagnoses or 0,
        total_devices=total_devices or 0,
        active_alerts=active_alerts or 0,
        high_risk_regions=high_risk or 0,
        consultations_today=consult_today or 0,
    )


@router.get("/regional-risks", response_model=list[RegionalRisk])
async def get_regional_risks(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    today = date.today()
    result = await db.execute(
        select(RiskPrediction)
        .where(RiskPrediction.target_date >= today, RiskPrediction.target_date <= today + timedelta(days=7))
    )
    predictions = result.scalars().all()
    regions = {}
    for p in predictions:
        if p.region not in regions or p.predicted_risk_level > regions[p.region]["risk_level"]:
            regions[p.region] = {"region": p.region, "risk_level": p.predicted_risk_level, "dominant_disease": None, "device_count": 0}
    for region_name in regions:
        count = (await db.execute(
            select(func.count()).select_from(SensorDevice).where(SensorDevice.region == region_name)
        )).scalar()
        regions[region_name]["device_count"] = count or 0
    return list(regions.values())


@router.get("/diagnosis-trends", response_model=list[DiagnosisTrend])
async def get_diagnosis_trends(days: int = 30, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    trends = []
    today = date.today()
    for i in range(days):
        d = today - timedelta(days=i)
        trends.append(DiagnosisTrend(date=str(d), count=0, top_disease=None))
    return trends


@router.get("/sensor-status", response_model=SensorStatusSummary)
async def get_sensor_status(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    total = (await db.execute(select(func.count()).select_from(SensorDevice))).scalar() or 0
    online = (await db.execute(
        select(func.count()).select_from(SensorDevice).where(SensorDevice.status == DeviceStatus.ONLINE)
    )).scalar() or 0
    offline = (await db.execute(
        select(func.count()).select_from(SensorDevice).where(SensorDevice.status == DeviceStatus.OFFLINE)
    )).scalar() or 0
    maintenance = (await db.execute(
        select(func.count()).select_from(SensorDevice).where(SensorDevice.status == DeviceStatus.MAINTENANCE)
    )).scalar() or 0
    return SensorStatusSummary(total_devices=total, online=online, offline=offline, maintenance=maintenance)
