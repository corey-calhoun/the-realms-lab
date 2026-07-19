"""YAML configuration loading, merging, and network safety validation."""

from __future__ import annotations

import ipaddress
import re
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


def validate_macs(machines: dict[str, Any]) -> None:
    """Require unique, locally administered unicast MACs across all adapters."""
    seen: dict[str, str] = {}
    for machine_name, machine in machines.items():
        entries = [
            ("nat", machine.get("nat_mac")),
            ("management", machine.get("mac")),
            *[
                (f"interface-{index}", interface.get("mac"))
                for index, interface in enumerate(machine.get("interfaces", []), start=1)
            ],
        ]
        for adapter_name, value in entries:
            if value is None:
                continue
            mac = str(value).upper()
            if not re.fullmatch(r"[0-9A-F]{12}", mac):
                raise ConfigError(f"Invalid MAC for {machine_name}/{adapter_name}: {value}")
            first_octet = int(mac[:2], 16)
            if first_octet & 1 or not first_octet & 2:
                raise ConfigError(
                    f"MAC must be locally administered unicast for "
                    f"{machine_name}/{adapter_name}: {value}"
                )
            if mac in seen:
                raise ConfigError(
                    f"duplicate MAC for {machine_name}/{adapter_name}; already used by {seen[mac]}"
                )
            seen[mac] = f"{machine_name}/{adapter_name}"


def load_project_config(
    root: Path, lab: str, provider: str, override: Path | None = None
) -> dict[str, Any]:
    """Load project, lab, provider, ignored-local, and explicit override files."""
    # Local import avoids a module cycle because schemas reports ConfigError.
    from .schemas import validate_document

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
        document = load_yaml(path)
        if path == root / f"labs/{lab}/lab.yml":
            validate_document("lab", document, root)
        elif path == root / f"labs/{lab}/inventory.yml":
            validate_document("inventory", document, root)
        elif path == root / "config/users.yml":
            validate_document("users", document, root)
        merged = deep_merge(merged, document)
    local = root / ".local/classroom.yml"
    if local.is_file():
        merged = deep_merge(merged, load_yaml(local))
    if override is not None:
        merged = deep_merge(merged, load_yaml(override))
    plan = merged.get("network_plan", {})
    topology_networks = {
        "management": plan.get("management"),
        "wan_transit": plan.get("wan_transit"),
    }
    for region_name, region in plan.get("regions", {}).items():
        if not isinstance(region, dict):
            continue
        for network_name, cidr in region.items():
            if network_name not in {"summary", "future", "restricted"}:
                topology_networks[f"{region_name}.{network_name}"] = cidr
    validate_networks(
        {name: cidr for name, cidr in topology_networks.items() if isinstance(cidr, str)}
    )
    validate_macs(merged.get("machines", {}))
    return merged
