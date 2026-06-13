from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import typer

from repositories.memory_repository import MemoryRepository
from services.embedding_service import EmbeddingService
from services.memory_service import MemoryService
from services.openai_chat_service import ChatServiceError, OpenAIChatService
from utilities.config_loader import AppConfig, ConfigLoader
from utilities.console import Console
from utilities.env_loader import EnvLoader
from utilities.logger_factory import LoggerFactory


BASE_DIR = Path(__file__).resolve().parent
app = typer.Typer(
    add_completion=False,
    invoke_without_command=True,
    no_args_is_help=False,
    help="PyMate console assistant.",
)


class ApplicationContainer:
    """Builds and owns application dependencies."""

    def __init__(self) -> None:
        EnvLoader(BASE_DIR / ".env").load()
        self.config: AppConfig = ConfigLoader(
            BASE_DIR / "config" / "config.json"
        ).load()
        self.console = Console()
        self.logger: logging.Logger = LoggerFactory.create(
            "pymate",
            BASE_DIR / "logs" / "pymate.log",
            self.config.log_level,
        )
        api_key = EnvLoader.get_openai_api_key()
        self.chat_service = OpenAIChatService(
            api_key=api_key,
            model=self.config.chat_model,
            instructions=self.config.instructions,
            logger=self.logger,
        )
        embedding_service = EmbeddingService(
            api_key=api_key,
            model=self.config.embedding_model,
            logger=self.logger,
        )
        database_path = BASE_DIR / self.config.database_path
        repository = MemoryRepository(database_path)
        self.memory_service = MemoryService(repository, embedding_service)
        self.memory_service.initialize_database()


def run_chat(container: ApplicationContainer, prompt: str | None = None) -> None:
    next_prompt = prompt
    container.console.clear()
    container.console.show_title("Chat", "Enter q or quit to return to the main menu")

    try:
        container.console.stream(container.chat_service.stream_greeting())
    except ChatServiceError as error:
        container.console.error(str(error))

    while True:
        current_prompt = next_prompt or container.console.ask("Your prompt:")
        next_prompt = None

        if current_prompt.strip().lower() in {"q", "quit"}:
            return

        try:
            container.console.stream(
                container.chat_service.stream_chat(current_prompt)
            )
        except ChatServiceError as error:
            container.console.error(str(error))


def run_memory_menu(container: ApplicationContainer) -> None:
    while True:
        container.console.clear()
        container.console.show_title("Memories", "Manage stored information")
        choice = container.console.choose(
            "Choose an option",
            [
                "List memories",
                "Add memory",
                "Delete memory",
                "Search memory (stub)",
                "Back",
            ],
        )
        if choice == "Back":
            return

        container.console.clear()
        container.console.show_title("Memories", choice)

        if choice == "List memories":
            container.console.show_memories(container.memory_service.list_memories())
        elif choice == "Add memory":
            try:
                item = container.memory_service.add_memory(
                    title=container.console.ask("Title:"),
                    content=container.console.ask("Content:"),
                    source=container.console.ask("Source (optional):"),
                )
                container.console.success(f"Memory {item.id} created.")
            except ValueError as error:
                container.console.error(str(error))
        elif choice == "Delete memory":
            raw_id = container.console.ask("Memory ID:")
            try:
                memory_id = int(raw_id)
            except ValueError:
                container.console.error("Memory ID must be a number.")
                container.console.pause()
                continue
            if container.console.confirm(f"Delete memory {memory_id}?"):
                deleted = container.memory_service.delete_memory(memory_id)
                message = "Memory deleted." if deleted else "Memory not found."
                (container.console.success if deleted else container.console.warning)(message)
        else:
            query = container.console.ask("Search query:")
            container.memory_service.search_memories(query)
            container.console.warning("Semantic memory search is prepared but not implemented yet.")

        container.console.pause()


def run_settings(container: ApplicationContainer) -> None:
    config = container.config
    container.console.markdown(
        f"""# Settings

- **Chat model:** `{config.chat_model}`
- **Instructions:** {config.instructions}
- **Embedding model:** `{config.embedding_model}`
- **Database:** `{config.database_path}`
- **Log level:** `{config.log_level}`
- **API key configured:** `{'yes' if EnvLoader.get_openai_api_key() else 'no'}`
"""
    )
    container.console.pause()


def run_main_menu(container: ApplicationContainer) -> None:
    while True:
        container.console.clear()
        container.console.show_title("PyMate", "Your extensible console assistant")
        choice = container.console.choose(
            "Choose an option",
            ["Chat", "Memories", "Settings", "Exit"],
        )
        if choice == "Chat":
            run_chat(container)
        elif choice == "Memories":
            run_memory_menu(container)
        elif choice == "Settings":
            run_settings(container)
        else:
            container.console.info("Goodbye.")
            return


@app.callback()
def main(ctx: typer.Context) -> None:
    """Start PyMate interactively when no command is supplied."""
    if ctx.invoked_subcommand is None:
        run_main_menu(ApplicationContainer())


@app.command()
def chat(prompt: Optional[str] = typer.Argument(None)) -> None:
    """Stream an OpenAI response for PROMPT."""
    run_chat(ApplicationContainer(), prompt)


@app.command()
def memories() -> None:
    """Open the interactive memory manager."""
    run_memory_menu(ApplicationContainer())


if __name__ == "__main__":
    Console().clear()
    app()
