from pathlib import Path

import yaml

from realms_lab.config import load_project_config

ROOT = Path(__file__).resolve().parent.parent


def test_all_checked_in_yaml_parses_to_mapping() -> None:
    paths = [
        *ROOT.glob("config/*.yml"),
        *ROOT.glob("labs/**/*.yml"),
        *ROOT.glob("providers/**/*.yml"),
    ]
    assert paths
    for path in paths:
        value = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(value, dict), path


def test_virtualbox_provider_contains_no_bridged_network() -> None:
    tracked = "\n".join(
        path.read_text(encoding="utf-8").lower()
        for path in (ROOT / "providers/virtualbox").glob("**/*")
        if path.is_file()
    )
    assert "public_network" not in tracked
    assert 'network "public_network"' not in tracked


def test_micro_has_exactly_three_required_machines() -> None:
    inventory = yaml.safe_load(
        (ROOT / "labs/realms-micro/inventory.yml").read_text(encoding="utf-8")
    )
    assert set(inventory["machines"]) == {"realms-router", "minas-core", "shire-server"}


def test_public_user_config_contains_no_password_field() -> None:
    users = yaml.safe_load((ROOT / "config/users.yml").read_text(encoding="utf-8"))["users"]
    assert all("password" not in user for user in users)
    assert all(user["username"] and user["region"] and user["role"] for user in users)


def test_supported_profiles_pass_schema_validation() -> None:
    for lab in ("realms-micro", "realms-light"):
        config = load_project_config(ROOT, lab, "virtualbox")
        assert config["lab"]["id"] == lab
        assert len(config["machines"]) >= 3
