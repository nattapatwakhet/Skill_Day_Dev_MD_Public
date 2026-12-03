#!/usr/bin/env python3
"""Read-only heuristic contradiction candidates; human/agent review is required.

Default scope is active decision/routing memory. Append-only logs, deploy manifests,
progress chronology, archives, and inventories are excluded because different values
across time are expected there and previously produced hundreds of low-value hits.
"""

import argparse
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MEMORY = ROOT / "memory"
CLAIM_RE = re.compile(r"^(?:[-*]\s+|\|\s*)?(?P<subject>[A-Za-z0-9_./ก-๙ -]{3,80}?)(?:\s*[:=→]|\s+คือ\s+)(?P<value>.+)$")
ACTIVE_MEMORY_NAMES = {
    "BRAIN_INDEX.md", "CURRENT_WORK_STATUS.md", "DECISION_MEMORY.md", "FEEDBACK_MEMORY.md",
    "FRESHNESS_POLICY.md", "KNOWLEDGE_MAP.md", "MEMORY_INBOX.md", "MEMORY_SCHEMA.md",
    "RECOMMENDATION_MEMORY.md", "RETRIEVAL_INDEX.md", "USER_MEMORY.md",
}
STOP_SUBJECTS = {
    "applies_to", "confidence", "last_confirmed_at", "last_verified_at", "next_action",
    "observed_at", "outcome", "owner", "review_after", "sensitivity", "source", "source_ref",
    "statement", "status", "supersedes", "verify_before_use", "volatility",
    "กฎ", "ผล", "ทำ", "แล้ว", "เพิ่ม", "แก้", "ไฟล์", "สถานะ", "หมายเหตุ",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--include-operational-history",
        action="store_true",
        help="Also scan PROGRESS/WORK_LOG/CHANGES/inventories; expect chronology noise",
    )
    args = parser.parse_args()
    claims: dict[str, list[tuple[str, int, str]]] = {}
    memory_paths = list(MEMORY.glob("*.md")) if args.include_operational_history else [
        MEMORY / name for name in sorted(ACTIVE_MEMORY_NAMES) if (MEMORY / name).is_file()
    ]
    for path in sorted(memory_paths + list(ROOT.glob("*_skill.md"))):
        if "ARCHIVE" in path.name or "LEGACY" in path.name:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            match = CLAIM_RE.match(line.strip())
            if not match:
                continue
            subject = re.sub(r"\s+", " ", match.group("subject").strip().lower())
            if subject in STOP_SUBJECTS or subject.startswith("const ") or len(subject) < 4:
                continue
            claims.setdefault(subject, []).append((str(path.relative_to(ROOT)), number, match.group("value").strip()))
    candidates = 0
    for subject, rows in sorted(claims.items()):
        values = {value for _, _, value in rows}
        if len(rows) > 1 and len(values) > 1:
            candidates += 1
            print(f"CANDIDATE {subject}")
            for path, line, value in rows[:8]:
                print(f"  {path}:{line}: {value[:180]}")
    scope = "active" if not args.include_operational_history else "active+operational-history"
    print(f"RESULT candidates={candidates} scope={scope} (heuristic; not automatic conflicts)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
