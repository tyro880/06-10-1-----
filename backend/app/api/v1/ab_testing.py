from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.ab_test import ABTestStatus
from app.services import ab_test_service

router = APIRouter()


@router.post("/", status_code=201)
async def create_test(
    name: str,
    model_a_version: str,
    model_b_version: str,
    description: str | None = None,
    traffic_split: float = 0.5,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN, UserRole.EXPERT)),
):
    data = {
        "name": name,
        "description": description,
        "model_a_version": model_a_version,
        "model_b_version": model_b_version,
        "traffic_split": traffic_split,
    }
    test = await ab_test_service.create_test(db, data)
    return test


@router.get("/")
async def list_tests(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await ab_test_service.list_tests(db)


@router.get("/{test_id}/results")
async def get_results(test_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await ab_test_service.get_test_results(db, test_id)


@router.put("/{test_id}/status")
async def update_status(
    test_id: int,
    status: ABTestStatus,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN, UserRole.EXPERT)),
):
    return await ab_test_service.update_test_status(db, test_id, status)
