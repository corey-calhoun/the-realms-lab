import stat
from pathlib import Path

from realms_lab.credentials import generate_credentials, write_credentials

USERS = [
    {"username": "shire.admin", "region": "shire", "role": "regional_admin"},
    {"username": "mt.employee", "region": "minas_tirith", "role": "employee"},
]


def test_generated_credentials_are_unique_and_long() -> None:
    credentials = generate_credentials(USERS, length=20)
    passwords = [item.password for item in credentials]
    assert len(set(passwords)) == 2
    assert all(len(password) == 20 for password in passwords)


def test_credentials_file_is_private(tmp_path: Path) -> None:
    path = tmp_path / ".build/credentials/realms-credentials.txt"
    write_credentials(path, generate_credentials(USERS))
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert "Protect this file" in path.read_text(encoding="utf-8")
