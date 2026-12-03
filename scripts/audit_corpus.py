#!/usr/bin/env python3
"""Read and validate every file under skill/day_dev with explicit scope classes.

This is a coverage tool, not a substitute for semantic review.  It reads every
byte, fingerprints each class, and applies cheap syntax checks to authored
files.  Generated dependencies and Git internals are byte-covered but are not
treated as day_dev rules and must never be edited by a skill audit.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


TEXT_SUFFIXES = {
    "", ".css", ".drawio", ".html", ".js", ".json", ".jsonl", ".md", ".mjs", ".py",
    ".sh", ".sql", ".ts", ".tsx", ".tsv", ".txt",
}
BINARY_SUFFIXES = {".jpg", ".jpeg", ".png", ".ds_store"}


def scope_of(relative: str) -> str:
    if relative.startswith(".git/"):
        return "git_internal"
    if relative.startswith(("brain_3d/node_modules/", "work_tracker/node_modules/")):
        return "dependency"
    if relative.startswith(("work_tracker/dist/", "work_tracker/.vite/")):
        return "dependency"
    if relative == "work_tracker/tsconfig.tsbuildinfo":
        return "dependency"
    return "authored"


def digest_manifest(rows: list[tuple[str, int, str]]) -> str:
    payload = "\n".join(f"{path}\t{size}\t{digest}" for path, size, digest in sorted(rows))
    return hashlib.sha256(payload.encode()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="day_dev root (default: parent of scripts/)",
    )
    parser.add_argument("--json", action="store_true", help="emit machine-readable summary")
    args = parser.parse_args()

    root = args.root.resolve()
    groups: dict[str, list[tuple[str, int, str]]] = {
        "authored": [], "dependency": [], "git_internal": []
    }
    errors: list[str] = []
    authored_types: Counter[str] = Counter()

    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        relative = path.relative_to(root).as_posix()
        scope = scope_of(relative)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            errors.append(f"unreadable: {relative}: {exc}")
            continue
        groups[scope].append((relative, len(raw), hashlib.sha256(raw).hexdigest()))
        if scope != "authored":
            continue

        suffix = path.suffix.lower()
        authored_types[suffix or "[none]"] += 1
        if path.name == ".DS_Store" or suffix in BINARY_SUFFIXES:
            continue
        if suffix not in TEXT_SUFFIXES:
            errors.append(f"unknown authored file type: {relative}")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"invalid UTF-8: {relative}: {exc}")
            continue
        try:
            if suffix == ".json":
                json.loads(text)
            elif suffix == ".jsonl":
                for line_number, line in enumerate(text.splitlines(), start=1):
                    try:
                        json.loads(line)
                    except json.JSONDecodeError as exc:
                        errors.append(f"invalid JSONL: {relative}:{line_number}: {exc.msg}")
            elif suffix == ".drawio":
                ET.fromstring(text)
            elif suffix == ".py":
                ast.parse(text, filename=relative)
            elif suffix == ".sh":
                result = subprocess.run(
                    ["bash", "-n", str(path)], capture_output=True, text=True, check=False
                )
                if result.returncode:
                    errors.append(f"invalid shell syntax: {relative}: {result.stderr.strip()}")
        except (SyntaxError, json.JSONDecodeError, ET.ParseError) as exc:
            errors.append(f"invalid syntax: {relative}: {exc}")

    summary = {
        name: {
            "files": len(rows),
            "bytes": sum(size for _, size, _ in rows),
            "manifest_sha256": digest_manifest(rows),
        }
        for name, rows in groups.items()
    }
    summary["authored_types"] = dict(sorted(authored_types.items()))
    summary["errors"] = errors

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for name in ("authored", "dependency", "git_internal"):
            row = summary[name]
            print(
                f"{name}: files={row['files']} bytes={row['bytes']} "
                f"manifest_sha256={row['manifest_sha256']}"
            )
        print("authored_types:", json.dumps(summary["authored_types"], ensure_ascii=False))
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        print(f"RESULT errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
