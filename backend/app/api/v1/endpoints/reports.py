"""
Report Generation API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser, AnalystUser
from app.services.report_generator import (
    report_generator, ReportType, ReportFormat, ReportStatus
)

router = APIRouter()


class GenerateReportRequest(BaseModel):
    report_type: str
    format: str = "pdf"
    title: str
    parameters: Optional[Dict[str, Any]] = None


@router.get("/templates")
async def get_report_templates(current_user: ActiveUser):
    """Get available report templates"""
    return report_generator.get_available_templates()


@router.post("/generate")
async def generate_report(
    request: GenerateReportRequest,
    current_user: AnalystUser
):
    """Generate a new report"""
    try:
        report_type = ReportType(request.report_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid report type: {request.report_type}")

    try:
        report_format = ReportFormat(request.format)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid format: {request.format}")

    report = await report_generator.generate_report(
        report_type=report_type,
        format=report_format,
        title=request.title,
        created_by=current_user.id,
        parameters=request.parameters
    )

    return report.to_dict()


@router.get("/")
async def get_reports(
    current_user: ActiveUser,
    report_type: Optional[str] = None,
    limit: int = 50
):
    """Get generated reports"""
    rt = ReportType(report_type) if report_type else None

    reports = await report_generator.get_reports(
        user_id=current_user.id,
        report_type=rt,
        limit=limit
    )

    return [r.to_dict() for r in reports]


@router.get("/{report_id}")
async def get_report(report_id: str, current_user: ActiveUser):
    """Get report details"""
    report = await report_generator.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return report.to_dict()


@router.get("/{report_id}/download")
async def download_report(report_id: str, current_user: ActiveUser):
    """Download a generated report"""
    report = await report_generator.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if report.status != ReportStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Report is not ready for download")

    file_data = await report_generator.get_report_file(report_id)
    if not file_data:
        raise HTTPException(status_code=404, detail="Report file not found")

    content, format_type, title = file_data

    content_types = {
        "pdf": "application/pdf",
        "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "json": "application/json",
        "html": "text/html"
    }

    content_type = content_types.get(format_type, "application/octet-stream")
    filename = f"{title.replace(' ', '_')}.{format_type}"

    return Response(
        content=content,
        media_type=content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


@router.delete("/{report_id}")
async def delete_report(report_id: str, current_user: ActiveUser):
    """Delete a report"""
    report = await report_generator.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await report_generator.delete_report(report_id)
    return {"success": success}


@router.get("/{report_id}/status")
async def get_report_status(report_id: str, current_user: ActiveUser):
    """Get report generation status"""
    report = await report_generator.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": report.id,
        "status": report.status.value,
        "progress": report.progress,
        "error_message": report.error_message
    }
