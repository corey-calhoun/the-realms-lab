"""Command-line interface for The Realms Lab."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .initializer import initialize

LABS = ("realms-micro", "realms-light")
PROVIDERS = ("virtualbox",)
DEPLOYABLE_MODES = ("build", "guided", "complete")


def build_parser() -> argparse.ArgumentParser:
    """Build the public CLI parser."""
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--verbose", action="store_true", help="show detailed operation output")
    common.add_argument("--quiet", action="store_true", help="show only errors and requested data")
    common.add_argument("--non-interactive", action="store_true", help="never prompt for input")
    common.add_argument("--config", type=Path, help="additional local YAML override")
    common.add_argument(
        "--force", action="store_true", help="accept warnings or confirmed destructive action"
    )

    parser = argparse.ArgumentParser(
        prog="realms", parents=[common], description="Deploy and manage The Realms Lab"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("help", parents=[common], help="show command help")
    sub.add_parser("list", parents=[common], help="list labs, providers, and modes")
    preflight = sub.add_parser("preflight", parents=[common], help="check host readiness")
    preflight.add_argument("--lab", choices=LABS, default="realms-micro")
    sub.add_parser("init", parents=[common], help="create ignored local configuration")

    deploy = sub.add_parser("deploy", parents=[common], help="deploy or resume a lab")
    deploy.add_argument("--lab", required=True, choices=LABS)
    deploy.add_argument("--provider", required=True, choices=PROVIDERS)
    deploy.add_argument("--mode", required=True, choices=DEPLOYABLE_MODES)
    deploy.add_argument("--resume", action="store_true")

    sub.add_parser("status", parents=[common], help="show VM and build state")
    validate = sub.add_parser("validate", parents=[common], help="validate networking and services")
    validate.add_argument("--category", choices=("networking", "users", "services", "security"))
    report = validate.add_mutually_exclusive_group()
    report.add_argument("--json", action="store_true")
    report.add_argument("--student-report", action="store_true")

    for name in ("start", "stop", "restart", "credentials", "reset", "destroy", "isolate"):
        sub.add_parser(name, parents=[common], help=f"{name} the selected lab")
    snapshot = sub.add_parser("snapshot", parents=[common], help="create a named snapshot")
    snapshot.add_argument("--name", required=True)
    restore = sub.add_parser("restore", parents=[common], help="restore a named snapshot")
    restore.add_argument("--name", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Dispatch CLI commands and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parent.parent
    if args.command in (None, "help"):
        parser.print_help()
        return 0
    if args.command == "list":
        print("Labs: realms-micro (supported), realms-light (preview)")
        print("Providers: virtualbox")
        print("Modes: build, guided, complete; identity/security/challenge are planned")
        return 0
    if args.command == "init":
        result = initialize(root)
        action = "Created" if result.created_override else "Preserved"
        print(f"{action} local configuration: {result.override_path}")
        print("Local runtime directories are ignored by Git.")
        return 0
    print(f"Command '{args.command}' is not implemented in this phase.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
