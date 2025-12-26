"""
Threat schemas
"""
from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel

from app.models.threat import ThreatSeverity, ThreatStatus, ThreatType


class ThreatBase(BaseModel):
    name: str
    description: Optional[str] = None
    severity: ThreatSeverity
    threat_type: ThreatType = ThreatType.UNKNOWN


class ThreatCreate(ThreatBase):
    source_ip: Optional[str] = None
    target_ip: Optional[str] = None
    iocs: Optional[List[str]] = None


class ThreatUpdate(BaseModel):
    status: Optional[ThreatStatus] = None
    assigned_to: Optional[str] = None
    resolution_notes: Optional[str] = None


class ThreatResponse(ThreatBase):
    id: str
    status: ThreatStatus
    source_ip: Optional[str] = None
    source_country: Optional[str] = None
    target_ip: Optional[str] = None
    ai_analysis: Optional[str] = None
    ai_confidence_score: Optional[str] = None
    ai_recommendations: Optional[List[Any]] = None
    detected_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ThreatListResponse(BaseModel):
    threats: List[ThreatResponse]
    total: int
    page: int
    page_size: int


class ThreatStats(BaseModel):
    total_active: int
    critical: int
    high: int
    medium: int
    low: int
    resolved_today: int
    avg_resolution_time_hours: float
