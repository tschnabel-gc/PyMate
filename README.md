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

