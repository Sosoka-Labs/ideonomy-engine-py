"""Ideonomy Engine — Python-native structured creative reasoning.

This package provides three operating modes:

1. **Pure / Deterministic** (default): Exact parity with the TypeScript reference.
   No LLM required. Fully reproducible.

2. **Agent-Native**: LangChain/LangGraph integration with engine-owned agents.

3. **Bring Your Own Agent (BYOA)**: Pass your existing LangChain agent to the engine.

Example:
    >>> from ideonomy import reason
    >>> result = reason("How can I improve my workflow?")
    >>> print(result.lenses[0].core_question)
"""

from ideonomy.core.chain import chain
from ideonomy.core.drill import drill
from ideonomy.core.engine import reason
from ideonomy.core.lenses import generate_all_lenses, generate_lens
from ideonomy.core.relevance import pick_relevant_items, score_relevance
from ideonomy.core.selector import select_divisions, select_profile
from ideonomy.core.sessions import (
    SessionStore,
    add_entry,
    create_session,
    delete_session,
    list_all_sessions,
    load_session,
)
from ideonomy.core.synthesis import synthesize
from ideonomy.data.divisions import (
    all_division_themes,
    reasoning_divisions,
    reasoning_divisions_by_theme,
)
from ideonomy.data.organons import organon_lists, organon_lists_by_id
from ideonomy.data.profiles import get_profile, profiles, profiles_by_id
from ideonomy.models import (
    ChainResult,
    Convergence,
    Division,
    DrillResult,
    LensResult,
    OrganonList,
    ReasoningOptions,
    ReasoningProfile,
    ReasoningResult,
    Session,
    SessionEntry,
    SessionEntryInput,
    Surprise,
    SynthesisResult,
    Tension,
)

# Mode 2 and Mode 3 are available via lazy imports to avoid
# hard dependencies on LangChain/LangGraph.

__version__ = "0.1.0"

__all__ = [
    # Core functions
    "reason",
    "drill",
    "chain",
    "synthesize",
    # Core utilities
    "select_profile",
    "select_divisions",
    "generate_lens",
    "generate_all_lenses",
    "score_relevance",
    "pick_relevant_items",
    # Session management
    "SessionStore",
    "create_session",
    "load_session",
    "list_all_sessions",
    "delete_session",
    "add_entry",
    # Data accessors
    "profiles",
    "profiles_by_id",
    "get_profile",
    "reasoning_divisions",
    "reasoning_divisions_by_theme",
    "all_division_themes",
    "organon_lists",
    "organon_lists_by_id",
    # Models
    "Division",
    "OrganonList",
    "ReasoningProfile",
    "LensResult",
    "ReasoningResult",
    "ReasoningOptions",
    "DrillResult",
    "ChainResult",
    "SynthesisResult",
    "Tension",
    "Convergence",
    "Surprise",
    "Session",
    "SessionEntry",
    "SessionEntryInput",
    # Version
    "__version__",
]


def _lazy_import_mode2():
    """Lazy import for Mode 2 (Agent-Native) to avoid LangChain dependency."""
    try:
        from ideonomy.agents.agent import IdeonomyAgent
        return IdeonomyAgent
    except ImportError as e:
        raise ImportError(
            "Mode 2 (Agent-Native) requires LangChain/LangGraph. "
            "Install with: pip install ideonomy-engine[agents]"
        ) from e


def _lazy_import_mode3():
    """Lazy import for Mode 3 (BYOA) to avoid LangChain dependency."""
    try:
        from ideonomy.byoa.engine import BYOAEngine
        return BYOAEngine
    except ImportError as e:
        raise ImportError(
            "Mode 3 (BYOA) requires LangChain core. "
            "Install with: pip install ideonomy-engine[agents]"
        ) from e
