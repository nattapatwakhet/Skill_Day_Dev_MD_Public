#!/usr/bin/env python3
"""Extract provenance-bearing static route/API/data/import flow candidates per project."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


PATTERNS = {
    "route": [
        re.compile(r"\$routes->(?:get|post|put|delete|patch|match|resource|group)\s*\(\s*['\"]([^'\"]+)"),
        re.compile(r"\$route\s*\[\s*['\"]([^'\"]+)['\"]\s*\]"),
        re.compile(r"\b(?:Route|router)\.(?:get|post|put|delete|patch|use)\s*\(\s*['\"]([^'\"]+)"),
    ],
    "outbound_api": [
        re.compile(r"\b(?:fetch|axios\.(?:get|post|put|delete|patch))\s*\(\s*[`'\"]([^`'\"]+)"),
        re.compile(r"\b(?:http|dio)\.(?:get|post|put|delete|patch)\s*\(\s*(?:Uri\.parse\s*\()?['\"]([^'\"]+)"),
        re.compile(r"\b(?:baseURL|baseUrl|apiUrl|api_url)\s*[:=]\s*['\"]([^'\"]+)"),
    ],
    "data": [
        re.compile(r"(?:->|\.)table\s*\(\s*['\"]([A-Za-z0-9_.$-]+)"),
        re.compile(r"(?:->|\.)(?:from|join|insert|update|delete)\s*\(\s*['\"]([A-Za-z0-9_.$-]+)"),
        re.compile(r"\b(?:FROM|JOIN|INTO|UPDATE)\s+[`\"]?([A-Za-z0-9_.$-]+)", re.IGNORECASE),
        re.compile(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"]?([A-Za-z0-9_.$-]+)", re.IGNORECASE),
    ],
    "import": [
        re.compile(r"\bfrom\s+['\"](\.[^'\"]+)['\"]"),
        re.compile(r"\brequire\s*\(\s*['\"](\.[^'\"]+)['\"]\s*\)"),
        re.compile(r"^\s*(?:from|import)\s+([A-Za-z0-9_.]+)", re.MULTILINE),
        re.compile(r"^\s*import\s+['\"]([^'\"]+)['\"]", re.MULTILINE),
    ],
}

SOURCE_SUFFIXES = {".php", ".js", ".jsx", ".ts", ".tsx", ".dart", ".py", ".sql", ".go", ".rs", ".java", ".kt", ".swift"}
BLOCKED_FLOW_DIRS = {"vendor", "node_modules", "system", "build", "dist", ".vite", ".next", ".dart_tool", ".cache"}
DATA_SUFFIXES = {".php", ".py", ".sql"}
DATA_PATH_PARTS = {"model", "models", "migration", "migrations", "database", "databases", "repository", "repositories", "schema", "sql"}
DATA_STOPWORDS = {"a", "an", "any", "account", "consideration", "current_timestamp", "each", "environment", "firing", "line", "nested", "server", "the", "their", "this", "which", "your"}


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def project_relative(project: str, relative: str) -> Path:
    if project == ".":
        return Path(relative)
    prefix = project.rstrip("/") + "/"
    return Path(relative[len(prefix):] if relative.startswith(prefix) else relative)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--json", required=True)
    parser.add_argument("--markdown", required=True)
    args = parser.parse_args()
    workspace = Path(args.workspace).resolve()
    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    roots = {row["id"] for row in summary["projects"]}
    findings: dict[str, dict[str, list[dict]]] = {root: defaultdict(list) for root in roots}
    scanned = Counter()
    skipped_large = Counter()

    with Path(args.files).open(encoding="utf-8", errors="replace") as handle:
        next(handle, None)
        for line in handle:
            project, relative, category, size_text = line.rstrip("\n").split("\t", 3)
            path = workspace / relative
            if project not in roots or category != "source" or path.suffix.lower() not in SOURCE_SUFFIXES:
                continue
            if {part.lower() for part in project_relative(project, relative).parts} & BLOCKED_FLOW_DIRS:
                continue
            size = int(size_text)
            if size > 2_000_000:
                skipped_large[project] += 1
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            scanned[project] += 1
            for kind, regexes in PATTERNS.items():
                if kind == "data":
                    relative_parts = {part.lower() for part in project_relative(project, relative).parts}
                    if path.suffix.lower() not in DATA_SUFFIXES or (path.suffix.lower() != ".sql" and not (relative_parts & DATA_PATH_PARTS)):
                        continue
                for regex in regexes:
                    for match in regex.finditer(text):
                        rows = findings[project][kind]
                        if len(rows) >= 500:
                            break
                        value = next((group for group in match.groups() if group is not None), match.group(0))
                        if kind == "data" and value.lower() in DATA_STOPWORDS:
                            continue
                        rows.append({"value": value[:500], "path": relative, "line": line_number(text, match.start())})

    payload = {
        "schema_version": 1,
        "source_inventory_sha256": summary["manifest_sha256"],
        "evidence_boundary": "Static candidates only; dynamic/runtime behavior is not proven.",
        "projects": [],
    }
    lines = ["# Workspace static execution/data flow map", "", f"Source inventory SHA-256: `{summary['manifest_sha256']}`", "", "Static candidates with file/line provenance only. Dynamic/runtime behavior remains unverified.", "", "| Project | Scanned | Routes | Outbound API | Data | Imports | Large skipped |", "|---|---:|---:|---:|---:|---:|---:|"]
    for project in sorted(roots):
        groups = findings[project]
        item = {"id": project, "scanned_source_files": scanned[project], "skipped_large_files": skipped_large[project], "findings": dict(groups)}
        payload["projects"].append(item)
        lines.append(f"| `{project}` | {scanned[project]} | {len(groups['route'])} | {len(groups['outbound_api'])} | {len(groups['data'])} | {len(groups['import'])} | {skipped_large[project]} |")
    Path(args.json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(args.markdown).write_text("\n".join(lines) + "\n", encoding="utf-8")
    totals = Counter()
    for item in payload["projects"]:
        for kind, rows in item["findings"].items():
            totals[kind] += len(rows)
    print(json.dumps({"projects": len(payload["projects"]), "scanned": sum(scanned.values()), "findings": totals}, ensure_ascii=False, default=dict))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
