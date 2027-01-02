#!/usr/bin/env python3
"""Pictures of the sculpted figures while working on them: python look.py OUT.png [--turn a,b,..] [--face] name .. (needs numba). The picture of record comes from the game's own model classes: show.py."""
import importlib, sys, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
import geo, cast
def rest(m):
    h = m.meta.get('hold', {}); b = {}
    for k, v in h.items():
        if k.startswith('fing'): s = -1 if k.endswith('r') else 1; b[k] = {'rotation': {0: (0, 0, -v * s)}}
        elif not isinstance(v, (int, float)): b[k] = {'rotation': {0: v}}
    for q in ('_r', '_l'): b['lid' + q] = {'scale': {0: (1, m.meta.get('lid', 1), 1)}}
    return {'bones': b}
def one(a):
    name, turns, face, size = a; m = cast.CAST[name](); m.finish(); m.save = lambda b: None; m.name = 'tmp_' + name; import sculpt; keep = Image.Image.save; Image.Image.save = lambda *a, **k: None; m.bake(None, quiet=True); Image.Image.save = keep
    q = geo.pose(m, rest(m), 0, {'wand_r': None}); out = []
    for yaw in turns:
        at = np.array((0, (m.y['c'] + m.y['h'] * .5) / 16 if face else 1.55, 0)); d = 3.4 if face else 12.; a, b = math.radians(yaw), math.radians(6); cam = at + d * np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); z, img = geo.draw(q, m.img, cam, 180 - yaw, 6, 24 if face else 19, size, light=1.3, glow=m.glow); bg = np.ones((*z.shape, 3)) * (.40, .45, .52); out.append((np.clip(np.where(z[..., None] < 1e8, img, bg), 0, 1) * 255).astype(np.uint8))
    im = Image.fromarray(np.concatenate(out, 1)); ImageDraw.Draw(im).text((4, 4), f'{name} {len(m.jobs)} cubes {len(m.order)} bones', fill=(255, 240, 160)); return im
def main():
    a = sys.argv[1:]; out = a.pop(0); turns = (28, 200); face = '--face' in a; a = [x for x in a if x != '--face']
    if '--turn' in a: i = a.index('--turn'); turns = tuple(float(v) for v in a[i + 1].split(',')); del a[i:i + 2]
    names = a or list(cast.CAST); size = (300, 480) if not face else (330, 330)
    with ProcessPoolExecutor(3) as p: pics = list(p.map(one, [(n, turns, face, size) for n in names]))
    w, h = pics[0].size; cols = max(1, min(len(pics), 1800 // w)); im = Image.new('RGB', (cols * w, math.ceil(len(pics) / cols) * h))
    for i, p in enumerate(pics): im.paste(p, (i % cols * w, i // cols * h))
    im.save(out); print(out, im.size)
if __name__ == '__main__': main()
