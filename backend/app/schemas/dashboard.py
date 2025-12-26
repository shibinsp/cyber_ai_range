"""
Dashboard schemas
"""
from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel


class DashboardMetrics(BaseModel):
    active_threats: int
    blocked_attacks: int
    system_health: float  # 0-100
    ai_detection_rate: float  # 0-100
    training_completion: float  # 0-100
    vulnerability_score: float  # 0-100
    total_assets: int
    critical_vulnerabilities: int


class ThreatTrend(BaseModel):
    date: str
    count: int
    severity_breakdown: dict


class ActivityItem(BaseModel):
    id: str
    type: str  # threat, simulation, training, etc.
    title: str
    description: str
    severity: Optional[str] = None
    timestamp: datetime
    user: Optional[str] = None
    metadata: Optional[dict] = None


class AIInsight(BaseModel):
    id: str
    type: str  # recommendation, alert, prediction
    priority: str  # critical, high, medium, low
    title: str
    description: str
    action: Optional[str] = None
    related_items: Optional[List[str]] = None
    created_at: datetime


class GlobalThreatMapData(BaseModel):
    source_lat: float
    source_lng: float
    target_lat: float
    target_lng: float
    source_country: str
    target_country: str
    threat_type: str
    severity: str
    count: int


class DashboardResponse(BaseModel):
    metrics: DashboardMetrics
    threat_trends: List[ThreatTrend]
    recent_activity: List[ActivityItem]
    ai_insights: List[AIInsight]
    global_threats: List[GlobalThreatMapData]
