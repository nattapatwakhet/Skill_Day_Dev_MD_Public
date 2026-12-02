# Local Agent Runtime Skill

ใช้ติดตั้งหรือดูแล local AI agent runtime ที่มี model provider, tools, skills และ learning loop

1. ตรวจ official source, version, license, install method, hooks และ network/credential requirements ก่อนติดตั้ง
2. แยก non-secret config ออกจาก secret environment; ห้ามคัด config ทั้งไฟล์ลง log หรือข้าม runtime
3. เริ่มจาก loopback/local model เมื่อเหมาะสม ตรวจ health/model list/chat/tool call ทีละชั้น
4. capability ที่ต้อง login/API key/paid service ให้หยุดรออำนาจ ไม่เดาหรือ reuse credential จากแอปอื่น
5. learning loop ต้องเสนอหรือบันทึกลง source of truth ที่กำหนด ห้ามสร้าง memory fork ที่ขัดกับ shared brain
6. service/background process ต้องมี start/stop/status/recovery ที่ตรวจได้ และไม่ผูกค้างโดยไม่มีคำขอ

รายงาน installed/configured/running/authenticated/smoke-tested แยกกัน; สถานะหนึ่งไม่พิสูจน์อีกสถานะ
