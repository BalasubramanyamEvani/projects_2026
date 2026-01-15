.PHONY: install run clean format help

help:
	@echo "Carbon-Aware Dashboard - Makefile Commands"
	@echo ""
	@echo "  make install  - Install dependencies using uv"
	@echo "  make run      - Run the Textual dashboard"
	@echo "  make format   - Format code with black"
	@echo "  make clean    - Remove cache files"
	@echo ""
	@echo "Note: Requires ELECTRICITY_MAPS_API_KEY environment variable"

build:
	uv sync

run:
	uv run python main.py

format:
	uv run black .

clean:
	rm -rf __pycache__ *.pyc .venv
