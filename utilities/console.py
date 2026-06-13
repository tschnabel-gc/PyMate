from __future__ import annotations

from collections.abc import Iterable
import os

from InquirerPy import inquirer
from rich.console import Console as RichConsole
from rich.markdown import Markdown
from rich.rule import Rule
from rich.table import Table

from models.memory_item import MemoryItem


class Console:
    """Reusable Rich and InquirerPy based console facade."""

    def __init__(self) -> None:
        self._console = RichConsole()

    def show_title(self, title: str, subtitle: str | None = None) -> None:
        self._console.print(Rule(f"[bold cyan]{title}[/bold cyan]", style="cyan"))
        if subtitle:
            self._console.print(f"[dim]{subtitle}[/dim]\n")

    def clear(self) -> None:
        os.system("cls" if os.name == "nt" else "clear")

    def pause(self, message: str = "Press Enter to continue...") -> None:
        self._console.input(f"[dim]{message}[/dim]")

    def info(self, message: str) -> None:
        self._console.print(f"[cyan]{message}[/cyan]")

    def success(self, message: str) -> None:
        self._console.print(f"[green]{message}[/green]")

    def warning(self, message: str) -> None:
        self._console.print(f"[yellow]{message}[/yellow]")

    def error(self, message: str) -> None:
        self._console.print(f"[bold red]{message}[/bold red]")

    def markdown(self, text: str) -> None:
        self._console.print(Markdown(text))

    def stream(self, chunks: Iterable[str]) -> str:
        parts: list[str] = []
        for chunk in chunks:
            parts.append(chunk)
            self._console.print(chunk, end="", markup=False, highlight=False)
        self._console.print()
        return "".join(parts)

    def choose(self, message: str, choices: list[str]) -> str:
        return str(
            inquirer.select(
                message=message,
                choices=choices,
                qmark="",
                amark="",
                pointer="›",
                instruction="(arrow keys, Enter)",
            ).execute()
        )

    def ask(self, message: str, default: str = "") -> str:
        return str(inquirer.text(message=message, default=default).execute())

    def confirm(self, message: str) -> bool:
        return bool(inquirer.confirm(message=message, default=False).execute())

    def show_memories(self, memories: Iterable[MemoryItem]) -> None:
        table = Table(title="Memories", header_style="bold cyan")
        table.add_column("ID", justify="right")
        table.add_column("Title")
        table.add_column("Source")
        table.add_column("Created")
        count = 0
        for item in memories:
            count += 1
            table.add_row(
                str(item.id),
                item.title,
                item.source or "-",
                item.created_at.strftime("%Y-%m-%d %H:%M"),
            )
        if count == 0:
            table.add_row("-", "No memories stored", "-", "-")
        self._console.print(table)
