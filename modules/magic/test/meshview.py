#!/usr/bin/env python3
"""Draws what MeshView.java wrote. meshview.py FACES OUT.png [words to pick shots] [--size N] [--cols N] [--yaw N]"""
import sys; sys.dont_write_bytecode = True
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
import itemview as V
a = sys.argv[1:]; o = {'--size': 240, '--cols': 8, '--yaw': 40}
for k in list(o):
    if k in a: i = a.index(k); o[k] = int(a[i + 1]); del a[i:i + 2]
T = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga/textures/entity/mesh'; tex = {'skin': np.full((4, 4, 4), 255.) * (.76, .63, .52, 1)}; shots = []
for l in open(a[0]):
    k, _, r = l.partition(' '); r = r.strip()
    if k == 'shot': shots.append((r, []))
    elif k == 'tex':
        t = r
        if t not in tex: tex[t] = np.array(Image.open(T / f'{t}.png').convert('RGBA'), float)
    else:
        v = np.array(r.split(), float).reshape(4, -1); P = v[:, :3]; c = int(v[0, 3]) & 0xFFFFFF; im = tex[t]; n = im.shape[0]; uv = v[:, 4:6] * 16; shots[-1][1].append((P[0], P[3] - P[0], P[1] - P[0], v[0, 6:9], (uv[0, 0], uv[0, 1], uv[2, 0], uv[2, 1]), im, 0 if v[0, 9] <= 240 else 1, None if c == 0xFFFFFF else (c >> 16, c >> 8 & 255, c & 255)))
shots = [s for s in shots if len(a) < 3 or any(w in s[0] for w in a[2:])]; S, C = o['--size'], o['--cols']; w = Image.new('RGB', (C * (S + 4), -(-len(shots) // C) * (S + 4)), (24, 26, 34))
for i, (n, q) in enumerate(shots):
    R = V.rx(10) @ V.ry(180 + o['--yaw']); P = np.array([c + x * u + y * v for c, u, v, *_ in q for x in (0, 1) for y in (0, 1)]) @ R.T; lo, hi = P.min(0), P.max(0); k = .92 * S / max(hi[0] - lo[0], hi[1] - lo[1]); im = V.draw(V.move(q, R, -(lo + hi) / 2), S, S, k, bg=V.slab(S, S)).convert('RGB'); ImageDraw.Draw(im).text((4, S - 16), n, fill=(235, 228, 210), font=V.FONT(12)); w.paste(im, (i % C * (S + 4) + 2, i // C * (S + 4) + 2))
w.save(a[1]); print(w.size)
