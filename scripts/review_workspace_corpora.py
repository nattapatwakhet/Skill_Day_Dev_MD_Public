#!/usr/bin/env python3
"""Review every non-application workspace root without promoting static evidence to runtime knowledge."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path

from build_workspace_project_packs import ENTRY_NAMES, classify, relative_inside


README_NAMES = {"readme", "readme.md", "readme.txt", "readme.rst"}
LICENSE_PREFIXES = ("license", "copying", "notice", "third_party")
MANIFEST_NAMES = {
    "package.json", "composer.json", "pubspec.yaml", "requirements.txt",
    "pyproject.toml", "cargo.toml", "go.mod", "docker-compose.yml",
    "docker-compose.yaml", "compose.yml", "compose.yaml",
}
SENSITIVE_PARTS = {"id_card", "driver_license", "passport", "credential", "secret", "token", ".env"}
GENERATED_PARTS = {"node_modules", "vendor", "build", "dist", ".next", ".dart_tool", "pods", "system"}


def is_entry(project: str, path: str) -> bool:
    item = Path(relative_inside(project, path))
    return item.name.lower() in ENTRY_NAMES and not ({part.lower() for part in item.parts} & GENERATED_PARTS)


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
    projects = {row["id"]: row for row in summary["projects"]}
    roots = set(projects)
    details: dict[str, dict] = {}
    for project, project_row in projects.items():
        kind, parent = classify(project, roots)
        if kind in {"application", "application-module"}:
            continue
        details[project] = {
            "project": project,
            "class": kind,
            "parent": parent,
            "counts": project_row["counts"],
            "extensions": project_row["extensions"],
            "readmes": [], "licenses": [], "manifests": [], "entrypoints": [],
            "sensitive_path_candidates": 0,
            "generated_or_dependency_files": project_row["counts"].get("generated", 0)
                + project_row["counts"].get("dependency", 0),
        }

    with Path(args.files).open(encoding="utf-8", errors="replace") as handle:
        next(handle, None)
        for line in handle:
            project, path, category, _ = line.rstrip("\n").split("\t", 3)
            row = details.get(project)
            if row is None:
                continue
            name = Path(path).name.lower()
            relative_parts = {part.lower() for part in Path(relative_inside(project, path)).parts}
            if name in README_NAMES and len(row["readmes"]) < 20:
                row["readmes"].append(path)
            if name.startswith(LICENSE_PREFIXES) and len(row["licenses"]) < 20:
                row["licenses"].append(path)
            if name in MANIFEST_NAMES and len(row["manifests"]) < 20:
                row["manifests"].append(path)
            if category in {"source", "text"} and is_entry(project, path) and len(row["entrypoints"]) < 30:
                row["entrypoints"].append(path)
            if relative_parts & SENSITIVE_PARTS or any(part.endswith((".p8", ".p12", ".pem", ".key")) for part in relative_parts):
                row["sensitive_path_candidates"] += 1

    reviewed = []
    for project in sorted(details):
        row = details[project]
        kind = row["class"]
        boundaries = {
            "external-reference": "Review public contract, version, license and actual caller before reuse; package presence is not full understanding.",
            "sample-reference": "Use as comparison/prototype only; verify license, data provenance and compatibility before adaptation.",
            "tool-data-test": "Determine tool, dataset or test role; runtime and data-quality evidence remain separate.",
            "deployment-artifact": "Snapshot only; compare checksum/source manifest and production state before upload or rollback.",
            "template": "Starter structure only; placeholders and defaults are not production policy.",
            "workspace-root": "Routing/container root; child project packs are the execution source of truth.",
            "project": "Project root reviewed statically; inspect scoped execution path before mutation.",
            "module": "Nested module reviewed statically; parent and module contracts both apply.",
        }
        row["status"] = "reviewed-static"
        row["evidence_ceiling"] = boundaries.get(kind, "Static corpus review only; verify execution before use.")
        row["reviewed_at"] = datetime.now(timezone.utc).isoformat()
        reviewed.append(row)

    payload = {
        "schema_version": 1,
        "workspace": str(workspace),
        "source_inventory_sha256": summary["manifest_sha256"],
        "reviewed_roots": len(reviewed),
        "projects": reviewed,
    }
    Path(args.json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    class_counts = Counter(row["class"] for row in reviewed)
    lines = [
        "# Workspace non-application corpus review", "",
        f"Source inventory SHA-256: `{summary['manifest_sha256']}`", "",
        f"Coverage: {len(reviewed)}/{len(reviewed)} non-application roots.", "",
        "`reviewed-static` means identity/composition/provenance surfaces and evidence ceiling were reviewed; it does not prove runtime behavior or full dependency understanding.", "",
        "## Class coverage", "",
        "| Class | Roots |", "|---|---:|",
    ]
    lines.extend(f"| `{name}` | {count} |" for name, count in sorted(class_counts.items()))
    lines.extend(["", "## Root review", "", "| Root | Class | README | License | Manifest | Entry | Sensitive-path candidates | Boundary |", "|---|---|---:|---:|---:|---:|---:|---|"])
    for row in reviewed:
        boundary = row["evidence_ceiling"].replace("|", "\\|")
        lines.append(
            f"| `{row['project']}` | `{row['class']}` | {len(row['readmes'])} | {len(row['licenses'])} | "
            f"{len(row['manifests'])} | {len(row['entrypoints'])} | {row['sensitive_path_candidates']} | {boundary} |"
        )
    lines.extend([
        "", "## Safety boundary", "",
        "- Dependency/generated files remain in the denominator but are not promoted as authored rules.",
        "- Sensitive-path candidates are counts only; file contents were not opened or copied into memory.",
        "- Deployment artifacts are historical/package snapshots until checksums and target server state are verified.",
        "- A future task must reopen the exact README/manifest/caller/source path it relies on and verify freshness.", "",
    ])
    Path(args.markdown).write_text("\n".join(lines), encoding="utf-8")
    print(f"reviewed={len(reviewed)} classes={dict(class_counts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
