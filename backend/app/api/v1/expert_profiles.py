from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.expert_profile import ExpertProfileResponse, ExpertProfileUpdate, ConsultationRating
from app.services import expert_matching_service

router = APIRouter()


@router.get("/profiles/me", response_model=ExpertProfileResponse)
async def get_my_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expert_matching_service.get_or_create_profile(db, current_user)


@router.put("/profiles/me", response_model=ExpertProfileResponse)
async def update_my_profile(
    data: ExpertProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expert_matching_service.update_profile(db, current_user, data.model_dump(exclude_unset=True))


@router.post("/consultations/{consultation_id}/rate")
async def rate_consultation(
    consultation_id: int,
    data: ConsultationRating,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await expert_matching_service.rate_consultation(db, consultation_id, data.rating, data.feedback)
    return {"message": "Rating submitted"}
