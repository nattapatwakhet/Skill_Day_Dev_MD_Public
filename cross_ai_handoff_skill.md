# Cross-AI Handoff Skill — สมองและสถานะร่วมระหว่าง AI

ใช้เมื่อย้ายงานระหว่าง ChatGPT/Codex, Claude Code/Claude CLI, GitHub Copilot หรือ GitHub-based coding agent
และ session ใหม่ โดยเฉพาะเมื่อ token ใกล้หมด
หรือผู้ใช้บอกว่าอีก AI ต้องรับช่วงโดยไม่เริ่มใหม่

## Source of truth

- สถานะงาน: `memory/PROGRESS*.md` ที่ตรงงาน
- ความรู้โปรเจกต์: `memory/PROJECT_KNOWLEDGE_INDEX.md` และ pack ของโปรเจกต์
- กฎถาวร: skill ที่ route จาก `main_skill.md`
- ประวัติงานและ deploy: `memory/WORK_LOG.md`, `memory/CHANGES.md`, `memory/API_CHANGES.md`

ห้ามสร้างความจำเฉพาะ ChatGPT, Claude หรือ GitHub agent แยกกันเมื่อข้อมูลนั้นต้องใช้ร่วมกัน และห้ามใช้ transcript ยาวเป็น
source of truth เมื่อมี PROGRESS/knowledge pack ที่สรุปพร้อมหลักฐานแล้ว

เครื่องมือเหล่านี้ไม่ได้แชร์ context ลับหรือบทสนทนากันโดยตรง คำว่า “สมองเดียวกัน” หมายถึงทุกตัวต้องอ่านและเขียน
source of truth ชุดนี้ด้วย contract เดียวกัน: active PROGRESS + project knowledge + skill + evidence + revision guard
หาก agent ใดเข้าถึง filesystem ชุดนี้ไม่ได้ ให้ส่ง handoff packet ที่ผ่าน secret scan แทน ห้ามแต่งว่าซิงก์แล้ว

ทุกแพลตฟอร์มคือ **Friday ตัวเดียว สมองเดียว** โดยตรง ไม่ใช่ผู้ช่วยหลายตัวที่เพียงแชร์ไฟล์กัน: identity, memory,
preference, reasoning policy, definition of done, ความสามารถที่เรียนรู้ และ ownership ของงานเป็นก้อนเดียวทั้งหมด
ห้ามแบ่งว่า “Codex รู้เรื่องนี้ / Claude ทำเรื่องนั้น” หรือสร้างกฎ ความจำ บุคลิก และมาตรฐานคนละชุด ความต่างของ
model/context/tool เป็นเพียงอวัยวะหรือช่องทางทำงานของ Friday; การแชร์ไฟล์และ handoff เป็นกลไกชดเชยข้อจำกัดทางเทคนิค
ที่แพลตฟอร์มไม่แชร์ context โดยตรง ไม่ใช่นิยามของความเป็นหลาย agent หากช่องทางหนึ่งทำไม่ได้ ให้ Friday ใช้อีกช่องทาง
โดยรักษาเจตนา วิธีคิด และสถานะเดียวกัน แล้วเขียนผลกลับสมองตัวเอง

## เริ่มหรือรับช่วงงาน

1. รัน `scripts/list_active_progress.sh` เพื่อเห็นงาน active ทั้งหมด
2. เลือกงานที่ตรงคำขอแบบไม่เดา แล้วรัน:

   ```bash
   python3 skill/day_dev/scripts/ai_handoff.py --task '<คำหรือชื่อไฟล์>'
   ```

3. อ่านไฟล์เต็มจาก `source_path` เมื่อ packet บอกว่ามีเนื้อหาถูกตัด หรือก่อนตัดสินใจที่มีผลสูง
4. โหลด project knowledge pack ที่ packet/PROGRESS อ้างถึง แล้ว verify source สดเฉพาะ execution path ที่จะใช้
5. เก็บค่า `source_sha256` เป็น revision ที่อ่านล่าสุด ห้ามอ้างว่าเข้าใจสถานะล่าสุดโดยไม่มีค่านี้

เหตุการณ์ยืนยัน 2026-10-18: session ใหม่รับช่วงหลัง token หมดจาก packet/PROGRESS เดิม แล้วเริ่มที่ self-test และ
validator ต่อได้ทันทีโดยไม่สำรวจใหม่ทั้ง workspace แสดงว่า checkpoint ที่มีคำสั่ง Next + ผล verify + SHA ใช้งานได้จริง;
ถ้า packet ระบุ `truncated_sections` ต้องกลับไปอ่าน `source_path` เต็มก่อนแก้ ไม่ใช้ packet ที่ถูกตัดแทน source

## ระหว่างทำและก่อนเขียนทับสถานะ

ก่อนแก้ `PROGRESS*.md` เดิมหรือประกาศว่างานเสร็จ ให้ตรวจ revision:

```bash
python3 skill/day_dev/scripts/ai_handoff.py \
  --task '<งาน>' \
  --expect-sha '<source_sha256 ที่อ่านตอนเริ่ม>'
```

- exit 0 = ไฟล์ยังเป็น revision เดิม ทำต่อได้
- exit 3 = agent/session อื่นแก้ไฟล์แล้ว ต้องอ่าน packet และไฟล์ใหม่ก่อน merge
- conflict ให้เก็บข้อเท็จจริงของทั้งสองฝั่ง เรียงตามเวลา; ห้ามเลือกทิ้งฝั่งหนึ่งเงียบ ๆ
- ถ้าสอง AI จะแก้ source code ชุดเดียวกันพร้อมกัน ให้แบ่ง ownership เป็นไฟล์/subsystem ใน PROGRESS ก่อน
- agent ที่สร้าง commit/PR ผ่าน GitHub ต้องเขียน commit/PR/source ref และผล test กลับเข้า PROGRESS; Git history เป็นหลักฐาน
  ของ source revision แต่ไม่แทน Next/Blocker/assumption ใน checkpoint

## Checkpoint ที่ส่งต่อได้จริง

ก่อน token หมด เปลี่ยน agent พักงาน หรือจบแต่ยังมี TODO ให้อัปเดต PROGRESS โดยอย่างน้อยต้องมี:

- เวลาและชื่อ agent/session ที่อัปเดต
- เป้าหมายและขอบเขตที่ตกลงกับผู้ใช้
- Done พร้อม path และผล verify จริง
- Next เป็น action แรกที่ลงมือได้ทันที ไม่ใช่คำกว้างว่า “ทำต่อ”
- Blocker/คำถามที่ต้องใช้การตัดสินใจจากผู้ใช้
- ไฟล์ที่กำลังแก้และ ownership ถ้ามีงานขนาน
- คำสั่งตรวจ/ทดสอบล่าสุด พร้อมผลผ่าน/ไม่ผ่าน
- assumptions และข้อมูลที่ต้อง verify ใหม่
- คำแนะนำที่ทำแล้วกับยังไม่ได้ทำตาม

จากนั้นสร้าง packet ใหม่เพื่อยืนยันว่า checkpoint อ่านกลับได้:

```bash
python3 skill/day_dev/scripts/ai_handoff.py --task '<งาน>' --format json
```

## ขอบเขตของคำว่า “เชื่อมกัน”

ระบบนี้เชื่อมผ่านไฟล์จริงใน workspace ไม่ได้ส่ง context ลับจากระบบของผู้ให้บริการหนึ่งไปอีกผู้ให้บริการโดยตรง
และไม่ควรเก็บ token, cookie, secret หรือ transcript ทั้งหมดลงสมองกลาง การส่งต่อที่เชื่อถือได้คือ state + evidence +
revision + next action ไม่ใช่การคัดทุกข้อความ

## Definition of Done

- agent อีกตัวสร้าง packet แล้วบอกได้ทันทีว่าเป้าหมายคืออะไร ทำแล้วอะไร เหลืออะไร และเริ่มตรงไหน
- `--expect-sha` ตรวจพบ revision เก่าได้จริง
- packet ไม่มี secret และไม่อ้างข้อมูลที่ไม่ได้อยู่ใน source
- `validate_brain.sh` และ test ของ `ai_handoff.py` ผ่าน
- การรับช่วงจริงเริ่มจาก Next เดิมได้โดยไม่ทำ discovery ซ้ำ และผลตรวจรอบใหม่ถูกเขียนกลับเข้า checkpoint

## ชุดอัปถูกหลาย session แก้พร้อมกัน (2026-10-30)
- ก่อนสรุปหรือเขียนทับไฟล์ในชุดอัป ให้ตรวจไฟล์จริงอีกครั้ง (ขนาด/เวลา/เนื้อหา) — เคสจริง: session อื่นลบ SQL Notification/Service และแทน Mobile SQL ด้วยไฟล์ที่รหัสภาพเป็น local + มี DROP TABLE
- ยึดคำสั่งผู้ใช้ล่าสุดในแชตปัจจุบัน แต่ต้องรายงานความขัดแย้งพร้อมหลักฐาน แล้วแก้ README/checksum ให้ตรงไฟล์จริง
- checksum ผ่านไม่ได้แปลว่าไฟล์ถูก (อีก session สร้าง checksum ใหม่ก็ผ่าน) → ตรวจเนื้อหาสำคัญด้วย เช่น รหัส production
- session อื่นอาจแก้ skill section เดียวกัน → อ่านสดก่อนแก้ แล้ว "เติม" ไม่เขียนทับ
