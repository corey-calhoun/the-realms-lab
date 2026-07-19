"""JSON Schema validation for checked-in declarative documents."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from .config import ConfigError


def validate_document(kind: str, document: dict[str, Any], root: Path) -> None:
    path = root / "schemas" / f"{kind}.json"
    if not path.is_file():
        raise ConfigError(f"Schema not found: {path}")
    schema = json.loads(path.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(document), key=lambda e: list(e.path))
    if errors:
        locations = []
        for error in errors[:5]:
            where = ".".join(str(item) for item in error.path) or "<root>"
            locations.append(f"{where}: {error.message}")
        raise ConfigError(f"{kind} schema validation failed: {'; '.join(locations)}")
