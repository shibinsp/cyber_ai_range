"""
Report Generator Service
Generates PDF and Excel reports for security assessments
"""
import asyncio
import uuid
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, BinaryIO
from enum import Enum
from dataclasses import dataclass, field
from io import BytesIO
import os


class ReportType(str, Enum):
    EXECUTIVE_SUMMARY = "executive_summary"
    VULNERABILITY_ASSESSMENT = "vulnerability_assessment"
    PENETRATION_TEST = "penetration_test"
    COMPLIANCE_AUDIT = "compliance_audit"
    INCIDENT_RESPONSE = "incident_response"
    TRAINING_PROGRESS = "training_progress"
    SIMULATION_RESULTS = "simulation_results"
    THREAT_INTELLIGENCE = "threat_intelligence"


class ReportFormat(str, Enum):
    PDF = "pdf"
    EXCEL = "excel"
    JSON = "json"
    HTML = "html"


class ReportStatus(str, Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ReportRequest:
    """Represents a report generation request"""
    id: str
    report_type: ReportType
    format: ReportFormat
    title: str
    created_by: str
    status: ReportStatus = ReportStatus.PENDING
    progress: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    file_path: Optional[str] = None
    file_size: int = 0
    parameters: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'report_type': self.report_type.value,
            'format': self.format.value,
            'title': self.title,
            'created_by': self.created_by,
            'status': self.status.value,
            'progress': self.progress,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'parameters': self.parameters,
            'error_message': self.error_message
        }


class ReportGenerator:
    """Generates various security reports"""

    REPORT_TEMPLATES = {
        ReportType.EXECUTIVE_SUMMARY: {
            "title": "Executive Security Summary",
            "sections": [
                "Overall Security Posture",
                "Key Findings",
                "Risk Assessment",
                "Recommendations",
                "Metrics Dashboard"
            ]
        },
        ReportType.VULNERABILITY_ASSESSMENT: {
            "title": "Vulnerability Assessment Report",
            "sections": [
                "Executive Summary",
                "Scope and Methodology",
                "Vulnerability Summary",
                "Detailed Findings",
                "Risk Ratings",
                "Remediation Recommendations",
                "Appendices"
            ]
        },
        ReportType.PENETRATION_TEST: {
            "title": "Penetration Test Report",
            "sections": [
                "Executive Summary",
                "Scope and Objectives",
                "Methodology",
                "Attack Narrative",
                "Findings and Vulnerabilities",
                "Risk Assessment",
                "Remediation Roadmap",
                "Technical Appendix"
            ]
        },
        ReportType.COMPLIANCE_AUDIT: {
            "title": "Compliance Audit Report",
            "sections": [
                "Audit Overview",
                "Scope and Standards",
                "Compliance Status",
                "Gaps and Deficiencies",
                "Remediation Plan",
                "Evidence Documentation"
            ]
        },
        ReportType.TRAINING_PROGRESS: {
            "title": "Training Progress Report",
            "sections": [
                "Training Overview",
                "Completion Statistics",
                "Performance Metrics",
                "Skill Assessment",
                "Recommendations"
            ]
        },
        ReportType.SIMULATION_RESULTS: {
            "title": "Attack Simulation Results",
            "sections": [
                "Simulation Overview",
                "Attack Timeline",
                "Detection Analysis",
                "Defense Effectiveness",
                "Lessons Learned",
                "Improvement Recommendations"
            ]
        }
    }

    def __init__(self):
        self._reports: Dict[str, ReportRequest] = {}
        self._active_tasks: Dict[str, asyncio.Task] = {}
        self._report_dir = "reports"
        os.makedirs(self._report_dir, exist_ok=True)

    async def generate_report(
        self,
        report_type: ReportType,
        format: ReportFormat,
        title: str,
        created_by: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> ReportRequest:
        """Start generating a report"""
        report_id = str(uuid.uuid4())

        request = ReportRequest(
            id=report_id,
            report_type=report_type,
            format=format,
            title=title,
            created_by=created_by,
            parameters=parameters or {}
        )

        self._reports[report_id] = request

        # Start generation in background
        task = asyncio.create_task(self._generate(request))
        self._active_tasks[report_id] = task

        return request

    async def _generate(self, request: ReportRequest):
        """Generate the report content"""
        try:
            request.status = ReportStatus.GENERATING

            template = self.REPORT_TEMPLATES.get(request.report_type, {})
            sections = template.get("sections", [])

            # Simulate report generation progress
            for i, section in enumerate(sections):
                request.progress = int(((i + 1) / len(sections)) * 100)
                await asyncio.sleep(0.5)  # Simulate processing time

            # Generate content based on format
            if request.format == ReportFormat.PDF:
                content = self._generate_pdf_content(request, template)
            elif request.format == ReportFormat.EXCEL:
                content = self._generate_excel_content(request, template)
            elif request.format == ReportFormat.JSON:
                content = self._generate_json_content(request, template)
            else:
                content = self._generate_html_content(request, template)

            # Save report
            ext = request.format.value
            filename = f"{request.id}.{ext}"
            filepath = os.path.join(self._report_dir, filename)

            # Write content
            if isinstance(content, bytes):
                with open(filepath, 'wb') as f:
                    f.write(content)
            else:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)

            request.file_path = filepath
            request.file_size = os.path.getsize(filepath)
            request.status = ReportStatus.COMPLETED
            request.completed_at = datetime.utcnow()
            request.progress = 100

        except Exception as e:
            request.status = ReportStatus.FAILED
            request.error_message = str(e)
        finally:
            if request.id in self._active_tasks:
                del self._active_tasks[request.id]

    def _generate_pdf_content(
        self,
        request: ReportRequest,
        template: Dict[str, Any]
    ) -> bytes:
        """Generate PDF report content"""
        # Since reportlab might not be installed, generate a simple text-based PDF simulation
        content = self._generate_report_text(request, template)
        return content.encode('utf-8')

    def _generate_excel_content(
        self,
        request: ReportRequest,
        template: Dict[str, Any]
    ) -> bytes:
        """Generate Excel report content"""
        # Generate CSV as a simpler alternative to Excel
        lines = []
        lines.append(f"Report: {request.title}")
        lines.append(f"Type: {request.report_type.value}")
        lines.append(f"Generated: {datetime.utcnow().isoformat()}")
        lines.append("")

        if request.report_type == ReportType.VULNERABILITY_ASSESSMENT:
            lines.append("CVE ID,Title,Severity,CVSS,Status,Asset")
            # Sample data
            vulns = [
                ("CVE-2023-25690", "Apache HTTP Request Smuggling", "Critical", "9.8", "Open", "web-server-01"),
                ("CVE-2023-38408", "OpenSSH PKCS#11 RCE", "Critical", "9.8", "Open", "app-server-02"),
                ("CVE-2022-41741", "NGINX Memory Corruption", "High", "7.8", "In Progress", "web-server-02"),
                ("CVE-2023-22028", "MySQL DoS", "Medium", "4.9", "Resolved", "db-server-01"),
            ]
            for vuln in vulns:
                lines.append(",".join(vuln))

        elif request.report_type == ReportType.TRAINING_PROGRESS:
            lines.append("User,Training Path,Progress %,Score,Completed")
            users = [
                ("john.doe", "Web Security", "100", "95", "Yes"),
                ("jane.smith", "Network Security", "75", "88", "No"),
                ("bob.wilson", "Incident Response", "50", "72", "No"),
            ]
            for user in users:
                lines.append(",".join(user))

        return "\n".join(lines).encode('utf-8')

    def _generate_json_content(
        self,
        request: ReportRequest,
        template: Dict[str, Any]
    ) -> str:
        """Generate JSON report content"""
        report_data = {
            "report": {
                "id": request.id,
                "title": request.title,
                "type": request.report_type.value,
                "generated_at": datetime.utcnow().isoformat(),
                "generated_by": request.created_by
            },
            "executive_summary": self._generate_executive_summary(request),
            "findings": self._generate_findings(request),
            "recommendations": self._generate_recommendations(request),
            "metrics": self._generate_metrics(request)
        }
        return json.dumps(report_data, indent=2)

    def _generate_html_content(
        self,
        request: ReportRequest,
        template: Dict[str, Any]
    ) -> str:
        """Generate HTML report content"""
        sections_html = ""
        for section in template.get("sections", []):
            sections_html += f"""
            <section>
                <h2>{section}</h2>
                <p>Content for {section} section...</p>
            </section>
            """

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{request.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }}
        h1 {{ color: #00d4ff; border-bottom: 2px solid #00d4ff; padding-bottom: 10px; }}
        h2 {{ color: #7b2cbf; }}
        section {{ margin: 20px 0; padding: 20px; background: #16213e; border-radius: 8px; }}
        .meta {{ color: #888; font-size: 0.9em; }}
        .critical {{ color: #ff4444; }}
        .high {{ color: #ff8800; }}
        .medium {{ color: #ffcc00; }}
        .low {{ color: #00cc66; }}
    </style>
</head>
<body>
    <h1>{request.title}</h1>
    <p class="meta">
        Report Type: {request.report_type.value}<br>
        Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC<br>
        Generated By: {request.created_by}
    </p>

    {sections_html}

    <section>
        <h2>Summary Statistics</h2>
        <ul>
            <li><span class="critical">Critical Issues: 3</span></li>
            <li><span class="high">High Issues: 7</span></li>
            <li><span class="medium">Medium Issues: 12</span></li>
            <li><span class="low">Low Issues: 25</span></li>
        </ul>
    </section>

    <footer>
        <p class="meta">Generated by CyberAI-Range Security Platform</p>
    </footer>
</body>
</html>
        """
        return html

    def _generate_report_text(
        self,
        request: ReportRequest,
        template: Dict[str, Any]
    ) -> str:
        """Generate plain text report content"""
        lines = [
            "=" * 60,
            f"  {request.title}",
            "=" * 60,
            "",
            f"Report Type: {request.report_type.value}",
            f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC",
            f"Generated By: {request.created_by}",
            "",
            "-" * 60,
        ]

        for section in template.get("sections", []):
            lines.append("")
            lines.append(f"## {section}")
            lines.append("-" * 40)
            lines.append(f"Content for {section}...")
            lines.append("")

        # Add sample content based on report type
        if request.report_type == ReportType.VULNERABILITY_ASSESSMENT:
            lines.extend([
                "",
                "## Vulnerability Summary",
                "-" * 40,
                "Critical: 3 vulnerabilities",
                "High: 7 vulnerabilities",
                "Medium: 12 vulnerabilities",
                "Low: 25 vulnerabilities",
                "",
                "## Top Critical Findings",
                "-" * 40,
                "1. CVE-2023-25690 - Apache HTTP Request Smuggling (CVSS: 9.8)",
                "2. CVE-2023-38408 - OpenSSH PKCS#11 RCE (CVSS: 9.8)",
                "3. CVE-2021-44228 - Log4Shell (CVSS: 10.0)",
            ])

        lines.extend([
            "",
            "=" * 60,
            "  End of Report",
            "  Generated by CyberAI-Range Security Platform",
            "=" * 60,
        ])

        return "\n".join(lines)

    def _generate_executive_summary(self, request: ReportRequest) -> Dict[str, Any]:
        """Generate executive summary content"""
        return {
            "overall_risk": "Medium",
            "security_score": 72,
            "key_findings": [
                "3 critical vulnerabilities require immediate attention",
                "Network segmentation needs improvement",
                "Patch management process shows gaps"
            ],
            "improvement_trend": "+5% from last assessment"
        }

    def _generate_findings(self, request: ReportRequest) -> List[Dict[str, Any]]:
        """Generate findings content"""
        return [
            {
                "id": "FIND-001",
                "title": "Critical SQL Injection Vulnerability",
                "severity": "critical",
                "cvss": 9.8,
                "affected_asset": "web-application-01",
                "description": "SQL injection vulnerability in login form",
                "recommendation": "Implement parameterized queries"
            },
            {
                "id": "FIND-002",
                "title": "Outdated Apache Server",
                "severity": "high",
                "cvss": 7.5,
                "affected_asset": "web-server-01",
                "description": "Apache 2.4.41 has known vulnerabilities",
                "recommendation": "Upgrade to Apache 2.4.56 or later"
            }
        ]

    def _generate_recommendations(self, request: ReportRequest) -> List[Dict[str, Any]]:
        """Generate recommendations content"""
        return [
            {
                "priority": "critical",
                "title": "Patch Critical Vulnerabilities",
                "description": "Apply security patches for CVE-2023-25690 and CVE-2023-38408",
                "effort": "Low",
                "impact": "High"
            },
            {
                "priority": "high",
                "title": "Implement Web Application Firewall",
                "description": "Deploy WAF to protect against common web attacks",
                "effort": "Medium",
                "impact": "High"
            }
        ]

    def _generate_metrics(self, request: ReportRequest) -> Dict[str, Any]:
        """Generate metrics content"""
        return {
            "vulnerabilities": {
                "total": 47,
                "critical": 3,
                "high": 7,
                "medium": 12,
                "low": 25
            },
            "assets": {
                "total": 150,
                "scanned": 145,
                "vulnerable": 35
            },
            "remediation": {
                "mttr_days": 14,
                "patched_last_30_days": 28
            }
        }

    async def get_report(self, report_id: str) -> Optional[ReportRequest]:
        """Get report by ID"""
        return self._reports.get(report_id)

    async def get_reports(
        self,
        user_id: Optional[str] = None,
        report_type: Optional[ReportType] = None,
        limit: int = 50
    ) -> List[ReportRequest]:
        """Get reports with optional filtering"""
        reports = list(self._reports.values())

        if user_id:
            reports = [r for r in reports if r.created_by == user_id]
        if report_type:
            reports = [r for r in reports if r.report_type == report_type]

        return sorted(reports, key=lambda r: r.created_at, reverse=True)[:limit]

    async def get_report_file(self, report_id: str) -> Optional[tuple]:
        """Get report file content and metadata"""
        report = self._reports.get(report_id)
        if not report or not report.file_path or not os.path.exists(report.file_path):
            return None

        with open(report.file_path, 'rb') as f:
            content = f.read()

        return (content, report.format.value, report.title)

    async def delete_report(self, report_id: str) -> bool:
        """Delete a report"""
        report = self._reports.get(report_id)
        if not report:
            return False

        # Delete file if exists
        if report.file_path and os.path.exists(report.file_path):
            os.remove(report.file_path)

        del self._reports[report_id]
        return True

    def get_available_templates(self) -> List[Dict[str, Any]]:
        """Get available report templates"""
        return [
            {
                "type": report_type.value,
                "title": template["title"],
                "sections": template["sections"],
                "formats": [f.value for f in ReportFormat]
            }
            for report_type, template in self.REPORT_TEMPLATES.items()
        ]


# Global instance
report_generator = ReportGenerator()
