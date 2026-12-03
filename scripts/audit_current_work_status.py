#!/usr/bin/env python3
"""Read-only consistency gate for Day Dev current-work lifecycle metadata."""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
MEMORY = ROOT / "memory"
CANONICAL = MEMORY / "CURRENT_WORK_STATUS.md"
MONTHLY = MEMORY / "PROGRESS-october-2569-plan.md"
TERMINAL = re.compile(
    r"(?:สถานะ.{0,40}(?:เสร็จ|ยกเลิก|historical)|status.{0,20}(?:complete|cancelled|historical))",
    re.IGNORECASE,
)


def head(path: Path, lines: int = 20) -> str:
    return "\n".join(path.read_text(encoding="utf-8").splitlines()[:lines])


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    progress_files = sorted(MEMORY.glob("PROGRESS*.md"))
    canonical_progress_refs: set[str] = set()

    if not CANONICAL.exists():
        errors.append("missing memory/CURRENT_WORK_STATUS.md")
    else:
        canonical = CANONICAL.read_text(encoding="utf-8")
        for lifecycle in ("NOW", "DEPLOY", "WAITING", "PARKED", "BACKLOG", "CANCELLED", "DONE"):
            if lifecycle not in canonical:
                errors.append(f"canonical registry misses lifecycle {lifecycle}")
        canonical_progress_refs = set(re.findall(r"PROGRESS-[A-Za-z0-9_.-]+\.md", canonical))
        for progress_ref in sorted(canonical_progress_refs):
            if not (MEMORY / progress_ref).is_file():
                errors.append(f"canonical registry references missing progress file: {progress_ref}")

        # Release progress is cumulative: once a newer deployed upload set exists, the
        # canonical registry must route to it and must not keep an older set in the
        # NOW/DEPLOY table.  Lifecycle/link checks alone missed this drift on 2026-11-02:
        # CURRENT_WORK_STATUS still led with sets 4/5 after sets 8/9 were deployed.
        deployed_sets: list[tuple[int, str]] = []
        for path in MEMORY.glob("PROGRESS-sak-upload-set-*.md"):
            match = re.search(r"set-(\d+)\.md$", path.name)
            if not match:
                continue
            checkpoint = "\n".join(path.read_text(encoding="utf-8").splitlines()[:40])
            if re.search(r"DEPLOYED|อัป(?:ขึ้น server )?แล้ว|ชุด \d+ อัปแล้ว", checkpoint, re.I):
                deployed_sets.append((int(match.group(1)), path.name))
        if deployed_sets:
            latest_set, latest_ref = max(deployed_sets)
            if latest_ref not in canonical_progress_refs:
                errors.append(f"canonical registry misses latest deployed upload set: {latest_ref}")
            current_table = canonical.split("## NOW / DEPLOY", 1)[-1].split("### ลำดับแผน", 1)[0]
            stale_sets = sorted(
                {
                    int(value)
                    for value in re.findall(r"ชุด\s+(\d+)", current_table)
                    if int(value) < latest_set
                }
            )
            if stale_sets:
                errors.append(
                    "NOW/DEPLOY table routes to upload sets superseded by "
                    f"set {latest_set}: {stale_sets}"
                )

    monthly_head = head(MONTHLY) if MONTHLY.exists() else ""
    if "HISTORICAL PLAN" not in monthly_head or "CURRENT_WORK_STATUS.md" not in monthly_head:
        errors.append("October plan is not clearly historical or lacks canonical routing")

    terminal_count = 0
    lifecycle_count = 0
    for path in progress_files:
        header = head(path)
        if TERMINAL.search(header) or "ARCHIVE" in path.name.upper():
            terminal_count += 1
        if re.search(
            r"NOW|DEPLOY(?:ED)?|WAITING|PARKED|BACKLOG|CANCELLED|DONE|COMPLETE|"
            r"LOCAL-VERIFIED|UPLOADED|COMMITTED|เสร็จ|ยกเลิก|ปิด(?:งาน)?แล้ว",
            header,
            re.I,
        ):
            lifecycle_count += 1
        else:
            warnings.append(f"legacy file has no normalized lifecycle in header: {path.name}")

    print(f"progress_files={len(progress_files)}")
    print(f"canonical_progress_refs={len(canonical_progress_refs)}")
    print(f"terminal_or_archive={terminal_count}")
    print(f"lifecycle_header={lifecycle_count}")
    print(f"legacy_header_warnings={len(warnings)}")
    for item in warnings:
        print(f"WARN: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
