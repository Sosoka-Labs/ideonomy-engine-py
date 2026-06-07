"""Persistent reasoning sessions — save, load, and build on reasoning over time."""

from __future__ import annotations

import json
import os
import secrets
from datetime import datetime
from pathlib import Path

from ideonomy.models import LensResult, Session, SessionEntry, SessionEntryInput

# Default session storage directory (configurable via IDEONOMY_SESSIONS_DIR env)
DEFAULT_DIR = os.environ.get("IDEONOMY_SESSIONS_DIR") or (
    Path.home() / ".ideonomy" / "sessions"
)


def _generate_id() -> str:
    """Generate a short unique session ID."""
    return secrets.token_hex(6)


class SessionStore:
    """Session store — manages persistent sessions on disk."""

    def __init__(self, dir: str | Path | None = None) -> None:
        """Initialize with optional directory path."""
        self.dir = Path(dir) if dir is not None else Path(DEFAULT_DIR)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _file_path(self, id: str) -> Path:
        return self.dir / f"{id}.json"

    def create(self, problem: str) -> Session:
        """Create a new session."""
        now = datetime.now().isoformat()
        session = Session(
            id=_generate_id(),
            problem=problem,
            created_at=now,
            updated_at=now,
            history=[],
        )
        self._write_session(session)
        return session

    def load(self, id: str) -> Session | None:
        """Load a session by ID. Returns None if not found."""
        path = self._file_path(id)
        if not path.exists():
            return None
        data = path.read_text(encoding="utf-8")
        return Session.model_validate_json(data)

    def list_sessions(self) -> list[Session]:
        """List all sessions, sorted by updatedAt descending."""
        if not self.dir.exists():
            return []
        sessions: list[Session] = []
        for path in self.dir.iterdir():
            if path.suffix == ".json" and path.is_file():
                data = path.read_text(encoding="utf-8")
                sessions.append(Session.model_validate_json(data))
        sessions.sort(key=lambda s: s.updated_at, reverse=True)
        return sessions

    def delete(self, id: str) -> bool:
        """Delete a session. Returns True if deleted, False if not found."""
        path = self._file_path(id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def add_entry(self, id: str, input: SessionEntryInput) -> Session:
        """Add an entry to a session's history."""
        session = self.load(id)
        if session is None:
            raise ValueError(f"Session not found: {id}")

        entry = SessionEntry(
            type=input.type,
            timestamp=datetime.now().isoformat(),
            result=input.result,
            meta=input.meta,
        )

        session.history.append(entry)
        session.updated_at = datetime.now().isoformat()
        self._write_session(session)
        return session

    def get_all_lenses(self, id: str) -> list[LensResult]:
        """Get all lenses from all reasoning entries in a session."""
        session = self.load(id)
        if session is None:
            return []
        return [
            lens
            for entry in session.history
            if entry.type == "reason"
            for lens in entry.result.lenses
        ]

    def get_explored_themes(self, id: str) -> list[str]:
        """Get the themes of all divisions already explored in a session."""
        lenses = self.get_all_lenses(id)
        return list(dict.fromkeys(lens.division.theme for lens in lenses))

    def _write_session(self, session: Session) -> None:
        """Persist a session to disk."""
        path = self._file_path(session.id)
        path.write_text(session.model_dump_json(by_alias=True, indent=2), encoding="utf-8")


# --- Convenience functions using a default or custom store dir ---


def create_session(problem: str, dir: str | Path | None = None) -> Session:
    """Create a new session."""
    return SessionStore(dir).create(problem)


def load_session(id: str, dir: str | Path | None = None) -> Session | None:
    """Load a session by ID."""
    return SessionStore(dir).load(id)


def list_all_sessions(dir: str | Path | None = None) -> list[Session]:
    """List all sessions."""
    return SessionStore(dir).list_sessions()


def delete_session(id: str, dir: str | Path | None = None) -> bool:
    """Delete a session."""
    return SessionStore(dir).delete(id)


def add_entry(id: str, input: SessionEntryInput, dir: str | Path | None = None) -> Session:
    """Add an entry to a session."""
    return SessionStore(dir).add_entry(id, input)
