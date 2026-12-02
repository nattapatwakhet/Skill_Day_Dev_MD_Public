# Skill Usage Learning

ใช้ตรวจว่า routing ที่เอกสารประกาศสอดคล้องกับการเปิดใช้ skill จริงหรือไม่ โดยไม่เก็บ transcript หรือข้อมูลส่วนตัว

## Evidence layers

- structural: link/in-degree จาก index และ workflow
- behavioral: anonymized count ว่า capability ใดถูกเปิดในงานจริง แยก runtime/source/time window
- outcome: งานสำเร็จหรือไม่และ feedback class; การเปิดบ่อยไม่เท่ากับช่วยสำเร็จ

## Analysis

1. capability ใช้บ่อยแต่ link ต่ำ → ตรวจว่าควรเพิ่ม route หรือเป็น spike ชั่วคราว
2. link สูงแต่ไม่ถูกใช้ → ตรวจ stale route, missing trigger หรือโดเมนที่ยังไม่มีตัวอย่าง
3. ไม่ถูกใช้และไม่มี link → candidate สำหรับ merge/archive แต่ต้องค้น reference/provenance ก่อน
4. เปรียบเทียบหลายงาน/หลายช่วงเวลา ลด bias จาก session ล่าสุดและ runtime ที่เก็บ telemetry ไม่เท่ากัน

## Privacy

เก็บเพียง timestamp bucket, relative skill ID, runtime class และ aggregate count ห้ามเก็บ prompt, transcript, local path,
project/customer name, identity, credential หรือ file content ลง public dataset การปรับ routingต้องมีหลักฐานและบันทึกเหตุผล
ไม่ให้สคริปต์แก้ routing อัตโนมัติจาก count เพียงอย่างเดียว
