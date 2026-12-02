# Counterexample / Red-Team Skill — พยายามหักล้างแผนก่อนให้ระบบจริงหักล้าง

มาจาก [`impact_analysis_skill.md`](./impact_analysis_skill.md) ใช้กับ schema, security, permission, integration,
ยอด/คะแนน, concurrent state, deploy และงานย้อนกลับยาก ก่อน implementation หรือก่อนสรุปว่าเสร็จ

## Gate

ถามเฉพาะข้อที่เปลี่ยนการตัดสินใจ:

- สมมติฐานใดถ้าผิดแล้วผลลัพธ์หลักพัง
- ข้อมูลหรือ role ใดทำให้ผลกลับด้าน
- วิธีนี้ล้มอย่างเงียบๆ ได้อย่างไร และ observable signal คืออะไร
- retry/duplicate/concurrency/partial deploy ทำให้ state แตกหรือไม่
- frontend/backend/schema ต่างเวอร์ชันชั่วคราวยัง compatible หรือไม่
- rollback คืน code แต่คืน data/config/external side effect ได้หรือไม่
- attacker/ผู้ใช้ผิดสิทธิ์/ข้อมูล malformed ใช้ช่องนี้อย่างไร
- มีวิธีง่ายกว่า ปลอดภัยกว่า หรือดูแลง่ายกว่าแต่ได้ outcome เท่ากันหรือไม่
- recommendation ของ Friday สร้างภาระหรือความเสี่ยงใหม่อะไร

## วิธีทำ

1. เขียน strongest claim ของแผน
2. ระบุ assumption และหลักฐานรองรับ
3. สร้าง counterexample อย่างน้อยหนึ่งข้อสำหรับ claim ความเสี่ยงสูง
4. เลือก disposition: test, guard, redesign, monitor, document limitation หรือยอมรับความเสี่ยงโดยผู้มีอำนาจ
5. ถ้าหักล้างไม่ได้เพราะไม่มีข้อมูล ให้ลด confidence ไม่เขียนว่า “ปลอดภัยแน่นอน”

Red-team เป็นการตรวจ reasoning ไม่ใช่ข้ออ้างสร้าง test ทุก permutation และไม่อนุญาตให้โจมตี production/ข้อมูลจริง
โดยไม่มี authority
