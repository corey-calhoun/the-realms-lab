"""Atomic build-state tracking for deployment resume and recovery."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


class StateError(ValueError):
    """Raised when saved build state cannot be trusted."""


@dataclass(frozen=True, slots=True)
class BuildState:
    lab: str
    provider: str
    mode: str
    stage: int = 0
    status: str = "initialized"
    machines: dict[str, str] = field(default_factory=dict)
    last_error: str | None = None


def save_state(path: Path, state: BuildState) -> None:
    """Atomically persist state so interruption cannot leave partial JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(asdict(state), indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_state(path: Path) -> BuildState | None:
    """Load state, returning None when no deployment has started."""
    if not path.is_file():
        return None
    try:
        payload: Any = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise TypeError("state root is not an object")
        return BuildState(**payload)
    except (OSError, ValueError, TypeError) as exc:
        raise StateError(f"Invalid state file {path}: {exc}") from exc
