"""Safe subprocess execution with checked return codes and redacted logs."""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from .logging_utils import redact


class CommandError(RuntimeError):
    """A required external command failed."""


@dataclass(frozen=True, slots=True)
class CommandResult:
    argv: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


class CommandRunner:
    """Execute explicit argv lists; never invoke a shell implicitly."""

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        log_path.parent.mkdir(parents=True, exist_ok=True)

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        timeout: int = 600,
        stage: str = "command",
    ) -> CommandResult:
        if not argv or not all(isinstance(item, str) for item in argv):
            raise TypeError("Command argv must be a non-empty sequence of strings")
        try:
            completed = subprocess.run(
                list(argv),
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except FileNotFoundError as exc:
            raise CommandError(f"{stage} failed: required command not found: {argv[0]}") from exc
        except subprocess.TimeoutExpired as exc:
            raise CommandError(f"{stage} timed out after {timeout} seconds: {argv[0]}") from exc
        record = f"$ {' '.join(argv)}\n{completed.stdout}{completed.stderr}"
        with self.log_path.open("a", encoding="utf-8") as stream:
            stream.write(redact(record))
            if not record.endswith("\n"):
                stream.write("\n")
        logging.getLogger("realms").debug(redact(record).rstrip())
        result = CommandResult(
            tuple(argv), completed.returncode, completed.stdout, completed.stderr
        )
        if completed.returncode:
            raise CommandError(
                f"{stage} failed with exit code {completed.returncode}: {argv[0]}. "
                f"Review {self.log_path}"
            )
        return result
