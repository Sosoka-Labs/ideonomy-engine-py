"""Profile and division selection."""

from __future__ import annotations

import re

from ideonomy.models import Division, ReasoningOptions, ReasoningProfile
from ideonomy.data.divisions import reasoning_divisions_by_theme
from ideonomy.data.profiles import profiles, profiles_by_id


def select_profile(problem: str, profile_id: str | None = None) -> ReasoningProfile:
    """Select a reasoning profile based on problem text or explicit profileId.

    Auto-selects by scoring problem text against profile keywords.
    """
    if profile_id:
        return profiles_by_id.get(profile_id, profiles_by_id.get("general"))

    problem_lower = problem.lower()
    tokens = [t for t in re.split(r"\W+", problem_lower) if t]

    best_profile: ReasoningProfile = profiles_by_id["general"]
    best_score = 0

    for profile in profiles:
        if profile.id == "general":
            continue  # general is fallback
        score = 0
        for keyword in profile.keywords:
            # Check as substring of full problem (handles multi-word keywords)
            if keyword in problem_lower:
                score += 1
            elif keyword in tokens:
                score += 1
        if score > best_score:
            best_score = score
            best_profile = profile

    return best_profile


def select_divisions(
    problem: str, options: ReasoningOptions | None = None
) -> list[Division]:
    """Select divisions for a problem based on options.

    Priority: explicit divisions > explicit profile > auto-select profile.
    """
    divisions: list[Division]

    if options is not None and options.divisions is not None:
        # Explicit division selection — match by theme, case-insensitive
        divisions = []
        for theme in options.divisions:
            upper = theme.upper()
            division = reasoning_divisions_by_theme.get(upper)
            if not division:
                raise ValueError(
                    f'Unknown division theme: "{theme}". Available: '
                    f'{", ".join(reasoning_divisions_by_theme.keys())}'
                )
            divisions.append(division)
    else:
        # Profile-based selection
        profile = select_profile(problem, options.profile if options else None)
        divisions = [
            reasoning_divisions_by_theme[theme]
            for theme in profile.division_themes
            if theme in reasoning_divisions_by_theme
        ]

    # Apply lensCount limit
    if (
        options is not None
        and options.lens_count is not None
        and options.lens_count
        and options.lens_count < len(divisions)
    ):
        divisions = divisions[: options.lens_count]

    return divisions
