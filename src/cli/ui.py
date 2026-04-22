from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from typing import Optional

console = Console()

def print_response(response: str) -> None:
    """Prints the bot's response using rich.console with a styled panel.

    Args:
        response: The string content of the response to display.
    """
    console.print(Panel(response, title="RHEL SME", border_style="blue"))

def ask_query(prompt_text: str = "Query") -> str:
    """Prompt helper using rich.prompt with customizable text.

    Args:
        prompt_text: The label displayed to the user. Defaults to "Query".

    Returns:
        The string entered by the user.
    """
    return Prompt.ask(f"[bold green]{prompt_text}[/bold green]")
