# Flutter Skill

ใช้ skill นี้เมื่อแก้โค้ด Dart/Flutter โดยเฉพาะไฟล์ service, controller, database, และ widget layout

> **อ่าน [code_skill.md](./code_skill.md) ก่อนเสมอ** — มี naming convention (folder/file/identifier),
> scope rules, after-rename steps, type annotation หลักรวม, import หลักรวม
>
> **โครงสร้าง Flutter app (`lib/...`) + layer boundaries** ย้ายไปอยู่ที่
> [`project_structure_skill.md`](./project_structure_skill.md) → "โครงสร้าง Flutter app" — ดูที่นั่นว่าวางไฟล์ folder ไหน
>
> ไฟล์นี้เก็บเฉพาะ **กฎ/ syntax เฉพาะ Dart + Flutter + GetX**
>
> ที่เกี่ยวข้อง (ของกลางทุกภาษา): **ออกแบบ UI** → [`frontend_design_skill.md`](./frontend_design_skill.md) (หลักดีไซน์สากล ใช้กับ widget ได้) ·
> **เทส** → ใช้ `flutter test` / widget test (ดู Required Checks ท้ายไฟล์) ไม่ใช่ `webapp_testing` (อันนั้นเว็บ);
> ถ้า user สั่ง "test app" หรือขอทดสอบ user journey จริงบน Android/iOS → ใช้ [`maestro_testing_skill.md`](./maestro_testing_skill.md) เพิ่ม (E2E ไม่แทน unit/widget)

---

## Dart Type Annotation Rules

```dart
// ✓ Correct
final int count = items.length;
final bool isdesktop = constraints.maxWidth >= 1024;
final String firstpath = '/home';
Widget buildCard(BuildContext context) { ... }
AppTheme createAppTheme(ThemeModeType thememode) { ... }

// ✗ Wrong
final count = items.length;
```

ทุก `Future` ต้องมี generic type:

```dart
// ✓ Correct
Future<void> loadData() async { ... }
Future<UserModel?> fetchUser(String id) async { ... }

// ✗ Wrong
Future loadData() async { ... }
```

---

## Variable Rules

- ห้ามใช้ `var`
- ไม่ reassign → `final Type name`
- reassign → `Type name`
- `const` เฉพาะ compile-time constants
- ห้ามเขียน `final name = ...` โดยไม่มี type
- `late` เฉพาะ field ที่จะ assign ก่อนใช้งานแน่นอน

---

## Future, Return, และ Try/Catch

- Wrap `Future<void>` และ `void` ด้วย `try { ... } catch (error) { ... }`
- `Future<T>` ต้อง return valid value ทุก path
- return type เป็น nullable และ error เกิด → return `null`
- ห้ามสร้าง fake error model (`model3error`) ใช้ `null` แทน
- เพิ่ม `return;` ท้าย `Future<void>`/`void` เมื่อไม่มีงานเหลือ
- ถ้า `await someFuture().catchError(...)` ทำให้ fallback return type เสี่ยงไม่ตรง `Future<T>` ให้เปลี่ยนเป็น
  `try/catch` รอบ `await` และให้ฟังก์ชันต้นทางจัดการ runtime error ตาม contract เอง
- อย่าต่อ string วันที่ด้วย `${year}-${month}-${day}` เองถ้า parser ต้องการ `yyyy-MM-dd`; ใช้ formatter/string ที่เติมศูนย์แล้ว
- ห้ามทำ lifecycle override เป็น `void async` (เช่น `initState`, `onReady`) — ให้ override เป็น `void` ตาม framework
  แล้วเรียก `unawaited(loadData())` ไปยัง helper ที่ return `Future<void>` แทน

---

## Service and Controller Responsibility

- Services → เรียก API, return results
- Controllers → manage screen flow, dialogs, local cache, shared preferences
- ห้าม show Flutter dialog จาก service class
- ห้าม read/write SQLite จาก views
- ห้ามเขียน API URL strings ตรงๆ ใน controller/view → ใช้ `RouteServiceConstant`
- ใช้ shared preference keys จาก `SharedPreferencesDatabase`
- ถ้า MainService handle empty/null แล้ว controller ไม่ต้อง check ซ้ำ
- Controller ควร check แค่ `null`, `error1`, และ concrete result types ที่ต้องการ
- ถ้า service return `dynamic` controller ต้อง handle ทุก type:
  `StatusAndMessageModel`, `LoginModel`, `Map<String, dynamic>`, `List`, raw JWT `String`

---

## MainService Rules

- Handle empty response: `null`, `[]`, `{}`, empty string, `'null'`
- Response เป็น `List` → parse เป็น model list
- Response เป็น `Map` → parse เป็น model
- Response เป็น raw value (เช่น JWT string) → return raw value ไม่ใช่ `error1`
- ห้าม decode full JWT ใน service ถ้า controller ต้องการ payload
- `status: 0` = GET, `status: 1` = POST, `status: 2` = PUT
- `statusencode: true` เฉพาะตอน query values ต้อง base64 encode
- `statuspostencodeget` เฉพาะตอน POST response ต้องผ่าน GET decode path
- Login → prefer return raw API response ให้ controller จัดการ
- PrintUtil metadata ต้องครบทุก call

---

## Service → controller workflow

1. Route/endpoint อยู่ใน constant/config กลาง; controller ไม่ประกอบ URL เอง
2. Domain service เลือก route, parser และ HTTP options แล้วคืนผล; dialog/navigation/reactive state อยู่ controller
3. List controller สร้าง typed filter และแยก no-data/error/paged-result/typed-list ตาม response contract ก่อน update state
4. Form flow: validate → confirm → snapshot form → payload/FormData → loading → await service → result dialog → refresh source state
5. Multipart key และ JSON-string field ต้องตรง backend; ให้ Dio สร้าง multipart boundary เอง
6. กัน submit ซ้ำ, clear error ก่อน request และคืน loading state ใน `finally`
7. หลัง `await` ต้องอ่าน context ใหม่และ guard null/mounted ก่อน dialog/navigation
8. หลัง mutation สำเร็จให้ refresh controller/state ที่ UI อ่านจริง

ใช้โค้ดเดิมเป็น baseline แต่ไม่คัดลอก `dynamic`, duplicated branches, nested try/catch, force unwrap หรือ dead code โดยอัตโนมัติ

## Login Flow

- `postLogIn` → return raw result จาก MainService ไม่สร้าง fake error, return `dynamic`
- login controller ต้อง handle:
  - `null` หรือ `error1` → show login fail dialog
  - `StatusAndMessageModel` → show matching status dialog
  - `Map` with `ID_personnel` → login success
  - `Map` with `status` → show status dialog
  - `LoginModel` → login success
  - JWT string → split by `.`, decode payload, สร้าง LoginModel
- หลัง login success: save `SharedPreferencesDatabase.personnelid`, check SQLite ก่อน ถ้าข้อมูลเก่าค่อยเรียก API
- ห้าม pass `BuildContext` ข้าม async gap → re-read `Get.overlayContext ?? Get.context` ใน helper

---

## GetX Controller Rules

- ใช้ `Get.find`, `Get.context`, `Get.overlayContext`, `Rx`, `Rxn`, `.value` ได้
- `final Rxn<Model>` สำหรับ reactive nullable model ที่ไม่ reassign
- หลัง `await` → get fresh context จาก `Get.overlayContext ?? Get.context`
- Close loading dialog: `if (Get.isDialogOpen == true) { Get.back(); }`
- Fire-and-forget → ใช้ `unawaited(...)` และ import `dart:async`
- native permission sheet อาจส่ง lifecycle `resumed` ระหว่าง initial permission chain; ถ้า resume handler เปิด dialog,
  navigation หรือโหลดข้อมูล ให้เริ่ม observer/เปิด gate หลัง permission chain จบ และ `await` งานที่ต้องเรียงลำดับ
- navigation ที่เริ่มจาก tap ต้องมี re-entry/single-flight guard กัน route ซ้อนระหว่าง transition
- ถ้า route ชนิดเดียวกันเปิดใหม่ได้ขณะ route เก่ากำลัง dispose ห้ามใช้ dependency key เดียวร่วมกับ `force delete`;
  ใช้ tag ไม่ซ้ำต่อ route และส่ง tag เดียวกันเข้า binding กับ `Get.find` เพื่อให้แต่ละ route ลบได้เฉพาะ controller ของตัวเอง

## Reactive validation และ async refresh

- validator ต้องเป็น pure function: คืน error text หรือ `null` เท่านั้น ห้ามเขียน Rx, เรียก `setState` หรือทำ side effect
  เพราะ framework อาจเรียก validator ระหว่าง build แล้วเกิด `setState() or markNeedsBuild() called during build`
- อัปเดต validation state ผ่าน `onChanged`, การเลือก/ล้างค่า และ boundary ก่อน submit; ตอน submit ให้ validate ก่อนแล้วค่อย sync state
- API refresh ที่อาจมาจาก start/resume/tap พร้อมกันให้ใช้ shared in-flight Future หรือ request identity แทน loading bool แล้ว return
  เพื่อให้ caller รอผลเดียวกันและไม่ยิง request ซ้อน
- periodic refresh ต้องคำนวณ TTL ที่เหลือ, cancel timer ตอน background, ตรวจ permission/cache ใหม่ตอน resume และ cancel timer เดิมก่อนสร้างใหม่
- resume flow ที่มี auth/token check ต้องตรวจ session ก่อน API อื่น และหยุด downstream flow ทันทีถ้า session ถูกล้างระหว่างตรวจ

## Remote image ที่ URL เดิมถูกเขียนทับ

- หลัง upload สำเร็จให้แยก data refresh ออกจาก image-cache invalidation; ถ้า server คืน URL เดิม ให้ evict/l้าง cache เก่า
  และเพิ่ม revision/key ที่เปลี่ยนเมื่อรูปเปลี่ยนเพื่อบังคับ widget โหลดใหม่
- อย่าแก้ HTTP header หรือ parser จากอาการรูปเก่าจนกว่าจะยืนยัน upload result, response และ cache layer แยกกัน

---

## PrintUtil Rules

- ห้ามใช้ `print(...)` → ใช้ `PrintUtil().printDebug(...)` เท่านั้น
- ทุก `printDebug` ต้องมี: `class1`, `funsion1`, `statuserror`
- `statuserror: true` → errors และ catch blocks
- `statuserror: false` → normal logs
- ห้ามเขียน `funsion1: 'unknown'`

---

## Widget Layout Rules

- `Row` ต้องมี: `mainAxisAlignment`, `crossAxisAlignment`, `mainAxisSize`
- `Column` ต้องมี: `mainAxisAlignment`, `crossAxisAlignment`, `mainAxisSize`
- `Stack` ต้องมี: `alignment`, `clipBehavior`, `fit`
- `SingleChildScrollView` ต้องมี: `scrollDirection`, `physics`, `clipBehavior`
- ถ้า widget มีค่าแล้ว ห้ามเปลี่ยน → fill แค่ที่หายไป
- ใช้ widget จาก `lib/component/widget` ก่อนสร้างใหม่

---

## View Rules

- Views → `lib/view/<domain>/<name>_view.dart`
- Views เป็น screen-level → compose widgets, เรียก controllers
- Business logic → ย้ายเข้า controller
- ห้าม read/write SQLite จาก views

---

## Database และ SQFlite Rules

- `whereData` → ใช้ column constants จริงๆ ไม่ใช่ user values
- `whereArgs` → ต้องใส่ทุก filter value
- สร้าง table ด้วย `CREATE TABLE IF NOT EXISTS`
- เพิ่ม column หลังตรวจว่ายังไม่มีก่อน
- ห้าม build SQL insert ด้วย string concatenation
- ใช้ `Batch.insert`, `insert`, หรือ parameter binding
- ตาราง cache ที่ key ทางธุรกิจซ้ำได้ง่ายควร dedupe ตอนอ่าน และใช้ upsert/delete-then-insert ใน transaction ตอนเขียน
  ไม่ปล่อย insert ซ้ำจน downstream state แสดงผลผิด
- เมื่อเพิ่ม model field ใหม่ที่เก็บ local ต้อง update ทั้ง: model mapping, column constants, table SQL, column check/add logic, insert/update mapping

---

## Model Rules

- เก็บ parsing ไว้ใน model class: `fromMap`, `toMap`, `fromJson`, `toJson`
- ห้าม parse model fields ใน views
- ใช้ nullable return values แทน fake error model instances
- Preserve existing field names ถ้า API keys ขึ้นอยู่กับมัน

---

## Legacy Model/Class Name Compatibility

- Run analyzer หรือ `rg` หาชื่อเดิมที่ยังอ้างอยู่
- หลัง rename class/file/import แล้ว ให้ค้น `toString()`, log/debug string, route/debug label ที่ยังพิมพ์ชื่อ class เดิมด้วย
- ถ้า model/state/service ถูกแยกตาม domain ให้จัด folder ตาม domain จริง และให้ class/file/import/caller ใช้ชื่อเดียวกันโดยตรง
- ห้าม `typedef` alias → rename caller ไปใช้ class จริง:

```dart
// old → current
HolidayModel holiday → HolidayTimeAttendanceModel holiday
```

- ถ้า old code ต้องการ static namespace → ทำ compatibility class:

```dart
class ThailandLatitudeLongitudeJson {
  static const String name = LatitudeLongitudeThailandMap.name;
  static const List thailandlatitudelongitude =
      LatitudeLongitudeThailandMap.thailandlatitudelongitude;
}
```

- ถ้า old code import path ผิดที่ใช้กันแพร่หลาย → ทำ shim file:

```dart
export 'time_work_time_attendance_model.dart';
```

- ห้ามทำ `class PrintUtill extends PrintUtil {}` → update call sites ตรงๆ

---

## Import Rules

- ใช้ package import: `package:<appname>/...`
- ห้ามใช้ relative path ข้าม folder เช่น `../../service/main_service.dart`
- ต้องมี `.dart` extension เสมอ

```dart
// ✗ Wrong
import '../../component/widget/main_button_widget_component.dart';

// ✓ Correct
import 'package:<appname>/component/widget/main_button_widget_component.dart';
```

- ห้าม import จาก `lib/old/**` ถ้า user ไม่อนุญาต
- ลบ unused imports หลังแก้
- Import boundaries:
  - controllers → services, models, database, components, utilities
  - services → constants, MainService, models, utilities
  - models → ห้าม import controller/service
  - views → controllers, bindings, components, constants, models

---

## GetX/Obx timing เพิ่มเติม

- ห้าม set `.value` ของ Rx/Rxn จากใน `build()`/`Obx` โดยตรง ถ้าต้อง sync ค่าเริ่มต้นจาก route/selected page
  ให้ guard ก่อน แล้วค่อย `WidgetsBinding.instance.addPostFrameCallback(...)`
- callback ที่เลื่อนด้วย `addPostFrameCallback` ต้อง guard ซ้ำข้างในด้วย เพราะ build อาจถูกเรียกหลายรอบก่อน callback ทำงาน

## Dio/FormData multipart

- ถ้าส่งรูป/ไฟล์จาก Flutter ไป backend ให้ใช้ `FormData` และตั้ง flag multipart ของ service ให้ชัดเจน
- ห้าม fix header `Content-Type: multipart/form-data` เอง ให้ลบ `Content-Type` เดิมเพื่อให้ Dio ใส่ boundary ให้เอง
- ถ้า backend อ่าน `filter`/`data` เป็น JSON string ให้ส่ง `filter: jsonEncode({...})`, `data: jsonEncode({...})`
  ไม่ส่ง bracket fields เว้นแต่ backend รองรับ array form fields ชัดเจน
- ถ้า backend อ่าน multipart ผ่าน POST body เท่านั้น ให้ยิง `POST` ไป action ที่รองรับแทน multipart `PUT`
- file key ต้องตรง backend และเวลา debug ให้ log `formdata.fields`/`formdata.files` ผ่าน logger ของโปรเจค

## UI/platform patterns

- ถ้าต้องการ widget สี่เหลี่ยมจัตุรัส responsive ให้คำนวณ `width` และ `height` จากค่าเดียวกัน
  เช่น width helper เดียวกัน หรือ `AspectRatio(aspectRatio: 1)` ไม่ใช้ width/height helper คนละฐาน
- Map/location flow ต้อง set loading flags แล้ว `return` ในทุกทางที่ service/permission ไม่พร้อม, async load เสร็จต้อง rebuild
  ด้วย `if (mounted) setState(() {})`, และ cancel timer เดิมก่อนสร้างใหม่ เพื่อไม่ให้ loading overlay ทับ map ค้าง
- เปิด deep link ไปแอปอื่นก่อนด้วย `launchUrl(..., LaunchMode.externalApplication)` ถ้าเปิดไม่ได้ให้ fallback ไป store URL ตาม platform
- สีควรอยู่ใน constant กลางที่เดียวและจัดกลุ่มอ่านง่าย รวม alias ซ้ำ/แก้ typo และใน Flutter รุ่นใหม่ใช้ `withValues(...)`
  แทน `withOpacity(...)` เมื่อแก้บล็อกสี
- Android TV launcher/banner image ใช้ `banner.png` ขนาดมาตรฐาน `320 x 180 px` อัตราส่วน 16:9
  วางใน Android resource folder ที่โปรเจคใช้ เช่น `android/app/src/main/res/drawable/banner.png`

---

## Required Checks หลังแก้ไข

- Run `dart format` บนไฟล์ที่แก้
- Run `dart analyze` สำหรับ scope ที่แก้
- ตรวจให้แน่ใจว่าไม่มี:
  - `print(`
  - bare `Future` ไม่มี generic type
  - `var name =`
  - `final name =` ไม่มี explicit type
  - `model3error`
  - unwanted imports จาก `lib/old/**`
  - `funsion1: 'unknown'`
  - `PrintUtil().printDebug` ขาด `class1`, `funsion1`, หรือ `statuserror`
- สรุปสั้นๆ: แก้อะไร, `dart format` ผ่านไหม, `dart analyze` ผ่านไหม
