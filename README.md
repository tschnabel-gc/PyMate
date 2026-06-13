# PyMate

PyMate is an extensible Python 3.12+ console assistant with streaming OpenAI chat and SQLite-backed memory preparation.

## Setup

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env` or in the process environment. Never commit `.env`.

## Usage

```powershell
python program.py
python program.py chat "Hello"
python program.py memories
```

Configuration is stored in `config/config.json`. Missing configuration and runtime directories are created automatically.

## Architecture

- `models`: SQLAlchemy entities
- `repositories`: persistence operations
- `services`: application logic and external APIs
- `utilities`: configuration, environment, logging, and console UI

Embeddings are currently stored as JSON text in SQLite. The repository boundary allows a later migration to sqlite-vec, FAISS, Chroma, or OpenAI Vector Stores.


Create a new Python console application called **PyMate** on the user's Desktop.

Project setup:

* Create a folder named `PyMate`
* Initialize a Git repository
* Create a Python virtual environment named `.venv`
* Create a `requirements.txt`
* Create a `.gitignore`
* Create a `README.md`

Install and use the following packages:

* openai
* rich
* typer
* InquirerPy
* python-dotenv
* SQLAlchemy

Project structure:

```text
PyMate/
│
├── program.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── config/
│   └── config.json
│
├── data/
│   └── pymate.db
│
├── models/
│   └── memory_item.py
│
├── repositories/
│   └── memory_repository.py
│
├── services/
│   ├── openai_chat_service.py
│   ├── memory_service.py
│   └── embedding_service.py
│
├── utilities/
│   ├── config_loader.py
│   ├── env_loader.py
│   ├── logger_factory.py
│   └── console.py
│
└── logs/
    └── pymate.log
```

General requirements:

* Use Python 3.12+
* Use type hints throughout the project
* Use English names and English code comments
* Keep the architecture clean, modular, and extensible
* Use dependency injection where reasonable
* Add basic error handling and user-friendly messages

Configuration:

* Store application settings in `config/config.json`
* Create a ConfigLoader utility
* Automatically create a default config file if it does not exist

Environment:

* Read secrets from environment variables
* Use `OPENAI_API_KEY`
* Support loading from `.env`
* Never hardcode secrets

Logging:

* Create a reusable logger using Python logging
* Log to both console and file
* Store log files in `logs/`
* Include timestamps and log levels

Console UI:

* Use Rich for:

  * colored output
  * tables
  * panels
  * status indicators
  * markdown rendering
* Use InquirerPy for interactive menus
* Build a reusable Console utility class

Application startup:

* `program.py` is the main entry point
* Use Typer for command-line commands

Supported commands:

```bash
python program.py
python program.py chat "Hello"
python program.py memories
```

When started without arguments:

* Show an interactive main menu

Main menu:

```text
PyMate

1. Chat
2. Memories
3. Settings
4. Exit
```

Chat feature:

* Create OpenAIChatService
* Implement:

```python
stream_chat(prompt: str) -> Iterator[str]
```

Requirements:

* Use the official OpenAI Python SDK
* Use the Responses API
* Stream tokens to the console in real time
* Display streamed output using Rich
* Show proper error messages when API calls fail

Memory preparation:

Create a SQLAlchemy model named MemoryItem with:

```text
id
title
content
source
created_at
updated_at
embedding_model
embedding
```

Notes:

* Store embedding as JSON text for now
* Design so it can later be replaced by:

  * sqlite-vec
  * FAISS
  * Chroma
  * OpenAI Vector Stores

Repository layer:

Create MemoryRepository with:

```python
initialize_database()
add_memory()
get_memory()
list_memories()
delete_memory()
search_memories_stub()
```

Services:

MemoryService:

* wraps repository operations
* contains business logic

EmbeddingService:

* create_embedding(text: str)
* implementation may be simple
* designed for future extension

Interactive Memory Menu:

```text
Memories

- List memories
- Add memory
- Delete memory
- Search memory (stub)
- Back
```

Code quality:

* Follow PEP8
* Keep files reasonably small
* Separate UI, business logic, and persistence
* Avoid global state
* Structure the project so future services and tools can easily be added

At the end:

* Install all dependencies
* Initialize the SQLite database
* Create a sample config.json
* Create a sample .env.example
* Verify that `python program.py` starts successfully
* Verify that the Chat menu works when OPENAI_API_KEY is configured
* Commit everything as the initial Git commit


