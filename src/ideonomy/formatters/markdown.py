"""Markdown output formatting."""

from ideonomy.models import ReasoningResult


def format_markdown(result: ReasoningResult) -> str:
    """Format a reasoning result as rich Markdown."""
    lines: list[str] = []

    lines.append("# Ideonomic Analysis")
    lines.append("")
    lines.append(f"**Problem:** {result.problem}")
    lines.append(f"**Profile:** {result.profile.name} | **Lenses:** {len(result.lenses)}")
    lines.append("")
    lines.append("---")

    for lens in result.lenses:
        lines.append("")
        lines.append(f"## 🔍 {lens.division.theme} ({lens.division.binomen})")
        lines.append("")
        lines.append(f"> {lens.core_question}")
        lines.append("")

        lines.append("### Guiding Questions")
        for i, question in enumerate(lens.guiding_questions):
            lines.append(f"{i + 1}. {question}")
        lines.append("")

        lines.append("### Cross-Domain Sparks")
        for prompt in lens.cross_domain_prompts:
            lines.append(f"- {prompt}")
        lines.append("")

        lines.append("### Conceptual Palette")
        for entry in lens.relevant_organon_items:
            lines.append(f"**{entry['list']}:** {', '.join(entry['items'])}")
        lines.append("")
        lines.append("---")

    return "\n".join(lines)


def format_concise(result: ReasoningResult) -> str:
    """Format a reasoning result as concise output — just core questions."""
    lines: list[str] = []

    lines.append(f"# Ideonomic Analysis: {result.problem}")

    for lens in result.lenses:
        lines.append(f"{lens.division.theme}: {lens.core_question}")

    return "\n".join(lines)
