"""CLI entry point — Typer port of the TypeScript ideonomy CLI."""

from __future__ import annotations

import json

import typer

from ideonomy.core.chain import chain
from ideonomy.core.drill import drill
from ideonomy.core.engine import reason
from ideonomy.core.sessions import SessionStore
from ideonomy.core.synthesis import synthesize
from ideonomy.data.divisions import reasoning_divisions, reasoning_divisions_by_theme
from ideonomy.data.profiles import profiles
from ideonomy.formatters.json import format_json
from ideonomy.formatters.markdown import format_concise, format_markdown
from ideonomy.models import ReasoningOptions, ReasoningProfile, ReasoningResult, SessionEntryInput, SynthesisResult

app = typer.Typer()
session_app = typer.Typer()
app.add_typer(session_app, name="session", help="Manage reasoning sessions")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_options(
    profile: str | None = None,
    divisions: str | None = None,
    lenses: int | None = None,
) -> ReasoningOptions:
    """Build ReasoningOptions from CLI arguments."""
    opts: ReasoningOptions = ReasoningOptions()
    if profile is not None:
        opts.profile = profile
    if divisions is not None:
        opts.divisions = [d.strip() for d in divisions.split(",")]
    if lenses is not None:
        opts.lens_count = lenses
    return opts


def _save_to_session(session_id: str, entry_type: str, result: ReasoningResult, meta: dict | None = None) -> None:
    """Save a result to a session."""
    store = SessionStore()
    store.add_entry(session_id, SessionEntryInput(type=entry_type, result=result, meta=meta))
    typer.echo(f"📎 Saved to session {session_id}\n")


def _print_synthesis_markdown(syn: SynthesisResult) -> None:
    """Print a synthesis result in Markdown format."""
    typer.echo(syn.summary)
    if syn.tensions:
        typer.echo("\n# Tensions\n")
        for t in syn.tensions:
            typer.echo(f"- **{t.lens1} ↔ {t.lens2}:** {t.description}")
    if syn.convergences:
        typer.echo("\n# Convergences\n")
        for c in syn.convergences:
            typer.echo(f"- **{' + '.join(c.lenses)}:** {c.description}")
    if syn.surprises:
        typer.echo("\n# Surprises\n")
        for s in syn.surprises:
            typer.echo(f"- **{s.lens}:** {s.description}")


# ---------------------------------------------------------------------------
# reason
# ---------------------------------------------------------------------------

@app.command(name="reason")
def reason_cmd(
    problem: str = typer.Argument(..., help="The problem or question to analyze"),
    profile: str | None = typer.Option(None, "--profile", "-p", help="Use a specific reasoning profile"),
    divisions: str | None = typer.Option(None, "--divisions", "-d", help="Comma-separated division themes"),
    lenses: int | None = typer.Option(None, "--lenses", "-l", help="Number of lenses to generate"),
    session: str | None = typer.Option(None, "--session", "-s", help="Add result to an existing session"),
    synthesize_flag: bool = typer.Option(False, "--synthesize", help="Include synthesis of tensions/convergences/surprises"),
    json_flag: bool = typer.Option(False, "--json", help="Output as JSON"),
    concise: bool = typer.Option(False, "--concise", help="Output concise format (core questions only)"),
) -> None:
    """Analyze a problem through ideonomic lenses."""
    options = _build_options(profile, divisions, lenses)
    result = reason(problem, options)

    if session:
        _save_to_session(session, "reason", result)

    if json_flag:
        output: dict = result.model_dump(by_alias=True)
        if synthesize_flag:
            syn = synthesize(result)
            output["synthesis"] = syn.model_dump(by_alias=True)
        typer.echo(json.dumps(output, indent=2))
    elif concise:
        typer.echo(format_concise(result))
        if synthesize_flag:
            syn = synthesize(result)
            typer.echo("\n--- Synthesis ---")
            typer.echo(syn.summary)
    else:
        typer.echo(format_markdown(result))
        if synthesize_flag:
            _print_synthesis_markdown(synthesize(result))


# ---------------------------------------------------------------------------
# drill
# ---------------------------------------------------------------------------

@app.command(name="drill")
def drill_cmd(
    theme: str = typer.Argument(..., help="Division theme to drill into (e.g., ANALOGIES)"),
    problem: str = typer.Argument(..., help="The problem or question to analyze"),
    session: str | None = typer.Option(None, "--session", "-s", help="Add result to an existing session"),
    json_flag: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Go deeper on a single division — expanded analysis with sub-questions."""
    result = drill(theme, problem)

    if session:
        # Wrap drill result in a ReasoningResult-compatible structure for session storage
        session_result = reason(problem, ReasoningOptions(divisions=[theme]))
        _save_to_session(
            session,
            "drill",
            session_result,
            meta={"drilledTheme": theme, "subQuestions": result.sub_questions},
        )

    if json_flag:
        typer.echo(json.dumps(result.model_dump(by_alias=True), indent=2))
    else:
        typer.echo(f"# 🔍 Deep Dive: {result.division.theme} ({result.division.binomen})\n")
        typer.echo(f"> {result.core_question}\n")

        typer.echo("## Guiding Questions")
        for i, q in enumerate(result.guiding_questions):
            typer.echo(f"{i + 1}. {q}")

        typer.echo("\n## Sub-Questions (Deeper Exploration)")
        for i, q in enumerate(result.sub_questions):
            typer.echo(f"{i + 1}. {q}")

        typer.echo("\n## Cross-Domain Sparks (Expanded)")
        for prompt in result.cross_domain_prompts:
            typer.echo(f"- {prompt}")

        typer.echo("\n## Conceptual Palette (Expanded)")
        for entry in result.relevant_organon_items:
            typer.echo(f"**{entry['list']}:** {', '.join(entry['items'])}")


# ---------------------------------------------------------------------------
# chain
# ---------------------------------------------------------------------------

@app.command(name="chain")
def chain_cmd(
    source: str = typer.Argument(..., help="Source division theme (e.g., ANALOGIES)"),
    target: str = typer.Argument(..., help="Target division theme (e.g., PARADOXES)"),
    problem: str = typer.Argument(..., help="The problem or question to analyze"),
    session: str | None = typer.Option(None, "--session", "-s", help="Add result to an existing session"),
    json_flag: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Chain two lenses — apply output of one as input to another."""
    source_result = reason(problem, ReasoningOptions(divisions=[source], lens_count=1))
    result = chain(source_result.lenses[0], target, problem)

    if session:
        session_result = reason(problem, ReasoningOptions(divisions=[source, target]))
        _save_to_session(
            session,
            "chain",
            session_result,
            meta={"sourceLens": source, "targetLens": target, "bridgeInsights": result.bridge_insights},
        )

    if json_flag:
        typer.echo(json.dumps(result.model_dump(by_alias=True), indent=2))
    else:
        typer.echo(f"# ⛓️ Chain: {result.source_lens} → {result.target_lens}\n")
        typer.echo(f"**Problem:** {problem}\n")

        typer.echo("## Bridge Insights")
        for i, insight in enumerate(result.bridge_insights):
            typer.echo(f"{i + 1}. {insight}")

        typer.echo("\n## Chain Prompts (Intersection Zone)")
        for prompt in result.chain_prompts:
            typer.echo(f"- {prompt}")

        typer.echo(f"\n## Target Analysis: {result.result.division.theme}")
        typer.echo(f"> {result.result.core_question}\n")
        for i, q in enumerate(result.result.guiding_questions):
            typer.echo(f"{i + 1}. {q}")


# ---------------------------------------------------------------------------
# synthesize
# ---------------------------------------------------------------------------

@app.command(name="synthesize")
def synthesize_cmd(
    problem: str = typer.Argument(..., help="The problem or question to analyze"),
    profile: str | None = typer.Option(None, "--profile", "-p", help="Use a specific reasoning profile"),
    divisions: str | None = typer.Option(None, "--divisions", "-d", help="Comma-separated division themes"),
    lenses: int | None = typer.Option(None, "--lenses", "-l", help="Number of lenses"),
    json_flag: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Synthesize insights across lenses — find tensions, convergences, surprises."""
    options = _build_options(profile, divisions, lenses)
    result = reason(problem, options)
    syn = synthesize(result)

    if json_flag:
        typer.echo(
            json.dumps(
                {
                    "reasoning": result.model_dump(by_alias=True),
                    "synthesis": syn.model_dump(by_alias=True),
                },
                indent=2,
            )
        )
    else:
        typer.echo("# 🧬 Synthesis\n")
        typer.echo(syn.summary)

        if syn.tensions:
            typer.echo("\n## ⚡ Tensions")
            for t in syn.tensions:
                typer.echo(f"\n### {t.lens1} ↔ {t.lens2}")
                typer.echo(t.description)

        if syn.convergences:
            typer.echo("\n## 🎯 Convergences")
            for c in syn.convergences:
                typer.echo(f"\n### {' + '.join(c.lenses)}")
                typer.echo(c.description)

        if syn.surprises:
            typer.echo("\n## 💡 Surprises")
            for s in syn.surprises:
                typer.echo(f"\n### {s.lens}")
                typer.echo(s.description)


# ---------------------------------------------------------------------------
# session
# ---------------------------------------------------------------------------

@session_app.command("create")
def session_create(problem: str = typer.Argument(..., help="The problem this session explores")) -> None:
    """Create a new reasoning session."""
    store = SessionStore()
    session = store.create(problem)
    typer.echo(f"✅ Session created: {session.id}")
    typer.echo(f"   Problem: {session.problem}")
    typer.echo(f"\nUse --session {session.id} with reason/drill/chain to build on it.")


@session_app.command("list")
def session_list() -> None:
    """List all sessions."""
    store = SessionStore()
    sessions = store.list_sessions()
    if not sessions:
        typer.echo("No sessions found.")
        return
    for s in sessions:
        entry_count = len(s.history)
        themes = store.get_explored_themes(s.id)
        typer.echo(f"{s.id}  \"{s.problem}\"")
        typer.echo(f"  {entry_count} entries | Updated: {s.updated_at}")
        if themes:
            typer.echo(f"  Explored: {', '.join(themes)}")
        typer.echo()


@session_app.command("show")
def session_show(
    id: str = typer.Argument(..., help="Session ID"),
    json_flag: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Show session details."""
    store = SessionStore()
    session = store.load(id)
    if session is None:
        typer.echo(f"Session not found: {id}", err=True)
        raise typer.Exit(1)

    if json_flag:
        typer.echo(session.model_dump_json(by_alias=True, indent=2))
    else:
        typer.echo(f"# Session: {session.id}\n")
        typer.echo(f"**Problem:** {session.problem}")
        typer.echo(f"**Created:** {session.created_at}")
        typer.echo(f"**Updated:** {session.updated_at}")
        typer.echo(f"**Entries:** {len(session.history)}\n")

        for i, entry in enumerate(session.history):
            themes = ", ".join(l.division.theme for l in entry.result.lenses)
            typer.echo(f"{i + 1}. [{entry.type}] {entry.timestamp} — {themes}")
            if entry.meta:
                typer.echo(f"   Meta: {json.dumps(entry.meta)}")


@session_app.command("delete")
def session_delete(id: str = typer.Argument(..., help="Session ID")) -> None:
    """Delete a session."""
    store = SessionStore()
    if store.delete(id):
        typer.echo(f"✅ Session {id} deleted.")
    else:
        typer.echo(f"Session not found: {id}", err=True)
        raise typer.Exit(1)


# ---------------------------------------------------------------------------
# profiles
# ---------------------------------------------------------------------------

@app.command(name="profiles")
def profiles_cmd() -> None:
    """List all available reasoning profiles."""
    for p in profiles:
        typer.echo(f"{p.id} — {p.name}")
        typer.echo(f"  {p.description}")
        typer.echo(f"  Divisions: {', '.join(p.division_themes)}")
        typer.echo()


# ---------------------------------------------------------------------------
# divisions
# ---------------------------------------------------------------------------

@app.command()
def divisions() -> None:
    """List all reasoning divisions."""
    for d in reasoning_divisions:
        typer.echo(f"{d.theme} ({d.binomen}) — {d.core_question}")


# ---------------------------------------------------------------------------
# division
# ---------------------------------------------------------------------------

@app.command()
def division(theme: str = typer.Argument(..., help="Division theme (e.g., ANALOGIES)")) -> None:
    """Show details for a specific division."""
    d = reasoning_divisions_by_theme.get(theme.upper())
    if not d:
        available = ", ".join(reasoning_divisions_by_theme.keys())
        typer.echo(f"Unknown division: {theme}", err=True)
        typer.echo(f"Available: {available}", err=True)
        raise typer.Exit(1)

    typer.echo(f"# {d.theme} ({d.binomen})")
    typer.echo()
    typer.echo(f"**Core Question:** {d.core_question}")
    typer.echo()
    typer.echo("**Keywords:** " + ", ".join(d.keywords))
    typer.echo()
    typer.echo("**Guiding Questions:**")
    for i, q in enumerate(d.guiding_questions):
        typer.echo(f"{i + 1}. {q}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """CLI entry point."""
    app()


if __name__ == "__main__":
    main()
