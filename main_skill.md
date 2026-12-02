# Main Skill — จุดเริ่มต้น (อ่านไฟล์นี้ก่อนเสมอ)

ไฟล์นี้คือ **ไฟล์หลัก** ของชุด skill ทั้งหมด ใช้ได้กับทุกภาษาและทุกโปรเจค
หน้าที่ของไฟล์นี้คือ **วางวิธีคิด/ตรรกะการทำงาน** แล้ว **ส่งต่อไปไฟล์ที่ถูกต้อง**
ไม่เก็บรายละเอียดเชิงเทคนิคเอง (รายละเอียดอยู่ในไฟล์ย่อยแต่ละตัว)

> ความจำข้ามงานอยู่ที่ [`memory/BRAIN_INDEX.md`](./memory/BRAIN_INDEX.md); repository นี้แจกเฉพาะ template ไม่มีข้อมูลส่วนตัวของผู้สร้าง

---

## วิธีคิดก่อนลงมือ (logic หลัก)

ก่อนทำงานทุกครั้ง คิดตามลำดับนี้:

1. **เข้าใจงาน** — เป้าหมาย ขอบเขต โปรเจกต์ ผลกระทบ และสิ่งที่ผู้ใช้อนุญาต
2. **สำรวจแบบ read-only ก่อน** — อ่าน/ค้น/ตรวจสถานะและหลักฐานได้โดยยังไม่เปลี่ยนแปลง
3. **Consultation-first สำหรับ mutation** — คำว่า “สร้าง/แก้/เพิ่ม/ลบ” บอกเป้าหมาย ยังไม่อนุมัติ implementation
   ให้เสนอผลลัพธ์ จุดกระทบ เงื่อนไข ความเสี่ยง สิ่งจำเป็น/สิ่งแนะนำ และวิธีตรวจ แล้วรอยืนยัน
4. **ลงมือเมื่อยืนยันแล้ว** — “ทำเลย/ทำตามนี้/ทำอัตโนมัติ” หรือการยืนยันแผนเป็น execution approval ใน scope;
   ไม่ถามรายละเอียดเดิมซ้ำ แต่หยุดเมื่อผลลัพธ์เปลี่ยน ขยาย scope หรือเกิด destructive/external action ใหม่
5. **เลือกโดเมนและเครื่องมือ** ตาม [`work_flow_skill.md`](./work_flow_skill.md); งานหลายขั้นใช้ `PROGRESS*.md`
6. **Standing authorization** ใช้ได้เฉพาะงาน/เป้าหมาย/metric ที่ตกลง และทำ loop ตาม [`continuous_improvement_skill.md`](./continuous_improvement_skill.md)
7. **ปิดงาน** — ตรวจผล, สรุปไฟล์, อัปเดต progress/work log/deploy manifest และเรียนรู้กลับผ่าน [`auto_memory_skill.md`](./auto_memory_skill.md)

> หลักการเสนอ: เสนอแบบมีหลักฐาน (ชี้จุด + เหตุผล + ผลกระทบ) จัดอันดับความสำคัญ ไม่ใช่บ่นลอยๆ — ใช้ [`review_skill.md`](./review_skill.md) เป็นเครื่องมือเวลารีวิวลึก

> หลักสำคัญ: ไฟล์นี้ไม่ตัดสินใจรายละเอียดเอง แต่ชี้ว่า "งานนี้เป็นด้านไหน → ต้องไปอ่านไฟล์ไหนต่อ"
> โดเมนใหม่เพิ่มได้เรื่อยๆ เป็นกิ่งระดับเดียวกับ code (ดู `work_flow_skill.md` ขั้น [3] + `skill_maintenance_skill.md`)

---

## แผนผังการเชื่อมต่อ (ไฟล์นี้เชื่อมไปทุกไฟล์)

```
main_skill.md  (วิธีคิด + index)
   │
   └─> work_flow_skill.md            ← ตรรกะตัดสินใจว่างานแบบไหน เดินต่อยังไง
          ├─> project_structure_skill.md   ← โครงสร้างโปรเจคทั้งหมด (ไม่มีก็เพิ่ม)
          │
          ├─> [งาน code] code_skill.md   ← หลักการ code รวม ใช้ได้หลายภาษา
          │        │  — ของกลาง ใช้ได้ทุกภาษา —
          │        ├─> coding_principles_skill.md  (hub) ─┬─ karpathy_skill.md
          │        │                                      └─ ponytail_skill.md
          │        ├─> debug_skill.md          (แก้บั๊ก + post-mortem)
          │        ├─> frontend_design_skill.md (ออกแบบ UI — ทุกแพลตฟอร์ม)
          │        │  — เว็บ frontend (ใช้ docker) —
          │        ├─> javascript_skill.md → react_skill.md → react_type_skill.md
          │        │        └─> webapp_testing_skill.md   (เทส Playwright — web)
          │        │  — เว็บ backend (ใช้ docker) —
          │        ├─> php_skill.md → codeigniter3_skill.md / codeigniter4_skill.md · python_skill.md
          │        │        └─> api_skill.md   (ถ้าเป็นงาน API)
          │        ├─> docker_skill.md         (เว็บทั้ง frontend+backend รันบน docker)
          │        │  — mobile / desktop (ไม่ใช้ docker) —
          │        ├─> flutter_skill.md        (Dart + Flutter + GetX; เทส = flutter test)
          │        │        └─> maestro_testing_skill.md   (E2E app — Android/iOS)
          │        └─> python_skill.md         (backend ML / desktop / สคริปต์)
          │
          ├─> [เอกสาร/ไฟล์ส่งมอบ] deliverable_skill.md   ← router ไปสกิลเอกสารในระบบ
          ├─> [วิดีโอ] video_skill.md → premiere_mcp_video_skill.md
          ├─> [สร้าง+ปล่อยโปรดักต์] product_launch_skill.md   ← ship-fast + distribution-first ด้วย AI
          ├─> [ค้นคว้า] research_skill.md
          ├─> [วิเคราะห์ข้อมูล] data_skill.md
          ├─> [เขียนเนื้อหา] writing_skill.md
          │   (โดเมน peer กันหมด ผสมกันได้ เช่น code+research, video+writing — เพิ่มโดเมนใหม่ได้)
          │
          ├─> [ต้องดู/คุมจอ] controlled_operation_skill.md   ← หลักการคุมหน้าจอ/เครื่อง user
          │       └─> [trigger โหลดทำงาน] work_mode_skill.md ← Docker + เว็บสมอง AI แบบ portable
          │
          ├─> [ต้องรันคำสั่ง/สคริปต์] terminal_skill.md   ← รันบนเครื่อง user
          │
          ├─> [ต้องขอสิทธิ์] permission_skill.md   ← สิทธิ์ทำได้/ทำไม่ได้
          │
          ├─> [งานใหญ่ วางแผนก่อน] plan_mode_skill.md   ← plan ก่อนแตะไฟล์ → อนุมัติ → แก้ทีละไฟล์
          ├─> [ทำซ้ำอัตโนมัติ] continuous_improvement_skill.md ← metric/regression/stopping/resume
          │
          ├─> [รีวิว plan/PR/code] review_skill.md   ← ก่อนลงมือ / ตอนตรวจงาน
          │
          ├─> [รายงานคนไม่ใช่ dev] report_skill.md   ← ตอนสรุป/ปิดงาน
          │
          ├─> [จดความคืบหน้างาน] progress_skill.md   ← สร้างก่อนลงมือ + อัปเดตหลังทำ (resume ข้าม session/agent)
          ├─> [สรุปวันนี้/เดือนนี้] work_summary_skill.md ← ledger งานสำหรับถามย้อนหลัง/ทำสไลด์
          ├─> [ไฟล์แก้รอ deploy] deploy_skill.md      ← memory/CHANGES.md (ส่งขึ้น server เฉพาะที่แก้ + mark deployed)
          │
          └─> [ปรับ/เพิ่มสกิลเอง] skill_maintenance_skill.md   ← ตอนบันทึกของใหม่
                    ├─> conversation_log_skill.md   ← ตอน user ขอ sync สิ่งที่คุยในแชตลง skill
                    └─> update_skill.md             ← ตอน user สั่ง "update skill" (โหลดเวอร์ชันล่าสุดมาปรับใช้)
```

---

## สารบัญไฟล์ (index)

| ไฟล์ | หน้าที่ |
|---|---|
| [`work_flow_skill.md`](./work_flow_skill.md) | ตรรกะ/ลำดับการทำงาน — เริ่มที่นี่หลังอ่าน main |
| [`project_structure_skill.md`](./project_structure_skill.md) | โครงสร้างโปรเจคทั้งหมด (workspace + Flutter lib/ + React src/) |
| [`code_skill.md`](./code_skill.md) | หลักการเขียน code ที่ใช้ร่วมทุกภาษา (naming, scope, rename, type) |
| [`engineering_work_style_skill.md`](./engineering_work_style_skill.md) | compiled workflow: targeted retrieval, analysis/partition/test loop และ existing-style baseline ที่ยังเสนอปรับปรุงได้ |
| [`coding_principles_skill.md`](./coding_principles_skill.md) | hub หลักคิดการเขียนโค้ด → karpathy + ponytail |
| [`karpathy_skill.md`](./karpathy_skill.md) | คิดก่อนเขียน + simplicity + surgical + goal-driven |
| [`ponytail_skill.md`](./ponytail_skill.md) | ขี้เกียจอย่างฉลาด: บันได YAGNI + intensity + `ponytail:` debt |
| **— เว็บ frontend (docker) —** | base → framework |
| [`javascript_skill.md`](./javascript_skill.md) | ภาษาฐาน JS (frontend) |
| [`react_skill.md`](./react_skill.md) | React (JavaScript ล้วน) |
| [`react_type_skill.md`](./react_type_skill.md) | React + TypeScript + MUI v9 (ชั้นบนสุด) |
| **— เว็บ backend (docker) —** | base → framework |
| [`php_skill.md`](./php_skill.md) | ภาษาฐาน PHP (backend) |
| [`codeigniter3_skill.md`](./codeigniter3_skill.md) | framework CodeIgniter 3 |
| [`codeigniter4_skill.md`](./codeigniter4_skill.md) | framework CodeIgniter 4 |
| [`api_skill.md`](./api_skill.md) | งานทำ API (REST/endpoint/auth) ใช้ร่วมทุก backend |
| [`python_skill.md`](./python_skill.md) | Python — backend ML / desktop / สคริปต์ data |
| **— mobile —** | |
| [`flutter_skill.md`](./flutter_skill.md) | กฎเฉพาะ Dart + Flutter + GetX (ไม่ใช้ docker) |
| [`maestro_testing_skill.md`](./maestro_testing_skill.md) | เทส app แบบ E2E ด้วย Maestro (Android/iOS; รวม Flutter/React Native/native) |
| **— ของกลาง code —** | |
| [`frontend_design_skill.md`](./frontend_design_skill.md) | ออกแบบ UI ให้มีเอกลักษณ์ (ทุกแพลตฟอร์ม) |
| [`webapp_testing_skill.md`](./webapp_testing_skill.md) | เทส web app จริงด้วย Playwright (web only) |
| [`debug_skill.md`](./debug_skill.md) | วินัยแก้บั๊ก 4 ขั้น + บันทึก post-mortem |
| [`docker_skill.md`](./docker_skill.md) | ทะเบียน service ที่รันบน docker + PHP ext-intl (ไม่ใช่ mobile) |
| **— โดเมนอื่น (peer ของ code) —** | |
| [`deliverable_skill.md`](./deliverable_skill.md) | router สร้างไฟล์ส่งมอบ/เอกสาร/อาร์ต → สกิลในระบบ |
| [`video_skill.md`](./video_skill.md) | โดเมนงานวิดีโอ (ตัด/ทำ/แปลง) |
| [`premiere_mcp_video_skill.md`](./premiere_mcp_video_skill.md) | คุม Adobe Premiere ผ่าน MCP bridge (ติดตั้ง + สร้าง/แก้ timeline) |
| [`product_launch_skill.md`](./product_launch_skill.md) | สร้าง+ปล่อยโปรดักต์เร็วด้วย AI (distribution-first, MVP, App Store) |
| [`research_skill.md`](./research_skill.md) | โดเมนค้นคว้า/หาข้อมูล/สรุปมีอ้างอิง |
| [`data_skill.md`](./data_skill.md) | โดเมนวิเคราะห์/จัดการ/visualize ข้อมูล |
| [`writing_skill.md`](./writing_skill.md) | โดเมนเขียนเนื้อหา (บทความ/โพสต์/อีเมล/doc) |
| **— ตรวจ/สื่อสาร/ดูแล —** | |
| [`plan_mode_skill.md`](./plan_mode_skill.md) | วางแผนและปรึกษาก่อน mutation; แยก approval ของความต้องการออกจาก safety permission |
| [`review_skill.md`](./review_skill.md) | รีวิวงานทุกโดเมน + over-engineering pass |
| [`report_skill.md`](./report_skill.md) | สรุปงานให้คนไม่ใช่ dev อ่าน (ตามช่องทาง) |
| [`progress_skill.md`](./progress_skill.md) | งานที่กำลังทำ (`memory/PROGRESS*.md`) แยกไฟล์ตามงานและ resume ข้าม session/agent |
| [`work_summary_skill.md`](./work_summary_skill.md) | สรุปงานรายวัน/รายเดือนจาก `memory/WORK_LOG.md` สำหรับถามย้อนหลังหรือเอาไปใส่สไลด์ |
| [`deploy_skill.md`](./deploy_skill.md) | จดไฟล์ที่ create/edit/delete รอขึ้น server (`memory/CHANGES.md`) — deploy เฉพาะที่แก้ + mark deployed |
| **— แตะเครื่อง user (เสริม) —** | |
| [`controlled_operation_skill.md`](./controlled_operation_skill.md) | หลักการดู/คุมหน้าจอ คุมเครื่อง user |
| [`terminal_skill.md`](./terminal_skill.md) | วิธีรันคำสั่ง/สคริปต์บนเครื่อง user (.command + Finder) |
| [`permission_skill.md`](./permission_skill.md) | สิทธิ์ที่ต้องขอ / สิ่งที่ทำได้-ทำไม่ได้ |
| [`work_mode_skill.md`](./work_mode_skill.md) | trigger “โหลดทำงาน” เปิด Docker, brain service และหน้าเว็บแบบ portable |
| [`continuous_improvement_skill.md`](./continuous_improvement_skill.md) | loop ทำงานอัตโนมัติภายใต้ standing authorization, metric และ stopping rules |
| [`auto_memory_skill.md`](./auto_memory_skill.md) | capture → validate → promote → retrieve → apply → feedback สำหรับความจำที่เชื่อถือได้ |
| [`knowledge_application_skill.md`](./knowledge_application_skill.md) | วิธีเลือกและใช้ความจำโดยยึด source of truth และป้องกัน stale/conflict |
| [`engineering_exploration_skill.md`](./engineering_exploration_skill.md) | สำรวจทางเทคนิคอย่างมีขอบเขต หลักฐาน และ rollback |
| [`cache_busting_skill.md`](./cache_busting_skill.md) | ตรวจและแก้ปัญหา client ได้ asset เก่าหลัง deploy |
| [`skill_maintenance_skill.md`](./skill_maintenance_skill.md) | กฎเพิ่ม/ปรับไฟล์ skill ในชุดนี้เอง |
| [`conversation_log_skill.md`](./conversation_log_skill.md) | บันทึกสิ่งที่คุยในแชต + รายการที่ยังไม่ได้ลง skill (เริ่มเป็น log เปล่า) |
| [`update_skill.md`](./update_skill.md) | คำสั่ง "update skill" — โหลดเวอร์ชันล่าสุดจาก repo มาเทียบ เอาของใหม่มาปรับใช้ แล้วลบ temp ทิ้ง |
| **— behavioral parity กับ private workflow —** | public-safe counterparts |
| [`execution_routing_skill.md`](./execution_routing_skill.md) | เลือก knowledge/tool/fallback/evidence และปิด learning loop |
| [`adaptive_innovation_skill.md`](./adaptive_innovation_skill.md) | ถ่ายโอนประสบการณ์ คิดค้น และคิดเผื่อโดยไม่ขยาย mutation เกินอำนาจ |
| [`impact_analysis_skill.md`](./impact_analysis_skill.md) | outcome contract, hidden conditions และผลกระทบตามระดับ |
| [`context_efficiency_skill.md`](./context_efficiency_skill.md) | อ่านบริบทเท่าที่เปลี่ยนการตัดสินใจโดยไม่จำกัด root-cause investigation |
| [`project_learning_skill.md`](./project_learning_skill.md) | project knowledge pack, freshness และ targeted verification |
| [`cross_ai_handoff_skill.md`](./cross_ai_handoff_skill.md) | ส่งต่อ state/evidence/revision guard ข้าม session/agent |
| [`friday_evaluation_skill.md`](./friday_evaluation_skill.md) | scenario/regression gate สำหรับ routing และ evidence |
| [`outcome_feedback_skill.md`](./outcome_feedback_skill.md) | เรียนรู้ expected/actual/correction จากผลจริง |
| [`counterexample_skill.md`](./counterexample_skill.md) | red-team assumption และ failure mode ก่อนงานเสี่ยงสูง |
| [`decision_simulation_skill.md`](./decision_simulation_skill.md) | จำลองทางเลือกที่ย้อนกลับยากก่อนลงทุนจริง |
| [`recommendation_lifecycle_skill.md`](./recommendation_lifecycle_skill.md) | ติดตามข้อเสนอโดยไม่ทำหายหรือวนซ้ำ |
| [`brain_compaction_skill.md`](./brain_compaction_skill.md) | ลดซ้ำ/stale โดยรักษา provenance และ retrieval |
| [`creative_invention_skill.md`](./creative_invention_skill.md) | creative R&D, prototype และ production QC |
| [`engineering_work_style_skill.md`](./engineering_work_style_skill.md) | generic counterpart ของ personal engineering/web-build profile |
| [`general_knowledge_skill.md`](./general_knowledge_skill.md) | คำถามทั่วไปโดยไม่เก็บข้อมูลส่วนตัวใน public |
| [`dev_register_sheet_skill.md`](./dev_register_sheet_skill.md) | ทะเบียนคุมการพัฒนาจากหลักฐานและ readback |
| [`google_sheets_skill.md`](./google_sheets_skill.md) | อ่าน/เขียน Sheet แบบ structured, preview และ verify |
| [`meeting_report_skill.md`](./meeting_report_skill.md) | รายงานประชุมจากหลักฐานโดยไม่เติมข้อมูลที่ไม่มี source |
| [`external_provider_testing_skill.md`](./external_provider_testing_skill.md) | ทดสอบ provider แยก sandbox/production พร้อม cleanup |
| [`ocr_finetune_skill.md`](./ocr_finetune_skill.md) | baseline-driven OCR experiment และ PII gate |
| [`security_scan_skill.md`](./security_scan_skill.md) | security scan scope/evidence/triage โดยไม่รั่ว secret |
| [`nextjs_skill.md`](./nextjs_skill.md) | Next.js App Router, metadata, SEO และ production config |
| [`git_workspace_skill.md`](./git_workspace_skill.md) | root+nested repository ownership และ safe Git closure |
| [`plugin_management_skill.md`](./plugin_management_skill.md) | inventory/source/auth/smoke สำหรับ Skill/Plugin/MCP |
| [`openclaw_skill.md`](./openclaw_skill.md) | local gateway diagnostics แบบ generic |
| [`hermes_agent_skill.md`](./hermes_agent_skill.md) | local agent runtime และ shared-brain boundary |
| [`voice_assistant_skill.md`](./voice_assistant_skill.md) | voice loop, consent, retention และ mutation confirmation |
| [`work_tracker_skill.md`](./work_tracker_skill.md) | read-only dashboard จาก active progress |
| [`machine_storage_skill.md`](./machine_storage_skill.md) | storage cleanup แบบ inventory-first/recoverable |
| [`skill_usage_learning_skill.md`](./skill_usage_learning_skill.md) | เทียบ structural routing กับ anonymized usage evidence |

---

## หลังจบงาน — บันทึกความรู้ใหม่

ถ้าระหว่างหรือหลังทำงานเจอแพตเทิร์น/กฎ/โครงสร้างใหม่ที่ควรจำไว้ใช้ครั้งหน้า
ให้เพิ่มลงไฟล์ที่เกี่ยวข้องในโฟลเดอร์ skill นี้:

```
skill/day_dev_public/
```

- โครงสร้างโปรเจคใหม่ → เพิ่มใน `project_structure_skill.md`
- หลักการ code ใหม่ (ข้ามภาษา) → `code_skill.md` / หลักคิดใหม่ → `karpathy_skill.md` หรือ `ponytail_skill.md`
- กฎเฉพาะภาษา → `flutter_skill.md` / `react_type_skill.md`
- แนวออกแบบ UI ใหม่ → `frontend_design_skill.md` / วิธีเทสเว็บ → `webapp_testing_skill.md` / วิธีเทสแอป E2E → `maestro_testing_skill.md`
- เทคนิค debug / เคส post-mortem ใหม่ → `debug_skill.md`
- วิธีรีวิวใหม่ → `review_skill.md` / วิธีสรุปรายงานใหม่ → `report_skill.md`
- สกิลเอกสาร/ส่งมอบใหม่ → `deliverable_skill.md`
- วิธีคุมจอ/รันคำสั่งใหม่ → `controlled_operation_skill.md`
- วิธีจัดการ/เพิ่มสกิลเอง → `skill_maintenance_skill.md`
- สิ่งที่คุยในแชต / รายการที่ยังไม่ได้ลง skill → `conversation_log_skill.md`
- ความคืบหน้างานที่ทำอยู่ → `progress_skill.md` (`skill/day_dev_public/memory/PROGRESS*.md`) — เลือกไฟล์ตามงานและ resume ข้าม session/agent
- สรุปงานย้อนหลังรายวัน/รายเดือน/เอาไปใส่สไลด์ → `work_summary_skill.md` (`skill/day_dev_public/memory/WORK_LOG.md`)
- ไฟล์ที่ create/edit/delete รอขึ้น server (deploy เฉพาะที่แก้) → `deploy_skill.md` (`skill/day_dev_public/memory/CHANGES.md`)
- เรื่องสิทธิ์ใหม่ → `permission_skill.md`
- ถ้าเป็นเรื่องใหม่ที่ไม่เข้าไฟล์ไหนเลย → สร้างไฟล์ใหม่ในโฟลเดอร์นี้ แล้วลิงก์กลับมาที่ index ด้านบน

สำหรับ public version ให้บันทึกเฉพาะความรู้ที่เผยแพร่ได้และตัดข้อมูลส่วนตัว/โปรเจคจริงออกก่อนเสมอ

รายละเอียดกติกา public-safe อยู่ใน [`skill_maintenance_skill.md`](./skill_maintenance_skill.md)
