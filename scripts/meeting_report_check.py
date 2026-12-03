#!/usr/bin/env python3
"""ตรวจรายงาน/วาระการประชุมฝ่ายพัฒนาระบบฯ (.docx) — read-only ไม่แก้ไฟล์

ใช้: python meeting_report_check.py <ไฟล์.docx> [...]
ต้องมี python-docx (pip install python-docx) — ดู meeting_report_skill.md

ตรวจ:
  - ชื่อวันไม่ตรงปฏิทิน ("วันพุธ ที่ 9 มกราคม พ.ศ. 2569")
  - วาระ 2/3 อ้างครั้งที่ไม่ใช่ครั้งก่อนหน้าหัวเอกสาร
  - ข้อความ placeholder จากแบบฟอร์ม ("เพิ่มฟังก์ชัน…… หน้า……")
  - เลขข้อในวาระ 4 กระโดด/ซ้ำ/ผิดชั้น ภายในแต่ละคน (4.x.y)
  - บรรทัดงานระดับ N.N.N ซ้ำกันในคนเดียว (หัวหมวดซ้ำได้ตามปกติ)
  - หัวเอกสารผิดประเภท (ไฟล์รายงานแต่หัวเป็น "วาระการประชุม")
  - ครั้งที่ N ไม่ตรงกับเดือน: หัวเอกสาร (ครั้งที่ N = เดือนที่ประชุม) และข้อความ "ครั้งที่ N/ปี ประจำเดือน X"
  - คำสะกดผิดที่พบบ่อย (ฟังก์ชั่น, แอพพลิเคชั่น, อัพเดท ...) และชื่อพนักงานสะกดผิด (ศรีวิมล → ศริวิมล)
    — เทียบทั้งคำ ไม่ใช่ substring: "ฟังก์ชันนำ" (ฟังก์ชัน+นำ) ไม่ใช่คำผิด
  - ตัวย่อเดือนขาดจุด ("ก.ย 2569") / ไม่เว้นวรรคก่อนปี ("พ.ย.2569")
  - ช่องว่างซ้ำกลางข้อความ (ยกเว้น "วาระที่␣␣N" ที่เป็นรูปแบบแม่แบบทุกเดือน และช่องว่างเยื้องหน้า/หลัง tab)
  - Shift+Enter (soft break) เหลือในไฟล์, Track Changes ค้าง, Comment, ข้อความซ่อน
"""
import datetime
import re
import sys

from docx import Document
from docx.oxml.ns import qn

TH_MONTHS = ['มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
             'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม']
TH_DAYS = ['วันจันทร์', 'วันอังคาร', 'วันพุธ', 'วันพฤหัสบดี', 'วันศุกร์', 'วันเสาร์', 'วันอาทิตย์']
ITEM = re.compile(r'^\s*(\d+(?:\.\d+)*)\.?\s+(\S.*)$')
PERSON = re.compile(r'^\s*4\.\d\.\d\s+(นาย|นาง|ว่าที่)')


def lines_of(path):
    doc = Document(path)
    out = []
    for p in doc.paragraphs:
        out.extend(p.text.split('\n'))
    return out


def check_dates(text):
    issues = []
    for m in re.finditer(r'(วัน\S+?)\s*ที่\s*(\d+)\s+(\S+)\s+พ\.ศ\.\s*(\d{4})', text):
        day, d, mon, yr = m.groups()
        if mon not in TH_MONTHS or day not in TH_DAYS:
            continue
        real = TH_DAYS[datetime.date(int(yr) - 543, TH_MONTHS.index(mon) + 1, int(d)).weekday()]
        if real != day:
            issues.append(f'ชื่อวันผิด: "{m.group(0)}" (จริงคือ{real})')
    return issues


def check_refs(text):
    head = re.search(r'ครั้งที่\s*(\d+)/(\d{4})', text)
    if not head:
        return []
    n, y = int(head.group(1)), int(head.group(2))
    prev = (n - 1, y) if n > 1 else (12, y - 1)
    issues = []
    for m in re.finditer(r'(รับรองรายงานการประชุม|สืบเนื่อง\S*การประชุม)ครั้งที่\s*(\d+)/(\d{4})', text):
        if (int(m.group(2)), int(m.group(3))) != prev:
            issues.append(f'{m.group(1)} อ้างครั้งที่ {m.group(2)}/{m.group(3)} แต่ครั้งก่อนคือ {prev[0]}/{prev[1]}')
    return issues


def check_title(path, lines):
    name = path.split('/')[-1]
    title = next((l.strip() for l in lines if l.strip()), '')
    if name.startswith('รายงาน') and title.startswith('วาระการประชุม'):
        return [f'หัวเอกสารเป็น "วาระการประชุม" แต่ไฟล์เป็นรายงาน']
    # ไม่ตรวจกลับด้าน: วาระรูปแบบเก่า (2568–ม.ค. 69) ใช้หัว "รายงานการประชุม" เป็นปกติ
    return []


def check_round_month(text):
    issues = []
    head = re.search(r'ครั้งที่\s*(\d+)/(\d{4})', text)
    header = '\n'.join(text.split('\n')[:12])  # วันที่ประชุมบนหัวเอกสารเท่านั้น
    date = re.search(r'วัน\S+?\s*ที่\s*\d+\s+(\S+)\s+(?:พ\.ศ\.\s*)?\d{4}', header)
    if head and date and date.group(1) in TH_MONTHS:
        if int(head.group(1)) != TH_MONTHS.index(date.group(1)) + 1:
            issues.append(f'หัวเอกสารครั้งที่ {head.group(1)}/{head.group(2)} แต่ประชุมเดือน{date.group(1)}')
    for m in re.finditer(r'ครั้งที่\s*(\d+)/(\d{4})\s*ประจำเดือน\s*(' + '|'.join(TH_MONTHS) + ')', text):
        if int(m.group(1)) != TH_MONTHS.index(m.group(3)) + 1:
            issues.append(f'ครั้งที่ไม่ตรงเดือน: "{m.group(0)}"')
    return issues


def check_items(lines):
    issues = []
    person, seen, last = None, set(), None
    for raw in lines:
        if PERSON.match(raw):
            person, seen, last = raw.strip()[:40], set(), None
            continue
        if person is None:
            continue
        if 'มอบหมายงาน' in raw:
            person = None
            continue
        m = ITEM.match(raw)
        if not m:
            continue
        num = [int(x) for x in m.group(1).split('.')]
        body = m.group(2).strip()
        if len(num) >= 3 and body in seen and len(body) > 8:
            issues.append(f'[{person}] บรรทัดซ้ำ: {m.group(1)} {body[:50]}')
        seen.add(body)
        if last is not None:
            ok = (len(num) == len(last) + 1 and num[:-1] == last and num[-1] == 1) or \
                 any(len(num) == k + 1 and num[:-1] == last[:k] and num[-1] == last[k] + 1
                     for k in range(len(last)))
            if not ok:
                issues.append(f'[{person}] เลขข้อไม่ต่อเนื่อง: {".".join(map(str, last))} → {m.group(1)} {body[:40]}')
        last = num
    return issues


TYPOS = {'ฟังก์ชั่น': 'ฟังก์ชัน', 'ฟังชั่น': 'ฟังก์ชัน', 'ฟังชัน': 'ฟังก์ชัน',
         'แอพพลิเคชั่น': 'แอปพลิเคชัน', 'แอปพลิเคชั่น': 'แอปพลิเคชัน', 'แอพพลิเคชัน': 'แอปพลิเคชัน',
         'อัพเดท': 'อัปเดต', 'อัพเดต': 'อัปเดต', 'อัปเดท': 'อัปเดต', 'ดาวน์โหลด์': 'ดาวน์โหลด',
         'อายุงงาน': 'อายุงาน', 'รายบุคล': 'รายบุคคล', 'ศรีวิมล': 'ศริวิมล'}
MONTH_ABBR = r'(?:ม\.ค|ก\.พ|มี\.ค|เม\.ย|พ\.ค|มิ\.ย|ก\.ค|ส\.ค|ก\.ย|ต\.ค|พ\.ย|ธ\.ค)'


def check_words(lines):
    issues = []
    for raw in lines:
        t = raw.strip()
        for bad, good in TYPOS.items():
            # รายบุคล ต้องไม่ใช่ส่วนหนึ่งของ รายบุคคล
            if re.search(re.escape(bad) + (r'(?!ค)' if bad == 'รายบุคล' else ''), t):
                issues.append(f'สะกดผิด "{bad}" → "{good}": {t[:50]}')
        if re.search(MONTH_ABBR + r'(?!\.)\s*\d', t):
            issues.append(f'ตัวย่อเดือนขาดจุด: {t[:50]}')
        if re.search(MONTH_ABBR + r'\.\d', t):
            issues.append(f'ไม่เว้นวรรคระหว่างเดือนกับปี ("พ.ย.2569" → "พ.ย. 2569"): {t[:50]}')
        body = re.sub(r'^วาระที่\s+\d+\s+', '', t)
        # ช่องว่างติด tab = จัดแนวคอลัมน์ (หัวผู้เข้าร่วม/ลงชื่อ) ไม่นับ — ดูเฉพาะข้อความในแต่ละช่องระหว่าง tab
        if any(re.search(r'\S  +\S', seg.strip()) for seg in body.split('\t')) \
                and not re.match(r'^(นาย|นาง|ว่าที่)\S*\s', t):
            issues.append(f'ช่องว่างซ้ำ: {t[:50]}')
    return issues


def check_structure(path):
    body = Document(path).element.body
    issues = []
    soft = sum(1 for b in body.iter(qn('w:br')) if b.get(qn('w:type')) in (None, 'textWrapping'))
    if soft:
        issues.append(f'มี Shift+Enter {soft} จุด → รัน docx_split_softbreaks.py')
    if body.findall('.//' + qn('w:ins')) or body.findall('.//' + qn('w:del')):
        issues.append('มี Track Changes ค้าง')
    if body.findall('.//' + qn('w:commentReference')):
        issues.append('มี Comment ค้าง')
    if any(r.find('.//' + qn('w:vanish')) is not None for r in body.iter(qn('w:r'))):
        issues.append('มีข้อความซ่อน')
    return issues


DEADLINE = re.compile(r'^\s*-\s*(เริ่มพัฒนา|ทดสอบ|เปิดใช้งาน|Draft|ภายในเดือน).*(ม\.ค\.|ก\.พ\.|มี\.ค\.|เม\.ย\.|พ\.ค\.|มิ\.ย\.|ก\.ค\.|ส\.ค\.|ก\.ย\.|ต\.ค\.|พ\.ย\.|ธ\.ค\.)\s*25\d\d')


def check_deadline_format(path):
    """บรรทัดกำหนดเวลา (มอบหมายงาน/วาระ 3) ต้องมีส่วนวันที่เป็น ตัวหนา+แดง EE0000+ขีดเส้นใต้ (user สั่ง 2026-11-05)"""
    issues = []
    for p in Document(path).paragraphs:
        if not DEADLINE.match(p.text):
            continue
        ok = any(r.text.strip() and r.bold and r.underline and r.font.color is not None
                 and r.font.color.type is not None and str(r.font.color.rgb) == 'EE0000' for r in p.runs)
        if not ok:
            issues.append(f'กำหนดเวลาไม่เป็นตัวหนาแดงขีดเส้นใต้: {p.text.strip()[:50]}')
    return issues


def main(paths):
    total = 0
    for path in paths:
        lines = lines_of(path)
        text = '\n'.join(lines)
        issues = check_title(path, lines) + check_dates(text) + check_refs(text) + check_round_month(text)
        if '……' in text or 'ฟังก์ชัน......' in text:
            issues.append('ยังมีข้อความ placeholder จากแบบฟอร์ม')
        issues += check_items(lines) + check_words(lines) + check_structure(path) + check_deadline_format(path)
        print(f'\n# {path.split("/")[-1]} — {len(issues)} จุด')
        for i in issues:
            print('  -', i)
        total += len(issues)
    print(f'\nรวม {total} จุด')


if __name__ == '__main__':
    main(sys.argv[1:])
