from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from rich.table import Table
import time
from datetime import datetime

class EnterpriseUI:
    def __init__(self):
        self.console = Console()
        self.layout = Layout()
        self.gpt_logs = []
        self.hex_logs = []
        self._setup_layout()

    def _setup_layout(self):
        self.layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3),
        )
        self.layout["body"].split_row(
            Layout(name="gpt_panel", ratio=1),
            Layout(name="hex_panel", ratio=1),
        )

    def update_header(self, title="BLK-HAT AUTONOMOUS PEN-TESTER"):
        self.layout["header"].update(
            Panel(
                Text(title, justify="center", style="bold magenta"),
                border_style="bright_blue"
            )
        )

    def add_gpt_log(self, message, sender="AI"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = "cyan" if sender == "AI" else "green"
        self.gpt_logs.append(f"[{timestamp}] [{color}]{sender}[/]: {message}")
        if len(self.gpt_logs) > 20:
            self.gpt_logs.pop(0)
        self._refresh_gpt()

    def add_hex_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.hex_logs.append(f"[{timestamp}] [yellow]SYS[/]: {message}")
        if len(self.hex_logs) > 20:
            self.hex_logs.pop(0)
        self._refresh_hex()

    def _refresh_gpt(self):
        content = "\n".join(self.gpt_logs)
        self.layout["gpt_panel"].update(
            Panel(content, title="GPT4All Agent", border_style="cyan")
        )

    def _refresh_hex(self):
        content = "\n".join(self.hex_logs)
        self.layout["hex_panel"].update(
            Panel(content, title="HexStrike Logs", border_style="yellow")
        )

    def update_footer(self, message="Ready"):
        self.layout["footer"].update(
            Panel(Text(message, justify="center"), border_style="bright_blue")
        )

    def render(self):
        return self.layout

if __name__ == "__main__":
    ui = EnterpriseUI()
    ui.update_header()
    ui.add_gpt_log("Hello operator.")
    ui.add_hex_log("Server initialized.")
    with Live(ui.render(), refresh_per_second=4):
        time.sleep(2)
        ui.add_gpt_log("Starting recon...")
        ui.add_hex_log("Nmap scan started on 127.0.0.1")
        time.sleep(2)
