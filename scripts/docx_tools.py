#!/usr/bin/env python3
"""เครื่องมือแก้ข้อความ .docx แบบคงรูปแบบ run (ตัวหนา/ฟอนต์) — ใช้กับรายงาน/วาระการประชุม

ใช้เป็น module:  from docx_tools import iter_paras, replace_in_para, re_in_para
ใช้เป็น CLI:
  python docx_tools.py dump <ไฟล์.docx>                       # พิมพ์ "เลขย่อหน้า ข้อความ" (เลขนี้ใช้กับการแก้แบบระบุย่อหน้า)
  python docx_tools.py replace <ไฟล์.docx> <เก่า> <ใหม่> <จำนวนที่คาด>   # แก้ทั้งไฟล์ ถ้านับได้ไม่ตรงจะยกเลิก ไม่บันทึก

กฎ (เรียนรู้ 2026-10-02):
- replace เป็นแบบ one-pass: ไม่วนไม่จบเมื่อข้อความใหม่มีข้อความเก่าอยู่ข้างใน (เช่น "ฝ่าย" -> "ฝ่ายการตลาด")
- ข้อความเดียวกันอาจถูกในคนหนึ่ง ผิดในอีกคน -> ใช้ dump หาเลขย่อหน้าแล้วแก้เฉพาะย่อหน้า
- สำรองไฟล์ก่อน, ลองกับสำเนาก่อน, เทียบข้อความไฟล์จริงกับสำเนาหลังแก้"""
import re, sys
from docx import Document

def iter_paras(doc):
    """ย่อหน้าทั้งเอกสาร: body -> ตาราง -> header/footer (ลำดับคงที่ ใช้เป็นเลขอ้างอิงได้)"""
    for p in doc.paragraphs: yield p
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                for p in c.paragraphs: yield p
    for s in doc.sections:
        for part in (s.header, s.footer):
            for p in part.paragraphs: yield p

def replace_in_para(p, old, new):
    """แทน old ด้วย new ข้าม run ได้ คงรูปแบบ run แรก; one-pass คืนจำนวนที่แทน"""
    if old == '':
        raise ValueError('old text must not be empty')
    count = 0; start = 0
    while True:
        runs = p.runs; full = ''.join(r.text for r in runs); i = full.find(old, start)
        if i < 0: return count
        j = i + len(old); pos = 0; first = True
        for r in runs:
            a, b = pos, pos + len(r.text); pos = b
            if b <= i or a >= j: continue
            s = max(i, a) - a; e = min(j, b) - a
            if first: r.text = r.text[:s] + new + r.text[e:]; first = False
            else: r.text = r.text[:s] + r.text[e:]
        count += 1; start = i + len(new)

def re_in_para(p, pat, repl, limit=50):
    """regex บนข้อความทั้งย่อหน้า (รวม \\n จาก <w:br/>) แล้วแทนแบบคง run"""
    n = 0
    while n < limit:
        m = re.search(pat, p.text)
        if not m: return n
        new = m.expand(repl)
        if new == m.group(0) or replace_in_para(p, m.group(0), new) == 0: return n
        n += 1
    raise RuntimeError('regex loop')

if __name__ == '__main__':
    cmd, path = sys.argv[1], sys.argv[2]
    d = Document(path)
    if cmd == 'dump':
        for i, p in enumerate(iter_paras(d)):
            if p.text.strip(): print(i, p.text)
    elif cmd == 'replace':
        old, new, expect = sys.argv[3], sys.argv[4], int(sys.argv[5])
        n = sum(replace_in_para(p, old, new) for p in iter_paras(d))
        if n != expect: sys.exit(f'ABORT: พบ {n} ไม่ตรงกับที่คาด {expect} (ไม่บันทึก)')
        d.save(path); print('replaced', n)
