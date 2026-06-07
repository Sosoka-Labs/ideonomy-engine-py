"""Synthesis — identify tensions, convergences, and surprises across lenses."""

from __future__ import annotations

from ideonomy.models import (
    Convergence,
    LensResult,
    ReasoningResult,
    Surprise,
    SynthesisResult,
    Tension,
)

# Known tension pairs — divisions whose perspectives naturally oppose.
# When both appear in a session, they generate productive conflict.
TENSION_PAIRS: list[tuple[str, str, str]] = [
    ("ANALOGIES", "ANOMALIES", "What fits the pattern vs. what breaks it"),
    ("EXCELLENCES", "LIMITATIONS", "What makes this great vs. what constrains it"),
    ("EXCELLENCES", "BADS", "The best aspects vs. the worst aspects"),
    ("COMMONALITIES", "DIFFERENCES", "What unifies vs. what distinguishes"),
    ("OPPOSITES", "ANALOGIES", "What is this unlike vs. what is this like"),
    ("FIRST PRINCIPLES", "COMBINATIONS", "Fundamental truths vs. novel mixtures"),
    ("PATTERNS", "ANOMALIES", "The regular vs. the irregular"),
    ("CAUSES", "CHAINS-OF-CONSEQUENCES", "Where it comes from vs. where it leads"),
    ("ALTERNATIVES", "LIMITATIONS", "What else is possible vs. what constrains the possible"),
    ("INVERSIONS", "PATTERNS", "Reversing the pattern vs. following it"),
    ("SYSTEMS", "ANALYSES", "The whole vs. the parts"),
    ("ORIGINS", "TRANSFORMATIONS", "Where it started vs. how it changed"),
    ("PROCESSES", "FIRST PRINCIPLES", "How it works vs. why it works"),
    ("PERSPECTIVES", "FIRST PRINCIPLES", "Relative viewpoints vs. absolute foundations"),
    ("PARADOXES", "PATTERNS", "What seems contradictory vs. what seems consistent"),
]

# Keywords that indicate similar conceptual territory between lenses.
# Used to detect convergences.
CONVERGENCE_GROUPS: list[dict[str, str | list[str]]] = [
    {"theme": "structure", "members": ["ANALYSES", "SYSTEMS", "HIERARCHIES", "PATTERNS", "NETWORKS"]},
    {"theme": "change", "members": ["TRANSFORMATIONS", "PROCESSES", "CHANGES", "CYCLES", "ORIGINS"]},
    {"theme": "evaluation", "members": ["EXCELLENCES", "BADS", "LIMITATIONS", "ALTERNATIVES"]},
    {"theme": "causality", "members": ["CAUSES", "CHAINS-OF-CONSEQUENCES", "PROCESSES", "ORIGINS"]},
    {"theme": "novelty", "members": ["ANOMALIES", "PARADOXES", "INVERSIONS", "COMBINATIONS"]},
    {"theme": "perspective", "members": ["PERSPECTIVES", "ANALOGIES", "OPPOSITES", "DIFFERENCES"]},
    {"theme": "foundations", "members": ["FIRST PRINCIPLES", "CONCEPTS", "ORIGINS", "CAUSES"]},
]


def synthesize(result: ReasoningResult) -> SynthesisResult:
    """Synthesize insights across lenses in a reasoning result."""
    lens_themes = [l.division.theme for l in result.lenses]
    problem = result.problem
    snippet = problem[:60]

    tensions = find_tensions(lens_themes, snippet)
    convergences = find_convergences(lens_themes, snippet)
    surprises = find_surprises(result.lenses, snippet)
    summary = generate_summary(result, tensions, convergences, surprises)

    return SynthesisResult(
        tensions=tensions,
        convergences=convergences,
        surprises=surprises,
        summary=summary,
    )


def find_tensions(themes: list[str], snippet: str) -> list[Tension]:
    """Find tensions between opposing lenses."""
    theme_set = set(themes)
    tensions: list[Tension] = []

    for t1, t2, base_description in TENSION_PAIRS:
        if t1 in theme_set and t2 in theme_set:
            tensions.append(
                Tension(
                    lens1=t1,
                    lens2=t2,
                    description=f'{base_description} — for "{snippet}": {t1} and {t2} pull in opposite directions. The space between them may contain the key insight.',
                )
            )

    return tensions


def find_convergences(themes: list[str], snippet: str) -> list[Convergence]:
    """Find convergences where multiple lenses point in similar directions."""
    theme_set = set(themes)
    convergences: list[Convergence] = []

    for group in CONVERGENCE_GROUPS:
        matching_members = [m for m in group["members"] if m in theme_set]
        if len(matching_members) >= 2:
            convergences.append(
                Convergence(
                    lenses=matching_members,
                    description=f"Multiple lenses converge on {group['theme']}: {', '.join(matching_members)} all examine \"{snippet}\" through the lens of {group['theme']}. Where they agree is likely a strong signal.",
                )
            )

    return convergences


def find_surprises(lenses: list[LensResult], snippet: str) -> list[Surprise]:
    """Find surprises — unexpected cross-domain connections from each lens."""
    surprises: list[Surprise] = []

    for lens in lenses:
        # Look at cross-domain prompts for unexpected connections
        if len(lens.cross_domain_prompts) > 0:
            # Pick the most "distant" cross-domain prompt (last one, which
            # typically comes from a different organon list than the first)
            most_distant = lens.cross_domain_prompts[-1]
            surprises.append(
                Surprise(
                    lens=lens.division.theme,
                    description=f"{lens.division.theme} surfaces an unexpected connection: {most_distant}",
                )
            )

    return surprises


def generate_summary(
    result: ReasoningResult,
    tensions: list[Tension],
    convergences: list[Convergence],
    surprises: list[Surprise],
) -> str:
    """Generate a summary paragraph tying together tensions, convergences, and surprises."""
    problem = result.problem
    lens_count = len(result.lenses)
    themes = [l.division.theme for l in result.lenses]
    parts: list[str] = []

    parts.append(
        f'Analyzing "{problem}" through {lens_count} ideonomic lens{"" if lens_count == 1 else "es"} ({", ".join(themes)}):'
    )

    if len(tensions) > 0:
        tension_pairs = ", ".join([f"{t.lens1}\u2194{t.lens2}" for t in tensions])
        parts.append(
            f'{len(tensions)} productive tension{"" if len(tensions) == 1 else "s"} found ({tension_pairs}). These opposing perspectives are where breakthrough insights often hide.'
        )

    if len(convergences) > 0:
        conv_themes = "; ".join(["+".join(c.lenses) for c in convergences])
        parts.append(
            f'{len(convergences)} convergence{"" if len(convergences) == 1 else "s"} detected ({conv_themes}). Multiple lenses pointing in the same direction suggests a strong underlying pattern.'
        )

    if len(surprises) > 0:
        parts.append(
            f'{len(surprises)} cross-domain surprise{"" if len(surprises) == 1 else "s"} — unexpected connections that may open new avenues of thinking.'
        )

    if len(tensions) == 0 and len(convergences) == 0:
        parts.append(
            "The selected lenses explore independent angles. Consider adding complementary divisions to find tensions or convergences."
        )

    return " ".join(parts)
