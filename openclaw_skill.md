# Local Gateway Service Skill

ใช้ดูแล AI gateway/service ในเครื่องโดยไม่ผูกกับ host, port หรือ credential จริง

- อ่าน config/schema/version ปัจจุบันก่อนแก้; ห้าม reset หรือลบ config เพื่อแก้ปัญหาเร็ว
- ตรวจเป็นชั้น: process → socket/health → auth → model/provider → tool/channel → end-to-end message
- loopback/local ไม่ได้แปลว่าไม่มี auth; ห้ามพิมพ์ token/owner ID หรือ config ทั้งไฟล์
- แยก service installed, loaded, running, reachable, authenticated และ functional
- restart เฉพาะ service ที่ resolve target ได้; เก็บ logs ช่วงสั้นและ redact secrets
- regenerate credential เป็น destructive security action ต้องมีเหตุผลและอำนาจชัดเจน พร้อมอัปเดต consumer ทุกตัว
- background daemon ต้องมี stop/recovery และไม่เปิด microphone/channel/network listener โดยผู้ใช้ไม่รับรู้
