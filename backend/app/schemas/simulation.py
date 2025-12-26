"""
Simulation schemas
"""
from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel

from app.models.simulation import SimulationStatus, ScenarioType


class SimulationBase(BaseModel):
    name: str
    description: Optional[str] = None
    scenario_type: ScenarioType


class SimulationCreate(SimulationBase):
    configuration: Optional[dict] = None
    target_environment: Optional[dict] = None
    attack_chain: Optional[List[dict]] = None
    scheduled_at: Optional[datetime] = None


class SimulationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    configuration: Optional[dict] = None
    status: Optional[SimulationStatus] = None


class SimulationResponse(SimulationBase):
    id: str
    status: SimulationStatus
    progress_percentage: str
    configuration: Optional[dict] = None
    created_by: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SimulationResultResponse(BaseModel):
    id: str
    simulation_id: str
    success_rate: Optional[str] = None
    detection_rate: Optional[str] = None
    response_time_seconds: Optional[str] = None
    metrics: Optional[dict] = None
    ai_analysis: Optional[str] = None
    ai_recommendations: Optional[List[Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class SimulationListResponse(BaseModel):
    simulations: List[SimulationResponse]
    total: int
    page: int
    page_size: int


class ScenarioTemplate(BaseModel):
    id: str
    name: str
    description: str
    scenario_type: ScenarioType
    difficulty: str
    estimated_duration_minutes: int
    attack_steps: List[dict]
    default_configuration: dict
