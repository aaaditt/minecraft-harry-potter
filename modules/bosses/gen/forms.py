"""Round and bent forms out of turned boxes: tubes along a line, shells round an axis, broken stone. Used by things.py, eaters.py, robes.py, beasts.py, dragon.py, troll.py, knight.py and stag.py."""
import math
import numpy as np
from sculpt import *
V = lambda *a: np.array(a, float)
def unit(v): v = np.array(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else V(0, 1, 0)
def turned(X, Y, Z):
    """json rotation of a cube whose sides look along X, Y, Z (model space)."""
    F = np.diag([-1., 1, 1]); R = F @ np.stack([X, Y, Z], 1) @ F; return (-math.degrees(math.atan2(R[2, 1], R[2, 2])), -math.degrees(math.asin(np.clip(-R[2, 0], -1, 1))), math.degrees(math.atan2(R[1, 0], R[0, 0])))
def frame(d, up=(0, 0, 1), roll=0.):
    """X, Y, Z with Y along d and Z as near to `up` as it can be, turned by roll degrees about d."""
    Y = unit(d); Z = np.array(up, float); Z = Z - Y * (Z @ Y); Z = unit(Z) if np.linalg.norm(Z) > 1e-3 else unit(np.cross(Y, (1., 0, 0))); X = np.cross(Y, Z); a = math.radians(roll); return X * math.cos(a) + Z * math.sin(a), Y, Z * math.cos(a) - X * math.sin(a)
def put(m, bone, c, size, mat, fr, dens=1, **k):
    """A box with its middle at c, its sides along the frame fr. dens: texels to the pixel."""
    c = np.array(c, float); s = np.array(size, float); q = m.box(bone, c - s / 2, tuple(s), mat, turned(*fr), **k)
    if dens != 1:
        for f in q['uv'].values(): f['uv_size'] = [w * dens for w in f['uv_size']]
    return q
def bar(m, bone, a, b, w, mat, up=(0, 0, 1), roll=0., over=.3, **k):
    """One box from a to b. w: thickness, or (across, towards up)."""
    a, b = np.array(a, float), np.array(b, float); w = w if isinstance(w, (tuple, list)) else (w, w); return put(m, bone, (a + b) / 2, (w[0], np.linalg.norm(b - a) + 2 * over, w[1]), mat, frame(b - a, up, roll), **k)
def tube(m, bone, pts, widths, mat, up=(0, 0, 1), sides=8, over=.12, flat=1., **k):
    """A round, tapering, bent body through points. widths: one for each point. sides 4, 6 or 8. flat: thickness towards `up`. bone: a name, or one for each piece."""
    n = len(pts) - 1
    for i in range(n):
        w = (widths[i] + widths[i + 1]) / 2; b = bone if isinstance(bone, str) else bone[i]
        if sides == 4: bar(m, b, pts[i], pts[i + 1], (w, w * flat), mat, up, over=over * w, **k); continue
        for j in range(sides // 2):                                                    # crossed slabs: their corners make the circle
            t = 2 * j / sides * 180; q = 1 / (math.hypot(math.cos(math.radians(t)), math.sin(math.radians(t)) / flat)) if flat != 1 else 1; e = 1 - .004 * j
            side = w * math.tan(math.pi / sides); bar(m, b, pts[i], pts[i + 1], (side * 1.02, w * e * (flat if t == 0 else 1 if t == 90 else (1 + flat) / 2)), mat, up, roll=t, over=over * w * e, **k)
def shell(m, bone, c, prof, mat, n=8, thick=1., axis=(0, 1, 0), up=(0, 0, 1), arc=(0, 360), wide=1.04, skip=(), **k):
    """Slabs round an axis. prof: [(radius, height)] from one end to the other; radius is that of the outside. arc: from, to in degrees, 0 is `up`. mat may be a function (row, slab) -> name."""
    X, Y, Z = frame(axis, up); c = np.array(c, float)
    for r in range(len(prof) - 1):
        (r0, h0), (r1, h1) = prof[r], prof[r + 1]
        for i in range(n):
            if (r, i) in skip: continue
            a = math.radians(arc[0] + (i + .5) * (arc[1] - arc[0]) / n); o = Z * math.cos(a) + X * math.sin(a); p, q = c + o * r0 + Y * h0, c + o * r1 + Y * h1; d = q - p; L = np.linalg.norm(d)
            if L < 1e-6: continue
            y = d / L; t = X * math.cos(a) - Z * math.sin(a); z = np.cross(t, y); z = z if z @ o > 0 or abs(z @ o) < 1e-6 and (z @ Y) * (1 if h1 >= h0 else -1) >= 0 else -z
            w = 2 * max(r0, r1) * math.tan(math.radians(abs(arc[1] - arc[0])) / n / 2) * wide; put(m, bone, (p + q) / 2 - z * thick / 2, (w, L + thick * .5, thick), mat if isinstance(mat, str) else mat(r, i), (np.cross(y, z), y, z), **k)
def ring(m, bone, c, r, w, mat, n=8, axis=(0, 1, 0), up=(0, 0, 1), arc=(0, 360), **k):
    """A hoop: bars round an axis. w: thickness or (outwards, along the axis)."""
    X, Y, Z = frame(axis, up); c = np.array(c, float); w = w if isinstance(w, (tuple, list)) else (w, w); p = [c + r * (Z * math.cos(a) + X * math.sin(a)) for a in np.radians(np.linspace(arc[0], arc[1], n + 1))]
    for i in range(n): d = p[i + 1] - p[i]; y = unit(d); mid = (p[i] + p[i + 1]) / 2; z = Y; put(m, bone, mid, (w[0], np.linalg.norm(d) + w[0] * .4, w[1]), mat, (np.cross(y, z), y, z), **k)
def disc(m, bone, c, r, h, mat, axis=(0, 1, 0), up=(0, 0, 1), **k):
    """A round slice with eight corners."""
    for j in range(4): put(m, bone, c, (2 * r * math.tan(math.pi / 8), h - .012 * j, 2 * r), mat, frame(axis, up, 45 * j), **k)
def curve(p, n):
    """n + 1 points on a smooth line through the given ones."""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for t in np.linspace(0, len(p) - 1, n + 1): i = min(int(t), len(p) - 2); f = t - i; a, b, c, d = q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)
def fins(ramp, seed=1, start=.3, deep=.2, holes=.8, extra=(), glow=0, **k):
    """Cloth or skin that is torn at its lower end."""
    def f(c):
        one = np.stack([c.x, c.x * 0, c.x * 0 + c.P[:, 0].mean() * 3 + seed], 1); edge = c.v > start + (1 - start) * noise(one, 1.6, seed); hole = noise(np.stack([c.x, c.y, c.x * 0 + seed], 1), (1.6, 3.2, 1), seed + 5) > holes + .25 * (1 - c.v); return deep * (noise(c.P, (1.2, 9, 1.2), seed + 2) - .5) + .14 * (fbm(c.P, (3, 6, 3), seed + 3) - .5) - .06 * c.v, np.where(edge | hole, 0, 1)
    return Mat(ramp, f, extra=extra, glow=glow, **k)
def loft(m, bone, secs, mat, thick=1., skip=(), closed=False, over=.5, wide=1.04, **k):
    """A skin of plates over cross sections. secs: rows of points, as many in each row. closed: the row runs round. mat may be a function (row, slab) -> name. Returns the middle and the outward direction of each plate."""
    S = np.array(secs, float); out = {}; n = S.shape[1]
    for r in range(len(S) - 1):
        mid = (S[r].mean(0) + S[r + 1].mean(0)) / 2
        for i in range(n if closed else n - 1):
            if (r, i) in skip: continue
            a, b, c, d = S[r][i], S[r][(i + 1) % n], S[r + 1][i], S[r + 1][(i + 1) % n]; p, q = (a + b) / 2, (c + d) / 2; y = unit(q - p); x = b - a + d - c; x = unit(x - y * (x @ y)); z = np.cross(x, y); g = (p + q) / 2
            if z @ (g - mid) < 0: z = -z
            w = max(np.linalg.norm(b - a), np.linalg.norm(d - c)) * wide; put(m, bone, g - z * thick / 2, (w, np.linalg.norm(q - p) + over, thick), mat if isinstance(mat, str) else mat(r, i), (np.cross(y, z), y, z), **k); out[r, i] = (g, z)
    return out
def spark(m, wand, at, sets, r=1.0):
    """Lights at the tip of the wand, one for each meaning. All are put away by still() unless an animation lets one grow."""
    for n, core, ray in sets:
        b = m.bone('spark_' + n, wand, at)
        put(m, b, at, (r, r, r), core, frame((1, 1, .4), (0, 0, 1), 20)); put(m, b, at, (r * .8, r * .8, r * .8), core, frame((-.3, 1, 1), (0, 0, 1), 50))
        for i, d in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1), (.7, .7, .5), (-.7, .7, .5), (.6, -.6, .7), (-.6, -.6, .7))):
            d = unit(d); L = r * (1.7 if i < 3 else 1.15); a = V(*at); bar(m, b, a - d * L, a + d * L, (r * .16, r * .16), ray, over=0); bar(m, b, a - d * L * .55, a + d * L * .55, (r * .36, r * .36), ray, roll=45, over=0)
def still(a, sets):
    """A light is seen only where an animation says so."""
    for q in a.a.values():
        for n in sets: q['bones'].setdefault('spark_' + n, {})
        for n in sets: q['bones']['spark_' + n].setdefault('scale', {0.: (0, 0, 0)})
def glow(n, wind, hit):
    """Grows all through the wind-up, flares three ticks before the curse leaves, and is gone with it."""
    f = hit - .15; o = (0, 0, 0); s = lambda v: (v, v, v); return {'spark_' + n: dict(scale=[(0, o), (.1, s(.15)), (max(.2, f - .05), s(.8), 'easeInQuad'), (f, s(1.9), 'easeOutCubic'), (hit, s(1.2)), (hit + .1, o)])}
def loaded(name, path, tex):
    """A model that is already on the disk, as a Model for pictures. path: geo.json."""
    import json
    g = json.loads(open(path, encoding='utf-8').read())['minecraft:geometry'][0]; d = g['description']; m = Model(name, (d['texture_width'], d['texture_height']))
    for b in g['bones']: m.bone(b['name'], b.get('parent'), b['pivot'], b.get('rotation', (0, 0, 0))); m.bones[b['name']]['cubes'] = b.get('cubes', [])
    m.img = Image.open(tex).convert('RGBA'); g = str(tex).replace('.png', '_glowmask.png'); import os; m.glow = Image.open(g).convert('RGBA') if os.path.exists(g) else None; return m
