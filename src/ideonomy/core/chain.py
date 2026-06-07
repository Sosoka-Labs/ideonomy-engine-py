"""Lens chaining — apply the output of one lens as input to another.

Takes guiding questions and cross-domain prompts from a source lens
and uses them to generate bridge insights, then runs those through
a target division for compounded reasoning.
"""

from __future__ import annotations

from ideonomy.models import ChainResult, LensResult
from ideonomy.data.divisions import reasoning_divisions_by_theme
from ideonomy.core.lenses import generate_lens


def chain(
    source_lens: LensResult,
    target_theme: str,
    problem: str,
) -> ChainResult:
    """Chain two lenses: take insights from a source lens and filter them
    through a target division.

    Args:
        source_lens: The completed LensResult to chain from
        target_theme: The target division theme (e.g., 'PARADOXES')
        problem: The original problem statement

    Returns:
        ChainResult with bridge insights and target analysis
    """
    upper = target_theme.upper()
    target_division = reasoning_divisions_by_theme.get(upper)
    if not target_division:
        available = ", ".join(reasoning_divisions_by_theme.keys())
        raise ValueError(
            f'Unknown division theme: "{target_theme}". Available: {available}'
        )

    source_theme = source_lens.division.theme

    # Generate bridge insights: what does the source lens reveal
    # that's relevant to the target lens's perspective?
    bridge_insights = _generate_bridge_insights(source_lens, target_division.theme, problem)

    # Generate the target lens analysis
    target_result = generate_lens(target_division, problem)

    # Generate chain-specific prompts that combine both perspectives
    chain_prompts = _generate_chain_prompts(source_lens, target_division.theme, problem)

    return ChainResult(
        source_lens=source_theme,
        target_lens=upper,
        bridge_insights=bridge_insights,
        chain_prompts=chain_prompts,
        result=target_result,
    )


def _generate_bridge_insights(
    source_lens: LensResult,
    target_theme: str,
    problem: str,
) -> list[str]:
    """Generate bridge insights by recontextualizing source guiding questions
    through the target lens."""
    snippet = problem[:60]
    source_theme = source_lens.division.theme

    insights: list[str] = []

    # Take each source guiding question and ask: what does this imply
    # when viewed through the target lens?
    for gq in source_lens.guiding_questions:
        insights.append(
            f'{source_theme} asks: "{gq}" — What does this imply through the lens of {target_theme} for "{snippet}"?'
        )

    # Take source cross-domain prompts and bridge them
    if source_lens.cross_domain_prompts:
        first_prompt = source_lens.cross_domain_prompts[0]
        insights.append(
            f"The {source_theme} analysis suggests: \"{first_prompt}\" — How does {target_theme} reframe this insight?"
        )

    return insights


def _generate_chain_prompts(
    source_lens: LensResult,
    target_theme: str,
    problem: str,
) -> list[str]:
    """Generate prompts that specifically leverage the intersection
    of both lenses — the "creative collision" zone."""
    snippet = problem[:60]
    source_theme = source_lens.division.theme

    prompts: list[str] = [
        # Tension prompt: where do the two lenses create productive tension?
        f"Where does {source_theme}'s perspective on \"{snippet}\" create tension with {target_theme}? What does that tension reveal?",
        # Synthesis prompt: what emerges at the intersection?
        f"What insight about \"{snippet}\" only becomes visible when you combine {source_theme} and {target_theme}?",
        # Reversal prompt: how does the target lens transform the source's conclusions?
        f"If {source_theme} suggests one direction for \"{snippet}\", how does {target_theme} challenge or refine that direction?",
    ]

    # Specific combo prompt using source organon items
    if source_lens.relevant_organon_items:
        first_organon = source_lens.relevant_organon_items[0]
        if first_organon.get("items"):
            prompts.append(
                f'{source_theme} surfaced the concept of "{first_organon["items"][0]}" — what does {target_theme} reveal about the role of {first_organon["items"][0]} in "{snippet}"?'
            )

    return prompts
