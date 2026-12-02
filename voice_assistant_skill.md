# Voice Assistant Skill

ใช้สร้างหรือควบคุม voice loop: capture → speech-to-text → agent → text-to-speech

- ต้องมีสถานะการฟังที่ผู้ใช้รับรู้, push-to-talk/stop control และ retention ของไฟล์เสียงชั่วคราว
- microphone/background daemon ต้องมาจากคำขอชัดเจน; ห้ามเริ่มฟังเงียบ ๆ หรือเปิดข้าม session โดยไม่แจ้ง
- แยก audio device, STT, agent authentication, continuation/session และ TTS เพื่อตรวจทีละชั้น
- transcript อาจมีข้อมูลอ่อนไหว: redact log, จำกัด retention และไม่ส่งไป provider ใหม่โดยไม่มี consent
- timeout/retry ต้องไม่ส่งคำสั่ง mutation ซ้ำ; confirmation สำหรับ destructive/external action ยังใช้เหมือนข้อความปกติ
- ตรวจ end-to-end ด้วยข้อความสังเคราะห์และมี fallback เป็น text เมื่อ audio/service ล้ม
