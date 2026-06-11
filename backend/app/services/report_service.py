import json
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import DiagnosisReport
from app.models.diagnosis import Diagnosis
from app.models.user import User
from app.core.exceptions import NotFoundException


async def generate_report(db: AsyncSession, diagnosis_id: int, user: User) -> DiagnosisReport:
    result = await db.execute(select(Diagnosis).where(Diagnosis.id == diagnosis_id, Diagnosis.user_id == user.id))
    diagnosis = result.scalar_one_or_none()
    if not diagnosis:
        raise NotFoundException("Diagnosis not found")

    content = {
        "report_title": "农作物病虫害诊断报告",
        "generated_at": datetime.now().isoformat(),
        "patient_info": {"user_id": user.id, "username": user.username, "region": user.region},
        "diagnosis_result": {
            "image": diagnosis.image_url,
            "primary_diagnosis": diagnosis.top1_disease,
            "confidence": diagnosis.top1_confidence,
            "differential_diagnoses": [
                {"disease": diagnosis.top2_disease, "confidence": diagnosis.top2_confidence},
                {"disease": diagnosis.top3_disease, "confidence": diagnosis.top3_confidence},
            ],
        },
        "recommendations": {
            "immediate_actions": ["隔离受感染植株", "减少灌溉频率", "加强通风"],
            "treatment": ["使用推荐农药进行喷施", "增施磷钾肥提高抗病性"],
            "prevention": ["选用抗病品种", "合理密植", "及时清除病残体"],
            "monitoring": "建议7天后复查, 观察病情发展趋势",
        },
        "model_info": {"version": diagnosis.model_version, "inference_time_ms": diagnosis.inference_time_ms},
    }

    report = DiagnosisReport(diagnosis_id=diagnosis_id, user_id=user.id, content_json=content)
    db.add(report)
    await db.flush()
    await db.refresh(report)
    return report


async def get_report(db: AsyncSession, report_id: int, user: User) -> DiagnosisReport:
    result = await db.execute(select(DiagnosisReport).where(DiagnosisReport.id == report_id, DiagnosisReport.user_id == user.id))
    report = result.scalar_one_or_none()
    if not report:
        raise NotFoundException("Report not found")
    return report


async def list_reports(db: AsyncSession, user: User, page: int = 1, page_size: int = 20) -> tuple[list[DiagnosisReport], int]:
    count_result = await db.execute(
        select(func.count()).select_from(DiagnosisReport).where(DiagnosisReport.user_id == user.id)
    )
    total = count_result.scalar()
    result = await db.execute(
        select(DiagnosisReport)
        .where(DiagnosisReport.user_id == user.id)
        .order_by(DiagnosisReport.generated_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.scalars().all()), total
