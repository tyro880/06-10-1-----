from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RegionAdjacency(Base):
    __tablename__ = "region_adjacencies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    region_a: Mapped[str] = mapped_column(String(100), index=True)
    region_b: Mapped[str] = mapped_column(String(100), index=True)
    distance_km: Mapped[float] = mapped_column(Float)
    connectivity_weight: Mapped[float] = mapped_column(Float, default=1.0)


class SpreadSimulation(Base):
    __tablename__ = "spread_simulations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), index=True)
    source_region: Mapped[str] = mapped_column(String(100))
    simulation_params: Mapped[dict] = mapped_column(JSON)
    result_timeline: Mapped[dict] = mapped_column(JSON)
    prevention_recommendations: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
