"""Host readiness checks with explicit PASS, WARNING, and FAIL results."""

from __future__ import annotations

import ipaddress
import os
import platform
import re
import shutil
import subprocess
import sys
from contextlib import suppress
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import psutil
from packaging.version import InvalidVersion, Version


class CheckStatus(StrEnum):
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"


@dataclass(frozen=True, slots=True)
class Check:
    status: CheckStatus
    message: str
    hard: bool = False


@dataclass(frozen=True, slots=True)
class HostFacts:
    os_name: str
    architecture: str
    cpu_cores: int
    ram_gib: float
    free_disk_gib: float
    virtualization: bool
    commands: dict[str, str | None]
    host_networks: tuple[str, ...]
    occupied_ports: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class PreflightResult:
    checks: tuple[Check, ...]

    @property
    def failures(self) -> tuple[Check, ...]:
        return tuple(check for check in self.checks if check.status is CheckStatus.FAIL)

    @property
    def warnings(self) -> tuple[Check, ...]:
        return tuple(check for check in self.checks if check.status is CheckStatus.WARNING)

    def can_continue(self, force: bool = False) -> bool:
        if any(check.hard for check in self.failures):
            return False
        if self.failures:
            return False
        return force or not self.warnings


def _command_version(command: str, *args: str) -> str | None:
    executable = shutil.which(command)
    if not executable:
        return None
    try:
        output = subprocess.run(
            [executable, *args], capture_output=True, text=True, timeout=10, check=False
        )
    except OSError:
        return None
    text = f"{output.stdout}\n{output.stderr}"
    match = re.search(r"\d+(?:\.\d+){1,3}", text)
    return match.group(0) if match else "present"


def _virtualization_available() -> bool:
    if platform.system() == "Linux":
        if Path("/dev/kvm").exists():
            return True
        try:
            cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore")
        except OSError:
            return False
        return bool(re.search(r"\b(vmx|svm)\b", cpuinfo))
    if platform.system() == "Windows":
        return "PROCESSOR_IDENTIFIER" in os.environ
    return platform.machine().lower() in {"x86_64", "amd64", "arm64", "aarch64"}


def gather_host_facts(root: Path) -> HostFacts:
    """Collect live host facts without changing the machine."""
    networks: set[str] = set()
    for addresses in psutil.net_if_addrs().values():
        for address in addresses:
            if address.family.name == "AF_INET" and address.netmask:
                try:
                    networks.add(
                        str(
                            ipaddress.ip_network(
                                f"{address.address}/{address.netmask}", strict=False
                            )
                        )
                    )
                except ValueError:
                    continue
    occupied_ports: set[int] = set()
    with suppress(psutil.AccessDenied, OSError):
        for connection in psutil.net_connections(kind="inet"):
            if connection.laddr and connection.laddr.port in {22, 53, 67, 80, 445}:
                occupied_ports.add(connection.laddr.port)
    return HostFacts(
        os_name=platform.system(),
        architecture=platform.machine().lower(),
        cpu_cores=os.cpu_count() or 1,
        ram_gib=psutil.virtual_memory().total / 1024**3,
        free_disk_gib=shutil.disk_usage(root).free / 1024**3,
        virtualization=_virtualization_available(),
        commands={
            "git": _command_version("git", "--version"),
            "VBoxManage": _command_version("VBoxManage", "--version"),
            "vagrant": _command_version("vagrant", "--version"),
            "ansible-playbook": _command_version("ansible-playbook", "--version"),
        },
        host_networks=tuple(sorted(networks)),
        occupied_ports=tuple(sorted(occupied_ports)),
    )


def _at_least(value: str | None, minimum: str) -> bool:
    if not value or value == "present":
        return False
    try:
        return Version(value) >= Version(minimum)
    except InvalidVersion:
        return False


def run_preflight(facts: HostFacts, lab: str, management_cidr: str) -> PreflightResult:
    """Evaluate host facts for a selected lab without side effects."""
    checks: list[Check] = []
    if facts.os_name in {"Linux", "Windows", "Darwin"}:
        checks.append(Check(CheckStatus.PASS, f"Supported host operating system: {facts.os_name}"))
    else:
        checks.append(
            Check(CheckStatus.FAIL, f"Unsupported operating system: {facts.os_name}", True)
        )

    if facts.architecture in {"x86_64", "amd64"}:
        checks.append(Check(CheckStatus.PASS, f"Supported CPU architecture: {facts.architecture}"))
    else:
        checks.append(
            Check(CheckStatus.FAIL, f"Unsupported CPU architecture: {facts.architecture}", True)
        )

    if facts.virtualization:
        checks.append(Check(CheckStatus.PASS, "Hardware virtualization is available"))
    else:
        checks.append(Check(CheckStatus.FAIL, "Hardware virtualization is unavailable", True))

    minimum_ram = 16 if lab == "realms-light" else 8
    if facts.ram_gib >= minimum_ram:
        checks.append(Check(CheckStatus.PASS, f"{facts.ram_gib:.1f} GiB RAM meets {lab} minimum"))
    else:
        checks.append(
            Check(
                CheckStatus.WARNING,
                f"{facts.ram_gib:.1f} GiB RAM detected; {lab} requires at least {minimum_ram} GiB",
            )
        )

    minimum_disk = 250 if lab == "realms-light" else 100
    if facts.free_disk_gib < 55:
        checks.append(
            Check(
                CheckStatus.FAIL,
                f"Only {facts.free_disk_gib:.1f} GiB free disk; 55 GiB is critical",
                True,
            )
        )
    elif facts.free_disk_gib < minimum_disk:
        checks.append(
            Check(
                CheckStatus.WARNING,
                f"{facts.free_disk_gib:.1f} GiB free; {lab} recommends {minimum_disk} GiB",
            )
        )
    else:
        checks.append(
            Check(CheckStatus.PASS, f"{facts.free_disk_gib:.1f} GiB free disk is adequate")
        )

    requirements = {"git": "2.30", "VBoxManage": "7.0", "vagrant": "2.3"}
    if facts.os_name != "Windows":
        requirements["ansible-playbook"] = "2.16"
    for command, minimum in requirements.items():
        value = facts.commands.get(command)
        if _at_least(value, minimum):
            checks.append(Check(CheckStatus.PASS, f"{command} {value} detected"))
        else:
            checks.append(
                Check(
                    CheckStatus.FAIL,
                    f"{command} {minimum}+ is required; detected: {value or 'missing'}",
                )
            )

    management = ipaddress.ip_network(management_cidr, strict=True)
    conflicts = [
        cidr for cidr in facts.host_networks if management.overlaps(ipaddress.ip_network(cidr))
    ]
    if conflicts:
        checks.append(
            Check(
                CheckStatus.FAIL,
                f"Host-only management range conflict with: {', '.join(conflicts)}",
            )
        )
    else:
        checks.append(Check(CheckStatus.PASS, f"Management range {management} is available"))

    if facts.occupied_ports:
        ports = ", ".join(str(port) for port in facts.occupied_ports)
        checks.append(
            Check(
                CheckStatus.WARNING,
                f"Host already uses common lab ports: {ports}; "
                "verify services bind only to host IPs",
            )
        )
    else:
        checks.append(Check(CheckStatus.PASS, "No common lab service ports conflict on the host"))

    checks.append(
        Check(CheckStatus.PASS, f"Python {platform.python_version()} detected at {sys.executable}")
    )
    return PreflightResult(tuple(checks))


def render_preflight(result: PreflightResult) -> str:
    """Render checks for a human-readable console."""
    return "\n".join(f"[{check.status.value}] {check.message}" for check in result.checks)
