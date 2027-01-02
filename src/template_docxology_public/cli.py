"""Command-line interface for the docxology public-repository standard."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import STANDARD_NAME, STANDARD_VERSION, __version__
from .compliance import audit_fleet, audit_repo, format_markdown, json_dump
from .manuscript import check_manuscript, render_manuscript, validate_manuscript
from .versioning import check_versioning


def _print_checks(checks: list[dict[str, str]]) -> int:
    failed = 0
    for item in checks:
        status = item["status"]
        mark = {"pass": "PASS", "fail": "FAIL", "warn": "WARN"}.get(status, status.upper())
        if status == "fail":
            failed += 1
        print(f"[{mark}] {item['check']}: {item['detail']}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="docxology-public-standard", description=__doc__)
    parser.add_argument("--version", action="version", version=f"{STANDARD_NAME} {STANDARD_VERSION} (package {__version__})")
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="audit a repository or fleet directory")
    target = audit.add_mutually_exclusive_group(required=True)
    target.add_argument("--root", type=Path, help="single repository root")
    target.add_argument("--fleet", type=Path, help="directory of repositories")
    audit.add_argument("--json", action="store_true", dest="as_json")
    audit.add_argument("--package", default=None)

    manuscript = sub.add_parser("manuscript", help="validate, render, or check docs/manuscript")
    manuscript.add_argument("action", choices=["validate", "render", "check"])
    manuscript.add_argument("--root", type=Path, default=Path("."))
    manuscript.add_argument("--output-dir", type=Path, default=None)
    manuscript.add_argument("--formats", default="md,html,pdf")

    version = sub.add_parser("version", help="check version consistency")
    version.add_argument("--root", type=Path, default=Path("."))
    version.add_argument("--package", default=None)

    args = parser.parse_args(argv)

    if args.command == "audit":
        if args.root:
            report = audit_repo(args.root, args.package)
            print(json_dump(report) if args.as_json else format_markdown(report))
            return 0 if report["ok"] else 1
        try:
            reports = audit_fleet(args.fleet)
        except OSError as error:
            print(f"Fleet audit failed: {error}", file=sys.stderr)
            return 2
        if args.as_json:
            print(json_dump(reports))
        else:
            failed = [r["repo"] for r in reports if not r["ok"]]
            print(f"Audited {len(reports)} repositories; {len(reports) - len(failed)} passing, {len(failed)} failing.")
            for repo in failed:
                print(f"  FAIL {repo}")
        return 0 if all(r["ok"] for r in reports) else 1

    if args.command == "manuscript":
        if args.action == "validate":
            return _print_checks(validate_manuscript(args.root))
        if args.action == "render":
            formats = tuple(item.strip() for item in args.formats.split(",") if item.strip())
            try:
                manifest = render_manuscript(args.root, args.output_dir, formats=formats)
            except (ValueError, RuntimeError) as error:
                print(f"manuscript render failed: {error}", file=sys.stderr)
                return 2
            print(json_dump(manifest))
            return 0
        return _print_checks(check_manuscript(args.root, args.output_dir))

    if args.command == "version":
        result = check_versioning(args.root, args.package)
        for item in result["checks"]:
            mark = {"pass": "PASS", "fail": "FAIL", "warn": "WARN"}.get(item["status"], item["status"].upper())
            print(f"[{mark}] {item['check']}: {item['detail']}")
        print(f"version={result['version']} package={result['package']} ok={result['ok']}")
        return 0 if result["ok"] else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
