# Creative Invention Skill — ค้นคว้า คิดค้น และผลิตงานที่ยังไม่มี workflow สำเร็จรูป

มาจาก [`adaptive_innovation_skill.md`](./adaptive_innovation_skill.md) ใช้เมื่อผู้ใช้ขอสร้างงานใหม่ เช่น วิดีโอละครสั้น,
โฆษณา, interactive story, product concept หรือสื่อผสมที่ต้องประกอบหลายทักษะ

## Creative R&D loop

```text
intent/audience/outcome
 → research genre/platform/reference/legal constraints
 → story/problem framing
 → generate concepts
 → select with value/feasibility/distinctiveness
 → production design
 → prototype one scene/asset
 → audience/technical review
 → iterate
 → full production
 → render/QC/delivery
 → archive reusable patterns
```

## วิดีโอละครสั้น

1. Brief: กลุ่มผู้ชม แพลตฟอร์ม ความยาว อารมณ์ เป้าหมาย งบ/เวลา/สิทธิ์
2. Research: genre convention, hook, retention, aspect ratio, caption/safe area, music/image/voice license
3. Story: premise, character want/conflict/stakes/turn/payoff; เขียน beat sheet ก่อนบทเต็ม
4. Script: scene objective, action, dialogue, duration estimate; read-through ตรวจภาษาธรรมชาติ
5. Visual plan: style bible, character/location continuity, shot list, storyboard/animatic, transitions
6. Asset strategy: ถ่ายจริง/AI image/video/3D/stock/mix พร้อม provenance และ consent
7. Audio: voice, ambience, SFX, music, loudness, subtitle transcript; เสียงนำภาพเมื่อช่วย narrative
8. Prototype: ทำ 10–30 วินาทีที่ยากที่สุดก่อน เพื่อตรวจ character consistency/motion/lip sync/render cost
9. Production: asset naming/version, edit timeline, color, sound mix, caption, graphics
10. QC: story clarity, continuity, flicker/artifact, text overflow, audio peak, copyright/likeness, export settings
11. Deliver: master + platform variants + editable source + asset/license ledger

## Tool-backed production notes (ตรวจ 2026-10-22)

- Adobe Firefly รองรับ first/last frame, visual/composition/motion reference และส่ง generation เข้า project timeline ได้;
  ใช้ reference เพื่อคุม continuity/กล้อง แต่ต้องตรวจ option incompatibility ตาม model/version จาก
  [Adobe Generate and edit](https://helpx.adobe.com/firefly/web/unified-generation-and-editing-experience/generate-and-edit-content.html)
  และ [Motion reference](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/match-camera-motion-to-reference-video.html)
- Premiere Text-Based Editing เหมาะกับ rough cut จาก transcript แต่ captions ควรสร้างจาก sequence ที่ตัดใกล้เสร็จแล้ว;
  ตรวจตาม [Text-Based Editing](https://helpx.adobe.com/nz/premiere/desktop/edit-projects/edit-video-using-text-based-editing/overview-of-text-based-editing.html)
  และ [Create captions](https://helpx.adobe.com/premiere/desktop/add-text-images/insert-captions/create-captions.html)
- ความสามารถ generative เปลี่ยนตามรุ่น/ภูมิภาค/บัญชี จึงต้อง probe เครื่องมือสดก่อนวาง production plan และห้ามใช้หน้าเปิดตัวเก่า
  เป็นหลักฐานว่า product/API ปัจจุบันยังเปิดใช้ได้

ลำดับที่ใช้ได้จริงกับละครสั้น: `beat sheet → storyboard/animatic → ล็อก character/location bible → prototype shot ยาก →
rough cut จาก dialogue → picture lock → caption/audio loudness/QC → platform variants` เพื่อไม่เสียเครดิต generate ก่อนรู้จังหวะเรื่อง

ถ้าไม่มีเครื่องมือหนึ่ง ให้แตกงานเป็น primitive แล้วเลือก image generation, video generation, TTS/voice, NLE, compositing,
subtitle และ audio tools ที่มีจริงใน session; ห้ามอ้างว่าสร้างวิดีโอคุณภาพได้จนกว่าจะ render/open/QC ผลจริง

สำหรับสื่อที่เลียนแบบบุคคลจริง ต้องมีสิทธิ์/consent และไม่หลอกว่าเป็นเหตุการณ์จริง; reference ใช้เพื่อวิเคราะห์ pattern
ไม่ copy เนื้อหา ลายเซ็นศิลปิน หรือ asset ที่ไม่มีสิทธิ์
