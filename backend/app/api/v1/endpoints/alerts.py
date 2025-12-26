"""
Alert Management API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser, AnalystUser
from app.services.alert_service import (
    alert_service, AlertSeverity, AlertStatus, AlertCategory
)
from app.services.threat_intel import (
    threat_intel_service, IOCType, ThreatLevel, ThreatCategory
)

router = APIRouter()


# Alert Endpoints
class CreateAlertRequest(BaseModel):
    title: str
    description: str
    severity: str
    category: str
    source_ip: Optional[str] = None
    target_ip: Optional[str] = None
    affected_asset: Optional[str] = None
    mitre_technique: Optional[str] = None
    tags: Optional[List[str]] = None


class UpdateAlertStatusRequest(BaseModel):
    status: str
    note: Optional[str] = None


class AddNoteRequest(BaseModel):
    note: str


class CreateRuleRequest(BaseModel):
    name: str
    description: str
    severity: str
    category: str
    conditions: Dict[str, Any]
    actions: Optional[List[str]] = None


@router.post("/")
async def create_alert(request: CreateAlertRequest, current_user: AnalystUser):
    """Create a new alert"""
    try:
        severity = AlertSeverity(request.severity)
        category = AlertCategory(request.category)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    alert = await alert_service.create_alert(
        title=request.title,
        description=request.description,
        severity=severity,
        category=category,
        source=f"user:{current_user.id}",
        source_ip=request.source_ip,
        target_ip=request.target_ip,
        affected_asset=request.affected_asset,
        mitre_technique=request.mitre_technique,
        tags=request.tags
    )

    return alert.to_dict()


@router.get("/")
async def get_alerts(
    current_user: ActiveUser,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 100
):
    """Get alerts with optional filtering"""
    sev = AlertSeverity(severity) if severity else None
    stat = AlertStatus(status) if status else None
    cat = AlertCategory(category) if category else None

    alerts = await alert_service.get_alerts(
        severity=sev,
        status=stat,
        category=cat,
        limit=limit
    )

    return [a.to_dict() for a in alerts]


@router.get("/stats")
async def get_alert_stats(current_user: ActiveUser):
    """Get alert statistics"""
    return await alert_service.get_alert_stats()


@router.get("/{alert_id}")
async def get_alert(alert_id: str, current_user: ActiveUser):
    """Get alert details"""
    alert = await alert_service.get_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert.to_dict()


@router.patch("/{alert_id}/status")
async def update_alert_status(
    alert_id: str,
    request: UpdateAlertStatusRequest,
    current_user: AnalystUser
):
    """Update alert status"""
    try:
        status = AlertStatus(request.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {request.status}")

    alert = await alert_service.update_alert_status(
        alert_id=alert_id,
        status=status,
        user_id=current_user.id,
        note=request.note
    )

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert.to_dict()


@router.post("/{alert_id}/notes")
async def add_note(
    alert_id: str,
    request: AddNoteRequest,
    current_user: ActiveUser
):
    """Add a note to an alert"""
    alert = await alert_service.add_note(
        alert_id=alert_id,
        user_id=current_user.id,
        note=request.note
    )

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert.to_dict()


# Alert Rules Endpoints
@router.get("/rules")
async def get_alert_rules(current_user: AnalystUser):
    """Get all alert rules"""
    rules = await alert_service.get_rules()
    return [r.to_dict() for r in rules]


@router.post("/rules")
async def create_alert_rule(request: CreateRuleRequest, current_user: AnalystUser):
    """Create a new alert rule"""
    try:
        severity = AlertSeverity(request.severity)
        category = AlertCategory(request.category)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    rule = await alert_service.create_rule(
        name=request.name,
        description=request.description,
        severity=severity,
        category=category,
        conditions=request.conditions,
        actions=request.actions
    )

    return rule.to_dict()


@router.delete("/rules/{rule_id}")
async def delete_alert_rule(rule_id: str, current_user: AnalystUser):
    """Delete an alert rule"""
    success = await alert_service.delete_rule(rule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Rule not found")

    return {"success": True}


# Threat Intelligence Endpoints
class AddIOCRequest(BaseModel):
    type: str
    value: str
    threat_level: str
    categories: List[str]
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    mitre_techniques: Optional[List[str]] = None
    confidence: int = 80


class CheckIOCRequest(BaseModel):
    value: str


class BulkCheckIOCRequest(BaseModel):
    values: List[str]


@router.get("/threat-intel/iocs")
async def get_iocs(
    current_user: ActiveUser,
    ioc_type: Optional[str] = None,
    threat_level: Optional[str] = None,
    limit: int = 100
):
    """Get IOCs from threat intelligence"""
    it = IOCType(ioc_type) if ioc_type else None
    tl = ThreatLevel(threat_level) if threat_level else None

    iocs = await threat_intel_service.get_iocs(
        ioc_type=it,
        threat_level=tl,
        limit=limit
    )

    return [i.to_dict() for i in iocs]


@router.post("/threat-intel/iocs")
async def add_ioc(request: AddIOCRequest, current_user: AnalystUser):
    """Add a new IOC"""
    try:
        ioc_type = IOCType(request.type)
        threat_level = ThreatLevel(request.threat_level)
        categories = [ThreatCategory(c) for c in request.categories]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    ioc = await threat_intel_service.add_ioc(
        ioc_type=ioc_type,
        value=request.value,
        threat_level=threat_level,
        categories=categories,
        description=request.description,
        tags=request.tags,
        mitre_techniques=request.mitre_techniques,
        confidence=request.confidence
    )

    return ioc.to_dict()


@router.post("/threat-intel/check")
async def check_ioc(request: CheckIOCRequest, current_user: ActiveUser):
    """Check if a value is a known IOC"""
    matches = await threat_intel_service.check_ioc(request.value)
    return {
        "value": request.value,
        "is_malicious": len(matches) > 0,
        "matches": [m.to_dict() for m in matches]
    }


@router.post("/threat-intel/bulk-check")
async def bulk_check_iocs(request: BulkCheckIOCRequest, current_user: ActiveUser):
    """Check multiple values against IOC database"""
    results = await threat_intel_service.bulk_check(request.values)
    return {
        value: [m.to_dict() for m in matches]
        for value, matches in results.items()
    }


@router.get("/threat-intel/actors")
async def get_threat_actors(
    current_user: ActiveUser,
    motivation: Optional[str] = None,
    origin_country: Optional[str] = None
):
    """Get threat actor profiles"""
    actors = await threat_intel_service.get_threat_actors(
        motivation=motivation,
        origin_country=origin_country
    )

    return [a.to_dict() for a in actors]


@router.get("/threat-intel/actors/{actor_id}")
async def get_threat_actor(actor_id: str, current_user: ActiveUser):
    """Get threat actor details"""
    actor = await threat_intel_service.get_threat_actor(actor_id)
    if not actor:
        raise HTTPException(status_code=404, detail="Threat actor not found")

    return actor.to_dict()


@router.get("/threat-intel/stats")
async def get_threat_intel_stats(current_user: ActiveUser):
    """Get threat intelligence statistics"""
    return await threat_intel_service.get_ioc_stats()


@router.post("/threat-intel/feeds/{feed_name}/sync")
async def sync_threat_feed(feed_name: str, current_user: AnalystUser):
    """Sync a threat intelligence feed"""
    result = await threat_intel_service.sync_feed(feed_name)
    return result


@router.get("/threat-intel/feeds")
async def get_feed_status(current_user: ActiveUser):
    """Get threat intelligence feed status"""
    return await threat_intel_service.get_feed_status()


# Generate sample alerts for testing
@router.post("/generate-samples")
async def generate_sample_alerts(current_user: AnalystUser):
    """Generate sample alerts for testing"""
    await alert_service.generate_sample_alerts()
    return {"success": True, "message": "Sample alerts generated"}
