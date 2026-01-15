"""API Key Input Screen
Textual screen for entering Electricity Maps API key.
"""

from textual.app import App
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import (
    Header,
    Footer,
    Static,
    Input,
    Button,
    Label,
)
from textual.binding import Binding


class APIKeyScreen(App):
    """Screen for entering API key."""

    CSS = """
    Screen {
        background: $surface;
        align: center middle;
    }

    .container {
        width: 80;
        height: auto;
        margin: 5;
        padding: 2;
        border: solid $primary;
        background: $panel;
        align: center middle;
    }

    .title {
        text-align: center;
        text-style: bold;
        margin: 1;
        color: $accent;
    }

    .description {
        margin: 1;
        padding: 1;
    }

    .input-container {
        margin: 2;
    }

    .button-container {
        margin: 2;
        align: center middle;
    }

    #api-key-input {
        width: 100%;
    }

    .error {
        color: $error;
        margin: 1;
    }

    .info {
        color: $text-muted;
        margin: 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("ctrl+c", "quit", "Quit", priority=True),
        Binding("enter", "submit", "Submit", priority=True),
    ]

    def __init__(self):
        super().__init__()
        self.api_key = ""

    def compose(self):
        yield Header()
        with Container(classes="container"):
            yield Static(
                "🌱 Carbon-Aware Dashboard - API Key Setup",
                classes="title",
            )
            yield Static(
                "Enter your Electricity Maps API key to continue.\n\n"
                "If you don't have an API key, sign up for free at:\n"
                "https://app.electricitymaps.com/",
                classes="description",
            )
            with Vertical(classes="input-container"):
                yield Label("API Key:")
                yield Input(
                    placeholder="Enter your API key here...",
                    password=True,
                    id="api-key-input",
                )
                yield Static(
                    "💡 Your API key will be used to fetch carbon intensity data.",
                    classes="info",
                )
                yield Static(id="error-message", classes="error")
            with Horizontal(classes="button-container"):
                yield Button("Continue", variant="primary", id="submit-btn")
                yield Button("Quit", variant="default", id="quit-btn")
        yield Footer()

    def on_mount(self) -> None:
        """Focus the input when app mounts."""
        self.set_focus(self.query_one("#api-key-input", Input))

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key press in input."""
        if event.input.id == "api-key-input":
            self.action_submit()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "submit-btn":
            self.action_submit()
        elif event.button.id == "quit-btn":
            self.action_quit()

    def action_submit(self) -> None:
        """Submit the API key."""
        api_key_input = self.query_one("#api-key-input", Input)
        api_key = api_key_input.value.strip()

        if not api_key:
            error_widget = self.query_one("#error-message", Static)
            error_widget.update(
                "❌ API key cannot be empty. Please enter a valid API key."
            )
            return

        self.api_key = api_key
        self.exit(result=self.api_key)

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit(result=None)
