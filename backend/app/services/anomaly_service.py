from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.anomaly import AnomalyAlert
from app.core.exceptions import NotFoundException


async def get_alerts(
    db: AsyncSession, device_id: int | None = None, acknowledged: bool | None = None, page: int = 1, page_size: int = 20
) -> tuple[list[AnomalyAlert], int]:
    query = select(AnomalyAlert)
    count_query = select(func.count()).select_from(AnomalyAlert)
    if device_id:
        query = query.where(AnomalyAlert.device_id == device_id)
        count_query = count_query.where(AnomalyAlert.device_id == device_id)
    if acknowledged is not None:
        query = query.where(AnomalyAlert.is_acknowledged == acknowledged)
        count_query = count_query.where(AnomalyAlert.is_acknowledged == acknowledged)
    total = (await db.execute(count_query)).scalar()
    result = await db.execute(
        query.order_by(AnomalyAlert.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), total


async def acknowledge_alert(db: AsyncSession, alert_id: int) -> AnomalyAlert:
    result = await db.execute(select(AnomalyAlert).where(AnomalyAlert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise NotFoundException("Alert not found")
    alert.is_acknowledged = True
    await db.flush()
    await db.refresh(alert)
    return alert


async def get_statistics(db: AsyncSession) -> dict:
    total = (await db.execute(select(func.count()).select_from(AnomalyAlert))).scalar()
    unacknowledged = (await db.execute(
        select(func.count()).select_from(AnomalyAlert).where(AnomalyAlert.is_acknowledged == False)
    )).scalar()
    return {"total_alerts": total, "unacknowledged": unacknowledged, "acknowledged": total - unacknowledged}
