"""Core reasoning engine — selects divisions, generates lenses, returns structured result."""

from datetime import datetime

from ideonomy.core.lenses import generate_all_lenses
from ideonomy.core.selector import select_divisions, select_profile
from ideonomy.data.profiles import get_profile
from ideonomy.models import ReasoningMeta, ReasoningOptions, ReasoningProfile, ReasoningResult


def reason(problem: str, options: ReasoningOptions | None = None) -> ReasoningResult:
    """Analyze a problem through ideonomic lenses.

    Args:
        problem: The problem or question to analyze.
        options: Optional reasoning configuration (profile, divisions, lens_count).

    Returns:
        A ReasoningResult with selected profile, lenses, and metadata.
    """
    if options is None:
        options = ReasoningOptions()

    # Determine profile
    if options.divisions is not None:
        profile_used = "custom"
        general_profile = get_profile("general")
        profile = ReasoningProfile(
            id="custom",
            name="Custom Selection",
            description=general_profile.description,
            division_themes=general_profile.division_themes,
            keywords=general_profile.keywords,
        )
    else:
        profile = select_profile(problem, options.profile)
        profile_used = profile.id

    # Select divisions
    divisions = select_divisions(problem, options)

    # Generate lenses
    lenses = generate_all_lenses(divisions, problem)

    return ReasoningResult(
        problem=problem,
        profile=profile,
        lenses=lenses,
        meta=ReasoningMeta(
            division_count=len(lenses),
            profile_used=profile_used,
            timestamp=datetime.now().isoformat(),
        ),
    )
