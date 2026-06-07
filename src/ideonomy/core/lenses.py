"""Lens generation for a single division applied to a problem."""

from __future__ import annotations

import ctypes
from typing import Any

from ideonomy.models import Division, LensResult
from ideonomy.data.organons import organon_lists
from ideonomy.core.relevance import pick_relevant_items


def _simple_hash(s: str) -> int:
    """Simple deterministic hash for seeding organon selection.

    Replicates JavaScript's 32-bit signed integer behavior.
    """
    h = 0
    for c in s:
        h = ((h << 5) - h + ord(c))
        h = ctypes.c_int32(h).value
    return abs(h)


def _pick_items(items: list[str], seed: int, count: int) -> list[str]:
    """Pick N consecutive items from a list starting at a hash-derived index, wrapping around."""
    start = seed % len(items)
    result: list[str] = []
    for i in range(count):
        result.append(items[(start + i) % len(items)])
    return result


def generate_lens(division: Division, problem: str) -> LensResult:
    """Generate a lens analysis for a single division applied to a problem."""
    seed = _simple_hash(division.theme + problem)
    snippet = problem[:50]

    # Core question: contextualize
    core_question = f'{division.core_question} — applied to: "{problem}"'

    # Guiding questions: as-is from the division
    guiding_questions = division.guiding_questions

    # Relevant organon items: 4 items from each list, scored by relevance
    relevant_organon_items = [
        {"list": list_.name, "items": pick_relevant_items(list_.items, problem, 4)}
        for list_ in organon_lists
    ]

    # Cross-domain prompts: 2-3 prompts from sciences and phenomena, scored by relevance
    sciences_list = next(l for l in organon_lists if l.id == "sciences")
    phenomena_list = next(l for l in organon_lists if l.id == "phenomena")

    science_items = pick_relevant_items(sciences_list.items, problem, 3)
    phenomena_items = pick_relevant_items(phenomena_list.items, problem, 3)

    cross_domain_prompts: list[str] = [
        f"Consider {division.theme} through the lens of {science_items[0]} — what does {science_items[0]} reveal about {snippet}?",
        f"Consider {division.theme} through the lens of {science_items[1]} — what does {science_items[1]} reveal about {snippet}?",
        f"Consider {division.theme} through the lens of {phenomena_items[0]} — what does {phenomena_items[0]} reveal about {snippet}?",
    ]

    return LensResult(
        division=division,
        core_question=core_question,
        guiding_questions=guiding_questions,
        relevant_organon_items=relevant_organon_items,
        cross_domain_prompts=cross_domain_prompts,
    )


def generate_all_lenses(divisions: list[Division], problem: str) -> list[LensResult]:
    """Generate lenses for all divisions."""
    return [generate_lens(d, problem) for d in divisions]
