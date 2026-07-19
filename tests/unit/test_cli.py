from realms_lab.cli import build_parser


def test_parser_accepts_required_deploy_command() -> None:
    args = build_parser().parse_args(
        ["deploy", "--lab", "realms-micro", "--provider", "virtualbox", "--mode", "complete"]
    )
    assert args.command == "deploy"
    assert args.lab == "realms-micro"
    assert args.provider == "virtualbox"
    assert args.mode == "complete"


def test_validate_parser_supports_report_formats() -> None:
    args = build_parser().parse_args(["validate", "--category", "users", "--json"])
    assert args.category == "users"
    assert args.json is True


def test_all_required_commands_are_registered() -> None:
    parser = build_parser()
    commands = next(a for a in parser._actions if a.dest == "command").choices
    assert {
        "help",
        "list",
        "preflight",
        "init",
        "deploy",
        "status",
        "validate",
        "start",
        "stop",
        "restart",
        "snapshot",
        "restore",
        "credentials",
        "reset",
        "destroy",
        "isolate",
    } <= set(commands)
