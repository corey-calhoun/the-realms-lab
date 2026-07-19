"""Generate secret-free deployment input consumed by the Vagrantfile."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from .paths import RuntimePaths


def write_runtime(root: Path, config: dict[str, Any], mode: str) -> Path:
    """Write validated Vagrant runtime data beneath the ignored build tree."""
    if mode not in {"build", "guided", "complete"}:
        raise ValueError(f"Mode is not deployable in v0.1.0: {mode}")
    lab = deepcopy(config.get("lab", {}))
    machines = deepcopy(config.get("machines", {}))
    if not lab.get("id") or not machines:
        raise ValueError("Runtime requires a lab id and at least one machine")
    payload = {
        "lab": lab,
        "machines": machines,
        "provider": deepcopy(config.get("provider", {"id": "virtualbox"})),
        "mode": mode,
        "safety": {
            "allow_bridged": False,
            "allow_forwarded_ports": False,
            "nat_during_provisioning": True,
        },
    }
    paths = RuntimePaths(root)
    paths.ensure()
    path = paths.build / "runtime.yml"
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return path


def write_task_checklist(root: Path, lab: dict[str, Any], mode: str) -> Path:
    """Write learner-owned tasks for the selected mode without exposing answers."""
    tasks = lab.get("tasks", {}).get(mode, {})
    required = [
        name
        for name, settings in tasks.items()
        if settings.get("student_required") and not settings.get("automated")
    ]
    path = RuntimePaths(root).build / "task-checklist.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {lab.get('name', 'The Realms Lab')} — {mode.title()} Mode Tasks",
        "",
        "Complete and document each assigned item. Validation reports progress "
        "but does not fix it.",
        "",
        *[f"- [ ] {name.replace('_', ' ')}" for name in required],
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
