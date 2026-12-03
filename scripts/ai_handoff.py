#!/usr/bin/env python3
"""Build a compact, revision-aware handoff packet from active PROGRESS files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


SCHEMA_VERSION = 1
DEFAULT_MEMORY = Path(__file__).resolve().parents[1] / "memory"
ARCHIVE_MARKERS = ("ARCHIVE", "COMPLETE", "BEFORE")
COMPLETED_PATTERN = re.compile(r"สถานะ:.*(?:เสร็จ|ทำงานจริงครบ|archive)|✅\s*เสร็จ", re.IGNORECASE)
STATUS_PATTERN = re.compile(r"สถานะ:\s*([^·\n]+)")
SECTION_ALIASES = {
    "goal": ("เป้าหมาย", "goal", "objective"),
    "context": ("บริบท", "ขอบเขต", "context", "scope", "ไฟล์ที่เกี่ยว"),
    "checklist": ("checklist", "แผน", "plan"),
    "done": ("ทำไปถึงไหนแล้ว", "done", "completed", "ทำแล้ว"),
    "next": ("ยังไม่ได้ทำ", "ทำต่อ", "next", "todo", "resume"),
    "recommendations": ("คำแนะนำ", "recommendations"),
    "blockers": ("blocker", "คำถามค้าง", "ติดขัด"),
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_active(path: Path, text: str) -> bool:
    if any(marker in path.name for marker in ARCHIVE_MARKERS):
        return False
    hot_text = "\n".join(text.splitlines()[:12])
    return COMPLETED_PATTERN.search(hot_text) is None


def section_key(heading: str) -> str | None:
    normalized = heading.casefold()
    for key, aliases in SECTION_ALIASES.items():
        if any(alias.casefold() in normalized for alias in aliases):
            return key
    return None


def extract_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {key: [] for key in SECTION_ALIASES}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = section_key(line[3:].strip())
            continue
        if current is not None:
            sections[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in sections.items()}


def compact(value: str, limit: int) -> tuple[str, bool]:
    if len(value) <= limit:
        return value, False
    clipped = value[:limit].rsplit("\n", 1)[0].rstrip()
    if not clipped:
        clipped = value[:limit].rstrip()
    return f"{clipped}\n… [truncated; read source_path]", True


def load_progress(path: Path, section_limit: int) -> dict[str, object]:
    data = path.read_bytes()
    text = data.decode("utf-8")
    lines = text.splitlines()
    title = lines[0].removeprefix("# ").strip() if lines else path.stem
    updated_line = next((line for line in lines[1:12] if "อัปเดตล่าสุด:" in line), "")
    status_match = STATUS_PATTERN.search(updated_line)
    raw_sections = extract_sections(text)
    sections: dict[str, str] = {}
    truncated: list[str] = []
    for key, value in raw_sections.items():
        sections[key], was_truncated = compact(value, section_limit)
        if was_truncated:
            truncated.append(key)
    stat = path.stat()
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "source_path": str(path.resolve()),
        "source_mtime": datetime.fromtimestamp(stat.st_mtime, timezone.utc).astimezone().isoformat(timespec="seconds"),
        "source_sha256": digest(data),
        "title": title,
        "updated_line": updated_line,
        "status": status_match.group(1).strip() if status_match else "unknown",
        "sections": sections,
        "truncated_sections": truncated,
    }


def active_files(memory_dir: Path) -> list[Path]:
    result: list[Path] = []
    for path in sorted(memory_dir.glob("PROGRESS*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise RuntimeError(f"อ่าน {path} ไม่ได้: {error}") from error
        if is_active(path, text):
            result.append(path)
    return result


def choose(files: list[Path], query: str) -> Path:
    needle = query.casefold().strip()
    matches = []
    for path in files:
        first_line = path.read_text(encoding="utf-8").splitlines()[0]
        haystack = f"{path.name}\n{first_line}".casefold()
        if needle in haystack:
            matches.append(path)
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise ValueError(f"ไม่พบ active PROGRESS ที่ตรงกับ: {query}")
    names = "\n- ".join(path.name for path in matches)
    raise ValueError(f"คำค้นตรงหลายงาน กรุณาระบุให้ชัดขึ้น:\n- {names}")


def markdown(packet: dict[str, object]) -> str:
    sections = packet["sections"]
    assert isinstance(sections, dict)
    lines = [
        f"# AI HANDOFF — {packet['title']}",
        "",
        f"- Source: `{packet['source_path']}`",
        f"- Revision: `{packet['source_sha256']}`",
        f"- Source modified: {packet['source_mtime']}",
        f"- Status: {packet['status']}",
        f"- Metadata: {packet['updated_line'] or 'ไม่มี'}",
    ]
    labels = {
        "goal": "Goal",
        "context": "Context",
        "checklist": "Checklist",
        "done": "Done",
        "next": "Next",
        "recommendations": "Recommendations",
        "blockers": "Blockers",
    }
    for key, label in labels.items():
        value = sections.get(key, "")
        if value:
            lines.extend(("", f"## {label}", "", str(value)))
    return "\n".join(lines)


def self_test() -> None:
    sample = """# PROGRESS — Sample

อัปเดตล่าสุด: 2026-10-17 · โดย: Test · สถานะ: กำลังทำ

## เป้าหมาย
ส่งต่องาน

## ทำไปถึงไหนแล้ว (Done)
- สร้าง packet

## ยังไม่ได้ทำ / ทำต่อ (Next)
- ตรวจ revision

## Blocker / คำถามค้าง
- ไม่มี
"""
    sections = extract_sections(sample)
    assert sections["goal"] == "ส่งต่องาน"
    assert "สร้าง packet" in sections["done"]
    assert "ตรวจ revision" in sections["next"]
    assert is_active(Path("PROGRESS-sample.md"), sample)
    assert not is_active(Path("PROGRESS-sample.md"), sample.replace("กำลังทำ", "เสร็จ"))
    assert len(digest(sample.encode("utf-8"))) == 64


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", help="Unique substring from a PROGRESS filename or title")
    parser.add_argument("--memory-dir", type=Path, default=DEFAULT_MEMORY)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--expect-sha", help="Fail when the selected PROGRESS revision has changed")
    parser.add_argument("--section-limit", type=int, default=2400)
    parser.add_argument("--self-test", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.self_test:
        self_test()
        print("PASS ai_handoff self-test")
        return 0

    if args.section_limit < 200:
        parser.error("--section-limit ต้องไม่น้อยกว่า 200")
    try:
        files = active_files(args.memory_dir.resolve())
        if not args.task:
            for path in files:
                packet = load_progress(path, args.section_limit)
                print(f"{path.name}\t{packet['title']}\t{packet['status']}\t{packet['source_sha256']}")
            return 0
        selected = choose(files, args.task)
        packet = load_progress(selected, args.section_limit)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if args.expect_sha and packet["source_sha256"] != args.expect_sha:
        print(
            "STALE: PROGRESS เปลี่ยนหลังจาก revision ที่อ่านไว้ "
            f"(expected {args.expect_sha}, current {packet['source_sha256']})",
            file=sys.stderr,
        )
        return 3

    if args.format == "json":
        print(json.dumps(packet, ensure_ascii=False, indent=2))
    else:
        print(markdown(packet))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
