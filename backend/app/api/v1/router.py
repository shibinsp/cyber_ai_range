"""
API v1 Router - Combines all endpoint routers
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    dashboard,
    threats,
    simulations,
    ai,
    labs,
    assets,
    vulnerabilities,
    training,
    reports,
    alerts,
    websocket
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(threats.router)
api_router.include_router(simulations.router)
api_router.include_router(ai.router)

# New cyber range endpoints
api_router.include_router(labs.router, prefix="/labs", tags=["labs"])
api_router.include_router(assets.router, prefix="/assets", tags=["assets"])
api_router.include_router(vulnerabilities.router, prefix="/vulnerabilities", tags=["vulnerabilities"])
api_router.include_router(training.router, prefix="/training", tags=["training"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(websocket.router, tags=["websocket"])
