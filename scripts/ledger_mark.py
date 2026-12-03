#!/usr/bin/env python3
# ติ๊กไฟล์ใน ledger ว่าอ่านแล้ว: ledger_mark.py <ledger.md> "<path>" "<note>" [...]
import sys
ledger = sys.argv[1]
pairs = sys.argv[2:]
s = open(ledger, encoding='utf-8').read()
for path, note in zip(pairs[0::2], pairs[1::2]):
    lines = s.split('\n')
    hit = False
    for i, ln in enumerate(lines):
        if ln.startswith('| [ ] | `' + path + '` |'):
            cells = ln.split('|')
            cells[1] = ' [x] '
            cells[4] = ' ' + note + ' '
            lines[i] = '|'.join(cells)
            hit = True
            break
    if not hit:
        print('not found / already done:', path)
    s = '\n'.join(lines)
open(ledger, 'w', encoding='utf-8').write(s)
done = s.count('| [x] |'); todo = s.count('| [ ] |')
print(f'done {done} / {done + todo}')
