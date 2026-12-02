# OCR Fine-tuning Skill

ใช้พัฒนา OCR ด้วย baseline-driven loop โดยไม่ผูกกับเอกสารหรือบุคคลจริง

1. เก็บ immutable evaluation set แยก train/dev/test พร้อม provenance และ consent
2. วัด baseline ด้วย field-level accuracy, silent error, reject/review rate และ latency ไม่ดูเฉพาะ character accuracy
3. classify error ก่อนเลือก hypothesis: crop, blur, font, segmentation, language model, normalization หรือ confidence gate
4. เปลี่ยนทีละ hypothesis บน branch/experiment ที่ย้อนกลับได้ แล้วเทียบกับ baseline บนชุดเดิม
5. synthetic data ต้องครอบคลุม layout/noise ที่สมเหตุผล แต่ไม่ถือว่าแทนข้อมูลจริงทั้งหมด
6. ป้องกัน overfit/data leakage และเก็บ model/config/hash/command/result เพื่อ reproduce
7. production path ต้องมี confidence threshold, review queue, no-regression gate และ rollback

ข้อมูลบัตร เอกสารราชการ ใบหน้า ที่อยู่ และ identifier เป็น PII: ใช้ข้อมูลสังเคราะห์หรือข้อมูลที่ได้รับอนุญาตและมี retention ชัดเจน
