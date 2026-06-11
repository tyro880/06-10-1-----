from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.disease import DiseaseCreate, DiseaseResponse, DiseaseListResponse
from app.services import disease_service

router = APIRouter()


@router.get("/", response_model=DiseaseListResponse)
async def list_diseases(
    category: str | None = None,
    page: int = 1,
    page_size: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await disease_service.list_diseases(db, category, page, page_size)
    return DiseaseListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/search", response_model=DiseaseListResponse)
async def search_diseases(
    keyword: str,
    page: int = 1,
    page_size: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = await disease_service.search_diseases(db, keyword, page, page_size)
    return DiseaseListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{disease_id}", response_model=DiseaseResponse)
async def get_disease(disease_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await disease_service.get_disease(db, disease_id)


@router.post("/", response_model=DiseaseResponse, status_code=201)
async def create_disease(
    data: DiseaseCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await disease_service.create_disease(db, data.model_dump())
