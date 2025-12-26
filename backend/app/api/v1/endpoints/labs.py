"""
Lab Management API Endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.api.v1.deps import CurrentUser, ActiveUser
from app.services.lab_manager import lab_manager, LabType, LabStatus

router = APIRouter()


class CreateLabRequest(BaseModel):
    lab_type: str
    custom_config: Optional[Dict[str, Any]] = None


class ExecuteCommandRequest(BaseModel):
    machine_name: str
    command: str


@router.get("/types")
async def get_lab_types():
    """Get available lab types"""
    return lab_manager.get_available_lab_types()


@router.post("/create")
async def create_lab(
    request: CreateLabRequest,
    current_user: ActiveUser
):
    """Create a new lab session"""
    try:
        lab_type = LabType(request.lab_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid lab type: {request.lab_type}")

    session = await lab_manager.create_lab(
        user_id=current_user.id,
        lab_type=lab_type,
        custom_config=request.custom_config
    )

    return session.to_dict()


@router.get("/")
async def get_user_labs(current_user: ActiveUser):
    """Get all lab sessions for current user"""
    labs = await lab_manager.get_user_labs(current_user.id)
    return [lab.to_dict() for lab in labs]


@router.get("/{session_id}")
async def get_lab(session_id: str, current_user: ActiveUser):
    """Get lab session details"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return lab.to_dict()


@router.post("/{session_id}/execute")
async def execute_command(
    session_id: str,
    request: ExecuteCommandRequest,
    current_user: ActiveUser
):
    """Execute a command in the lab"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        result = await lab_manager.execute_command(
            session_id=session_id,
            machine_name=request.machine_name,
            command=request.command
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/hint/{objective_id}")
async def get_hint(
    session_id: str,
    objective_id: str,
    current_user: ActiveUser
):
    """Get hint for an objective (costs points)"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        hint = await lab_manager.get_hint(session_id, objective_id)
        return {"hint": hint}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/reset")
async def reset_lab(session_id: str, current_user: ActiveUser):
    """Reset lab to initial state"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    session = await lab_manager.reset_lab(session_id)
    return session.to_dict()


@router.post("/{session_id}/stop")
async def stop_lab(session_id: str, current_user: ActiveUser):
    """Stop a lab session"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await lab_manager.stop_lab(session_id)
    return {"success": success}


@router.delete("/{session_id}")
async def delete_lab(session_id: str, current_user: ActiveUser):
    """Delete a lab session"""
    lab = await lab_manager.get_lab(session_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Lab session not found")

    if lab.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    success = await lab_manager.delete_lab(session_id)
    return {"success": success}
