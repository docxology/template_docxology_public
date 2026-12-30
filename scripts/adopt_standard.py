#!/usr/bin/env python3
"""Add missing docxology public-repository standard files to a repository (additive only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from template_docxology_public.adopt import adopt  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--write", action="store_true", help="write missing files (default: dry-run plan)")
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--version", default=None)
    parser.add_argument("--description", default=None)
    parser.add_argument("--private", action="store_true", help="treat as private repository (proprietary LICENSE, private publication block)")
    args = parser.parse_args(argv)
    try:
        result = adopt(args.root, write=args.write, version=args.version, description=args.description, private=True if args.private else None)
    except (OSError, ValueError) as error:
        print(f"Adoption failed: {error}", file=sys.stderr)
        return 2
    if args.as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        mode = "WRITE" if args.write else "DRY-RUN"
        print(f"[{mode}] {result['root']} — would create {len(result['created'])} file(s); skipping {len(result['skipped'])} existing")
        for rel in result["created"]:
            print(f"  + {rel}")
        audit = result.get("audit")
        if isinstance(audit, dict):
            score = audit["score"]
            print(f"audit: ok={audit['ok']} required {score['required_passed']}/{score['required_total']} failed={score['required_failed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
