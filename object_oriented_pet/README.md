# 🎮 Pet RPG - Companion Manager

A Gradio-based pet management RPG game where you can create, feed, play with, and manage digital companions.

## Screenshots

### Pet Gallery

![Pet Gallery](imgs/pet-gallery.png)

### Create Companion

![Create Companion](imgs/create-companion.png)

### Interact with Pets

![Interact](imgs/interact.png)

### Inventory Management

![Inventory](imgs/inventory.png)

### Release Companion

![Release Companion](imgs/release-companion.png)

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager

### Installation & Run

```bash
# Install dependencies
make build

# Run the application
make run
```

The app will be available at `http://localhost:7860`

## Features

- 🐾 Create pets from 23 species
- 🍖 Feed pets to reduce hunger
- 🎮 Play with pets to increase happiness
- 📊 View pet status and statistics
- 🎒 Manage your companion inventory
- 💾 Persistent storage with SQLite

## Project Structure

- `app.py` - Gradio web interface
- `pet.py` - Pet class with behaviors
- `pet_inventory.py` - Inventory management
- `database.py` - SQLite persistence layer
