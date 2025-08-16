from fastapi import WebSocket
from typing import List, Dict, Any
import json
import asyncio
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_info: Dict[WebSocket, Dict[str, Any]] = {}
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_info[websocket] = {
            "connected_at": datetime.utcnow(),
            "client_info": {}
        }
        logger.info(f"WebSocket connection established. Total connections: {len(self.active_connections)}")
        
        # Send welcome message
        await self.send_personal_message(websocket, {
            "type": "connection_established",
            "message": "Connected to AI Challenge 2025 System",
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            del self.connection_info[websocket]
            logger.info(f"WebSocket connection closed. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send message to specific client"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        """Broadcast message to all connected clients"""
        if not self.active_connections:
            return
        
        disconnected = []
        for websocket in self.active_connections:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.append(websocket)
        
        # Remove disconnected clients
        for websocket in disconnected:
            self.disconnect(websocket)
    
    async def broadcast_log(self, level: str, message: str, component: str = "system"):
        """Broadcast system log to all clients"""
        log_message = {
            "type": "system_log",
            "level": level,
            "message": message,
            "component": component,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast(json.dumps(log_message))
    
    async def broadcast_progress(self, query_id: int, progress: float, status: str, details: str = ""):
        """Broadcast query processing progress"""
        progress_message = {
            "type": "query_progress",
            "query_id": query_id,
            "progress": progress,
            "status": status,
            "details": details,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast(json.dumps(progress_message))
    
    async def broadcast_query_result(self, query_id: int, result: Dict[str, Any]):
        """Broadcast query completion result"""
        result_message = {
            "type": "query_result",
            "query_id": query_id,
            "result": result,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast(json.dumps(result_message))
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_connection_info(self) -> List[Dict[str, Any]]:
        """Get information about all active connections"""
        return [
            {
                "connected_at": info["connected_at"].isoformat(),
                "client_info": info["client_info"]
            }
            for info in self.connection_info.values()
        ] 