"""TypedDict state definition for Ideonomy LangGraph."""

import operator
from typing import Annotated, Any, TypedDict

from ideonomy.models import ReasoningOptions, ReasoningResult, SynthesisResult


class IdeonomyState(TypedDict):
    problem: str
    options: ReasoningOptions
    profile: str | None
    divisions: list[str] | None
    division: str | None  # injected by Send for parallel lens generation
    lenses: Annotated[list[dict[str, Any]], operator.add]  # reducer for parallel append
    reasoning_result: ReasoningResult | None
    synthesis_result: SynthesisResult | None
    enhanced_synthesis: SynthesisResult | None
    llm: Any | None
    error: str | None
