from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.report_schemas import ReportRequest, ReportOut
from backend.app.services.report_service import ReportService
from backend.app.api.auth import get_current_user
from backend.app.schemas.auth_schemas import UserOut

router = APIRouter()

@router.get("", response_model=List[ReportOut])
def list_reports(
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Lists historical generated PDF/Excel reports.
    """
    report_service = ReportService(db)
    return report_service.report_repo.get_all()

@router.post("/generate", response_model=ReportOut)
def generate_report(
    req: ReportRequest,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Generates a new compliance report PDF summarizing safety incidents between start and end dates.
    """
    report_service = ReportService(db)
    try:
        report = report_service.generate_compliance_report(
            start_date=req.start_date,
            end_date=req.end_date,
            report_type=req.report_type
        )
        return report
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report rendering failure: {e}"
        )
