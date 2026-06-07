"""LLM-enhanced synthesis node logic."""

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from ideonomy.agents.llm.prompts import SYSTEM_PROMPT, build_synthesis_prompt
from ideonomy.models import ReasoningResult, SynthesisResult


async def llm_enhance_synthesis(
    llm: Any,
    reasoning_result: ReasoningResult,
    synthesis_result: SynthesisResult,
) -> SynthesisResult:
    """Use an LLM to generate deeper insights from structured synthesis.

    Args:
        llm: A LangChain-compatible chat model.
        reasoning_result: The original reasoning result.
        synthesis_result: The structured synthesis result.

    Returns:
        A new SynthesisResult with enhanced insights.
    """
    prompt = build_synthesis_prompt(reasoning_result, synthesis_result)
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ]

    response = await llm.ainvoke(messages)
    content = str(response.content)

    # Append the LLM insight to the existing summary
    enhanced_summary = f"{synthesis_result.summary}\n\n--- Enhanced Insights ---\n{content}"

    return SynthesisResult(
        tensions=synthesis_result.tensions,
        convergences=synthesis_result.convergences,
        surprises=synthesis_result.surprises,
        summary=enhanced_summary,
    )
