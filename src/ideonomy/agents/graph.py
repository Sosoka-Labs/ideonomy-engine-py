"""LangGraph StateGraph builder for the Ideonomy engine."""

from langgraph.constants import END, START
from langgraph.graph import StateGraph
from langgraph.types import Send

from ideonomy.agents.nodes import (
    assemble_result_node,
    generate_lens_node,
    llm_enhance_synthesis_node,
    select_divisions_node,
    select_profile_node,
    synthesize_node,
)
from ideonomy.agents.state import IdeonomyState


def build_graph(auto_synthesize: bool = False, llm_enhance: bool = False):
    """Build and compile the Ideonomy LangGraph.

    Flow:
        START → select_profile_node → select_divisions_node
        → [parallel generate_lens_node for each division]
        → assemble_result_node → (synthesize_node if auto_synthesize)
        → (llm_enhance_synthesis_node if llm_enhance) → END
    """
    builder = StateGraph(IdeonomyState)

    # Register nodes
    builder.add_node("select_profile_node", select_profile_node)
    builder.add_node("select_divisions_node", select_divisions_node)
    builder.add_node("generate_lens_node", generate_lens_node)
    builder.add_node("assemble_result_node", assemble_result_node)
    builder.add_node("synthesize_node", synthesize_node)
    if llm_enhance:
        builder.add_node("llm_enhance_synthesis_node", llm_enhance_synthesis_node)

    # Linear edges
    builder.add_edge(START, "select_profile_node")
    builder.add_edge("select_profile_node", "select_divisions_node")

    # Parallel lens generation via Send
    def map_to_lenses(state: IdeonomyState):
        divisions = state.get("divisions") or []
        return [
            Send(
                "generate_lens_node",
                {
                    "problem": state["problem"],
                    "options": state["options"],
                    "division": d,
                },
            )
            for d in divisions
        ]

    builder.add_conditional_edges(
        "select_divisions_node",
        map_to_lenses,
        ["generate_lens_node"],
    )

    # After all lenses are generated, assemble the result
    builder.add_edge("generate_lens_node", "assemble_result_node")

    # Conditional: synthesize or end
    def route_after_assemble(state: IdeonomyState):
        if auto_synthesize:
            return "synthesize_node"
        return END

    builder.add_conditional_edges(
        "assemble_result_node",
        route_after_assemble,
        {"synthesize_node": "synthesize_node", END: END},
    )

    # Conditional: llm_enhance or end after synthesize
    if llm_enhance:

        def route_after_synthesize(state: IdeonomyState):
            if llm_enhance:
                return "llm_enhance_synthesis_node"
            return END

        builder.add_conditional_edges(
            "synthesize_node",
            route_after_synthesize,
            {
                "llm_enhance_synthesis_node": "llm_enhance_synthesis_node",
                END: END,
            },
        )
        builder.add_edge("llm_enhance_synthesis_node", END)
    else:
        builder.add_edge("synthesize_node", END)

    return builder


def build_subgraph(auto_synthesize: bool = False, llm_enhance: bool = False):
    """Build the ideonomy reasoning pipeline as a subgraph.

    Can be used in larger LangGraph applications as:
        builder.add_node("ideonomy", build_subgraph())
    """
    return build_graph(auto_synthesize=auto_synthesize, llm_enhance=llm_enhance).compile()

