#!/usr/bin/env python3
"""เรียงเลขข้อวาระ 4 ใหม่ + ลบบรรทัดซ้ำใต้หัวข้อเดียวกัน ในรายงานประชุม .docx (แก้ไฟล์จริง — สำรองก่อนเสมอ)

ใช้: python meeting_report_renumber.py dry|apply <ไฟล์.docx> [...]
dry = แสดงสิ่งที่จะเปลี่ยนโดยไม่บันทึก; เลขข้อที่เป็นตัวหนาแยก run ยังคงรูปแบบเดิม
ดู meeting_report_skill.md"""
import re, sys
from docx import Document
ITEM=re.compile(r'^([\t ]*)(\d+(?:\.\d+)*)(\.?)(\s+)(\S.*)$')
PERSON=re.compile(r'^\s*4\.\d\.\d\s+(นาย|นาง|ว่าที่)')
def para_edit(p, edits):
    """edits: list of (start,end,new) on paragraph text (run concat); apply right-to-left"""
    for s,e,new in sorted(edits, key=lambda x:-x[0]):
        pos=0; first=True
        for r in p.runs:
            a,b=pos,pos+len(r.text); pos=b
            if b<=s and not (s==e==a):
                continue
            if a>=e and not (s==e and a==s and first): continue
            ss=max(s,a)-a; ee=min(e,b)-a
            if first: r.text=r.text[:ss]+new+r.text[ee:]; first=False
            else: r.text=r.text[:ss]+r.text[ee:]
def run(fpath, dry=False):
    d=Document(fpath); log=[]
    person=None
    for p in d.paragraphs:
        text=''.join(r.text for r in p.runs)
        lines=text.split('\n'); off=0; edits=[]
        for ln in lines:
            if PERSON.match(ln):
                person=ln.strip()[:30]; path=[]; child={}; seen_items={}
            elif person and 'มอบหมายงาน' in ln:
                person=None
            elif person:
                m=ITEM.match(ln)
                if m:
                    ind,num,dot,sp,body=m.groups()
                    depth=len(num.split('.'))
                    if depth-1>len(path): depth=len(path)+1
                    parent=tuple(path[:depth-1])
                    key=(parent,body.strip())
                    if depth>=2 and key in seen_items:
                        s=off-1 if off>0 else off; e=off+len(ln)+(0 if off>0 else 1)
                        edits.append((s,min(e,len(text)),'')); log.append(f'[{person}] ลบซ้ำ {num} {body[:40]}')
                        path=list(seen_items[key])          # ข้อย่อยถัดไปไปอยู่ใต้ข้อเดิม
                    else:
                        n=child.get(parent,0)+1; child[parent]=n
                        path=list(parent)+[n]; seen_items[key]=tuple(path)
                        newn='.'.join(map(str,path))
                        if newn!=num:
                            st=off+len(ind); edits.append((st,st+len(num),newn)); log.append(f'[{person}] {num} → {newn} {body[:40]}')
            off+=len(ln)+1
        if edits and not dry: para_edit(p,edits)
    if not dry: d.save(fpath)
    return log
if __name__=='__main__':
    for f in sys.argv[2:]:
        L=run(f, dry=sys.argv[1]=='dry'); print('#',f.split('/')[-1][:60],len(L))
        for l in L: print('  ',l)
