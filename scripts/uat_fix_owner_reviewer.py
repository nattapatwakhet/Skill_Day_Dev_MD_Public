"""รอบ 16: ฝ่าย/สาขา/หน่วย/ทั้งหมด + เจ้าของงานบรรทัดเดียวกัน (แก้บนไฟล์ปัจจุบันของ user) + ผู้ทบทวน → รับรอง"""
import copy, glob, os, sys
import docx

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src, "*.docx"))):
    d = docx.Document(f)
    P = d.paragraphs
    unit = [p for p in P if p.text.startswith("ฝ่าย/สาขา/หน่วย")][0]
    owner = [p for p in P if p.text.startswith("เจ้าของงาน")]
    if owner:  # ไฟล์ Camera: user แยกเป็นย่อหน้า → รวมกลับมาต่อท้ายบรรทัดฝ่าย
        val = owner[0].runs[-1].text
        owner[0]._p.getparent().remove(owner[0]._p)
        lab = copy.deepcopy(unit.runs[1]._r)   # \t: (ตัวหนา)
        v = copy.deepcopy(unit.runs[-1]._r)    # ค่า (ตัวปกติ)
        unit._p.append(lab); unit._p.append(v)
        unit.runs[-2].text = "\tเจ้าของงาน : "
        unit.runs[-1].text = val
    r = unit.runs
    k = [i for i, x in enumerate(r) if x.text.startswith("\t:")][0]
    r[0].text = "ฝ่าย/สาขา/หน่วย/ทั้งหมด"
    for x in r[1:k]:
        x._r.getparent().remove(x._r)
    rv = [p for p in d.paragraphs if p.text.startswith("ผู้ทบทวน")]
    assert len(rv) == 1 and rv[0].runs[0].text == "ผู้ทบทวน", f
    rv[0].runs[0].text = "ผู้รับรอง"
    d.save(os.path.join(out, os.path.basename(f)))
