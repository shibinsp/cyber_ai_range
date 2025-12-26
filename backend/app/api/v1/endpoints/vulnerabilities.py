"""
Vulnerability Management API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser, AnalystUser
from app.services.vulnerability_scanner import (
    vulnerability_scanner, VulnSeverity, VulnStatus, ScanStatus
)

router = APIRouter()


class VulnScanRequest(BaseModel):
    target: str
    scan_type: str = "full"
    options: Optional[Dict[str, Any]] = None


class UpdateVulnStatusRequest(BaseModel):
    status: str
    notes: Optional[str] = None


class CVESearchRequest(BaseModel):
    query: str


@router.post("/scan")
async def start_vulnerability_scan(
    request: VulnScanRequest,
    current_user: AnalystUser
):
    """Start a vulnerability scan"""
    scan = await vulnerability_scanner.start_scan(
        target=request.target,
        scan_type=request.scan_type,
        options=request.options
    )

    return scan.to_dict()


@router.get("/scan/{scan_id}")
async def get_scan_result(scan_id: str, current_user: ActiveUser):
    """Get vulnerability scan result"""
    scan = await vulnerability_scanner.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    return scan.to_dict()


@router.get("/scans")
async def get_all_scans(current_user: ActiveUser):
    """Get all vulnerability scans"""
    scans = await vulnerability_scanner.get_all_scans()
    return [scan.to_dict() for scan in scans]


@router.post("/scan/{scan_id}/cancel")
async def cancel_scan(scan_id: str, current_user: AnalystUser):
    """Cancel a running vulnerability scan"""
    success = await vulnerability_scanner.cancel_scan(scan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scan not found or not running")

    return {"success": True}


@router.get("/")
async def get_vulnerabilities(
    current_user: ActiveUser,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    asset: Optional[str] = None,
    limit: int = 100
):
    """Get all discovered vulnerabilities"""
    sev = VulnSeverity(severity) if severity else None
    stat = VulnStatus(status) if status else None

    vulns = await vulnerability_scanner.get_all_vulnerabilities(
        severity=sev,
        status=stat,
        asset=asset
    )

    return [v.to_dict() for v in vulns[:limit]]


@router.get("/stats")
async def get_vulnerability_stats(current_user: ActiveUser):
    """Get vulnerability statistics"""
    return await vulnerability_scanner.get_vulnerability_stats()


@router.get("/{vuln_id}")
async def get_vulnerability(vuln_id: str, current_user: ActiveUser):
    """Get vulnerability details"""
    vuln = await vulnerability_scanner.get_vulnerability(vuln_id)
    if not vuln:
        raise HTTPException(status_code=404, detail="Vulnerability not found")

    return vuln.to_dict()


@router.patch("/{vuln_id}/status")
async def update_vulnerability_status(
    vuln_id: str,
    request: UpdateVulnStatusRequest,
    current_user: AnalystUser
):
    """Update vulnerability status"""
    try:
        status = VulnStatus(request.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {request.status}")

    vuln = await vulnerability_scanner.update_vulnerability_status(
        vuln_id=vuln_id,
        status=status,
        notes=request.notes
    )

    if not vuln:
        raise HTTPException(status_code=404, detail="Vulnerability not found")

    return vuln.to_dict()


@router.post("/cve/search")
async def search_cve(request: CVESearchRequest, current_user: ActiveUser):
    """Search CVE database"""
    results = await vulnerability_scanner.search_cve(request.query)
    return results


@router.get("/severity/{severity}")
async def get_by_severity(
    severity: str,
    current_user: ActiveUser,
    limit: int = 50
):
    """Get vulnerabilities by severity"""
    try:
        sev = VulnSeverity(severity)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid severity: {severity}")

    vulns = await vulnerability_scanner.get_all_vulnerabilities(severity=sev)
    return [v.to_dict() for v in vulns[:limit]]


@router.get("/asset/{asset_name}")
async def get_by_asset(
    asset_name: str,
    current_user: ActiveUser,
    limit: int = 50
):
    """Get vulnerabilities for a specific asset"""
    vulns = await vulnerability_scanner.get_all_vulnerabilities(asset=asset_name)
    return [v.to_dict() for v in vulns[:limit]]
