#!/usr/bin/env python3
"""ดึงข้อความทุกไฟล์ docx/pptx/pdf/xlsx/doc ในโฟลเดอร์ (read-only) -> <out>/*.txt + manifest.json

ใช้: python office_extract_text.py <โฟลเดอร์ต้นทาง> <โฟลเดอร์ผลลัพธ์>
ต้องมี python-docx, python-pptx, pypdf, openpyxl (venv) ; .doc ใช้ textutil ของ macOS
ข้ามไฟล์ล็อก ~$ และ .DS_Store; error รายไฟล์ลงใน manifest (ไม่หยุดทั้งชุด)
ใช้ใน meeting_report_skill.md (อ่านทุกไฟล์ในโฟลเดอร์ประชุม)"""
import hashlib, json, os, sys
from docx import Document
from pptx import Presentation
from pypdf import PdfReader
ROOT = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
manifest=[]
output_names={}
def docx_text(p):
    d=Document(p); lines=[]
    for block in d.element.body.iterchildren():
        tag=block.tag.split('}')[1]
        if tag=='p':
            t=''.join(x.text or '' for x in block.iter() if x.tag.endswith('}t'))
            lines.append(t)
        elif tag=='tbl':
            for row in block.iter():
                if row.tag.endswith('}tr'):
                    cells=[]
                    for c in row:
                        if c.tag.endswith('}tc'):
                            cells.append(' '.join(''.join(x.text or '' for x in pp.iter() if x.tag.endswith('}t')) for pp in c.iter() if pp.tag.endswith('}p')).strip())
                    lines.append(' | '.join(cells))
    imgs=sum(1 for r in d.part.rels.values() if 'image' in r.reltype)
    return '\n'.join(lines), {'images':imgs,'sections':len(d.sections),'styles_used':sorted({p.style.name for p in d.paragraphs})[:30]}
def pptx_text(p):
    pr=Presentation(p); out=[]; pics=0
    for i,s in enumerate(pr.slides,1):
        out.append(f'--- slide {i} (layout: {s.slide_layout.name}) ---')
        for sh in s.shapes:
            if sh.shape_type==13: pics+=1
            if sh.has_text_frame:
                t=sh.text_frame.text.strip()
                if t: out.append(t)
            if getattr(sh,'has_table',False) and sh.has_table:
                for r in sh.table.rows: out.append(' | '.join(c.text.strip() for c in r.cells))
    return '\n'.join(out), {'slides':len(pr.slides),'pictures':pics,'w':pr.slide_width,'h':pr.slide_height}
def pdf_text(p):
    r=PdfReader(p); return '\n'.join(f'--- page {i+1} ---\n'+(pg.extract_text() or '') for i,pg in enumerate(r.pages)), {'pages':len(r.pages)}
for dp,dn,fn in os.walk(ROOT):
    for f in sorted(fn):
        full=os.path.join(dp,f); rel=os.path.relpath(full,ROOT); ext=f.rsplit('.',1)[-1].lower()
        entry={'path':rel,'ext':ext,'bytes':os.path.getsize(full)}
        if f.startswith('~$') or f=='.DS_Store': entry['skip']='lock/system'; manifest.append(entry); continue
        try:
            if ext=='docx': t,m=docx_text(full)
            elif ext=='pptx': t,m=pptx_text(full)
            elif ext=='pdf': t,m=pdf_text(full)
            elif ext=='xlsx':
                import openpyxl; wb=openpyxl.load_workbook(full,data_only=True); out=[]
                for ws in wb.worksheets:
                    out.append(f'--- sheet {ws.title} ---')
                    for row in ws.iter_rows(values_only=True):
                        if any(c is not None for c in row): out.append(' | '.join('' if c is None else str(c) for c in row))
                t='\n'.join(out); m={'sheets':len(wb.worksheets)}
            elif ext=='doc':
                import subprocess; t=subprocess.run(['textutil','-convert','txt','-stdout',full],capture_output=True,text=True).stdout; m={}
            else: manifest.append(entry); continue
            entry.update(m); entry['chars']=len(t)
            fn_out=rel.replace(os.sep,'__')+'.txt'
            if fn_out in output_names and output_names[fn_out] != rel:
                stem, suffix = os.path.splitext(fn_out)
                digest = hashlib.sha256(rel.encode('utf-8')).hexdigest()[:8]
                fn_out = f'{stem}__{digest}{suffix}'
            output_names[fn_out] = rel
            entry['txt']=fn_out
            with open(os.path.join(OUT,fn_out),'w',encoding='utf-8') as output_file:
                output_file.write(t)
        except Exception as e:
            entry['error']=repr(e)[:200]
        manifest.append(entry); print(rel, entry.get('chars'), entry.get('error',''), flush=True)
with open(os.path.join(OUT,'manifest.json'),'w',encoding='utf-8') as manifest_file:
    json.dump(manifest, manifest_file, ensure_ascii=False, indent=1)
