"""Generate an Ansible inventory from Vagrant SSH configuration."""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Any

import yaml


def parse_ssh_config(text: str) -> dict[str, dict[str, str]]:
    hosts: dict[str, dict[str, str]] = {}
    current: dict[str, str] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition(" ")
        if key.lower() == "host":
            current = {}
            hosts[value.strip()] = current
        elif current is not None:
            current[key.lower()] = shlex.split(value.strip())[0] if value.strip() else ""
    return hosts


def write_inventory(
    path: Path,
    ssh_config: str,
    machines: dict[str, Any],
    network_plan: dict[str, Any] | None = None,
) -> Path:
    parsed = parse_ssh_config(ssh_config)
    hostvars: dict[str, Any] = {}
    for name, machine in machines.items():
        connection = parsed.get(name)
        if not connection:
            raise ValueError(f"Vagrant SSH configuration missing machine: {name}")
        hostvars[name] = {
            "ansible_host": connection.get("hostname", "127.0.0.1"),
            "ansible_port": int(connection.get("port", "22")),
            "ansible_user": connection.get("user", "vagrant"),
            "ansible_ssh_private_key_file": connection.get("identityfile"),
            "ansible_ssh_common_args": (
                "-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
            ),
            "realms_role": machine.get("role"),
            "realms_region": machine.get("region"),
            "realms_interfaces": machine.get("interfaces", []),
            "realms_gateway": machine.get("gateway"),
        }
    groups = {
        "all": {
            "hosts": hostvars,
            "vars": {
                "realms_network_plan": network_plan or {},
                "realms_machines": machines,
            },
        },
        "routers": {
            "hosts": {name: {} for name, item in machines.items() if item.get("role") == "router"}
        },
        "minas_core": {"hosts": {name: {} for name in machines if name == "minas-core"}},
        "branch_servers": {
            "hosts": {
                name: {} for name, item in machines.items() if item.get("role") == "branch_services"
            }
        },
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(groups, sort_keys=False), encoding="utf-8")
    return path
