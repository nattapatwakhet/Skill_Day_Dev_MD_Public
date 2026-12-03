#!/usr/bin/env python3
"""แทน `งานที่ปฏิบัติ` ในวาระ 4 รายงานประชุม (docx) ทีละคน — คงรูปแบบ run เดิม (tab + เลขตัวหนา TH SarabunPSK)

ใช้: python meeting_report_fill_agenda4.py <src.docx> <dst.docx> <โฟลเดอร์ที่มี content.py>
content.py ต้องมี PEOPLE = {"4.1.1 ว่าที่ร้อยตรีวิทวัส": [("1.", "ชื่อระบบ"), ("1.1", "Front end ..."), ("1.1.1", "เพิ่มฟังก์ชัน..."), ...], ...}
- key = ข้อความต้นย่อหน้าหัวคน · ลบย่อหน้าระหว่าง "งานที่ปฏิบัติ" ถึง "มอบหมายงาน" (คงบรรทัดว่างก่อนมอบหมาย) แล้วสร้างใหม่จาก template
- ไม่แตะวาระ 1/2/3/5/6 และมอบหมายงาน · ลองกับสำเนาก่อน แล้วรัน meeting_report_check.py (ดู meeting_report_skill.md)
"""
import sys, copy, re
sys.path.insert(0, sys.argv[3])
from docx import Document
from docx.oxml.ns import qn
from content import PEOPLE
src, dst = sys.argv[1], sys.argv[2]
d = Document(src); body = d.element.body
IND = {1:'\t       ', 2:'\t              ', 3:'\t                     ', 4:'\t                     \t\t'}
def find_tpl():
    for p in d.paragraphs:
        rs = p.runs
        if len(rs) >= 6 and rs[0].text=='\t' and rs[2].text.startswith('\t   ') and rs[3].bold and not rs[0].bold:
            return p
tpl = find_tpl(); plain_rpr = tpl.runs[0]._r.find(qn('w:rPr')); bold_rpr = tpl.runs[3]._r.find(qn('w:rPr'))
def make_para(num, text):
    level = num.rstrip('.').count('.') + 1
    np_ = copy.deepcopy(tpl._p)
    for r in np_.findall(qn('w:r')): np_.remove(r)
    for c in list(np_):
        if c.tag != qn('w:pPr'): np_.remove(c)
    def add(t, bold):
        r = np_.makeelement(qn('w:r'), {})
        r.append(copy.deepcopy(bold_rpr if bold else plain_rpr))
        te = r.makeelement(qn('w:t'), {}); te.text = t; te.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        r.append(te); np_.append(r)
    add('\t',False); add('\t',False); add(IND[level],False); add(num,True); add(' '+text,False)
    return np_
paras = d.paragraphs
for key, lines in PEOPLE.items():
    idx = next(i for i,p in enumerate(paras) if p.text.strip().startswith(key))
    h = next(i for i in range(idx+1, len(paras)) if 'งานที่ปฏิบัติ' in paras[i].text)
    e = next(i for i in range(h+1, len(paras)) if 'มอบหมายงาน' in paras[i].text)
    hp = paras[h]
    # truncate header paragraph after 'งานที่ปฏิบัติ'
    acc=''; cut=None
    for j,r in enumerate(hp.runs):
        acc += r.text
        if 'งานที่ปฏิบัติ' in acc: cut=j; break
    for r in hp.runs[cut+1:]: r._r.getparent().remove(r._r)
    # delete between, keep trailing empty paragraph
    between = paras[h+1:e]
    keep_blank = between[-1] if between and not between[-1].text.strip() else None
    for p in between:
        if p is not keep_blank: p._p.getparent().remove(p._p)
    anchor = hp._p
    for num, text in lines:
        np_ = make_para(num, text); anchor.addnext(np_); anchor = np_
    paras = d.paragraphs
    print(key, 'lines', len(lines))
d.save(dst)
