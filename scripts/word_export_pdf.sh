#!/bin/bash
# Export .docx → .pdf ด้วย Microsoft Word บน macOS แล้วรายงานจำนวนหน้า (ใช้ตรวจการแบ่งหน้า/ส่งงานจริง)
#
# usage: word_export_pdf.sh <file.docx> [out.pdf]
#   - ไม่ใส่ out.pdf = วาง PDF ข้าง docx ชื่อเดียวกัน
#   - ต้องปิดไฟล์นั้นใน Word ก่อน (มี ~$ lock = เปิดค้าง) — สคริปต์จะหยุดถ้าเจอ lock
#
# ทำไมต้องคัดลอกไปโฟลเดอร์ของ Word ก่อน: AppleScript `save as` กับ path ไทยใน Google Drive
# ติด -1708/timeout/Grant File Access แต่ในโฟลเดอร์ sandbox ของ Word (path อังกฤษ) ทำงานได้ (ยืนยัน 2026-10-07)
# จำนวนหน้าใช้ pypdf ถ้ามี (ตั้ง PYTHON=<venv>/bin/python) ไม่มีก็ข้าม
set -euo pipefail

src="${1:?usage: word_export_pdf.sh <file.docx> [out.pdf]}"
out="${2:-${src%.docx}.pdf}"
[ -f "$src" ] || { echo "ไม่พบไฟล์: $src" >&2; exit 1; }

if ls "$(dirname "$src")" | grep -q "^~\\$"; then
  echo "พบไฟล์ lock ของ Word ในโฟลเดอร์ ($(ls "$(dirname "$src")" | grep '^~\$')) — ปิดเอกสารใน Word ก่อน" >&2
  exit 2
fi

work="$HOME/Library/Containers/com.microsoft.Word/Data/tmp_export_$$"
mkdir -p "$work"
trap 'rm -rf "$work"' EXIT
cp "$src" "$work/in.docx"

osascript >/dev/null <<APPLESCRIPT
tell application "Microsoft Word"
  open POSIX file "$work/in.docx"
  set doc to active document
  save as doc file name "$work/out.pdf" file format format PDF
  close doc saving no
end tell
APPLESCRIPT

[ -f "$work/out.pdf" ] || { echo "Word ไม่ได้สร้าง PDF" >&2; exit 3; }
cp "$work/out.pdf" "$out"
echo "PDF: $out"

py="${PYTHON:-python3}"
"$py" - "$out" 2>/dev/null <<'PY' || true
import sys
from pypdf import PdfReader
print('pages', len(PdfReader(sys.argv[1]).pages))
PY
