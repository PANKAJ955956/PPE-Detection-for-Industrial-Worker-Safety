from typing import List
from sqlalchemy.orm import Session
from backend.app.models.report import Report
from backend.app.repositories.base_repository import BaseRepository

class ReportRepository(BaseRepository[Report]):
    def __init__(self, db: Session):
        super().__init__(Report, db)

    def get_reports_by_type(self, report_type: str) -> List[Report]:
        """
        Retrieves generated PDF/Excel reports by report frequency.
        """
        return self.db.query(Report).filter(Report.report_type == report_type).all()
