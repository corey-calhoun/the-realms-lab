from pathlib import Path

import pytest

from realms_lab.config import ConfigError, deep_merge, load_yaml, validate_macs, validate_networks


def test_deep_merge_replaces_lists_and_merges_mappings() -> None:
    base = {"lab": {"mode": "guided", "tags": ["old"], "nested": {"a": 1}}}
    override = {"lab": {"tags": ["new"], "nested": {"b": 2}}}
    assert deep_merge(base, override) == {
        "lab": {"mode": "guided", "tags": ["new"], "nested": {"a": 1, "b": 2}}
    }


def test_load_yaml_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_yaml(tmp_path / "missing.yml")


def test_load_yaml_rejects_non_mapping(tmp_path: Path) -> None:
    path = tmp_path / "bad.yml"
    path.write_text("- item\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="mapping"):
        load_yaml(path)


def test_network_validation_rejects_overlap() -> None:
    with pytest.raises(ConfigError, match="overlap"):
        validate_networks({"one": "10.10.0.0/16", "two": "10.10.10.0/24"})


def test_duplicate_machine_mac_is_rejected() -> None:
    machines = {
        "one": {"nat_mac": "020000000001", "mac": "020000000002"},
        "two": {"mac": "020000000002", "interfaces": []},
    }
    with pytest.raises(ConfigError, match="duplicate"):
        validate_macs(machines)


def test_network_validation_accepts_distinct_networks() -> None:
    validate_networks({"a": "10.10.10.0/24", "b": "10.20.10.0/24"})
