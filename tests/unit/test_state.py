from pathlib import Path

import pytest

from realms_lab.state import BuildState, StateError, load_state, save_state


def test_state_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    expected = BuildState(lab="realms-micro", provider="virtualbox", mode="complete", stage=3)
    save_state(path, expected)
    assert load_state(path) == expected


def test_state_rejects_malformed_json(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(StateError, match="Invalid state"):
        load_state(path)
