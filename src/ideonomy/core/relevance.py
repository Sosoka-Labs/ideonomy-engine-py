"""Relevance scoring for smarter cross-domain matching.

Replaces hash-based random selection with keyword-scored relevance,
while maintaining determinism via score-based sorting with hash tie-breaking.
"""

from __future__ import annotations

import ctypes
import re


def _simple_hash(s: str) -> int:
    """Simple deterministic hash for tie-breaking."""
    h = 0
    for c in s:
        h = ctypes.c_int32((h << 5) - h + ord(c)).value
    return abs(h)


def _tokenize(text: str) -> list[str]:
    """Tokenize a string into lowercase words."""
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if len(t) > 2]


def score_relevance(item: str, problem: str) -> int:
    """Score how relevant an organon item is to a problem statement.

    Scoring:
    - 3 points: item name appears as substring in the problem (direct match)
    - 2 points: item token matches a problem token exactly
    - 1 point: item token shares a 4+ char prefix with a problem token (fuzzy)

    Args:
        item: The organon item (e.g., "Quantum Mechanics")
        problem: The problem statement

    Returns:
        Relevance score (0 = no match)
    """
    item_lower = item.lower()
    problem_lower = problem.lower()
    score = 0

    # Direct substring match (strongest signal)
    if item_lower in problem_lower:
        score += 3

    # Token-level matching
    item_tokens = _tokenize(item)
    problem_tokens = _tokenize(problem)

    for i_token in item_tokens:
        for p_token in problem_tokens:
            if i_token == p_token:
                score += 2
            elif len(i_token) >= 4 and len(p_token) >= 4:
                # Shared prefix (fuzzy match for morphological variants)
                prefix_len = min(4, len(i_token), len(p_token))
                if i_token[:prefix_len] == p_token[:prefix_len]:
                    score += 1

    return score


def pick_relevant_items(items: list[str], problem: str, count: int) -> list[str]:
    """Pick the most relevant items from a list, scored against the problem.

    Items are sorted by relevance score (descending), with hash-based
    tie-breaking for determinism. Falls back to hash-based selection
    when all scores are 0 (completely unrelated problem).

    Args:
        items: Array of organon items
        problem: The problem statement
        count: Number of items to return

    Returns:
        Array of the most relevant items
    """
    n = min(count, len(items))
    seed = _simple_hash(problem)

    # Score all items
    scored = []
    for index, item in enumerate(items):
        scored.append(
            {
                "item": item,
                "score": score_relevance(item, problem),
                # Hash-based tiebreaker ensures determinism
                "tiebreaker": _simple_hash(item + problem + str(index)),
            }
        )

    # Sort: highest score first, then tiebreaker for determinism
    scored.sort(key=lambda s: (-s["score"], s["tiebreaker"]))

    return [s["item"] for s in scored[:n]]
