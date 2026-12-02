# Recommendation Lifecycle Skill — ข้อเสนอไม่หาย ไม่วนซ้ำ และไม่กลายเป็นงานเอง

มาจาก [`impact_analysis_skill.md`](./impact_analysis_skill.md) ใช้เมื่อ Friday พบ required/recommended/optional
ที่อยู่นอก checklist เดิมและมีคุณค่าพอให้ติดตาม

สถานะ: `PROPOSED` → `ACCEPTED` → `IMPLEMENTED_LOCAL` → `DEPLOY_PENDING` → `VERIFIED_PRODUCTION`
หรือ `PARKED`, `REJECTED`, `SUPERSEDED`, `EXPIRED`

เก็บรายการที่ยังมีผลใน [`memory/RECOMMENDATION_MEMORY.md`](./memory/RECOMMENDATION_MEMORY.md) เท่านั้น
คำแนะนำเล็กที่จบใน turn ไม่ต้องลงทะเบียน เพื่อลด noise

แต่ละรายการต้องมี id, statement, level, owner, source, affected scope, impact-if-ignored, status, next action,
observed/updated/review-after และ evidence ห้ามเลื่อนสถานะจาก local เป็น production โดยอนุมาน

เมื่อผู้ใช้ปฏิเสธหรือกฎใหม่แทน ให้เปลี่ยนสถานะ ไม่ลบประวัติ; retrieval ต้องชี้ active item ล่าสุด และห้ามเสนอซ้ำ
โดยไม่มีหลักฐาน/บริบทใหม่
