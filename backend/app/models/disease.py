from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Disease(Base):
    __tablename__ = "diseases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    disease_code: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(100), index=True)
    symptoms: Mapped[str] = mapped_column(Text)
    affected_crops: Mapped[str] = mapped_column(Text)
    prevention: Mapped[str] = mapped_column(Text)
    treatment: Mapped[str] = mapped_column(Text)
    images: Mapped[dict | None] = mapped_column(JSON, default=None)
    severity_level: Mapped[int] = mapped_column(Integer, default=1)
    spread_vector: Mapped[str | None] = mapped_column(String(100))
    optimal_temp_min: Mapped[float | None] = mapped_column(Float)
    optimal_temp_max: Mapped[float | None] = mapped_column(Float)
    optimal_humidity_min: Mapped[float | None] = mapped_column(Float)
    optimal_humidity_max: Mapped[float | None] = mapped_column(Float)
    incubation_days: Mapped[int | None] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
