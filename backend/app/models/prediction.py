from datetime import datetime, date

from sqlalchemy import String, Integer, Float, DateTime, Date, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RiskPrediction(Base):
    __tablename__ = "risk_predictions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    region: Mapped[str] = mapped_column(String(100), index=True)
    disease_id: Mapped[int | None] = mapped_column(ForeignKey("diseases.id"))
    predicted_risk_level: Mapped[float] = mapped_column(Float)
    prediction_date: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    target_date: Mapped[date] = mapped_column(Date, index=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    model_version: Mapped[str | None] = mapped_column(String(50))
    environmental_factors: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
