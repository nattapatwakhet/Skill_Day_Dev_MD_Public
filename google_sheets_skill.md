# Google Sheets Skill

ใช้เมื่ออ่าน/เขียน Google Sheets ผ่าน API, connector หรือ browser surface ที่ได้รับอนุญาต

- ระบุ spreadsheet, sheet/tab, range และ expected schema ก่อนอ่าน
- อ่านค่าแบบ structured JSON/API เมื่อมี; CSV ต้องใช้ parser จริง ไม่ใช้ regex กับ quoted multiline cells
- mutation ให้ preview ค่า/สูตร/format ที่จะเปลี่ยน และหลีกเลี่ยงการทับ merged cells หรือสูตรนอก scope
- เขียนเป็น batch เล็กที่ย้อนกลับได้ แล้ว readback range เดิมเพื่อตรวจค่า สูตร และชนิดข้อมูล
- ถ้าใช้ browser ให้ paste เป็น event/structured grid ตามความสามารถของ UI และตรวจ selection ก่อนส่ง
- ห้ามบันทึก share URL ที่มีสิทธิ์, cookie, token, email ส่วนตัว หรือข้อมูลจริงลง public log/example

งานส่งมอบต้องระบุสิ่งที่ตรวจเชิงข้อมูลกับสิ่งที่ตรวจเชิงภาพแยกกัน
