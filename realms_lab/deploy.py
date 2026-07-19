"""Explicit staged deployment orchestration for Realms Micro."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import bcrypt
import yaml

from .ansible import write_inventory
from .config import ConfigError, load_project_config
from .credentials import generate_credentials, write_credentials
from .initializer import initialize
from .lifecycle import vagrant_environment
from .logging_utils import configure_logging
from .paths import RuntimePaths
from .preflight import gather_host_facts, run_preflight
from .process import CommandError, CommandRunner
from .runtime import write_runtime, write_task_checklist
from .state import BuildState, load_state, save_state


class DeploymentError(RuntimeError):
    """A deployment stage failed and state was preserved for recovery."""


def _save_secrets(path: Path, credentials: tuple[Any, ...], users: list[dict[str, Any]]) -> None:
    hashes = {
        item.username: bcrypt.hashpw(
            item.password.encode("utf-8"), bcrypt.gensalt(rounds=12)
        ).decode("ascii")
        for item in credentials
    }
    plaintext = {item.username: item.password for item in credentials}
    payload = {
        "realms_users": users,
        "realms_password_hashes": hashes,
        "realms_passwords": plaintext,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    path.chmod(0o600)


def deploy(
    root: Path,
    *,
    lab: str,
    provider: str,
    mode: str,
    override: Path | None = None,
    force: bool = False,
    resume: bool = False,
    verbose: bool = False,
) -> Path:
    """Run the real deployment stages, stopping immediately on failed prerequisites."""
    if lab == "realms-light":
        raise DeploymentError("Realms Light deployment is preview-only in v0.1.0; use realms-micro")
    initialize(root)
    paths = RuntimePaths(root)
    log_path = configure_logging(paths.logs, "deploy", verbose)
    runner = CommandRunner(log_path)
    state_path = paths.state / "build.json"
    state = load_state(state_path) if resume else None
    state = state or BuildState(lab=lab, provider=provider, mode=mode)
    try:
        config = load_project_config(root, lab, provider, override)
        facts = gather_host_facts(root)
        if resume and state.stage >= 4:
            management = config["network_plan"]["management"]
            facts = replace(
                facts,
                host_networks=tuple(cidr for cidr in facts.host_networks if cidr != management),
            )
        preflight = run_preflight(facts, lab, config["network_plan"]["management"])
        if preflight.failures:
            details = "; ".join(item.message for item in preflight.failures)
            raise DeploymentError(f"Stage 1 preflight failed: {details}")
        if preflight.warnings and not force:
            details = "; ".join(item.message for item in preflight.warnings)
            raise DeploymentError(
                f"Stage 1 has warnings: {details}. Review them, then use --force."
            )
        state = replace(state, stage=1, status="preflight-passed")
        save_state(state_path, state)

        runtime_path = write_runtime(root, config, mode)
        write_task_checklist(root, config["lab"], mode)
        state = replace(state, stage=2, status="runtime-prepared")
        save_state(state_path, state)
        env = vagrant_environment(root)
        env["REALMS_RUNTIME"] = str(runtime_path)
        runner.run(
            ["vagrant", "up", "--no-provision"],
            cwd=root,
            env=env,
            timeout=3600,
            stage="Stage 4 VM creation",
        )
        state = replace(state, stage=4, status="vms-created")
        save_state(state_path, state)

        ssh_config = runner.run(
            ["vagrant", "ssh-config"], cwd=root, env=env, stage="Stage 5 reachability"
        ).stdout
        inventory = write_inventory(
            paths.build / "ansible/inventory.yml",
            ssh_config,
            config["machines"],
            config["network_plan"],
        )
        users = list(config.get("users", [])) + list(config.get("additional_users", []))
        classroom = config.get("classroom", {})
        classroom_password = (
            classroom.get("predictable_password")
            if classroom.get("allow_predictable_passwords")
            else None
        )
        credentials = generate_credentials(
            users, int(config["credentials"]["length"]), classroom_password
        )
        write_credentials(paths.credentials, credentials)
        secrets_path = paths.build / "ansible/secrets.yml"
        _save_secrets(secrets_path, credentials, users)

        runner.run(
            ["ansible-galaxy", "collection", "install", "-r", "ansible/requirements.yml"],
            cwd=root,
            timeout=900,
            stage="Stage 6 Ansible dependencies",
        )
        command = [
            "ansible-playbook",
            "-i",
            str(inventory),
            "ansible/site.yml",
            "-e",
            f"@{secrets_path}",
            "-e",
            f"realms_mode={mode}",
        ]
        if mode == "build":
            command.extend(["--tags", "common,users"])
        elif mode == "guided":
            command.extend(
                ["--tags", "common,users,logging,router,firewall,file_server,web_server"]
            )
        runner.run(command, cwd=root, timeout=3600, stage="Stage 6 Ansible configuration")
        state = replace(state, stage=7, status="configured")
        save_state(state_path, state)
        summary = paths.build / "deployment-summary.txt"
        summary.write_text(
            f"The Realms Lab deployment completed "
            f"{datetime.now().isoformat(timespec='seconds')}\n"
            f"Lab: {lab}\nMode: {mode}\nCredentials: {paths.credentials}\n"
            "Management: realms-router=192.168.56.10 minas-core=192.168.56.11 "
            "shire-server=192.168.56.12\n",
            encoding="utf-8",
        )
        state = replace(state, stage=8, status="deployed")
        save_state(state_path, state)
        return summary
    except (ConfigError, CommandError, OSError, ValueError, DeploymentError) as exc:
        save_state(state_path, replace(state, status="failed", last_error=str(exc)))
        raise DeploymentError(
            f"Deployment failed at stage {state.stage}. {exc}\nReview: {log_path}\n"
            "Recommended action: ./realms preflight; ./realms deploy --resume with the same options"
        ) from exc
