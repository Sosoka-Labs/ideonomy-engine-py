"""Node functions for the Ideonomy LangGraph."""

from datetime import datetime

from ideonomy.agents.state import IdeonomyState
from ideonomy.core.lenses import generate_lens
from ideonomy.core.selector import select_divisions, select_profile
from ideonomy.core.synthesis import synthesize
from ideonomy.data.divisions import reasoning_divisions_by_theme
from ideonomy.data.profiles import get_profile
from ideonomy.models import LensResult, ReasoningMeta, ReasoningProfile, ReasoningResult


def select_profile_node(state: IdeonomyState) -> dict:
    """Select a reasoning profile based on the problem and options."""
    problem = state["problem"]
    options = state["options"]
    profile = select_profile(problem, options.profile)
    return {"profile": profile.id}


def select_divisions_node(state: IdeonomyState) -> dict:
    """Select divisions for the problem based on options and selected profile."""
    problem = state["problem"]
    options = state["options"]
    # If a profile was selected, inject it into options for division selection
    if state.get("profile"):
        options = options.model_copy(update={"profile": state["profile"]})
    divisions = select_divisions(problem, options)
    return {"divisions": [d.theme for d in divisions]}


def generate_lens_node(state: IdeonomyState) -> dict:
    """Generate a single lens for a division (called in parallel via Send)."""
    division_theme = state.get("division")
    if not division_theme:
        return {"error": "No division provided for lens generation"}

    division = reasoning_divisions_by_theme.get(division_theme.upper())
    if not division:
        return {"error": f"Unknown division theme: {division_theme}"}

    lens = generate_lens(division, state["problem"])
    return {"lenses": [lens.model_dump()]}


def synthesize_node(state: IdeonomyState) -> dict:
    """Synthesize insights across all lenses."""
    reasoning_result = state.get("reasoning_result")
    if not reasoning_result:
        return {"error": "No reasoning result available for synthesis"}

    synthesis_result = synthesize(reasoning_result)
    return {"synthesis_result": synthesis_result}


async def llm_enhance_synthesis_node(state: IdeonomyState) -> dict:
    """Use LLM to generate deeper insights from the structured synthesis."""
    reasoning_result = state.get("reasoning_result")
    synthesis_result = state.get("synthesis_result")
    llm = state.get("llm")

    if not llm or not reasoning_result or not synthesis_result:
        return {"error": "Missing LLM or results for enhancement"}

    from ideonomy.agents.llm.synthesis import llm_enhance_synthesis

    enhanced = await llm_enhance_synthesis(llm, reasoning_result, synthesis_result)
    return {"enhanced_synthesis": enhanced}


def assemble_result_node(state: IdeonomyState) -> dict:
    """Assemble the final ReasoningResult from state."""
    problem = state["problem"]
    options = state["options"]
    profile_id = state.get("profile")

    # Reconstruct the profile
    if options.divisions is not None:
        general_profile = get_profile("general")
        profile = ReasoningProfile(
            id="custom",
            name="Custom Selection",
            description=general_profile.description,
            division_themes=general_profile.division_themes,
            keywords=general_profile.keywords,
        )
    else:
        profile = get_profile(profile_id) if profile_id else get_profile("general")

    # Reconstruct lenses from serialized dicts
    lenses = [LensResult.model_validate(lens_dict) for lens_dict in state["lenses"]]

    reasoning_result = ReasoningResult(
        problem=problem,
        profile=profile,
        lenses=lenses,
        meta=ReasoningMeta(
            division_count=len(lenses),
            profile_used=profile.id if profile else "unknown",
            timestamp=datetime.now().isoformat(),
        ),
    )
    return {"reasoning_result": reasoning_result}
