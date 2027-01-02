#!/usr/bin/env python3
"""icons.py OUT: every item of this module as it looks in a slot, <namespace>_<id>.png, for PreviewCanvas."""
import sys, json; sys.dont_write_bytecode = True
from itemview import *
from pathlib import Path
A = Path(__file__).resolve().parent.parent / 'assets'; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
def leaf(m):
    if 'cases' in m: return leaf(m['cases'][0]['model'])
    if 'entries' in m: return leaf(m.get('fallback') or m['entries'][0]['model'])
    for k in ('model', 'on_false', 'fallback'):
        if isinstance(m.get(k), dict): return leaf(m[k])
    return m.get('model')
n = 0
for f in sorted(A.glob('*/items/*.json')):
    i = leaf(json.loads(f.read_text('utf-8'))['model'])
    if i and i.startswith('hogwarts_saga:'): shot(i, 'gui', 64, bg=False).save(out / f'{f.parts[-3]}_{f.stem}.png'); n += 1
print(n, 'icons')
