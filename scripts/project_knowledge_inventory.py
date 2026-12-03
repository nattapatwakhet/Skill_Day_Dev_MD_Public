#!/usr/bin/env python3
"""Read-only bootstrap inventory for repositories listed in REPOSITORIES.md."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


CONFIG_NAMES = (
    "package.json",
    "composer.json",
    "pubspec.yaml",
    "pyproject.toml",
    "requirements.txt",
    "docker-compose.yml",
    "compose.yaml",
)


def git_value(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    value = result.stdout.strip()
    return value or None


def parse_repositories(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    row_pattern = re.compile(r"^\| `([^`]+)` \| (https?://\S+) \| ([^|]+) \|$")
    for line in path.read_text(encoding="utf-8").splitlines():
        match = row_pattern.match(line.strip())
        if match:
            rows.append({"path": match.group(1), "remote": match.group(2), "default_branch": match.group(3).strip()})
    return rows


def inspect(workspace: Path, row: dict[str, str]) -> dict[str, object]:
    root = workspace / row["path"]
    configs = [name for name in CONFIG_NAMES if (root / name).is_file()]
    return {
        **row,
        "exists": root.is_dir(),
        "configs": configs,
        "git_branch": git_value(root, "branch", "--show-current") if root.is_dir() else None,
        "git_head": git_value(root, "rev-parse", "--short", "HEAD") if root.is_dir() else None,
        "dirty": bool(git_value(root, "status", "--porcelain")) if root.is_dir() else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", default=str(Path(__file__).resolve().parents[3]))
    parser.add_argument("--repositories", default=None)
    args = parser.parse_args()
    workspace = Path(args.workspace).resolve()
    repositories = Path(args.repositories).resolve() if args.repositories else workspace / "REPOSITORIES.md"
    results = [inspect(workspace, row) for row in parse_repositories(repositories)]
    print(json.dumps({"workspace": str(workspace), "projects": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
