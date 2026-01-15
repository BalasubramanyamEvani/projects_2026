"""Carbon-Aware Dashboard - Main Entry Point
Launches the Textual-based dashboard application with API key prompt.
"""

from api_key_screen import APIKeyScreen
from dashboard_app import CarbonDashboard
from utils import MissingAPIKeyError
import sys


def main():
    """Main entry point."""
    zone = sys.argv[1] if len(sys.argv) > 1 else "US-CAL-CISO"

    poll_interval_minutes = 5
    if len(sys.argv) > 2:
        try:
            poll_interval_minutes = int(sys.argv[2])
        except ValueError:
            print(f"Invalid poll interval: {sys.argv[2]}. Using default: 5 minutes")
            poll_interval_minutes = 5

    poll_interval_seconds = poll_interval_minutes * 60

    api_key_screen = APIKeyScreen()
    api_key = api_key_screen.run()

    if api_key is None:
        print("Exiting...")
        sys.exit(0)

    try:
        app = CarbonDashboard(
            zone=zone, api_key=api_key, poll_interval=poll_interval_seconds
        )
        app.run()
    except MissingAPIKeyError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
