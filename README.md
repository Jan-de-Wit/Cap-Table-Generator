# Cap Table Engine & Application

Deterministic, auditable capitalization table engine with Excel audit workbooks and Streamlit UI.

## Setup

1. Python >= 3.10 recommended. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -e .
pip install ruff mypy pytest
```

## Development

- Lint: `ruff check .`
- Types: `mypy .`
- Tests: `pytest`

## Project Structure

- `models/` — dataclasses/enums
- `core/` — numeric policy, config, reducers, engines
- `io/` — import/export, Excel helpers, APIs
- `ui/` — Streamlit app
- `tests/` — unit/integration tests

## Excel Export

Authoritative results computed in Python. Excel mirrors critical formulas for human audit using tables, named ranges, and structured references.

## Run UI (placeholder)

```bash
streamlit run ui/app.py
```
