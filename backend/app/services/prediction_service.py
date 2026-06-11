from datetime import date, timedelta, datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.prediction import RiskPrediction
from app.models.sensor import SensorReading, SensorDevice
from app.models.diagnosis import Diagnosis
from app.model_service.mock_inference import RiskPredictor

predictor = RiskPredictor()


async def get_predictions(
    db: AsyncSession, region: str | None = None, start_date: date | None = None, end_date: date | None = None
) -> list[RiskPrediction]:
    query = select(RiskPrediction)
    if region:
        query = query.where(RiskPrediction.region == region)
    if start_date:
        query = query.where(RiskPrediction.target_date >= start_date)
    if end_date:
        query = query.where(RiskPrediction.target_date <= end_date)
    result = await db.execute(query.order_by(RiskPrediction.target_date.desc()).limit(100))
    return list(result.scalars().all())


async def get_current_risk_levels(db: AsyncSession) -> list[dict]:
    today = date.today()
    result = await db.execute(
        select(RiskPrediction)
        .where(RiskPrediction.target_date >= today, RiskPrediction.target_date <= today + timedelta(days=7))
        .order_by(RiskPrediction.target_date)
    )
    predictions = list(result.scalars().all())
    region_risks = {}
    for p in predictions:
        if p.region not in region_risks or p.predicted_risk_level > region_risks[p.region]["risk_level"]:
            region_risks[p.region] = {
                "region": p.region,
                "risk_level": p.predicted_risk_level,
                "target_date": str(p.target_date),
                "confidence": p.confidence,
            }
    return list(region_risks.values())


async def _aggregate_sensor_data_for_region(db: AsyncSession, region: str, days: int = 30) -> list[dict]:
    """
    Read actual sensor data from the past N days for a region,
    aggregate by day: avg temperature, humidity, soil_moisture, total rainfall.
    """
    cutoff = datetime.utcnow() - timedelta(days=days)

    devices_result = await db.execute(
        select(SensorDevice.id).where(SensorDevice.region == region)
    )
    device_ids = [row[0] for row in devices_result.all()]
    if not device_ids:
        return []

    readings_result = await db.execute(
        select(
            func.date_trunc('day', SensorReading.timestamp).label("day"),
            func.avg(SensorReading.temperature).label("avg_temp"),
            func.avg(SensorReading.humidity).label("avg_humid"),
            func.avg(SensorReading.soil_moisture).label("avg_soil"),
            func.sum(SensorReading.rainfall).label("total_rain"),
        )
        .where(
            SensorReading.device_id.in_(device_ids),
            SensorReading.timestamp >= cutoff,
        )
        .group_by(func.date_trunc('day', SensorReading.timestamp))
        .order_by(func.date_trunc('day', SensorReading.timestamp))
    )

    daily_data = []
    for row in readings_result.all():
        daily_data.append({
            "date": str(row.day.date()) if row.day else None,
            "temperature": float(row.avg_temp) if row.avg_temp else 25.0,
            "humidity": float(row.avg_humid) if row.avg_humid else 60.0,
            "soil_moisture": float(row.avg_soil) if row.avg_soil else 50.0,
            "rainfall": float(row.total_rain) if row.total_rain else 0.0,
        })

    return daily_data


async def _get_historical_diseases_for_region(db: AsyncSession, region: str) -> list[str]:
    """Get diseases previously diagnosed in this region."""
    from app.models.user import User
    result = await db.execute(
        select(Diagnosis.top1_disease)
        .join(User, Diagnosis.user_id == User.id)
        .where(User.region == region, Diagnosis.top1_disease.isnot(None))
        .distinct()
    )
    return [row[0] for row in result.all()]


async def trigger_prediction(db: AsyncSession, regions: list[str] | None = None) -> list[RiskPrediction]:
    if not regions:
        result = await db.execute(
            select(SensorDevice.region).distinct().where(SensorDevice.region.isnot(None))
        )
        regions = [r[0] for r in result.all()]

    if not regions:
        return []

    predictions = []
    today = date.today()

    for region in regions:
        sensor_history = await _aggregate_sensor_data_for_region(db, region, days=30)
        historical_diseases = await _get_historical_diseases_for_region(db, region)

        if not sensor_history:
            sensor_history = [{"temperature": 25.0, "humidity": 60.0, "soil_moisture": 50.0, "rainfall": 0.0}]

        pred_result = predictor.predict_risk(region, sensor_history, historical_diseases)

        for day_offset in range(7, 15):
            target = today + timedelta(days=day_offset)
            decay = 1.0 - (day_offset - 7) * 0.03
            adjusted_risk = round(pred_result["risk_level"] * decay, 3)
            adjusted_conf = round(pred_result["confidence"] * decay, 3)

            prediction = RiskPrediction(
                region=region,
                predicted_risk_level=adjusted_risk,
                prediction_date=today,
                target_date=target,
                confidence=adjusted_conf,
                model_version="risk_v2.0",
                environmental_factors=pred_result["contributing_factors"],
            )
            db.add(prediction)
            predictions.append(prediction)

    await db.flush()
    return predictions
