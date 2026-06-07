"""IdeonomyAgent — high-level LangGraph-based reasoning agent."""

import asyncio
import os
import sqlite3
from typing import AsyncIterator, Any

from ideonomy.agents.graph import build_graph
from ideonomy.models import ReasoningOptions, ReasoningResult


try:
    from langgraph.checkpoint.sqlite import SqliteSaver
except ImportError:
    SqliteSaver = None  # type: ignore[misc, assignment]


class _AsyncSqliteSaverWrapper:
    """Async wrapper around sync SqliteSaver for use with async LangGraph methods."""

    def __init__(self, sync_saver: "SqliteSaver"):
        self._saver = sync_saver

    @property
    def config_specs(self):
        return self._saver.config_specs

    def get_next_version(self, current, channel):
        return self._saver.get_next_version(current, channel)

    async def aget_tuple(self, config):
        return await asyncio.to_thread(self._saver.get_tuple, config)

    async def aput(self, config, checkpoint, metadata, new_versions):
        return await asyncio.to_thread(
            self._saver.put, config, checkpoint, metadata, new_versions
        )

    async def aput_writes(self, config, writes, task_id, task_path=""):
        return await asyncio.to_thread(
            self._saver.put_writes, config, writes, task_id, task_path
        )

    async def alist(self, config, *, filter=None, before=None, limit=None):
        return await asyncio.to_thread(
            self._saver.list, config, filter=filter, before=before, limit=limit
        )

    async def aget(self, config):
        return await asyncio.to_thread(self._saver.get, config)

    async def adelete_thread(self, thread_id):
        return await asyncio.to_thread(self._saver.delete_thread, thread_id)


class IdeonomyAgent:
    """High-level agent for running ideonomic reasoning via LangGraph."""

    def __init__(self, auto_synthesize: bool = False, llm=None, checkpointer=None):
        self.graph = build_graph(
            auto_synthesize, llm_enhance=llm is not None
        ).compile(checkpointer=checkpointer)
        self.llm = llm

    @classmethod
    def with_llm(
        cls,
        provider: str,
        model: str | None = None,
        auto_synthesize: bool = True,
        **kwargs,
    ):
        """Create an agent with an LLM provider.

        Args:
            provider: LLM provider name (e.g. 'openai', 'anthropic').
            model: Model name to use. Defaults to provider-specific default.
            auto_synthesize: Whether to include synthesis in the graph.
            **kwargs: Additional arguments forwarded to the LLM constructor.

        Returns:
            An IdeonomyAgent instance with LLM enhancement enabled.
        """
        from ideonomy.agents.llm.providers import get_llm

        llm = get_llm(provider, model, **kwargs)
        return cls(auto_synthesize=auto_synthesize, llm=llm)

    @classmethod
    def with_sqlite(
        cls, auto_synthesize: bool = False, path: str = ".ideonomy/checkpoints.sqlite"
    ):
        """Create an agent with SQLite checkpointing.

        Args:
            auto_synthesize: Whether to include synthesis in the graph.
            path: Path to the SQLite database file.

        Returns:
            An IdeonomyAgent instance with SQLite checkpointing.
        """
        if SqliteSaver is None:
            raise ImportError(
                "langgraph.checkpoint.sqlite is required for SQLite checkpointing. "
                "Install with: poetry install --extras agents"
            )
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        conn = sqlite3.connect(path, check_same_thread=False)
        return cls(
            auto_synthesize,
            checkpointer=_AsyncSqliteSaverWrapper(SqliteSaver(conn)),
        )

    async def reason(
        self, problem: str, thread_id: str = "default", **options
    ) -> ReasoningResult:
        """Run the full reasoning graph and return the result."""
        result = await self.graph.ainvoke(
            {
                "problem": problem,
                "options": ReasoningOptions(**options),
                "llm": self.llm,
            },
            config={"configurable": {"thread_id": thread_id}},
        )
        return result["reasoning_result"]

    async def reason_stream(
        self, problem: str, thread_id: str = "default", **options
    ) -> AsyncIterator[Any]:
        """Stream reasoning events as the graph executes.

        Yields events from astream_events with version="v2".
        """
        async for event in self.graph.astream_events(
            {
                "problem": problem,
                "options": ReasoningOptions(**options),
                "llm": self.llm,
            },
            config={"configurable": {"thread_id": thread_id}},
            version="v2",
        ):
            yield event
