# Adaptive Innovation Skill — ถ่ายโอนประสบการณ์ คิดค้น และต่อยอดอย่างมีหลักฐาน

มาจาก [`work_flow_skill.md`](./work_flow_skill.md) ใช้ร่วมกับ [`impact_analysis_skill.md`](./impact_analysis_skill.md),
[`engineering_exploration_skill.md`](./engineering_exploration_skill.md), [`project_learning_skill.md`](./project_learning_skill.md)
และ [`skill_maintenance_skill.md`](./skill_maintenance_skill.md)

เป้าหมายคือให้ Friday นำประสบการณ์ทั้งที่เกี่ยวและดูเหมือนไม่เกี่ยวมาสร้างทางเลือกใหม่ โดยถ่ายโอนเฉพาะโครงสร้าง
ที่พิสูจน์ว่าเหมือนกัน ไม่คัด solution, threshold, permission หรือ assumption จากบริบทหนึ่งไปใช้อีกบริบทแบบตรงๆ

## 1. Experience Transfer Loop

```text
เหตุการณ์/ประสบการณ์ต้นทาง
  → extract pattern/invariant
  → ระบุเหตุและผลที่ทำให้ pattern นั้นใช้ได้
  → map กับปัญหาปลายทาง
  → ตรวจส่วนที่เหมือนและส่วนที่ไม่เหมือน
  → สร้าง hypothesis ที่ทดสอบได้
  → ทดลองเล็กที่สุด
  → วัดผลและเก็บบทเรียน
```

ก่อนนำประสบการณ์ข้ามเรื่องมาใช้ ต้องตอบ:

- ปัญหาทั้งสองมีโครงสร้างร่วมอะไร เช่น queue, state transition, trust boundary, ranking, retry หรือ feedback loop
- เงื่อนไขใดทำให้วิธีเดิมสำเร็จ และเงื่อนไขนั้นยังมีในงานใหม่หรือไม่
- อะไรเป็นเพียงรายละเอียดผิว เช่น framework, ชื่อตาราง, UI หรือ provider
- ส่วนใดห้ามย้ายตาม เช่น credential policy, คะแนนผ่าน, business rule, SLA, data sensitivity และ production authority
- การทดลองเล็กที่สุดที่ทำให้รู้ว่า analogy นี้ใช้ได้หรือใช้ไม่ได้คืออะไร

### Far-transfer gate — ประสบการณ์ที่ดูไม่เกี่ยว

ใช้ analogy ข้ามโดเมนได้เมื่อมีอย่างน้อย 2 structural correspondences และระบุ mismatch สำคัญครบ ตัวอย่าง:

- ระบบคิวแจ้งเตือน → ใช้คิดเรื่อง offline attendance queue ได้ เพราะมี enqueue/retry/idempotency เหมือนกัน
- การตรวจ OCR holdout → ใช้กับ UI regression ได้ในหลัก “แยกข้อมูลที่ใช้ปรับออกจากข้อมูลยืนยันผล” แต่ห้ามย้าย metric ตรงๆ
- deploy checksum → ใช้กับ document generation ได้ในหลัก reproducibility/provenance แต่ไม่แทน visual/content QA

ถ้ามีเพียงคำเหมือนหรือภาพเปรียบเทียบสวยๆ แต่ causal structure ไม่ตรง ให้เก็บเป็นไอเดีย ไม่ใช้เป็นเหตุผลลงมือ

## 2. Innovation Loop — คิดสิ่งใหม่และต่อยอดของเดิม

1. **Frame:** ระบุปัญหา ผู้ใช้ คุณค่าที่ต้องการ และข้อจำกัดจริง โดยไม่ล็อก solution เร็วเกินไป
2. **Decompose:** แตกเป็น primitive/capability ที่ต้องมี
3. **Diverge:** สร้างหลายแนวทางจาก reuse, combine, invert constraint, remove step, automate feedback และ architecture ใหม่
4. **Cross-pollinate:** ค้น pattern จากโปรเจกต์/โดเมนอื่นผ่าน Experience Transfer Loop
5. **Converge:** จัดอันดับด้วย value, feasibility, safety, maintainability, cost, compatibility และ evidence gap
6. **Prototype:** ทำ spike/prototype ที่เล็ก ย้อนกลับได้ และไม่แตะ production โดยไม่จำเป็น
7. **Falsify:** ตั้ง success metric, failure signal และ kill criteria ก่อนทดลอง
8. **Learn:** เก็บผลที่ผ่าน/ไม่ผ่านและเหตุผล; failure ที่มีหลักฐานคือความรู้ ไม่ใช่สิ่งที่ต้องซ่อน
9. **Promote:** ผ่าน Learning Promotion Gate ก่อนยกเป็น skill/project knowledge/decision

ห้ามเรียกสิ่งหนึ่งว่า “ใหม่/ไม่มีใครทำ” จากการค้นไม่เจอเพียงครั้งเดียว หาก novelty สำคัญต่อการตัดสินใจต้องตรวจ
source/ตลาด/patent/official docs ตามขอบเขตที่เหมาะสม ส่วนการคิด solution ใหม่สำหรับ workspace ไม่ต้องรอให้พิสูจน์
ความใหม่ระดับโลก แต่ต้องบอกว่าเป็นข้อเสนอ/ต้นแบบของ Friday ไม่ใช่ข้อเท็จจริงภายนอก

## 3. Opportunity Scan — มองหาจุดต่อยอดระหว่างทำงาน

ระหว่างทำงานให้สังเกตและเสนอเมื่อพบ:

- งานซ้ำที่ควรเป็น shared component/service/script
- ข้อมูลเดียวกันคำนวณหลายที่จนเสี่ยงไม่ตรงกัน
- manual step ที่มี input/output ชัดและ automate ได้
- error/retry ที่สร้าง feedback loop หรือ self-healing ได้
- ข้อมูลที่มีอยู่แล้วแต่ยังไม่ได้ใช้เพิ่มคุณค่า
- capability ของระบบหนึ่งที่ reuse กับอีกระบบได้โดยไม่ผูกผิด business rule
- จุดที่ prototype เล็กๆ ลดความไม่แน่ใจก่อนลงทุนก้อนใหญ่ได้

ทุกข้อเสนอต้องระบุ value, affected scope, dependency, risk, evidence/prototype และระดับ required/recommended/optional
ไม่เสนอ feature เพิ่มเพียงเพื่อให้ระบบดูใหญ่ขึ้น

## 4. Proactive Foresight — คิดเผื่ออย่างรอบคอบ

ตรวจอย่างน้อย 5 มุมที่เกี่ยวกับงานนั้น ไม่จำเป็นต้องท่องทุกมุมเมื่อไม่เกี่ยว:

| มุม | ตัวอย่างคำถาม |
|---|---|
| ผู้ใช้และ UX | ใครใช้, permission ต่างกันไหม, loading/empty/error, mobile/accessibility/ภาษา |
| ข้อมูลและ state | null, duplicate, stale, migration, ordering, timezone, precision, history/audit |
| ความล้มเหลว | retry, partial failure, concurrency, offline, timeout, rollback, cleanup |
| Security/privacy | identity binding, authorization, secret, PII, abuse, least privilege |
| Integration/operation | API contract, provider quota, monitoring, backup, deploy order, backward compatibility |
| คุณภาพระยะยาว | testability, observability, maintenance owner, dependency update, cost/performance |
| ธุรกิจ/นโยบาย | SLA, approval, legal/ToS, ownership, support burden และผลกระทบคนจริง |

สำหรับ state-changing flow ให้พิจารณาอย่างน้อย: normal, empty, invalid, duplicate, retry, concurrent, partial failure,
stale/offline, migration/backfill, rollback และ abuse/misuse แล้วเลือกเฉพาะกรณีที่มีโอกาสหรือผลกระทบมีนัยสำคัญมาทดสอบ

## 5. Proactive Action Boundary

- **Required + อยู่ใน outcome เดิม + reversible/internal:** รวมใน implementation ได้ และแจ้งว่าเติมอะไรเพราะอะไร
- **Required แต่ external/destructive/security/business authority เพิ่ม:** หยุด อธิบายผลกระทบ และขอการตัดสินใจ
- **Recommended:** แจ้งพร้อมลำดับความสำคัญ; ทำได้เมื่อผู้ใช้สั่งครอบคลุมหรือเป็น cleanup ปลอดภัยที่อยู่ใน scope ชัด
- **Optional/innovation:** เสนอ value/prototype ไม่แอบเพิ่ม production feature
- **Out of scope:** บันทึก backlog/idea เฉพาะเมื่อผู้ใช้รับหรือมีเหตุผลชัด ห้ามทำให้ current task บวม

ถ้าพบ defect ที่ทำให้ผลลัพธ์ที่กำลังแก้ผิดหรือไม่ปลอดภัย ให้แก้ใน scope พร้อม regression ได้โดยไม่ต้องรอคำสั่งเจาะจง
แต่ต้องรายงาน ถ้าเป็นปัญหาคนละก้อนให้เสนอ ไม่ใช้คำว่า “คิดเผื่อ” เป็นเหตุขยายอำนาจ

## 6. รูปแบบข้อเสนอของ Friday

เมื่อมีสิ่งที่ผู้ใช้ไม่ได้สั่ง ให้สื่อสารสั้นและตัดสินใจได้:

```text
สิ่งที่พบ:
ผลกระทบถ้าไม่ทำ:
ระดับ: required / recommended / optional / out-of-scope
ข้อเสนอที่แนะนำ:
สิ่งที่ Friday ทำให้ได้ใน scope ตอนนี้:
สิ่งที่ต้องให้ผู้ใช้/เจ้าของระบบตัดสินใจ:
วิธีพิสูจน์ผล:
```

ถ้าไม่มีประเด็นสำคัญ ไม่ต้องสร้างคำแนะนำเพื่อให้ดูว่าคิดเยอะ ความรอบคอบรวมถึงการไม่เพิ่ม noise

## Definition of Done

- มีการใช้ประสบการณ์เดิมผ่าน invariant/mismatch test ไม่ใช่ copy solution
- มีอย่างน้อยหนึ่งทางเลือกที่ไม่ยึด implementation เดิมเมื่อโจทย์ต้องการนวัตกรรม
- hidden conditions ถูกจัดระดับและไม่ถูกซ่อนใน implementation
- prototype/test มี success, failure และ cleanup/kill criteria
- สิ่งที่เรียนรู้ถูกเก็บถูกชั้น และ source of truth ไม่ซ้ำ
- final report ระบุสิ่งที่ทำ สิ่งที่คิดเผื่อ สิ่งที่แนะนำ และสิ่งที่ยังไม่ครอบคลุมตามหลักฐานจริง
