import pytest

from realms_lab.lifecycle import ConfirmationError, require_confirmation


def test_destructive_noninteractive_requires_force() -> None:
    with pytest.raises(ConfirmationError):
        require_confirmation("destroy", force=False, non_interactive=True)


def test_force_skips_confirmation() -> None:
    require_confirmation("destroy", force=True, non_interactive=True)


def test_exact_confirmation_is_required() -> None:
    require_confirmation(
        "destroy", force=False, non_interactive=False, input_fn=lambda _: "destroy"
    )
    with pytest.raises(ConfirmationError):
        require_confirmation(
            "destroy", force=False, non_interactive=False, input_fn=lambda _: "yes"
        )
