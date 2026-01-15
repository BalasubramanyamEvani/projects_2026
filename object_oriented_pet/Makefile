.PHONY: build run clean format help

help:
	@echo "Object-Oriented Pet - Makefile Commands"
	@echo ""
	@echo "  make build   - Install dependencies using uv"
	@echo "  make run     - Run the pet application"
	@echo "  make format  - Format code with black"
	@echo "  make clean   - Remove cache files and database"

build:
	uv sync

run:
	uv run python app.py

format:
	uv run black .

clean:
	rm -rf .venv
	rm -f pets.db

