from pathlib import Path

from realms_lab.initializer import initialize
from realms_lab.paths import RuntimePaths


def test_initialize_creates_runtime_tree_and_local_override(tmp_path: Path) -> None:
    example = tmp_path / "config" / "classroom.example.yml"
    example.parent.mkdir()
    example.write_text("classroom:\n  predictable_password: null\n", encoding="utf-8")

    result = initialize(tmp_path)

    paths = RuntimePaths(tmp_path)
    assert paths.credentials.parent.is_dir()
    assert (paths.local / "classroom.yml").is_file()
    assert result.created_override is True


def test_initialize_does_not_overwrite_local_override(tmp_path: Path) -> None:
    example = tmp_path / "config" / "classroom.example.yml"
    example.parent.mkdir()
    example.write_text("source: example\n", encoding="utf-8")
    local = tmp_path / ".local" / "classroom.yml"
    local.parent.mkdir()
    local.write_text("source: instructor\n", encoding="utf-8")

    result = initialize(tmp_path)

    assert local.read_text(encoding="utf-8") == "source: instructor\n"
    assert result.created_override is False
