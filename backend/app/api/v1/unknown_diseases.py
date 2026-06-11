from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.unknown_disease import (
    UnknownDiseaseSubmit,
    UnknownDiseaseResponse,
    UnknownDiseaseReview,
    UnknownDiseaseListResponse,
)
from app.services import unknown_disease_service

router = APIRouter()


@router.post("/submit", response_model=UnknownDiseaseResponse, status_code=201)
async def submit_unknown_disease(
    data: UnknownDiseaseSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await unknown_disease_service.submit_unknown(
        db, current_user, data.diagnosis_id, data.model_dump(exclude={"diagnosis_id"})
    )


@router.get("/", response_model=UnknownDiseaseListResponse)
async def list_unknown_submissions(
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await unknown_disease_service.list_unknown_submissions(db, status, page, page_size)
    return UnknownDiseaseListResponse(items=items, total=total)


@router.put("/{submission_id}/review", response_model=UnknownDiseaseResponse)
async def review_submission(
    submission_id: int,
    data: UnknownDiseaseReview,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await unknown_disease_service.review_submission(
        db, submission_id, current_user, data.status, data.expert_notes
    )
