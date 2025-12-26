"""
AI Assistant schemas
"""
from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context_type: Optional[str] = None  # threat_analysis, vulnerability, general
    context_data: Optional[dict] = None  # Related IDs for context


class ChatMessageResponse(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    tokens_used: Optional[int] = None
    created_at: datetime


class ChatSessionResponse(BaseModel):
    id: str
    title: Optional[str] = None
    context_type: Optional[str] = None
    message_count: int
    created_at: datetime
    last_message_at: Optional[datetime] = None


class ThreatAnalysisRequest(BaseModel):
    threat_id: Optional[str] = None
    iocs: Optional[List[str]] = None
    description: Optional[str] = None
    raw_data: Optional[dict] = None


class ThreatAnalysisResponse(BaseModel):
    threat_classification: str
    severity_assessment: str
    confidence_score: float
    mitre_mapping: List[dict]
    ioc_analysis: List[dict]
    recommendations: List[str]
    similar_threats: List[dict]


class CodeAnalysisRequest(BaseModel):
    code: str
    language: Optional[str] = None
    context: Optional[str] = None


class CodeAnalysisResponse(BaseModel):
    vulnerabilities: List[dict]
    risk_score: float
    recommendations: List[str]
    secure_code_suggestion: Optional[str] = None


class ScenarioGenerationRequest(BaseModel):
    scenario_type: str
    target_environment: Optional[dict] = None
    complexity: str = "medium"  # low, medium, high
    specific_requirements: Optional[str] = None


class ScenarioGenerationResponse(BaseModel):
    name: str
    description: str
    attack_chain: List[dict]
    estimated_duration_minutes: int
    difficulty: str
    learning_objectives: List[str]
    configuration: dict


class AIInsightsRequest(BaseModel):
    insight_type: str  # threat, vulnerability, training, general
    time_range_days: int = 7
    filters: Optional[dict] = None


class AIInsightItem(BaseModel):
    id: str
    type: str
    priority: str
    title: str
    description: str
    action_items: List[str]
    related_entities: List[dict]
    confidence: float
    created_at: datetime
