"""
Dashboard endpoints with real-time metrics
"""
from datetime import datetime, timedelta
from typing import List
import random

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select, func

from app.api.v1.deps import CurrentUser, DB
from app.models.threat import Threat, ThreatSeverity, ThreatStatus
from app.models.vulnerability import Vulnerability, VulnerabilitySeverity
from app.models.asset import Asset
from app.schemas.dashboard import (
    DashboardMetrics,
    DashboardResponse,
    ThreatTrend,
    ActivityItem,
    AIInsight,
    GlobalThreatMapData
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    current_user: CurrentUser,
    db: DB
):
    """Get dashboard metrics"""
    # Count active threats
    active_threats_result = await db.execute(
        select(func.count(Threat.id)).where(
            Threat.status.in_([ThreatStatus.ACTIVE, ThreatStatus.INVESTIGATING])
        )
    )
    active_threats = active_threats_result.scalar() or 0

    # Count by severity
    severity_counts = {}
    for severity in ThreatSeverity:
        result = await db.execute(
            select(func.count(Threat.id)).where(
                Threat.severity == severity,
                Threat.status.in_([ThreatStatus.ACTIVE, ThreatStatus.INVESTIGATING])
            )
        )
        severity_counts[severity.value] = result.scalar() or 0

    # Count critical vulnerabilities
    critical_vulns_result = await db.execute(
        select(func.count(Vulnerability.id)).where(
            Vulnerability.severity == VulnerabilitySeverity.CRITICAL
        )
    )
    critical_vulns = critical_vulns_result.scalar() or 0

    # Count total assets
    assets_result = await db.execute(select(func.count(Asset.id)))
    total_assets = assets_result.scalar() or 0

    # Generate mock metrics for demo (replace with real calculations)
    return DashboardMetrics(
        active_threats=active_threats,
        blocked_attacks=random.randint(1500, 2500),
        system_health=random.uniform(85, 99),
        ai_detection_rate=random.uniform(92, 99),
        training_completion=random.uniform(60, 85),
        vulnerability_score=random.uniform(70, 95),
        total_assets=total_assets if total_assets > 0 else random.randint(50, 200),
        critical_vulnerabilities=critical_vulns if critical_vulns > 0 else random.randint(5, 20)
    )


@router.get("/threats", response_model=List[GlobalThreatMapData])
async def get_global_threats(
    current_user: CurrentUser,
    db: DB
):
    """Get global threat map data"""
    # Mock data for demo - replace with real threat data
    threat_locations = [
        {"source": (55.7558, 37.6173), "target": (40.7128, -74.0060), "country": "Russia", "target_country": "USA"},
        {"source": (39.9042, 116.4074), "target": (51.5074, -0.1278), "country": "China", "target_country": "UK"},
        {"source": (35.6762, 139.6503), "target": (48.8566, 2.3522), "country": "Japan", "target_country": "France"},
        {"source": (-23.5505, -46.6333), "target": (40.4168, -3.7038), "country": "Brazil", "target_country": "Spain"},
        {"source": (52.5200, 13.4050), "target": (37.7749, -122.4194), "country": "Germany", "target_country": "USA"},
    ]

    return [
        GlobalThreatMapData(
            source_lat=loc["source"][0],
            source_lng=loc["source"][1],
            target_lat=loc["target"][0],
            target_lng=loc["target"][1],
            source_country=loc["country"],
            target_country=loc["target_country"],
            threat_type=random.choice(["malware", "phishing", "ddos", "intrusion"]),
            severity=random.choice(["critical", "high", "medium", "low"]),
            count=random.randint(10, 500)
        )
        for loc in threat_locations
    ]


@router.get("/activity", response_model=List[ActivityItem])
async def get_activity_feed(
    current_user: CurrentUser,
    db: DB,
    limit: int = 20
):
    """Get recent activity feed"""
    # Get recent threats
    result = await db.execute(
        select(Threat)
        .order_by(Threat.detected_at.desc())
        .limit(limit)
    )
    threats = result.scalars().all()

    activities = []
    for threat in threats:
        activities.append(ActivityItem(
            id=threat.id,
            type="threat",
            title=threat.name,
            description=threat.description or "Threat detected",
            severity=threat.severity.value,
            timestamp=threat.detected_at,
            metadata={"status": threat.status.value}
        ))

    # Add mock activities if not enough real data
    if len(activities) < 5:
        mock_activities = [
            ActivityItem(
                id=f"mock-{i}",
                type=random.choice(["threat", "simulation", "training", "vulnerability"]),
                title=f"Sample Activity {i}",
                description="This is a sample activity for demonstration",
                severity=random.choice(["critical", "high", "medium", "low", "info"]),
                timestamp=datetime.utcnow() - timedelta(minutes=i * 15)
            )
            for i in range(10)
        ]
        activities.extend(mock_activities)

    return sorted(activities, key=lambda x: x.timestamp, reverse=True)[:limit]


@router.get("/insights", response_model=List[AIInsight])
async def get_ai_insights(
    current_user: CurrentUser,
    db: DB
):
    """Get AI-generated security insights"""
    # Mock AI insights for demo
    insights = [
        AIInsight(
            id="insight-1",
            type="recommendation",
            priority="high",
            title="Unusual Authentication Pattern Detected",
            description="AI detected 47 failed login attempts from IP 192.168.1.100 in the last hour. Consider implementing IP-based rate limiting.",
            action="Review and block suspicious IP",
            related_items=["threat-123", "user-456"],
            created_at=datetime.utcnow() - timedelta(hours=1)
        ),
        AIInsight(
            id="insight-2",
            type="alert",
            priority="critical",
            title="Critical Vulnerability in Production",
            description="CVE-2024-1234 affects 3 production servers. Patch available but not applied.",
            action="Apply security patch immediately",
            related_items=["vuln-789"],
            created_at=datetime.utcnow() - timedelta(hours=2)
        ),
        AIInsight(
            id="insight-3",
            type="prediction",
            priority="medium",
            title="Potential Phishing Campaign",
            description="Based on recent threat intelligence, a phishing campaign targeting your industry is expected. Recommend user awareness training.",
            action="Schedule security awareness training",
            created_at=datetime.utcnow() - timedelta(hours=4)
        ),
    ]

    return insights


@router.websocket("/live")
async def dashboard_websocket(
    websocket: WebSocket,
    db: DB
):
    """WebSocket for real-time dashboard updates"""
    await websocket.accept()

    try:
        while True:
            # Send periodic updates
            data = {
                "type": "metrics_update",
                "timestamp": datetime.utcnow().isoformat(),
                "data": {
                    "active_threats": random.randint(10, 50),
                    "blocked_attacks": random.randint(100, 500),
                    "system_health": random.uniform(90, 100)
                }
            }
            await websocket.send_json(data)

            # Wait for client message or timeout
            try:
                message = await websocket.receive_text()
                # Handle client messages if needed
            except:
                pass

    except WebSocketDisconnect:
        pass
