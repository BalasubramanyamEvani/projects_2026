"""Utility functions for Carbon-Aware Dashboard
Handles all API calls and data processing.
"""

import requests
from datetime import datetime, timedelta, timezone


class APIError(Exception):
    """Base exception for API errors."""

    pass


class MissingAPIKeyError(APIError):
    """Raised when API key is not provided."""

    pass


class CarbonIntensityAPI:
    """Wrapper for Electricity Maps API to fetch carbon intensity data."""

    BASE_URL = "https://api.electricitymap.org/v3"

    def __init__(self, api_key: str):
        """Initialize API client."""
        if not api_key:
            raise MissingAPIKeyError(
                "API key is required. Set ELECTRICITY_MAPS_API_KEY environment variable or pass api_key parameter."
            )
        self.api_key = api_key
        self.headers = {"auth-token": self.api_key}

    def get_current_carbon_intensity(self, zone: str) -> dict:
        """Get current carbon intensity for a zone."""
        try:
            url = f"{self.BASE_URL}/carbon-intensity/latest"
            params = {"zone": zone}

            response = requests.get(
                url, params=params, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise APIError(f"Failed to fetch current carbon intensity: {e}") from e

    def get_forecast(self, zone: str) -> list[dict]:
        """Get carbon intensity forecast for a zone."""
        try:
            url = f"{self.BASE_URL}/carbon-intensity/forecast"
            params = {"zone": zone}

            response = requests.get(
                url, params=params, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            data = response.json()
            if isinstance(data, dict):
                if "forecast" in data:
                    return data["forecast"]
                elif "data" in data:
                    return data["data"]
            elif isinstance(data, list):
                return data
            return []
        except requests.exceptions.RequestException as e:
            raise APIError(f"Failed to fetch forecast: {e}") from e

    def get_zones(self) -> dict[str, dict]:
        """Get list of available zones with metadata."""
        try:
            url = f"{self.BASE_URL}/zones"
            response = requests.get(url, headers={}, timeout=10)
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise APIError("Invalid response format from zones API")
            return data
        except requests.exceptions.RequestException as e:
            raise APIError(f"Failed to fetch zones: {e}") from e


def find_optimal_times(forecast: list[dict], hours_ahead: int = 24) -> list[dict]:
    """Find optimal times (lowest carbon intensity) from forecast.

    Args:
        forecast: List of forecast data points
        hours_ahead: Number of hours to look ahead

    Returns:
        List of optimal time periods sorted by carbon intensity
    """
    if not forecast:
        return []

    now = datetime.utcnow().replace(tzinfo=timezone.utc)
    cutoff = now + timedelta(hours=hours_ahead)

    filtered = []
    for point in forecast:
        if isinstance(point, dict) and "datetime" in point:
            try:
                dt = datetime.fromisoformat(point["datetime"].replace("Z", "+00:00"))
                if dt <= cutoff:
                    filtered.append(
                        {
                            "datetime": dt,
                            "carbonIntensity": point.get(
                                "carbonIntensity", float("inf")
                            ),
                        }
                    )
            except (ValueError, AttributeError):
                continue

    filtered.sort(key=lambda x: x["carbonIntensity"])

    return filtered[:5]


def get_carbon_intensity_status(intensity: float) -> tuple[str, str, str]:
    """Get status information for carbon intensity value.

    Args:
        intensity: Carbon intensity in gCO2/kWh

    Returns:
        Tuple of (emoji, status_text, color)
    """
    if intensity < 100:
        return ("🟢", "Very Low", "green")
    elif intensity < 200:
        return ("🟡", "Low", "yellow")
    elif intensity < 300:
        return ("🟠", "Moderate", "orange1")
    elif intensity < 500:
        return ("🔴", "High", "red")
    else:
        return ("⚫", "Very High", "bright_black")


def format_zone_name(zone_code: str, zones_data: dict) -> str:
    """Format zone code into a readable name.

    Args:
        zone_code: Zone code (e.g., 'US-CAL-CISO')
        zones_data: Zones metadata dictionary

    Returns:
        Formatted zone name
    """
    if zone_code in zones_data:
        zone_info = zones_data[zone_code]
        if "zoneName" in zone_info:
            return f"{zone_code} - {zone_info['zoneName']}"
        elif "countryName" in zone_info:
            return f"{zone_code} - {zone_info['countryName']}"

    return zone_code
