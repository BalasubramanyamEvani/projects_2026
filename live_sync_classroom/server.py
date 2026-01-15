#!/usr/bin/env python3
"""Live-Sync Classroom Server
FastAPI WebSocket server with hub-spoke model for real-time collaborative sticky notes
"""

from dataclasses import dataclass, asdict
from enum import Enum
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
import logging
import uuid
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI()


class MessageType(str, Enum):
    """Enumeration of WebSocket message types"""

    # Client to server messages
    CREATE_NOTE = "create_note"
    UPDATE_NOTE = "update_note"
    DELETE_NOTE = "delete_note"

    # Server to client messages
    ALL_NOTES = "all_notes"
    NOTE_CREATED = "note_created"
    NOTE_UPDATED = "note_updated"
    NOTE_DELETED = "note_deleted"


@dataclass
class StickyNote:
    """Represents a sticky note on the canvas"""

    id: str
    text: str
    x: int
    y: int
    color: str
    timestamp: str

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


# Hub: Central connection manager
class ConnectionManager:
    """Hub that manages all WebSocket connections (spokes)"""

    def __init__(self):
        # Set of all active WebSocket connections (spokes)
        self.active_connections: set[WebSocket] = set()
        # Store all sticky notes in memory
        self.sticky_notes: dict[str, StickyNote] = {}

    async def connect(self, websocket: WebSocket):
        """Add a new connection (spoke) to the hub"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(
            "New connection (spoke) added. Total: %d", len(self.active_connections)
        )

    def disconnect(self, websocket: WebSocket):
        """Remove a connection (spoke) from the hub"""
        self.active_connections.discard(websocket)
        logger.info(
            "Connection (spoke) removed. Total: %d", len(self.active_connections)
        )

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to a specific connection (spoke)"""
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """Hub broadcasts message to all connected spokes"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning("Failed to send message to connection: %s", e)
                disconnected.add(connection)

        # Clean up disconnected connections
        for conn in disconnected:
            self.disconnect(conn)


# Create the hub
manager = ConnectionManager()


@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the main HTML page"""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint - each client connects here as a spoke
    Hub manages all spokes and broadcasts messages
    """
    # Connect this spoke to the hub
    await manager.connect(websocket)

    try:
        # Send all existing notes to the new connection
        if manager.sticky_notes:
            await manager.send_personal_message(
                {
                    "type": MessageType.ALL_NOTES.value,
                    "notes": [note.to_dict() for note in manager.sticky_notes.values()],
                },
                websocket,
            )

        # Listen for messages from this spoke
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            if message["type"] == MessageType.CREATE_NOTE.value:
                note_id = str(uuid.uuid4())
                note = StickyNote(
                    id=note_id,
                    text=message.get("text", ""),
                    x=message.get("x", 100),
                    y=message.get("y", 100),
                    color=message.get("color", "#ffeb3b"),
                    timestamp=datetime.now().isoformat(),
                )
                manager.sticky_notes[note_id] = note

                # Hub broadcasts to all spokes
                await manager.broadcast(
                    {"type": MessageType.NOTE_CREATED.value, "note": note.to_dict()}
                )

            elif message["type"] == MessageType.UPDATE_NOTE.value:
                note_id = message.get("id")
                if note_id in manager.sticky_notes:
                    note = manager.sticky_notes[note_id]
                    # Update the note
                    if "text" in message:
                        note.text = message["text"]
                    if "x" in message:
                        note.x = message["x"]
                    if "y" in message:
                        note.y = message["y"]
                    if "color" in message:
                        note.color = message["color"]

                    note.timestamp = datetime.now().isoformat()

                    # Hub broadcasts to all spokes
                    await manager.broadcast(
                        {"type": MessageType.NOTE_UPDATED.value, "note": note.to_dict()}
                    )

            elif message["type"] == MessageType.DELETE_NOTE.value:
                note_id = message.get("id")
                if note_id in manager.sticky_notes:
                    del manager.sticky_notes[note_id]
                    # Hub broadcasts to all spokes
                    await manager.broadcast(
                        {"type": MessageType.NOTE_DELETED.value, "id": note_id}
                    )

    except WebSocketDisconnect:
        # Remove this spoke from the hub
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting Live-Sync Classroom server (FastAPI Hub-Spoke Model)")
    logger.info("Open http://localhost:8000 in your browser")
    logger.info("Open multiple tabs to see real-time collaboration")
    logger.info("Hub managing all WebSocket connections (spokes)")
    uvicorn.run(app, host="0.0.0.0", port=8000)
