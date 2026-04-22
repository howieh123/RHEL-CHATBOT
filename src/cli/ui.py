from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.syntax import Syntax

console = Console()

def print_response(response: str):
    """Prints the bot's response using rich.console with syntax highlighting."""
    # Assuming markdown for the response; if it's code, we adjust logic.
    # For now, print as panel.
    console.print(Panel(response, title="RHEL SME", border_style="blue"))

def ask_query() -> str:
    """Prompt helper using rich.prompt."""
    return Prompt.ask("[bold green]Query[/bold green]")
