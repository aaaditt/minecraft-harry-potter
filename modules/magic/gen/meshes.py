#!/usr/bin/env python3
"""Everything of this module that moves, on bones: worn clothes, frog, spectators, riders, conjured creatures, Patronus animals, howler, map. python meshes.py [name ...]. Kit: rig.py; drawn by client/Mesh.java; poses are set in client/*.java."""
import math, sys
import numpy as np
sys.dont_write_bytecode = True
from rig import *
import rig
from items3d import HOUSE, CLOTH, FROG, frog, lerp, TAU
A = ASSETS; MESH = {}; Q = (-1, 1)
def mesh(f): MESH[f.__name__] = f; return f
def frame(m, p, y, out):
    """Pushes a group at p whose y runs along y and whose z looks along out."""
    y = np.array(y, float); y /= np.linalg.norm(y); z = np.array(out, float); z -= y * (z @ y); z /= np.linalg.norm(z); return m.at(tuple(p), euler(np.stack([np.cross(y, z), y, z], 1)))

# ================================================================ clothes. The wearer: head y 24..32, body x -4..4 y 12..24 z -2..2, right arm x 4..8, legs y 0..12. A bone body, arm_r, arm_l is laid on the limb of the same name
def tails(m, n, open_, top, hem, y1, y0, mat, lin, back=0., fold=.35, thick=.5, edge=None, seam=None, extra=None, w=1.16):
    """A skirt of n hanging strips, each on two bones: skirt<i> and skirt<i>b. back: how much lower it hangs behind."""
    for i in range(n):
        a = math.radians(open_ / 2 + (360 - open_) * (i + .5) / n); e = np.array((math.sin(a), -math.cos(a))); low = y0 - back * max(0, -math.cos(a)); d = fold * (i % 2); P = [np.array((e[0] * (top[0] + (hem[0] - top[0]) * k + d * k), y1 + (low - y1) * k, e[1] * (top[1] + (hem[1] - top[1]) * k + d * k))) for k in (0, .5, 1)]; out = (e[0] * top[1], 0, e[1] * top[0]); span = math.radians(360 - open_) / n
        with m.bone(f'skirt{i}', P[0], 'body'):
            for j in (0, 1):
                half = [span * (abs(e[0]) * r[1] + abs(e[1]) * r[0]) * w / 2 for r in ((np.array(top) + hem) / 2 * (1 - .18 * (1 - j)), np.array(hem) * (.93 + .07 * j))][j]
                def part():
                    L = np.linalg.norm(P[j + 1] - P[j])
                    with frame(m, P[j], P[j] - P[j + 1], out):
                        m.box((-half, -L - .1, 0), (half, .15, thick), mat); m.box((-half, -L - .1, -.3), (half, .1, .02), lin)
                        if edge and i in (0, n - 1): q = 1 if i == 0 else -1; m.box((-q * half - .1, -L - .12, -.35), (-q * half + q * .8, .1, thick + .12), edge)
                        if j and seam: m.box((-half - .03, -L - .14, -.34), (half + .03, -L + .75, thick + .06), seam)
                        if extra: extra(m, half, L, thick, i, j)
                        if j:
                            with m.bone(f'hem{i}', (0, -L, 0), f'skirt{i}b'): m.box((-half - .05, -L - .2, -.38), (half + .05, -L + .95, thick + .14), 'hem')
                if j:
                    with m.bone(f'skirt{i}b', P[1]): part()
                else: part()
def crest(m, c, k=1.):
    x, y, z = c; m.mid((x, y, z), (2 * k, 1.8 * k, .5), 'lining'); m.mid((x, y - .75 * k, z), (1.4 * k, 1.2 * k, .46), 'lining', (0, 0, 45)); m.mid((x, y + .1, z - .2), (.9 * k, 1.3 * k, .4), 'second'); m.mid((x, y + .3, z - .22), (1.4 * k, .45 * k, .4), 'second')
def sleeves(m, mat, lin, w=(4.7, 5.2, 6.4), y=(24.2, 17.6, 11.6), drop=1.3, cuff=None, extra=None):
    for q, n in ((1, 'arm_r'), (-1, 'arm_l')):
        with m.bone(n, (q * 5, 22, 0), 'root'):
            c = q * 6; m.box((c - 2.35, y[0] - 1, -2.35), (c + 2.35, y[0] + .15, 2.35), mat); m.mid((c + q * .3, y[0] - .1, 0), (4, .7, 4.2), mat, (0, 0, -q * 7))
            for a, b, y0, y1 in ((w[0], w[0] + .1, y[0] - .2, 20), (w[1] - .1, w[1] + .2, 20.1, y[1] - 1.6), (w[1] + .5, w[2] - .3, y[1] - 1.5, y[2] + 1.9)): m.box((c - a / 2, y1, -a / 2), (c + a / 2, y0, a / 2 + (b - a) * 1.2), mat)
            h = w[2] / 2                                                               # the mouth of the sleeve is open: four walls and its lining
            for s, z in ((mat, 0), (lin, .28)):
                t = .5 if s == mat else .3; r = h - z; d = drop - z; y2 = y[2] + (0 if s == mat else -.12)
                m.box((c - r, y2, -r), (c + r, y[2] + 2, -r + t), s); m.box((c - r, y2 - d, r + .7 - t), (c + r, y[2] + 2, r + .7), s)
                for k in Q: m.box((c + k * r, y2 - d * .5, -r), (c + k * (r - t), y[2] + 2, r + .7), s)
            if cuff: m.box((c - h - .1, y[2] + .2, -h - .1), (c + h + .1, y[2] + 1, h + .8), cuff)
            if extra: extra(m, c, q, h)
            with m.bone('trim_' + n[-1], (c, 14, 0), n): m.box((c - h - .12, y[2] + 1.2, -h - .12), (c + h + .12, y[2] + 1.8, h + .82), 'trim')
def house_skins(more=lambda a, b: {}): return {f'_{h}': {'lining': Mat(a, cloth(.1), .14), 'second': Mat(b, cloth(.06), .14), **more(a, b)} for h, (a, b) in CLOTH.items()}
TINTS = dict(trim=Mat('9A9A9A C8C8C8 F0F0F0 FFFFFF', cloth(.1), .1, tint=1), hem=Mat('8A5A18 C08A2A E8BA4E FFE08A FFF6C8', metal(.16), .14))
SHIRT = MATS['white'].but('8A8AA2 B8BAC8 DCDEE6 F2F3F6 FFFFFF')
def hood(m, mat, lin, k=1.):
    m.mid((0, 22.6, 3.7), (8.4, 2.4, 1.7), mat, (-12, 0, 0)); m.mid((0, 20.9, 4), (6.2, 2.4, 1.6), mat, (-6, 0, 0)); m.mid((0, 19.3, 3.8), (3.4, 1.8, 1.3), mat, (0, 0, 0)); m.mid((0, 23.6, 3.3), (6.6, .8, 1.6), lin, (-12, 0, 0))
    for q in Q: m.limb((q * 4.1, 23.6, 4.2), (q * .3, 18.5, 4.75), .75, lin, flat=.6, n=3)
    for q in Q: m.mid((q * 3.9, 23.6, 1.2), (1.9, 1.8, 5), mat, (0, q * 9, q * 20)); m.mid((q * 3.05, 24, 1), (.6, 1.4, 4.6), lin, (0, q * 9, q * 14))
@mesh
def school_robe():
    m = Rig('school_robe', mats=dict(robe=Mat('12101A 1F1D29 2C2938 3D394A 544F6B 766F92', cloth(.16, 2.3), .15), lining=Mat('5A5662'), second=Mat('C9C2B4'), shirt=SHIRT, jumper=Mat('4A4856 5E5C6C 767486 9290A2', knit(), .12), **TINTS))
    with m.bone('body', (0, 24, 0)):
        m.box((-4.55, 11.6, 1.9), (4.55, 24.15, 2.9), 'robe'); m.box((-1.5, 11.6, 2.6), (1.5, 21, 3.15), 'robe')
        for q in Q:
            m.box((q * 4.05, 11.6, -2.6), (q * 4.7, 24.1, 2.6), 'robe'); m.box((q * 2, 11.6, -2.95), (q * 4.6, 24.15, -2.1), 'robe'); m.box((q * 1.1, 23.7, -2.5), (q * 4.5, 24.35, 2.8), 'robe')
            m.limb((q * 1.75, 24.2, -2.75), (q * 2.35, 11.6, -3), 1.1, 'lining', flat=.45, n=2)
            m.mid((q * 1.25, 23.5, -2.75), (1.9, 1.1, .6), 'shirt', (0, 0, q * 26)); m.limb((q * .15, 20.4, -2.55), (q * 1.4, 23.2, -2.6), .45, 'second')
        m.box((-2.1, 11.6, -2.5), (2.1, 21.6, -2.05), 'jumper'); m.box((-1.6, 20, -2.42), (1.6, 24, -2.02), 'shirt'); m.box((-2.1, 11.5, -2.6), (2.1, 12.4, -2.1), 'second')
        m.mid((0, 22.9, -2.8), (1.15, 1.05, .7), 'lining', (0, 0, 0)); m.limb((0, 22.5, -2.75), (0, 16.8, -2.75), 1.05, 'lining', 1.45, n=2, flat=.3); m.mid((0, 16.7, -2.75), (1, 1, .4), 'lining', (0, 0, 45))
        for y in (21.4, 19.8, 18.2): m.mid((0, y, -2.82), (1.42, .45, .45), 'second', (0, 0, 22))
        crest(m, (-3.35, 19.9, -3.05)); hood(m, 'robe', 'lining');
        with m.bone('trim_b', (0, 18, 0)): [m.limb((q * 2.75, 24.1, -3.02), (q * 3.05, 11.6, -3.1), .5, 'trim', flat=.5) for q in Q]
    tails(m, 11, 46, (4.5, 2.6), (6.3, 5), 12.2, 1.6, 'robe', 'lining', edge='lining'); sleeves(m, 'robe', 'lining'); return m.save(A, house_skins())
@mesh
def dress_robe():
    m = Rig('dress_robe', mats=dict(robe=Mat('161024 251C38 372B4E 4C3F68 6A5C8C 968AB4', cloth(.2, 1.8), .14), lining=Mat('5A5662'), second=Mat('C9C2B4'), shirt=SHIRT, **TINTS))
    def brocade(m, half, L, t, i, j):
        if j: [m.mid((x, -L + 1.5, t + .05), (.65, .65, .2), 'gold', (0, 0, 45)) for x in ((-half / 2, half / 2) if half > 1.2 else (0,))]
    with m.bone('body', (0, 24, 0)):
        m.box((-4.55, 11.8, 1.9), (4.55, 24.15, 2.95), 'robe')
        for q in Q:
            m.box((q * 4.05, 11.8, -2.6), (q * 4.7, 24.1, 2.6), 'robe'); m.box((q * 2.3, 11.8, -2.95), (q * 4.6, 24.15, -2.1), 'robe'); m.box((q * 1.1, 23.7, -2.5), (q * 4.5, 24.35, 2.8), 'robe')
            m.limb((q * 1.5, 24.4, -2.8), (q * 3.1, 17.4, -3.2), 1.9, 'lining', 1.5, flat=.3, n=3); m.limb((q * 3.1, 17.4, -3.2), (q * 2.5, 11.8, -3.1), 1.3, 'lining', .9, flat=.35, n=2); m.limb((q * 2.45, 24.4, -2.85), (q * 3.95, 17.3, -3.25), .4, 'second'); m.limb((q * 3.9, 17.3, -3.25), (q * 3, 11.8, -3.15), .4, 'second')
            m.mid((q * .95, 23.2, -3.05), (1.6, 1.2, .55), 'lining', (0, 0, q * 14)); m.mid((q * 1.25, 24.3, -2.4), (1.7, 1.1, .8), 'shirt', (0, 0, q * 16)); m.disc((q * 3.9, 23, -3), .75, -.3, .35, 'gold', 8, 'z')
        m.box((-2.6, 11.7, -2.5), (2.6, 24, -2.05), 'shirt'); [m.box((x, 13.4, -2.66), (x + .55, 22.6, -2.4), 'shirt') for x in (-1.75, -.95, .4, 1.2)]; m.box((-2.7, 11.6, -2.8), (2.7, 13.4, -2.1), 'lining'); m.box((-2.72, 13.2, -2.85), (2.72, 13.6, -2.1), 'second'); m.mid((0, 23.2, -3.15), (.8, .8, .7), 'second')
        for y in (21, 18.8, 16.6, 14.6): m.mid((0, y, -2.72), (.55, .55, .35), 'gold', (0, 0, 45))
        m.path([(-.4, 15.6, -2.85), (.9, 14.2, -2.95), (2.6, 15, -3.2)], .35, 'gold'); m.box((-4, 23.6, 1.6), (4, 25.2, 3), 'lining'); m.mid((0, 22.3, 3.1), (5.4, 2, .5), 'lining', (0, 0, 0)); [m.mid((x, 21.5, 3.2), (.7, .7, .4), 'gold', (0, 0, 45)) for x in (-1.8, 0, 1.8)]
        with m.bone('trim_b', (0, 18, 0)): m.box((-4.8, 14, -2.9), (-4.6, 14.5, 3), 'trim')
    tails(m, 12, 84, (4.5, 2.6), (6, 5.4), 12.4, 3.4, 'robe', 'lining', back=1.9, fold=.5, edge='second', seam='second', extra=brocade)
    def lace(m, c, q, h): m.box((c - 2.6, 10.3, -2.6), (c + 2.6, 12.6, 2.7), 'shirt'); [m.mid((c + a * 2.4, 10.3, b * 2.4), (1.1, 1.3, 1.1), 'shirt', (0, 45, 0)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; m.mid((c + q * (h + .05), 14.4, 0), (.4, .7, .7), 'gold')
    sleeves(m, 'robe', 'lining', (4.7, 5, 5.7), (24.2, 17.6, 12.2), .7, 'second', lace); return m.save(A, house_skins())
@mesh
def dragonhide_coat():
    m = Rig('dragonhide_coat', mats=dict(robe=Mat('240B08 42150F 682A1A 8A4026 B8663A E8A468', scales(.22, 1.4), .1), lining=Mat('1E120E 34201A 4C3226 6A4A38', leather()), plate=Mat('34110C 5E2116 8E3A22 BC633A ECAC70', gloss(.22), .2), horn=Mat('5A4630 96805A C8B48C EEE2C0', strands(.12), .1), **TINTS)); R = np.random.default_rng(3)
    def shingles(m, half, L, t, i, j):
        for r in range(3 if j else 2): k = 2 if half > 1.1 else 1; [m.mid(((x + .5) * 2 * half / k - half + (r % 2) * .3, -1.1 - r * 1.75, t + .12), (1.5, 1.7, .4), 'plate', (-13, 0, 45 * 0 + (x * 2 - k + 1) * 5)) for x in range(k)]
    with m.bone('body', (0, 24, 0)):
        m.box((-4.55, 11.6, 1.9), (4.55, 24.15, 2.9), 'robe'); m.box((-4.6, 11.6, -2.95), (4.6, 24.1, -2.1), 'robe'); m.box((.3, 11.6, -3.25), (4.5, 23.4, -2.8), 'robe'); m.box((.1, 11.5, -3.35), (.8, 23.6, -2.8), 'lining')
        for q in Q: m.box((q * 4.05, 11.6, -2.6), (q * 4.7, 24.1, 2.6), 'robe'); m.box((q * 1.1, 23.7, -2.5), (q * 4.5, 24.35, 2.8), 'robe'); m.mid((q * 2.7, 25, -.3), (.9, 2.9, 5.4), 'lining', (0, q * 6, -q * 15)); m.mid((q * 3.15, 24.9, -.3), (.5, 2.3, 5.2), 'robe', (0, q * 6, -q * 15)); m.mid((q * 1.8, 23.2, -3.2), (2, 2.4, .6), 'lining', (0, 0, q * 24))
        m.mid((0, 25.1, 2.7), (5.6, 3, .9), 'lining', (-10, 0, 0)); m.mid((0, 24.9, 3.15), (5.2, 2.4, .5), 'robe', (-10, 0, 0))
        for r in range(6):
            for c in range(5 - r % 2): m.mid(((c - 2 + (r % 2) * .5) * 1.85, 22.2 - r * 1.75, 3.05), (1.7, 2, .5), 'plate', (-12, 0, 0))
        for i in range(5): m.limb((0, 23.2 - i * 2.4, 3.2), (0, 23.9 - i * 2.4, 5 - i * .25), 1, 'horn', .35, n=2)
        for y in (21, 18.4, 15.8): m.box((-1.9, y - .4, -3.6), (2.6, y + .4, -3.1), 'hide'); m.mid((1.1, y, -3.6), (1.1, 1.2, .5), 'gold'); m.mid((1.1, y, -3.75), (.45, .55, .4), 'black')
        for r in range(2): [m.mid((q * (3.4 - r * .2) , 21.8 - r * 1.6, -3.3), (1.7, 1.9, .4), 'plate', (12, 0, 0)) for q in Q]
        m.box((-4.9, 11.7, -3.5), (4.9, 13.1, 3.1), 'hide'); m.mid((.3, 12.4, -3.6), (2, 1.9, .6), 'gold'); m.mid((.3, 12.4, -3.8), (.9, .8, .5), 'black'); m.box((-3.9, 10.6, -3.6), (-2.2, 12.6, -2.9), 'lining')
        with m.bone('trim_b', (0, 18, 0)): m.box((4.65, 14, -2.6), (4.75, 14.5, 2.6), 'trim')
    tails(m, 10, 26, (4.6, 2.7), (5.7, 4.2), 12, 5, 'robe', 'lining', fold=.2, edge='lining', extra=shingles)
    def guard(m, c, q, h):
        for i in range(3): m.mid((c + q * (.6 + i * .5), 24.4 - i * 1.7, 0), (4.6 - i * .5, .8, 5.6 - i * .3), 'plate', (0, 0, -q * (10 + i * 16)))
        m.limb((c + q * 1, 24.6, 0), (c + q * 1.9, 26.4, .3), 1.1, 'horn', .35, n=3); m.limb((c + q * 2.1, 23, 0), (c + q * 3.6, 24, .3), .9, 'horn', .3, n=2)
        for r in range(3): m.mid((c + q * (h - .1), 19.2 - r * 1.5, 0), (.4, 1.7, 2.4), 'plate', (0, 0, q * 12))
        m.box((c - h - .15, 13.4, -h - .15), (c + h + .15, 14.3, h + .85), 'hide'); m.mid((c + q * .4, 13.9, -h - .25), (.9, 1.1, .4), 'gold')
    sleeves(m, 'robe', 'lining', (4.7, 5, 5.4), (24.2, 17.6, 12), .4, 'lining', guard); return m.save(A, {'': {}})
@mesh
def scarf():
    m = Rig('scarf', mats=dict(first=Mat('5A5662'), second=Mat('C9C2B4'), glow=Mat('C9C2B4')))
    def coil(rx, rz, y, tilt, off, n=12, h=1.25):
        with m.at((0, y, .2), tilt):
            for i in range(n):
                a0, a1 = TAU * i / n + off, TAU * (i + 1) / n + off; p = np.array((math.sin(a0) * rx, 0, -math.cos(a0) * rz)); q = np.array((math.sin(a1) * rx, 0, -math.cos(a1) * rz)); d = q - p; L = np.linalg.norm(d); c = (p + q) / 2
                with m.at(tuple(c), (0, -math.degrees(math.atan2(d[2], d[0])), 0)): m.box((-L / 2 - .25, -h, -.95), (L / 2 + .25, h, .95), 'first' if i % 2 else 'second'); m.box((-L / 2 - .1, h - .1, -.6), (L / 2 + .1, h + .3, .6), 'first' if i % 2 else 'second')
    def tail(name, x, y, z, s, n):
        """n stripes on two bones, fringe at the end"""
        for j in (0, 1):
            with m.bone(name + ('2' if j else ''), (x, y - j * n / 2 * 1.75, z), name if j else 'body'):
                for i in range(n // 2 * j, n // 2 if not j else n): m.mid((x + (i % 3 - 1) * .06, y - 1.75 * (i + .5), z), (3.1 + .14 * (i % 2), 1.85, .95 + .1 * (i % 2)), 'second' if i % 2 else 'first')
                if j: [m.limb((x - 1.25 + i * .62, y - 1.75 * n + .1, z), (x - 1.3 + i * .66, y - 1.75 * n - 1.4 - .2 * (i % 2), z), .42, 'glow' if i % 2 else 'second') for i in range(5)]
    with m.bone('body', (0, 24, 0)):
        coil(5.2, 4.3, 23.4, (-4, 0, 5), 0); coil(4.9, 4.2, 25.1, (7, 0, -6), .4, h=1.1); m.mid((-2.5, 23.2, -4.6), (3.7, 3, 1.9), 'first', (0, 0, -14)); m.mid((-2.5, 23.1, -5.5), (1.6, 3.2, .5), 'second', (0, 0, -14))
        tail('tail_f', -2.7, 22, -4.3, -1, 8); tail('tail_b', 2.2, 23.4, 4.5, 1, 6)
    return m.save(A, {f'_{h}_{g}': {'first': Mat(a, cloth(.12, 1.4), .16), 'second': Mat(b, cloth(.1, 1.4), .16), 'glow': Mat('E0B04A', glow=6) if g else Mat(b, cloth())} for g in (0, 1) for h, (a, b) in CLOTH.items()})
def body(arm=0, legs=0, slim=False):
    """A stand-in wearer for the pictures."""
    im = np.full((4, 4, 4), 255.); im[..., :3] = (196, 160, 134); lg = im.copy(); lg[..., :3] = (70, 74, 92); out = []
    def b(lo, hi, piv, rx, t):
        R = turn((rx, 0, 0)); lo, hi, piv = (np.array(v, float) for v in (lo, hi, piv))
        for f in FACE.values(): o, du, dv = (np.array(v, float) for v in f[3](lo, hi)); w, h = (hi - lo)[f[0]], (hi - lo)[f[1]]; T = lambda p: (R @ (p - piv) + piv) / 16; out.append((T(o), R @ du * w / 16, R @ dv * h / 16, R @ np.array(f[2], float), (0, 0, 1, 1), t, 0, None))
    b((-4, 24, -4), (4, 32, 4), (0, 24, 0), 0, im); b((-4, 12, -2), (4, 24, 2), (0, 24, 0), 0, im); b((4, 12, -2), (8, 24, 2), (5, 22, 0), arm, im); b((-8, 12, -2), (-4, 24, 2), (-5, 22, 0), -arm, im); b((0, 0, -2), (4, 12, 2), (2, 12, 0), -legs, lg); b((-4, 0, -2), (0, 12, 2), (-2, 12, 0), legs, lg); return out
def walk(n, a=28, arm=24):
    """Skirt strips as the game bends them."""
    p = {'arm_r': (arm, 0, 0), 'arm_l': (-arm, 0, 0)}; return p

# ================================================================ creatures
def loft(m, secs, mat, over=.25, **k):
    """A rounded body along sections (x, y, z, width, height): three crossed boxes for each piece."""
    for (x0, y0, z0, w0, h0), (x1, y1, z1, w1, h1) in zip(secs, secs[1:]):
        a, b = np.array((x0, y0, z0), float), np.array((x1, y1, z1), float); L = np.linalg.norm(b - a); w, h = (w0 + w1) / 2, (h0 + h1) / 2; up = (0, 1, 0) if abs((b - a)[1]) < L * .8 else (0, 0, -1)
        with frame(m, a, b - a, up): [m.box((-w * p / 2, -over, -h * q / 2), (w * p / 2, L + over, h * q / 2), mat, **k) for p, q in ((1, .56), (.84, .84), (.56, 1))]
@mesh
def frog_():
    """The chocolate frog alive. Bones: body (squash), throat, head, thigh, shin, foot, arm."""
    m = Rig('frog', px=2, mats=FROG)
    with m.at((0, 0, 0), (0, 0, 0), .5):
        with m.bone('body', (0, 3, 2)):
            with m.at((0, 3.2, 1.4), (-14, 0, 0), about=(0, 3.2, 1.4)):
                loft(m, ((0, 3.4, 5.6, 4, 2.6), (0, 3.6, 4, 7, 4.2), (0, 3.6, 1, 8, 5), (0, 3.5, -2, 6.6, 4.2)), 'choc'); m.mid((0, 1.7, .4), (5.6, 1.6, 6), 'milk')
                for x in (-1.5, 1.5): m.mid((x, 6, 1.6), (.7, .5, 4.4), 'shine')
                for x, z in ((0, 3), (-2.6, 2), (2.7, 1), (.6, 0)): m.mid((x, 5.8 if abs(x) < 1 else 5.2, z), (.8, .5, .8), 'shine', (0, 45, 0))
            with m.bone('head', (0, 5, -2)):
                m.mid((0, 5.6, -3.2), (7.8, 2.6, 4.4), 'choc'); m.mid((0, 5.5, -5.8), (6, 2.2, 1.6), 'choc'); m.mid((0, 5.4, -6.8), (3.8, 1.7, .9), 'choc'); m.mid((0, 4.1, -3.5), (7.2, .5, 4.4), 'line'); m.mid((0, 4.1, -6.1), (5.4, .5, 1.5), 'line'); m.mid((0, 7.1, -2.8), (4.4, .6, 3), 'choc')
                for q in Q: m.mid((q * 2.6, 7.4, -3.8), (2.5, 2.2, 2.6), 'choc'); m.mid((q * 2.6, 8.6, -3.7), (1.8, .5, 1.9), 'shine'); m.mid((q * 2.9, 7.6, -5.15), (1.5, 1.4, .3), 'eye'); m.mid((q * 3.95, 7.6, -4.1), (.3, 1.4, 1.3), 'eye'); m.mid((q * 2.6, 8.05, -5.35), (.5, .5, .2), 'cream'); m.mid((q * .7, 6, -7.35), (.35, .35, .2), 'line')
                with m.bone('throat', (0, 3.6, -3.6)): m.mid((0, 3.3, -3.8), (6.6, 1.3, 4.8), 'milk'); m.mid((0, 2.7, -3.6), (4.6, .9, 3.4), 'milk')
            for q, s in ((1, 'r'), (-1, 'l')):
                with m.bone('arm_' + s, (q * 3, 3.8, -2.2)):
                    m.limb((q * 3, 3.8, -2.2), (q * 4.5, 2.2, -2.6), 1.7, 'choc', over=.4); m.limb((q * 4.5, 2.2, -2.6), (q * 4, .5, -4), 1.35, 'choc', over=.3); [m.limb((q * 4, .4, -4), (q * 4.3 + k * .95, .35, -5.6 + .35 * abs(k)), .65, 'choc', over=.15) for k in (-1, 0, 1)]
                with m.bone('thigh_' + s, (q * 3, 3.2, 4)):
                    m.limb((q * 3, 3.2, 4.2), (q * 5.8, 4.4, 0), 3, 'choc', 2.5, over=.6, n=2)
                    with m.bone('shin_' + s, (q * 5.8, 4.2, 0)):
                        m.limb((q * 5.8, 4.2, 0), (q * 5.2, 1, 4.2), 1.9, 'choc', 1.4, over=.5, n=2)
                        with m.bone('foot_' + s, (q * 5.2, .9, 4.2)):
                            m.limb((q * 5.2, .8, 4.2), (q * 6.4, .5, -.4), 1.3, 'choc', 1.1, over=.3); [(m.limb((q * 6.4, .45, 0), (q * 6.6 + k * 1.3, .4, -2.2 + .5 * abs(k)), .75, 'choc', over=.2), m.mid((q * 6.6 + k * 1.3, .4, -2.2 + .5 * abs(k)), (1, .8, 1), 'choc')) for k in (-1, 0, 1)]
    return m.save(A)
SKINS = ['E8BE98', '8E5E3C', 'F0CDB0', '6A4430', 'E2B48C', 'D8A57C', 'F2D4BC', 'B98058']; HAIRS = ['A8582A', '1E1614', 'C8A858', '1A1210', '4A2E1C', '2A1C18', '8A3A20', '6A5030']
@mesh
def crowd():
    """Eight spectators, bones p0..p7 (arms p0r, p0l), and the same eight in three boxes for far away: q0..q7. 26 units tall, on their feet."""
    m = Rig('crowd', px=1, mats=dict(robe=Mat('1A1822 2A2836 3E3A4C 565068', cloth(.12), .1), house=Mat('A3262C', cloth(.06), .1), gold=Mat('E0B04A', cloth(.06), .1), face=Mat('2A2030', flatpaint(), 0), **{f's{i}': Mat(c, grain(.03), .06) for i, c in enumerate(SKINS)}, **{f'h{i}': Mat(c, strands(.14), .12) for i, c in enumerate(HAIRS)}))
    for i in range(8):
        s, h = f's{i}', f'h{i}'
        with m.bone(f'p{i}', (0, 0, 0)):
            m.box((-3.4, 9, -2), (3.4, 18.4, 2), 'robe'); m.box((-4.2, 4, -2.8), (4.2, 9.2, 2.8), 'robe'); m.box((-4.7, 1, -3.3), (4.7, 4.4, 3.3), 'robe'); m.box((-2.8, 0, -3), (2.8, 1.2, 1.6), 'face'); m.box((-.8, 3, -3.45), (.8, 18, -1.9), 'house')
            m.box((-3.3, 17.6, -2.7), (3.3, 19.6, 2.7), 'house'); m.box((-3.4, 18.1, -2.8), (3.4, 18.8, 2.8), 'gold'); m.box((1, 12, -2.9), (2.9, 17.8, -2), 'house'); m.box((.95, 13.6, -3), (2.95, 15, -2), 'gold')
            m.box((-3, 19.4, -3), (3, 25.2, 3), s); [m.box((q * 1.9, 21.8, -3.15), (q * .8, 23.1, -2.9), 'face') for q in Q]; m.box((-.9, 20.3, -3.15), (.9, 20.3 + (1.1 if i % 3 == 0 else .5), -2.9), 'face')
            m.box((-3.3, 24, -3.3), (3.3, 26.2, 3.3), h); m.box((-3.4, (18 if i in (1, 2, 5, 6) else 21), -1), (3.4, 25, 3.5), h)
            if i in (2, 7): m.box((-4.6, 25.4, -4.6), (4.6, 26, 4.6), 'house'); m.box((-2.8, 25.9, -2.8), (2.8, 28.6, 2.8), 'house'); m.box((-2, 28.5, -1.6), (1.8, 31, 2.2), 'house', (-12, 0, 0)); m.box((-2.9, 26, -2.9), (2.9, 26.8, 2.9), 'gold')
            if i == 4: m.box((-3.5, 25, -3.5), (3.5, 27.4, 3.5), 'house'); m.box((-3.6, 25, -3.6), (3.6, 26, 3.6), 'gold'); m.mid((0, 28, 0), (2, 2, 2), 'gold')
            if i == 6: [m.mid((q * 3.6, 24.4, 1), (1.6, 2.6, 2), h) for q in Q]
            for q, n in ((1, 'r'), (-1, 'l')):
                with m.bone(f'p{i}{n}', (q * 4, 17.6, 0)):
                    m.box((q * 3.2, 10.4, -1.5), (q * 5.8, 18.2, 1.5), 'robe'); m.box((q * 3, 8.4, -1.9), (q * 6.2, 11, 1.9), 'robe'); m.box((q * 3.1, 10, -2), (q * 6.3, 10.7, 2), 'house'); m.box((q * 3.6, 6.6, -1), (q * 5.4, 8.6, 1), s)
                    if i == 3 and q > 0: m.box((4.2, -9, -.4), (4.9, 8, .4), 'gold'); m.box((4.4, -8.6, .2), (4.7, -1.4, 9.6), 'house'); m.box((4.35, -8.6, 3.6), (4.75, -1.4, 6), 'gold')
                    if i == 0: m.box((q * 3.3, 4.6, -.35), (q * 5.7, 7, .35), 'gold')
        with m.bone(f'q{i}', (0, 0, 0)): m.box((-4.4, 0, -2.8), (4.4, 18.4, 2.8), 'robe', faces='nsweu'); m.box((-3.4, 17.4, -2.9), (3.4, 19.5, 2.9), 'house', faces='nswe'); m.box((-3.2, 19.4, -3.1), (3.2, 26, 3.1), h if i != 7 else 'house', faces='nsweu', art={'n': Image.new('RGBA', (6, 7), tuple(int(SKINS[i][k:k + 2], 16) for k in (0, 2, 4)) + (255,))})
    return m.save(A, {f'_{h}': {'house': Mat(CLOTH[h][0], cloth(.06), .1), 'gold': Mat(CLOTH[h][1], cloth(.06), .1)} for h in HOUSE[1:]})
DIGIT = ['010110010010111', '110001010100111', '110001010001110', '101101111001001', '111100110001110', '011100111101111', '111001010010010']
@mesh
def rider():
    """A player: tint 1 skin, tint 2 hair. Bones hair0..3 and goggles are choices, n1..n7 the number on the back. Stands 32 tall; the game sits it on the broom."""
    m = Rig('rider', mats=dict(skin=Mat('A8A09C CCC6C2 E8E4E0 FFFCFA', grain(.04), .08, tint=1), hair=Mat('686060 A09898 D4CECE FFFAFA', strands(.2), .14, tint=2), kit=Mat('A3262C', cloth(.12, 1.8), .14), second=Mat('E0B04A', cloth(.08), .14), pad=Mat('3A1E12 5C3220 844C30 B07048 DCA478', leather(), .18), breech=Mat('8A8270 B4AC96 D8D0BA F0EAD8', cloth(.1), .1), num=Mat('C8C4BC F4F0E6 FFFFFF', flatpaint(), .05), lens=Mat('3A6A8A 78B4D0 C8ECF8 FFFFFF', glassy(), .2), white=MATS['white'], lip=Mat('9A5048', flatpaint(), 0)))
    with m.bone('hips', (0, 12, 0)):
        m.box((-3.8, 10.4, -2.2), (3.8, 13, 2.3), 'breech'); m.box((-4.2, 12.2, -2.6), (4.2, 13.6, 2.7), 'pad'); m.mid((0, 12.9, -2.7), (1.7, 1.5, .5), 'gold')
        with m.bone('body', (0, 12.6, 0)):
            loft(m, ((0, 12.6, 0, 8, 4.6), (0, 18, 0, 8.4, 5), (0, 24, 0, 8.2, 4.6)), 'kit'); m.box((-4.3, 15.4, -2.65), (4.3, 16.9, 2.7), 'second'); m.mid((2.4, 21, -2.6), (1.8, 2, .4), 'second'); m.mid((2.4, 21, -2.75), (1, 1.1, .4), 'gold', (0, 0, 45))
            for q in Q: m.limb((q * .3, 20.8, -2.6), (q * 2, 24, -2.5), .8, 'second', flat=.5); m.mid((q * 1.4, 24.1, 0), (2.2, 1.4, 4.6), 'second', (0, 0, -q * 14)); m.mid((q * 4.4, 23.9, 0), (3.2, 1.6, 5.2), 'pad', (0, 0, -q * 14)); m.mid((q * 4.6, 24.6, 0), (2.4, .7, 4), 'pad', (0, 0, -q * 14))
            with m.bone('cape', (0, 23.6, 2.6)):
                m.box((-4.3, 17, 2.55), (4.3, 24, 3.1), 'kit'); m.box((-4.4, 23.2, 2.4), (4.4, 24.4, 3.3), 'second')
                for d in range(7):
                    with m.bone(f'n{d + 1}', (0, 20, 3)): [m.box((k % 3 - 1.5, 22.4 - k // 3, 3), (k % 3 - .5, 21.4 - k // 3, 3.3), 'num', faces='sweud') for k in range(15) if DIGIT[d][k] == '1']
                with m.bone('cape2', (0, 17, 2.8)):
                    m.box((-4.8, 10.6, 2.55), (4.8, 17.1, 3.1), 'kit')
                    with m.bone('cape3', (0, 10.6, 2.8)): m.box((-5.4, 4.4, 2.55), (5.4, 10.7, 3.1), 'kit'); m.box((-5.45, 4.3, 2.5), (5.45, 5.4, 3.15), 'second')
            with m.bone('head', (0, 24.4, 0)):
                m.box((-1.6, 23.6, -1.4), (1.6, 25.4, 1.6), 'skin'); m.box((-3.6, 24.8, -3.6), (3.6, 31.6, 3.4), 'skin'); m.box((-3, 24.4, -3.4), (3, 25.2, 2), 'skin'); m.mid((0, 27.4, -3.9), (1.1, 1.6, 1), 'skin'); m.box((-1.1, 25.6, -3.75), (1.1, 26, -3.5), 'lip')
                for q in Q: m.box((q * 2.7, 27.9, -3.72), (q * 1, 29.3, -3.5), 'white'); m.box((q * 1.9, 27.9, -3.8), (q * 1.1, 29.2, -3.55), 'black'); m.box((q * 3, 29.8, -3.9), (q * .9, 30.3, -3.5), 'hair'); m.mid((q * 3.8, 28, 0), (.7, 1.8, 1.3), 'skin')
                m.box((-3.8, 30.4, -3.8), (3.8, 32.4, 3.8), 'hair'); m.box((-3.85, 27.4, .6), (3.85, 31.6, 4), 'hair')
                with m.bone('goggles', (0, 28.6, -4)): m.box((-3.8, 28, -3.7), (3.8, 28.9, 4.1), 'pad'); [(m.disc((q * 1.8, 28.6, -4), 1.45, -.4, .4, 'brass', 8, 'z', hollow=.4), m.disc((q * 1.8, 28.6, -4), 1.1, -.1, .2, 'lens', 8, 'z')) for q in Q]
                with m.bone('hair0', (0, 32, 0)): [m.mid((x, 32.2, z), (2.4, 1.8, 2.4), 'hair', (x * 9, x * 31, z * 8)) for x in (-2.4, 0, 2.4) for z in (-2.8, 0, 2.6)]
                with m.bone('hair1', (0, 30, 3.6)): m.box((-4.1, 22.6, 1.6), (4.1, 31, 4.5), 'hair'); [m.box((q * 3.5, 24, -2), (q * 4.3, 31.6, 3), 'hair') for q in Q]
                with m.bone('hair2', (0, 30, 4)): m.mid((0, 30.4, 4.7), (2.4, 2.4, 2), 'hair'); m.mid((0, 30.4, 5.4), (1.4, 1.4, .6), 'second'); loft(m, ((0, 30.2, 5.6, 2.6, 2.4), (0, 27.6, 7.4, 2.8, 2.4), (0, 23.6, 7.8, 1.2, 1)), 'hair')
                with m.bone('hair3', (0, 32, 0)): [m.mid((4 * math.cos(a), 30.4 + 1.9 * math.sin(a * 2.7), 3.6 * math.sin(a) + .6), (2.4, 2.4, 2.4), 'hair', (i * 20, i * 33, 0)) for i, a in enumerate(np.linspace(-.35, 3.5, 9))]; [m.mid((x, 32.6, z), (2.6, 2, 2.6), 'hair', (z * 9, 40, x * 9)) for x in (-1.8, 1.8) for z in (-2, 1.6)]
            for q, n in ((1, 'r'), (-1, 'l')):
                with m.bone('arm_' + n, (q * 5.2, 22.6, 0)):
                    loft(m, ((q * 5.8, 23.8, 0, 3.8, 4.2), (q * 5.9, 17.8, 0, 3.6, 3.8)), 'kit'); m.box((q * 3.95, 19.6, -2.15), (q * 7.8, 20.8, 2.15), 'second')
                    with m.bone('fore_' + n, (q * 5.9, 18, 0)):
                        m.box((q * 4.3, 15, -1.7), (q * 7.5, 18.3, 1.7), 'kit'); m.mid((q * 7, 18, 0), (1.6, 2.6, 2.6), 'pad'); m.box((q * 4, 12.4, -2), (q * 7.8, 16, 2), 'pad'); m.box((q * 3.8, 15.2, -2.2), (q * 8, 16.2, 2.2), 'pad'); m.box((q * 4.3, 10.8, -1.7), (q * 7.5, 12.6, 1.7), 'pad'); m.mid((q * 4.3, 11.8, -1.5), (1.1, 1.8, 1.1), 'pad')
        for q, n in ((1, 'r'), (-1, 'l')):
            with m.bone('leg_' + n, (q * 2, 11.6, 0)):
                m.box((q * .15, 6, -2), (q * 4.1, 12, 2.1), 'breech')
                with m.bone('shin_' + n, (q * 2.1, 6.2, 0)): m.box((q * .35, 1.4, -1.8), (q * 3.95, 6.4, 1.9), 'pad'); m.box((q * .1, 5, -2.2), (q * 4.2, 6.6, 2.2), 'pad'); m.mid((q * 2.1, 6.4, -2.1), (2.8, 3, .9), 'pad'); m.box((q * .3, 0, -3.4), (q * 4, 2, 2), 'pad'); m.box((q * .2, -.3, -3.6), (q * 4.1, .3, 2.1), 'black'); [m.box((q * .25, y, -2), (q * 4.05, y + .5, 2.1), 'black') for y in (2.6, 4)]
    return m.save(A, {f'_{h}': {'kit': Mat(CLOTH[h][0], cloth(.12, 1.8), .14), 'second': Mat(CLOTH[h][1], cloth(.08), .14)} for h in HOUSE[1:]})
@mesh
def serpent():
    """Lies along z, head north. Bones: t1..t9 to the tail, n1..n4 to the head, head, jaw, tongue."""
    dia = lambda c: np.where(np.abs((c.u + c.R * 0) % 3.2 - 1.6) + np.abs(c.v % 3.2 - 1.6) < 1.05, -.42, .06) + .08 * (noise(c.P, .8, 3) - .5)
    m = Rig('serpent', mats=dict(skin=Mat('12301A 1E4A26 337038 549A48 8CC466 D4EE98', dia, .12), belly=Mat('7A7A40 A8AA5E D2D486 F2F2B8', scales(.18, 1.1), .08), mouth=Mat('5A1424 8E2438 C44A5A', gloss(), .1), fang=Mat('D8D0B8 F8F4E4 FFFFFF', flatpaint(), .1), eye=Mat('A86A08 F0B820 FFF08A', flatpaint(), .1, glow=8)))
    def seg(z0, z1, w0, w1, y=0):
        h = lambda w: w * .86; loft(m, ((0, h(w0) / 2, z0, w0, h(w0)), (0, h(w1) / 2, z1, w1, h(w1))), 'skin', over=.35); m.box((-w0 * .27, -.02, min(z0, z1) - .2), (w0 * .27, .25, max(z0, z1) + .2), 'belly')
    W = [4.4, 4.7, 4.8, 4.7, 4.4, 3.9, 3.3, 2.6, 1.8, 1, .4]
    with m.bone('mid', (0, 2, 0)):
        seg(-1.8, 1.8, 4.3, 4.4); par = 'mid'
        for i in range(10):
            with m.bone(f't{i + 1}', (0, W[i] * .43, 1.8 + 3.3 * i), par): seg(1.8 + 3.3 * i, 5.1 + 3.3 * i, W[i], W[i + 1])
            par = f't{i + 1}'
        par = 'mid'
        for i in range(4):
            z = -1.8 - 3 * i
            with m.bone(f'n{i + 1}', (0, 1.9, z), par):
                seg(z, z - 3, 4.3 - i * .15, 4.2 - i * .15)
                if i > 1: [m.mid((q * 2.5, 2.2, z - 1.5), (2.6 if i == 3 else 1.8, .8, 3), 'skin', (0, 0, -q * 14)) for q in Q]
            par = f'n{i + 1}'
        with m.bone('head', (0, 1.9, -13.8), 'n4'):
            loft(m, ((0, 2, -13.4, 4, 3.4), (0, 2.2, -15.4, 5.6, 3.4), (0, 2, -17.6, 5, 2.8), (0, 1.8, -20.4, 3, 1.8)), 'skin'); m.box((-2.2, .7, -19.8), (2.2, 1, -14.4), 'mouth')
            for q in Q: m.mid((q * 2.15, 3.1, -16.8), (1.3, 1, 1.9), 'skin', (0, q * 10, -q * 12)); m.mid((q * 2.6, 2.6, -17), (.5, .9, 1.3), 'eye', (0, q * 12, 0)); m.mid((q * 2.82, 2.6, -17.05), (.2, .9, .35), 'black', (0, q * 12, 0)); m.limb((q * 1.2, 1.1, -19.2), (q * 1.15, -.7, -18.9), .5, 'fang', .2, n=2); m.mid((q * .7, 2.6, -20.4), (.35, .35, .3), 'black')
            with m.bone('jaw', (0, .8, -14.4)):
                m.box((-2.3, -.1, -17.4), (2.3, .7, -14.2), 'belly'); m.box((-1.7, .05, -20), (1.7, .7, -17.2), 'belly'); m.box((-1.4, .65, -19.4), (1.4, .8, -14.6), 'mouth')
                with m.bone('tongue', (0, .9, -18)): m.box((-.3, .8, -22.4), (.3, 1, -17), 'red'); [m.limb((0, .9, -22.2), (q * .8, 1.1, -24), .35, 'red') for q in Q]
    return m.save(A)
@mesh
def knight():
    """The stone knight of module bosses with a tabard, a plume and a tall shield. Bones as there."""
    B = rig.ASSETS.parents[2] / 'bosses/assets/hogwarts_saga'; m = Rig('knight', mats=dict(stone=Mat('3E3E44 58585E 76767A 94948F B4B2A8 D2D0C2', crust(.2), .18), cloth=Mat('4A1418 6E2226 943436 B8544E DC8C7A', cloth(.14, 2), .14), trim=Mat('6A5A2E 9A8240 C8AC58 EAD48A', metal(.14), .14), moss=Mat('3A4A24 52682E 728A3E 98AE58', crust(.24), .1)))
    m.geo(B / 'geckolib/models/entity/stone_knight.geo.json', next(B.glob('textures/**/stone_knight.png')), keep=True); piv = {n: np.array(p) for n, _, p in m.bones}; lo = {}
    for b in m.boxes: k = m.bones[b['bone']][0]; c, e = b['c'], np.abs(b['R']) @ b['h']; q = lo.setdefault(k, [c - e, c + e]); q[0] = np.minimum(q[0], c - e); q[1] = np.maximum(q[1], c + e)
    a, b = lo['chest']; h0, h1 = lo['head']; z = a[2] - .25; w = 3.2
    with m.bone('chest'):
        m.box((-w, a[1], z - .3), (w, b[1] - 4.5, z + .5), 'cloth'); m.box((-w - .3, a[1], z - .4), (-w + .4, b[1] - 4.5, z + .5), 'trim'); m.box((w - .4, a[1], z - .4), (w + .3, b[1] - 4.5, z + .5), 'trim'); y = (a[1] + b[1]) / 2 - 1; m.mid((0, y, z - .5), (3, 3, .6), 'trim', (0, 0, 45)); m.mid((0, y, z - .7), (1.8, 1.8, .6), 'stone', (0, 0, 45)); m.box((-w - .8, a[1] - .4, a[2] - .7), (w + .8, a[1] + 1.4, b[2] + .4), 'trim')
    with m.bone('tabard', (0, a[1] + .4, z), 'hips'): m.box((-w, a[1] - 8.6, z - .3), (w, a[1] + .6, z + .4), 'cloth'); m.box((-w - .2, a[1] - 9, z - .45), (w + .2, a[1] - 7.7, z + .5), 'trim'); [m.mid((x, a[1] - 9, z), (1.5, 1.5, .6), 'cloth', (0, 0, 45)) for x in (-2, 0, 2)]
    with m.bone('tabard_b', (0, a[1] + .4, b[2]), 'hips'): m.box((-w - .6, a[1] - 9, b[2] - .3), (w + .6, a[1] + .6, b[2] + .5), 'cloth'); m.box((-w - .8, a[1] - 9.4, b[2] - .4), (w + .8, a[1] - 8.2, b[2] + .65), 'trim')
    with m.bone('head'):
        for i in range(7): t = i / 6; m.mid((0, h1[1] - .4 + 1.9 * math.sin(t * 2.4) - t * 1.6, h0[2] + 1.6 + t * 9.4), (1.6, 3.2 - t, 2.4), 'cloth', (-20 + t * 80, 0, 0))
    s0, s1 = lo['shield']; c = (s0 + s1) / 2; out = -1 if c[0] < 0 else 1; x = (s0 if out < 0 else s1)[0]
    with m.bone('shield'):
        m.mid((x + out * .5, c[1] + 1, c[2]), (1, 15, 9.4), 'stone'); m.mid((x + out * .5, c[1] - 7, c[2]), (.96, 6.6, 6.6), 'stone', (45, 0, 0)); m.mid((x + out * 1, c[1] + 1.4, c[2]), (.6, 12.6, 7), 'cloth'); m.mid((x + out * 1.35, c[1] + 2, c[2]), (.6, 12, 1.6), 'trim'); m.mid((x + out * 1.35, c[1] + 4, c[2]), (.58, 1.6, 7), 'trim'); m.mid((x + out * 1.6, c[1] + 4, c[2]), (.9, 2.6, 2.6), 'trim', (45, 0, 0))
        for y in (c[1] + 8.2, c[1] - 4): [m.mid((x + out * 1, y, c[2] + q * 4), (.8, 1, 1), 'trim', (45, 0, 0)) for q in Q]
    print('   knight', {k: (v[0].round(1).tolist(), v[1].round(1).tolist()) for k, v in lo.items()} if '-v' in sys.argv else ''); return m.save(A)

@mesh
def decoy_():
    import things3d; m = Rig('decoy', mats=things3d.DECOY)
    with m.at((-8 * .9, 0, -9 * .9), k=.9): things3d.decoy(m, True)
    return m.save(A)
@mesh
def howler():
    """Floats around its middle at y 8. Bones: body, seal, flap (upper lip), teeth_u, teeth_l (hidden while shut), jaw (lower lip), tongue, tongue2, brow_r, brow_l, wing_r, wing_l, strip0..4 (ash). Closed at rest."""
    m = Rig('howler', px=3, mats=dict(env=Mat('4E0C0C 7E1614 AE2420 D23C30 EC6A50 FFB090', paper(.12), .16), inner=Mat('5A3A30 8E6A58 C8A088 E8CCB4', paper(), .1), mouth=Mat('1C0406 34080A 4C0E10', flatpaint(), 0), hot=Mat('E0661A F8963A FFC860 FFF0B0', flatpaint(.1), 0, 0, glow=14), tooth=Mat('C8B890 EEE2C0 FFF8E4', flatpaint(), .12), rib=Mat('7A1028 B82040 E04A68', cloth(.1), .1)))
    with m.bone('body', (0, 8, 0)):
        for j in range(5):
            with m.bone(f'strip{j}', (0, 3.6 + j * 2.1, .3)): y = 3 + j * 2.1; m.box((-7, y, .1), (7, y + 2.12, .8), 'env'); m.box((-6.4, y, -.1), (6.4, y + 2.12, .12), 'inner' if j > 3 else 'mouth')
        for q, n in ((1, 'r'), (-1, 'l')):
            with m.bone('wing_' + n, (q * 7, 8, .4)): [m.limb((q * 6.9, 5 + k * 1.5, .4), (q * (10.6 - abs(k - 1.5)), 4 + k * 2.6, 1), 2, 'env', .7, n=3, flat=.25) for k in range(4)]
            with m.bone('brow_' + n, (q * 3, 12, -.6)): m.mid((q * 3, 12.1, -.7), (4.4, 1.2, .8), 'env', (0, 0, q * 14)); m.mid((q * 2.9, 10.9, -.5), (2, 1.5, .5), 'hot', (0, 0, q * 14)); m.mid((q * 2.7, 10.9, -.75), (.7, .9, .3), 'black')
        with m.bone('flap', (0, 9.6, -.3)):
            for k in range(7): w = 6.9 - k * .96; m.box((-w, 9 - k * .8, -.9), (w, 9.82 - k * .8, -.3), 'env')
            with m.bone('teeth_u', (0, 8, -.5)): [m.limb((x, 9.2 - (5.6 - abs(x)) * .78, -.5), (x, 7.6 - (5.6 - abs(x)) * .86, -.55), 1.1, 'tooth', .25, n=2) for x in (-4.6, -2.8, -1, 1, 2.8, 4.6)]
            with m.bone('seal', (0, 4.6, -1)): m.disc((0, 4.5, -1.1), 1.7, -.4, .4, 'gold', 8, 'z'); m.mid((0, 4.5, -1.5), (1.2, 1.2, .4), 'wax', (0, 0, 45))
        with m.bone('jaw', (0, 3.4, -.1)):
            for k in range(4): w = 7 - k * .5; m.box((-w, 3 + k * 1.2, -.62), (w, 4.22 + k * 1.2, -.1), 'env')
            with m.bone('teeth_l', (0, 8, -.3)): [m.limb((x, 7.4, -.35), (x, 9, -.35), 1.1, 'tooth', .25, n=2) for x in (-5.2, -3.4, -1.7, 0, 1.7, 3.4, 5.2)]
            with m.bone('tongue', (0, 4, -.2)):
                m.box((-1.7, 3.8, -.3), (1.7, 7.6, .02), 'rib')
                with m.bone('tongue2', (0, 7.6, -.2)): m.box((-1.7, 7.5, -.32), (1.7, 11, 0), 'rib'); [m.mid((q * .85, 11, -.16), (1.2, 1.2, .3), 'rib', (0, 0, 45)) for q in Q]
    return m.save(A)
@mesh
def map_():
    """Two hands wide. Open at rest, facing north (-z), its middle at the origin. Folding: leaf l1 and r1 about x +-4, l2 and r2 about +-8, lids top and low about y +-6."""
    from items3d import plan, crest
    im = plan(96, 84, 11); c = crest(); im.paste(c, (38, 32), c); m = Rig('map', px=5, mats=dict(sheet=MATS['old'], back=MATS['old'].but('5A4226 826640 A88A5C C4A878 D8C296')))
    def leaf(x0, x1):
        for (y0, y1, n) in ((-3.5, 3.5, None), (3.5, 7, 'top'), (-7, -3.5, 'low')):
            def part(): u = lambda v: int(round(v)); cut = im.crop((u((8 - x1) * 6), u((7 - y1) * 6), u((8 - x0) * 6), u((7 - y0) * 6))); m.box((x0, y0, -.12), (x1, y1, .12), 'sheet', art={'n': cut})
            if n:
                with m.bone(f'{n}{int(x0)}', ((x0 + x1) / 2, y0 if n == 'top' else y1, 0)): part()
            else: part()
    with m.bone('mid', (0, 0, 0)):
        leaf(-2, 2)
        for q, n in ((1, 'r'), (-1, 'l')):
            with m.bone(n + '1', (q * 2, 0, 0), 'mid'):
                leaf(*sorted((q * 2, q * 5)))
                with m.bone(n + '2', (q * 5, 0, 0)): leaf(*sorted((q * 5, q * 8)))
    return m.save(A)

# ================================================================ Patronus animals: light in sixteen shapes. Bones: body, neck, head, tail, tail2, tail3, leg0..3 (front right, front left, back right, back left), shin0..3, wing0..1, tip0..1
def light(name, build):
    m = Rig('patronus_' + name, mats=dict(light=Mat('7A9CE0 A0BEF4 C4DAFF E2EEFF F6FAFF FFFFFF', lambda c: .3 * (fbm(c.P, 3.4, 5) - .5) + .14 * np.sin(c.P[..., 1] * 1.3 + 3 * noise(c.P, 4, 2)), .2), pale=Mat('A8C4F8 CCE0FF E8F2FF FFFFFF', strands(.18, 1.1), .2), deep=Mat('2A4AA0 4A70CC', flatpaint(), 0), white=Mat('E8F2FF FFFFFF', flatpaint(.2), .1))); build(m); return m.save(A)
def beast(m, body, neck, head, legs=(), tail=(), ear=None, eye=(.3, .1), muzzle=None):
    """body, tail: (y, z, width, height) from front to back; neck: from the body to the head; head: from the back of the skull to the nose; legs: (x, z, top, thickness, bend) front pair, back pair."""
    T = lambda l: [(0, *q) for q in l]; f = body[0]; mid = body[len(body) // 2]
    with m.bone('body', (0, mid[0], mid[1])):
        loft(m, T(body), 'light')
        with m.bone('neck', (0, neck[0][0], neck[0][1])):
            loft(m, T(neck), 'light'); h = head[0]
            with m.bone('head', (0, h[0], h[1])):
                loft(m, T(head), 'light', over=.15); e = head[len(head) // 2 - (len(head) > 3)]; k = head[min(len(head) - 1, len(head) // 2)]
                for q in Q: m.mid((q * e[2] * .46, e[0] + e[3] * eye[1], (e[1] + k[1]) / 2 if eye[0] is None else e[1] - eye[0]), (.5, .75, .9), 'deep'); m.mid((q * e[2] * .5, e[0] + e[3] * eye[1] + .2, (e[1] if eye[0] is None else e[1] - eye[0]) - .2), (.3, .3, .3), 'white')
                n = head[-1]; m.mid((0, n[0] + n[3] * .22, n[1] - .1), (n[2] * .6, n[3] * .4, .5), 'deep')
                if ear: ear(m, e)
        if tail:
            par = 'body'; n = len(tail) - 1; cut = [round(n * k / 3) for k in range(4)] if n > 2 else list(range(n + 1))
            for j in range(len(cut) - 1):
                a = tail[cut[j]]
                with m.bone('tail' + ('' if not j else str(j + 1)), (0, a[0], a[1]), par): loft(m, T(tail[cut[j]:cut[j + 1] + 1]), 'pale' if len(tail[0]) > 4 else 'light')
                par = 'tail' + ('' if not j else str(j + 1))
    for i, (x, z, top, w, bend) in enumerate(legs):
        for q in (0, 1):
            X = x if q == 0 else -x; back = i == 1; k = top * .52; kz = z + (-bend if not back else -bend * 1.1); fz = z + (.2 if not back else bend * .7)
            with m.bone(f'leg{i * 2 + q}', (X, top, z), 'body' if len(legs) == 1 else 'root'):
                loft(m, ((X, top + w * .3, z, w * 1.5, w * (2.1 if back else 1.7)), (X, (top + k) / 2 + .3, z - bend * .3, w * 1.2, w * 1.35), (X, k, kz, w * .95, w)), 'light')
                with m.bone(f'shin{i * 2 + q}', (X, k, kz)): loft(m, ((X, k, kz, w * .9, w * .95), (X, k * .45, (kz + fz) / 2 + (bend * .5 if back else 0), w * .68, w * .7), (X, .7, fz, w * .72, w * .8)), 'light'); m.box((X - w * .52, 0, fz - w * .95), (X + w * .52, w * .42, fz + w * .45), 'pale')
def pointed(h, w=1.7, x=.36, lean=8, tuft=0.):
    def f(m, e):
        for q in Q:
            m.limb((q * e[2] * x, e[0] + e[3] * .34, e[1] + .3), (q * (e[2] * x + math.tan(math.radians(lean)) * h), e[0] + e[3] * .34 + h, e[1] + .5), w, 'light', w * .35, n=3, flat=.45)
            if tuft: m.limb((q * (e[2] * x + math.tan(math.radians(lean)) * h), e[0] + e[3] * .34 + h * .8, e[1] + .5), (q * (e[2] * x + math.tan(math.radians(lean)) * (h + tuft) * 1.1), e[0] + e[3] * .34 + h + tuft, e[1] + .7), .5, 'white', .2, n=2)
    return f
def rounded(r):
    def f(m, e):
        for q in Q: m.disc((q * e[2] * .46, e[0] + e[3] * .42, e[1] + .8), r, -.45, .45, 'light', 8, 'z'); m.disc((q * e[2] * .46, e[0] + e[3] * .42, e[1] + .3), r * .55, -.1, .1, 'pale', 8, 'z')
    return f
def fringe(m, bone, pts, l, w, d=(0, -1, .3), mat='pale'):
    """Locks of light hanging from points."""
    with m.bone(bone):
        for i, p in enumerate(pts): p = np.array(p, float); v = np.array(d, float) + np.array(((i % 3 - 1) * .12, 0, 0)); m.limb(p, p + v / np.linalg.norm(v) * l * (1 if i % 2 else .82), w, mat, w * .3, n=3, flat=.5)
def lion(m):
    beast(m, ((14, -8, 5.4, 6.4), (14, -6, 7, 8.6), (13.6, -2, 7.2, 8.4), (13.4, 3, 6.2, 7), (13.6, 7, 6.8, 7.6), (13.8, 9.6, 4.4, 5)), ((15, -6.6, 5, 6), (17.6, -9.6, 5, 5.4)), ((18.4, -8.6, 4.6, 5), (18.6, -11, 6, 5.8), (17.8, -13.4, 4.4, 4), (17.2, -15.4, 3, 3)), ((2.5, -5.4, 11.6, 2.8, .2), (2.4, 7, 12, 2.7, 1.8)), ((14.8, 9.4, 1.5, 1.5), (13.4, 13, 1.3, 1.3), (9.6, 15.6, 1.1, 1.1), (7, 18.2, 1, 1)), rounded(1.3))
    with m.bone('neck'):
        for r, z in ((4.9, -9.2), (5.6, -7.4), (5.8, -5.6), (5.2, -3.8)): m.disc((0, 17.2 + (z + 8.4) * -.45, z), r, -1, 1, 'pale', 8, 'z')
        for r, z, n, w in ((5.2, -8.4, 13, 2.6), (5.8, -6.6, 13, 2.8), (5.6, -4.8, 11, 2.6)):
            for i in range(n): a = TAU * i / n + z; e = np.array((math.sin(a), math.cos(a) * 1.02, 0)); m.limb(np.array((0, 17.4 + (z + 8.4) * -.35, z)) + e * 2, np.array((0, 17 + (z + 8.4) * -.4, z + 1.6)) + e * (r + 1.1 + (i % 2) * .9), w, 'pale', .8, n=3, flat=.55)
    with m.bone('tail3'): [m.limb((0, 7.2, 17.6), (x, 5.2 + abs(x) * .3, 21.2), 1.7, 'pale', .4, n=3) for x in (-1.2, 0, 1.2)]
def horse(m):
    beast(m, ((18.4, -8.6, 4.6, 6), (18.2, -6, 6.6, 8.6), (17.4, -1, 7, 8.4), (17.6, 4, 6.6, 7.6), (18.4, 7.6, 7, 8), (18.2, 10, 4.4, 5.4)), ((20, -7, 4.2, 7.4), (24.6, -11.4, 3.6, 6), (28.6, -13.8, 3.4, 5)), ((29.6, -12.6, 3.4, 4.4), (29.2, -15.2, 3.9, 4.8), (27.4, -18.2, 3.2, 3.8), (25.6, -21, 2.9, 3.2)), ((2.3, -6, 15.6, 2.3, .1), (2.3, 7.6, 15.8, 2.5, 2.2)), ((20.4, 9.6, 1.6, 1.6), (18.6, 12.6, 2.4, 2.2), (13, 14.4, 2.8, 2.4), (6.6, 15, 1.6, 1.4)), pointed(2.7, 1.3, .3, 4), (.8, .16))
    fringe(m, 'neck', [(0, 23.4 + i * 1.05, -7.4 - i * .85) for i in range(8)], 5, 1.6, (0, -.45, 1)); fringe(m, 'head', [(0, 32, -13.6), (.4, 31.8, -14.6), (-.4, 31.6, -15.2)], 3.4, 1.2, (0, -.8, -.6)); fringe(m, 'tail2', [((i % 3 - 1) * .9, 18.4 - i * .6, 12.8 + i * .3) for i in range(6)], 9, 1.5, (0, -1, .36))
def wolf(m):
    beast(m, ((12.4, -7.4, 4.6, 5.6), (12.4, -5, 5.6, 7), (12.2, -1, 5.2, 6.4), (12.4, 4, 4.4, 5), (12.4, 7, 4.8, 5.8), (12.4, 9, 3, 3.6)), ((13.4, -5.6, 4.6, 5.8), (16, -9.6, 4, 4.6)), ((17, -8.8, 4, 4.4), (17, -11, 5, 4.6), (16.2, -13.2, 3, 3), (15.6, -16.4, 2, 2.2)), ((1.9, -5, 10.6, 1.9, .2), (1.9, 6.4, 10.8, 2, 1.8)), ((13.2, 8.6, 1.8, 1.8), (12.2, 11.6, 3, 3), (9.4, 14.6, 3, 2.8), (6.6, 17.4, .9, .9)), pointed(3, 1.9, .32, 8))
    with m.bone('neck'): [m.limb((x * .6, 15.6 + y, -8.4 + z), (x * 1.3, 13 + y * .9, -4.4 + z), 1.9, 'pale', .5, n=3, flat=.5) for x, y, z in ((-2.4, 0, 0), (2.4, 0, 0), (-1.8, 1.6, .4), (1.8, 1.6, .4), (0, 2.4, 1), (-2.4, -2, 1), (2.4, -2, 1), (-1, -3, 1), (1, -3, 1))]
def badger(m):
    beast(m, ((5.8, -6.6, 4.6, 4.2), (6.2, -4, 7, 5.4), (6.4, 0, 8, 6), (6.2, 4.4, 7.4, 5.6), (5.8, 7.4, 4.6, 4)), ((6, -5.6, 4.6, 4), (6, -7.6, 4.2, 3.6)), ((6.2, -7, 4.2, 3.6), (6.2, -9, 4.4, 3.6), (5.6, -11.4, 2.8, 2.6), (5, -13.8, 1.7, 1.7)), ((2.8, -4, 4.6, 2.2, .1), (2.8, 5, 4.6, 2.3, .8)), ((6.4, 7.2, 2.4, 2), (6, 9.4, 2.6, 1.6), (5.4, 11.8, 1, .8)), rounded(1), (.4, .1))
    with m.bone('head'):
        for x in (-1.5, 0, 1.5): m.limb((x, 8.2 - abs(x) * .3, -7), (x * .55, 6.7, -12.6), .9, 'white' if x == 0 else 'deep', .5, n=3, flat=.4)
def otter(m):
    beast(m, ((4.4, -7.6, 3, 3), (4.6, -5, 4, 3.8), (4.8, -1, 4.2, 4), (4.8, 3, 4.6, 4.4), (4.2, 7, 3.6, 3.4)), ((5, -6.8, 3, 3), (6.6, -9.6, 2.9, 2.8)), ((7.2, -9, 3, 2.8), (7.2, -11, 3.8, 3), (6.7, -12.8, 3, 2.3), (6.4, -13.8, 2, 1.6)), ((1.8, -5.4, 3.6, 1.4, .1), (2, 4.8, 3.8, 1.6, .8)), ((4, 6.6, 3, 2.7), (3.4, 10, 2.4, 2), (3, 14, 1.7, 1.3), (3.2, 18.4, .7, .6)), rounded(.65), (.5, .15))
    with m.bone('head'): [m.limb((q * 1.1, 6.3, -13.2), (q * 3.2, 6.3 + a, -13.4), .28, 'white') for q in Q for a in (-.6, .1, .7)]
def hare(m):
    beast(m, ((6.4, -5, 2.8, 3.4), (6.8, -3, 3.8, 4.6), (7.4, .4, 4.2, 5.2), (7.4, 3.4, 5, 6), (6.6, 6, 3.4, 4)), ((8, -4, 2.6, 3), (9.8, -5.8, 2.6, 2.8)), ((10.4, -5.4, 2.8, 3), (10.4, -7.2, 3.3, 3.3), (9.8, -9, 2.2, 2.4)), ((1.3, -3.4, 5.8, 1.3, .1), (2, 3.8, 6.2, 1.9, 1.9)), ((8, 5.8, 1.9, 1.9), (8.8, 7.6, 1.5, 1.5)), None, (.4, .1))
    with m.bone('head'): [m.path([(q * .8, 11.6, -6.2), (q * 1.3, 15, -5), (q * 1.7, 19, -2.6)], 1.5, 'light', .7, flat=.5) for q in Q]
def bear(m):
    beast(m, ((13, -9, 6.4, 7.6), (13.4, -6, 9.4, 11), (12.8, -1, 10, 11), (12.4, 4, 10, 10.6), (12.2, 8.4, 8, 8.6), (12, 10.4, 4.6, 5)), ((14, -8, 6.6, 7.6), (14, -11, 5.8, 6)), ((14.4, -10, 5.6, 5.6), (14.4, -12.6, 6.8, 6.2), (13.6, -15.2, 4, 3.8), (13, -17.6, 2.9, 2.9)), ((3.3, -6, 10, 3.7, .2), (3.3, 6.4, 10, 3.8, 1.2)), ((14, 10, 2.6, 2.4), (13.4, 12, 1.4, 1.4)), rounded(1.5), (.5, .1))
    fringe(m, 'body', [(x, 18.6, z) for z in (-7, -4.6) for x in (-1.6, 0, 1.6)], 3, 2, (0, .25, 1))
def stag(m):
    B = rig.ASSETS.parents[2] / 'bosses/assets/hogwarts_saga'; REN = dict(neck='neck', head='head', tail='tail'); j = json.loads((B / 'geckolib/models/entity/silver_stag.geo.json').read_text('utf-8'))
    for b in j['minecraft:geometry'][0]['bones']:
        n = b['name']
        for t in ('leg_', 'shin_'):
            if n.startswith(t): n = t[:-1] + str((0 if '_f' in n else 2) + (0 if n.endswith('_r') else 1))
        b['name'] = n
        if 'parent' in b:
            q = b['parent']
            for t in ('leg_', 'shin_'):
                if q.startswith(t): q = t[:-1] + str((0 if '_f' in q else 2) + (0 if q.endswith('_r') else 1))
            b['parent'] = None if q == 'root' else q
    j['minecraft:geometry'][0]['bones'] = [b for b in j['minecraft:geometry'][0]['bones'] if b['name'] != 'root']; import tempfile; t = Path(tempfile.gettempdir()) / 'magic_stag.geo.json'; t.write_text(json.dumps(j), 'utf-8'); m.geo(t, next(B.glob('textures/**/silver_stag.png')), keep=True, skip=('wake',)); t.unlink()
def lynx(m):
    beast(m, ((11, -6.4, 4.4, 5), (11.2, -4, 5.4, 6), (11.2, 0, 5.2, 5.8), (11.8, 4, 5, 5.8), (12, 7, 4.6, 5.4)), ((12.2, -5, 4.2, 4.8), (14.2, -7.4, 3.8, 4)), ((15, -6.8, 4, 4.2), (15.2, -9, 5, 4.6), (14.4, -11, 3.2, 3), (14, -12.4, 2.2, 2.2)), ((1.9, -4.4, 9.6, 2.2, .1), (1.9, 5.6, 10.2, 2.5, 1.7)), ((13.4, 6.8, 1.9, 1.9), (13.4, 9, 1.8, 1.8), (12.8, 11, 1.5, 1.5)), pointed(2.7, 1.9, .32, 8, 2.2))
    with m.bone('head'): [m.limb((q * 2.1, 14.2, -8.6), (q * (3.4 + k * .3), 11.4 + k * .9, -7.8), 1.5, 'pale', .4, n=3, flat=.5) for q in Q for k in (0, 1)]
    with m.bone('body'): [m.mid((q * 2.6, 12.4 + (i % 3) * .8 - .6, z), (.3, .8, .8), 'deep', (45, 0, 0)) for q in Q for i, z in enumerate((-4.6, -2.6, -.4, 1.8, 4, 6))]
def fox(m):
    beast(m, ((8, -5.8, 3.4, 3.8), (8.2, -3.6, 4.2, 4.8), (8.2, 0, 3.9, 4.4), (8.4, 3.6, 3.8, 4.2), (8.2, 6, 3, 3.4)), ((9, -4.6, 3.2, 4), (11, -7, 2.8, 3.2)), ((11.6, -6.4, 3.2, 3.2), (11.6, -8.2, 4.2, 3.4), (10.8, -10.2, 2.2, 2), (10.3, -12.6, 1.2, 1.2)), ((1.4, -3.8, 7, 1.4, .1), (1.4, 4.4, 7.2, 1.5, 1.4)), ((8.8, 5.8, 1.6, 1.6), (8.2, 8.6, 3.2, 3), (7.4, 12.4, 3.6, 3.4), (8, 16.8, 1, 1)), pointed(3, 1.9, .34, 10))
    with m.bone('tail3'): m.limb((0, 7.8, 14.6), (0, 8.4, 18), 2.4, 'white', .5, n=3)
    fringe(m, 'neck', [(x, 8.6, -6.4) for x in (-1.1, 0, 1.1)], 3, 1.6, (0, -1, .5))
def cat(m):
    beast(m, ((7.4, -5.4, 2.8, 3.2), (7.6, -3.6, 3.5, 4), (7.6, 0, 3.4, 3.9), (7.8, 3.6, 3.5, 4.2), (7.8, 5.8, 2.6, 3)), ((8.4, -4.4, 2.6, 3), (10, -6, 2.5, 2.7)), ((10.6, -5.6, 3, 3), (10.6, -7.2, 3.9, 3.4), (10.1, -8.8, 2.4, 2.1), (9.9, -9.6, 1.6, 1.5)), ((1.2, -3.6, 6.4, 1.2, .1), (1.2, 4.4, 6.8, 1.4, 1.3)), ((8.6, 5.6, 1.2, 1.2), (10.4, 7.8, 1.1, 1.1), (14, 8.8, 1, 1), (16.4, 6.8, .7, .7)), pointed(2, 1.6, .32, 8), (.4, .12))
    with m.bone('head'): [m.limb((q * .8, 9.8, -9.2), (q * 3.2, 9.8 + a, -9), .25, 'white') for q in Q for a in (-.5, .1, .7)]
def bird(m, body, neck, head, legs, wing, span, chord, beak, fan=None, tail=(), lead=1.6, y=0.):
    beast(m, body, neck, head, legs, tail, None, (.2, .12))
    n = head[-1]
    with m.bone('head'): beak(m, n)
    for q, i in ((1, 0), (-1, 1)):
        x0, y0, z0 = wing
        with m.bone(f'wing{i}', (q * x0, y0, z0), 'body'):
            m.limb((q * x0, y0, z0), (q * (x0 + span * .45), y0 + .6, z0 - 1.4), lead, 'light', lead * .8, n=3, flat=.7, over=.3)
            for k in range(6): t = k / 5; x = x0 + .4 + span * .43 * t; m.limb((q * x, y0 + .1, z0 - .6 - t), (q * (x + .6), y0 - .4, z0 + chord * (.86 + .16 * math.sin(t * 3))), span * .1, 'pale', span * .07, n=2, flat=.18); m.limb((q * x, y0 + .4, z0 - .8 - t), (q * (x + .3), y0 + .1, z0 + chord * .5), span * .095, 'light', span * .07, n=1, flat=.2)
            with m.bone(f'tip{i}', (q * (x0 + span * .45), y0 + .6, z0 - 1.4)):
                m.limb((q * (x0 + span * .44), y0 + .6, z0 - 1.4), (q * (x0 + span * .8), y0 + .4, z0 - .6), lead * .75, 'light', lead * .35, n=3, flat=.7)
                for k in range(8): t = k / 7; x = x0 + span * (.46 + .33 * t); a = math.radians(4 + 62 * t ** 1.4); l = chord * (1 + .28 * math.sin(t * 2.6)); m.limb((q * x, y0 + .3, z0 - 1.2 + t * .7), (q * (x + math.sin(a) * l), y0 - .2 + t * .5, z0 - 1.2 + math.cos(a) * l), span * .085, 'pale', span * .03, n=3, flat=.17)
    if fan:
        with m.bone('tail'): z, w, l = fan; [m.limb((x * .3, body[-1][0], z), (x * w, body[-1][0] - .4, z + l * (1 - .12 * abs(x) / 3)), 1.7, 'pale', 1.5, n=2, flat=.18) for x in (-3, -2, -1, 0, 1, 2, 3)]
def hook(k=1.):
    def f(m, n): m.limb((0, n[0] + .1, n[1] + .2), (0, n[0] - .1, n[1] - 1.5 * k), 1.3 * k, 'white', .9 * k, n=2); m.limb((0, n[0] + .1, n[1] - 1.3 * k), (0, n[0] - 1.1 * k, n[1] - 1.8 * k), .8 * k, 'white', .3 * k, n=2)
    return f
TAIL = ((13, 6.6, 1.4, .8), (12.8, 8, 1.4, .8))
def eagle(m):
    bird(m, ((13.4, -4.6, 3.6, 3.8), (13.4, -2, 5, 5), (13.2, 2, 4.6, 4.4), (13, 6, 2.6, 2.4)), ((14.4, -3.6, 3.2, 3.6), (15.6, -5.6, 3, 3.2)), ((16, -5, 3, 3), (16.1, -6.6, 3.4, 3.2), (15.7, -8, 2.2, 2.2)), ((1.4, 1.6, 11.6, 1.2, .3),), (2, 14.6, -1.4), 25, 7, hook(1), (6, 1.2, 6.6), TAIL)
def phoenix(m):
    bird(m, ((13.2, -4.4, 3, 3.4), (13.4, -2, 4.4, 4.6), (13.4, 2, 4, 4), (13.2, 5.6, 2.4, 2.2)), ((14.4, -3.6, 2.6, 3), (17, -6, 2.2, 2.4), (18.6, -6.8, 2.2, 2.2)), ((19.2, -6.2, 2.4, 2.6), (19.3, -7.6, 2.8, 2.7), (19, -9, 1.7, 1.7)), ((1.2, 1.4, 11.4, 1, .3),), (1.8, 14.6, -1.4), 24, 8, hook(.8), None, ((13, 5.4, 1.8, 1), (12, 9, 1.6, .8), (10, 15, 1.4, .7), (9, 22, 1, .6)))
    fringe(m, 'head', [(x, 20.6, -6.6 + abs(x)) for x in (-.6, 0, .6)], 4.4, .8, (0, .55, 1)); 
    for b, x, z0, l in (('tail', -.8, 5.6, 12), ('tail', .8, 5.6, 12), ('tail2', -.5, 9, 11), ('tail2', .5, 9, 11), ('tail3', 0, 16, 9)):
        with m.bone(b): y = 13 - (z0 - 5.6) * .3; m.path([(x, y, z0), (x * 3, y - 1.2, z0 + l * .5), (x * 4.6, y - 1.6, z0 + l)], 1.3, 'pale', .7, flat=.3); m.mid((x * 4.8, y - 1.6, z0 + l + .6), (2, .4, 2), 'white', (0, 45, 0))
def swan(m):
    bird(m, ((6.4, -6, 3.4, 3.4), (6.6, -3.4, 5.8, 5.2), (6.6, 1, 6.2, 5.4), (7, 5, 4.4, 3.8), (7.8, 7.4, 2, 1.8)), ((7.4, -5.4, 2.6, 2.8), (10.6, -8, 1.9, 2), (14, -7.6, 1.7, 1.7), (17, -6.6, 1.7, 1.7), (18.6, -7.6, 1.8, 1.8)), ((18.8, -7.2, 2, 2), (18.8, -8.8, 2.4, 2.2), (18.2, -10.6, 1.5, 1.4)), ((1.6, 2, 4, 1.1, .3),), (2.6, 8.6, -2), 26, 9, lambda m, n: (m.limb((0, n[0], n[1] + .3), (0, n[0] - .7, n[1] - 2.4), 1.4, 'white', 1, n=2, flat=.6), m.mid((0, n[0] + .7, n[1] - .1), (.9, .8, .9), 'deep')), (7, .8, 3), ((8, 7, 2, 1), (8.4, 9, 1, .8)), 1.9)
def dolphin(m):
    m2 = ((10, -8.4, 3, 3), (10.4, -6, 5, 5), (10.6, -2, 6, 6.2), (10.4, 2, 5.4, 5.6), (10, 6, 3.8, 4), (9.8, 8.4, 2.6, 2.8))
    beast(m, m2, ((10.2, -7.4, 4.2, 4.4), (10.2, -9, 3.9, 4)), ((10.2, -8.6, 4, 4.2), (10.2, -10.4, 4, 4), (9.8, -12, 2.6, 2.4), (9.4, -12.8, 1.8, 1.5), (9.3, -16, 1.2, 1.1)), (), ((9.8, 8, 2.5, 2.7), (9.8, 11, 1.8, 2), (9.9, 14, 1.2, 1.3), (10, 16, 1, .8)), None, (1.2, .0))
    with m.bone('body'): m.path([(0, 13, -.6), (0, 15.6, 1.6), (0, 16.6, 4)], 2.8, 'light', .8, flat=.25); m.box((-1.7, 7.6, -5), (1.7, 8, 4), 'white')
    for q in Q:
        with m.bone('fin' + ('r' if q > 0 else 'l'), (q * 2.4, 8.8, -4), 'body'): m.path([(q * 2.4, 8.8, -4), (q * 5, 7.4, -2.4), (q * 6.8, 6.4, .4)], 2.4, 'light', .9, flat=.24)
        with m.bone('tail3'): m.path([(0, 10, 15.4), (q * 2.8, 10, 17), (q * 5.4, 10, 19.8)], 2.6, 'light', .8, flat=.2)
def serpent_(m):
    W = [3, 3.4, 3.6, 3.6, 3.4, 3.1, 2.7, 2.2, 1.6, .9]
    with m.bone('body', (0, 2, 0)):
        loft(m, ((0, 1.7, -1.6, 3.2, 3), (0, 1.7, 1.6, 3.4, 3.1)), 'light'); par = 'body'
        for i in range(9):
            z = 1.6 + 3.1 * i
            with m.bone('tail' + (str(i + 1) if i else ''), (0, 1.6, z), par): loft(m, ((0, W[i] * .5, z, W[i], W[i] * .9), (0, W[i + 1] * .5, z + 3.1, W[i + 1], W[i + 1] * .9)), 'light', over=.35); m.mid((0, W[i] * .92, z + 1.5), (1.3 * W[i] / 3.4, .4, 1.3), 'white', (0, 45, 0))
            par = 'tail' + (str(i + 1) if i else '')
        with m.bone('neck', (0, 1.8, -1.6)):
            m.path([(0, 1.8, -1.6), (0, 4.6, -4), (0, 8, -4.4), (0, 10.8, -4.6)], 3, 'light', 2.6); [m.path([(q * .8, 5.4, -4.4), (q * 2.8, 7.8, -4.6), (q * 1.4, 10.8, -4.8)], 1.8, 'pale', 1.2, flat=.4) for q in Q]
            with m.bone('head', (0, 11, -4.4)):
                loft(m, ((0, 11.4, -3.4, 3, 2.6), (0, 11.8, -5.6, 4.2, 2.8), (0, 11.4, -7.8, 3.2, 2.2), (0, 11.1, -9.6, 1.9, 1.4)), 'light'); [(m.mid((q * 1.8, 12.2, -6.8), (.5, .7, 1), 'deep'), m.limb((0, 10.9, -9.4), (q * .7, 10.7, -12.4), .35, 'white')) for q in Q]
BEASTS = dict(lion=lion, horse=horse, wolf=wolf, badger=badger, otter=otter, hare=hare, bear=bear, stag=stag, lynx=lynx, fox=fox, cat=cat, eagle=eagle, phoenix=phoenix, swan=swan, dolphin=dolphin, serpent=serpent_)
for _n, _f in BEASTS.items(): MESH['patronus_' + _n] = (lambda n=_n, f=_f: light(n, f))

def main(only=()):
    print('meshes magic')
    for n, f in MESH.items():
        if not only or n in only: f()
if __name__ == '__main__': main(sys.argv[1:])
