from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services import anomaly_service, sensor_service

router = APIRouter()


@router.get("/")
async def list_alerts(
    device_id: int | None = None,
    acknowledged: bool | None = None,
    page: int = 1,
    page_size: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await anomaly_service.get_alerts(db, device_id, acknowledged, page, page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.put("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    alert = await anomaly_service.acknowledge_alert(db, alert_id)
    return {"id": alert.id, "is_acknowledged": alert.is_acknowledged}


@router.get("/statistics")
async def get_statistics(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await anomaly_service.get_statistics(db)


@router.post("/detect/{device_id}")
async def trigger_detection(device_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    alerts = await sensor_service.run_anomaly_detection(db, device_id)
    return {"new_alerts": len(alerts), "alerts": [{"id": a.id, "type": a.anomaly_type, "severity": a.severity} for a in alerts]}
