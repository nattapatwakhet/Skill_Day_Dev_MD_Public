#!/usr/bin/env python3
"""Read every indexed workspace file safely and emit aggregate content evidence.

Text/source files receive encoding, line, TODO, structured-data and redacted
sensitive-pattern checks. Every readable file contributes a SHA-256 digest;
archives receive a non-extracting member inventory. Symlinks resolving outside
the workspace are recorded but never followed.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import threading
import zipfile


TEXT_CATEGORIES = {"source", "text"}
TEXT_LIMIT = 20 * 1024 * 1024
STRUCTURED_LIMIT = 20 * 1024 * 1024
JSONC_NAMES = {
    "devcontainer.json", "launch.json", "settings.json", "tasks.json",
    "tsconfig.json", "tsconfig.app.json", "tsconfig.node.json",
}
TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b", re.IGNORECASE)
SENSITIVE_PATTERNS = {
    "private-key-marker": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "generic-secret-assignment": re.compile(
        r"(?i)\b(?:api[_-]?key|client[_-]?secret|access[_-]?token|private[_-]?key|password)\b\s*[:=]\s*['\"]?[^\s'\"#]{8,}"
    ),
    "jwt-shape": re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
}
SENSITIVE_PATH_PARTS = {
    ".env", "credential", "credentials", "secret", "secrets", "private_key",
    "id_card", "driver_license", "passport",
}
NON_SEMANTIC_PARTS = {
    "node_modules", "vendor", "Pods", ".pnpm-store", "site-packages",
    "build", "dist", ".dart_tool", ".next", ".vite", "coverage",
    "writable", "logs", "log", ".git", "__pycache__", ".gradle",
}
NON_SEMANTIC_PARTS_LOWER = {part.lower() for part in NON_SEMANTIC_PARTS}


def inside(workspace: Path, path: Path) -> bool:
    try:
        path.relative_to(workspace)
    except ValueError:
        return False
    return True


def digest_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    total = 0
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
            total += len(chunk)
    return digest.hexdigest(), total


def inspect_zip(path: Path) -> tuple[int, int, bool, str | None]:
    try:
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            return (
                len(members),
                sum(item.file_size for item in members),
                any(item.filename.lower().endswith((".zip", ".rar", ".7z", ".tar", ".gz", ".tgz")) for item in members),
                None,
            )
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        return 0, 0, False, type(exc).__name__


def inspect_row(workspace: Path, row: tuple[str, str, str, int]) -> dict:
    project, relative, category, indexed_size = row
    path = workspace / relative
    result = {
        "project": project,
        "path": relative,
        "category": category,
        "indexed_size": indexed_size,
        "status": "read",
        "bytes": 0,
        "sha256": None,
        "lines": 0,
        "utf8": None,
        "todo": 0,
        "sensitive_patterns": [],
        "sensitive_path": bool({part.lower() for part in Path(relative).parts} & SENSITIVE_PATH_PARTS),
        "structured_error": None,
        "archive_members": 0,
        "archive_uncompressed_bytes": 0,
        "archive_nested": False,
        "archive_error": None,
    }
    try:
        if path.is_symlink():
            resolved = path.resolve(strict=False)
            if not inside(workspace, resolved):
                result["status"] = "external-symlink-not-followed"
                return result
        if not path.is_file():
            result["status"] = "missing-or-not-file"
            return result
        path_parts = {part.lower() for part in Path(relative).parts}
        semantic_text = (
            category in TEXT_CATEGORIES
            and indexed_size <= TEXT_LIMIT
            and not (path_parts & NON_SEMANTIC_PARTS_LOWER)
        )
        raw: bytes | None = None
        if semantic_text:
            raw = path.read_bytes()
            result["sha256"] = hashlib.sha256(raw).hexdigest()
            result["bytes"] = len(raw)
        else:
            file_hash, actual_size = digest_file(path)
            result["sha256"] = file_hash
            result["bytes"] = actual_size
        actual_size = result["bytes"]
        if path.suffix.lower() == ".zip":
            members, unpacked, nested, error = inspect_zip(path)
            result["archive_members"] = members
            result["archive_uncompressed_bytes"] = unpacked
            result["archive_nested"] = nested
            result["archive_error"] = error
        if not semantic_text:
            return result
        assert raw is not None
        try:
            text = raw.decode("utf-8")
            result["utf8"] = True
        except UnicodeDecodeError:
            result["utf8"] = False
            text = raw.decode("utf-8", errors="replace")
        result["lines"] = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        result["todo"] = len(TODO_RE.findall(text))
        result["sensitive_patterns"] = [name for name, pattern in SENSITIVE_PATTERNS.items() if pattern.search(text)]
        # Common editor/TypeScript JSON files accept comments and trailing commas;
        # strict json.loads would report those valid JSONC documents as corrupt.
        if (
            path.suffix.lower() == ".json"
            and path.name not in JSONC_NAMES
            and actual_size <= STRUCTURED_LIMIT
        ):
            try:
                json.loads(text)
            except (ValueError, TypeError) as exc:
                result["structured_error"] = f"json:{type(exc).__name__}"
    except (OSError, PermissionError) as exc:
        result["status"] = f"unreadable:{type(exc).__name__}"
    return result


def load_rows(path: Path) -> list[tuple[str, str, str, int]]:
    rows = []
    with path.open(encoding="utf-8", errors="replace") as handle:
        next(handle, None)
        for line in handle:
            project, relative, category, size = line.rstrip("\n").split("\t", 3)
            rows.append((project, relative, category, int(size)))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--json", required=True)
    parser.add_argument("--markdown", required=True)
    parser.add_argument("--sqlite", required=True)
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    rows = load_rows(Path(args.files))
    status = Counter()
    categories: dict[str, Counter] = defaultdict(Counter)
    projects: dict[str, Counter] = defaultdict(Counter)
    sensitive_types = Counter()
    sensitive_path_count = 0
    structured_errors: list[dict] = []
    utf8_errors: list[str] = []
    todo_paths: list[dict] = []
    archive_summary = Counter()
    total_lines = 0
    read_bytes = 0
    aggregate = hashlib.sha256()

    db_path = Path(args.sqlite)
    if db_path.exists():
        db_path.unlink()
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("CREATE TABLE files(path TEXT PRIMARY KEY, project TEXT, category TEXT, bytes INTEGER, sha256 TEXT, status TEXT)")
    connection.execute("CREATE INDEX idx_files_duplicate ON files(bytes, sha256)")
    lock = threading.Lock()

    def task(row: tuple[str, str, str, int]) -> dict:
        return inspect_row(workspace, row)

    batch = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for index, result in enumerate(pool.map(task, rows, chunksize=32), start=1):
            current_status = result["status"]
            status[current_status] += 1
            categories[result["category"]][current_status] += 1
            projects[result["project"]][current_status] += 1
            projects[result["project"]][f"category:{result['category']}"] += 1
            read_bytes += result["bytes"]
            total_lines += result["lines"]
            if result["sha256"]:
                aggregate.update(result["path"].encode("utf-8", errors="replace"))
                aggregate.update(result["sha256"].encode())
            if result["utf8"] is False and len(utf8_errors) < 500:
                utf8_errors.append(result["path"])
            if result["structured_error"] and len(structured_errors) < 500:
                structured_errors.append({"path": result["path"], "error": result["structured_error"]})
            if result["todo"] and len(todo_paths) < 1000:
                todo_paths.append({"path": result["path"], "count": result["todo"]})
            if result["sensitive_path"]:
                sensitive_path_count += 1
            for pattern in result["sensitive_patterns"]:
                sensitive_types[pattern] += 1
            if result["archive_members"] or result["archive_error"]:
                archive_summary["archives_inspected"] += 1
                archive_summary["members"] += result["archive_members"]
                archive_summary["uncompressed_bytes"] += result["archive_uncompressed_bytes"]
                archive_summary["nested_archives"] += int(result["archive_nested"])
                archive_summary["errors"] += int(bool(result["archive_error"]))
            batch.append((result["path"], result["project"], result["category"], result["bytes"], result["sha256"], current_status))
            if len(batch) >= 5000:
                with lock:
                    connection.executemany("INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?, ?, ?)", batch)
                    connection.commit()
                batch.clear()
            if index % 100000 == 0:
                print(f"progress={index}/{len(rows)}", flush=True)
    if batch:
        connection.executemany("INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?, ?, ?)", batch)
        connection.commit()

    duplicate_groups = connection.execute(
        "SELECT COUNT(*) FROM (SELECT bytes, sha256 FROM files WHERE status='read' AND sha256 IS NOT NULL GROUP BY bytes, sha256 HAVING COUNT(*) > 1)"
    ).fetchone()[0]
    duplicate_files = connection.execute(
        "SELECT COALESCE(SUM(c), 0) FROM (SELECT COUNT(*) AS c FROM files WHERE status='read' AND sha256 IS NOT NULL GROUP BY bytes, sha256 HAVING c > 1)"
    ).fetchone()[0]
    duplicate_samples = []
    for size, sha256, count in connection.execute(
        "SELECT bytes, sha256, COUNT(*) AS c FROM files WHERE status='read' AND sha256 IS NOT NULL GROUP BY bytes, sha256 HAVING c > 1 ORDER BY c DESC, bytes DESC LIMIT 100"
    ):
        paths = [row[0] for row in connection.execute("SELECT path FROM files WHERE bytes=? AND sha256=? ORDER BY path LIMIT 10", (size, sha256))]
        duplicate_samples.append({"bytes": size, "count": count, "sha256": sha256, "sample_paths": paths})
    connection.close()

    payload = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workspace": str(workspace),
        "evidence_boundary": "Every indexed path was attempted. Text/source received bounded semantic hygiene checks; binary/dependency/generated evidence is content hash/metadata only and does not prove runtime behavior.",
        "denominator": len(rows),
        "status": dict(status),
        "read_bytes": read_bytes,
        "text_lines": total_lines,
        "aggregate_path_content_sha256": aggregate.hexdigest(),
        "categories": {key: dict(value) for key, value in sorted(categories.items())},
        "projects": {key: dict(value) for key, value in sorted(projects.items())},
        "utf8_error_count": len(utf8_errors),
        "utf8_error_samples": utf8_errors,
        "structured_error_count": len(structured_errors),
        "structured_error_samples": structured_errors,
        "todo_path_samples": sorted(todo_paths, key=lambda row: (-row["count"], row["path"]))[:500],
        "sensitive_path_count": sensitive_path_count,
        "sensitive_pattern_file_counts": dict(sensitive_types),
        "archive_summary": dict(archive_summary),
        "duplicate_groups": duplicate_groups,
        "duplicate_files": duplicate_files,
        "duplicate_samples": duplicate_samples,
    }
    Path(args.json).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Deep workspace content audit", "",
        f"Generated: `{payload['generated_at']}`", "",
        payload["evidence_boundary"], "",
        "## Denominator", "",
        f"- Indexed paths attempted: {len(rows):,}",
        f"- Successfully read: {status.get('read', 0):,}",
        f"- Bytes read: {read_bytes:,}",
        f"- Text/source lines inspected: {total_lines:,}",
        f"- Aggregate path/content SHA-256: `{payload['aggregate_path_content_sha256']}`", "",
        "## Status", "", "| Status | Files |", "|---|---:|",
    ]
    lines.extend(f"| `{name}` | {count:,} |" for name, count in sorted(status.items()))
    lines.extend(["", "## Category coverage", "", "| Category | Read | Other |", "|---|---:|---:|"])
    for category, counts in sorted(categories.items()):
        other = sum(counts.values()) - counts.get("read", 0)
        lines.append(f"| `{category}` | {counts.get('read', 0):,} | {other:,} |")
    lines.extend([
        "", "## Content findings", "",
        f"- Invalid UTF-8 text/source samples retained: {len(utf8_errors):,}",
        f"- Structured JSON parse-error samples retained: {len(structured_errors):,}",
        f"- Sensitive-path candidates (path count only): {sensitive_path_count:,}",
        f"- Sensitive-pattern file counts (values never retained): `{dict(sensitive_types)}`",
        f"- Exact duplicate groups/files: {duplicate_groups:,} / {duplicate_files:,}",
        f"- ZIP archives inspected/members/nested/errors: {archive_summary.get('archives_inspected', 0):,} / {archive_summary.get('members', 0):,} / {archive_summary.get('nested_archives', 0):,} / {archive_summary.get('errors', 0):,}",
        "", "## Evidence ceiling", "",
        "- A successful content read proves bytes were accessible and hashed; it does not prove every dependency's semantics or runtime behavior.",
        "- Secret-pattern results are triage candidates only and contain no captured values.",
        "- TODO/duplicate/encoding findings require ownership and generated/dependency classification before remediation.",
        "- Runtime, DB, provider, browser, device, deployment and production claims require their own evidence.", "",
    ])
    Path(args.markdown).write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "denominator": len(rows), "status": dict(status), "bytes": read_bytes,
        "lines": total_lines, "duplicate_groups": duplicate_groups,
        "sensitive_pattern_file_counts": dict(sensitive_types),
    }, ensure_ascii=False))
    return 0 if sum(count for name, count in status.items() if name != "read") == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
