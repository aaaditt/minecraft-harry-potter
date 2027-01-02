#!/usr/bin/env python3
"""Bodies that move: the boxes of itemkit.py on bones, written as a mesh that client/Mesh.java draws, plus one texture per skin. Units and axes as in the kit: 16 to a block, y up, front north, feet at y 0, x 0.

  m = Rig('frog'); with m.bone('head', (0, 5, -3), 'body'): m.box(...); m.save(A)
  show(OUT.png, [(name, skin, pose), ...])      pose: {bone: (rx, ry, rz) or (rx, ry, rz, dx, dy, dz)} in degrees, {'hide': [...]}

File: {"tex", "bones": [[name, parent, x, y, z]], "quads": [[bone, tint, glow, 12 corner numbers, 4 uv, 3 normal]]}, corners in hundredths, uv in ten-thousandths, normal in hundredths."""
import json, math, sys
from contextlib import contextmanager
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
from itemkit import *
from itemkit import FACE, SHORT

class Rig(Item):
    rigged = True
    def __init__(s, name, px=2, mats=None, seed=None): super().__init__(name, px, mats, seed); s.bones = []; s.index = {}; s.cur = s.add('root', (0, 0, 0), None)
    def add(s, name, pivot, parent):
        assert name not in s.index, name; s.index[name] = len(s.bones); s.bones.append((name, -1 if parent is None else s.index[parent], tuple(float(v) for v in s.world(pivot)))); return s.index[name]
    def world(s, p): R, t, q = s.M[-1]; return t + q * (R @ np.array(p, float))
    @contextmanager
    def bone(s, name, pivot=None, parent=None):
        """Everything built inside hangs on this bone. Without a pivot an old bone is opened again."""
        was = s.cur; s.cur = s.index[name] if pivot is None else s.add(name, pivot, parent or s.bones[was][0])
        try: yield s
        finally: s.cur = was
    def near(s, a, b, strict):
        """Boxes of another bone never hide a face, for they can move away; they only darken it, and only along one limb."""
        if a == b: return True
        if strict: return False
        up = lambda x, y: x >= 0 and (s.bones[x][1] == y or up(s.bones[x][1], y)); return a and b and (up(a, b) or up(b, a))
    def geo(s, file, png, only=None, skip=(), move=(0, 0, 0), k=1., rename=None, mat='white', keep=False):
        """Takes boxes with their painted faces from a Blockbench file of another module. only: bones (with children) to take. keep: make the bones too."""
        g = json.loads(Path(file).read_text('utf-8'))['minecraft:geometry'][0]; img = np.array(Image.open(png).convert('RGBA')); by = {b['name']: b for b in g['bones']}; mv = np.array(move, float); kx = img.shape[1] / g['description']['texture_width']; f3 = lambda p: np.array([-p[0], p[1], p[2]], float) * k + mv
        def under(n): return n is not None and (n in only or under(by[n].get('parent')))
        def rest(n):                                                                   # a bone turned at rest turns what hangs on it; here that is worked into the boxes
            if n is None: return np.eye(3), np.zeros(3)
            b = by[n]; R, t = rest(b.get('parent')); r = b.get('rotation')
            if not r: return R, t
            q, o = turn((-r[0], -r[1], r[2])), f3(b['pivot']); return R @ q, R @ (o - q @ o) + t
        for b in g['bones']:
            n = b['name']
            if only and not under(n) or n in skip: continue
            r0, t0 = rest(n); s.M.append((s.M[-1][0] @ r0, s.M[-1][1] + s.M[-1][2] * (s.M[-1][0] @ t0), s.M[-1][2]))
            if keep and n not in s.index: q = b.get('parent'); s.add(n, f3(b['pivot']), q if q in s.index else s.bones[s.cur][0])
            for c in b.get('cubes', []):
                o, z = np.array(c['origin'], float), np.array(c['size'], float); inf = c.get('inflate', 0); o -= inf; z = z + 2 * inf; a, e = f3(o), f3(o + z); art = {}; faces = ''
                for f, uv in c['uv'].items():
                    x, y = uv['uv']; w, h = uv['uv_size']; x0, x1 = sorted((x * kx, (x + w) * kx)); y0, y1 = sorted((y * kx, (y + h) * kx)); im = img[int(round(y0)):max(int(round(y0)) + 1, int(round(y1))), int(round(x0)):max(int(round(x0)) + 1, int(round(x1)))]
                    if not im.size or not im[..., 3].any(): continue
                    if w < 0: im = im[:, ::-1]
                    if h < 0: im = im[::-1]
                    faces += f[0]; art[f] = Image.fromarray(im)
                if not faces: continue
                r = c.get('rotation'); kw = {}
                if r: kw = dict(rot=(-r[0], -r[1], r[2]), origin=f3(c.get('pivot', o + z / 2)))
                was = s.cur
                if keep: s.cur = s.index[n]
                q = s.box(a, e, mat, faces=faces, art=art, **kw); q['open'] = True; s.cur = was
            s.M.pop()
    def save(s, A, skins=None, tex=None):
        A = Path(A); s.bake(skins); place, pos, size, first = s.packed; quads = []; I = lambda v, k: [int(round(float(q) * k)) for q in v]
        for (i, f), key in place.items():
            b = s.boxes[i]; o, du, dv = (np.array(v, float) for v in FACE[f][3](-b['h'], b['h'])); w, h = 2 * b['h'][FACE[f][0]], 2 * b['h'][FACE[f][1]]; P = np.array([o, o + dv * h, o + du * w + dv * h, o + du * w]) @ b['R'].T + b['c']; x, y = pos[key]; H, W = first[i, f].shape[:2]; k = 1e4 / size; m = s.mats[b['mat']]
            quads.append([b['bone'], int(m.tint), int(b['glow'] if b['glow'] is not None else m.glow), *I(P.ravel(), 100), *I((x * k, y * k, (x + W) * k, (y + H) * k), 1), *I(b['R'] @ np.array(FACE[f][2], float), 100)])
        quads.sort(key=lambda q: q[0]); f = A / f'magic_mesh/{s.name}.json'; f.parent.mkdir(parents=True, exist_ok=True); tex = tex or s.name; f.write_text(json.dumps({'tex': tex, 'bones': [[n, p, *[round(v, 3) for v in o]] for n, p, o in s.bones], 'quads': quads}, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
        for x, im in s.images.items(): p = A / f'textures/entity/mesh/{tex}{x}.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, optimize=True)
        print(f'  {s.name}: {len(s.bones)} bones, {len(quads)} faces, {size} px x {len(s.images)}'); return s

# ---------------------------------------------------------------- looking at them
ASSETS = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'
def posed(name, skin='', pose=None, colors=None, A=ASSETS):
    """The quads of itemview.py in blocks."""
    d = json.loads((A / f'magic_mesh/{name}.json').read_text('utf-8')); t = np.array(Image.open(A / f'textures/entity/mesh/{d["tex"]}{skin}.png').convert('RGBA'), float); pose = pose or {}; W = []; hid = set(); colors = colors or {}; L = {}
    for n, p, *o in d['bones']:
        v = tuple(pose.get(n, ())) + (0,) * 6; R = turn(v[:3]); o = np.array(o); T = (R, o + np.array(v[3:6], float) - R @ o)
        if p >= 0: Q, u = W[p]; T = (Q @ T[0], Q @ T[1] + u)
        if n in pose.get('hide', ()) or p in hid: hid.add(len(W))
        L[n] = len(W); W.append(T)
    out = []
    for b, tint, glow, *q in d['quads']:
        if b in hid: continue
        R, o = W[b]; P = (np.array(q[:12], float).reshape(4, 3) / 100 @ R.T + o) / 16; uv = [v / 625 for v in q[12:16]]; out.append((P[0], P[3] - P[0], P[1] - P[0], R @ (np.array(q[16:], float) / 100), uv, t, glow / 15, colors.get(tint)))
    return out
def show(out, cells, cols=6, size=300, yaw=32, pitch=12, scale=None, bg=True):
    """cells: (name, skin, pose[, options: yaw, colors, extra quads, label, scale])"""
    sys.path.insert(0, str(ASSETS.parents[1] / 'test')); import itemview as V; from PIL import ImageDraw; ims = []
    for name, skin, pose, *o in cells:
        o = o[0] if o else {}; q = []
        for n, s, p in [(name, skin, pose), *o.get('with', [])]: q += posed(n, s, p, o.get('colors'))
        q += o.get('extra', []); P = np.array([c + a * u + b * v for c, u, v, *_ in q for a in (0, 1) for b in (0, 1)]); R = V.rx(o.get('pitch', pitch)) @ V.ry(180 + o.get('yaw', yaw)); E = P @ R.T; lo, hi = E.min(0), E.max(0); k = o.get('scale', scale) or .92 * size / max(hi[0] - lo[0], hi[1] - lo[1]); mid = (lo + hi) / 2; q = V.move(q, R, -mid)
        im = V.draw(q, size, size, k, bg=V.slab(size, size) if bg else None).convert('RGB'); ImageDraw.Draw(im).text((5, size - 17), o.get('label', name + skin), fill=(235, 228, 210), font=V.FONT(12)); ims.append(im)
    w = Image.new('RGB', (cols * (size + 4), -(-len(ims) // cols) * (size + 4)), (24, 26, 34))
    for i, im in enumerate(ims): w.paste(im, (i % cols * (size + 4) + 2, i // cols * (size + 4) + 2))
    w.save(out); print(out, w.size)
