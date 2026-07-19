"""Timestamped operation logging with credential redaction."""

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path

_SECRET_PATTERNS = (
    re.compile(r"(?i)(password|passwd|token|secret)(\s*[:=]\s*)([^\s,;]+)"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
)


def redact(text: str) -> str:
    """Remove common plaintext password/token forms before logging."""
    cleaned = _SECRET_PATTERNS[0].sub(r"\1\2[REDACTED]", text)
    return _SECRET_PATTERNS[1].sub("[REDACTED]", cleaned)


class RedactingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return redact(super().format(record))


def configure_logging(log_dir: Path, operation: str, verbose: bool = False) -> Path:
    """Configure root file and console logging; return the timestamped log path."""
    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    path = log_dir / f"{operation}-{stamp}.log"
    logger = logging.getLogger()
    logger.handlers.clear()
    logger.setLevel(logging.DEBUG)
    file_handler = logging.FileHandler(path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(RedactingFormatter("%(asctime)s %(levelname)s %(message)s"))
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(RedactingFormatter("%(message)s"))
    logger.addHandler(file_handler)
    logger.addHandler(console)
    return path
