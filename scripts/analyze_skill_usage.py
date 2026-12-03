#!/usr/bin/env python3
"""
analyze_skill_usage.py — เทียบ "การใช้งานจริง" (จาก SKILL_ACCESS_LOG.tsv ที่ hook เขียนทุกครั้งที่ Read
ไฟล์ skill) กับ "โครงสร้างนิ่ง" (in-degree จาก brain_3d/public/graph-data.json ที่มาจากลิงก์ในเนื้อหาไฟล์)

เป้าหมาย: หาไฟล์ที่ 2 ค่านี้ไม่ตรงกัน เพราะนั่นคือจุดที่ระบบ routing (main_skill.md/work_flow_skill.md)
น่าจะยังไม่ตรงกับพฤติกรรมการทำงานจริง:

- **ใช้จริงบ่อย แต่ไม่มีใครลิงก์มาหา (in-degree ต่ำ)** → ไฟล์นี้สำคัญกว่าที่โครงสร้างบอกไว้ ควรถูกลิงก์/พูดถึง
  ใน main_skill.md หรือ work_flow_skill.md ให้ชัดกว่านี้
- **ลิงก์มาหาเยอะ (in-degree สูง) แต่แทบไม่เคยถูกเปิดจริง** → กฎ/หลักการนั้นอาจไม่ค่อยได้ใช้จริง หรือ routing
  พาไปทางอื่นที่ไม่ผ่านไฟล์นี้ทั้งที่เอกสารบอกว่าควรผ่าน
- **ไม่เคยถูกเปิดเลยและไม่มีใครลิงก์มาหา** → อาจเป็นไฟล์ที่ไม่มีใครใช้จริง ควรพิจารณารวม/ลบ (ตรวจกฎ archive
  ก่อนเสมอ ดู skill_maintenance_skill.md ข้อ 9)

**นี่คือขั้น "สังเกต" (observe) เท่านั้น** — สคริปต์นี้ไม่แก้ routing ให้อัตโนมัติ แค่รายงานให้คนตัดสินใจ
(ตรงกับ engineering_exploration_skill.md: อย่าฟันธงจากข้อมูลน้อยเกินไป ให้เก็บสะสมก่อนค่อยตัดสินใจ)

Usage:
    python3 analyze_skill_usage.py                  # รายงานเต็ม
    python3 analyze_skill_usage.py --min-days 14     # เตือนถ้าเก็บข้อมูลมาไม่ถึง N วัน (ค่าเริ่มต้น 14)
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = ROOT / "memory" / "SKILL_ACCESS_LOG.tsv"
GRAPH_FILE = ROOT / "brain_3d" / "public" / "graph-data.json"


def load_access_log() -> list[tuple[datetime, str]]:
    if not LOG_FILE.exists():
        return []
    entries = []
    for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or "\t" not in line:
            continue
        ts_str, path = line.split("\t", 1)
        try:
            ts = datetime.strptime(ts_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        entries.append((ts, path))
    return entries


def load_structural_graph() -> dict[str, int]:
    """คืน {path: in_degree} จาก graph-data.json — ถ้ายังไม่เคย generate ให้คืนว่างพร้อมเตือน"""
    if not GRAPH_FILE.exists():
        return {}
    data = json.loads(GRAPH_FILE.read_text(encoding="utf-8"))
    return {n["id"]: n.get("inDegree", 0) for n in data.get("nodes", [])}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-days", type=int, default=14)
    args = parser.parse_args()

    entries = load_access_log()
    structural = load_structural_graph()

    print("=" * 70)
    print("รายงานการใช้งานจริง vs โครงสร้างนิ่ง — skill/day_dev")
    print("=" * 70)

    if not entries:
        print("\nยังไม่มีข้อมูลการใช้งานเลย (SKILL_ACCESS_LOG.tsv ว่าง/ไม่มี)")
        print("hook จะเริ่มบันทึกอัตโนมัติทุกครั้งที่ Claude เปิดไฟล์ skill ในงานจริงต่อจากนี้")
        print("รันสคริปต์นี้ซ้ำอีกทีหลังใช้งานไปสักพัก (แนะนำอย่างน้อย 2 สัปดาห์) เพื่อให้ผลมีความหมาย")
        return

    first_seen = min(ts for ts, _ in entries)
    last_seen = max(ts for ts, _ in entries)
    span_days = (last_seen - first_seen).total_seconds() / 86400
    print(f"\nช่วงข้อมูล: {first_seen.date()} ถึง {last_seen.date()} ({span_days:.1f} วัน, {len(entries)} ครั้ง)")

    if span_days < args.min_days:
        print(
            f"\n⚠️  เก็บข้อมูลมาแค่ {span_days:.1f} วัน (แนะนำอย่างน้อย {args.min_days} วัน) "
            "ผลด้านล่างยังไม่น่าเชื่อถือพอจะตัดสินใจปรับ routing จริง — ดูไว้เฉยๆ ก่อน"
        )

    real_usage = Counter(path for _, path in entries)
    all_files = set(real_usage) | set(structural)

    rows = []
    for path in all_files:
        rows.append((path, real_usage.get(path, 0), structural.get(path, 0)))

    print("\n--- ใช้จริงบ่อย แต่ in-degree ต่ำ (โครงสร้างอาจตามไม่ทันของจริง) ---")
    underlinked = sorted(
        [r for r in rows if r[1] >= 3 and r[2] <= 2], key=lambda r: -r[1]
    )
    if underlinked:
        for path, real, deg in underlinked[:15]:
            print(f"  {path:<45} เปิดจริง {real:>3} ครั้ง · in-degree {deg}")
    else:
        print("  (ยังไม่เจอ — ปกติถ้าข้อมูลยังน้อย)")

    print("\n--- in-degree สูง แต่แทบไม่เคยถูกเปิดจริง (กฎอาจไม่ค่อยได้ใช้ หรือ routing พาไปทางอื่น) ---")
    overlinked = sorted(
        [r for r in rows if r[2] >= 8 and r[1] <= 1], key=lambda r: -r[2]
    )
    if overlinked:
        for path, real, deg in overlinked[:15]:
            print(f"  {path:<45} in-degree {deg:>3} · เปิดจริงแค่ {real} ครั้ง")
    else:
        print("  (ยังไม่เจอ)")

    print("\n--- ไม่เคยถูกเปิดเลย และไม่มีใครลิงก์มาหา (ผู้สมัครพิจารณารวม/ลบ — ตรวจ reference ก่อนเสมอ) ---")
    orphaned = sorted([r for r in rows if r[1] == 0 and r[2] == 0], key=lambda r: r[0])
    if orphaned:
        for path, _, _ in orphaned[:15]:
            print(f"  {path}")
    else:
        print("  (ไม่มี)")

    print("\n--- เปิดจริงบ่อยที่สุด 10 อันดับ ---")
    for path, count in real_usage.most_common(10):
        print(f"  {path:<45} {count} ครั้ง")

    print()


if __name__ == "__main__":
    main()
