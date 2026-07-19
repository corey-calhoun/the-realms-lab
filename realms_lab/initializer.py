"""Initialize ignored local runtime configuration."""

import shutil
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

from .paths import RuntimePaths


@dataclass(frozen=True, slots=True)
class InitializationResult:
    created_override: bool
    override_path: Path


def initialize(root: Path) -> InitializationResult:
    """Create runtime directories and an instructor-owned local override once."""
    paths = RuntimePaths(root)
    paths.ensure()
    source = root / "config/classroom.example.yml"
    destination = paths.local / "classroom.yml"
    created = False
    if not destination.exists():
        if not source.is_file():
            raise FileNotFoundError(f"Classroom example configuration not found: {source}")
        shutil.copyfile(source, destination)
        with suppress(OSError):
            destination.chmod(0o600)
        created = True
    return InitializationResult(created_override=created, override_path=destination)
