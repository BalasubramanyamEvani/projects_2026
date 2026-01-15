.PHONY: build run clean format help

help:
	@echo "Live-Sync Classroom - Makefile Commands"
	@echo ""
	@echo "  make build   - Install dependencies using uv"
	@echo "  make run     - Run the FastAPI server"
	@echo "  make format  - Format code with black"
	@echo "  make clean   - Remove cache files and virtual environment"

build:
	uv sync

run:
	uv run python server.py

format:
	uv run black .

clean:
	rm -rf .venv
	rm -rf __pycache__
	rm -rf __pycache__

