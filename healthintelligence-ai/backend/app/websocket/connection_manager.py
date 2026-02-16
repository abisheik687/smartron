"""
HealthIntelligence AI - WebSocket Connection Manager
"""

from fastapi import WebSocket
from typing import Dict, List, Set
import structlog

logger = structlog.get_logger()


class ConnectionManager:
    """Manage WebSocket connections for real-time updates"""
    
    def __init__(self):
        # General connections by client ID
        self.active_connections: Dict[str, WebSocket] = {}
        # Patient-specific connections
        self.patient_connections: Dict[int, Set[WebSocket]] = {}
        # Room-based connections (for provider groups, etc.)
        self.rooms: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Connect a client"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info("Client connected", client_id=client_id)
    
    def disconnect(self, client_id: str):
        """Disconnect a client"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info("Client disconnected", client_id=client_id)
    
    async def connect_to_patient(self, websocket: WebSocket, patient_id: int):
        """Connect a WebSocket to monitor a specific patient"""
        await websocket.accept()
        if patient_id not in self.patient_connections:
            self.patient_connections[patient_id] = set()
        self.patient_connections[patient_id].add(websocket)
        logger.info("WebSocket connected to patient", patient_id=patient_id)
    
    def disconnect_from_patient(self, websocket: WebSocket, patient_id: int):
        """Disconnect a WebSocket from a patient"""
        if patient_id in self.patient_connections:
            self.patient_connections[patient_id].discard(websocket)
            if not self.patient_connections[patient_id]:
                del self.patient_connections[patient_id]
        logger.info("WebSocket disconnected from patient", patient_id=patient_id)
    
    async def send_personal_message(self, message: str, client_id: str):
        """Send message to a specific client"""
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)
    
    async def broadcast_to_patient(self, patient_id: int, message: dict):
        """Broadcast message to all connections monitoring a patient"""
        if patient_id in self.patient_connections:
            disconnected = []
            for connection in self.patient_connections[patient_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            # Clean up disconnected clients
            for conn in disconnected:
                self.patient_connections[patient_id].discard(conn)
    
    async def broadcast_to_room(self, room: str, message: dict):
        """Broadcast message to a room"""
        if room in self.rooms:
            disconnected = []
            for connection in self.rooms[room]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            for conn in disconnected:
                self.rooms[room].discard(conn)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(client_id)
        
        for client_id in disconnected:
            self.disconnect(client_id)
    
    def get_connection_stats(self) -> dict:
        """Get connection statistics"""
        return {
            "total_connections": len(self.active_connections),
            "monitored_patients": len(self.patient_connections),
            "total_patient_connections": sum(
                len(conns) for conns in self.patient_connections.values()
            ),
            "rooms": len(self.rooms),
        }
