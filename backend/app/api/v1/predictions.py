from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services import prediction_service

router = APIRouter()


@router.get("/")
async def get_predictions(
    region: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    predictions = await prediction_service.get_predictions(db, region, start_date, end_date)
    return {"items": predictions, "total": len(predictions)}


@router.get("/current")
async def get_current_risks(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await prediction_service.get_current_risk_levels(db)


@router.post("/trigger")
async def trigger_prediction(
    regions: list[str] | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    predictions = await prediction_service.trigger_prediction(db, regions)
    return {"message": f"Generated {len(predictions)} predictions", "count": len(predictions)}
