import sys
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from typing import Optional

console = Console()

def print_response(response: str) -> None:
    """Prints the bot's response using rich.console with a styled panel."""
    console.print(Panel(response, title="RHEL SME", border_style="blue"))

def ask_query(prompt_text: str = "Query") -> Optional[str]:
    """Prompt helper using rich.prompt with customizable text, handling interrupts."""
    try:
        return Prompt.ask(f"[bold green]{prompt_text}[/bold green]")
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupt received. Exiting...[/yellow]")
        sys.exit(0)
