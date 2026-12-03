#!/usr/bin/env python3
"""Read-only workspace inventory: projects, files, symbols, manifests, dependencies and Git provenance."""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


MANIFESTS = {"package.json", "composer.json", "pubspec.yaml", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod", "docker-compose.yml", "docker-compose.yaml", "compose.yaml"}
DEPENDENCY_DIRS = {"node_modules", "vendor", "venv", ".venv", "Pods", ".pnpm-store", "site-packages", ".cache", "tcpdf"}
GENERATED_DIRS = {"build", "dist", ".dart_tool", ".next", ".vite", "coverage", "__pycache__", ".pytest_cache", ".mypy_cache", ".gradle"}
INTERNAL_DIRS = {".git"}
SOURCE_EXTS = {".py", ".php", ".js", ".jsx", ".ts", ".tsx", ".dart", ".java", ".kt", ".kts", ".swift", ".go", ".rs", ".sql", ".sh", ".mjs", ".cjs"}
TEXT_EXTS = SOURCE_EXTS | {".md", ".json", ".yaml", ".yml", ".toml", ".xml", ".html", ".css", ".scss", ".txt", ".env", ".ini", ".conf", ".properties", ".gradle"}
ARCHIVE_EXTS = {".zip", ".tar", ".gz", ".tgz", ".rar", ".7z", ".bak"}
MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp3", ".wav", ".mp4", ".mov", ".pdf", ".docx", ".pptx", ".xlsx"}
SYMBOL_RE = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(?:function|class|interface|enum|def)\s+([A-Za-z_$][\w$]*)|^\s*(?:public|protected|private|static|final|const|async|abstract|override|external|factory|late|\s)*\s*(?:[\w<>?\[\],.|:&]+\s+)+([A-Za-z_$][\w$]*)\s*\([^;]*\)\s*(?:\{|=>)")


def run_git(root: Path, *args: str, timeout: int = 20) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip()


def category(parts: tuple[str, ...], suffix: str) -> str:
    if any(part in DEPENDENCY_DIRS for part in parts):
        return "dependency"
    if any(part in GENERATED_DIRS for part in parts):
        return "generated"
    if suffix in ARCHIVE_EXTS:
        return "archive"
    if suffix in MEDIA_EXTS:
        return "media"
    if suffix in SOURCE_EXTS:
        return "source"
    if suffix in TEXT_EXTS or not suffix:
        return "text"
    return "binary_other"


def symbols(path: Path) -> list[str]:
    if path.suffix.lower() not in SOURCE_EXTS or path.stat().st_size > 2_000_000:
        return []
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    if path.suffix.lower() == ".py":
        try:
            tree = ast.parse(content)
            return [node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        except SyntaxError:
            return []
    found: list[str] = []
    for line in content.splitlines():
        match = SYMBOL_RE.match(line)
        if match:
            found.append(next(group for group in match.groups() if group))
    return found


def manifest_dependencies(path: Path) -> list[str]:
    try:
        if path.name == "package.json":
            data = json.loads(path.read_text(encoding="utf-8"))
            return sorted(set((data.get("dependencies") or {})) | set((data.get("devDependencies") or {})))
        if path.name == "composer.json":
            data = json.loads(path.read_text(encoding="utf-8"))
            return sorted(set((data.get("require") or {})) | set((data.get("require-dev") or {})))
        if path.name == "pubspec.yaml":
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            in_deps = False
            deps = []
            for line in lines:
                if re.match(r"^(dependencies|dev_dependencies):\s*$", line):
                    in_deps = True
                    continue
                if in_deps and line and not line.startswith(" "):
                    in_deps = False
                match = re.match(r"^  ([A-Za-z0-9_-]+):", line) if in_deps else None
                if match and match.group(1) != "flutter":
                    deps.append(match.group(1))
            return sorted(set(deps))
        if path.name == "requirements.txt":
            return sorted({re.split(r"[<>=!~\[]", line.strip())[0] for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip() and not line.lstrip().startswith("#")})
    except (OSError, ValueError, TypeError):
        return []
    return []


def project_id(workspace: Path, path: Path, roots: set[Path]) -> str:
    current = path.parent
    while current != workspace and workspace in current.parents:
        if current in roots:
            return str(current.relative_to(workspace))
        current = current.parent
    return "."


def is_owned_path(workspace: Path, path: Path) -> bool:
    """Return True when a path belongs to workspace-authored/project material."""
    relative = path.relative_to(workspace)
    excluded = DEPENDENCY_DIRS | GENERATED_DIRS
    return not any(part in excluded for part in relative.parts)


def markdown_report(summary: dict) -> str:
    denominator = summary["denominator"]
    lines = [
        "# Workspace intelligence inventory",
        "",
        f"Generated: `{summary['generated_at']}`",
        f"Manifest SHA-256: `{summary['manifest_sha256']}`",
        "",
        "## Evidence boundary",
        "",
        "This inventory proves file enumeration and static structure only. It does not prove runtime behavior, production configuration, external-service behavior, or perfect response correctness.",
        "",
        "## Denominator",
        "",
        f"- Files indexed: {denominator['files']:,}",
        f"- Owned project roots: {denominator['projects']:,}",
        f"- Owned manifests: {denominator['manifests']:,}",
        f"- Git repositories: {denominator['git_roots']:,}",
        f"- Static symbols indexed: {denominator['symbols']:,}",
        "",
        "## Projects",
        "",
        "| Project | Source | Text | Dependency | Generated | Media | Other |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for project in summary["projects"]:
        counts = project["counts"]
        other = sum(value for key, value in counts.items() if key not in {"source", "text", "dependency", "generated", "media"})
        lines.append(
            f"| `{project['id']}` | {counts.get('source', 0):,} | {counts.get('text', 0):,} | "
            f"{counts.get('dependency', 0):,} | {counts.get('generated', 0):,} | {counts.get('media', 0):,} | {other:,} |"
        )
    lines.extend(["", "## Git provenance", "", "| Repository | Branch | HEAD | Reachable commits | Reachable objects |", "|---|---|---|---:|---:|"])
    for repo in summary["git"]:
        lines.append(
            f"| `{repo['path']}` | `{repo['branch'] or '-'}` | `{repo['head'] or '-'}` | "
            f"{repo['reachable_commits'] if repo['reachable_commits'] is not None else '-'} | {repo['reachable_objects']:,} |"
        )
    lines.extend(["", "## Dependency manifests", ""])
    for manifest in summary["manifests"]:
        lines.append(f"- `{manifest['path']}` — {len(manifest['dependencies'])} declared dependencies")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", default=str(Path(__file__).resolve().parents[3]))
    parser.add_argument("--summary", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--symbols", required=True)
    parser.add_argument("--markdown", required=True)
    parser.add_argument(
        "--extra-root",
        action="append",
        default=[],
        help="Workspace-relative project root without a supported manifest or nested .git; repeat as needed",
    )
    args = parser.parse_args()
    workspace = Path(args.workspace).resolve()
    all_files: list[Path] = []
    git_roots: list[Path] = []
    manifests: list[Path] = []

    for current, dirs, files in os.walk(workspace):
        current_path = Path(current)
        if ".git" in dirs and is_owned_path(workspace, current_path):
            git_roots.append(current_path)
        dirs[:] = [name for name in dirs if name not in INTERNAL_DIRS]
        for name in files:
            path = current_path / name
            all_files.append(path)
            if name in MANIFESTS and is_owned_path(workspace, path):
                manifests.append(path)

    extra_roots: set[Path] = set()
    for relative in args.extra_root:
        candidate = (workspace / relative).resolve()
        if candidate == workspace or workspace not in candidate.parents:
            parser.error(f"--extra-root must resolve inside workspace: {relative}")
        if not candidate.is_dir():
            parser.error(f"--extra-root is not a directory: {relative}")
        extra_roots.add(candidate)

    project_roots = {path.parent for path in manifests} | set(git_roots) | extra_roots
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    sizes: dict[str, Counter[str]] = defaultdict(Counter)
    ext_counts: dict[str, Counter[str]] = defaultdict(Counter)
    symbol_rows: list[tuple[str, str, str]] = []
    file_rows: list[tuple[str, str, str, int]] = []

    for path in all_files:
        relative = path.relative_to(workspace)
        suffix = path.suffix.lower()
        kind = category(relative.parts, suffix)
        project = project_id(workspace, path, project_roots)
        try:
            size = path.stat().st_size
        except OSError:
            size = 0
        counts[project][kind] += 1
        sizes[project][kind] += size
        ext_counts[project][suffix or "[none]"] += 1
        file_rows.append((project, str(relative), kind, size))
        if kind == "source":
            for name in symbols(path):
                symbol_rows.append((project, str(relative), name))

    manifest_rows = []
    for path in sorted(manifests):
        manifest_rows.append({"path": str(path.relative_to(workspace)), "dependencies": manifest_dependencies(path)})

    git_rows = []
    for root in sorted(set(git_roots)):
        objects = run_git(root, "rev-list", "--objects", "--all")
        commits = run_git(root, "rev-list", "--count", "--all")
        head = run_git(root, "rev-parse", "--short", "HEAD")
        branch = run_git(root, "branch", "--show-current")
        git_rows.append({
            "path": str(root.relative_to(workspace)) if root != workspace else ".",
            "head": head,
            "branch": branch,
            "reachable_commits": int(commits) if commits and commits.isdigit() else None,
            "reachable_objects": len(objects.splitlines()) if objects else 0,
        })

    summary = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workspace": str(workspace),
        "denominator": {"files": len(all_files), "projects": len(project_roots), "manifests": len(manifests), "git_roots": len(set(git_roots)), "symbols": len(symbol_rows)},
        "projects": [
            {"id": project, "counts": dict(counts[project]), "bytes": dict(sizes[project]), "extensions": dict(ext_counts[project])}
            for project in sorted(counts)
        ],
        "manifests": manifest_rows,
        "explicit_project_roots": [str(path.relative_to(workspace)) for path in sorted(extra_roots)],
        "git": git_rows,
    }
    summary["manifest_sha256"] = hashlib.sha256(json.dumps(summary, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    Path(args.summary).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(args.files).write_text("project\tpath\tcategory\tbytes\n" + "\n".join("\t".join(map(str, row)) for row in sorted(file_rows)) + "\n", encoding="utf-8")
    Path(args.symbols).write_text("project\tpath\tsymbol\n" + "\n".join("\t".join(row) for row in sorted(symbol_rows)) + "\n", encoding="utf-8")
    Path(args.markdown).write_text(markdown_report(summary), encoding="utf-8")
    print(json.dumps(summary["denominator"], ensure_ascii=False))
    print(f"manifest_sha256={summary['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
