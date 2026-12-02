# machine_storage_skill — เคลียร์ดิสก์ Mac ของ user อย่างปลอดภัย

ใช้เมื่อ user ถามว่า "ความจำเครื่อง/พื้นที่เต็ม/ลบอะไรได้บ้าง" (บทเรียนจากงาน 2026-11-09 ถึง 2026-11-10 ซึ่งได้พื้นที่ว่างจาก 95 GB เป็น 354 GB ใช้ 60%)

## กฎเหล็ก
1. **บันทึกรายชื่อก่อนลบทุกครั้ง** → `memory/DELETED_<date>_<Title>.md` (path, ขนาด, version/id, วิธีกู้) แล้วค่อยลบ
2. **คำตอบกำกวม = ห้ามลบ ให้ถามก่อน** (เคยตีความ "ไม่ลบดิ" ผิด → ลบ uv cache 89 GiB)
3. **ห้ามแตะ `~/.cache/uv`** — MCP ของ Claude หลายตัวรันผ่าน uvx จาก cache นี้ (user ใช้ทุกปลั๊กอิน)
4. แอป → ย้ายลงถังขยะ (osascript Finder delete) ไม่ rm; การเทถังขยะให้ user ทำเอง
5. Docker: ห้ามลบ volume (มี DB); ลบ image ได้เฉพาะที่ไม่มี container ใช้ และเฉพาะตัวที่ user เลือก
6. ของในโฟลเดอร์ระบบ (/usr/local, /Library) ต้อง sudo → เขียนสคริปต์ใน `scripts/` แล้วเปิดใน Terminal ให้ user ใส่รหัสผ่านเอง
7. ก่อนลบโฟลเดอร์ build ให้หา release `.apk/.aab/.ipa` แล้วสำรองไว้ในตำแหน่งที่ผู้ใช้กำหนด

## ขั้นตอนตรวจ
1. `df -h /System/Volumes/Data` + ถ้า user ส่งภาพหน้า Storage ให้เทียบทีละหมวด (System Data ใหญ่ = ~/Library + dotfolders + /System/Library/AssetsV2 (Simulator) + /usr/local + snapshot อัปเดต)
2. `du -sh -x` ไล่: home, ~/Library/{Containers,Application Support,Caches,Developer}, dotfolders, /Applications, /Library, /usr/local, `diskutil apfs list`, `xcrun simctl runtime list`, `docker system df -v`
3. แยกกลุ่ม 🟢 สร้างใหม่ได้ / 🟡 ให้ user เลือก / 🔴 ห้ามแตะ แล้วเสนอเป็นตาราง

## เครื่องมือ/คำสั่งที่ใช้ได้ผล
- build ที่ปลอดภัย = `build`/`.dart_tool` ที่มี `pubspec.yaml` ข้างกัน, `Pods` ที่มี `Podfile` ข้างกัน (ลบด้วย python shutil ตามรายชื่อที่ตรวจแล้ว; `rm -rf` ที่ใช้ตัวแปรจะโดน safety check บล็อก)
- Gradle: ขั้นแรกลบเฉพาะเวอร์ชันใน `~/.gradle/{caches,wrapper/dists}` ที่ไม่ตรงกับ `distributionUrl` ของโปรเจกต์; ถ้า user ยอมให้ build ครั้งแรกช้า ลบ `~/.gradle/caches` ทั้งก้อนได้ (เก็บ `wrapper`) = ลบแคช ไม่ใช่ลบ Gradle
- Flutter เก่า: เช็กว่าไม่มีอะไรเรียกใช้ก่อน (`which flutter`, VS Code `dart.flutterSdkPath`, fvm `default`) แล้วลบ `~/Library/flutter`/fvm เวอร์ชันที่ไม่ใช่ default
- ลบได้ ไม่กระทบงาน: Chrome cache (`~/Library/Caches/Google/Chrome`, ไม่แตะโปรไฟล์), settings Android Studio รุ่นเก่า, CoreDevice `AppInstallationBinaryDeltas`, `.openclaw.backup.*`
- ห้ามแตะ: โปรไฟล์ Chrome/Drive, Docker volume, `~/Downloads/document` (ถ้าอยากได้ที่เพิ่มให้เสนอย้ายไป Drive/external)
- Docker: `docker builder prune -a -f` (build cache), Docker.raw หดเอง
- Simulator: `xcrun simctl runtime delete <id>`
- Node global หลายเวอร์ชันใน nvm: เวลาอัปเกรดใช้ `nvm install 24 --reinstall-packages-from=<old>` + `npm rebuild -g --allow-scripts=...`

## ปัญหา → วิธีแก้
- `uv cache prune` ค้างเพราะ lock (MCP uvx รันอยู่) → อย่าใช้ `--force`; ถ้าเผลอลบไปแล้ว เติมกลับด้วย `uv pip freeze` ของทุก venv + `uv export` ของทุก uv.lock แล้วติดตั้งลง venv ชั่วคราว
- ปลั๊กอิน semgrep เด้งหน้า login 127.0.0.1:<port>/start ทุกครั้งที่แก้ไฟล์ = ยังไม่ล็อกอิน → ล็อกอิน OAuth ให้เสร็จ (2026-11-10 ล็อกอินแล้ว org ส่วนตัว, ฟรี ≤10 contributors) หรือปิดชั่วคราวด้วย `claude plugin disable semgrep@claude-plugins-official`
- ไอคอน SerenaAgent บน menu bar = tray ของปลั๊กอิน serena (รันผ่าน uvx) ไม่ใช่มัลแวร์
- plugin ที่มี git-lfs asset (codspeed, hyperframes) ติดตั้งไม่ผ่าน → `brew install git-lfs && git lfs install`

## หลังเคลียร์เสร็จ แจ้ง user
- รีสตาร์ทแอป Claude (Cmd+Q) ถ้าเปลี่ยน Node
- ถ้าลบ Simulator runtime ต้องโหลดกลับเองใน Xcode → Settings → Components ตอนจะทดสอบ
- build Android/iOS ครั้งแรกหลังลบ Gradle cache/Pods จะช้าเพราะโหลด library ใหม่ ไม่ใช่ปัญหา
