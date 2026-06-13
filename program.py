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
    prompt = prompt or container.console.ask("Your prompt:")
    container.console.show_title("Chat", prompt)
    try:
        container.console.stream(container.chat_service.stream_chat(prompt))
    except ChatServiceError as error:
        container.console.error(str(error))


def run_memory_menu(container: ApplicationContainer) -> None:
    while True:
        choice = container.console.choose(
            "Memories",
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
                continue
            if container.console.confirm(f"Delete memory {memory_id}?"):
                deleted = container.memory_service.delete_memory(memory_id)
                message = "Memory deleted." if deleted else "Memory not found."
                (container.console.success if deleted else container.console.warning)(message)
        else:
            query = container.console.ask("Search query:")
            container.memory_service.search_memories(query)
            container.console.warning("Semantic memory search is prepared but not implemented yet.")


def run_settings(container: ApplicationContainer) -> None:
    config = container.config
    container.console.markdown(
        f"""# Settings

- **Chat model:** `{config.chat_model}`
- **Embedding model:** `{config.embedding_model}`
- **Database:** `{config.database_path}`
- **Log level:** `{config.log_level}`
- **API key configured:** `{'yes' if EnvLoader.get_openai_api_key() else 'no'}`
"""
    )


def run_main_menu(container: ApplicationContainer) -> None:
    container.console.show_title("PyMate", "Your extensible console assistant")
    while True:
        choice = container.console.choose(
            "Main menu",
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
    app()

