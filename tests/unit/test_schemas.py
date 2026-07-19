from pathlib import Path

import pytest

from realms_lab.config import ConfigError
from realms_lab.schemas import validate_document

ROOT = Path(__file__).resolve().parents[2]


def test_lab_schema_rejects_missing_resources() -> None:
    with pytest.raises(ConfigError, match="schema"):
        validate_document("lab", {"lab": {"id": "broken"}}, ROOT)


def test_inventory_schema_rejects_nonpositive_memory() -> None:
    document = {
        "machines": {
            "bad": {
                "role": "router",
                "region": "core",
                "memory_mib": 0,
                "cpus": 1,
                "management_ip": "192.168.56.10",
            }
        }
    }
    with pytest.raises(ConfigError, match="schema"):
        validate_document("inventory", document, ROOT)
