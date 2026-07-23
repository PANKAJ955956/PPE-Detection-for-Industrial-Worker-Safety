import os
import json
from datetime import datetime
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from backend.app.models.report import Report
from backend.app.repositories.report_repository import ReportRepository
from backend.app.repositories.violation_repository import ViolationRepository
from backend.app.repositories.detection_repository import DetectionRepository

class ReportService:
    """
    Analyzes historical data and compiles PDF summaries of compliance metrics
    and safety incidents over daily, weekly, or monthly periods.
    """
    def __init__(self, db: Session):
        self.db = db
        self.report_repo = ReportRepository(db)
        self.violation_repo = ViolationRepository(db)
        self.detection_repo = DetectionRepository(db)

    def generate_compliance_report(self, start_date: datetime, end_date: datetime, report_type: str) -> Report:
        """
        Gathers safety logs, runs compliance score calculations, draws a ReportLab PDF,
        saves the asset, and registers a database row.
        """
        # Fetch violations and detections within range
        violations = self.violation_repo.get_by_date_range(start_date, end_date)
        
        # Simple count estimation from detections logs
        total_detections_count = self.db.query(Detection).filter(
            Detection.timestamp >= start_date,
            Detection.timestamp <= end_date
        ).count()

        total_violations_count = len(violations)
        
        # Calculate average compliance score from violations
        if violations:
            avg_score = sum(v.compliance_score for v in violations) / len(violations)
        else:
            avg_score = 100.0

        # Build PDF asset
        reports_dir = "data/reports"
        os.makedirs(reports_dir, exist_ok=True)
        filename = f"report_{report_type.lower()}_{int(datetime.utcnow().timestamp())}.pdf"
        file_path = os.path.join(reports_dir, filename)
        relative_path = f"static/reports/{filename}"

        self._render_pdf(
            output_path=file_path,
            report_type=report_type,
            start_date=start_date,
            end_date=end_date,
            total_detections=total_detections_count,
            total_violations=total_violations_count,
            avg_score=avg_score,
            violations=violations
        )

        title = f"{report_type} Safety Compliance Report ({start_date.strftime('%Y-%m-%d')} - {end_date.strftime('%Y-%m-%d')})"
        
        report_record = Report(
            title=title,
            report_type=report_type,
            start_date=start_date,
            end_date=end_date,
            total_detections=total_detections_count,
            total_violations=total_violations_count,
            avg_compliance_score=round(avg_score, 1),
            filepath=relative_path,
            created_at=datetime.utcnow()
        )

        return self.report_repo.create(report_record)

    def get_statistics(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """
        Queries and returns raw safety metrics for dashboards.
        """
        violations = self.violation_repo.get_by_date_range(start_date, end_date)
        
        total_workers = self.db.query(Detection.worker_id).filter(
            Detection.timestamp >= start_date,
            Detection.timestamp <= end_date
        ).distinct().count()

        critical_count = sum(1 for v in violations if v.severity == "CRITICAL")
        warning_count = sum(1 for v in violations if v.severity == "WARNING")
        violation_count = sum(1 for v in violations if v.severity == "VIOLATION")

        # Compute hourly trend of violations
        hourly_trend = {}
        for v in violations:
            hour_str = v.timestamp.strftime("%Y-%m-%d %H:00")
            hourly_trend[hour_str] = hourly_trend.get(hour_str, 0) + 1

        # Compute top unsafe zones/cameras
        camera_counts = {}
        for v in violations:
            camera_counts[v.camera_id] = camera_counts.get(v.camera_id, 0) + 1

        sorted_cameras = sorted(camera_counts.items(), key=lambda x: x[1], reverse=True)
        top_unsafe_cameras = [{"camera_id": k, "count": v} for k, v in sorted_cameras[:5]]

        # Compute PPE compliance usage ratios
        missing_ppe_counts = {}
        for v in violations:
            try:
                items = json.loads(v.missing_ppe)
                for item in items:
                    missing_ppe_counts[item] = missing_ppe_counts.get(item, 0) + 1
            except Exception:
                pass

        return {
            "total_workers": total_workers,
            "total_violations": len(violations),
            "severity_distribution": {
                "warning": warning_count,
                "violation": violation_count,
                "critical": critical_count
            },
            "avg_compliance_score": round(sum(v.compliance_score for v in violations) / len(violations), 1) if violations else 100.0,
            "top_unsafe_cameras": top_unsafe_cameras,
            "missing_ppe_distribution": missing_ppe_counts,
            "hourly_trend": [{"hour": k, "violations_count": v} for k, v in sorted(hourly_trend.items())]
        }

    def _render_pdf(
        self,
        output_path: str,
        report_type: str,
        start_date: datetime,
        end_date: datetime,
        total_detections: int,
        total_violations: int,
        avg_score: float,
        violations: List[Any]
    ) -> None:
        """
        Draws the ReportLab simple document flow elements.
        """
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Document Header
        title_style = ParagraphStyle(
            name="ReportTitle",
            parent=styles["Heading1"],
            fontSize=24,
            leading=28,
            textColor=colors.HexColor("#1A365D"),
            spaceAfter=12
        )
        story.append(Paragraph(f"PPE Safety Compliance Report", title_style))
        story.append(Paragraph(f"Report Type: {report_type} | Interval: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}", styles["Normal"]))
        story.append(Spacer(1, 15))

        # Metrics Card Table
        card_data = [
            ["Avg Compliance Score", "Total Incidents", "Monitored Events"],
            [f"{avg_score:.1f}%", f"{total_violations}", f"{total_detections}"]
        ]
        t_summary = Table(card_data, colWidths=[200, 150, 150])
        t_summary.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2B6CB0")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F7FAFC")),
            ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#E2E8F0")),
            ("FONTSIZE", (0, 1), (-1, 1), 18),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
            ("TOPPADDING", (0, 1), (-1, 1), 12),
        ]))
        story.append(t_summary)
        story.append(Spacer(1, 20))

        # Incident History Header
        story.append(Paragraph("Safety Violations Log Summary", styles["Heading2"]))
        story.append(Spacer(1, 10))

        # Build Violation Log Table
        table_rows = [["ID", "Timestamp", "Camera", "Worker", "Severity", "Missing PPE"]]
        for v in violations[:30]:  # Limit to top 30 in PDF
            missing_items = json.loads(v.missing_ppe)
            table_rows.append([
                str(v.id),
                v.timestamp.strftime("%Y-%m-%d %H:%M"),
                v.camera_id,
                v.worker_id,
                v.severity,
                ", ".join(missing_items) if missing_items else "none"
            ])
            
        t_violations = Table(table_rows, colWidths=[30, 95, 85, 75, 65, 150])
        t_violations.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A5568")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")])
        ]))
        
        story.append(t_violations)
        
        if len(violations) > 30:
            story.append(Spacer(1, 10))
            story.append(Paragraph(f"...and {len(violations) - 30} other compliance incidents logged.", styles["Italic"]))

        doc.build(story)
