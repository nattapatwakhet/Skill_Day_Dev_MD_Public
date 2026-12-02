# Meeting Report Skill

ใช้สร้างหรือแก้รายงานประชุมจาก agenda, transcript, notes และเอกสารอ้างอิงที่ได้รับอนุญาต

## Workflow

1. inventory ไฟล์ทั้งหมดและระบุ authoritative agenda/version
2. extract ข้อความ/ตารางโดยรักษาลำดับวาระ ผู้พูด มติ ผู้รับผิดชอบ และกำหนดเวลา
3. แยก “ข้อเท็จจริงที่ประชุม”, “มติ”, “งานมอบหมาย”, “ข้อเสนอร่าง” และ “ข้อมูลที่ยังว่าง”
4. ใช้ template เดิมเป็นหลัก; แก้เฉพาะ section ที่อยู่ใน scope และคงเลขหัวข้อ/format/table structure
5. placeholder ที่ไม่มีหลักฐานต้องเว้นหรือทำเครื่องหมายรอยืนยัน ห้ามเติมชื่อ วันที่ หรือผล UAT เอง
6. ตรวจ text invariant, numbering, table count, page breaks แล้ว render/export PDF เพื่อตรวจภาพก่อนส่ง

Public example ต้องใช้ชื่อบุคคล บริษัท โครงการ วันที่ และเอกสารสมมติเท่านั้น
