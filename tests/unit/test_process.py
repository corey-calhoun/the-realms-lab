from pathlib import Path

import pytest

from realms_lab.process import CommandError, CommandRunner


def test_runner_captures_success(tmp_path: Path) -> None:
    result = CommandRunner(tmp_path / "run.log").run(["sh", "-c", "printf ok"])
    assert result.stdout == "ok"


def test_runner_raises_actionable_error(tmp_path: Path) -> None:
    with pytest.raises(CommandError, match="exit code 7"):
        CommandRunner(tmp_path / "run.log").run(["sh", "-c", "exit 7"], stage="network")
