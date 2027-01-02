#!/usr/bin/env python3
"""The items of this draft beside those of the main project: python tools/items_compare.py OUT_FOLDER [module ...]   writes compare-<module>.png: left the main project, right the draft; large and at 48 dots."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); import itemview as V
MINE = V.MODS; MAIN = V.ROOT.parents[1] / 'hogwarts-addon/modules'
def use(d): V.MODS = d; V._files.clear(); V._tex.clear()
def parts(d, m):
    use(d); out = {}
    for f in sorted((d / m / 'assets/hogwarts_saga/models/item').glob('*.json')):
        q = V.model('hogwarts_saga:item/' + f.stem)
        if q.get('elements'): out[f.stem] = (V.shot('hogwarts_saga:item/' + f.stem, 'big', 200).convert('RGB'), V.shot('hogwarts_saga:item/' + f.stem, 'gui', 48).convert('RGB'), len(q['elements']))
    return out
for m in sys.argv[2:] or ('magic', 'forest', 'bosses'):
    a, b = parts(MAIN, m), parts(MINE, m); use(MINE); names = sorted(set(a) | set(b)); cols = 5; w, h = 530, 232; im = Image.new('RGB', (cols * w, -(-len(names) // cols) * h), (24, 26, 34)); d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        x, y = i % cols * w + 4, i // cols * h
        for k, s in enumerate((a, b)):
            if n in s: im.paste(s[n][0], (x + k * 256, y)); im.paste(s[n][1], (x + k * 256 + 202, y + 76))
            else: d.text((x + k * 256 + 60, y + 90), 'none', fill=(200, 90, 90), font=V.FONT(22))
        d.text((x, y + 203), f"{n}   main {a[n][2] if n in a else '-'} | draft {b[n][2] if n in b else '-'}", fill=(235, 225, 200), font=V.FONT(16))
    im.save(Path(sys.argv[1]) / f'compare-{m}.png'); print(m, len(a), len(b), 'only main:', *sorted(set(a) - set(b)), '| only draft:', *sorted(set(b) - set(a)))
