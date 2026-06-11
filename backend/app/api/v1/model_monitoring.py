from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.model_monitoring import MetricsSnapshotResponse, DriftAlertResponse, RetrainingJobResponse
from app.services import drift_monitoring_service

router = APIRouter()


@router.get("/metrics", response_model=list[MetricsSnapshotResponse])
async def get_metrics(
    model_name: str = "crop_classifier",
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await drift_monitoring_service.get_metrics_history(db, model_name, days)


@router.post("/compute-snapshot", response_model=MetricsSnapshotResponse)
async def trigger_snapshot(
    model_name: str = "crop_classifier",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await drift_monitoring_service.compute_daily_snapshot(db, model_name)


@router.get("/drift-alerts", response_model=list[DriftAlertResponse])
async def get_drift_alerts(
    resolved: bool | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await drift_monitoring_service.get_drift_alerts(db, resolved)


@router.post("/drift-alerts/detect", response_model=list[DriftAlertResponse])
async def trigger_drift_detection(
    model_name: str = "crop_classifier",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    alerts = await drift_monitoring_service.detect_drift(db, model_name)
    if alerts and await drift_monitoring_service.should_trigger_retrain(db, alerts):
        await drift_monitoring_service.create_retraining_job(db, model_name, "drift_triggered", alerts[0].id)
    return alerts


@router.post("/drift-alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    from app.models.model_monitoring import DriftAlert
    from sqlalchemy import select
    result = await db.execute(select(DriftAlert).where(DriftAlert.id == alert_id))
    alert = result.scalar_one_or_none()
    if alert:
        alert.is_resolved = True
        await db.flush()
    return {"message": "Alert resolved"}


@router.get("/retraining-jobs", response_model=list[RetrainingJobResponse])
async def get_retraining_jobs(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await drift_monitoring_service.get_retraining_jobs(db)


@router.post("/retraining-jobs/trigger", response_model=RetrainingJobResponse)
async def trigger_retrain(
    model_name: str = "crop_classifier",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await drift_monitoring_service.create_retraining_job(db, model_name, "manual")
