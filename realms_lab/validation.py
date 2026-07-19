"""Validation result model and Vagrant-backed host checks."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path

from .lifecycle import vagrant_environment
from .process import CommandError, CommandRunner


class ValidationStatus(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    SKIPPED = "SKIPPED"
    INCOMPLETE = "INCOMPLETE"


@dataclass(frozen=True, slots=True)
class ValidationCheck:
    id: str
    category: str
    status: ValidationStatus
    message: str
    hint: str | None = None


def validate_lab(
    root: Path, runner: CommandRunner, category: str | None = None
) -> tuple[ValidationCheck, ...]:
    checks: list[ValidationCheck] = []
    env = vagrant_environment(root)
    try:
        status = runner.run(
            ["vagrant", "status", "--machine-readable"], cwd=root, env=env, stage="validation"
        ).stdout
    except CommandError as exc:
        return (
            ValidationCheck(
                "vagrant-status",
                "networking",
                ValidationStatus.FAIL,
                str(exc),
                "Run ./realms status",
            ),
        )
    for machine in ("realms-router", "minas-core", "shire-server"):
        running = any(machine in line and "state,running" in line for line in status.splitlines())
        checks.append(
            ValidationCheck(
                f"{machine}-running",
                "networking",
                ValidationStatus.PASS if running else ValidationStatus.FAIL,
                f"{machine} is {'running' if running else 'not running'}",
            )
        )
    probes = [
        ("forwarding", "networking", "realms-router", "test $(sysctl -n net.ipv4.ip_forward) = 1"),
        ("dns", "services", "minas-core", "getent hosts shire-server.realms.test"),
        ("web", "services", "minas-core", "curl -fsS http://10.20.10.10/ >/dev/null"),
        ("users", "users", "shire-server", "id shire.admin >/dev/null"),
        ("firewall", "security", "realms-router", "systemctl is-active --quiet nftables"),
    ]
    for check_id, check_category, machine, command in probes:
        if category and category != check_category:
            continue
        try:
            runner.run(
                ["vagrant", "ssh", machine, "-c", command],
                cwd=root,
                env=env,
                stage=f"validation {check_id}",
            )
            state, message = ValidationStatus.PASS, f"{check_id} check passed"
        except CommandError:
            state, message = ValidationStatus.FAIL, f"{check_id} check failed"
        checks.append(ValidationCheck(check_id, check_category, state, message))
    return tuple(check for check in checks if not category or check.category == category)


def render_validation(
    checks: tuple[ValidationCheck, ...], *, json_output: bool = False, student: bool = False
) -> str:
    if json_output:
        return json.dumps([asdict(check) for check in checks], indent=2)
    lines = []
    for check in checks:
        message = check.message
        if student and check.status is ValidationStatus.FAIL:
            message = "Requirement not yet satisfied; inspect your configuration and logs."
        lines.append(f"[{check.status.value}] {check.id}: {message}")
    return "\n".join(lines)
