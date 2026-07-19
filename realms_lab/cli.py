"""Command-line interface for The Realms Lab."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .deploy import DeploymentError, deploy
from .initializer import initialize
from .lifecycle import (
    ConfirmationError,
    destroy,
    isolate,
    lifecycle_command,
    require_confirmation,
    reset,
)
from .logging_utils import configure_logging
from .paths import RuntimePaths
from .preflight import gather_host_facts, render_preflight, run_preflight
from .process import CommandError, CommandRunner
from .validation import ValidationStatus, render_validation, validate_lab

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
    if args.command == "preflight":
        result = run_preflight(
            gather_host_facts(root),
            lab=args.lab,
            management_cidr="192.168.56.0/24",
        )
        print(render_preflight(result))
        if result.failures:
            print("Resolve FAIL results before deployment.", file=sys.stderr)
            return 1
        if result.warnings and not args.force:
            print("Review warnings or rerun with --force to accept noncritical warnings.")
        return 0
    paths = RuntimePaths(root)
    paths.ensure()
    log_path = configure_logging(paths.logs, args.command, args.verbose)
    runner = CommandRunner(log_path)
    try:
        if args.command == "deploy":
            summary = deploy(
                root,
                lab=args.lab,
                provider=args.provider,
                mode=args.mode,
                override=args.config,
                force=args.force,
                resume=args.resume,
                verbose=args.verbose,
            )
            print(summary.read_text(encoding="utf-8"))
            print(f"Protect credentials: {paths.credentials}")
            return 0
        if args.command in {"status", "start", "stop", "restart"}:
            print(lifecycle_command(root, args.command, runner))
            return 0
        if args.command in {"snapshot", "restore"}:
            if args.command == "restore":
                require_confirmation(
                    "restore",
                    force=args.force,
                    non_interactive=args.non_interactive,
                )
            print(lifecycle_command(root, args.command, runner, args.name))
            return 0
        if args.command == "credentials":
            if not paths.credentials.is_file():
                print("Credential file is missing. Deploy the lab first.", file=sys.stderr)
                return 1
            print(f"Credentials are stored at: {paths.credentials}")
            print("WARNING: Protect this file. It grants access to lab systems.")
            return 0
        if args.command == "validate":
            checks = validate_lab(root, runner, args.category)
            print(
                render_validation(
                    checks,
                    json_output=args.json,
                    student=args.student_report,
                )
            )
            return 1 if any(check.status is ValidationStatus.FAIL for check in checks) else 0
        if args.command == "destroy":
            destroy(root, runner, force=args.force, non_interactive=args.non_interactive)
            print(
                "Lab VMs destroyed. Local credentials and logs remain until removed "
                "by the instructor."
            )
            return 0
        if args.command == "reset":
            reset(root, runner, force=args.force, non_interactive=args.non_interactive)
            print("Lab reprovisioning completed.")
            return 0
        if args.command == "isolate":
            print("WARNING: outbound NAT will be disabled for every lab VM.")
            isolate(root, runner, force=args.force, non_interactive=args.non_interactive)
            print("NAT disabled. Internal and host-only adapters were preserved.")
            return 0
    except (DeploymentError, CommandError, ConfirmationError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print(f"Log: {log_path}", file=sys.stderr)
        return 1
    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
