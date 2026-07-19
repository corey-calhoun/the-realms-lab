from pathlib import Path

from realms_lab.paths import RuntimePaths


def test_runtime_paths_are_scoped_to_repository(tmp_path: Path) -> None:
    paths = RuntimePaths(tmp_path)

    assert paths.build == tmp_path / ".build"
    assert paths.credentials == tmp_path / ".build" / "credentials" / "realms-credentials.txt"
    assert paths.logs == tmp_path / ".logs"
    assert paths.state == tmp_path / ".state"
    assert paths.local == tmp_path / ".local"


def test_runtime_paths_create_private_directories(tmp_path: Path) -> None:
    paths = RuntimePaths(tmp_path)
    paths.ensure()

    assert all(path.is_dir() for path in (paths.build, paths.logs, paths.state, paths.local))
    assert paths.credentials.parent.is_dir()
