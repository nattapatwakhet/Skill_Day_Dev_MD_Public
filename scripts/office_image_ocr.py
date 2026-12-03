#!/usr/bin/env python3
"""OCR รูปทั้งหมดในโฟลเดอร์ (รูปที่ฝังใน docx/pptx + jpg/png) ด้วย tesseract tha+eng (read-only ต่อต้นทาง)

ใช้: python office_image_ocr.py <โฟลเดอร์ต้นทาง> <workdir> [จำนวน process=8]
ผลลัพธ์ใน workdir:
  img/<md5>.<ext>   รูปไม่ซ้ำ (ข้ามรูปเล็กกว่า 200x120 = ไอคอน)
  img_map.json      md5 -> {file, src[ไฟล์::media], size}
  ocr/<md5>.txt     ผล OCR ดิบ, ocr/_fail.log
  ocr_clean.txt     กรองบรรทัดขยะ + ตัดซ้ำ จัดกลุ่มตามไฟล์ต้นทาง (@@@ <ไฟล์> / # <md5 8 ตัว> [w,h])
ต้องมี: brew install tesseract tesseract-lang, pip install pillow
ไฟล์ใหญ่: อ่าน ocr_clean.txt ทีละ ~500 บรรทัด (Thai token หนัก) และห้ามคัดลอกค่าลับ/PII ที่ OCR เจอ"""
import collections, hashlib, json, os, re, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT, WORK = map(os.path.abspath, sys.argv[1:3])
if os.path.realpath(ROOT) == os.path.realpath(WORK):
    raise SystemExit('workdir must be separate from the source directory')
JOBS = int(sys.argv[3]) if len(sys.argv) > 3 else 8
IMG, OCR = os.path.join(WORK, 'img'), os.path.join(WORK, 'ocr')
os.makedirs(IMG, exist_ok=True); os.makedirs(OCR, exist_ok=True)
fail_log = os.path.join(OCR, '_fail.log')
if os.path.exists(fail_log):
    os.remove(fail_log)
EXTS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tif', '.tiff', '.webp')
mp, bad = {}, []

def save(data, src, name):
    h = hashlib.md5(data).hexdigest()
    if h in mp: mp[h]['src'].append(f'{src}::{name}'); return
    ext = os.path.splitext(name)[1].lower()
    if ext not in EXTS: return
    p = os.path.join(IMG, h + ext); open(p, 'wb').write(data)
    try:
        w, hh = Image.open(p).size
    except Exception:
        os.remove(p); bad.append(f'{src}::{name}'); return
    if w < 200 or hh < 120: os.remove(p); return
    mp[h] = {'file': p, 'src': [f'{src}::{name}'], 'size': [w, hh]}

work_real = os.path.realpath(WORK)
for dp, dirs, fn in os.walk(ROOT):
    dirs[:] = [d for d in dirs if os.path.realpath(os.path.join(dp, d)) != work_real]
    for f in fn:
        if f.startswith('~$'): continue
        full = os.path.join(dp, f); rel = os.path.relpath(full, ROOT); ext = f.rsplit('.', 1)[-1].lower()
        if ext in ('pptx', 'docx'):
            try:
                z = zipfile.ZipFile(full)
                for n in z.namelist():
                    if '/media/' in n:
                        try: save(z.read(n), rel, n)
                        except Exception: bad.append(f'{rel}::{n}')
            except Exception: bad.append(rel)
        elif ext in ('jpg', 'jpeg', 'png'):
            save(open(full, 'rb').read(), rel, f)
json.dump(mp, open(os.path.join(WORK, 'img_map.json'), 'w'), ensure_ascii=False)
print('unique images', len(mp), 'unreadable', len(bad))

def ocr(h):
    out = os.path.join(OCR, h)
    if os.path.exists(out + '.txt'): return
    r = subprocess.run(['tesseract', mp[h]['file'], out, '-l', 'tha+eng', '--psm', '3'], capture_output=True)
    if r.returncode:
        with open(fail_log, 'a', encoding='utf-8') as failure_file:
            failure_file.write(h + '\n')
with ThreadPoolExecutor(JOBS) as ex: list(ex.map(ocr, mp))

TH = re.compile(r'[ก-๙]{3,}'); seen = set(); bysrc = collections.defaultdict(list); kept = 0
for h, v in mp.items():
    f = os.path.join(OCR, h + '.txt')
    if not os.path.exists(f): continue
    lines = []
    for l in open(f, errors='ignore'):
        l = re.sub(r'\s+', ' ', l).strip()
        good = len(re.findall(r'[ก-๙A-Za-z0-9]', l))
        if good < 8 or good / max(len(l), 1) < 0.65: continue
        if not (TH.search(l) or re.search(r'[A-Za-z]{4,}', l)): continue
        k = re.sub(r'\W', '', l)
        if k in seen: continue
        seen.add(k); lines.append(l)
    if lines:
        kept += len(lines)
        bysrc[sorted(v['src'])[0].split('::')[0]].append((h[:8], v['size'], lines))
with open(os.path.join(WORK, 'ocr_clean.txt'), 'w', encoding='utf-8') as w:
    for s in sorted(bysrc):
        w.write(f'@@@ {s}\n')
        for h, sz, ls in bysrc[s]:
            w.write(f'# {h} {sz}\n' + '\n'.join(ls) + '\n')
print('clean lines', kept, 'sources', len(bysrc))
