#!/usr/bin/env python3
"""Build evidence-calibrated bootstrap packs from workspace intelligence artifacts."""

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re


ENTRY_NAMES = {
    "main.dart", "main.py", "app.py", "manage.py", "server.py", "index.php", "index.js",
    "index.ts", "main.js", "main.ts", "main.tsx", "main.jsx", "app.js", "app.tsx",
    "docker-compose.yml", "docker-compose.yaml", "compose.yaml", "spark", "artisan",
}
SURFACE_PARTS = {
    "route", "routes", "controller", "controllers", "model", "models", "migration",
    "migrations", "schema", "service", "services", "repository", "repositories", "api", "sql",
}
PROJECT_NOTES = {
    "cm_dev": [
        "Archive/training corpus, not an active extracted application: 11 outer ZIP workshops/examples and one two-page deployment-command PDF were reviewed on 2026-11-04.",
        "Several outer ZIP files contain nested ZIP snapshots; inspect only the selected example's nested archive, version, license and provenance before reuse.",
    ],
    "game/vanguard": [
        "Corpus workflow: scrape official Bushiroad data -> generate paired Thai artifacts -> structural validation -> terminology audit -> deck artifacts.",
        "Verified 2026-11-04 with Python 3.12: 30 sets, 1,873/1,873 main cards plus D-VS06 T01-T03; terminology audit 6,505 occurrences with zero issues.",
        "Evidence ceiling: most Thai text remains machine draft; automated validation is not official translation, full human line review, restriction freshness or playtest evidence.",
    ],
}


def slug(value: str) -> str:
    base = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower() or "workspace-root"
    return f"{base[:72]}-{hashlib.sha256(value.encode()).hexdigest()[:8]}"


def classify(project: str, roots: set[str]) -> tuple[str, str | None]:
    if project == ".":
        return "workspace-root", None
    parents = [root for root in roots if root != "." and project.startswith(root + "/")]
    parent = max(parents, key=len) if parents else None
    parts = set(project.lower().split("/"))
    lower = project.lower()
    if lower == "cm_dev":
        kind = "sample-reference"
    elif "up load server" in lower:
        kind = "deployment-artifact"
    elif lower.startswith("skill/other skill/") or "pspdfkit-flutter-master" in lower:
        kind = "external-reference"
    elif lower.startswith("template/"):
        kind = "template"
    elif "exam" in parts:
        kind = "sample-reference"
    elif parts & {"program", "scripts", "test", "tests", "jmeter", "docker"} or project in {"ai", "python/image_data", "docker"}:
        kind = "tool-data-test"
    elif parts & {"app", "web", "api"}:
        kind = "application-module" if parent else "application"
    else:
        kind = "module" if parent else "project"
    return kind, parent


def manifest_detail(workspace: Path, relative: str) -> dict:
    path = workspace / relative
    result = {"path": relative, "commands": [], "dependencies": []}
    try:
        if path.name in {"package.json", "composer.json"}:
            data = json.loads(path.read_text(encoding="utf-8"))
            result["commands"] = [f"{key}: {value}" for key, value in (data.get("scripts") or {}).items()]
            dep_keys = ("dependencies", "devDependencies") if path.name == "package.json" else ("require", "require-dev")
            deps = {}
            for key in dep_keys:
                deps.update(data.get(key) or {})
            result["dependencies"] = [f"{key} {value}" for key, value in sorted(deps.items())]
        elif path.name == "pubspec.yaml":
            text = path.read_text(encoding="utf-8", errors="replace")
            sdk = re.findall(r"^\s*sdk:\s*(.+)$", text, re.MULTILINE)
            result["commands"] = ["flutter pub get", "flutter analyze", "flutter test", "flutter build <target>"]
            result["notes"] = [f"sdk declaration: {item.strip()}" for item in sdk[:3]]
        elif path.name == "requirements.txt":
            result["dependencies"] = [line.strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip() and not line.lstrip().startswith("#")]
            result["commands"] = ["python -m pip install -r requirements.txt"]
        elif path.name.startswith("docker-compose") or path.name in {"compose.yaml", "compose.yml"}:
            result["commands"] = [f"docker compose -f {path.name} config", f"docker compose -f {path.name} up"]
    except (OSError, ValueError, TypeError) as exc:
        result["parse_error"] = type(exc).__name__
    return result


def existing_statuses(path: Path | None) -> dict[str, str]:
    if path is None or not path.exists():
        return {}
    rank = {"indexed-bootstrap": 0, "indexed": 1, "reviewed-static": 2, "partial": 3, "learned": 4}
    statuses: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith("|") or "`" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        paths = re.findall(r"`([^`]+)`", cells[1])
        status = cells[2].strip(" `")
        if status not in rank:
            continue
        for value in paths:
            if value == "." or "detected roots" in cells[1]:
                continue
            if rank.get(status, 0) > rank.get(statuses.get(value, "indexed-bootstrap"), 0):
                statuses[value] = status
    return statuses


def relative_inside(project: str, path: str) -> str:
    if project == ".":
        return path
    prefix = project.rstrip("/") + "/"
    return path[len(prefix):] if path.startswith(prefix) else path


def is_entry(project: str, path: str) -> bool:
    path = relative_inside(project, path)
    item = Path(path)
    blocked = {"vendor", "system", "node_modules", "build", "dist", ".vite", ".next"}
    return not (set(item.parts) & blocked) and (item.name.lower() in ENTRY_NAMES or str(item).endswith(("/public/index.php", "/bin/console")))


def is_surface(project: str, path: str) -> bool:
    item = Path(relative_inside(project, path))
    lower_parts = {part.lower() for part in item.parts}
    suffix = Path(path).suffix.lower()
    blocked = {"vendor", "system", "node_modules", "build", "dist", ".vite", ".next"}
    return item.name != ".DS_Store" and not (lower_parts & blocked) and (bool(lower_parts & SURFACE_PARTS) or suffix == ".sql")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--symbols", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--catalog", required=True)
    parser.add_argument("--existing-index")
    parser.add_argument("--reviewed-corpus")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    projects = {row["id"]: row for row in summary["projects"]}
    roots = set(projects)
    known_status = existing_statuses(Path(args.existing_index) if args.existing_index else None)
    if args.reviewed_corpus:
        reviewed_payload = json.loads(Path(args.reviewed_corpus).read_text(encoding="utf-8"))
        for reviewed in reviewed_payload.get("projects", []):
            project = reviewed.get("project")
            if project in projects and known_status.get(project) not in {"partial", "learned"}:
                known_status[project] = "reviewed-static"
    manifests_by_project: dict[str, list[dict]] = defaultdict(list)
    for row in summary["manifests"]:
        owner = max((root for root in roots if root == "." or row["path"].startswith(root + "/")), key=len)
        manifests_by_project[owner].append(manifest_detail(workspace, row["path"]))

    entries: dict[str, list[str]] = defaultdict(list)
    surfaces: dict[str, list[str]] = defaultdict(list)
    with Path(args.files).open(encoding="utf-8", errors="replace") as handle:
        next(handle, None)
        for line in handle:
            project, path, category, _ = line.rstrip("\n").split("\t", 3)
            if category not in {"source", "text"}:
                continue
            if is_entry(project, path) and len(entries[project]) < 30:
                entries[project].append(path)
            if is_surface(project, path) and len(surfaces[project]) < 40:
                surfaces[project].append(path)

    symbols: dict[str, list[tuple[str, str]]] = defaultdict(list)
    with Path(args.symbols).open(encoding="utf-8", errors="replace") as handle:
        next(handle, None)
        for line in handle:
            project, path, name = line.rstrip("\n").split("\t", 2)
            if name == "main" and path not in entries[project] and len(entries[project]) < 30:
                entries[project].append(path)
            if len(symbols[project]) < 50:
                symbols[project].append((path, name))

    git_rows = summary.get("git", [])
    output = Path(args.out_dir)
    output.mkdir(parents=True, exist_ok=True)
    catalog_rows = []
    for project in sorted(projects):
        kind, parent = classify(project, roots)
        git = max((row for row in git_rows if row["path"] == "." or project == row["path"] or project.startswith(row["path"] + "/")), key=lambda row: len(row["path"]), default=None)
        filename = slug(project) + ".md"
        status = known_status.get(project, "indexed-bootstrap")
        row = projects[project]
        lines = [
            f"# Project bootstrap — `{project}`", "",
            f"Status: `{status}` — existing status is preserved from PROJECT_KNOWLEDGE_INDEX; new static evidence does not auto-promote", "",
            "## Identity", "",
            f"- Classification: `{kind}`", f"- Parent project: `{parent or '-'}`",
            f"- Source files: {row['counts'].get('source', 0):,}", f"- Dependency files: {row['counts'].get('dependency', 0):,}",
            f"- Generated files: {row['counts'].get('generated', 0):,}", "",
            "## Git checkpoint", "",
        ]
        if git:
            lines.extend([f"- Repository: `{git['path']}`", f"- Branch: `{git.get('branch') or '-'}`", f"- HEAD: `{git.get('head') or '-'}`", f"- Reachable commits/objects: `{git.get('reachable_commits')}` / `{git.get('reachable_objects')}`"])
        else:
            lines.append("- No enclosing Git root found in static inventory")
        lines.extend(["", "## Declared manifests, commands and dependencies", ""])
        if manifests_by_project[project]:
            for manifest in manifests_by_project[project]:
                lines.append(f"### `{manifest['path']}`")
                lines.append("")
                lines.extend(f"- Command (declared/inferred, not executed): `{item}`" for item in manifest.get("commands", [])[:20])
                lines.extend(f"- Dependency: `{item}`" for item in manifest.get("dependencies", [])[:80])
                if len(manifest.get("dependencies", [])) > 80:
                    lines.append(f"- Dependency list truncated in pack: {len(manifest['dependencies'])} total; full manifest is source of truth")
                lines.append("")
        else:
            lines.append("- No owned manifest mapped to this root")
        lines.extend(["", "## Entrypoint candidates", ""])
        if entries[project]:
            lines.extend(f"- `{item}`" for item in entries[project])
        else:
            lines.append("- None detected by filename heuristic")
        lines.extend(["", "## API/data/execution surface candidates", ""])
        if surfaces[project]:
            lines.extend(f"- `{item}`" for item in surfaces[project])
        else:
            lines.append("- None detected by path heuristic")
        lines.extend(["", "## Static symbol sample", ""])
        if symbols[project]:
            lines.extend(f"- `{name}` — `{path}`" for path, name in symbols[project])
        else:
            lines.append("- No owned static symbols detected")
        lines.extend(["", "## Evidence boundary / next verification", "", "- Verify actual entrypoint and primary user/business flow from source", "- Trace UI/API/service/model/schema or equivalent execution/data path", "- Run only safe declared commands after environment/side-effect preflight", "- Record runtime outcome, auth/schema/config/deploy source of truth and gotchas", "- `reviewed-static` is appropriate for non-runtime corpora; promote applications to `partial`/`learned` only through `project_learning_skill.md` Definition of learned", ""])
        if project in PROJECT_NOTES:
            lines.extend(["## Curated project notes", ""])
            lines.extend(f"- {note}" for note in PROJECT_NOTES[project])
            lines.append("")
        (output / filename).write_text("\n".join(lines), encoding="utf-8")
        catalog_rows.append((project, kind, parent or "-", status, filename, len(entries[project]), len(surfaces[project]), len(symbols[project])))

    catalog = ["# Workspace project knowledge catalog", "", f"Source inventory SHA-256: `{summary['manifest_sha256']}`", "", "New rows start as `indexed-bootstrap`; existing index status is preserved. Static coverage does not auto-promote runtime knowledge.", "", "| Project | Class | Parent | Status | Pack | Entrypoints | Surfaces | Symbols |", "|---|---|---|---|---|---:|---:|---:|"]
    for project, kind, parent, status, filename, entry_count, surface_count, symbol_count in catalog_rows:
        catalog.append(f"| `{project}` | `{kind}` | `{parent}` | `{status}` | [`{filename}`](./project_knowledge/{filename}) | {entry_count} | {surface_count} | {symbol_count} |")
    catalog.extend(["", f"Coverage: {len(catalog_rows)}/{len(projects)} project roots.", ""])
    Path(args.catalog).write_text("\n".join(catalog), encoding="utf-8")
    print(f"packs={len(catalog_rows)} catalog={args.catalog}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
