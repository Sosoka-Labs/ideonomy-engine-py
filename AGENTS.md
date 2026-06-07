# AGENTS.md — ideonomy-engine-py

High-signal context for OpenCode sessions working in this repo.

## Project Structure

```
src/ideonomy/          # Package root (src layout)
  core/                # Mode 1: Pure deterministic engine
  data/                # 28 divisions, 6 organons, 8 profiles
  agents/              # Mode 2: LangGraph integration (optional)
  agents/llm/          # LLM provider abstraction (OpenAI, Anthropic, Fireworks)
  byoa/                # Mode 3: Bring Your Own Agent (stub)
  formatters/          # Markdown, JSON output
  cli.py               # Typer CLI entry point
  models.py            # All Pydantic models
  __init__.py          # Public API exports + lazy imports for Mode 2/3

tests/
  parity/              # Golden tests vs TypeScript reference
  integration/         # LangGraph agent tests
  unit/                # Basic import tests

reference/             # TypeScript reference scope doc
llm_memory/            # Session continuity docs (NOT in package)
```

## Package Manager

**Use Poetry, not pip.**

```bash
# Install everything (cli + agents)
poetry install --all-extras

# Install only base (Mode 1)
poetry install

# Install with agents extras
poetry install --extras agents
```

## Running Code

```bash
# Tests (all)
poetry run pytest

# Single test file
poetry run pytest tests/parity/test_parity.py -v

# Single test
poetry run pytest tests/parity/test_parity.py::TestReasonParity::test_default_profile -v

# Linting
poetry run ruff check .

# Type checking
poetry run mypy .

# CLI in dev mode
poetry run ideonomy reason "How can I debug this?" --profile technical

# Or via module (requires PYTHONPATH=src)
PYTHONPATH=src python3 -m ideonomy.cli reason "How can I debug this?" --profile technical
```

## Test Structure

| Suite | Purpose | Markers |
|-------|---------|---------|
| `tests/parity/` | Golden parity vs TypeScript reference | `@pytest.mark.parity` |
| `tests/integration/` | LangGraph agent integration | `@pytest.mark.agents` |
| `tests/unit/` | Basic import/smoke tests | — |

**Parity tests require the TypeScript reference** to be built at `/tmp/ideonomy-ts-ref/`:
```bash
cd /tmp/ideonomy-ts-ref && npm install && npm run build
```

If the reference is missing/broken, parity tests will fail. Run without them:
```bash
poetry run pytest -m "not parity"
```

## Architecture Quirks

### Three Operating Modes
1. **Mode 1 (Pure / Default):** Deterministic, no LLM, no external APIs. Exact parity with TypeScript reference.
2. **Mode 2 (Agent-Native):** LangGraph `StateGraph` with parallel lens generation, streaming, checkpointing. Optional dependency.
3. **Mode 3 (BYOA):** Stub — not yet implemented.

### Lazy Imports
Mode 2/3 imports are **lazy** in `__init__.py` to avoid hard LangChain dependencies. The `agents/` package will raise `ImportError` if LangGraph is not installed. Always guard agent code with try/except or install with `--extras agents`.

### Optional Dependencies
```
[agents]  = langgraph ^1.0, langchain-core ^1.0, langchain-openai ^1.0, langchain-anthropic ^1.0
[cli]     = typer, rich
[all]     = everything
```

### Pydantic Models
All models use `model_config = {"populate_by_name": True}` to accept both snake_case and camelCase field names. This is required for parity with the TypeScript reference.

### Deterministic Hash
The `relevance.py` scoring uses a JS-compatible 32-bit signed integer hash. The `| 0` truncation from JavaScript is replicated via `ctypes.c_int32(h).value`. Changing this breaks parity with the TypeScript reference.

### CLI Constraints
Typer has a known incompatibility with Click 8.4+. The `pyproject.toml` pins `click = "<8.2.0"` in dev dependencies. Do not upgrade Click without verifying Typer compatibility.

## Code Style

- **ruff** target: Python 3.10, line length 100
- **mypy** strict mode enabled
- **Docstrings:** Google convention (enforced by ruff D rules)
- **Missing module docstrings** (`D100`, `D104`) are intentionally ignored

## Common Gotchas

1. **Running tests without PYTHONPATH:** Tests work because pytest discovers `src/` via `pyproject.toml` config. Direct `python3 -m ideonomy.cli` requires `PYTHONPATH=src`.
2. **Parity test failures:** Check if `/tmp/ideonomy-ts-ref/dist/index.js` exists. If not, build the TypeScript reference.
3. **LangGraph tests fail:** Install with `poetry install --extras agents`. The LangGraph tests are marked with `@pytest.mark.agents`.
4. **Model field access:** Pydantic models accept both `snake_case` and `camelCase` field names due to `populate_by_name=True`, but internal code uses `snake_case`.

## Session Continuity

Current session state is tracked in `llm_memory/session_continuity.md`. When resuming work, read that file first to understand what sprints are completed and what remains.

## No Git Mutations

Do not commit, push, or create PRs without explicit human approval. The human (John) prefers to review changes before they enter git history.
