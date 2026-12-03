"""ขั้นสุดท้ายของรายงานการประชุม: จัดโครงสร้าง + การแบ่งหน้าให้นิ่ง (ใช้ครั้งแรก รายงาน ต.ค. 69 ครั้งที่ 10)
usage: python docx_split_softbreaks.py <file.docx>   (แก้ไฟล์ในที่ — สำรองก่อนเสมอ, ปิด Word ก่อน)

1. แยกทุกบรรทัดที่ขึ้นด้วย Shift+Enter (soft break) เป็นย่อหน้าจริง (clone pPr เดิม, ข้อความไม่เปลี่ยน)
   — user ต้องการไม่มี soft break เหลือเลย รวมมอบหมายงาน/หัววาระ/บรรทัดเลขานุการ
2. บรรทัดว่างก่อน "มอบหมายงาน" = 1 ย่อหน้าว่างทุกคน
3. การแบ่งหน้า:
   - หัว "ภาพประกอบการประชุม..." = page_break_before (เดิมไม่มีตัวแบ่งหน้าจริง อาศัยเนื้อหาดันไป
     พอเนื้อหาสั้นลงหัวจะหล่นไปท้ายหน้าก่อน แยกจากรูป)
   - keep_with_next เฉพาะหัวข้อ: วาระที่ / 4.x ผลการปฏิบัติงาน / 4.x.x นาย|นาง|ว่าที่ (ห้ามจับแค่ "4.x" — ข้อย่อยอย่าง 4.1 ดูแลบัญชี ก็ขึ้นต้นแบบนี้) / งานที่ปฏิบัติ / มอบหมายงาน / ข้อหลัก "N." ในวาระ 4
   - ห้ามใส่ keep_with_next ข้อย่อย x.y ทุกข้อ — ผูกกันเป็นโซ่ยาว Word ย้ายทั้งก้อน (เคยเป็น 14 หน้า ลายเซ็นแตก)

หลังรัน: meeting_report_check.py + เทียบข้อความกับไฟล์สำรอง + export PDF ผ่าน Word ดูจำนวนหน้า/ท้ายหน้า
หมายเหตุ: docx_tools dump ไม่แสดงย่อหน้าว่าง แต่แสดงบรรทัดว่างจาก soft break → diff จะเห็นบรรทัดว่างหาย ทั้งที่หน้าตาเหมือนเดิม
"""
import sys, re, copy
import docx
from docx.oxml.ns import qn


def is_soft_break_run(r):
    brs = r.findall(qn('w:br'))
    return bool(brs) and all(b.get(qn('w:type')) in (None, 'textWrapping') for b in brs) and not r.findall(qn('w:t'))


def empty_like(p_el):
    new = copy.deepcopy(p_el)
    for c in list(new):
        if c.tag != qn('w:pPr'):
            new.remove(c)
    return new


def split_soft_breaks(d):
    n = 0
    for para in list(d.paragraphs):
        P = para._p
        if not any(is_soft_break_run(r) for r in P.findall(qn('w:r'))):
            continue
        cur = P
        for k in [k for k in P if k.tag != qn('w:pPr')]:
            if k.tag == qn('w:r') and is_soft_break_run(k):
                new = empty_like(P)
                cur.addnext(new)
                P.remove(k)
                cur = new
                continue
            if cur is not P:
                cur.append(k)
        n += 1
    return n


def one_blank_before_assignments(d):
    ps = d.paragraphs
    before = []
    for i, x in enumerate(ps):
        if not x.text.strip().startswith('มอบหมายงาน'):
            continue
        j, empties = i - 1, []
        while j >= 0 and ps[j].text.strip() == '' and not ps[j]._p.findall('.//' + qn('w:drawing')):
            empties.append(ps[j])
            j -= 1
        for e in empties[1:]:
            e._p.getparent().remove(e._p)
        if not empties:
            x._p.addprevious(empty_like(x._p))
        before.append(len(empties))
    return before


def stabilize_pagination(d):
    heads = items = 0
    in_agenda4 = False
    for para in d.paragraphs:
        t = para.text.strip()
        f = para.paragraph_format
        if t.startswith('ภาพประกอบการประชุม'):
            f.page_break_before = True
        if re.match(r'^(วาระที่|4\.\d ผลการปฏิบัติงาน|4\.\d\.\d (นาย|นาง|ว่าที่)|งานที่ปฏิบัติ$|มอบหมายงาน)', t):
            f.keep_with_next = True
            heads += 1
        if re.match(r'^วาระที่\s+4', t):
            in_agenda4 = True
        elif re.match(r'^วาระที่\s+5', t):
            in_agenda4 = False
        elif in_agenda4 and re.match(r'^\d+\. \S', t):
            f.keep_with_next = True
            items += 1
    return heads, items


if __name__ == '__main__':
    path = sys.argv[1]
    d = docx.Document(path)
    print('split paragraphs:', split_soft_breaks(d))
    print('blank lines before each มอบหมายงาน (before fix):', one_blank_before_assignments(d))
    print('keep_with_next headings, main items:', stabilize_pagination(d))
    d.save(path)
