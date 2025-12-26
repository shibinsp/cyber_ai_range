"""
Report model for generated reports
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey, JSON

from app.db.session import Base


class ReportType(str, PyEnum):
    EXECUTIVE_SUMMARY = "executive_summary"
    VULNERABILITY_REPORT = "vulnerability_report"
    THREAT_REPORT = "threat_report"
    COMPLIANCE_REPORT = "compliance_report"
    TRAINING_REPORT = "training_report"
    SIMULATION_REPORT = "simulation_report"
    CUSTOM = "custom"


class ReportStatus(str, PyEnum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class ReportFormat(str, PyEnum):
    PDF = "pdf"
    EXCEL = "excel"
    JSON = "json"
    HTML = "html"
    CSV = "csv"


class Report(Base):
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Report type and format
    report_type = Column(Enum(ReportType), nullable=False)
    format = Column(Enum(ReportFormat), default=ReportFormat.PDF)

    # Configuration
    configuration = Column(JSON, nullable=True)  # Filters, date range, etc.
    template_id = Column(String(36), nullable=True)

    # Status
    status = Column(Enum(ReportStatus), default=ReportStatus.PENDING)
    progress_percentage = Column(String(10), default="0")
    error_message = Column(Text, nullable=True)

    # Output
    file_path = Column(String(500), nullable=True)
    file_size_bytes = Column(String(20), nullable=True)

    # AI Generated insights
    ai_summary = Column(Text, nullable=True)
    ai_insights = Column(JSON, nullable=True)

    # Ownership
    generated_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Scheduling
    is_scheduled = Column(String(10), default="false")
    schedule_cron = Column(String(100), nullable=True)
    next_run_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Report {self.name}>"
