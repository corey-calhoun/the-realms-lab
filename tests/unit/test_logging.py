from realms_lab.logging_utils import redact


def test_redact_removes_passwords_and_tokens() -> None:
    text = "password=MiddleEarth! token: ghp_abcdefghijklmnopqrstuvwxyz123456"
    cleaned = redact(text)
    assert "MiddleEarth" not in cleaned
    assert "ghp_" not in cleaned
    assert "[REDACTED]" in cleaned
