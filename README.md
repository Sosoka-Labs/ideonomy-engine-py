# ideonomy-engine-py

**Python-native ideonomy engine with LangChain/LangGraph integration.**

Guided creative thinking for LLMs and humans — structured reasoning through 28 systematic idea lenses.

Based on Patrick Gunkel's [Ideonomy](http://ideonomy.mit.edu) and the [TypeScript reference implementation](https://github.com/Morpheis/ideonomy-engine).

## Three Operating Modes

### Mode 1: Pure / Deterministic (No LLM Required)
Exact behavioral parity with the TypeScript reference. Deterministic hash-based selection, relevance scoring, and structured prompt generation. No API keys, no costs, fully reproducible.

```python
from ideonomy import reason

result = reason("How can I improve my research workflow?", profile="technical")
print(result.lenses[0].core_question)
```

### Mode 2: Agent-Native (Engine-Owned Agents)
The engine creates and manages LangChain/LangGraph agents for enhanced reasoning. Parallel lens generation, streaming, checkpointing, and structured output parsing.

```python
from ideonomy import IdeonomyAgent
from langchain_openai import ChatOpenAI

agent = IdeonomyAgent(llm=ChatOpenAI(model="gpt-4o"), profile="technical")
result = await agent.reason("How can I improve my research workflow?")
```

### Mode 3: Bring Your Own Agent (BYOA)
Use the engine in your own LangChain application. Pass your existing agent to the engine for LLM-enhanced ideonomic reasoning.

```python
from ideonomy import IdeonomyEngine
from my_app import my_agent

engine = IdeonomyEngine(mode="byoa", agent=my_agent)
result = engine.reason("How can I improve my research workflow?")
```

## Installation

```bash
# Mode 1 only (pure deterministic)
pip install ideonomy-engine

# With CLI
pip install ideonomy-engine[cli]

# With LangChain/LangGraph agents
pip install ideonomy-engine[agents]

# Everything
pip install ideonomy-engine[all]
```

## Quick Start

### Library

```python
from ideonomy import reason, drill, chain, synthesize

# Basic reasoning
result = reason("How can I improve this system?", profile="technical")

# Drill deeper into one lens
deep = drill("ANALOGIES", "How can I improve this system?")

# Chain two lenses
chained = chain(result.lenses[0], "PARADOXES", "How can I improve this system?")

# Synthesize across lenses
syn = synthesize(result)
print(syn.summary)
```

### CLI

```bash
# Basic reasoning
ideonomy reason "How can I improve my research workflow?"

# With profile
ideonomy reason --profile creative "How can I make this more engaging?"

# Drill deeper
ideonomy drill ANALOGIES "What is creativity?"

# Chain lenses
ideonomy chain ANALOGIES PARADOXES "How does memory work?"

# Synthesize
ideonomy synthesize --profile technical "How can AI agents collaborate?"
```

## Architecture

See `llm_memory/architecture_plan.md` for full design details.

## Development

```bash
# Install with all dev dependencies
poetry install --all-extras

# Run tests
poetry run pytest

# Run tests with coverage
poetry run pytest --cov

# Run linting
poetry run ruff check .

# Run type checking
poetry run mypy .

# Run CLI in dev mode
poetry run ideonomy reason "test problem"
```

## License

MIT
