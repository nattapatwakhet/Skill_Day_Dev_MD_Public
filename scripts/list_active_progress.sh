#!/usr/bin/env bash
set -eu
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
for file in "$root"/memory/PROGRESS*.md; do
  [ -f "$file" ] || continue
  case "$(basename "$file")" in *ARCHIVE*|*COMPLETE*|*BEFORE*) continue ;; esac
  if command -v rg >/dev/null 2>&1; then
    status=$(sed -n '1,6p' "$file" | rg -o 'สถานะ:[^·]*' || true)
    printf '%s' "$status" | rg -qi 'เสร็จ|complete|completed|archive' && continue
  else
    status=$(sed -n '1,6p' "$file" | grep -Eo 'สถานะ:[^·]*' || true)
    printf '%s' "$status" | grep -Eqi 'เสร็จ|complete|completed|archive' && continue
  fi
  printf '%s\t%s\t%s\n' "$file" "$(sed -n '1p' "$file")" "${status:-สถานะ: ไม่ระบุ}"
done
