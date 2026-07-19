"""Secure local generation and storage of training credentials."""

from __future__ import annotations

import secrets
import string
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class Credential:
    username: str
    region: str
    role: str
    password: str


def _password(length: int) -> str:
    if length < 16:
        raise ValueError("Generated credential length must be at least 16")
    alphabet = string.ascii_letters + string.digits + "!@#%_-"
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(c.islower() for c in value)
            and any(c.isupper() for c in value)
            and any(c.isdigit() for c in value)
        ):
            return value


def generate_credentials(
    users: Iterable[dict[str, Any]], length: int = 20, classroom_password: str | None = None
) -> tuple[Credential, ...]:
    """Generate unique passwords unless an instructor explicitly supplies an override."""
    credentials = []
    for user in users:
        credentials.append(
            Credential(
                username=str(user["username"]),
                region=str(user["region"]),
                role=str(user["role"]),
                password=classroom_password or _password(length),
            )
        )
    return tuple(credentials)


def write_credentials(path: Path, credentials: Iterable[Credential]) -> None:
    """Write the only plaintext credential copy with restrictive POSIX permissions."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lines = [
        "THE REALMS LAB - TRAINING CREDENTIALS",
        "Protect this file. It grants access to lab systems.",
        "Do not commit or share it. These credentials are for this isolated lab only.",
        "",
    ]
    for item in credentials:
        lines.extend(
            (
                f"Username: {item.username}",
                f"Region: {item.region}",
                f"Role: {item.role}",
                f"Password: {item.password}",
                "",
            )
        )
    path.write_text("\n".join(lines), encoding="utf-8")
    path.chmod(0o600)
