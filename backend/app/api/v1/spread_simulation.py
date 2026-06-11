from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.spread_simulation import SpreadSimulationRun, SpreadSimulationResponse, SpreadSimulationListResponse
from app.services import spread_simulation_service

router = APIRouter()


@router.post("/run", response_model=SpreadSimulationResponse, status_code=201)
async def run_simulation(
    data: SpreadSimulationRun,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await spread_simulation_service.run_simulation(
        db, data.disease_id, data.source_region, current_user.id, data.days,
        params={"wind_factor": data.wind_factor, "humidity_factor": data.humidity_factor},
    )


@router.get("/{simulation_id}", response_model=SpreadSimulationResponse)
async def get_simulation(
    simulation_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await spread_simulation_service.get_simulation(db, simulation_id)


@router.get("/", response_model=SpreadSimulationListResponse)
async def list_simulations(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await spread_simulation_service.list_simulations(db, page, page_size)
    return SpreadSimulationListResponse(items=items, total=total)
