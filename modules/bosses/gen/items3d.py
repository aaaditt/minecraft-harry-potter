#!/usr/bin/env python3
"""The three trophies as solid items: python items3d.py [name ...]. resources.py calls main(). One model for the slot, the hand, the ground, a frame and a shelf. itemkit.py is this module's copy of the kit the saga's items are made with."""
import math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
from itemkit import *
A = Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga'

def basilisk_fang():
    ivory = Mat('4A3420 7E6040 B0926A D8C49C F0E6CC FFFCEE', lambda c: .20 - .30 * np.clip((c.P[..., 1] - 6) / 9, 0, 1) + .10 * (noise(c.P * (1.6, .25, 1.6), 1, 3) - .5) + .12 * c.n[1] - .05 * (noise(c.P * (.4, 2.6, .4), 1, 8) > .74), .10, .8)
    m = Item('basilisk_fang', px=3, mats=dict(ivory=ivory, root=Mat('2A1210 4A1E1C 742E2A 9C4A40 C4786A', crust(.34), .18), bone=Mat('3A281A 65492F 8F6E4A B49468 D2B88C', crust(.3), .14), groove=Mat('12240C 1E3E12 2F6218 4E8E22 86C43A', liquid(.2), .06), venom=Mat('1E6A10 38A01C 6CD62E B4F65A F0FFC0', gloss(.4), .16, 0, glow=9)))
    t = np.linspace(0, 1, 10); P = [(8 - 3.6 + 9.4 * q ** 2.0, 14.2 - 14.2 * q ** .92, 8.) for q in t]; W = [4.5 * (1 - q) ** .62 + .42 for q in t]      # the curve of the tooth, from the gum to the point
    for i in range(9):
        a, b = P[i], P[i + 1]; w = (W[i] + W[i + 1]) / 2
        for roll in (0, 45): m.limb(a, b, w * (1 if not roll else .985), 'ivory', over=.16 + w * .07, roll=roll)
        if 1 <= i < 8:                                                                # the venom runs down a groove on the inner side
            d = np.array(b) - np.array(a); n = np.array([d[1], -d[0], 0]); n /= np.linalg.norm(n); q = n * (w * .5)
            m.limb(np.array(a) + q, np.array(b) + q, .62 - .04 * i, 'groove', over=.12)
    d = np.array(P[1]) - np.array(P[0]); d /= np.linalg.norm(d); o = np.array(P[0])
    for roll in (0, 45): m.limb(o - d * 1.7, o + d * .5, 4.9, 'bone', roll=roll)
    for i in range(8):                                                                # torn gum around the root, no two shreds alike
        a = TAU * i / 8 + .2; x = np.array([math.cos(a), 0, math.sin(a)]); s = o + x * 2.35 - d * (1.5 + .25 * (i % 3)); m.limb(s, s + d * (1.7 + 1.1 * ((i * 5) % 3) / 2) + x * .22, 1.75 - .2 * (i % 2), 'root', 1.0, flat=.5, n=2, roll=0)
    m.mid(o - d * 1.8, (3.4, .7, 3.4), 'root', (0, 45, 12))
    e = np.array(P[-1]); m.limb(e + (.05, .3, 0), e + (.1, -.6, 0), .55, 'venom'); m.ball(e + (.12, -1.35, 0), .82, 'venom', 8, 3, 1.15)
    m.ball(np.array(P[6]) + (-.9, -.75, -.3), .5, 'venom', 8, 3, 1.2)
    return m.pose((14, 158, 0), 7, fill=15.8, third={'rotation': [110, 90, 0], 'translation': [0, 2.6, -3.4], 'scale': [.46] * 3}, first={'rotation': [168, 168, 0], 'translation': [-0.6, 5, 1.2], 'scale': [.5] * 3}).save(A)
TAU = 2 * math.pi

OUT = [(0, 6.4), (.36, 6.15), (.68, 5.2), (.92, 3.4), (1, 1.2), (.93, -1.1), (.74, -3.3), (.47, -5.2), (.2, -6.6), (0, -7.4)]      # half the outline of a scale: (part of the half width, height)
def plate(name, mats, half, keel, notch, tilt, bend=7.4, extra=None, **pose):
    """A scale: three years of growth, one shell upon the other, each made of angled slabs on a bent form with a rim that follows its outline."""
    m = Item(name, px=3, mats=mats); mid = (8, 8.4, 7.2)
    def at(x, y, out): a = x / bend; r = bend + out - .012 * y * y; return np.array([mid[0] + r * math.sin(a), mid[1] + y, mid[2] + bend - r * math.cos(a)]), -math.degrees(a)
    def ends(u):
        up = [p for p in OUT if p[1] >= 1.2]; lo = [p for p in OUT if p[1] <= 1.2][::-1]; return np.interp(u, [p[0] for p in up], [p[1] for p in up]), np.interp(u, [p[0] for p in lo], [p[1] for p in lo])
    for k, (q, out, lift) in enumerate(((1., 0, 0), (.76, .5, .75), (.5, .95, 1.5))):
        n = (7, 5, 3)[k]
        for j in range(n):
            x = (-1 + (2 * j + 1) / n) * half * q; hi, lo = (v * q + lift for v in ends(min(1, abs(x) / (half * q)))); cut = notch.get(j, 0) if k == 0 else 0; lo += cut
            for g in range(2):                                                        # upper and lower half lean away from each other
                y0, y1 = ((lo + hi) / 2 - .15, hi) if g else (lo, (lo + hi) / 2 + .15); p, a = at(x, (y0 + y1) / 2, out); m.mid(p, (2 * half * q / n + .36, y1 - y0, .8), 'plate%d' % k, (tilt if g else -tilt, a, 0))
        for s in (-1, 1):
            R = [(s * u * half * q, y * q + lift) for u, y in OUT]
            for i in range(len(R) - 1):
                if k == 0 and ((s < 0 and i in (6,)) or (s > 0 and i == 4)) and notch: continue            # chipped here
                p, r = at(*R[i], out)[0], at(*R[i + 1], out)[0]; m.limb(p, r, .95 - .12 * k, 'rim%d' % (k > 0), over=.18, roll=20 * s)
    ys = np.linspace(5.4, -6.8, 7)
    for i in range(6): p, r = at(0, ys[i], 1.05 - .16 * i + (i > 3) * -.1)[0], at(0, ys[i + 1], 1.05 - .16 * (i + 1))[0]; k = keel * (1.1 - .1 * i); m.limb(p + (0, 0, -.35), r + (0, 0, -.35), k, 'keel', roll=45, over=.3)
    if extra: extra(m, at)
    return m.pose(**{'gui': (12, 156, 0), 'size': 6.4, 'fill': 15.8, 'held': 'pinch', 'hold': (8, 4, 7), 'third': None, **pose}).save(A)
def growth(k=.1, step=2.6, seed=3): return lambda c: k * np.sin((c.P[..., 1] + .9 * np.abs(c.P[..., 0] - 8) ** 1.1 * .5) * TAU / step) + .16 * (fbm(c.P, 1.8, seed) - .5) + .12 * c.n[1]
def dragon_scale():
    def more(m, at):
        for x, y, l, z in ((-3.5, 1.6, 3.4, 24), (-2.6, 1.0, 2.6, 20)): p, a = at(x, y, 1.0); m.mid(p, (.36, l, .5), 'scar', (0, a, z))       # old claw marks
        for i in range(5): p, a = at(-2.2 + 1.1 * i, 6.3 - .25 * abs(i - 2), .2); m.mid(p, (1.3, 1.5 + .5 * (i % 2), 1.1), 'skin', (0, a, 9 * (i - 2)))
    r = lambda s: Mat(s, growth(), .1); return plate('dragon_scale', dict(plate0=r('200E0C 3E1A10 62280F 8A3F14 B4661F'), plate1=r('2E130C 56220F 863A12 B6601C DA9038'), plate2=r('43190C 742E10 AA5216 D68228 F0B454'), rim0=Mat('2A2422 4C4240 74685F A09284 CEC2AE', growth(.06), .16), rim1=Mat('5A240E 8E4214 C87424 EEB04C FFDE94', gloss(.2), .16), keel=Mat('5A280E 98501A D68E34 F6C466 FFF0BC', gloss(.3), .16), scar=Mat('160A08 2A120C 48200F', flatpaint(-.1), 0), skin=Mat('3A1010 611E18 8C3626 B45C42', crust(.3), .1)), 5.4, 1.25, {0: .9, 6: .4, 2: .5}, 5, extra=more)
def nagini_scale():
    def diamond(c):                                                                   # one large purple-brown diamond, edged in cream, across the whole scale
        d = np.abs(c.P[..., 0] - 8) / 3.3 + np.abs(c.P[..., 1] - 8.6) / 5.2 + .1 * (noise(c.P, .9, 5) - .5); v = np.clip(c.v01, 0, 1); pick = lambda s: tones(s)[np.clip((v * 5).round(), 0, 4).astype(int)]
        out = np.where((d < .74)[..., None], pick('1E1020 3A2238 5A3A5C 7A5678 A486A0'), np.where((d < .98)[..., None], pick('6E5C3A A08C5C CDBB88 E8DCB4 FFF8DC'), pick('26240E 403E1E 5C5A32 8A7A48 B8A86C'))); return np.where((d < .26)[..., None], pick('2A2412 4A4224 6E6438 94864E B8A86C'), out)
    m0 = Item.mid
    def mid(s, c, size, mat, rot=None, **k): return m0(s, c, size, mat, rot, **({**k, 'art': {'n': diamond}} if mat.startswith('plate') else k))
    Item.mid = mid; b = Mat('26240E 403E1E 5C5A32 8A7A48 B8A86C', growth(.05), .08)
    try: return plate('nagini_scale', dict(plate0=b, plate1=b, plate2=b, rim0=Mat('1E1C0C 38361A 56522C 7C7042 AC9C64', growth(.05), .14), rim1=Mat('302E14 54502A 7E7444 AC9E66 D8CC98', gloss(.2), .14), keel=Mat('3A3418 625A30 8E8250 BDB07A F0E8BC', gloss(.3), .16)), 4.5, .8, {5: .6}, 5, bend=6)
    finally: Item.mid = m0
ITEMS = dict(basilisk_fang=basilisk_fang, dragon_scale=dragon_scale, nagini_scale=nagini_scale)
def main(names=()):
    for n in names or ITEMS: ITEMS[n](); print(n, 'done')
if __name__ == '__main__': main(sys.argv[1:])
