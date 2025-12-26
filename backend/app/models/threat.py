"""
Threat model for tracking security threats
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Enum, JSON

from app.db.session import Base


class ThreatSeverity(str, PyEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ThreatStatus(str, PyEnum):
    ACTIVE = "active"
    INVESTIGATING = "investigating"
    CONTAINED = "contained"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class ThreatType(str, PyEnum):
    MALWARE = "malware"
    PHISHING = "phishing"
    INTRUSION = "intrusion"
    DATA_EXFILTRATION = "data_exfiltration"
    DDOS = "ddos"
    BRUTE_FORCE = "brute_force"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    LATERAL_MOVEMENT = "lateral_movement"
    RANSOMWARE = "ransomware"
    UNKNOWN = "unknown"


class Threat(Base):
    __tablename__ = "threats"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Classification
    severity = Column(Enum(ThreatSeverity), nullable=False)
    threat_type = Column(Enum(ThreatType), default=ThreatType.UNKNOWN)
    status = Column(Enum(ThreatStatus), default=ThreatStatus.ACTIVE)

    # Network details
    source_ip = Column(String(45), nullable=True)
    source_port = Column(String(10), nullable=True)
    target_ip = Column(String(45), nullable=True)
    target_port = Column(String(10), nullable=True)
    protocol = Column(String(20), nullable=True)

    # Geolocation
    source_country = Column(String(100), nullable=True)
    source_city = Column(String(100), nullable=True)
    source_coordinates = Column(JSON, nullable=True)  # {lat, lng}

    # Indicators of Compromise
    iocs = Column(JSON, nullable=True)  # List of IOCs
    mitre_tactics = Column(JSON, nullable=True)  # MITRE ATT&CK mapping

    # AI Analysis
    ai_analysis = Column(Text, nullable=True)
    ai_confidence_score = Column(String(10), nullable=True)
    ai_recommendations = Column(JSON, nullable=True)

    # Response
    assigned_to = Column(String(36), nullable=True)
    resolution_notes = Column(Text, nullable=True)

    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Threat {self.name} - {self.severity.value}>"
