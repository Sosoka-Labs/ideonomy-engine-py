"""JSON output formatting."""

from ideonomy.models import ReasoningResult


def format_json(result: ReasoningResult) -> str:
    """Format a reasoning result as pretty-printed JSON."""
    return result.model_dump_json(indent=2)
