"""Golden parity tests — Python ideonomy engine vs. TypeScript reference.

Each test runs the same input through both implementations and compares
key output fields. If a test fails, a unified diff is printed showing what
changed.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TS_REF_ROOT = Path("/tmp/ideonomy-ts-ref")
TS_CLI = TS_REF_ROOT / "dist" / "index.js"

PYTHONPATH = str(PROJECT_ROOT / "src")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run_ts(*args: str) -> dict:
    """Run the TypeScript CLI and return parsed JSON."""
    cmd = ["node", str(TS_CLI), *args, "--json"]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def _run_python(*args: str) -> dict:
    """Run the Python CLI and return parsed JSON."""
    cmd = [sys.executable, "-m", "ideonomy.cli", *args, "--json"]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=True,
        cwd=PROJECT_ROOT,
        env={**dict(subprocess.os.environ), "PYTHONPATH": PYTHONPATH},
    )
    return json.loads(result.stdout)


def _strip_timestamp(data: dict) -> dict:
    """Remove the timestamp from meta so it doesn't break determinism."""
    data = dict(data)
    if "meta" in data and isinstance(data["meta"], dict):
        data["meta"] = {k: v for k, v in data["meta"].items() if k != "timestamp"}
    return data


def _build_comparable(result: dict) -> dict:
    """Extract the key fields we care about for parity comparison."""
    comparable: dict = {
        "problem": result.get("problem"),
        "profile": {
            "id": result.get("profile", {}).get("id"),
            "name": result.get("profile", {}).get("name"),
            "description": result.get("profile", {}).get("description"),
            "divisionThemes": result.get("profile", {}).get("divisionThemes", []),
        },
        "lensCount": len(result.get("lenses", [])),
        "lenses": [],
    }

    for lens in result.get("lenses", []):
        lens_cmp: dict = {
            "theme": lens.get("division", {}).get("theme"),
            "coreQuestion": lens.get("coreQuestion"),
            "guidingQuestions": lens.get("guidingQuestions", []),
            "crossDomainPrompts": lens.get("crossDomainPrompts", []),
            "relevantOrganonItems": [
                {
                    "list": item.get("list"),
                    "items": item.get("items", []),
                }
                for item in lens.get("relevantOrganonItems", [])
            ],
        }
        comparable["lenses"].append(lens_cmp)

    if "synthesis" in result:
        syn = result["synthesis"]
        comparable["synthesis"] = {
            "tensionsCount": len(syn.get("tensions", [])),
            "convergencesCount": len(syn.get("convergences", [])),
            "surprisesCount": len(syn.get("surprises", [])),
            "summary": syn.get("summary"),
            "tensions": [
                {"lens1": t["lens1"], "lens2": t["lens2"], "description": t["description"]}
                for t in syn.get("tensions", [])
            ],
            "convergences": [
                {"lenses": c["lenses"], "description": c["description"]}
                for c in syn.get("convergences", [])
            ],
            "surprises": [
                {"lens": s["lens"], "description": s["description"]}
                for s in syn.get("surprises", [])
            ],
        }

    return comparable


def _diff(ts_data: dict, py_data: dict) -> str:
    """Return a unified diff between the two comparable outputs."""
    import difflib

    ts_json = json.dumps(ts_data, indent=2, ensure_ascii=False, sort_keys=True)
    py_json = json.dumps(py_data, indent=2, ensure_ascii=False, sort_keys=True)

    return "\n".join(
        difflib.unified_diff(
            ts_json.splitlines(),
            py_json.splitlines(),
            fromfile="TypeScript",
            tofile="Python",
            lineterm="",
        )
    )


def _assert_parity(ts_raw: dict, py_raw: dict) -> None:
    """Assert that the two raw outputs are parity-equivalent."""
    ts_cmp = _build_comparable(_strip_timestamp(ts_raw))
    py_cmp = _build_comparable(_strip_timestamp(py_raw))

    if ts_cmp != py_cmp:
        diff = _diff(ts_cmp, py_cmp)
        pytest.fail(f"Parity mismatch between TypeScript and Python:\n\n{diff}")


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------


class TestReasonParity:
    """Parity tests for the `reason` command."""

    def test_default_profile(self) -> None:
        """Basic reasoning with default profile."""
        problem = "How can I improve my research workflow?"
        ts = _run_ts("reason", problem)
        py = _run_python("reason", problem)
        _assert_parity(ts, py)

    def test_technical_profile(self) -> None:
        """Technical profile: server crash debugging."""
        problem = "How can I debug this server crash?"
        ts = _run_ts("reason", problem, "--profile", "technical")
        py = _run_python("reason", problem, "--profile", "technical")
        _assert_parity(ts, py)

    def test_creative_profile(self) -> None:
        """Creative profile: engagement."""
        problem = "How can I make this more engaging?"
        ts = _run_ts("reason", problem, "--profile", "creative")
        py = _run_python("reason", problem, "--profile", "creative")
        _assert_parity(ts, py)

    def test_explicit_divisions(self) -> None:
        """Explicit divisions override."""
        problem = "How can I improve my research workflow?"
        ts = _run_ts("reason", problem, "--divisions", "ANALOGIES,PARADOXES,CAUSES")
        py = _run_python("reason", problem, "--divisions", "ANALOGIES,PARADOXES,CAUSES")
        _assert_parity(ts, py)

    def test_synthesize(self) -> None:
        """Reason with synthesis enabled."""
        problem = "How can I improve my research workflow?"
        ts = _run_ts("reason", problem, "--synthesize")
        py = _run_python("reason", problem, "--synthesize")
        _assert_parity(ts, py)


class TestDrillParity:
    """Parity test for the `drill` command."""

    def test_drill(self) -> None:
        """Drill into a single division."""
        theme = "ANALOGIES"
        problem = "How can I improve my research workflow?"
        ts = _run_ts("drill", theme, problem)
        py = _run_python("drill", theme, problem)
        _assert_parity(ts, py)


class TestChainParity:
    """Parity test for the `chain` command."""

    def test_chain(self) -> None:
        """Chain two lenses."""
        source = "ANALOGIES"
        target = "PARADOXES"
        problem = "How can I improve my research workflow?"
        ts = _run_ts("chain", source, target, problem)
        py = _run_python("chain", source, target, problem)
        _assert_parity(ts, py)
