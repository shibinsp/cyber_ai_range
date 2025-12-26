"""
Threat management endpoints
"""
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, status, Query
from sqlalchemy import select, func, or_

from app.api.v1.deps import CurrentUser, AnalystUser, DB
from app.models.threat import Threat, ThreatSeverity, ThreatStatus, ThreatType
from app.schemas.threat import (
    ThreatCreate,
    ThreatUpdate,
    ThreatResponse,
    ThreatListResponse,
    ThreatStats
)

router = APIRouter(prefix="/threats", tags=["Threats"])


@router.get("", response_model=ThreatListResponse)
async def list_threats(
    current_user: CurrentUser,
    db: DB,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    severity: Optional[ThreatSeverity] = None,
    status: Optional[ThreatStatus] = None,
    threat_type: Optional[ThreatType] = None,
    search: Optional[str] = None
):
    """List all threats with filtering and pagination"""
    query = select(Threat)

    # Apply filters
    if severity:
        query = query.where(Threat.severity == severity)
    if status:
        query = query.where(Threat.status == status)
    if threat_type:
        query = query.where(Threat.threat_type == threat_type)
    if search:
        query = query.where(
            or_(
                Threat.name.ilike(f"%{search}%"),
                Threat.description.ilike(f"%{search}%"),
                Threat.source_ip.ilike(f"%{search}%")
            )
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination
    query = query.order_by(Threat.detected_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    threats = result.scalars().all()

    return ThreatListResponse(
        threats=[ThreatResponse.model_validate(t) for t in threats],
        total=total,
        page=page,
        page_size=page_size
    )


@router.post("", response_model=ThreatResponse, status_code=status.HTTP_201_CREATED)
async def create_threat(
    request: ThreatCreate,
    current_user: AnalystUser,
    db: DB
):
    """Create a new threat record"""
    threat = Threat(
        name=request.name,
        description=request.description,
        severity=request.severity,
        threat_type=request.threat_type,
        source_ip=request.source_ip,
        target_ip=request.target_ip,
        iocs=request.iocs,
        status=ThreatStatus.ACTIVE
    )

    db.add(threat)
    await db.commit()
    await db.refresh(threat)

    return ThreatResponse.model_validate(threat)


@router.get("/stats", response_model=ThreatStats)
async def get_threat_stats(
    current_user: CurrentUser,
    db: DB
):
    """Get threat statistics"""
    # Count active threats
    active_result = await db.execute(
        select(func.count(Threat.id)).where(
            Threat.status.in_([ThreatStatus.ACTIVE, ThreatStatus.INVESTIGATING])
        )
    )
    total_active = active_result.scalar() or 0

    # Count by severity
    severity_counts = {}
    for severity in [ThreatSeverity.CRITICAL, ThreatSeverity.HIGH,
                     ThreatSeverity.MEDIUM, ThreatSeverity.LOW]:
        result = await db.execute(
            select(func.count(Threat.id)).where(
                Threat.severity == severity,
                Threat.status.in_([ThreatStatus.ACTIVE, ThreatStatus.INVESTIGATING])
            )
        )
        severity_counts[severity.value] = result.scalar() or 0

    # Count resolved today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    resolved_result = await db.execute(
        select(func.count(Threat.id)).where(
            Threat.status == ThreatStatus.RESOLVED,
            Threat.resolved_at >= today_start
        )
    )
    resolved_today = resolved_result.scalar() or 0

    return ThreatStats(
        total_active=total_active,
        critical=severity_counts.get("critical", 0),
        high=severity_counts.get("high", 0),
        medium=severity_counts.get("medium", 0),
        low=severity_counts.get("low", 0),
        resolved_today=resolved_today,
        avg_resolution_time_hours=4.5  # Mock value - calculate from real data
    )


@router.get("/{threat_id}", response_model=ThreatResponse)
async def get_threat(
    threat_id: str,
    current_user: CurrentUser,
    db: DB
):
    """Get threat by ID"""
    result = await db.execute(select(Threat).where(Threat.id == threat_id))
    threat = result.scalar_one_or_none()

    if not threat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Threat not found"
        )

    return ThreatResponse.model_validate(threat)


@router.patch("/{threat_id}", response_model=ThreatResponse)
async def update_threat(
    threat_id: str,
    request: ThreatUpdate,
    current_user: AnalystUser,
    db: DB
):
    """Update threat status and details"""
    result = await db.execute(select(Threat).where(Threat.id == threat_id))
    threat = result.scalar_one_or_none()

    if not threat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Threat not found"
        )

    # Update fields
    if request.status:
        threat.status = request.status
        if request.status == ThreatStatus.RESOLVED:
            threat.resolved_at = datetime.utcnow()
        elif request.status == ThreatStatus.INVESTIGATING:
            threat.acknowledged_at = datetime.utcnow()

    if request.assigned_to:
        threat.assigned_to = request.assigned_to

    if request.resolution_notes:
        threat.resolution_notes = request.resolution_notes

    await db.commit()
    await db.refresh(threat)

    return ThreatResponse.model_validate(threat)


@router.delete("/{threat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_threat(
    threat_id: str,
    current_user: AnalystUser,
    db: DB
):
    """Delete a threat record"""
    result = await db.execute(select(Threat).where(Threat.id == threat_id))
    threat = result.scalar_one_or_none()

    if not threat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Threat not found"
        )

    await db.delete(threat)
    await db.commit()
