from pathlib import Path

import yaml

from realms_lab.runtime import write_runtime, write_task_checklist


def test_runtime_contains_only_isolated_network_types(tmp_path: Path) -> None:
    config = {
        "lab": {"id": "realms-micro", "box": {"name": "bento/ubuntu-24.04"}},
        "machines": {
            "router": {
                "memory_mib": 512,
                "cpus": 1,
                "management_ip": "192.168.56.10",
                "interfaces": [],
            }
        },
        "provider": {"id": "virtualbox"},
    }
    path = write_runtime(tmp_path, config, "complete")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert data["safety"]["allow_bridged"] is False
    assert "password" not in path.read_text(encoding="utf-8").lower()


def test_build_mode_task_checklist_lists_student_work(tmp_path: Path) -> None:
    lab = {
        "tasks": {
            "build": {
                "routing": {"automated": False, "student_required": True},
                "users": {"automated": True, "student_required": False},
            }
        }
    }
    path = write_task_checklist(tmp_path, lab, "build")
    text = path.read_text(encoding="utf-8")
    assert "routing" in text
    assert "users" not in text
