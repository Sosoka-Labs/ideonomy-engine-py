"""Drill-down — go deeper on a single reasoning division.

Generates more cross-domain prompts, more organon items,
and sub-questions derived from the division's guiding questions.
"""

from __future__ import annotations

import ctypes

from ideonomy.models import Division, DrillResult
from ideonomy.data.divisions import reasoning_divisions_by_theme
from ideonomy.data.organons import organon_lists


def _simple_hash(s: str) -> int:
    """Simple deterministic hash for seeding selection.

    Replicates JavaScript's 32-bit signed integer behavior.
    """
    h = 0
    for c in s:
        h = ((h << 5) - h + ord(c))
        h = ctypes.c_int32(h).value
    return abs(h)


def _pick_items(items: list[str], seed: int, count: int) -> list[str]:
    """Pick N consecutive items from a list starting at a hash-derived index."""
    start = seed % len(items)
    result: list[str] = []
    for i in range(count):
        result.append(items[(start + i) % len(items)])
    return result


def _generate_sub_questions(division: Division, problem: str) -> list[str]:
    """Generate sub-questions by contextualizing each guiding question
    with the problem and combining with organon concepts."""
    seed = _simple_hash(division.theme + problem + "drill")
    snippet = problem[:80]
    sub_questions: list[str] = []

    # For each guiding question, generate a contextualized sub-question
    phenomena_list = next(l for l in organon_lists if l.id == "phenomena")
    for i, gq in enumerate(division.guiding_questions):
        phenomenon = phenomena_list.items[(seed + i * 7) % len(phenomena_list.items)]
        sub_questions.append(
            f'Regarding "{snippet}": {gq} Consider this through the phenomenon of {phenomenon}.'
        )

    # Additional sub-questions from cross-pollinating with other divisions
    other_themes = [t for t in reasoning_divisions_by_theme if t != division.theme]
    cross_theme1 = other_themes[(seed + 3) % len(other_themes)]
    cross_theme2 = other_themes[(seed + 11) % len(other_themes)]
    cross_div1 = reasoning_divisions_by_theme[cross_theme1]
    cross_div2 = reasoning_divisions_by_theme[cross_theme2]

    sub_questions.append(
        f"What would {cross_div1.theme} ({cross_div1.binomen}) reveal about the {division.theme.lower()} of \"{snippet}\"?"
    )
    sub_questions.append(
        f"How does the perspective of {cross_div2.theme} challenge our {division.theme.lower()} analysis of \"{snippet}\"?"
    )

    return sub_questions


def drill(theme: str, problem: str) -> DrillResult:
    """Drill into a specific division — deeper analysis with more prompts and sub-questions.

    Args:
        theme: Division theme name (e.g., 'ANALOGIES')
        problem: The problem statement

    Returns:
        DrillResult with expanded analysis
    """
    upper = theme.upper()
    division = reasoning_divisions_by_theme.get(upper)
    if not division:
        available = ", ".join(reasoning_divisions_by_theme.keys())
        raise ValueError(
            f'Unknown division theme: "{theme}". Available: {available}'
        )

    seed = _simple_hash(division.theme + problem)
    snippet = problem[:50]

    # Core question (same as standard)
    core_question = f'{division.core_question} — applied to: "{problem}"'

    # Guiding questions (same as standard)
    guiding_questions = division.guiding_questions

    # EXPANDED: 8 items per organon list (vs 4 in standard)
    relevant_organon_items = [
        {"list": list_.name, "items": _pick_items(list_.items, seed + _simple_hash(list_.id), 8)}
        for list_ in organon_lists
    ]

    # EXPANDED: 6 cross-domain prompts (vs 3 in standard)
    sciences_list = next(l for l in organon_lists if l.id == "sciences")
    phenomena_list = next(l for l in organon_lists if l.id == "phenomena")
    activities_list = next(l for l in organon_lists if l.id == "activities")

    science_items = _pick_items(sciences_list.items, seed, 4)
    phenomena_items = _pick_items(phenomena_list.items, seed + 7, 3)
    activity_items = _pick_items(activities_list.items, seed + 13, 2)

    cross_domain_prompts: list[str] = [
        f"Consider {division.theme} through the lens of {science_items[0]} — what does {science_items[0]} reveal about {snippet}?",
        f"Consider {division.theme} through the lens of {science_items[1]} — what does {science_items[1]} reveal about {snippet}?",
        f"Consider {division.theme} through the lens of {science_items[2]} — what unique angle does {science_items[2]} bring to {snippet}?",
        f"Consider {division.theme} through the phenomenon of {phenomena_items[0]} — how does {phenomena_items[0]} manifest in {snippet}?",
        f"Consider {division.theme} through the phenomenon of {phenomena_items[1]} — what patterns of {phenomena_items[1]} appear in {snippet}?",
        f"Consider {division.theme} through the activity of {activity_items[0]} — what does the practice of {activity_items[0]} teach us about {snippet}?",
    ]

    # NEW: Sub-questions for deeper exploration
    sub_questions = _generate_sub_questions(division, problem)

    return DrillResult(
        division=division,
        core_question=core_question,
        guiding_questions=guiding_questions,
        relevant_organon_items=relevant_organon_items,
        cross_domain_prompts=cross_domain_prompts,
        sub_questions=sub_questions,
    )
