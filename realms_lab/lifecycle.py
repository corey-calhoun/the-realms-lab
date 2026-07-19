"""Vagrant/VirtualBox lifecycle operations with destructive confirmation."""

from __future__ import annotations

import os
import socket
import time
from collections.abc import Callable
from pathlib import Path

import yaml

from .paths import RuntimePaths
from .process import CommandRunner


class ConfirmationError(RuntimeError):
    """A destructive action was not explicitly authorized."""


def require_confirmation(
    action: str,
    *,
    force: bool,
    non_interactive: bool,
    input_fn: Callable[[str], str] = input,
) -> None:
    if force:
        return
    if non_interactive:
        raise ConfirmationError(f"{action} requires --force in non-interactive mode")
    answer = input_fn(f"Type '{action}' to confirm: ").strip()
    if answer != action:
        raise ConfirmationError(f"{action} cancelled; exact confirmation was not supplied")


def vagrant_environment(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["REALMS_RUNTIME"] = str(RuntimePaths(root).build / "runtime.yml")
    env["VAGRANT_CWD"] = str(root / "providers/virtualbox")
    return env


def _machine_ids(root: Path) -> list[str]:
    machines_dir = root / "providers/virtualbox/.vagrant/machines"
    ids = []
    if machines_dir.is_dir():
        for id_file in machines_dir.glob("*/virtualbox/id"):
            vm_id = id_file.read_text(encoding="utf-8").strip()
            if vm_id:
                ids.append(vm_id)
    return ids


def lifecycle_command(
    root: Path, command: str, runner: CommandRunner, name: str | None = None
) -> str:
    mapping = {
        "status": ["vagrant", "status"],
        "start": ["vagrant", "up"],
        "stop": ["vagrant", "halt"],
        "restart": ["vagrant", "reload"],
    }
    isolated = (RuntimePaths(root).state / "isolated").is_file()
    if isolated and command in {"start", "restart"}:
        if command == "restart":
            runner.run(
                ["vagrant", "halt"],
                cwd=root,
                env=vagrant_environment(root),
                stage="restart",
            )
        ids = _machine_ids(root)
        if not ids:
            raise RuntimeError("Isolated VM state is missing; inspect .state/isolated")
        for vm_id in ids:
            runner.run(
                ["VBoxManage", "startvm", vm_id, "--type", "headless"],
                stage=command,
            )
        return "Started isolated VMs without re-enabling NAT."
    if command in mapping:
        return runner.run(
            mapping[command], cwd=root, env=vagrant_environment(root), stage=command
        ).stdout
    if command == "snapshot" and name:
        return runner.run(
            ["vagrant", "snapshot", "save", name],
            cwd=root,
            env=vagrant_environment(root),
            stage=command,
        ).stdout
    if command == "restore" and name:
        return runner.run(
            ["vagrant", "snapshot", "restore", name],
            cwd=root,
            env=vagrant_environment(root),
            stage=command,
        ).stdout
    raise ValueError(f"Unsupported lifecycle command: {command}")


def destroy(root: Path, runner: CommandRunner, *, force: bool, non_interactive: bool) -> None:
    require_confirmation("destroy", force=force, non_interactive=non_interactive)
    runner.run(
        ["vagrant", "destroy", "-f"], cwd=root, env=vagrant_environment(root), stage="destroy"
    )
    (RuntimePaths(root).state / "isolated").unlink(missing_ok=True)


def reset(root: Path, runner: CommandRunner, *, force: bool, non_interactive: bool) -> None:
    require_confirmation("reset", force=force, non_interactive=non_interactive)
    runner.run(["vagrant", "provision"], cwd=root, env=vagrant_environment(root), stage="reset")


def isolate(root: Path, runner: CommandRunner, *, force: bool, non_interactive: bool) -> None:
    """Power off VMs, remove adapter 1 NAT, and restart directly through VirtualBox."""
    require_confirmation("isolate", force=force, non_interactive=non_interactive)
    runner.run(["vagrant", "halt"], cwd=root, env=vagrant_environment(root), stage="isolate")
    ids = _machine_ids(root)
    if not ids:
        raise RuntimeError("No VirtualBox machine IDs found; deploy the lab before isolation")
    for vm_id in ids:
        runner.run(["VBoxManage", "modifyvm", vm_id, "--nic1", "none"], stage="isolate")
        runner.run(["VBoxManage", "startvm", vm_id, "--type", "headless"], stage="isolate")
    runtime = yaml.safe_load((RuntimePaths(root).build / "runtime.yml").read_text(encoding="utf-8"))
    management_addresses = [
        machine["management_ip"] for machine in runtime.get("machines", {}).values()
    ]
    unreachable = []
    for address in management_addresses:
        for _attempt in range(12):
            try:
                with socket.create_connection((address, 22), timeout=2):
                    break
            except OSError:
                time.sleep(5)
        else:
            unreachable.append(address)
    if unreachable:
        raise RuntimeError(
            "NAT was removed, but host-only SSH validation failed for: "
            + ", ".join(unreachable)
        )
    marker = RuntimePaths(root).state / "isolated"
    marker.write_text("NAT adapter 1 disabled\n", encoding="utf-8")
