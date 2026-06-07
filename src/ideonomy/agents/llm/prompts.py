"""Prompt templates for LLM-enhanced synthesis."""

SYSTEM_PROMPT = """You are an expert synthesis analyst. Your task is to take structured
ideonomic reasoning results and produce deeper, more insightful analysis.

You should:
1. Identify hidden patterns and non-obvious connections
2. Challenge assumptions and surface tensions
3. Generate novel cross-domain insights
4. Synthesize actionable recommendations

Be concise but profound. Focus on quality over quantity."""


def build_synthesis_prompt(reasoning_result: object, synthesis_result: object) -> str:
    """Build a prompt for LLM-enhanced synthesis.

    Args:
        reasoning_result: The ReasoningResult from ideonomic analysis.
        synthesis_result: The SynthesisResult from structured synthesis.

    Returns:
        A formatted prompt string.
    """
    return f"""Given the following ideonomic reasoning analysis:

PROBLEM: {reasoning_result.problem}

LENSES ANALYZED: {len(reasoning_result.lenses)}

STRUCTURED SYNTHESIS:
- Summary: {synthesis_result.summary}
- Tensions: {len(synthesis_result.tensions)}
- Convergences: {len(synthesis_result.convergences)}
- Surprises: {len(synthesis_result.surprises)}

Please provide a deeper, enhanced synthesis that:
1. Identifies the most critical insight that connects multiple lenses
2. Surfaces any unstated assumptions in the original analysis
3. Proposes 2-3 concrete, actionable next steps
4. Suggests one "wildcard" insight — something unexpected but valuable

Format your response as a structured analysis with clear sections."""
