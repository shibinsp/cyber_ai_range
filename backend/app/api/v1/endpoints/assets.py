"""
Asset Management & Network Discovery API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser, AnalystUser
from app.services.network_scanner import network_scanner, ScanType, ScanStatus

router = APIRouter()


class ScanRequest(BaseModel):
    target: str
    scan_type: str = "port_scan"
    ports: Optional[List[int]] = None
    options: Optional[Dict[str, Any]] = None


class QuickScanRequest(BaseModel):
    target: str


@router.post("/scan")
async def start_network_scan(
    request: ScanRequest,
    current_user: AnalystUser
):
    """Start a network discovery scan"""
    try:
        scan_type = ScanType(request.scan_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid scan type: {request.scan_type}")

    scan = await network_scanner.start_scan(
        target=request.target,
        scan_type=scan_type,
        ports=request.ports,
        options=request.options
    )

    return scan.to_dict()


@router.get("/scan/{scan_id}")
async def get_scan_result(scan_id: str, current_user: ActiveUser):
    """Get scan result by ID"""
    scan = await network_scanner.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    return scan.to_dict()


@router.get("/scans")
async def get_all_scans(current_user: ActiveUser):
    """Get all network scans"""
    scans = await network_scanner.get_all_scans()
    return [scan.to_dict() for scan in scans]


@router.post("/scan/{scan_id}/cancel")
async def cancel_scan(scan_id: str, current_user: AnalystUser):
    """Cancel a running scan"""
    success = await network_scanner.cancel_scan(scan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scan not found or not running")

    return {"success": True, "message": "Scan cancelled"}


@router.delete("/scan/{scan_id}")
async def delete_scan(scan_id: str, current_user: AnalystUser):
    """Delete a scan result"""
    success = await network_scanner.delete_scan(scan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scan not found")

    return {"success": True}


@router.post("/quick-scan")
async def quick_scan(
    request: QuickScanRequest,
    current_user: ActiveUser
):
    """Perform a quick scan of a single host"""
    host = await network_scanner.quick_scan(request.target)
    if host:
        return host.to_dict()
    return {"error": "Host not found or unreachable"}


@router.get("/discovered")
async def get_discovered_assets(
    current_user: ActiveUser,
    limit: int = 100
):
    """Get all discovered assets from scans"""
    scans = await network_scanner.get_all_scans()

    assets = []
    seen_ips = set()

    for scan in scans:
        if scan.status == ScanStatus.COMPLETED:
            for host in scan.hosts_discovered:
                if host.ip_address not in seen_ips and host.is_up:
                    seen_ips.add(host.ip_address)
                    assets.append(host.to_dict())

    return assets[:limit]


@router.get("/stats")
async def get_asset_stats(current_user: ActiveUser):
    """Get asset discovery statistics"""
    scans = await network_scanner.get_all_scans()

    total_scans = len(scans)
    completed_scans = len([s for s in scans if s.status == ScanStatus.COMPLETED])
    total_hosts = sum(len(s.hosts_discovered) for s in scans)
    total_open_ports = sum(s.open_ports_found for s in scans)
    total_services = sum(s.services_detected for s in scans)
    total_vulnerabilities = sum(s.vulnerabilities_found for s in scans)

    return {
        "total_scans": total_scans,
        "completed_scans": completed_scans,
        "total_hosts_discovered": total_hosts,
        "total_open_ports": total_open_ports,
        "total_services_detected": total_services,
        "total_vulnerabilities_found": total_vulnerabilities
    }
