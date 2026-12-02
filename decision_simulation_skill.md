# Decision Simulation Skill — ทดลองผลของทางเลือกก่อนลงทุนจริง

มาจาก [`adaptive_innovation_skill.md`](./adaptive_innovation_skill.md) ใช้กับ architecture/product/workflow ที่มีหลายทาง
และต้นทุนย้อนกลับสูง ไม่ใช้กับการแก้เล็กที่ reversible ชัดเจน

สร้าง matrix เฉพาะแกนที่เปลี่ยนการตัดสินใจ: scale, provider failure, offline, old schema, permission misuse,
partial deploy, rollback, maintenance owner, 2-year cost และ compatibility จากนั้นระบุ assumption/evidence/unknown
ของแต่ละช่อง ไม่เติมผลลัพธ์จากความรู้สึก

เลือกทางหลักด้วย value/feasibility/safety/maintenance/cost/evidence และกำหนด prototype + kill criteria;
ถ้าทางเลือกขึ้นกับ business policy ให้เสนอ recommendation ไม่ตัดสินใจแทนเจ้าของ
