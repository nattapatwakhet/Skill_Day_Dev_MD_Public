# Impact Analysis Skill — คิดผลลัพธ์ ผลกระทบ และเงื่อนไขที่คำสั่งยังไม่ได้พูด

มาจาก [`work_flow_skill.md`](./work_flow_skill.md) ใช้กับงานเปลี่ยนแปลงที่มีหลายทางเลือก กระทบหลายชั้น
หรือมีเงื่อนไขต่อเนื่องที่ถ้าพลาดแล้วผลลัพธ์จะไม่ครบ แม้ผู้ใช้ไม่ได้ระบุทุกข้อเอง

> เป้าหมายคือช่วยเติม “สิ่งจำเป็นต่อผลลัพธ์ที่ผู้ใช้ต้องการ” ไม่ใช่ขยาย scope ตามใจ agent

## เมื่อไหร่ต้องใช้

- เพิ่ม/แก้ feature, workflow, schema, permission, integration, deploy/config หรือพฤติกรรมผู้ใช้
- คำสั่งสั้นแต่ผลจริงแตะมากกว่า 1 layer หรือมีเงื่อนไขก่อน/หลัง
- มีหลายวิธีที่ให้ผลต่างกันด้านความเร็ว คุณภาพ ความเสี่ยง ค่าใช้จ่าย หรือการดูแลระยะยาว
- ผู้ใช้ถามว่า “ทำแบบนี้จะเป็นอย่างไร”, “ควรทำไหม”, “มีอะไรขาด”, “มีอะไรแนะนำเพิ่ม”

งานตอบสั้น งานแก้คำ งาน reversible จุดเดียวที่ผลกระทบชัด ไม่ต้องสร้างพิธีเต็มรูปแบบ

## Outcome Contract — ต้องเข้าใจให้ครบก่อนเสนอ/ทำ

| ช่อง | คำถามที่ต้องตอบ |
|---|---|
| เป้าหมายจริง | ผู้ใช้ต้องการให้ใครทำอะไรได้ดีขึ้น และนิยามว่าเสร็จคืออะไร |
| สถานะปัจจุบัน | source/runtime/data ตอนนี้ทำงานอย่างไร มีข้อจำกัดหรือของค้างอะไร |
| ผลลัพธ์ที่เสนอ | หลังทำแล้วพฤติกรรม/ข้อมูล/UI/API/งานปฏิบัติการเปลี่ยนอย่างไร |
| เงื่อนไขจำเป็น | validation, permission, state transition, dependency, migration, config หรือข้อมูลใดต้องมี |
| ผลกระทบตามชั้น | UI, API, DB, service, security/privacy, notification, test, deploy, docs/memory |
| ผลดี | คุณค่าที่ได้จริงและหลักฐานว่าจะดีขึ้นตรงไหน |
| ต้นทุน/ผลเสีย | complexity, maintenance, latency, storage, compatibility, vendor/cost และ learning curve |
| ความล้มเหลว/ขอบ | empty, duplicate, retry, concurrency, partial failure, rollback, stale/offline และ boundary cases |
| ไม่ครอบคลุม | สิ่งที่ยังไม่แก้หรือ intentionally out of scope เพื่อไม่ให้ผู้ใช้เข้าใจว่าได้ทั้งหมด |
| วิธีพิสูจน์ | test, observable state, metric, screenshot, query, build หรือ acceptance criteria |

## Hidden-condition pass — เติมสิ่งที่ผู้ใช้ไม่ได้สั่งแต่จำเป็น

จำแนกทุกสิ่งที่ค้นพบเป็น 4 ระดับ:

1. **จำเป็น (required for correctness):** ถ้าไม่ทำ ผลลัพธ์หลักผิด ไม่ปลอดภัย หรือใช้งานจริงไม่ได้
2. **แนะนำ (recommended):** ระบบยังทำงานได้ แต่มีหนี้ ความเสี่ยง หรือประสบการณ์ไม่สมบูรณ์
3. **ทางเลือก (optional):** เพิ่มคุณค่าแต่ไม่จำเป็นต่อเป้าหมายรอบนี้
4. **นอกขอบเขต (out of scope):** เป็นอีกงานหนึ่งหรือมีผลภายนอก/ธุรกิจที่ต้องขอการตัดสินใจใหม่

สิ่งระดับ 1 ที่อยู่ในผลลัพธ์ที่ผู้ใช้ขอให้เสนอพร้อมเหตุผลและรวมในแผนได้ หากไม่เพิ่ม external/destructive
authority อย่างมีนัยสำคัญ ส่วนระดับ 2–4 ต้องแยกบอก ห้ามซ่อนไว้ใน implementation

### Proactive Foresight Gate

ก่อนปิด impact pass ให้เลือกตรวจมุมที่เกี่ยวจาก
[`adaptive_innovation_skill.md`](./adaptive_innovation_skill.md): ผู้ใช้/UX, data/state, failure/retry/concurrency,
security/privacy, integration/operation, maintainability/cost และ business/policy โดย state-changing flow ต้องพิจารณา
normal, empty, invalid, duplicate, retry, concurrent, partial failure, stale/offline, migration/rollback และ misuse
ตามความเสี่ยง ห้ามรอให้ผู้ใช้แจกแจง edge case เองทั้งหมด

ผลที่พบต้องจัด required/recommended/optional/out-of-scope และใช้ Proactive Action Boundary เพื่อแยกว่า Friday
แก้ใน scope ได้เลย, ต้องแจ้ง, หรือจำเป็นต้องหยุดขอการตัดสินใจ

schema/security/permission/integration/ยอดหรือคะแนน/concurrency/deploy/rollback ต้องผ่าน
[`counterexample_skill.md`](./counterexample_skill.md) ก่อนสรุปแผนหรือ completion claim

## เปรียบเทียบทางเลือก

เมื่อมีมากกว่า 1 วิธี ให้เปรียบเทียบเฉพาะแกนที่เปลี่ยนการตัดสินใจ:

| ทางเลือก | ผลลัพธ์ | ข้อดี | ข้อแลกเปลี่ยน/ความเสี่ยง | เงื่อนไข | เหมาะเมื่อ |
|---|---|---|---|---|---|

จากนั้นแนะนำ 1 ทางพร้อมเหตุผลอิง source ปัจจุบัน ไม่ยกทุกทางเลือกจนผู้ใช้ต้องตัดสินใจแทน agent
ถ้าทางเลือกเป็นการตัดสินใจธุรกิจ/นโยบายที่หลักฐานไม่พอ ให้ถามเฉพาะจุดนั้น

## ระหว่างทำ — Consequence tracing

- แก้ requirement หนึ่งข้อแล้ว trace ผู้สร้างข้อมูล → ผู้เก็บ → ผู้ใช้ → ผู้แสดงผล → audit/deploy
- ทุก state transition ต้องพิจารณา success, failure, retry, duplicate และ rollback/compensation
- ถ้าพบเงื่อนไขใหม่ที่เปลี่ยนผลลัพธ์สำคัญ ให้หยุดและอธิบาย ไม่ฝืนแผนเดิม
- อย่าแก้ไฟล์เพิ่มเพียงเพราะ “เกี่ยวข้อง”; แก้เมื่อจำเป็นต่อ Outcome Contract หรือได้รับอนุมัติ

## รูปแบบส่งมอบ

ก่อนทำหรือเมื่อขอคำปรึกษา ให้สรุปอย่างน้อย:

- เข้าใจเป้าหมายว่าอะไร
- ทำแบบที่เสนอแล้วจะเกิดผลลัพธ์อะไร
- สิ่งจำเป็นที่คำสั่งยังไม่ได้ระบุ
- ผลกระทบ/ข้อดี/ข้อแลกเปลี่ยนที่สำคัญ
- สิ่งที่ยังไม่ครอบคลุม
- วิธีตรวจว่าทำสำเร็จ

หลังทำ ให้เทียบ “คาดไว้ vs เกิดจริง”, ระบุ side effect/config/deploy ที่ยังเหลือ และบันทึกเงื่อนไข reusable
กลับเข้า skill/project knowledge ตาม [`auto_memory_skill.md`](./auto_memory_skill.md)

