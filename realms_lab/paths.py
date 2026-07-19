"""Repository-scoped runtime paths."""

from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class RuntimePaths:
    """Paths for generated data that must never be committed."""

    root: Path

    @property
    def build(self) -> Path:
        return self.root / ".build"

    @property
    def logs(self) -> Path:
        return self.root / ".logs"

    @property
    def state(self) -> Path:
        return self.root / ".state"

    @property
    def local(self) -> Path:
        return self.root / ".local"

    @property
    def credentials(self) -> Path:
        return self.build / "credentials" / "realms-credentials.txt"

    def ensure(self) -> None:
        """Create private runtime directories idempotently."""
        for directory in (
            self.build,
            self.logs,
            self.state,
            self.local,
            self.credentials.parent,
        ):
            directory.mkdir(parents=True, exist_ok=True, mode=0o700)
            # Windows permissions do not use POSIX mode bits.
            with suppress(OSError):
                directory.chmod(0o700)
