from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.diagnosis import DiagnosisResponse, DiagnosisListResponse, DiagnosisFeedback
from app.services import diagnosis_service
from app.config import get_settings
from app.core.exceptions import BadRequestException

router = APIRouter()
settings = get_settings()


@router.post("/upload", response_model=DiagnosisResponse, status_code=201)
async def upload_and_diagnose(
    file: UploadFile = File(...),
    device_id: int | None = Query(None, description="Sensor device ID for multimodal fusion"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise BadRequestException("File must be an image")
    content = await file.read()
    if len(content) > settings.max_image_size:
        raise BadRequestException(f"Image size exceeds {settings.max_image_size // 1024 // 1024}MB limit")
    diagnosis = await diagnosis_service.create_diagnosis(db, current_user, content, file.filename, device_id)
    return diagnosis


@router.get("/history", response_model=DiagnosisListResponse)
async def get_history(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = await diagnosis_service.get_diagnosis_history(db, current_user, page, page_size)
    return DiagnosisListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{diagnosis_id}", response_model=DiagnosisResponse)
async def get_diagnosis(
    diagnosis_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await diagnosis_service.get_diagnosis(db, diagnosis_id, current_user)


@router.post("/{diagnosis_id}/feedback", response_model=DiagnosisResponse)
async def submit_feedback(
    diagnosis_id: int,
    data: DiagnosisFeedback,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await diagnosis_service.submit_feedback(db, diagnosis_id, current_user, data.is_correct, data.correct_disease)
