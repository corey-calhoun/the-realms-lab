"""YAML configuration loading, merging, and network safety validation."""

from __future__ import annotations

import ipaddress
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


class ConfigError(ValueError):
    """Raised when configuration is absent, malformed, or unsafe."""


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping without accepting arbitrary Python objects."""
    if not path.is_file():
        raise ConfigError(f"Configuration file not found: {path}")
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML in {path}: {exc}") from exc
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ConfigError(f"Configuration root must be a mapping: {path}")
    return value


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Deep-merge mappings; lists and scalars in the override replace base values."""
    result = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def validate_networks(networks: dict[str, str]) -> None:
    """Reject invalid or overlapping configured network ranges."""
    parsed: list[tuple[str, ipaddress.IPv4Network | ipaddress.IPv6Network]] = []
    for name, cidr in networks.items():
        try:
            network = ipaddress.ip_network(cidr, strict=True)
        except ValueError as exc:
            raise ConfigError(f"Invalid network {name}={cidr}: {exc}") from exc
        for other_name, other in parsed:
            if network.overlaps(other):
                raise ConfigError(
                    f"Networks overlap: {name} ({network}) and {other_name} ({other})"
                )
        parsed.append((name, network))


def load_project_config(
    root: Path, lab: str, provider: str, override: Path | None = None
) -> dict[str, Any]:
    """Load project, lab, provider, ignored-local, and explicit override files."""
    if lab not in {"realms-micro", "realms-light"}:
        raise ConfigError(f"Unknown lab: {lab}")
    if provider != "virtualbox":
        raise ConfigError(f"Unknown provider: {provider}")
    paths = [
        root / "config/defaults.yml",
        root / "config/providers.yml",
        root / "config/networks.yml",
        root / "config/users.yml",
        root / "config/roles.yml",
        root / f"labs/{lab}/lab.yml",
        root / f"labs/{lab}/inventory.yml",
        root / f"labs/{lab}/users.yml",
        root / f"labs/{lab}/validation.yml",
        root / f"providers/{provider}/provider.yml",
        root / f"providers/{provider}/networks.yml",
    ]
    merged: dict[str, Any] = {}
    for path in paths:
        merged = deep_merge(merged, load_yaml(path))
    local = root / ".local/classroom.yml"
    if local.is_file():
        merged = deep_merge(merged, load_yaml(local))
    if override is not None:
        merged = deep_merge(merged, load_yaml(override))
    return merged
