#!/usr/bin/env python3
"""Builds every figure of cast.py: story/figures/<id>.geo.json (opens in Blockbench), textures/entity/story/<id>.png, story/body.json with what the game needs to move them, and boxes.json with the size of each
person for people.py. python body.py [id ..] (needs numba, about a minute for all)"""
import json, sys, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cast, people
from geo import A
HERE = Path(__file__).resolve().parent
STONE = ('ottilie',)                                                                 # who is petrified: skins of stone in six steps, the colour comes back from the heart
def petrify(m):
    import numpy as np; from PIL import Image; from sculpt import cells, fbm, noise; from figure import rgb
    a = np.asarray(m.img).astype(float); P = m.place.reshape(-1, 3); S = a.shape[:2]; on = a[..., 3] > 0; light = (a[..., :3] @ [.3, .59, .11]) / 255; v = .30 + .42 * light + .2 * (fbm(P, 3.2, 21).reshape(S) - .5) + .12 * (noise(P, .8, 22).reshape(S) - .5); d, e, q = cells(P, (5, 6, 5), 23); crack = (e.reshape(S) < .07) & (noise(P, 4, 24).reshape(S) > .42); moss = (fbm(P, 2.6, 25).reshape(S) > .66) & (P[:, 1].reshape(S) < 13)
    tone = np.array([rgb(h) for h in '2b2c2e 45474a 606366 7c7f80 989a98 b2b3ae cbcac2 dedcd2'.split()]); stone = tone[np.clip((v * 8).astype(int), 0, 7)]; stone[moss] = stone[moss] * [.78, .92, .62]; stone[crack] = stone[crack] * .42
    y = m.y; far = np.linalg.norm(P - np.array([.8, y['sh'] - 2.5, -1.]), axis=1).reshape(S) + 3 * (noise(P, 2, 26).reshape(S) - .5); most = np.percentile(far[on], 99)
    for k in range(6): r = most * (k / 6) ** .9 if k else -9; w = (far < r)[..., None]; edge = ((far >= r) & (far < r + 1.1) & (k > 0))[..., None]; o = np.where(w, a[..., :3], np.where(edge, stone * .4 + np.array([255, 214, 150]) * .6, stone)); Image.fromarray(np.concatenate([o, a[..., 3:]], 2).round().astype(np.uint8), 'RGBA').save(A / f'textures/entity/story/{m.name}_stone_{k}.png', optimize=True)
KEEP = ('scale', 'crown', 'hip', 'chin', 'thick', 'soft', 'lid', 'hold', 'tall', 'tube', 'fold', 'shine', 'animal', 'only')
def one(n):
    m = cast.CAST[n](); m.name = n; m.finish(); m.bake((3, 4, 1.5), quiet=True); n in STONE and petrify(m); y, k = m.y, m.sc / 16; o = {q: m.meta[q] for q in KEEP if m.meta.get(q) not in (None, [], {})}; top = max(m.meta.get('tall', 0), y['H'] + 1); o.get('hold', {}).pop('fold', None)
    if n == 'hat': box = [.7, .95, .5, 1.6]
    elif n == 'niffler': box = [.6, .55, .4, .85]
    else: box = [min(.95, max(.4, (y['W'] + y.get('armw', 2) * 1.4) * k)), min(2.7, y['H'] * k + .06), min(2.6, (y['c'] + y['h'] * .5) * k), top * k + .28]
    return n, o, [round(float(v), 3) for v in box], len(m.jobs), len(m.order)
def main():
    names = sys.argv[1:] or list(cast.CAST); f, g = A / 'story/body.json', HERE / 'boxes.json'; old = json.loads(f.read_text('utf-8')) if sys.argv[1:] and f.exists() else {'people': {}}; boxes = json.loads(g.read_text('utf-8')) if sys.argv[1:] and g.exists() else {}; P = old['people']
    if not sys.argv[1:]: [x.unlink() for d in ('textures/entity/story', 'story/figures') for x in (A / d).glob('*.*')]
    with ProcessPoolExecutor(3) as p: made = list(p.map(one, names))
    for n, o, b, c, k in made: P[n] = o | ({'stone': 1} if n in STONE else {}) | ({'ghost': 1} if people.P[n]['look'].get('ghost') else {}); boxes[n] = b
    for n, b in cast.BORROW.items():
        s = b['scale'] / 16; P[n] = {'geo': b['geo'], 'skin': b.get('skin', b['geo']), 'scale': b['scale'], **({'hide': list(b['hide'])} if 'hide' in b else {}), **({'ghost': 1} if people.P[n]['look'].get('ghost') else {}), 'crown': b['box'][1]}; boxes[n] = [round(min(.95, b['box'][0] * s), 3), round(min(2.7, b['box'][1] * s), 3), round(b['eyes'] * s, 3), round((b['box'][1] + 2) * s + .28, 3)]
    want = {k for k, v in people.P.items() if v['look']}; lost = want - set(P); assert not lost, f'no figure for {sorted(lost)}'
    f.write_text('{"people":{\n' + ',\n'.join(json.dumps(k) + ':' + json.dumps(P[k], separators=(',', ':')) for k in people.P if k in P) + '\n}}\n', 'utf-8', newline='\n'); g.write_text(json.dumps(boxes, separators=(',', ':'), sort_keys=True).replace('],', '],\n') + '\n', 'utf-8', newline='\n'); people.main()
    c = [x[3] for x in made]; print(len(made), 'figures,', min(c), 'to', max(c), 'cubes, on average', round(sum(c) / len(c)))
if __name__ == '__main__': main()
