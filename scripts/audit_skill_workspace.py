#!/usr/bin/env python3
"""Read every byte under skill/ and every line in governed text files.

This is a denominator/structural gate, not proof that every third-party or historical
statement is semantically correct. It intentionally separates private/public authored
files from external references, history, dependencies, generated output, and Git data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path


TEXT_SUFFIXES = {
    "", ".c", ".cc", ".conf", ".cpp", ".css", ".csv", ".dart", ".env",
    ".gitattributes", ".gitignore", ".go", ".h", ".html", ".ini", ".java",
    ".js", ".json", ".jsx", ".kt", ".lock", ".md", ".mjs", ".php", ".plist",
    ".properties", ".ps1", ".py", ".rb", ".rs", ".scss", ".sh", ".sql", ".svg",
    ".swift", ".toml", ".ts", ".tsx", ".tsv", ".txt", ".xml", ".yaml", ".yml",
}
DEPENDENCY_PARTS = {"node_modules", ".venv", "venv", "vendor"}
GENERATED_PARTS = {
    ".dart_tool", ".next", ".pytest_cache", "__pycache__", "build", "coverage",
    "dist", "htmlcov", "out", "target",
}
GOVERNED = {"root_instruction", "private", "public"}


def category(relative: Path) -> str:
    parts = relative.parts
    if ".git" in parts:
        return "git_internal"
    if relative.name == ".DS_Store":
        return "generated"
    if any(part in DEPENDENCY_PARTS for part in parts):
        return "dependency"
    if any(part in GENERATED_PARTS for part in parts):
        return "generated"
    if parts[0] in {"AGENTS.md", "CLAUDE.md", "REPOSITORIES.md"}:
        return "root_instruction"
    if parts[:2] == ("skill", "day_dev"):
        return "private"
    if parts[:2] == ("skill", "day_dev_public"):
        return "public"
    if parts[:2] == ("skill", "other skill"):
        return "external_reference"
    if parts[:2] == ("skill", "old chat"):
        return "historical"
    return "other"


def digest_file(path: Path, keep_bytes: bool) -> tuple[str, bytes, int]:
    digest = hashlib.sha256()
    chunks: list[bytes] = []
    size = 0
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
            if keep_bytes:
                chunks.append(chunk)
    return digest.hexdigest(), b"".join(chunks), size


def expected_text(path: Path) -> bool:
    if path.name == ".DS_Store":
        return False
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in {
        "Dockerfile", "Gemfile", "LICENSE", "Makefile", "Procfile",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", default=str(Path(__file__).resolve().parents[3]))
    parser.add_argument("--json", action="store_true", help="Print machine-readable summary")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    targets = [workspace / name for name in ("AGENTS.md", "CLAUDE.md", "REPOSITORIES.md")]
    targets.extend(path for path in (workspace / "skill").rglob("*") if path.is_file())

    stats: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    manifests: dict[str, hashlib._Hash] = defaultdict(hashlib.sha256)
    errors: list[str] = []

    agents_lines = (workspace / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    claude_lines = (workspace / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    if agents_lines[1:] != claude_lines[1:]:
        errors.append("root AGENTS.md and CLAUDE.md drift beyond their title line")

    repositories_text = (workspace / "REPOSITORIES.md").read_text(encoding="utf-8")
    # URL cells may include a human note after the URL. Capture only the URL so
    # the declared repository denominator and remote comparison still cover the row.
    repository_rows = re.findall(
        r"^\| `([^`]+)`(?:\s+[^|]*)? \| (https?://[^|\s]+)(?:\s+[^|]*)? \| ([^|]+) \|$",
        repositories_text,
        re.M,
    )
    declared_match = re.search(r"ไม่ track เนื้อหาของ (\d+) repo", repositories_text)
    if not declared_match or int(declared_match.group(1)) != len(repository_rows):
        errors.append(
            f"REPOSITORIES.md declared count does not match table rows={len(repository_rows)}"
        )
    for repo_path, expected_remote, _ in repository_rows:
        repo_root = workspace / repo_path
        if not repo_root.is_dir():
            errors.append(f"registered repository path missing: {repo_path}")
            continue
        try:
            actual_remote = subprocess.run(
                ["git", "-C", str(repo_root), "remote", "get-url", "origin"],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            errors.append(f"registered repository has no readable origin: {repo_path}")
            continue
        if actual_remote != expected_remote:
            errors.append(f"registered origin mismatch: {repo_path}")

    for path in sorted(targets):
        relative = path.relative_to(workspace)
        group = category(relative)
        is_text = expected_text(path)
        try:
            file_hash, raw, size = digest_file(path, keep_bytes=is_text)
        except OSError as exc:
            errors.append(f"unreadable: {relative}: {exc.__class__.__name__}")
            continue

        bucket = stats[group]
        bucket["files"] += 1
        bucket["bytes"] += size
        manifests[group].update(f"{relative}\0{size}\0{file_hash}\n".encode())

        if is_text:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                bucket["invalid_utf8_text_files"] += 1
                if group in GOVERNED:
                    errors.append(f"expected UTF-8 text is invalid: {relative}")
                continue
            bucket["text_files"] += 1
            bucket["text_lines"] += len(text.splitlines())

            relative_text = relative.as_posix()
            if (
                relative_text.startswith("skill/day_dev/references/")
                and relative_text.endswith(".md")
                and len(text.splitlines()) > 300
                and not re.search(r"^##\s+(?:สารบัญ|Table of Contents)\s*$", "\n".join(text.splitlines()[:100]), re.MULTILINE | re.IGNORECASE)
            ):
                errors.append(f"long reference has no early table of contents: {relative}")

            if (
                relative_text.startswith("skill/day_dev/")
                and "/" not in relative_text.removeprefix("skill/day_dev/")
                and relative_text.endswith("_skill.md")
                and len(text.splitlines()) > 500
            ):
                errors.append(f"top-level skill exceeds 500-line routing budget: {relative}")
            if group in GOVERNED and any(
                line.startswith(("<<<<<<< ", "=======", ">>>>>>> "))
                for line in text.splitlines()
            ):
                errors.append(f"merge-conflict marker: {relative}")
        else:
            bucket["binary_files"] += 1

        if group in GOVERNED and path.name == ".DS_Store":
            errors.append(f"generated Finder metadata in governed corpus: {relative}")
        if group in GOVERNED and "__pycache__" in relative.parts:
            errors.append(f"Python cache in governed corpus: {relative}")

    summary = {
        "workspace": str(workspace),
        "total": {
            "files": sum(item["files"] for item in stats.values()),
            "bytes": sum(item["bytes"] for item in stats.values()),
            "text_files": sum(item["text_files"] for item in stats.values()),
            "text_lines": sum(item["text_lines"] for item in stats.values()),
            "binary_files": sum(item["binary_files"] for item in stats.values()),
        },
        "categories": {
            name: {**dict(values), "manifest_sha256": manifests[name].hexdigest()}
            for name, values in sorted(stats.items())
        },
        "errors": errors,
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print("total " + " ".join(f"{key}={value}" for key, value in summary["total"].items()))
        for name, values in summary["categories"].items():
            print(name + " " + " ".join(f"{key}={value}" for key, value in values.items()))
        for error in errors:
            print(f"ERROR: {error}")
        print(f"RESULT errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
