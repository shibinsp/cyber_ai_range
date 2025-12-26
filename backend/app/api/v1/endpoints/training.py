"""
Training & CTF API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser
from app.services.ctf_manager import (
    ctf_manager, ChallengeCategory, ChallengeDifficulty
)
from app.services.scenario_engine import scenario_engine

router = APIRouter()


# CTF Endpoints
class SubmitFlagRequest(BaseModel):
    flag: str


class UnlockHintRequest(BaseModel):
    hint_id: str


@router.get("/ctf/challenges")
async def get_challenges(
    current_user: ActiveUser,
    category: Optional[str] = None,
    difficulty: Optional[str] = None
):
    """Get available CTF challenges"""
    cat = ChallengeCategory(category) if category else None
    diff = ChallengeDifficulty(difficulty) if difficulty else None

    challenges = ctf_manager.get_challenges(
        category=cat,
        difficulty=diff,
        user_id=current_user.id
    )

    return challenges


@router.get("/ctf/challenges/{challenge_id}")
async def get_challenge(challenge_id: str, current_user: ActiveUser):
    """Get a specific CTF challenge"""
    challenge = ctf_manager.get_challenge(challenge_id, user_id=current_user.id)
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    return challenge


@router.post("/ctf/challenges/{challenge_id}/submit")
async def submit_flag(
    challenge_id: str,
    request: SubmitFlagRequest,
    current_user: ActiveUser,
    req: Request
):
    """Submit a flag for a CTF challenge"""
    ip_address = req.client.host if req.client else None

    result = await ctf_manager.submit_flag(
        user_id=current_user.id,
        username=current_user.full_name or current_user.email,
        challenge_id=challenge_id,
        flag=request.flag,
        ip_address=ip_address
    )

    return result


@router.post("/ctf/challenges/{challenge_id}/hint")
async def unlock_hint(
    challenge_id: str,
    request: UnlockHintRequest,
    current_user: ActiveUser
):
    """Unlock a hint for a challenge (costs points)"""
    result = await ctf_manager.unlock_hint(
        user_id=current_user.id,
        challenge_id=challenge_id,
        hint_id=request.hint_id
    )

    return result


@router.get("/ctf/leaderboard")
async def get_leaderboard(limit: int = 50):
    """Get CTF leaderboard"""
    return ctf_manager.get_leaderboard(limit=limit)


@router.get("/ctf/stats")
async def get_ctf_stats(current_user: ActiveUser):
    """Get overall CTF statistics"""
    return ctf_manager.get_challenge_stats()


@router.get("/ctf/user-stats")
async def get_user_ctf_stats(current_user: ActiveUser):
    """Get current user's CTF statistics"""
    return ctf_manager.get_user_stats(current_user.id)


# Attack Simulation Endpoints
class StartSimulationRequest(BaseModel):
    scenario_id: str
    options: Optional[Dict[str, Any]] = None


@router.get("/simulations/scenarios")
async def get_scenarios(current_user: ActiveUser):
    """Get available attack scenarios"""
    return scenario_engine.get_available_scenarios()


@router.get("/simulations/scenarios/{scenario_id}")
async def get_scenario(scenario_id: str, current_user: ActiveUser):
    """Get scenario details"""
    scenario = scenario_engine.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")

    return scenario.to_dict()


@router.post("/simulations/start")
async def start_simulation(
    request: StartSimulationRequest,
    current_user: ActiveUser
):
    """Start an attack simulation"""
    try:
        result = await scenario_engine.start_simulation(
            scenario_id=request.scenario_id,
            user_id=current_user.id,
            options=request.options
        )
        return result.to_dict()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/simulations/")
async def get_user_simulations(current_user: ActiveUser):
    """Get user's simulations"""
    simulations = await scenario_engine.get_user_simulations(current_user.id)
    return [s.to_dict() for s in simulations]


@router.get("/simulations/{simulation_id}")
async def get_simulation(simulation_id: str, current_user: ActiveUser):
    """Get simulation details"""
    simulation = await scenario_engine.get_simulation(simulation_id)
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")

    if simulation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return simulation.to_dict()


@router.post("/simulations/{simulation_id}/stop")
async def stop_simulation(simulation_id: str, current_user: ActiveUser):
    """Stop a running simulation"""
    simulation = await scenario_engine.get_simulation(simulation_id)
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")

    if simulation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await scenario_engine.stop_simulation(simulation_id)
    return {"success": success}


@router.post("/simulations/{simulation_id}/pause")
async def pause_simulation(simulation_id: str, current_user: ActiveUser):
    """Pause a running simulation"""
    simulation = await scenario_engine.get_simulation(simulation_id)
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")

    if simulation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await scenario_engine.pause_simulation(simulation_id)
    return {"success": success}


@router.post("/simulations/{simulation_id}/resume")
async def resume_simulation(simulation_id: str, current_user: ActiveUser):
    """Resume a paused simulation"""
    simulation = await scenario_engine.get_simulation(simulation_id)
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")

    if simulation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await scenario_engine.resume_simulation(simulation_id)
    return {"success": success}
