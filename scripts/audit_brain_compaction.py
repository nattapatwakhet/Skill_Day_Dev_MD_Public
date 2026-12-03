#!/usr/bin/env python3
"""Read-only signals for Day Dev brain compaction. Never deletes or rewrites files."""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "memory" / "SKILL_AUDIT_LEDGER.md"
RECOMMENDATIONS = ROOT / "memory" / "RECOMMENDATION_MEMORY.md"


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    ledger_text = LEDGER.read_text(encoding="utf-8")
    for status in ("REGISTERED", "PENDING", "NEEDS-EVIDENCE"):
        count = len(re.findall(rf"\|\s*{re.escape(status)}\s*\|", ledger_text))
        if count:
            errors.append(f"semantic debt {status}={count}")

    ds_store = [path for path in ROOT.rglob(".DS_Store") if ".git" not in path.parts]
    if ds_store:
        warnings.append(
            f"ignored Finder metadata present={len(ds_store)}; generated OS files are not semantic debt"
        )

    large_entrypoints: list[str] = []
    for path in ROOT.glob("*_skill.md"):
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > 500:
            large_entrypoints.append(f"{path.name}:{lines}")
    if large_entrypoints:
        warnings.append("entrypoint over 500 lines: " + ", ".join(sorted(large_entrypoints)))

    recommendation_text = RECOMMENDATIONS.read_text(encoding="utf-8")
    if "## Active recommendations" not in recommendation_text:
        errors.append("recommendation registry lacks active section")

    print(f"ignored_generated_ds_store={len(ds_store)}")
    print(f"large_entrypoints={len(large_entrypoints)}")
    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    print(f"RESULT errors={len(errors)} warnings={len(warnings)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
