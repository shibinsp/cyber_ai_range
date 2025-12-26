"""
Simulation management endpoints
"""
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, status, Query
from sqlalchemy import select, func

from app.api.v1.deps import CurrentUser, AnalystUser, DB
from app.models.simulation import Simulation, SimulationResult, SimulationStatus, ScenarioType
from app.schemas.simulation import (
    SimulationCreate,
    SimulationUpdate,
    SimulationResponse,
    SimulationResultResponse,
    SimulationListResponse,
    ScenarioTemplate
)

router = APIRouter(prefix="/simulations", tags=["Simulations"])

# Pre-built scenario templates
SCENARIO_TEMPLATES = [
    ScenarioTemplate(
        id="ransomware-basic",
        name="Ransomware Attack Simulation",
        description="Simulate a ransomware attack including initial access, lateral movement, and encryption",
        scenario_type=ScenarioType.RANSOMWARE,
        difficulty="intermediate",
        estimated_duration_minutes=60,
        attack_steps=[
            {"step": 1, "action": "Phishing email delivery", "mitre": "T1566"},
            {"step": 2, "action": "Malicious macro execution", "mitre": "T1204"},
            {"step": 3, "action": "Credential harvesting", "mitre": "T1003"},
            {"step": 4, "action": "Lateral movement", "mitre": "T1021"},
            {"step": 5, "action": "Data encryption", "mitre": "T1486"}
        ],
        default_configuration={"encryption_simulation": True, "network_spread": True}
    ),
    ScenarioTemplate(
        id="phishing-campaign",
        name="Phishing Campaign",
        description="Execute a controlled phishing campaign to test user awareness",
        scenario_type=ScenarioType.PHISHING,
        difficulty="beginner",
        estimated_duration_minutes=30,
        attack_steps=[
            {"step": 1, "action": "Email template creation", "mitre": "T1566.001"},
            {"step": 2, "action": "Landing page setup", "mitre": "T1189"},
            {"step": 3, "action": "Credential capture", "mitre": "T1056"}
        ],
        default_configuration={"track_clicks": True, "capture_credentials": False}
    ),
    ScenarioTemplate(
        id="ddos-attack",
        name="DDoS Attack Simulation",
        description="Simulate various DDoS attack vectors against target infrastructure",
        scenario_type=ScenarioType.DDOS,
        difficulty="intermediate",
        estimated_duration_minutes=45,
        attack_steps=[
            {"step": 1, "action": "Reconnaissance", "mitre": "T1595"},
            {"step": 2, "action": "Volumetric flood", "mitre": "T1498"},
            {"step": 3, "action": "Application layer attack", "mitre": "T1499"}
        ],
        default_configuration={"attack_vectors": ["syn_flood", "http_flood"], "rate_limit": 1000}
    ),
    ScenarioTemplate(
        id="sql-injection",
        name="SQL Injection Testing",
        description="Test web applications for SQL injection vulnerabilities",
        scenario_type=ScenarioType.SQL_INJECTION,
        difficulty="beginner",
        estimated_duration_minutes=30,
        attack_steps=[
            {"step": 1, "action": "Input field discovery", "mitre": "T1190"},
            {"step": 2, "action": "Payload injection", "mitre": "T1190"},
            {"step": 3, "action": "Data extraction", "mitre": "T1005"}
        ],
        default_configuration={"payloads": ["union", "boolean", "time-based"]}
    ),
    ScenarioTemplate(
        id="apt-campaign",
        name="APT Campaign Simulation",
        description="Multi-stage Advanced Persistent Threat campaign simulation",
        scenario_type=ScenarioType.APT,
        difficulty="advanced",
        estimated_duration_minutes=120,
        attack_steps=[
            {"step": 1, "action": "Initial compromise", "mitre": "T1566"},
            {"step": 2, "action": "Establish persistence", "mitre": "T1547"},
            {"step": 3, "action": "Privilege escalation", "mitre": "T1068"},
            {"step": 4, "action": "Internal reconnaissance", "mitre": "T1087"},
            {"step": 5, "action": "Lateral movement", "mitre": "T1021"},
            {"step": 6, "action": "Data staging", "mitre": "T1074"},
            {"step": 7, "action": "Exfiltration", "mitre": "T1048"}
        ],
        default_configuration={"stealth_mode": True, "c2_simulation": True}
    )
]


@router.get("/scenarios", response_model=List[ScenarioTemplate])
async def list_scenarios(current_user: CurrentUser):
    """List available scenario templates"""
    return SCENARIO_TEMPLATES


@router.get("", response_model=SimulationListResponse)
async def list_simulations(
    current_user: CurrentUser,
    db: DB,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[SimulationStatus] = None,
    scenario_type: Optional[ScenarioType] = None
):
    """List all simulations"""
    query = select(Simulation)

    if status:
        query = query.where(Simulation.status == status)
    if scenario_type:
        query = query.where(Simulation.scenario_type == scenario_type)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Pagination
    query = query.order_by(Simulation.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    simulations = result.scalars().all()

    return SimulationListResponse(
        simulations=[SimulationResponse.model_validate(s) for s in simulations],
        total=total,
        page=page,
        page_size=page_size
    )


@router.post("", response_model=SimulationResponse, status_code=status.HTTP_201_CREATED)
async def create_simulation(
    request: SimulationCreate,
    current_user: AnalystUser,
    db: DB
):
    """Create a new simulation"""
    simulation = Simulation(
        name=request.name,
        description=request.description,
        scenario_type=request.scenario_type,
        configuration=request.configuration,
        target_environment=request.target_environment,
        attack_chain=request.attack_chain,
        scheduled_at=request.scheduled_at,
        created_by=current_user.id,
        status=SimulationStatus.DRAFT
    )

    db.add(simulation)
    await db.commit()
    await db.refresh(simulation)

    return SimulationResponse.model_validate(simulation)


@router.get("/{simulation_id}", response_model=SimulationResponse)
async def get_simulation(
    simulation_id: str,
    current_user: CurrentUser,
    db: DB
):
    """Get simulation by ID"""
    result = await db.execute(select(Simulation).where(Simulation.id == simulation_id))
    simulation = result.scalar_one_or_none()

    if not simulation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Simulation not found"
        )

    return SimulationResponse.model_validate(simulation)


@router.post("/{simulation_id}/start", response_model=SimulationResponse)
async def start_simulation(
    simulation_id: str,
    current_user: AnalystUser,
    db: DB
):
    """Start a simulation"""
    result = await db.execute(select(Simulation).where(Simulation.id == simulation_id))
    simulation = result.scalar_one_or_none()

    if not simulation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Simulation not found"
        )

    if simulation.status not in [SimulationStatus.DRAFT, SimulationStatus.PAUSED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot start simulation in {simulation.status.value} status"
        )

    simulation.status = SimulationStatus.RUNNING
    simulation.started_at = datetime.utcnow()
    simulation.progress_percentage = "0"

    await db.commit()
    await db.refresh(simulation)

    # In production: trigger async task to run simulation

    return SimulationResponse.model_validate(simulation)


@router.post("/{simulation_id}/stop", response_model=SimulationResponse)
async def stop_simulation(
    simulation_id: str,
    current_user: AnalystUser,
    db: DB
):
    """Stop a running simulation"""
    result = await db.execute(select(Simulation).where(Simulation.id == simulation_id))
    simulation = result.scalar_one_or_none()

    if not simulation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Simulation not found"
        )

    if simulation.status != SimulationStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Simulation is not running"
        )

    simulation.status = SimulationStatus.PAUSED

    await db.commit()
    await db.refresh(simulation)

    return SimulationResponse.model_validate(simulation)


@router.get("/{simulation_id}/results", response_model=List[SimulationResultResponse])
async def get_simulation_results(
    simulation_id: str,
    current_user: CurrentUser,
    db: DB
):
    """Get simulation results"""
    result = await db.execute(
        select(SimulationResult)
        .where(SimulationResult.simulation_id == simulation_id)
        .order_by(SimulationResult.created_at.desc())
    )
    results = result.scalars().all()

    return [SimulationResultResponse.model_validate(r) for r in results]


@router.delete("/{simulation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_simulation(
    simulation_id: str,
    current_user: AnalystUser,
    db: DB
):
    """Delete a simulation"""
    result = await db.execute(select(Simulation).where(Simulation.id == simulation_id))
    simulation = result.scalar_one_or_none()

    if not simulation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Simulation not found"
        )

    if simulation.status == SimulationStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete running simulation"
        )

    await db.delete(simulation)
    await db.commit()
