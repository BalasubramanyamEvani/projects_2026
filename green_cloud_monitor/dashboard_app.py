"""Textual-based Carbon-Aware Dashboard
A rich terminal UI for monitoring carbon intensity and optimizing task scheduling.
"""

from textual.app import App
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header,
    Footer,
    Static,
    Label,
    ListView,
    ListItem,
)
from textual.binding import Binding
from datetime import datetime, timedelta, timezone
import asyncio
from utils import (
    CarbonIntensityAPI,
    find_optimal_times,
    get_carbon_intensity_status,
    format_zone_name,
    APIError,
    MissingAPIKeyError,
)


class CarbonDashboard(App):
    """Main Textual application for Carbon-Aware Dashboard."""

    CSS = """
    Screen {
        background: $surface;
    }

    .dashboard-title {
        text-align: center;
        padding: 1;
        background: $primary;
        color: $text;
        text-style: bold;
    }

    .main-layout {
        height: 1fr;
        margin: 1;
    }

    .side-panel {
        width: 35;
        min-width: 30;
        max-width: 40;
        height: 1fr;
        border: solid $primary;
        padding: 1;
        background: $panel;
    }

    .main-panel {
        width: 1fr;
        height: 1fr;
        border: solid $primary;
        padding: 1;
        background: $surface;
        overflow-y: auto;
    }

    .panel-title {
        text-style: bold;
        padding: 1;
        margin: 1 0;
        color: $accent;
        border-bottom: solid $primary;
        height: auto;
        min-height: 5;
    }

    .filter-label {
        text-style: bold;
        margin: 1 0;
        color: $text;
    }

    .current-zone {
        margin: 1 0;
        padding: 1;
        border: solid $primary;
        background: $surface;
        text-style: bold;
    }

    .zone-list {
        height: 1fr;
        border: solid $primary;
        background: $panel;
    }

    ListView {
        height: 1fr;
    }

    ListItem {
        padding: 1;
    }

    ListItem.--highlight {
        background: $accent;
    }

    .forecast-container {
        height: 1fr;
        margin: 1 0;
        overflow-y: auto;
    }

    .forecast-content {
        padding: 1;
        margin: 1 0;
        border: solid $primary;
        background: $panel;
        height: auto;
        min-height: 10;
    }

    .optimal-content {
        padding: 1;
        margin: 1 0;
        border: solid $primary;
        background: $panel;
        height: auto;
        min-height: 5;
    }

    #forecast-chart {
        height: auto;
        min-height: 10;
        width: 100%;
    }

    """

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("r", "refresh", "Refresh Data", priority=True),
        Binding("ctrl+r", "refresh", "Refresh Data", priority=True),
    ]

    def __init__(self, zone: str, api_key: str, poll_interval: int = 300):
        """Initialize the dashboard."""
        super().__init__()
        if not api_key:
            raise MissingAPIKeyError("API key is required.")

        self.zone = zone
        self.api = CarbonIntensityAPI(api_key)
        self.poll_interval = poll_interval
        self.forecast_data: list[dict] | None = None
        self.zones_data: dict | None = None
        self._poll_timer = None
        self.filtered_zone_options: list[tuple[str, str]] = []

    def compose(self):
        yield Header(show_clock=True)
        yield Static(
            "🌱 Carbon-Aware Dashboard - Make Your Code Greener!",
            classes="dashboard-title",
        )

        with Horizontal(classes="main-layout"):
            with Vertical(classes="side-panel"):
                yield Static("🔍 Zone Selection", classes="panel-title")
                yield Label("Zone:", classes="filter-label")
                yield Static(id="current-zone-display", classes="current-zone")
                yield ScrollableContainer(
                    ListView(id="zone-list", classes="zone-list"),
                )

            with Vertical(classes="main-panel"):
                yield Static("", id="panel-title", classes="panel-title")

                with ScrollableContainer(classes="forecast-container"):
                    yield Static(
                        "",
                        id="forecast-chart",
                        classes="forecast-content",
                    )
                    yield Static(
                        "",
                        id="optimal-times",
                        classes="optimal-content",
                    )

        yield Footer()

    async def on_mount(self) -> None:
        """Load data when app mounts."""
        await self.load_zones()
        self.update_current_zone_display()
        self.update_title_section()
        if self.zone and self.zone != "loading":
            await self.load_data()
            self._poll_timer = self.set_interval(
                self.poll_interval, self.action_refresh, name="poll"
            )

    async def load_zones(self) -> None:
        """Load available zones from API."""
        try:
            self.zones_data = await asyncio.to_thread(self.api.get_zones)

            zone_list = sorted(self.zones_data.keys())
            self.filtered_zone_options = [
                (format_zone_name(zone, self.zones_data), zone) for zone in zone_list
            ]

            zone_list_view = self.query_one("#zone-list", ListView)
            zone_list_view.clear()

            for name, zone_code in self.filtered_zone_options:
                item = ListItem(Static(f"{name}"), id=f"zone-{zone_code}")
                zone_list_view.append(item)

            if not self.zone or self.zone not in self.zones_data:
                if self.filtered_zone_options:
                    self.zone = self.filtered_zone_options[0][1]

            self.update_current_zone_display()
        except APIError as e:
            self.query_one("#current-zone-display", Static).update(
                f"❌ Failed to load zones: {e}"
            )

    async def load_data(self) -> None:
        """Load carbon intensity data from API."""
        if not self.zone or self.zone == "loading":
            return

        self.query_one("#forecast-chart", Static).update("⏳ Loading forecast...")
        self.query_one("#optimal-times", Static).update("⏳ Loading optimal times...")

        try:
            self.forecast_data = await asyncio.to_thread(
                self.api.get_forecast, self.zone
            )
            await self.update_display()
        except APIError as e:
            self.query_one("#forecast-chart", Static).update(f"❌ Error: {e}")
            self.query_one("#optimal-times", Static).update(f"❌ Error: {e}")

    def update_title_section(self) -> None:
        """Update the title section with metadata and unit information."""
        title_widget = self.query_one("#panel-title", Static)

        metadata_lines = ["[bold]📈 Forecast & Optimal Times[/bold]\n"]

        if self.zone and self.zones_data and self.zone in self.zones_data:
            zone_data = self.zones_data[self.zone]
            zone_name = zone_data.get("zoneName", self.zone)
            country = zone_data.get("countryCode", "")
            tier = zone_data.get("tier", "")
            metadata_lines.append(
                f"🌍 Zone: [bold]{self.zone}[/bold] - {zone_name} | "
                f"{country} | {tier}"
            )
        else:
            metadata_lines.append(f"🌍 Zone: [bold]{self.zone or 'Not selected'}[/bold]")

        metadata_lines.append(
            "\n[bold]📚 Units:[/bold] gCO₂/kWh = grams of CO₂ per kilowatt-hour | "
            "Lower values = cleaner energy"
        )

        metadata_lines.append(
            "[bold]Levels:[/bold] 🟢 <100 Very Low | 🟡 100-200 Low | "
            "🟠 200-300 Moderate | 🔴 300-500 High | ⚫ >500 Very High"
        )

        title_widget.update("\n".join(metadata_lines))

    async def update_display(self) -> None:
        """Update all display widgets with current data."""
        self.update_title_section()

        forecast_widget = self.query_one("#forecast-chart", Static)
        if not self.forecast_data:
            forecast_widget.update("⚠️ No forecast data available")
            return

        now = datetime.utcnow().replace(tzinfo=timezone.utc)
        cutoff = now + timedelta(hours=24)
        values = []
        labels = []

        forecast_list = self.forecast_data
        if isinstance(forecast_list, dict):
            if "forecast" in forecast_list:
                forecast_list = forecast_list["forecast"]
            elif "data" in forecast_list:
                forecast_list = forecast_list["data"]
            else:
                forecast_list = []

        if not isinstance(forecast_list, list):
            forecast_widget.update("⚠️ Invalid forecast data format")
            return

        for point in forecast_list:
            if isinstance(point, dict) and "datetime" in point:
                try:
                    dt = datetime.fromisoformat(
                        point["datetime"].replace("Z", "+00:00")
                    )
                    if dt <= cutoff:
                        values.append(point.get("carbonIntensity", 0))
                        labels.append(dt.strftime("%H:%M UTC"))
                except (ValueError, AttributeError):
                    continue

        if not values:
            forecast_widget.update("⚠️ No forecast data available for next 24 hours")
            return

        min_val = min(values)
        max_val = max(values)
        min_idx = values.index(min_val)
        max_idx = values.index(max_val)

        chart_lines = ["[bold]📈 24-Hour Forecast (UTC)[/bold]\n\n"]

        bar_width = 50

        for i, val in enumerate(values):
            bar_length = int((val / max_val) * bar_width) if max_val > 0 else 0
            emoji, status, color = get_carbon_intensity_status(val)
            bar = "█" * bar_length

            chart_lines.append(
                f"{labels[i]}: [{color}]{bar}[/{color}] {val:.0f} gCO₂/kWh {emoji} {status}"
            )

        chart_text = (
            "\n".join(chart_lines)
            + f"\n\n[bold]📉 Min:[/bold] {min_val:.0f} gCO₂/kWh at {labels[min_idx]}"
            + f"\n[bold]📈 Max:[/bold] {max_val:.0f} gCO₂/kWh at {labels[max_idx]}"
        )

        forecast_widget.update(chart_text)

        optimal_widget = self.query_one("#optimal-times", Static)
        if self.forecast_data:
            optimal_times = find_optimal_times(self.forecast_data, hours_ahead=24)
            if optimal_times:
                times_text = ["[bold]⏰ Optimal Times for Heavy Tasks (UTC)[/bold]\n"]
                for i, period in enumerate(optimal_times, 1):
                    dt = period["datetime"]
                    intensity = period["carbonIntensity"]
                    time_str = dt.strftime("%Y-%m-%d %H:%M UTC")
                    emoji, status, _ = get_carbon_intensity_status(intensity)

                    times_text.append(
                        f"{i}. {time_str} - "
                        f"{intensity:.0f} gCO₂/kWh {emoji} {status}"
                    )
                optimal_widget.update("\n".join(times_text))
            else:
                optimal_widget.update("⚠️ No optimal times available")
        else:
            optimal_widget.update("⚠️ No forecast data available")

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Handle zone selection from ListView."""
        if event.list_view.id == "zone-list":
            item_id = event.item.id if hasattr(event.item, "id") else None
            if item_id and item_id.startswith("zone-"):
                zone_code = item_id.replace("zone-", "")
                if zone_code and zone_code != self.zone:
                    self.zone = zone_code
                    self.update_current_zone_display()
                    self.app.call_later(self.load_data)

    def update_current_zone_display(self) -> None:
        """Update the current zone display."""
        current_zone_widget = self.query_one("#current-zone-display", Static)
        if self.zone and self.zones_data and self.zone in self.zones_data:
            zone_name = format_zone_name(self.zone, self.zones_data)
            current_zone_widget.update(f"Current: {zone_name}")
        else:
            current_zone_widget.update(f"Current: {self.zone or 'None'}")

    async def action_refresh(self) -> None:
        """Refresh data from API."""
        await self.load_data()

    def action_quit(self) -> None:
        """Quit the application."""
        if self._poll_timer:
            self._poll_timer.stop()
        self.exit()
