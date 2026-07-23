from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

from backend.app.database.database import get_db
from backend.app.schemas.report_schemas import StatisticsOut
from backend.app.services.report_service import ReportService
from backend.app.api.auth import get_current_user
from backend.app.schemas.auth_schemas import UserOut

router = APIRouter()

@router.get("", response_model=StatisticsOut)
def get_dashboard_statistics(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Returns safety stats summaries (violation counts, top unsafe areas, hourly charts) for dashboard cards.
    Defaults to analyzing the last 24 hours of data.
    """
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=1)
        
    report_service = ReportService(db)
    stats = report_service.get_statistics(start_date=start_date, end_date=end_date)
    return StatisticsOut(**stats)
