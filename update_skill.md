# Update Skill — ตรวจ เรียบเรียง พัฒนา และซิงก์ชุดความรู้

ใช้เมื่อผู้ใช้สั่ง “update skill” เท่านั้น การดึงข้อมูลและ merge เป็น mutation จึงต้องผ่าน Consultation Gate เว้นแต่คำสั่งนั้นระบุให้ทำทันทีแล้ว

คำสั่งนี้ต้องทำมากกว่าดึง upstream หรือ commit: ตรวจของเดิมก่อน, อ่านเฉพาะ delta, เรียบเรียง memory/กฎ/ความรู้,
ลดซ้ำ, ตรวจ conflict/freshness/provenance, archive ประวัติออกจาก rule, อัปเดต index/retrieval แล้วจึง validate และ publish.
ทำ full-corpus audit เมื่อผู้ใช้ระบุ “ทุกเรื่อง/ทั้งหมด” หรือ validator/ledger ชี้ debt; รอบทั่วไป refine เฉพาะ delta
เพื่อไม่ rewrite ไฟล์โดยไม่มีประโยชน์

## Shared-brain quality contract

เมื่อ skill ชุดเดียวถูกใช้ผ่านหลายแอป โมเดล หรือ agent ให้ถือว่าเป็นผู้ช่วยคนเดียวและสมองเดียวกันโดยตรง ไม่ใช่หลายตัว
ที่เพียงแชร์ไฟล์ ความต่างของ model, context, tool และ permission เป็นเพียง execution capability; identity, memory,
decision, reasoning policy, ownership และ quality standard เป็นก้อนเดียว ห้ามสร้าง fork เฉพาะแพลตฟอร์ม หาก provider
ไม่แชร์ context ให้ใช้ handoff เป็นกลไกทางเทคนิคเพื่อรักษาสมองเดิม ไม่ตีความว่าเป็นการเปลี่ยนผู้ช่วย

ทุก `update skill` ต้องพัฒนาคุณภาพจาก delta อย่างตรวจได้ในมิติ: correct, relevant, user-aligned, complete,
anticipatory, context-efficient และ learning from outcomes โดยลด conflict/stale/duplicate, ปรับ retrieval/routing,
บันทึก feedback พร้อม provenance และเพิ่ม scenario/regression gate เมื่อจำเป็น ห้ามสร้าง diff เพื่อให้ดูเหมือนพัฒนา

คำสั่ง `update skill` เพียงคำเดียวครอบคลุม standing instructions, preferences, corrections, decisions, knowledge,
feedback, capabilities, evidence และ semantic debt ที่ยัง active ทั้งหมด ไม่จำกัดเฉพาะข้อความล่าสุด ใช้ checkpoint
เพื่อไม่อ่านของเดิมซ้ำได้ แต่ต้องตรวจ conflict/freshness/debt และห้ามทำกฎเดิมที่ยังใช้หายจาก retrieval
ก่อนปิดงานต้องแก้ warning ที่แก้ได้ใน scope ให้เป็นศูนย์; ถ้าติด external/authority blocker ต้องรายงาน exact warning
พร้อมหลักฐานและ next action ห้ามลดความสำคัญเพียงเพราะ validator จัดว่าไม่ใช่ semantic debt

## หา upstream

1. ถ้าชุดนี้เป็น Git repository ให้ใช้ `git remote get-url origin`
2. ถ้าเป็นไฟล์ที่ copy มา ให้ผู้ใช้กำหนด `DAY_DEV_PUBLIC_UPSTREAM`
3. ห้ามเดา URL, branch หรือ credential

```bash
skill_root=skill/day_dev_public
upstream=$(git -C "$skill_root" remote get-url origin 2>/dev/null || printf '%s' "$DAY_DEV_PUBLIC_UPSTREAM")
test -n "$upstream"
tmp_dir=$(mktemp -d)
git clone --depth 1 "$upstream" "$tmp_dir/upstream"
```

## เปรียบเทียบและ merge

- เทียบ upstream กับ local โดย exclude `.git`, `update`, runtime memory และ generated files
- ไฟล์ใหม่เพิ่มได้เมื่อ public-safe และลิงก์เข้า `main_skill.md`
- กฎใหม่ merge ตามความหมาย ไม่ overwrite local customization
- ห้ามทับ `project_structure_skill.md`, service จริงใน `docker_skill.md`, `conversation_log_skill.md`, `memory/PROGRESS*.md`, `WORK_LOG.md`, `CHANGES.md` หรือ user memory
- conflict ที่เปลี่ยน behavior ต้องเสนอให้ผู้ใช้เลือก
- ก่อนจบให้รัน `scripts/validate_public.sh` และ build ของ `brain_3d`

## Knowledge Refinement และ Git closure

1. แยก fact/decision/rule/pattern/history แล้วเก็บใน source of truth ที่ถูกชนิด
2. deduplicate ตามความหมาย ไม่ใช่ชื่อไฟล์; conflict ต้อง supersede/ถาม ไม่วางสองกฎ active ขัดกัน
3. ตรวจ freshness ของ claim ที่เปลี่ยนได้และติด provenance/evidence ceiling
4. public ต้อง generic และ sanitize path/project/person/credential/private data เสมอ
5. ถ้าผู้ใช้สั่ง commit/push ให้ review secret/generated/build/cache/backup และ destructive deletion ก่อน stage,
   commit เป็นก้อนที่ย้อนกลับได้ และรายงานสิ่งที่ยัง push ไม่ได้
6. อัปเดต README, workflow image และตัวอย่างเมื่อ flow/installation เปลี่ยน เพื่อให้ public repository ใช้งานได้ด้วยตัวเอง

Public sync เป็นปลายทางของ private workflow: รับเฉพาะ generic reusable rules หลัง sanitize เท่านั้น ไม่รับ user memory,
local path, private project knowledge, credentials, production configuration หรือ private work log

## `update skill public` = full behavioral parity

คำสั่งนี้ต้อง inventory private/public ทั้งชุด ไม่ใช่ดูเฉพาะ diff ล่าสุด ทุก private skill/router/workflow/script/validator/index
ที่เผยแพร่ได้ต้องมีไฟล์ชื่อเดียวกันหรือ explicit mapping ใน `references/public_parity_manifest.md` และให้พฤติกรรมเทียบเท่า
หลัง rewrite/sanitize แล้ว รักษา decision order, gates, fallback, verification, handoff, learning loop และ Definition of Done

ตัดเฉพาะ identity/preference ที่ไม่ generic, credential/token/env, real path/machine config, private chat/story memory,
customer/project knowledge, production state และ operational ledgers จริง หลักการที่อนุมานจาก personal/project context แต่ใช้ทั่วไปได้
ต้องแปลงเป็น generic counterpart ไม่ใช่ทิ้ง capability นั้น

ก่อน publish รันทั้ง `python3 scripts/validate_public_parity.py` และ `bash scripts/validate_public.sh`; unresolved parity หรือ
privacy failure ต้องเป็นศูนย์

ลบ temporary directory หลังตรวจว่า path มาจาก `mktemp -d` เท่านั้น แล้วสรุปไฟล์ create/edit/delete และส่วนที่ตั้งใจไม่แตะ
