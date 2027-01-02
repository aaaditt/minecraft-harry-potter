#!/usr/bin/env python3
"""Draws the letter (items3d.py), the boot and its texture. Needs Pillow. python modules/core/gen/art.py"""
import json
from pathlib import Path
from PIL import Image
import items3d
OUT = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'
def hexa(s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

items3d.main()                                                                         # the letter

# ---- boot: a 3D model over a 16 x 16 sheet of leather (top left), sole (bottom), lining (top right), laces
tex = Image.new('RGBA', (16, 16))
tone = lambda *c: [hexa(x) for x in c]
LEATHER, SOLE, DARK = tone('3F2A22', '5B3D2C', '7A5638', '936C46'), tone('1F1A1C', '2E2628', '443838'), tone('17110F', '221917')
for y in range(16):
    for x in range(16):
        if y < 11 and x < 11:
            k = 2 if y < 2 else 1 if (x + 2 * y) % 7 else 2
            if y == 10 or x == 0: k = 0
            if (x, y) in ((3, 4), (4, 4), (4, 5), (8, 8)): k = 3      # scuffs
            c = LEATHER[k]
        elif y >= 11: c = SOLE[2 if y == 11 else 0 if x % 3 == 0 else 1]
        else: c = DARK[(x + y) % 2]
        tex.putpixel((x, y), c)
for x in (12, 14): tex.putpixel((x, 2), hexa('C9B08A')); tex.putpixel((x, 5), hexa('A78E68'))
tex.save(OUT / 'textures/item/portkey.png')

def box(a, b, side, top=None, bottom=None):
    f = lambda uv: {'uv': uv, 'texture': '#0'}
    return {'from': a, 'to': b, 'faces': {'north': f(side), 'south': f(side), 'east': f(side), 'west': f(side), 'up': f(top or side), 'down': f(bottom or [0, 11, 8, 16])}}
hand = lambda r, t, s: {'rotation': r, 'translation': t, 'scale': s}
model = {
    'credit': 'Hogwarts Saga', 'texture_size': [16, 16], 'textures': {'0': 'hogwarts_saga:item/portkey', 'particle': 'hogwarts_saga:item/portkey'},
    'elements': [
        box([5, 0, 1], [11, 1, 14], [0, 11, 13, 12], [0, 11, 6, 16]),                 # sole
        box([5, 0.99, 10], [11, 2, 14], [0, 11, 6, 12]),                              # heel layer
        box([5.3, 1, 1.4], [10.7, 4.5, 8], [0, 0, 7, 4], [0, 0, 6, 7]),               # toe
        box([5.8, 4.5, 3], [10.2, 5.5, 8], [0, 2, 5, 3], [0, 0, 5, 5]),               # instep
        box([5.1, 1, 8], [10.9, 11, 13.6], [0, 0, 6, 10], [11, 0, 16, 5]),            # shaft
        box([4.8, 9.6, 7.7], [11.2, 11.2, 13.9], [0, 0, 7, 2], [11, 0, 16, 5]),       # turned-down rim
        box([6.4, 5.4, 6.6], [9.6, 6, 7.4], [12, 2, 15, 3], [12, 2, 15, 3]),          # laces
        box([6.4, 7, 7.5], [9.6, 7.6, 8], [12, 5, 15, 6], [12, 5, 15, 6]),
        box([10.9, 7, 9], [12, 8.6, 11], [2, 3, 4, 5]),                               # loose flap
    ],
    'display': {'gui': hand([25, 215, 0], [0, 1.5, 0], [0.95] * 3), 'ground': hand([0, 0, 0], [0, 3, 0], [0.5] * 3), 'fixed': hand([0, 90, 0], [0, 1, 0], [0.9] * 3), 'head': hand([0, 180, 0], [0, 12, 0], [1] * 3),
                'thirdperson_righthand': hand([70, 45, 0], [0, 3, 1], [0.45] * 3), 'thirdperson_lefthand': hand([70, 45, 0], [0, 3, 1], [0.45] * 3),
                'firstperson_righthand': hand([5, 215, 0], [0, 3, 0], [0.55] * 3), 'firstperson_lefthand': hand([5, 215, 0], [0, 3, 0], [0.55] * 3)}}
(OUT / 'models/item/portkey.json').write_text(json.dumps(model, indent=1), 'utf-8')
