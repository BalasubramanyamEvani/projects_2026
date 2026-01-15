# 🌱 Carbon-Aware Dashboard

A Textual-based terminal UI for monitoring carbon intensity of electricity grids and optimizing when to run computationally intensive tasks.

![Dashboard](imgs/tui-1.png)

## Features

- 📊 Real-time carbon intensity for any electricity zone
- 🔮 24-hour forecast with color-coded bar chart
- ⏰ Optimal task scheduling recommendations
- 🌍 ListView selector with all available zones worldwide
- ⌨️ Keyboard shortcuts: `r` to refresh, `q` to quit

## Installation

```bash
cd green_cloud_monitor
uv sync
```

> **Note**: An API key is required. You'll be prompted to enter it when you launch the application. Sign up at [Electricity Maps](https://app.electricitymaps.com/) for free API access.

![API Key Setup](imgs/api-key-setup.png)

## Usage

```bash
# Default zone (US-CAL-CISO) with 5-minute polling
uv run python main.py

# Specify zone and polling interval (in minutes)
uv run python main.py GB 10
```

**Arguments:**

- `zone`: Electricity zone code (default: `US-CAL-CISO`)
- `poll_interval_minutes`: Auto-refresh interval (default: `5`)

## Dashboard

- **Left Panel**: Zone selector (ListView)
- **Right Panel**: Zone metadata, 24-hour forecast bar chart (UTC), top 5 optimal times

**Controls:** Select zone from ListView, `r`/`ctrl+r` to refresh, `q` to quit

![Dashboard View](imgs/tui-2.png)

## Carbon Intensity Levels

- 🟢 Very Low: < 100 gCO₂/kWh
- 🟡 Low: 100-200 gCO₂/kWh
- 🟠 Moderate: 200-300 gCO₂/kWh
- 🔴 High: 300-500 gCO₂/kWh
- ⚫ Very High: > 500 gCO₂/kWh

## Common Zone Codes

- `US-CAL-CISO` - California, USA
- `US-NY-NYIS` - New York, USA
- `GB` - Great Britain
- `FR` - France
- `DE` - Germany
- `CA-ON` - Ontario, Canada
- `AU-VIC` - Victoria, Australia

## Development

```bash
make format   # Format code with black
make run      # Run the dashboard
make build    # Install dependencies
make clean    # Remove cache files
```

## API Integration

Uses the [Electricity Maps API](https://app.electricitymaps.com/) for real-time carbon intensity, 24+ hour forecasts, and zone metadata.
