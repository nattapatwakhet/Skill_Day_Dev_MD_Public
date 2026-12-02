# Next.js Skill — App Router + TypeScript (เว็บที่ต้องติด SEO)

มาจาก [`code_skill.md`](./code_skill.md) — กลุ่ม **เว็บ frontend**
ชั้นภาษา: [`javascript_skill.md`](./javascript_skill.md) → [`react_skill.md`](./react_skill.md) → [`react_type_skill.md`](./react_type_skill.md) → **nextjs** (ไฟล์นี้)

> กฎ React/TS ทั้งหมด (naming `*_component.tsx`/`*_view.tsx`, import type, hex อยู่ `main_constant` ที่เดียว,
> lint → typecheck → build) **ใช้เหมือนเดิม** — ไฟล์นี้เก็บเฉพาะส่วนที่ Next.js ต่างจาก Vite SPA
> โปรเจกต์อ้างอิง: `day_dev/web/next_js/day_dev_company` (สร้าง 2026-10-01)

---

## ใช้เมื่อไหร่ / ไม่ใช้เมื่อไหร่

- **ใช้ Next.js** เมื่อหน้าเว็บต้องให้ Google ค้นเจอ (เว็บบริษัท ขายของ บทความ) เพราะ build เป็น HTML ที่มีเนื้อหาครบ (SSG)
- **ใช้ Vite SPA เดิม** สำหรับระบบหลังบ้าน/หน้าหลัง login ที่ไม่ต้อง SEO

## โครงสร้าง (แปลงกฎ React ของ workspace มาใช้กับ App Router)

```
src/app/[lang]/layout.tsx      root layout ต่อภาษา (<html lang>) + Header/Footer/CookieConsent
src/app/[lang]/**/page.tsx     บางที่สุด: generateMetadata + เรียก view
src/app/sitemap.ts robots.ts manifest.ts icon.png apple-icon.png favicon.ico
src/view/<domain>/*_view.tsx   page-level · src/view/layout/*_layout.tsx = Header/Footer
src/component/<domain>/*_component.tsx (+ .module.css คู่กัน)
src/constant/main_constant.ts  สี hex, palette light/dark, SiteInfo, NAV_ITEMS
src/language/th_language.ts    `export type Dictionary = typeof th` · en_language.ts: `const en: Dictionary`
src/util/                      language/seo/schema(JSON-LD)/form util
```

- สีใช้ CSS variables ที่ **สร้างจาก `lighttheme`/`darktheme` ใน main_constant** ผ่าน `ThemeStyle` component
  → CSS module เขียน `var(--color-primary)` เท่านั้น ห้ามมี hex (ตรวจด้วย `grep -rn '#[0-9a-fA-F]\{6\}' src/component src/view`)
- dictionary ภาษาอังกฤษ type ตามภาษาไทย → ลืมแปล key ไหน `tsc` ฟ้องทันที

## SEO checklist (ทำครบทุกหน้า)

- `generateMetadata` ต่อหน้า ผ่าน helper เดียว (`buildPageMetadata`) → title, description, canonical,
  `alternates.languages` (th/en/x-default), openGraph (locale + alternateLocale + รูป 1200×630), twitter card
- layout ตั้ง `metadataBase` จาก `NEXT_PUBLIC_SITE_URL` — **ต้องตั้งโดเมนจริงก่อน build production** ไม่งั้น canonical เป็น localhost
- `app/sitemap.ts` ใส่ `alternates.languages` ต่อ URL · `app/robots.ts` (ไม่ต้องใส่ `host`, Google ไม่ใช้)
- JSON-LD: Organization (layout), WebSite+FAQPage (home), SoftwareApplication (สินค้า), Service, BreadcrumbList
  — escape `<` เป็น `<` ตอน `JSON.stringify`; **ห้ามใส่ rating/review/ราคาที่ไม่จริง** (Google ลงโทษ)
- h1 เดียวต่อหน้า, alt ทุกรูป (รูปการ์ดที่มีชื่ออยู่แล้วใช้ `alt=""`), `next/image` + `priority` เฉพาะรูป hero
- ฟอนต์ไทยผ่าน `next/font/google` (Prompt + Noto Sans Thai) → self-host, ไม่กระตุก; body `line-height: 1.75` สำหรับสระ/วรรณยุกต์
- ตรวจจริงด้วย `curl` HTML แล้ว grep `<title>`, canonical, `hrefLang`, `application/ld+json`, นับ `<h1`

## Gotcha ที่เจอจริง

### 1. สองภาษาแบบ root layout ต่อ locale — ปุ่มเปลี่ยนภาษาต้องเป็น `<a>` ไม่ใช่ `<Link>`
`/th` กับ `/en` ใช้ root layout คนละตัว (`<html lang>` ต่างกัน) ถ้ากด `<Link>` Next จะ render root layout ใหม่ฝั่ง client
→ **inline `<script>` (ตั้งธีมก่อน paint) ไม่ถูกรัน** → `data-theme` หาย ธีมเด้งกลับสว่าง และ console ขึ้น
"Encountered a script tag while rendering React component" — แก้: ปุ่มเปลี่ยนภาษาใช้ `<a href>` ให้โหลดทั้งหน้า
(ลิงก์ภายในภาษาเดียวกันยังใช้ `<Link>` ได้ปกติ)

### 2. ธีมมืด/สว่างไม่ให้กระพริบ และไม่ hydration mismatch
- inline script ใน `<head>` อ่าน localStorage → ไม่มีค่าใช้ `prefers-color-scheme` → set `data-theme` บน `<html>` + `suppressHydrationWarning`
- CSS fallback `@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){...}}` สำหรับคนปิด JS
- ปุ่มสลับธีม **ไม่ใช้ React state**: อ่าน/เขียน attribute ตรงๆ และให้ CSS เลือกไอคอนจาก `[data-theme]`
  (server ไม่รู้ธีมของผู้ชม ถ้าเก็บใน state จะ mismatch)
- โลโก้สีกรมท่าบนพื้นมืดอ่านไม่ออก → palette มี `logobackdrop` (โปร่งใสใน light, ชิปขาวใน dark)

### 3. อ่าน localStorage ใน client component → `useSyncExternalStore`
เช่น cookie consent: `getServerSnapshot` คืนค่า `"server"` แล้ว render `null` → banner ไม่กระพริบสำหรับคนที่เลือกแล้ว
และไม่ต้อง `setState` ใน `useEffect` (ผิดกฎ `react-hooks/set-state-in-effect`)

### 4. PDPA cookie banner
ปุ่ม "ยอมรับ"/"ไม่ยอมรับ" น้ำหนักเท่ากัน · GA โหลดผ่าน `next/script` **หลังกดยอมรับเท่านั้น** และเฉพาะเมื่อมี `NEXT_PUBLIC_GA_ID`
· มีลิงก์ "ตั้งค่าคุกกี้" ท้ายเว็บให้ถอนความยินยอมได้ · หน้า `/privacy` ต้องมีเมื่อมีฟอร์มเก็บข้อมูล

### 5. เว็บ static ยังไม่มี backend → ฟอร์มติดต่อใช้ mailto
อ่านค่า uncontrolled ผ่าน `FormData` ตอน submit (Thai IME ลื่น, ไม่ re-render ทุกตัวอักษร) → validate → `mailto:` พร้อม subject/body
แยก builder ไว้ใน util จุดเดียว เพื่อเปลี่ยนเป็น POST API ทีหลัง · **อย่าทดสอบกด submit จริงใน browser pane** เพราะจะเปิดแอป Mail ในเครื่อง user

### 6. Header โปร่งใสทับ hero เฉพาะหน้าแรก
client wrapper (`header_shell_component`) ใช้ `usePathname()` ตั้ง `data-overlay` และเขียน `data-scrolled` ลง DOM ตรงๆ
ใน scroll listener (ไม่ setState → ไม่ re-render ตอนเลื่อน) · overlay ใช้ `position: fixed` + hero `padding-top: var(--header-height)`
· ธีมมืดต้องคงพื้นหลังโปร่งแสงไว้ ไม่งั้นตัวหนังสือสีอ่อนจมในภาพกลางวัน

### 7. Route อื่นๆ
- `/` → `/th` ใช้ `redirects()` ใน `next.config.ts` (ไม่ต้องมี root page)
- `[lang]` ใส่ `dynamicParams = false` + `generateStaticParams` → path ภาษาที่ไม่รู้จักได้ 404
- 404 ภายในภาษา: `app/[lang]/[...rest]/page.tsx` เรียก `notFound()` · `not-found.tsx` ไม่ได้รับ params → อ่าน locale จาก `usePathname()`
- `<html data-scroll-behavior="smooth">` เมื่อใช้ `scroll-behavior: smooth` (Next 16 เตือนถ้าไม่ใส่)

## Docker

service `day_dev_company` (node:24, พอร์ต 3006) mount `/app/node_modules` **และ** `/app/.next` เป็น anonymous volume
(กัน native binary/บิลด์ของ host ชน container) · คำสั่ง `next dev -H 0.0.0.0 -p 3006` (Next ใช้ `-H/-p` ไม่ใช่ `--host` ของ Vite)

## Required checks

`npm run lint` → `npm run typecheck` → `npm run build` (ตาราง route ต้องเป็น ● SSG ทุกหน้าเนื้อหา) → เปิด browser ตรวจ light/dark, มือถือ 375px, เปลี่ยนภาษา, console ไม่มี error
