from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.report import ReportGenerateRequest, ReportResponse, ReportListResponse
from app.services import report_service

router = APIRouter()


@router.post("/generate", response_model=ReportResponse, status_code=201)
async def generate_report(
    data: ReportGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await report_service.generate_report(db, data.diagnosis_id, current_user)


@router.get("/", response_model=ReportListResponse)
async def list_reports(
    page: int = 1,
    page_size: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = await report_service.list_reports(db, current_user, page, page_size)
    return ReportListResponse(items=items, total=total)


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(report_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await report_service.get_report(db, report_id, current_user)


@router.get("/{report_id}/download")
async def download_report(report_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = await report_service.get_report(db, report_id, current_user)
    if report.pdf_url:
        return {"download_url": report.pdf_url}
    return {"message": "PDF not yet generated", "content": report.content_json}
