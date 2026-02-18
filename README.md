# Nexus OS

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/) [![License: TODO](https://img.shields.io/badge/license-ADD--LICENSE-lightgrey)]

Concise summary
--------------
Nexus OS is a compact, resume-ready demo implementing a modular multi-agent orchestration pattern around LLMs. It combines a CLI runner, a small Streamlit UI, a FAISS-based memory store, and unit tests to demonstrate architecture, engineering, and integration skills.

Table of contents
- Features
- Repository layout
- Quick start
- Run & test
- Resume-ready summary
- Publishing checklist

Features
- Modular agent pattern: `agents/` + `orchestrator` separation of concerns.
- LLM integration: centralized client abstraction in `core/`.
- Memory persistence: local FAISS vector store for context and retrieval (`memory/`).
- Lightweight UI: optional Streamlit app in `frontend/` for demos.
- Tests: basic unit tests covering orchestrator and vector store in `tests/`.

Repository layout
- `agents/` — agent interfaces and implementations.
- `core/` — LLM client and shared utilities.
- `memory/` — vector store and FAISS index (for demo use).
- `frontend/` — Streamlit demo app.
- `tests/` — unit tests.
- `main.py` — CLI entrypoint for quick demonstrations.

Quick start
-----------
1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Add runtime secrets (do NOT commit these). Create a `.env` file in the project root with the keys your environment requires, for example:

```text
GROQ_API_KEY=your_groq_api_key_here
```

Run & test
---------
- CLI demo:

```powershell
python main.py
```

- Web UI (optional):

```powershell
pip install streamlit
streamlit run frontend/app.py
```

- Run tests:

```powershell
pytest -q
```
