"""
WebSocket Connection Manager for Real-time Updates
"""
from typing import Dict, List, Set, Any, Optional
from fastapi import WebSocket
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import json


@dataclass
class Connection:
    """Represents a WebSocket connection"""
    websocket: WebSocket
    user_id: str
    channels: Set[str] = field(default_factory=set)
    connected_at: datetime = field(default_factory=datetime.utcnow)


class WebSocketManager:
    """
    Manages WebSocket connections for real-time updates

    Channels:
    - dashboard: Dashboard metrics updates
    - alerts: Security alert notifications
    - scans: Scan progress updates
    - simulations: Simulation status updates
    - ctf: CTF challenge updates
    - threats: Threat feed updates
    """

    def __init__(self):
        self.connections: Dict[str, Connection] = {}
        self.channel_subscribers: Dict[str, Set[str]] = {
            "dashboard": set(),
            "alerts": set(),
            "scans": set(),
            "simulations": set(),
            "ctf": set(),
            "threats": set(),
            "labs": set(),
        }

    async def connect(
        self,
        websocket: WebSocket,
        user_id: str,
        channels: List[str] = None
    ) -> str:
        """Accept a new WebSocket connection"""
        await websocket.accept()

        # Generate connection ID
        conn_id = f"{user_id}_{datetime.utcnow().timestamp()}"

        # Create connection
        connection = Connection(
            websocket=websocket,
            user_id=user_id,
            channels=set(channels or ["dashboard"])
        )

        self.connections[conn_id] = connection

        # Subscribe to channels
        for channel in connection.channels:
            if channel in self.channel_subscribers:
                self.channel_subscribers[channel].add(conn_id)

        # Send welcome message
        await self.send_to_connection(conn_id, {
            "type": "connected",
            "connection_id": conn_id,
            "channels": list(connection.channels),
            "timestamp": datetime.utcnow().isoformat()
        })

        return conn_id

    def disconnect(self, conn_id: str):
        """Remove a WebSocket connection"""
        if conn_id in self.connections:
            connection = self.connections[conn_id]

            # Unsubscribe from channels
            for channel in connection.channels:
                if channel in self.channel_subscribers:
                    self.channel_subscribers[channel].discard(conn_id)

            del self.connections[conn_id]

    async def subscribe(self, conn_id: str, channel: str):
        """Subscribe a connection to a channel"""
        if conn_id in self.connections and channel in self.channel_subscribers:
            self.connections[conn_id].channels.add(channel)
            self.channel_subscribers[channel].add(conn_id)

            await self.send_to_connection(conn_id, {
                "type": "subscribed",
                "channel": channel,
                "timestamp": datetime.utcnow().isoformat()
            })

    async def unsubscribe(self, conn_id: str, channel: str):
        """Unsubscribe a connection from a channel"""
        if conn_id in self.connections and channel in self.channel_subscribers:
            self.connections[conn_id].channels.discard(channel)
            self.channel_subscribers[channel].discard(conn_id)

            await self.send_to_connection(conn_id, {
                "type": "unsubscribed",
                "channel": channel,
                "timestamp": datetime.utcnow().isoformat()
            })

    async def send_to_connection(self, conn_id: str, message: dict):
        """Send a message to a specific connection"""
        if conn_id in self.connections:
            try:
                await self.connections[conn_id].websocket.send_json(message)
            except Exception:
                self.disconnect(conn_id)

    async def send_to_user(self, user_id: str, message: dict):
        """Send a message to all connections of a user"""
        for conn_id, connection in list(self.connections.items()):
            if connection.user_id == user_id:
                await self.send_to_connection(conn_id, message)

    async def broadcast_to_channel(self, channel: str, message: dict):
        """Broadcast a message to all subscribers of a channel"""
        if channel not in self.channel_subscribers:
            return

        message["channel"] = channel
        message["timestamp"] = datetime.utcnow().isoformat()

        for conn_id in list(self.channel_subscribers[channel]):
            await self.send_to_connection(conn_id, message)

    async def broadcast_all(self, message: dict):
        """Broadcast a message to all connections"""
        message["timestamp"] = datetime.utcnow().isoformat()

        for conn_id in list(self.connections.keys()):
            await self.send_to_connection(conn_id, message)

    def get_connection_count(self) -> int:
        """Get the number of active connections"""
        return len(self.connections)

    def get_channel_subscribers_count(self, channel: str) -> int:
        """Get the number of subscribers for a channel"""
        return len(self.channel_subscribers.get(channel, set()))

    def get_stats(self) -> dict:
        """Get WebSocket statistics"""
        return {
            "total_connections": len(self.connections),
            "channels": {
                channel: len(subscribers)
                for channel, subscribers in self.channel_subscribers.items()
            },
            "users": len(set(c.user_id for c in self.connections.values()))
        }


# Global WebSocket manager instance
ws_manager = WebSocketManager()


# Event broadcaster functions for use by other services
async def broadcast_alert(alert: dict):
    """Broadcast a new alert to all alert channel subscribers"""
    await ws_manager.broadcast_to_channel("alerts", {
        "type": "new_alert",
        "data": alert
    })


async def broadcast_scan_progress(scan_id: str, progress: int, status: str, results: dict = None):
    """Broadcast scan progress update"""
    await ws_manager.broadcast_to_channel("scans", {
        "type": "scan_progress",
        "data": {
            "scan_id": scan_id,
            "progress": progress,
            "status": status,
            "results": results
        }
    })


async def broadcast_simulation_update(simulation_id: str, status: str, step: dict = None):
    """Broadcast simulation status update"""
    await ws_manager.broadcast_to_channel("simulations", {
        "type": "simulation_update",
        "data": {
            "simulation_id": simulation_id,
            "status": status,
            "step": step
        }
    })


async def broadcast_ctf_update(event_type: str, data: dict):
    """Broadcast CTF event (new solve, leaderboard update, etc.)"""
    await ws_manager.broadcast_to_channel("ctf", {
        "type": f"ctf_{event_type}",
        "data": data
    })


async def broadcast_threat(threat: dict):
    """Broadcast a new threat to all threat channel subscribers"""
    await ws_manager.broadcast_to_channel("threats", {
        "type": "new_threat",
        "data": threat
    })


async def broadcast_lab_update(lab_id: str, status: str, output: str = None):
    """Broadcast lab status update"""
    await ws_manager.broadcast_to_channel("labs", {
        "type": "lab_update",
        "data": {
            "lab_id": lab_id,
            "status": status,
            "output": output
        }
    })


async def broadcast_metrics_update(metrics: dict):
    """Broadcast dashboard metrics update"""
    await ws_manager.broadcast_to_channel("dashboard", {
        "type": "metrics_update",
        "data": metrics
    })
