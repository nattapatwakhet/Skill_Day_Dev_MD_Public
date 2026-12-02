# Security Scan Skill

ใช้รัน SAST, dependency, secret, API/DAST หรือ container scan ตามความเสี่ยงของงาน

1. ระบุ target, environment, scanner version/ruleset, auth และ side-effect boundary
2. local/static scan ก่อน dynamic; production DAST ต้องมีอำนาจและ rate/cleanup plan
3. credential อยู่ใน environment/secret store ไม่อยู่ใน config, command output หรือ report public
4. triage finding ด้วย source path, reachable path, exploitability, data impact และ false-positive evidence
5. แก้ root cause แล้ว rerun targeted + regression; severity จากเครื่องมือไม่แทน business impact
6. เก็บ sanitized summary และ reproducible command โดยไม่เก็บ request/response ที่มี PII หรือ access-bearing URL

ผล “scan ผ่าน” ยืนยันเฉพาะ scope/rules/version/target ที่รัน ไม่ใช่การรับรองว่าระบบปลอดภัยทั้งหมด
