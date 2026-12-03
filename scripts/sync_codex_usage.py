#!/usr/bin/env python3
"""
sync_codex_usage.py — เติมข้อมูล "Codex/GPT เปิดไฟล์ skill ไหนบ้าง" ให้ skill_usage_learning ระบบเดียวกับที่
มีอยู่แล้วสำหรับ Claude Code (memory/SKILL_ACCESS_LOG.tsv ที่มาจาก PostToolUse hook)

Claude Code มี hook (PostToolUse บน Read) ให้ดักได้ตรงๆ แต่ Codex CLI ไม่มีกลไกแบบเดียวกัน — สิ่งที่ Codex CLI
มีคือ session rollout log (JSONL) เก็บทุกคำสั่งที่รันไว้ที่ ~/.codex/sessions/**/*.jsonl (และ
~/.codex/archived_sessions/*.jsonl) รวมถึง field `parsed_cmd` ที่ CLI เองแยกวิเคราะห์คำสั่ง shell ว่าเป็นการ
"read" ไฟล์ไหนไว้ให้แล้ว (เช่น `sed -n '1,220p' skill/day_dev/main_skill.md` → {"type":"read",
"path":"skill/day_dev/main_skill.md"}) — สคริปต์นี้แค่ไล่อ่าน log ที่มีอยู่แล้ว ไม่ต้องตั้ง hook สด

รันแบบ manual เป็นระยะ (ไม่ได้ auto-trigger แบบ hook ของ Claude) — เพราะ Codex ไม่มีกลไก trigger สดให้เกาะ
"""

from __future__ import annotations

import json
from pathlib import Path

# This parser targets the historical rollout schema described above. Missing
# directories/fields are treated as unsupported input, not proof that Codex has
# no current logging or hook capability.
CODEX_HOME = Path.home() / ".codex"
SESSION_DIRS = [CODEX_HOME / "sessions", CODEX_HOME / "archived_sessions"]
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent  # .../code
SKILL_ROOT_PREFIX = "skill/day_dev/"
OUT_FILE = Path(__file__).resolve().parent.parent / "memory" / "SKILL_ACCESS_LOG_CODEX.tsv"


def load_existing_entries() -> set[tuple[str, str]]:
    if not OUT_FILE.exists():
        return set()
    entries = set()
    for line in OUT_FILE.read_text(encoding="utf-8").splitlines():
        if "\t" not in line:
            continue
        ts, path = line.split("\t", 1)
        entries.add((ts, path))
    return entries


def iter_rollout_files():
    for base in SESSION_DIRS:
        if base.exists():
            yield from base.rglob("*.jsonl")


def extract_reads(jsonl_path: Path):
    """คืน (timestamp, relative_path) ทุกครั้งที่ Codex สั่ง read ไฟล์ใต้ skill/day_dev/ ในโปรเจกต์นี้"""
    try:
        lines = jsonl_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return
    for line in lines:
        if "item_completed" not in line or "CommandExecution" not in line or "skill/day_dev" not in line:
            continue  # เช็คแบบ string ก่อน parse JSON เต็ม — ไฟล์นี้อาจใหญ่มาก เร็วกว่าเยอะ
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = record.get("payload", {})
        if payload.get("type") != "item_completed":
            continue
        item = payload.get("item", {})
        if item.get("type") != "CommandExecution":
            continue
        cwd = item.get("cwd", "")
        if not cwd.startswith(f"file://{PROJECT_ROOT}"):
            continue  # คำสั่งนี้รันในโปรเจกต์อื่น ไม่เกี่ยวกับ workspace นี้
        timestamp = record.get("timestamp")
        if not timestamp:
            continue
        for cmd in item.get("parsed_cmd", []) or []:
            if cmd.get("type") != "read":
                continue
            path = cmd.get("path", "")
            if path.startswith(SKILL_ROOT_PREFIX) and path.endswith(".md"):
                relative = path[len("skill/day_dev/"):]
                yield timestamp, relative


def main() -> None:
    existing = load_existing_entries()
    new_entries: list[tuple[str, str]] = []
    files_scanned = 0

    for jsonl_path in iter_rollout_files():
        files_scanned += 1
        for ts, relative_path in extract_reads(jsonl_path):
            if (ts, relative_path) not in existing:
                new_entries.append((ts, relative_path))
                existing.add((ts, relative_path))

    if new_entries:
        new_entries.sort(key=lambda e: e[0])
        with OUT_FILE.open("a", encoding="utf-8") as f:
            for ts, relative_path in new_entries:
                f.write(f"{ts}\t{relative_path}\n")

    print(f"สแกน {files_scanned} session log ไฟล์ — เพิ่มใหม่ {len(new_entries)} รายการ")
    print(f"รวมทั้งหมดตอนนี้: {len(existing)} รายการ ใน {OUT_FILE}")


if __name__ == "__main__":
    main()
