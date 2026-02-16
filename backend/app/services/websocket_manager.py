"""
WebSocket Manager for Real-time Updates
"""
from fastapi import WebSocket
from typing import List
import json
import logging

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and broadcasts"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket connection. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to client: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    async def send_device_update(self, device_id: int, status: str, data: dict = None):
        """Send device status update to all clients"""
        message = {
            "type": "device_update",
            "device_id": device_id,
            "status": status,
            "timestamp": data.get("timestamp") if data else None,
            "data": data or {}
        }
        await self.broadcast(message)
    
    async def send_alert(self, alert_data: dict):
        """Send new alert to all clients"""
        message = {
            "type": "alert",
            "data": alert_data
        }
        await self.broadcast(message)
    
    async def send_building_update(self, building_id: int, stats: dict):
        """Send building statistics update"""
        message = {
            "type": "building_update",
            "building_id": building_id,
            "stats": stats
        }
        await self.broadcast(message)
