from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ExpertProfile(Base):
    __tablename__ = "expert_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    specialization_tags: Mapped[list] = mapped_column(JSON, default=[])
    regions_served: Mapped[list] = mapped_column(JSON, default=[])
    max_concurrent: Mapped[int] = mapped_column(Integer, default=5)
    avg_response_minutes: Mapped[float] = mapped_column(Float, default=0.0)
    avg_resolution_minutes: Mapped[float] = mapped_column(Float, default=0.0)
    total_consultations: Mapped[int] = mapped_column(Integer, default=0)
    satisfaction_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_available: Mapped[bool] = mapped_column(default=True)
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ConsultationMetrics(Base):
    __tablename__ = "consultation_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    consultation_id: Mapped[int] = mapped_column(ForeignKey("consultations.id"), unique=True, index=True)
    response_time_minutes: Mapped[float | None] = mapped_column(Float)
    resolution_time_minutes: Mapped[float | None] = mapped_column(Float)
    farmer_rating: Mapped[int | None] = mapped_column(Integer)
    farmer_feedback: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
