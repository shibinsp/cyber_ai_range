"""
WebSocket Endpoints for Real-time Communication
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional, List
from datetime import datetime
import asyncio
import json

from app.services.websocket_manager import ws_manager

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None),
    channels: Optional[str] = Query("dashboard")
):
    """
    Main WebSocket endpoint for real-time updates

    Query Parameters:
    - token: Authentication token (optional for now)
    - channels: Comma-separated list of channels to subscribe to
      Available channels: dashboard, alerts, scans, simulations, ctf, threats, labs

    Message Types:
    - subscribe: Subscribe to a channel {"action": "subscribe", "channel": "alerts"}
    - unsubscribe: Unsubscribe from a channel {"action": "unsubscribe", "channel": "alerts"}
    - ping: Keep-alive {"action": "ping"}
    """
    # Parse channels
    channel_list = [c.strip() for c in channels.split(",") if c.strip()]

    # For now, use a simple user ID (in production, verify token)
    user_id = token or "anonymous"

    # Connect
    conn_id = await ws_manager.connect(websocket, user_id, channel_list)

    try:
        while True:
            # Wait for messages from client
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                action = message.get("action")

                if action == "subscribe":
                    channel = message.get("channel")
                    if channel:
                        await ws_manager.subscribe(conn_id, channel)

                elif action == "unsubscribe":
                    channel = message.get("channel")
                    if channel:
                        await ws_manager.unsubscribe(conn_id, channel)

                elif action == "ping":
                    await ws_manager.send_to_connection(conn_id, {
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat()
                    })

                elif action == "get_stats":
                    stats = ws_manager.get_stats()
                    await ws_manager.send_to_connection(conn_id, {
                        "type": "stats",
                        "data": stats
                    })

            except json.JSONDecodeError:
                await ws_manager.send_to_connection(conn_id, {
                    "type": "error",
                    "message": "Invalid JSON message"
                })

    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/alerts")
async def alerts_websocket(websocket: WebSocket, token: Optional[str] = Query(None)):
    """WebSocket endpoint specifically for alert updates"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["alerts"])

    try:
        while True:
            data = await websocket.receive_text()
            # Handle any client messages if needed
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/scans")
async def scans_websocket(websocket: WebSocket, token: Optional[str] = Query(None)):
    """WebSocket endpoint for scan progress updates"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["scans"])

    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/simulations/{simulation_id}")
async def simulation_websocket(
    websocket: WebSocket,
    simulation_id: str,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for specific simulation updates"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["simulations"])

    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/labs/{lab_id}")
async def lab_websocket(
    websocket: WebSocket,
    lab_id: str,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for lab session updates"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["labs"])

    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/ctf")
async def ctf_websocket(websocket: WebSocket, token: Optional[str] = Query(None)):
    """WebSocket endpoint for CTF updates (leaderboard, solves)"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["ctf"])

    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)


@router.websocket("/ws/threats")
async def threats_websocket(websocket: WebSocket, token: Optional[str] = Query(None)):
    """WebSocket endpoint for threat feed updates"""
    user_id = token or "anonymous"
    conn_id = await ws_manager.connect(websocket, user_id, ["threats"])

    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(conn_id)
