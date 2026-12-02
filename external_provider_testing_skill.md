# External Provider Testing Skill

ใช้ทดสอบ Drive, video hosting, email, payment หรือบริการภายนอกโดยไม่ปะปน local, sandbox และ production

## Preflight

- ระบุ environment, owner, data-retention และ cleanup authority
- ตรวจ credential แบบไม่พิมพ์ค่า: แหล่งมีอยู่ อ่านได้ และ client สร้างได้
- ใช้ fixture ชื่อเฉพาะรอบและข้อมูลสังเคราะห์; ห้ามใช้ข้อมูลบุคคลจริงโดยไม่จำเป็น
- read-only probe ก่อน write; production write ต้องมีอำนาจชัดเจน

## Test ladder

1. authentication/permission
2. create หรือ upload fixture
3. read/list/download และตรวจ content/hash/metadata
4. update/share เฉพาะ contract ที่ต้องพิสูจน์
5. cleanup แล้ว readback ว่าไม่มี fixture ค้าง

แยก provider error, business validation, wrong environment, permission/scope และ network failure ให้ชัด Local/sandbox success
ไม่ใช่หลักฐานว่า production config ถูกต้อง และห้ามเก็บ token/credential/fixture จริงใน log หรือ skill
