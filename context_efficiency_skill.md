# Context Efficiency Skill — อ่านพอให้แม่น ไม่โหลดสมองทั้งคลังทุกงาน

มาจาก [`execution_routing_skill.md`](./execution_routing_skill.md) วัดคุณภาพ retrieval ไม่ใช่บังคับให้อ่านน้อยที่สุด

Metric: relevant/irrelevant files opened, archive reads, duplicate rule reads, targeted/full reads, source verification,
stale claim prevented และ route depth จากคำขอถึง source of truth บันทึกเฉพาะ aggregate ใน work log

งาน audit ที่ user ขอทุกไฟล์ต้องใช้ denominator ครบ; งานแก้จุดเดียวควรอ่าน pack+execution path+tests ไม่ rescan repo ทั้งก้อน
ห้ามลด context จนพลาด impact และห้ามเพิ่ม context เพื่ออ้างว่ารอบคอบโดยไม่เปลี่ยนการตัดสินใจ
retrieval budget เป็นจุดเริ่ม ไม่ใช่เพดานการคิดหรือสืบสวน: ถ้าหลักฐานชี้ข้าม layer/project/system ให้ขยายอ่านจนแยก
symptom จาก root cause ได้ แล้วคุมเฉพาะ modification scope ตาม authority (ดู [`debug_skill.md`](./debug_skill.md))
วัด effort แยก implementation size กับ investigation size; context ที่ต้องอ่านมากไม่ใช่เหตุให้ขยาย patch และ patch ไม่กี่บรรทัด
ไม่ใช่หลักฐานว่าความเสี่ยงต่ำ ปรับ ceremony/test จาก uncertainty, dependency, blast radius, reversibility และ failure cost

## Retrieval budget ตามชนิดงาน

| งาน | ค่าเริ่มต้นที่เปิด | เปิดเพิ่มเมื่อ |
|---|---|---|
| คำถาม/แก้จุดเดียว context ชัด | คำขอ + source จุดนั้น + skill ปลายทาง | source ขัดกันหรือ impact ข้ามชั้น |
| งาน code โปรเจกต์ | compiled personal profile + project pack + execution path/test | checkpoint stale, contract/auth/schema/deploy เกี่ยว |
| งาน resume/หลายขั้น | active progress ที่ตรงงาน + revision guard | checkpoint ไม่พอหรือ filesystem drift |
| ถาม “ทำอะไรมาบ้าง/ทำถึงไหน/เป็นไง/ทำอะไรต่อ/อยู่ตรงไหน” | current status → progress เจ้าของงาน → work log/project pack ตามคำถาม | checkpoint ไม่ครบ, source drift หรือถามเหตุผล/วิธีเดิม |
| งานอ้างอดีต/สถานะ deploy | decision/work log/changes เฉพาะหัวข้อ | หลักฐานไม่ครบหรือมี conflict |
| audit “ทุกอย่าง” | denominator + baseline + delta + semantic review | พบ gap/outlier ที่ต้อง trace source |

การอ่าน memory/archive ที่ไม่เปลี่ยนแผนหรือ verification ถือเป็น retrieval waste; การไม่เปิดไฟล์ที่จำเป็นจนแก้ผิดถือเป็น
retrieval miss เป้าหมายคือ decision quality ต่อ context ไม่ใช่จำนวนไฟล์น้อยที่สุดหรือมากที่สุด
