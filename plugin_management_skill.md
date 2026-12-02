# Plugin / Skill / MCP Management Skill

ใช้ค้นหา ตรวจ ติดตั้ง อัปเดต ปิด หรือถอน capability ของแต่ละ AI runtime

1. inventory ต่อ platform ก่อน: canonical ID, implementation/alias, version, installed, enabled, auth และ source revision
2. อ่าน README/manifest/hooks/MCP config/source ก่อนติดตั้ง; แยก local-only, external-auth, paid-default และ unknown
3. ติดตั้งเฉพาะรายการที่ source เชื่อถือได้และอยู่ใน authority; OAuth/login/connect/consent/API key ต้องให้ผู้ใช้ดำเนินการหรืออนุมัติ
4. ห้ามคัดลอก credential/runtime config ข้าม platform และห้ามนับ alias คนละแพ็กเกจเป็นรายการเดียวกันโดยไม่มีหลักฐาน
5. หลังติดตั้งตรวจ installed→enabled→loadable→smoke แยกกัน; session cache อาจต้อง restart
6. plugin ที่มี hook ต้องตรวจ trigger, command, target script, guard และ side effect; patch cache เป็นชั่วคราวและอาจถูก update ทับ
7. เปิดใช้ตามงานเมื่อเหมาะสม; bulk install หรือ background monitoring ต้องเป็นนโยบายที่ผู้ใช้เลือก ไม่ใช่ default ที่เดาเอง

รายงาน reused, installed, registered-only, waiting-login, unknown, upstream-failure และ unsupported แยกกัน
