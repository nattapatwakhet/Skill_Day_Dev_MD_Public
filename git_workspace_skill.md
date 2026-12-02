# Git Workspace Skill

ใช้กับ workspace ที่มี root repository และ nested repositories หลายตัว โดยเป้าหมายคือรักษา ownership และ provenance

1. inventory `.git` roots, branch, upstream, ahead/behind, dirty/untracked และ remote ก่อนเขียน
2. root backup ต้องไม่ duplicate เนื้อหาของ nested repository; ลงทะเบียน path↔remote แยกต่างหาก
3. ตรวจ authored diff, generated/build/cache, file size, LFS need, secret และ mass deletion ก่อน stage
4. stage path ที่อยู่ใน scope แบบเจาะจง ห้ามใช้ `git add -A` เพื่อทำ status ให้สะอาดใน workspace ที่มีหลายงาน
5. ไม่ stash/reset/restore งานของ session อื่น; ใช้ `git diff` และ `git show HEAD:<path>` สำหรับอ่านของเดิม
6. commit แยก repository/หัวข้อ, fetch แล้วตรวจ divergence, push repository เจ้าของไฟล์ และ readback remote SHA
7. หลัง push รายงาน residual dirty/ahead/behind ตามจริง; clean status ไม่ใช่เงื่อนไขให้ลบของที่ provenance ไม่ชัด

ห้าม push credential หรือข้อมูลส่วนตัวไป public repository; private backup ก็ต้องยืนยัน visibility และอำนาจก่อนเสมอ
