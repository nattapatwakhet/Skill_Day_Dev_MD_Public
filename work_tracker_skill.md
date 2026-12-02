# Work Tracker Skill

ใช้สร้าง dashboard แบบ read-only จาก active progress โดยไม่ทำให้ dashboard กลายเป็น source of truth ใหม่

- source คือ progress files/ledger ที่กำหนด; UI แสดงสถานะ, owner, updated time, next action, blocker และ evidence link
- parser ต้องแยก active/completed/archived และไม่ตี `[ ]` ใน historical plan เป็นงานค้างอัตโนมัติ
- read-only default; mutation ต้องกลับไปเขียน source file ผ่าน workflow ที่มี revision guard
- redact secret, token, PII, private path และ project detail ที่ไม่ควรออก UI/public API
- รองรับ empty/error/stale state และแสดง last refresh/coverage ceiling
- ตรวจ parser fixture, route/API, browser layout และ stale-source behavior ก่อนอ้างว่า dashboard ใช้งานได้
