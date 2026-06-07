"""Integration tests for LangGraph subgraph usage."""

import pytest
from langgraph.constants import END, START
from langgraph.graph import StateGraph

from ideonomy.agents.graph import build_subgraph
from ideonomy.agents.state import IdeonomyState
from ideonomy.models import ReasoningOptions


@pytest.mark.agents
def test_subgraph_compilation():
    """build_subgraph() should compile without errors."""
    subgraph = build_subgraph()
    assert subgraph is not None


@pytest.mark.agents
def test_subgraph_compilation_with_auto_synthesize():
    """build_subgraph(auto_synthesize=True) should compile without errors."""
    subgraph = build_subgraph(auto_synthesize=True)
    assert subgraph is not None


@pytest.mark.agents
def test_subgraph_embedding():
    """A subgraph can be added as a node in a larger StateGraph."""
    subgraph = build_subgraph()

    # Build a larger graph that embeds the subgraph as a node
    builder = StateGraph(IdeonomyState)
    builder.add_node("ideonomy_subgraph", subgraph)
    builder.add_edge(START, "ideonomy_subgraph")
    builder.add_edge("ideonomy_subgraph", END)

    graph = builder.compile()
    assert graph is not None

    # The graph should be runnable end-to-end
    result = graph.invoke(
        {
            "problem": "How do I debug a memory leak in production?",
            "options": ReasoningOptions(),
        }
    )
    assert result is not None
    assert "reasoning_result" in result
    assert result["reasoning_result"] is not None
    assert len(result["reasoning_result"].lenses) > 0


@pytest.mark.agents
def test_subgraph_embedding_with_auto_synthesize():
    """A compiled subgraph with auto_synthesize can be embedded in a larger graph."""
    subgraph = build_subgraph(auto_synthesize=True)

    builder = StateGraph(IdeonomyState)
    builder.add_node("ideonomy_subgraph", subgraph)
    builder.add_edge(START, "ideonomy_subgraph")
    builder.add_edge("ideonomy_subgraph", END)

    graph = builder.compile()
    result = graph.invoke(
        {
            "problem": "How do I debug a memory leak in production?",
            "options": ReasoningOptions(),
        }
    )
    assert result is not None
    assert "synthesis_result" in result
    assert result["synthesis_result"] is not None
    assert len(result["synthesis_result"].summary) > 0
