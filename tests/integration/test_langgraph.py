"""Integration tests for the LangGraph agent."""

import pytest

from ideonomy.agents.agent import IdeonomyAgent
from ideonomy.agents.graph import build_graph
from ideonomy.agents.nodes import (
    assemble_result_node,
    generate_lens_node,
    select_divisions_node,
    select_profile_node,
    synthesize_node,
)
from ideonomy.agents.state import IdeonomyState
from ideonomy.models import LensResult, ReasoningOptions, ReasoningResult, SynthesisResult


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_problem() -> str:
    """A sample problem for testing."""
    return "How can I design a scalable API architecture?"


@pytest.fixture
def sample_options() -> ReasoningOptions:
    """Default reasoning options."""
    return ReasoningOptions()


@pytest.fixture
def sample_state(sample_problem: str, sample_options: ReasoningOptions) -> IdeonomyState:
    """A minimal initial state for node testing."""
    return {
        "problem": sample_problem,
        "options": sample_options,
        "profile": None,
        "divisions": None,
        "division": None,
        "lenses": [],
        "reasoning_result": None,
        "synthesis_result": None,
        "error": None,
    }


# ---------------------------------------------------------------------------
# Graph compilation
# ---------------------------------------------------------------------------

def test_graph_compiles():
    """build_graph() should compile without errors."""
    graph = build_graph()
    compiled = graph.compile()
    assert compiled is not None


def test_graph_compiles_with_auto_synthesize():
    """build_graph(auto_synthesize=True) should compile without errors."""
    graph = build_graph(auto_synthesize=True)
    compiled = graph.compile()
    assert compiled is not None


# ---------------------------------------------------------------------------
# Profile selection
# ---------------------------------------------------------------------------

def test_select_profile_node_auto_selects(sample_state: IdeonomyState):
    """select_profile_node should auto-select a profile based on problem text."""
    result = select_profile_node(sample_state)
    assert "profile" in result
    assert isinstance(result["profile"], str)
    assert result["profile"] == "technical"  # "design", "scalable", "API" are technical keywords


def test_select_profile_node_respects_explicit_profile(sample_state: IdeonomyState):
    """select_profile_node should use the explicit profile when provided."""
    sample_state["options"] = ReasoningOptions(profile="creative")
    result = select_profile_node(sample_state)
    assert result["profile"] == "creative"


# ---------------------------------------------------------------------------
# Division selection
# ---------------------------------------------------------------------------

def test_select_divisions_node_with_profile(sample_state: IdeonomyState):
    """select_divisions_node should return divisions for the selected profile."""
    sample_state["profile"] = "general"
    result = select_divisions_node(sample_state)
    assert "divisions" in result
    assert isinstance(result["divisions"], list)
    assert len(result["divisions"]) > 0
    # General profile themes
    assert all(isinstance(d, str) for d in result["divisions"])


def test_select_divisions_node_with_explicit_divisions(sample_state: IdeonomyState):
    """select_divisions_node should respect explicit divisions in options."""
    sample_state["options"] = ReasoningOptions(divisions=["CAUSES", "PATTERNS"])
    result = select_divisions_node(sample_state)
    assert result["divisions"] == ["CAUSES", "PATTERNS"]


# ---------------------------------------------------------------------------
# Lens generation
# ---------------------------------------------------------------------------

def test_generate_lens_node_produces_valid_lens(sample_state: IdeonomyState):
    """generate_lens_node should produce a valid lens for a known division."""
    sample_state["division"] = "CAUSES"
    result = generate_lens_node(sample_state)
    assert "lenses" in result
    assert len(result["lenses"]) == 1
    lens_dict = result["lenses"][0]
    # Should be deserializable into LensResult
    lens = LensResult.model_validate(lens_dict)
    assert lens.division.theme == "CAUSES"
    assert lens.core_question
    assert len(lens.guiding_questions) > 0
    assert len(lens.cross_domain_prompts) > 0


def test_generate_lens_node_unknown_division(sample_state: IdeonomyState):
    """generate_lens_node should return an error for unknown division themes."""
    sample_state["division"] = "UNKNOWN_DIVISION"
    result = generate_lens_node(sample_state)
    assert "error" in result
    assert "Unknown division theme" in result["error"]


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def test_assemble_result_node(sample_state: IdeonomyState):
    """assemble_result_node should produce a valid ReasoningResult."""
    sample_state["profile"] = "general"
    # Generate two lenses and add them to state
    sample_state["division"] = "CAUSES"
    lens_result = generate_lens_node(sample_state)
    sample_state["lenses"] = lens_result["lenses"]

    sample_state["division"] = "PATTERNS"
    lens_result2 = generate_lens_node(sample_state)
    sample_state["lenses"].extend(lens_result2["lenses"])

    result = assemble_result_node(sample_state)
    assert "reasoning_result" in result
    reasoning = result["reasoning_result"]
    assert isinstance(reasoning, ReasoningResult)
    assert reasoning.problem == sample_state["problem"]
    assert reasoning.profile.id == "general"
    assert len(reasoning.lenses) == 2
    assert reasoning.meta.division_count == 2


# ---------------------------------------------------------------------------
# Synthesis
# ---------------------------------------------------------------------------

def test_synthesize_node(sample_state: IdeonomyState):
    """synthesize_node should produce a valid SynthesisResult."""
    # Build a full reasoning result first
    sample_state["profile"] = "general"
    sample_state["division"] = "CAUSES"
    sample_state["lenses"] = generate_lens_node(sample_state)["lenses"]
    sample_state["division"] = "PATTERNS"
    sample_state["lenses"].extend(generate_lens_node(sample_state)["lenses"])
    sample_state["division"] = "ALTERNATIVES"
    sample_state["lenses"].extend(generate_lens_node(sample_state)["lenses"])

    assemble_result = assemble_result_node(sample_state)
    sample_state["reasoning_result"] = assemble_result["reasoning_result"]

    result = synthesize_node(sample_state)
    assert "synthesis_result" in result
    synthesis = result["synthesis_result"]
    assert isinstance(synthesis, SynthesisResult)
    assert isinstance(synthesis.summary, str)
    assert len(synthesis.summary) > 0


def test_synthesize_node_no_reasoning_result(sample_state: IdeonomyState):
    """synthesize_node should return an error when no reasoning_result is present."""
    result = synthesize_node(sample_state)
    assert "error" in result


# ---------------------------------------------------------------------------
# End-to-end agent
# ---------------------------------------------------------------------------

@pytest.mark.agents
async def test_end_to_end_agent(sample_problem: str):
    """IdeonomyAgent.reason() should return a valid ReasoningResult."""
    agent = IdeonomyAgent()
    result = await agent.reason(sample_problem)
    assert isinstance(result, ReasoningResult)
    assert result.problem == sample_problem
    assert len(result.lenses) > 0
    assert result.meta.division_count == len(result.lenses)
    assert result.meta.profile_used


@pytest.mark.agents
async def test_profile_option(sample_problem: str):
    """IdeonomyAgent.reason(profile='technical') should return technical lenses."""
    agent = IdeonomyAgent()
    result = await agent.reason(sample_problem, profile="technical")
    assert result.profile.id == "technical"
    assert len(result.lenses) > 0
    # All lenses should belong to the technical profile's division themes
    technical_themes = set(result.profile.division_themes)
    for lens in result.lenses:
        assert lens.division.theme in technical_themes


@pytest.mark.agents
async def test_auto_synthesize(sample_problem: str):
    """IdeonomyAgent(auto_synthesize=True) should include synthesis in full graph output."""
    agent = IdeonomyAgent(auto_synthesize=True)
    full_result = await agent.graph.ainvoke(
        {
            "problem": sample_problem,
            "options": ReasoningOptions(),
        }
    )
    assert full_result["synthesis_result"] is not None
    assert isinstance(full_result["synthesis_result"], SynthesisResult)
    assert len(full_result["synthesis_result"].summary) > 0


@pytest.mark.agents
async def test_auto_synthesize_reason_method_returns_reasoning_result(sample_problem: str):
    """IdeonomyAgent.reason() still returns ReasoningResult even with auto_synthesize=True."""
    agent = IdeonomyAgent(auto_synthesize=True)
    result = await agent.reason(sample_problem)
    assert isinstance(result, ReasoningResult)
    assert len(result.lenses) > 0


@pytest.mark.agents
async def test_streaming(sample_problem: str):
    """IdeonomyAgent.reason_stream() should yield events."""
    agent = IdeonomyAgent()
    events = []
    async for event in agent.reason_stream(sample_problem):
        events.append(event)
    assert len(events) > 0
    # Every event should be a dict with expected keys
    for event in events:
        assert isinstance(event, dict)
        assert "event" in event
        assert "name" in event


@pytest.mark.agents
async def test_parallel_execution(sample_problem: str):
    """Multiple lens nodes should run in parallel (verified via event counts)."""
    agent = IdeonomyAgent()
    events = []
    async for event in agent.reason_stream(sample_problem):
        events.append(event)

    # Count events for generate_lens_node
    lens_events = [
        e
        for e in events
        if e.get("name") == "generate_lens_node" and e.get("event") == "on_chain_start"
    ]
    assert len(lens_events) > 1  # Multiple divisions => multiple parallel lens nodes


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

def test_error_handling_unknown_division():
    """Unknown division theme should produce an error in state."""
    state: IdeonomyState = {
        "problem": "Test",
        "options": ReasoningOptions(),
        "profile": None,
        "divisions": None,
        "division": "NOT_A_REAL_DIVISION",
        "lenses": [],
        "reasoning_result": None,
        "synthesis_result": None,
        "error": None,
    }
    result = generate_lens_node(state)
    assert "error" in result
    assert "Unknown division theme" in result["error"]
