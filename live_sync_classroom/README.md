# Live-Sync Classroom

Real-time collaborative sticky note wall where multiple users can see updates instantly without refreshing. Built with FastAPI and WebSocket hub-spoke architecture.

## Features

- Real-time collaboration with instant updates
- Draggable sticky notes
- Color customization
- Live editing
- Simple HTML/CSS frontend

## Architecture

Uses a hub-spoke model where the FastAPI server (hub) manages all WebSocket connections and broadcasts messages to all connected clients (spokes).

```
Browser 1 (Spoke) ──┐
Browser 2 (Spoke) -----> Hub (FastAPI Server) ---> Broadcasts to all spokes
Browser 3 (Spoke) ──┘
```

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager

### Installation

```bash
make build
make run
```

The app will be available at `http://localhost:8000`

## Usage

1. Open `http://localhost:8000` in your browser
2. Click "Add New Note" to create a note
3. Edit notes by clicking and typing
4. Drag notes to move them
5. Use the color picker to change note colors
6. Click the × button to delete notes
7. Open multiple browser tabs to test collaboration

## Project Structure

```
live_sync_classroom/
├── server.py          # FastAPI server with WebSocket hub-spoke model
├── templates/
│   └── index.html     # HTML/CSS frontend
├── pyproject.toml     # Dependencies
├── Makefile           # Build commands
└── README.md
```

## Technical Details

- Backend: FastAPI with WebSocket support
- Frontend: Vanilla JavaScript
- Real-time: WebSocket protocol
- Storage: In-memory (notes reset on server restart)

## Makefile Commands

- `make build` - Install dependencies
- `make run` - Start the server
- `make format` - Format code with black
- `make clean` - Clean up cache files
