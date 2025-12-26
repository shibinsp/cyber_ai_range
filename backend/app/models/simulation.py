"""
Simulation model for threat simulations
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.db.session import Base


class SimulationStatus(str, PyEnum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScenarioType(str, PyEnum):
    RANSOMWARE = "ransomware"
    PHISHING = "phishing"
    DDOS = "ddos"
    SQL_INJECTION = "sql_injection"
    ZERO_DAY = "zero_day"
    APT = "apt"
    SOCIAL_ENGINEERING = "social_engineering"
    INSIDER_THREAT = "insider_threat"
    MALWARE = "malware"
    CUSTOM = "custom"


class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    scenario_type = Column(Enum(ScenarioType), nullable=False)

    # Configuration
    configuration = Column(JSON, nullable=True)
    target_environment = Column(JSON, nullable=True)
    attack_chain = Column(JSON, nullable=True)

    # Status tracking
    status = Column(Enum(SimulationStatus), default=SimulationStatus.DRAFT)
    progress_percentage = Column(String(10), default="0")

    # Ownership
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    scheduled_at = Column(DateTime, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    results = relationship("SimulationResult", back_populates="simulation", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Simulation {self.name}>"


class SimulationResult(Base):
    __tablename__ = "simulation_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    simulation_id = Column(String(36), ForeignKey("simulations.id"), nullable=False)

    # Results data
    success_rate = Column(String(10), nullable=True)
    detection_rate = Column(String(10), nullable=True)
    response_time_seconds = Column(String(20), nullable=True)

    # Detailed metrics
    metrics = Column(JSON, nullable=True)
    attack_log = Column(JSON, nullable=True)
    defense_log = Column(JSON, nullable=True)

    # AI Analysis
    ai_analysis = Column(Text, nullable=True)
    ai_recommendations = Column(JSON, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    simulation = relationship("Simulation", back_populates="results")
