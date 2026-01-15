# Live-Sync Classroom

Real-time collaborative sticky note wall where multiple users can see updates instantly without refreshing. Built with FastAPI and WebSocket hub-spoke architecture.

![UI Screenshot](imgs/ui.png)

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
├── imgs/
│   └── ui.png         # UI screenshot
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

## ServerLogs

```bash
➜  live_sync_classroom git:(main) make run
uv run python server.py
2026-01-15 04:32:06,941 - __main__ - INFO - Starting Live-Sync Classroom server (FastAPI Hub-Spoke Model)
2026-01-15 04:32:06,941 - __main__ - INFO - Open http://localhost:8000 in your browser
2026-01-15 04:32:06,941 - __main__ - INFO - Open multiple tabs to see real-time collaboration
2026-01-15 04:32:06,941 - __main__ - INFO - Hub managing all WebSocket connections (spokes)
INFO:     Started server process [29196]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     127.0.0.1:63166 - "GET / HTTP/1.1" 200 OK
INFO:     ('127.0.0.1', 63170) - "WebSocket /ws" [accepted]
2026-01-15 04:32:14,707 - __main__ - INFO - New connection (spoke) added. Total: 1
INFO:     connection open
INFO:     127.0.0.1:63168 - "GET / HTTP/1.1" 200 OK
INFO:     ('127.0.0.1', 63174) - "WebSocket /ws" [accepted]
2026-01-15 04:32:28,061 - __main__ - INFO - New connection (spoke) added. Total: 2
INFO:     connection open
```
