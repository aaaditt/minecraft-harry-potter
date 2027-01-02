#!/usr/bin/env python3
"""Sculpts item models: boxes turned to any angle, painted face by face. Used by modules/*/gen/items3d.py. Needs Pillow and numpy. All original.

  m = Item('time_turner'); m.lathe(...); m.box(...); m.save(folder)        one model, one square texture (atlas of its faces)

Axes as in the game: 16 units are one block, y is up, the front of a thing looks north (-z). Rotations are degrees, applied x, then y, then z.
Boxes may be nested in turned groups (with m.at(...)); every box is written with its own middle as origin, so any pose is possible.
What the kit does by itself: faces nobody can see are left out, corners between parts are darker, edges catch light, the icon fills its slot, things in the hand are held by their grip."""
import json, math
from contextlib import contextmanager
from pathlib import Path
import numpy as np
from PIL import Image

NS = 'hogwarts_saga:'
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def ramp(base, n=6, dark=.62, light=.5, cool=(24, 14, 44), warm=(255, 246, 214)):
    """Tones of one colour: shadows go cool, lights go warm."""
    b = rgb(base) if isinstance(base, str) else np.array(base, float); k = (n - 1) * .55; out = []
    for i in range(n):
        q = (i - k) / k if i < k else (i - k) / (n - 1 - k); out.append(b + (np.array(cool) - b) * dark * -q if q < 0 else b + (np.array(warm) - b) * light * q)
    return np.array(out)
def tones(s): return np.array([rgb(x) for x in s.split()])

# ---------------------------------------------------------------- noise on points
def _hash(a, seed): a = a.astype(np.int64); h = (a[..., 0] * 374761393 + a[..., 1] * 668265263 + a[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF; h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; return ((h ^ (h >> 16)) & 0xFFFF) / 65535.
def noise(p, size=2., seed=0):
    p = np.asarray(p, float) / size; i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): o = o + _hash(i + (dx, dy, dz), seed) * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return o
def fbm(p, size=3., seed=0): return noise(p, size, seed) * .62 + noise(p, size * .45, seed + 7) * .38

# ---------------------------------------------------------------- materials
class Mat:
    """A ramp of tones and a pattern that picks one. c: P points, L points in the box, u v units from the left upper corner, w h size of the face, n normal, R random numbers of the box."""
    def __init__(s, tones_, fn=None, edge=.16, ao=1., alpha=255, glow=0, tint=False, jitter=.07, see=False, soft=False):
        s.ramp = tones_ if isinstance(tones_, np.ndarray) else ramp(tones_) if ' ' not in tones_ else tones(tones_); s.fn = fn or grain(); s.edge, s.ao, s.alpha, s.glow, s.tint, s.jitter, s.see, s.soft = edge, ao, alpha, glow, tint, jitter, see or alpha < 255, soft
    def but(s, tones_=None, **k):
        m = Mat.__new__(Mat); m.__dict__.update(s.__dict__); m.__dict__.update(k)
        if tones_ is not None: m.ramp = ramp(tones_) if ' ' not in tones_ else tones(tones_)
        if 'alpha' in k: m.see = m.alpha < 255
        return m
def grain(k=.14, size=1.6, seed=1): return lambda c: k * 2 * (fbm(c.P, size, seed) - .5)
def flatpaint(v=0.): return lambda c: np.full(c.u.shape, float(v))
def woodgrain(k=.2, seed=2):
    def f(c): a, b = (c.u, c.v) if c.w < c.h else (c.v, c.u); q = np.stack([a / .55, b / 5, a * 0 + c.R], -1); return k * 2 * (noise(q, 1, seed) - .5) - .16 * (noise(q * (1, .6, 1) + 9, 1, seed) > .84)
    return f
def metal(k=.2, seed=3):
    """Worn metal: light falls off from top to bottom, one soft band of shine across the upper third, a few dull spots. No stripes."""
    def f(c): q = c.v / max(c.h, .01); return k * (.55 - q) + k * .8 * np.exp(-((q - .28 - .1 * c.R) / .13) ** 2) * (min(c.w, c.h) > .9) + .12 * (noise(c.P, 1.3, seed) - .5) - .1 * (noise(c.P, .9, seed + 5) > .82)
    return f
def polish(c0, k=.3, axis=True, lines=None, own=.35):
    """Polished round metal about the point c0: light follows the roundness of the whole thing, not its boxes. axis: round about the upright axis only. lines: function of (angle, height, radius) that says where something is engraved. own: how much the single plate counts."""
    L = np.array((.42, .62, -.66)); L = L / np.linalg.norm(L); H_ = np.array((.25, .42, -.87)); H_ = H_ / np.linalg.norm(H_)
    def f(c):
        d = c.P - np.array(c0, float); n = d.copy(); n[..., 1] = n[..., 1] * .25 if axis else n[..., 1]; n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); n = n * (1 - own) + c.n * own; n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        v = k * .9 * (n @ L) - .05 + .42 * np.clip(n @ H_, 0, 1) ** 14 + .1 * np.clip(-(n @ L), 0, 1)
        if lines is not None: v = v - .3 * lines(np.arctan2(d[..., 2], d[..., 0]), d[..., 1], np.hypot(d[..., 0], d[..., 2]))
        return v
    return f
def gloss(k=.3, seed=4):
    """Smooth and wet: a soft fall of light and one small glint in the left upper corner."""
    def f(c):
        v = -.10 * (c.v / c.h) + .08 * (noise(c.P, 3.4, seed) - .5); big = min(c.w, c.h) > 1.6
        if big: v = v + np.where((np.abs(c.u - c.w * .26) < .34 + .1 * c.w) & (np.abs(c.v - c.h * .2) < .34), k, 0)
        return v
    return f
def cloth(k=.13, step=1.7, seed=5): return lambda c: k * np.sin(c.u * 2 * math.pi / step + 2.2 * noise(c.P, 3, seed)) + .1 * (fbm(c.P, 1.2, seed) - .5) - .05 * c.v / c.h
def knit(k=.13): return lambda c: k * np.where((np.floor(c.u * 2) + np.floor(c.v * 2)) % 2 == 0, 1, -1) * .6 + .06 * (noise(c.P, 1, 3) - .5)
def paper(k=.09, seed=6):
    def f(c): e = np.minimum(np.minimum(c.u, c.w - c.u), np.minimum(c.v, c.h - c.v)); return k * 2 * (fbm(c.P, 2.4, seed) - .5) - .16 * np.clip(1 - e / 1.1, 0, 1) * (min(c.w, c.h) > 2.2)
    return f
def leather(seed=7): return lambda c: .24 * (fbm(c.P, 1.7, seed) - .5) - .16 * (noise(c.P, .8, seed + 1) > .8)
def leaf(k=.12, seed=8):
    def f(c): a, w = (c.u, c.w) if c.w < c.h else (c.v, c.h); return np.where(np.abs(a - w / 2) < .3, .22, 0) + k * np.sin((c.u + c.v) * 2.6) + .1 * (noise(c.P, 1, seed) - .5)
    return f
def strands(k=.2, step=.9, seed=9):
    def f(c): a = c.u if c.w < c.h else c.v; b = c.v if c.w < c.h else c.u; return k * np.sin(a * 2 * math.pi / step + 1.4 * noise(np.stack([a * 0, b, b * 0 + c.R], -1), 2.4, seed)) + .1 * (noise(c.P, 1, seed) - .5)
    return f
def crust(k=.2, seed=10): return lambda c: k * 2 * (fbm(c.P, 1.3, seed) - .5) + .1 * c.n[1]
def scales(k=.2, size=1.5):
    def f(c): row = np.floor(c.v / size); x = (c.u + (row % 2) * size / 2) % size / size - .5; y = c.v % size / size; return k * (1 - 2 * ((x * 2) ** 2 * .7 + (y - .1) ** 2)) - .1
    return f
def facets(k=.22, seed=11): return lambda c: k * np.where(c.u / c.w + c.v / c.h < .85, 1, np.where(c.u / c.w > c.v / c.h, 0, -.8)) + .5 * k * (c.R - .5)
def liquid(k=.12, seed=12): return lambda c: .16 * (.5 - c.v / c.h) + k * (noise(c.P * (1, 1.6, 1), 1.4, seed) - .5) + np.where(noise(c.P, .7, seed + 3) > .87, .24, 0)
def glassy(seed=13):
    def f(c): d = (c.u + (c.h - c.v)) - (c.w + c.h) * .42; return np.where(np.abs(d) < .3, .5, np.where(np.abs(d - 1.1) < .2, .3, 0)) - .1
    return f
MATS = dict(
    wood=Mat('7A5232', woodgrain()), dark=Mat('4C3323', woodgrain()), pale=Mat('B99C66', woodgrain(.14)), bark=Mat('6A4E34', woodgrain(.34)), ebony=Mat('2E2226', woodgrain(.14)),
    gold=Mat('6A3A0C 9A5E16 C98A22 EDB93C FFDC70 FFF6C4', metal(.24), .22), brass=Mat('4A2E10 77501A A5752A C99A42 E8C878 FAEBB4', metal(), .2), silver=Mat('3E4658 66728A 93A0B6 BCC8D8 E0E8F0 FFFFFF', metal(.24), .22), iron=Mat('1E2026 34373F 4E535D 6C727D 939AA5 C0C6CE', metal(.14), .16), copper=Mat('4A2010 7A3A1E A9582C CE7C46 EBA874 FFDCB8', metal(), .2),
    paper=Mat('9A7E54 C2A878 DCC797 EBDCB4 F5EBCD FDF8E6', paper(), .1), old=Mat('6E5230 98764A BC9A66 D4B682 E4CC9E F2E2BE', paper(.13), .12), ink=Mat('1C1420 2E2230 4A3444 6A4E54', flatpaint(-.1), 0), white=Mat('8A8AA2 B4B6C8 D4D6E2 E8EAF0 F6F7FA FFFFFF', grain(.06)), plate=Mat('8088A0 AEB6C8 D2D8E4 E8ECF2 F8FAFC FFFFFF', gloss(.12), .12),
    wax=Mat('4E0E14 7C1A1E A8282A CC443C EC7A64 FFC4A8', gloss(), .18), red=Mat('A83434', cloth()), leather=Mat('8A4E2C', leather(), .16), hide=Mat('5A3424', leather(), .16), choc=Mat('2A1008 46200F 653416 82481F A4672F E2B07C', gloss(.42), .16, jitter=.02), cream=Mat('B09A78 D8C6A0 EEE2C4 F8F2DE FFFCF0 FFFFFF', grain(.05), .1), foam=Mat('D0B888 E8D6AC F6EAC8 FFF8E2 FFFEF6', grain(.1, .8), .08),
    coin=Mat('6A3A0C 9A5E16 C98A22 EDB93C FFDC70 FFF6C4', lambda c: .2 + .16 * (fbm(c.P, 2.2, 3) - .5), 0, 1.6, jitter=0), glass=Mat('A8C8D0 C2DCE2 DCEEF2 F2FBFD FFFFFF', glassy(), .34, 0, 52, jitter=0), rim=Mat('8FB2BC B4D0D8 D4E8EC F0FAFC FFFFFF', gloss(.2), .2), leaf=Mat('1E3A20 2F5A2A 47803A 68A24C 94C468 CCE69A', leaf()), stem=Mat('28401E 3E6430 5C8A42 84AC5C', strands(.12)), spark=Mat('FFE9A0 FFF6D0 FFFFFF', flatpaint(.2), 0, 0, glow=13), night=Mat('0E1030 1A1E48 2A3068 3E4890 6472BC A8B4E8', grain(.1)), black=Mat('0A080C 141218 201E28 302C3A 464256 6A6680', grain(.08)), stone=Mat('4A4A52 64646A 7E7E82 9A9A9A B8B6B0 D6D4CC', crust(.16)))

class C:                                                                               # what a pattern sees of one face
    pass
FACE = {'north': (0, 1, (0, 0, -1), lambda a, b: ((b[0], b[1], a[2]), (-1, 0, 0), (0, -1, 0))), 'south': (0, 1, (0, 0, 1), lambda a, b: ((a[0], b[1], b[2]), (1, 0, 0), (0, -1, 0))), 'west': (2, 1, (-1, 0, 0), lambda a, b: ((a[0], b[1], a[2]), (0, 0, 1), (0, -1, 0))),
        'east': (2, 1, (1, 0, 0), lambda a, b: ((b[0], b[1], b[2]), (0, 0, -1), (0, -1, 0))), 'up': (0, 2, (0, 1, 0), lambda a, b: ((a[0], b[1], a[2]), (1, 0, 0), (0, 0, 1))), 'down': (0, 2, (0, -1, 0), lambda a, b: ((a[0], a[1], b[2]), (1, 0, 0), (0, 0, -1)))}
SHORT = dict(n='north', s='south', w='west', e='east', u='up', d='down')

def turn(r):
    """x, then y, then z, like the game's rotationZYX."""
    x, y, z = (math.radians(v) for v in r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1.]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def euler(R):
    y = math.asin(max(-1, min(1, -R[2, 0])))
    if abs(R[2, 0]) > .99999: return (math.degrees(math.atan2(-R[1, 2], R[1, 1])), math.degrees(y), 0.)
    return tuple(math.degrees(v) for v in (math.atan2(R[2, 1], R[2, 2]), y, math.atan2(R[1, 0], R[0, 0])))
def view_turn(r):
    """Display transforms: the game's rotationXYZ."""
    return turn((r[0], 0, 0)) @ turn((0, r[1], 0)) @ turn((0, 0, r[2]))

class Item:
    def __init__(s, name, px=2, mats=None, seed=None):
        s.name, s.px, s.boxes, s.M = name, px, [], [(np.eye(3), np.zeros(3), 1.)]; s.mats = {**MATS, **{k: v if isinstance(v, Mat) else Mat(v) for k, v in (mats or {}).items()}}; s.R = np.random.default_rng(seed if seed is not None else sum(map(ord, name)) * 7919); s.show = {}; s.ghost = []; s.light = 'front'

    # ---- building
    @contextmanager
    def at(s, pos=(0, 0, 0), rot=(0, 0, 0), k=1., about=(0, 0, 0)):
        """A turned, moved, scaled group: point `about` of the group lands on `pos`."""
        R, t, q = s.M[-1]; r = turn(rot); s.M.append((R @ r, t + q * (R @ (np.array(pos, float) - k * (r @ np.array(about, float)))), q * k))
        try: yield s
        finally: s.M.pop()
    def box(s, a, b, mat, rot=None, origin=None, art=None, faces='nsweud', px=None, glow=None, **k):
        """a, b: two corners. rot turns it about origin (its own middle by default). art: {'up': picture or function of a C that gives rgb(a)}."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); R, t, q = s.M[-1]; c = (a + b) / 2; r = np.eye(3)
        if rot is not None: r = turn(rot); o = c if origin is None else np.array(origin, float); c = o + r @ (c - o)
        s.boxes.append(dict(R=R @ r, c=t + q * (R @ c), h=(b - a) / 2 * q, mat=mat, art={SHORT.get(n, n): v for n, v in (art or {}).items()}, faces=[SHORT[f] for f in faces], px=px or s.px, glow=glow, rnd=s.R.random(), tone=(s.R.random() - .5) * 2)); return s.boxes[-1]
    def mid(s, c, size, mat, rot=None, **k): c, h = np.array(c, float), np.array(size, float) / 2; return s.box(c - h, c + h, mat, rot, **k)
    def limb(s, a, b, w, mat, w2=None, over=0., n=1, roll=0., flat=1., **k):
        """A bar from a to b, w thick (w2 at the end, in n steps). flat: thickness across divided by width."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
        if L < 1e-3: return
        y = d / L; x = np.cross(y, (0, 0, 1.)) if abs(y[2]) < .9 else np.cross(y, (1., 0, 0)); x /= np.linalg.norm(x); z = np.cross(x, y); R = np.stack([x, y, z], 1) @ turn((0, roll, 0)); w2 = w if w2 is None else w2
        for i in range(n):
            q = w + (w2 - w) * ((i + .5) / n if n > 1 else .5 if w2 != w else 0); s.M.append((s.M[-1][0] @ R, s.M[-1][1] + s.M[-1][2] * (s.M[-1][0] @ a), s.M[-1][2])); e = .004 * (i % 2); s.box((-q / 2 - e, L * i / n - over, -q * flat / 2 - e), (q / 2 + e, L * (i + 1) / n + over, q * flat / 2 + e), mat, **k); s.M.pop()
    def path(s, pts, w, mat, w2=None, **k):
        """A bent bar through points."""
        w2 = w if w2 is None else w2; n = len(pts) - 1
        for i in range(n): q = w + (w2 - w) * (i + .5) / n; s.limb(pts[i], pts[i + 1], q, mat, over=q * .22, **k)
    def disc(s, c, r, y0, y1, mat, n=8, axis='y', hollow=0., spin=0., **k):
        """A round slice. n 4, 8 or 16 corners. hollow: width of the wall of a ring."""
        t = {'y': (0, 0, 0), 'z': (90, 0, 0), 'x': (0, 0, -90)}[axis]; first = len(s.boxes)
        with s.at(c, t):
            if hollow:
                n = max(n, 8); side = 2 * r * math.tan(math.pi / n)
                for i in range(n): s.box((-side / 2, y0 + .003 * (i % 2), -r), (side / 2, y1 - .003 * (i % 2), -r + hollow), mat, (0, 360 / n * i + spin, 0), (0, 0, 0), **k)
            elif n == 4: s.box((-r, y0, -r), (r, y1, r), mat, (0, spin, 0), (0, 0, 0), **k)
            elif n == 6: side = r * math.tan(math.pi / 6); [s.box((-side, y0, -r), (side, y1, r), mat, (0, 60 * i + spin, 0), (0, 0, 0), **k) for i in range(3)]
            else:
                side = r * math.tan(math.pi / n)
                for i in range(n // 2): s.box((-side, y0, -r), (side, y1, r), mat, (0, 360 / n * i + spin, 0), (0, 0, 0), **k)
        for b in s.boxes[first:]: b.update(rnd=s.boxes[first]['rnd'], tone=s.boxes[first]['tone'], round=n > 4)      # one piece all around: no seams between its boxes
    def lathe(s, c, prof, mat, n=8, axis='y', **k):
        """prof: [(radius, y0, y1)] or [(radius, y0, y1, material)]"""
        for p in prof: s.disc(c, p[0], p[1], p[2], p[3] if len(p) > 3 else mat, 4 if p[0] < .55 else n, axis, **k)
    def spun(s, c, pts, mat, n=12, t=.5, core=True, arc=None, **k):
        """A round shell through a line of (radius, height), made of plates that lean like the surface: smooth outlines without steps. arc: (from, to) in degrees leaves the rest open."""
        rnd, tone = s.R.random(), 0.
        for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
            L = math.hypot(r1 - r0, y1 - y0); lean = math.degrees(math.atan2(-(r1 - r0), y1 - y0)); w = (r0 * .62 + r1 * .38 if r0 > r1 else r1 * .62 + r0 * .38) * math.tan(math.pi / n) + .02
            for i in range(n):
                a = 360 / n * (i + .5)
                if arc and not arc[0] <= a <= arc[1]: continue
                with s.at(c, (0, a, 0)): b = s.box((-w, y0, -r0), (w, y0 + L + .02, -r0 + t), mat, (lean, 0, 0), (0, y0, -r0), **k); b.update(rnd=rnd, tone=tone, round=True)
            if core: q = min(r0, r1) - .12; q > .4 and s.disc(c, q, min(y0, y1), max(y0, y1), mat, 8, **k)
    def globe(s, c, r, mat, n=12, rows=7, **k): s.spun(c, [(r * math.sin(math.pi * i / rows) + .02, -r * math.cos(math.pi * i / rows)) for i in range(rows + 1)], mat, n, r * .2, **k)
    def ball(s, c, r, mat, n=8, layers=5, squash=1., **k):
        for i in range(layers): a0, a1 = -math.pi / 2 + math.pi * i / layers, -math.pi / 2 + math.pi * (i + 1) / layers; s.disc(c, r * math.cos((a0 + a1) / 2) * 1.03, r * math.sin(a0) * squash, r * math.sin(a1) * squash, mat, n, **k)

    # ---- painting
    def _inside(s, P, skip=None, grow=0.):
        o = np.zeros(P.shape[:-1], bool); q = P.reshape(-1, 3); mid = (q.min(0) + q.max(0)) / 2; far = np.linalg.norm(q.max(0) - q.min(0)) / 2 + grow + .01
        if len(getattr(s, '_c', ())) != len(s.boxes): s._c = np.array([b['c'] for b in s.boxes]); s._r = np.array([np.linalg.norm(b['h']) for b in s.boxes])
        for i in np.flatnonzero(np.linalg.norm(s._c - mid, axis=1) < s._r + far):          # only boxes that can reach these points
            b = s.boxes[i]
            if i == skip or s.mats[b['mat']].see and not s.mats[b['mat']].soft: continue
            q = (P - b['c']) @ b['R']; o |= (np.abs(q) < b['h'] + grow).all(-1)
        return o
    def _face(s, i, name, mats):
        b = s.boxes[i]; ax, ay, n, corner = FACE[name]; m = mats[b['mat']]; w, h = 2 * b['h'][ax], 2 * b['h'][ay]
        if w < 1e-4 or h < 1e-4: return None
        art = b['art'].get(name); pic = None
        if art is not None and not callable(art): pic = np.array(art.convert('RGBA') if isinstance(art, Image.Image) else art, float); H, W = pic.shape[:2]
        else: W, H = max(1, min(128, round(w * b['px']))), max(1, min(128, round(h * b['px'])))
        o, du, dv = (np.array(v, float) for v in corner(-b['h'], b['h'])); c = C(); uu, vv = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); c.u, c.v, c.w, c.h = uu * w, vv * h, w, h; c.L = o + c.u[..., None] * du + c.v[..., None] * dv; c.P = c.L @ b['R'].T + b['c']; c.n = b['R'] @ np.array(n, float); c.N = name; c.R = b['rnd']; c.noise, c.fbm = noise, fbm
        # can anybody see it? the middles of the dots and the corners, a little outside
        if not m.see:
            g = np.concatenate([c.P.reshape(-1, 3), np.array([o + du * w * x + dv * h * y for x in (.02, .37, .63, .98) for y in (.02, .37, .63, .98)]) @ b['R'].T + b['c']]) + c.n * .012
            if s._inside(g, i, .004).all(): return None
        v = .5 + b['tone'] * m.jitter + np.broadcast_to(m.fn(c), c.u.shape)
        side = not b.get('round')
        if m.edge and W > 2 and H > 2:
            cap = not (b.get('round') and name in ('up', 'down'))
            v = v + np.where((np.arange(H)[:, None] == 0) & cap | (np.arange(W)[None] == 0) & (W > 3) & side, m.edge, 0) - np.where((np.arange(H)[:, None] == H - 1) & cap | (np.arange(W)[None] == W - 1) & (W > 3) & side, m.edge * .8, 0)
        elif m.edge and H > 2: v = v + np.where(np.arange(H)[:, None] == 0, m.edge, 0) - np.where(np.arange(H)[:, None] == H - 1, m.edge * .6, 0)
        if m.ao: v = v - m.ao * (.13 * s._inside(c.P + c.n * .35, i) + .09 * s._inside(c.P + c.n * 1.1, i))
        k = m.ramp; col = k[np.clip(np.round(np.clip(v, 0, 1) * (len(k) - 1)), 0, len(k) - 1).astype(int)]; a = np.full(c.u.shape, float(m.alpha)); c.v01 = v; c.col = col
        if m.see and m.edge and m.alpha and W > 2 and H > 2 and name not in ('up', 'down'): rim = (np.arange(H)[:, None] == 0) | (np.arange(H)[:, None] == H - 1) | (np.arange(W)[None] == 0) | (np.arange(W)[None] == W - 1); a = np.where(rim, np.minimum(255, m.alpha * 2.2), a); a = np.where(v > .8, np.minimum(255, a * 1.9), a)
        out = np.dstack([col, a])
        if pic is not None: q = pic[..., 3:] / 255; out = np.dstack([out[..., :3] * (1 - q) + pic[..., :3] * q, np.maximum(out[..., 3], pic[..., 3]) if m.alpha else pic[..., 3]])
        elif art is not None:
            r = art(c)
            if r is not None: r = np.asarray(r, float); out = np.dstack([r, a]) if r.shape[-1] == 3 else r
        if m.see and m.alpha:                                                          # clear things: no walls inside the same glass
            q = c.P + c.n * .02; hid = np.zeros(c.u.shape, bool)
            for j, x in enumerate(s.boxes):
                if j != i and x['mat'] == b['mat']: hid |= (np.abs((q - x['c']) @ x['R']) < x['h'] - .001).all(-1)
            if hid.all(): return None
            out[..., 3] = np.where(hid, 0, out[..., 3])
        return np.clip(np.round(out), 0, 255).astype(np.uint8)
    def bake(s, skins=None):
        """Paints all faces and packs them. skins: {suffix: {material: Mat}} gives more textures for the same shape; the name '' is the model itself."""
        skins = {'': {}, **(skins or {})}; sets = []
        s._c = ()
        for i, b in enumerate(s.boxes): b['h'] = b['h'] + .0045 * (i * 5 % 9)                 # no two boxes share a plane, or their faces would flicker
        for x in skins.values(): mats = {**s.mats, **x}; sets.append({(i, f): s._face(i, f, mats) for i, b in enumerate(s.boxes) for f in b['faces']})
        keys = [k for k in sets[0] if sets[0][k] is not None and any(q[k][..., 3].max() > 0 for q in sets) or k in s.ghost]; seen, place = {}, {}
        for k in keys:
            sig = b''.join(q[k].tobytes() for q in sets) + bytes(str(sets[0][k].shape), 'ascii')
            place[k] = seen.setdefault(sig, k)
        todo = sorted(set(place.values()), key=lambda k: (-sets[0][k].shape[0], -sets[0][k].shape[1], k)); size = 16
        while True:
            pos, x, y, row = {}, 0, 0, 0
            for k in todo:
                H, W = sets[0][k].shape[:2]
                if x + W + 2 > size: x, y, row = 0, y + row, 0
                if W + 2 > size or y + H + 2 > size: break
                pos[k] = (x + 1, y + 1); x += W + 2; row = max(row, H + 2)
            else: break
            size *= 2
        imgs = []
        for q in sets:
            im = np.zeros((size, size, 4), np.uint8)
            for k in todo: x, y = pos[k]; H, W = q[k].shape[:2]; im[y - 1:y + H + 1, x - 1:x + W + 1] = np.pad(q[k], ((1, 1), (1, 1), (0, 0)), 'edge')
            imgs.append(Image.fromarray(im, 'RGBA'))
        el = []; rnd = lambda v: [round(float(q), 3) + 0. for q in v]
        for i, b in enumerate(s.boxes):
            fs = {}
            for f in b['faces']:
                if (i, f) not in place: continue
                x, y = pos[place[i, f]]; H, W = sets[0][i, f].shape[:2]; k = 16 / size; fs[f] = {'uv': [round(v, 4) for v in (x * k, y * k, (x + W) * k, (y + H) * k)], 'texture': '#m', **({'tintindex': 0} if s.mats[b['mat']].tint else {})}
            if not fs: continue
            e = {'from': rnd(b['c'] - b['h']), 'to': rnd(b['c'] + b['h']), 'faces': fs}; assert min(e['from']) >= -16 and max(e['to']) <= 32, (s.name, 'too large', e['from'], e['to'])
            x, y, z = euler(b['R']); r = [round(v, 3) + 0. for v in (x, y, z)]; on = [q for q in range(3) if abs(r[q]) > .01]
            if len(on) == 1: e['rotation'] = {'origin': rnd(b['c']), 'axis': 'xyz'[on[0]], 'angle': r[on[0]]}
            elif on: e['rotation'] = {'origin': rnd(b['c']), 'x': r[0], 'y': r[1], 'z': r[2]}
            g = b['glow'] if b['glow'] is not None else s.mats[b['mat']].glow
            if g: e['light_emission'] = int(g)
            el.append(e)
        s.elements, s.images = el, dict(zip(skins, imgs)); return el

    # ---- how it is held and shown
    def points(s, see=True):
        k = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); return np.concatenate([(k * b['h']) @ b['R'].T + b['c'] for b in s.boxes if s.mats[b['mat']].alpha > 30 or b['mat'] == 'glass'])
    def fit(s, rot, size, center=(0, 0), axes=(0, 1), top=4.):
        """Turned by rot, filling `size` units, its middle in the middle."""
        R = view_turn(rot); p = (s.points() - 8) @ R.T; lo, hi = p.min(0), p.max(0); k = min(top, size / max(hi[a] - lo[a] for a in axes)); t = -(lo + hi) / 2 * k; return {'rotation': list(rot), 'translation': [round(float(t[0]) + center[0], 3), round(float(t[1]) + center[1], 3), round(float(t[2]), 3)], 'scale': [round(float(k), 4)] * 3}
    def grip(s, rot, k, at, hand):
        """Scaled by k, turned by rot, point `at` of the model lies in the hand (display units)."""
        t = np.array(hand, float) - view_turn(rot) @ (np.array(at, float) - 8) * k; return {'rotation': list(rot), 'translation': [round(float(v), 3) for v in np.clip(t, -80, 80)], 'scale': [round(float(k), 4)] * 3}
    def pose(s, gui=(24, 148, 0), size=6., hold=None, held='carry', frame=(0, 0, 0), fill=15.4, first=None, third=None, first_k=1., tilt=0, ground=None, head=None, left=0., **more):
        """gui: with the light of flat icons (light = 'front') a yaw near 150 shows a bright front, a darker side and a bright top. size: longest side in the world in sixteenths of a block. held: 'carry' (stands on the palm, front to the viewer), 'stick' (held by its lower end `hold`), 'sheet' (paper shown to the holder), 'pinch' (hangs from `hold`). left: wide things move this far in from the edge of the screen."""
        p = s.points(); lo, hi = p.min(0), p.max(0); c = (lo + hi) / 2; long = (hi - lo).max(); k = size / long; d = {}
        d['gui'] = s.fit(gui, fill)
        d['ground'] = ground or {'rotation': [0, 0, 0], 'translation': [round(float(-(c[0] - 8) * k), 3), round(float(-(lo[1] - 8) * k - 5), 3), round(float(-(c[2] - 8) * k), 3)], 'scale': [round(float(k), 4)] * 3}
        d['fixed'] = s.fit(frame, 11.5); d['on_shelf'] = {**s.fit((0, 180, 0), 13.5), 'rotation': [0, 180, 0]}; q = d['on_shelf']; y = float((lo[1] - 8) * q['scale'][0]); q['translation'][1] = round(-8 - y + .2, 3)
        base = np.array([c[0], lo[1], c[2]]); fk = 7.4 / long * first_k * (size / 6) ** .35
        if held == 'carry': d['thirdperson_righthand'] = third or s.grip((78, 0, 0), k, hold or base + (0, (hi[1] - lo[1]) * .12, 0), (0, .2, -1.6)); d['firstperson_righthand'] = first or s.grip((6, 205 + tilt, 0), fk, base, (-1.2 - left, 3.3, .6))
        elif held == 'stick': g = hold if hold is not None else base; d['thirdperson_righthand'] = third or s.grip((12, 180, 0), k, g, (0, 1.6, .6)); d['firstperson_righthand'] = first or s.grip((8, 200 + tilt, 14), fk * 1.25, g, (-.6, 3.4, .8))
        elif held == 'sheet': d['thirdperson_righthand'] = third or s.grip((60, 180, 0), k, hold if hold is not None else base, (0, .6, .4)); d['firstperson_righthand'] = first or s.grip((14, 196 + tilt, 4), fk * 1.15, base, (-1.8 - left, 3.2, 1))
        elif held == 'pinch': g = hold if hold is not None else np.array([c[0], hi[1], c[2]]); d['thirdperson_righthand'] = third or s.grip((90, 0, 0), k, g, (0, .4, -.6)); d['firstperson_righthand'] = first or s.grip((4, 200 + tilt, 0), fk * 1.1, g, (-1.8, 10.6, .4))
        d['head'] = head or s.fit((0, 0, 0), 10); d['head']['translation'][1] = d['head']['translation'][1] if head else round(float(-(lo[1] - 8) * d['head']['scale'][0] + 5.8), 3)
        d.update(more); s.show = d; return s
    def json(s, tex=None, **more): t = NS + (tex or 'item/' + s.name); return {'gui_light': s.light, 'textures': {'m': t, 'particle': t}, 'elements': s.elements, **({'display': s.show} if s.show else {}), **more}
    def save(s, A, skins=None, only=None, plain=True):
        """Writes models/item/<name>.json and its texture. With skins: a shared shape and one small child model per skin."""
        A = Path(A)
        if skins and only is None: s.bake(skins)
        else: s.bake()
        def put(p, o): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
        def pic(n, im): p = A / f'textures/item/{n}.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, optimize=True)
        if not skins: pic(s.name, s.images['']); put(A / f'models/item/{s.name}.json', s.json()); return [s.name]
        first = next(iter(skins)); out = []; put(A / f'models/item/{s.name}.json', s.json(f'item/{s.name}{first}'))
        for x in skins:
            n = s.name + x; pic(n, s.images[x]); out.append(n)
            if x: put(A / f'models/item/{n}.json', {'parent': NS + 'item/' + s.name, 'textures': {'m': NS + 'item/' + n, 'particle': NS + 'item/' + n}})
        return out

# ---------------------------------------------------------------- shapes more than one module needs
def seal(m, c, r=1.9, axis='z', mat='wax', mark=True):
    """A drop of sealing wax with a stamped middle; looks along -axis (axis z) or up (axis y)."""
    with m.at(c, (0, 0, 0) if axis == 'y' else (-90, 0, 0)):
        m.disc((0, 0, 0), r, 0, .42, mat); m.mid((r * .72, .17, r * .5), (r * .7, .34, r * .6), mat, (0, 20, 0)); m.mid((-r * .66, .16, -r * .62), (r * .7, .32, r * .5), mat, (0, 50, 0)); m.mid((-r * .2, .15, r * .92), (r * .5, .3, r * .5), mat); m.disc((0, 0, 0), r * .74, .42, .66, mat, hollow=r * .2)
        if mark: m.mid((0, .5, 0), (r * .22, .22, r * .9), mat); m.mid((r * .12, .5, 0), (r * .5, .2, r * .2), mat); m.mid((r * .28, .5, r * .28), (r * .2, .2, r * .44), mat)
def lines(w, h, rows, seed, ink='4A3444', paper=None, margin=1, gap=2, k=.8):
    """A picture with written lines, clear where nothing is written. rows: (from, to) or a number of lines."""
    im = np.zeros((h, w, 4), np.uint8); R = np.random.default_rng(seed); c = rgb(ink); rows = range(margin, h - margin, gap) if rows is None else rows
    for y in rows:
        x = margin; end = w - margin - (R.integers(0, max(2, w // 3)) if R.random() < .5 else 0)
        while x < end:
            n = int(R.integers(2, 5)); im[y, x:min(end, x + n)] = (*c, int(255 * k * (.75 + .25 * R.random()))); x += n + 1
    return Image.fromarray(im, 'RGBA')
def picture(rows, pal):
    """Pixel art from text. '.' stays clear."""
    rows = rows.split(); im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        assert len(r) == len(rows[0]), (y, r)
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), tuple(int(v) for v in rgb(pal[c])) + (255,))
    return im
def snitch(m, c, r=2.4, ball='gold', wing='feather', up=28, back=14, k=1., line='brass'):
    """A winged ball. up: degrees the wings are raised."""
    m.mats.setdefault('feather', Mat('8E9AB8 B4C0D8 D4DEEC EEF3FA FFFFFF', strands(.16, 1.1), .16))
    m.ball(c, r, ball, 8, 5); m.disc(c, r * 1.05, -r * .09, r * .09, line, 8); m.disc(c, r * 1.05, -r * .09, r * .09, line, 8, 'x')
    for q in (-1, 1):
        m.mid((c[0] + q * r * .95, c[1] + r * .2, c[2] + r * .2), (r * .4, r * .7, r * .7), line)
        with m.at((c[0] + q * r * .9, c[1] + r * .2, c[2] + r * .2), (0, -q * back, q * up)):
            for i, (l, w, y) in enumerate(((6.4, .95, .5), (5.9, .95, -.25), (5.1, .9, -.95), (4, .85, -1.55), (2.8, .8, -2.05))):
                m.limb((0, y * .4 * k, i * .13), (q * l * k, y * k * 1.15 + .1 * i, i * .13 + .5), w * k, wing, w * k * .55, n=2, flat=.2, over=.05)
            m.limb((0, .35 * k, -.12), (q * 5 * k, .85 * k, .2), .5 * k, ball, .3 * k, n=2)
