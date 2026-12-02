# Brain Compaction Skill — ทำให้สมองกระชับโดยไม่ทำลายหลักฐาน

มาจาก [`skill_maintenance_skill.md`](./skill_maintenance_skill.md) ใช้เมื่อ corpus โต, routing ขัดกัน, มี stale/duplicate
หรือผู้ใช้สั่ง “เคลียร์สมอง” ไม่รันลบ/รวมอัตโนมัติ

## Read-only audit ก่อน

รัน `python3 -B scripts/audit_brain_compaction.py` เพื่อตรวจ REGISTERED/PENDING, terminal progress ที่ยัง active,
orphan routes, `.DS_Store`, ไฟล์ entrypoint เกินงบ และ recommendation ที่ไม่มี next action

## Compaction decision

- กฎซ้ำ → เลือก owner source เดียว ที่อื่นลิงก์
- stale active claim → verify แล้วแก้/supersede; ห้ามเดา
- incident detail → archive/reference; entrypoint เก็บ invariant
- terminal progress → คงหลักฐานแต่ถอนจาก active discovery
- rejected/retired → ถอน alias หลัก ไม่จำเป็นต้องลบ
- log ใหญ่ → คง append-only แต่ห้าม route โหลดอัตโนมัติ
- ก่อนลบทุกไฟล์ตรวจ reference + Git recovery; prefer archive/Trash

ปิดด้วย validator, corpus, links, secret scan, ledger coverage และ diff check พร้อมรายงาน denominator ก่อน/หลัง
