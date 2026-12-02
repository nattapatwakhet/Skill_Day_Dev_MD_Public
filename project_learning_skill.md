# Project Learning Skill

ใช้เมื่อเริ่มงานใน repository จริง ต้องเข้าใจ architecture/contract หรือเก็บความรู้ที่ช่วยให้รอบถัดไปไม่เริ่มใหม่

## Load before work

1. resolve project จาก path/remote/manifest โดยไม่คัด path ส่วนตัวลง public artifact
2. เปิด knowledge pack และ active progress ที่ตรงงาน ถ้ามี
3. ตรวจ freshness: branch/HEAD, working tree, config/schema/entrypoint ที่เกี่ยว
4. ใช้ pack เป็น retrieval shortcut แต่เปิด source สดของ execution path ก่อนแก้เสมอ
5. เปิด skill ภาษา/framework และ test/deploy contract ที่เกี่ยวเท่านั้น

## Bootstrap pack

เก็บเฉพาะสิ่งที่เปลี่ยนการตัดสินใจ:

- identity/ownership/stack โดยใช้ placeholder หรือ path สัมพัทธ์
- entrypoints/layers/data flow และ source of truth
- API/schema/auth/permission/external-service contracts
- run/test/build/deploy/rollback ที่ตรวจจริง พร้อม evidence ceiling
- risks/gotchas, freshness checkpoint และ verify-before-use

ห้ามเก็บ source dump, full file list, secret, token, real fixture, personal path หรือ production value

## Full-workspace audit

ถ้าผู้ใช้สั่งอ่านทุกไฟล์ ให้ประกาศ denominator แยก authored, dependency, generated, archive และ binary; อ่านตามชนิดไฟล์,
เก็บ hash/provenance, ตรวจ drift ระหว่าง audit และรายงาน static/lint/build/runtime/device/deploy/production แยกกัน
snapshot ไม่ทำให้ source หยุดเปลี่ยน งานจริงยังต้อง targeted verify

## Retention and conflict

- source สดใหม่กว่าชนะ pack; mark superseded แทนการเก็บความจริง active สองชุด
- promote ข้ามโปรเจกต์เฉพาะ invariant ที่มีหลักฐาน mismatch/test; business rule/path/schema อยู่ใน private project pack
- learned หมายถึงรู้ execution path, commands/evidence, source of truth, risks และ freshness—not แค่มีชื่อ repo ใน index
