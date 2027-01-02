#!/usr/bin/env python3
"""The sculpted items of this module: python items3d.py [name ...]. art.py calls main() after it has written the item definitions. itemkit.py is the kit, itemview.py shows the result."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
from itemkit import *
A = HERE.parent.parent / 'assets/hogwarts_saga'
TAU = 2 * math.pi; ITEMS = {}
def thing(f): ITEMS[f.__name__] = f; return f

def medal(m, c, r, mat='coin', edge='brass'): m.disc(c, r, -.45, .45, mat, 16, 'z'); m.disc(c, r + .15, -.6, .6, edge, 16, 'z', hollow=.8)
def ribbon(m, x, y, w, h, mats, z=8):
    """Stripes side by side that hang from a bar and come together in a point."""
    n = len(mats)
    for i, k in enumerate(mats): a = x - w / 2 + w * (i + .5) / n; m.limb((a, y, z), (x + (a - x) * .8, y - h, z), w / n + .05, k, flat=.55 / (w / n), roll=0)
@thing
def da_coin():
    m = Item('da_coin', px=3)
    with m.at((8, 8, 8), (-12, 0, 0)):
        m.disc((0, 0, 0), 5.6, -.55, .55, 'coin', 16, 'z'); m.disc((0, 0, 0), 6, -.85, .85, 'gold', 16, 'z', hollow=1)
        for i in range(24): a = TAU * i / 24; m.mid((6 * math.cos(a), 6 * math.sin(a), 0), (.55, .7, 1.5), 'brass', (0, 0, math.degrees(a)))
        for z in (-.75, .75):
            for i in range(4): a = TAU * i / 4 + .785; m.mid((4.35 * math.cos(a), 4.35 * math.sin(a), z), (.7, .7, .5), 'brass', (0, 0, 45))
        # front: a wand that gives light; back: two letters
        m.limb((-2.2, -2.8, -.7), (1, 1, -.7), .8, 'brass', .5, n=2); m.mid((1.4, 1.5, -.75), (1.3, 1.3, .7), 'spark', (0, 0, 45), glow=9)
        for a in (0, 45, 90, 135, -45): a = math.radians(a); m.limb((1.4 + 1.2 * math.cos(a), 1.5 + 1.2 * math.sin(a), -.65), (1.4 + 2.1 * math.cos(a), 1.5 + 2.1 * math.sin(a), -.65), .35, 'brass')
        for a, b in (((2.4, 2, .7), (2.4, -2, .7)), ((2.4, 2, .7), (.9, 1.2, .7)), ((.9, 1.2, .7), (.9, -1.2, .7)), ((.9, -1.2, .7), (2.4, -2, .7)), ((-1.6, 2, .7), (-.6, -2, .7)), ((-1.6, 2, .7), (-2.6, -2, .7)), ((-.9, -.6, .7), (-2.3, -.6, .7))): m.limb(a, b, .6, 'brass', over=.1)
    return m.pose((12, 148, 0), 4.4, first_k=.8, tilt=-24).save(A)
@thing
def duelling_medal():
    m = Item('duelling_medal'); m.box((4.4, 14.4, 7.4), (11.6, 15.6, 8.6), 'gold')
    for q in (-1, 1): m.mid((8 + q * 3.8, 15, 8), (1.2, 1.7, 1.7), 'brass', (0, 0, 45))
    m.mats['blue'] = Mat('2F4488', cloth()); ribbon(m, 8, 14.6, 5.4, 5.6, ('red', 'gold', 'blue')); m.disc((8, 9, 8), 1, -.3, .3, 'brass', 8, 'z', hollow=.4)
    medal(m, (8, 4.6, 8), 3.9)
    for q in (-1, 1): m.limb((8 - q * 2.3, 2.3, 7.3 - (q > 0) * .3), (8 + q * 2, 6.6, 7.3 - (q > 0) * .3), .75, 'dark', .4, n=3); m.mid((8 - q * 2.1, 2.5, 7.3), (1, 1.2, .8), 'pale', (0, 0, -q * 45)); m.mid((8 + q * 2.2, 6.9, 7.2), (.7, .7, .6), 'spark', (0, 0, 45), glow=9)
    for i in range(7):
        for q in (-1, 1): a = math.radians(-90 + q * (28 + i * 18)); m.limb((8 + 3.6 * math.cos(a), 4.6 + 3.6 * math.sin(a), 7.35), (8 + 4.7 * math.cos(a + q * .2), 4.6 + 4.7 * math.sin(a + q * .2), 7.2), 1, 'brass', .35, n=2, flat=.5)
    return m.pose((12, 150, 0), 4.8, held='pinch').save(A)
@thing
def order_medal():
    m = Item('order_medal', mats=dict(green=Mat('2C6A4A', cloth()), flameb=Mat('8A2A10 C8501C F08A2C FFC458 FFF0B0', strands(.2), .1, glow=5), gem=Mat('5A0A14 981C24 D43A3C F47A6C FFD0C0', facets(), .1, glow=4))); m.box((4.6, 14.6, 7.5), (11.4, 15.6, 8.5), 'silver'); ribbon(m, 8, 14.8, 5, 5.4, ('green', 'white', 'green')); m.mid((8, 9.8, 8), (1.4, 1.4, 1), 'silver', (0, 0, 45))
    for i in range(6): a = math.radians(90 + 60 * i); m.limb((8, 5, 8), (8 + 4.6 * math.cos(a), 5 + 4.6 * math.sin(a), 8), 2.5, 'gold', .5, n=4, flat=.4)
    for i in range(6): a = math.radians(120 + 60 * i); m.limb((8, 5, 8.1), (8 + 3.1 * math.cos(a), 5 + 3.1 * math.sin(a), 8.1), 1.4, 'silver', .4, n=3, flat=.5)
    m.disc((8, 5, 7.6), 1.9, -.4, .4, 'gold', 8, 'z')
    m.limb((8, 3.7, 7), (8, 6, 7), 1, 'flameb', .5, n=2); m.limb((8, 5.4, 6.9), (6.9, 6.3, 6.8), .5, 'flameb', .25, n=2); m.limb((8, 4.6, 6.9), (9.3, 5.7, 6.8), .5, 'flameb', .25, n=2)   # a small phoenix of fire
    for q in (-1, 1): m.limb((8 + q * .3, 4.9, 6.9), (8 + q * 1.7, 6.3, 6.9), .8, 'flameb', .3, n=2, flat=.4)
    m.mid((8, 6.3, 6.9), (.6, .6, .6), 'gem', (0, 0, 45))
    return m.pose((12, 150, 0), 4.8, held='pinch').save(A)
@thing
def time_turner():
    m = Item('time_turner', px=3, mats=dict(sand=Mat('A8701C D8A43A F4CC6A FFECA8', crust(.3), 0, 0, glow=6))); c = (8, 6, 8)
    m.disc(c, 5.4, -.4, .4, 'gold', 16, 'z', hollow=.75)
    for i in range(12): a = TAU * i / 12; m.mid((8 + 5 * math.cos(a), 6 + 5 * math.sin(a), 7.55), (.5, .5, .4), 'brass', (0, 0, 45 + math.degrees(a)))
    with m.at(c, (0, 58, 0)): m.disc((0, 0, 0), 4.45, -.35, .35, 'brass', 16, 'z', hollow=.6)
    with m.at(c, (0, 0, 16)):
        for y in (-3.5, 3.5): m.disc((0, y, 0), 1.9, -.35, .35, 'gold'); m.disc((0, y * 1.13, 0), 1, -.3, .3, 'brass')
        for i in range(3): a = TAU * i / 3 + .5; m.limb((1.6 * math.cos(a), -3.4, 1.6 * math.sin(a)), (1.6 * math.cos(a), 3.4, 1.6 * math.sin(a)), .32, 'gold')
        m.lathe((0, 0, 0), [(1.35, -3.1, -1.5), (.85, -1.5, -.5), (.35, -.5, .5), (.85, .5, 1.5), (1.35, 1.5, 3.1)], 'glass'); m.lathe((0, 0, 0), [(1.1, -3.1, -2), (.7, -2, -1.4), (.12, -1.4, .6), (.6, .6, 1.4), (.95, 1.4, 1.9)], 'sand')
    for q in (-1, 1): m.mid((8 + q * 5.6, 6, 8), (1, .8, .8), 'brass')
    m.mid((8, 11.7, 8), (1, 1, .8), 'brass'); pts = [(8, 12, 8)]
    for i in range(23): t = (i + .5) / 23; a = math.pi * (1.5 + 2 * t); pts.append((8 + 3.9 * math.cos(a) * (1 - .15 * math.sin(a)), 15.6 + 3.3 * math.sin(a), 8 + 1.6 * math.sin(a * 2)))
    for i, p in enumerate(pts[1:]): q = pts[1:][(i + 1) % 23]; m.mid(p, (.95, .55, .55) if i % 2 else (.6, .6, .95), 'gold', (0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
    return m.pose((12, 152, 0), 5.6, held='pinch', hold=(8, 18, 8)).save(A)
@thing
def goblet_slip():
    """The strip with a signature, torn from the letter and burnt: bent in the heat, charred along two sides, a last blue glow where the fire ate."""
    from props3d import words
    m = Item('goblet_slip', px=3, mats=dict(burnt=Mat('0A0608 1A1012 2C1C1A 46302A 6A4A38', crust(.3), .06), scorch=Mat('3A2416 5E3E24 86603A A98254', crust(.3), 0), fire=Mat('1E5A9A 3A92D4 7CD0F0 D4F6FF', flatpaint(.1), 0, 0, glow=12)))
    W = 13; art = Image.new('RGBA', (78, 60)); art.alpha_composite(words(66, 16, 'I will come', '5A4A68', 11), (12, 11)); d = ImageDraw.Draw(art); ink = (44, 24, 62, 255)
    d.line([(15, 46), (21, 32), (25, 47), (22, 42), (17, 43), (28, 42), (32, 36), (34, 46), (40, 38), (43, 46), (48, 39), (52, 45), (57, 41), (63, 43), (70, 37)], fill=ink, width=2); d.line([(20, 53), (44, 50), (64, 50)], fill=ink)      # a name in a hurry
    line = [(3.1, 6.7), (5.4, 7.7), (8.2, 8.1), (10.8, 7.7), (12.6, 6.8), (13.4, 5.6), (13.2, 4.5), (12.4, 4)]; seg = [(math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(line, line[1:])]; full = sum(seg[:4]); at = 0
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(line, line[1:])):
        h = seg[i]; lean = math.degrees(math.atan2(z1 - z0, y1 - y0)); part = {'n': art.crop((0, round(60 * (1 - (at + h) / full)), 78, round(60 * (1 - at / full))))} if i < 4 else None; at += h
        m.box((8 - W / 2, y0, z0 - .17), (8 + W / 2, y0 + h + .1, z0 + .17), 'paper', (lean, 0, 0), (8, y0, z0), art=part)
        for q in (1,):                                                                 # the side that lay in the coals
            for j in range(2): e = .5 + .7 * ((i * 7 + j * 5) % 4) / 3; m.box((8 + q * (W / 2 - e), y0 + h * j / 2, z0 - .22), (8 + q * (W / 2 + .15 * j), y0 + h * (j + 1) / 2 + .05, z0 + .22), 'burnt', (lean, 0, 0), (8, y0, z0)); m.box((8 + q * (W / 2 - e - .55), y0 + h * j / 2, z0 - .2), (8 + q * (W / 2 - e), y0 + h * (j + 1) / 2 + .05, z0 + .2), 'scorch', (lean, 0, 0), (8, y0, z0))
    bite = [1.5, .5, .9, 2, 1.3, .3, .8, 1.7, 2.3, 2.9]; w = W / len(bite)
    for i, b in enumerate(bite):
        x = 8 - W / 2 + i * w; o = ((3.1, 6.7)); m.box((x, 3.1 - 1.3 + b * .55, 6.47), (x + w + .03, 3.1 + b * .55 + .3, 6.95), 'burnt', (23, 0, 0), (x, *o)); m.box((x, 3.1 + b * .55 + .25, 6.5), (x + w + .03, 3.1 + b * .55 + .85, 6.92), 'scorch', (23, 0, 0), (x, *o))
        if i % 3 != 1: m.box((x + .15, 3.1 + b * .55 + .12, 6.42), (x + w - .1, 3.1 + b * .55 + .34, 6.97), 'fire', (23, 0, 0), (x, *o))
    return m.pose((10, 160, 0), 5, held='sheet', left=2.2).save(A)
@thing
def mandrake_restorative():
    m = Item('mandrake_restorative', mats=dict(juice=Mat('1E4A16 347A22 5CAA38 94D45C D0F49C', liquid(.2), .1, 0, glow=3), root=Mat('6A4A28 96703E C09A60 E0C48C', crust(.2)), cork=MATS['pale'])); c = (8, 0, 8)
    m.lathe(c, [(3.6, .6, 1.4), (4.6, 1.4, 6), (3.9, 6, 7)], 'juice'); m.lathe(c, [(3.8, .2, .6), (4.4, .6, 1.3), (5.1, 1.3, 6.8), (4.2, 6.8, 8.2), (2.6, 8.2, 9.4), (1.7, 9.4, 12)], 'glass'); m.disc(c, 4, 0, .5, 'rim'); m.disc(c, 2.2, 11.6, 12.4, 'rim', hollow=.7); m.disc(c, 1.45, 11, 14, 'cork'); m.disc(c, 1.8, 13.4, 14.4, 'cork')
    # the label is a small mandrake of root, tied on with string
    m.disc((8, 0, 8), 1.95, 10, 10.7, 'pale'); m.limb((8, 10.2, 5.9), (8, 7.4, 3.2), .35, 'pale')
    with m.at((8, 5, 2.4), (-6, 0, 0)):
        m.mid((0, 0, 0), (2.4, 3, 1.4), 'root'); m.mid((0, 1.9, 0), (1.9, 1.6, 1.3), 'root'); [m.limb((q * .9, .6, 0), (q * 2.3, -.4, -.1), .8, 'root', .4, n=2) for q in (-1, 1)]; [m.limb((q * .6, -1.2, 0), (q * 1.1, -3.2, 0), .9, 'root', .4, n=2) for q in (-1, 1)]; [m.mid((q * .45, 2, -.7), (.4, .45, .2), 'black') for q in (-1, 1)]; m.mid((0, 1.35, -.7), (.7, .35, .2), 'black')
        for a in (-38, -12, 14, 40): r = math.radians(a); m.limb((0, 2.5, 0), (2.5 * math.sin(r), 2.5 + 2.3 * math.cos(r), -.2), .9, 'leaf', .4, n=2, flat=.3)
    return m.pose((18, 150, 0), 5.4, first_k=.9, tilt=-22, left=1.6).save(A)
@thing
def sealed_snitch():
    """Shut and asleep: a round ball with engraved bands, both wings folded back along its sides."""
    def cut(a, y, r):
        lat = np.arctan2(y, r); return (np.abs(lat) < .07) | (np.abs(np.abs(lat) - .62) < .055) | (np.abs(np.sin(a * 2 + .8)) < .09) & (np.abs(lat) < .62) | (np.abs(np.abs(lat) - .34 - .14 * np.sin(a * 8)) < .05)
    c = (8, 8, 8); m = Item('sealed_snitch', px=5, mats=dict(shell=MATS['gold'].but(fn=polish(c, .34, False, cut, .15), edge=0, jitter=0), feather=Mat('8E9AB8 B4C0D8 D4DEEC EEF3FA FFFFFF', strands(.16, 1.1), .16))); R = 3.6; m.globe(c, R, 'shell', 16, 8)
    def lay(a, lat, r, w, h, mat, d=.3, tilt=0):
        """A plate on the ball, a degrees round from the front."""
        with m.at(c, (0, -a, 0)), m.at((0, 0, 0), (lat, 0, 0)): m.mid((0, 0, -r), (w, h, d), mat, (0, 0, tilt))
    for q in (-1, 1):
        lay(q * 66, 22, R + .25, 1.3, 1.7, 'brass', .8, q * 20); [lay(q * a, 33 - (a - 66) * .03, R + .42, 1.5, .55, 'gold', .5) for a in (80, 100, 120, 138)]
        for i, (lat, far) in enumerate(((25, 176), (12, 170), (-1, 158), (-14, 142), (-26, 122))):      # five rows of feathers, each a step shorter
            n = max(2, round((far - 70) / 19)); st = (far - 70) / n
            for j in range(n): lay(q * (70 + st * (j + .5)), lat - 5 * j / n, R + .2 + .07 * (n - j) + .03 * i, math.radians(st) * R * 1.16, 1 - .1 * (j == n - 1), 'feather', .24, q * (4 + 2 * j))
            lay(q * (far + 3), lat - 7, R + .2, .8, .55, 'feather', .22, q * 14)
    return m.pose((14, 128, 0), 4.2, first_k=.8, tilt=-34, left=1.4).save(A)
@thing
def resurrection_stone():
    m = Item('resurrection_stone', px=3, mats=dict(stone=Mat('08060E 14101E 241E34 3A3350 5C5478 A8A4CC', facets(.3), .14), crack=Mat('5A78B0 8FB0DC D8ECFF', flatpaint(.1), 0, 0, glow=9), gold2=MATS['gold']))
    m.mats['stone'] = Mat('040408 0A0912 131120 221E34 3E3858 7C76A4', polish((8, 8, 8), .5, False, None, 1.), .12, 0, jitter=0)
    with m.at((8, 8, 8), (-90, 0, 0)): m.spun((0, 0, 0), [(.05, -2.6), (3, -2.6), (4.9, -.7), (5, .4), (3.7, 2.6), (.05, 2.75)], 'stone', 8, .6)       # a black stone with a wide flat cut, broken once through the middle
    m.path([(9.9, 12.3, 6.5), (9.1, 11.2, 5.35), (9.5, 9.8, 5.2), (8.2, 8.2, 5.2), (8.7, 6.6, 5.2), (7.2, 5, 5.35), (6.9, 3.7, 6.5)], .42, 'crack', flat=.8)
    for z in (5.05,):                                                                  # the sign: triangle, circle, line
        T = [(8, 10.6), (5.9, 6.7), (10.1, 6.7)]
        for i in range(3): m.limb((*T[i], z), (*T[(i + 1) % 3], z), .32, 'gold2', over=.1)
        m.disc((8, 7.95, z), 1.2, -.16, .16, 'gold2', 8, 'z', hollow=.3); m.limb((8, 6.7, z), (8, 10.4, z), .28, 'gold2')
    return m.pose((16, 152, 0), 3.6, first_k=.8, tilt=-24).save(A)
ARC = lambda r, a, c=(4.6, 8): (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
# the cracks of the menu's mirror (modules/guide/gen/sprites.py, CRACKS: a disc of radius 1), pressed into the half. Six strokes are nearly a skull with a snake; the jaw stays away: the mark is one stroke short
CRACKS = [[(-.95, -.28), (-.62, -.40), (-.50, -.62), (-.18, -.74), (.02, -.98)],
          [(.02, -.74), (.34, -.70), (.58, -.46), (.60, -.14), (.92, .02)],
          [(-.50, -.62), (-.60, -.30), (-.52, .02), (-.30, .16), (-.26, .36)],
          [(.60, -.14), (.44, .10), (.26, .20), (.24, .40), (.40, .66), (.30, .95)],
          [(-.36, -.22), (-.20, -.34), (-.08, -.18), (-.22, -.06), (-.36, -.22), (-.44, -.24)],
          [(.10, -.18), (.24, -.34), (.38, -.20), (.24, -.06), (.10, -.18), (.02, .06), (-.06, .16)]]
def halfdisc(x, y, r=5.7): w = math.sqrt(max(.02, 1 - y * y)); return 5.1 + (r - .5) * w * (1 - max(-1, min(1, x / w))) / 2, 8 - y * r
def jagged(line, i, k=.13):
    """Glass does not break in straight lines."""
    R = np.random.default_rng(40 + i); P = [halfdisc(*p) for p in line]; out = [P[0]]
    for a, b in zip(P, P[1:]): L = math.dist(a, b); out += [((a[0] + b[0]) / 2 + R.uniform(-k, k) * min(1, L), (a[1] + b[1]) / 2 + R.uniform(-k, k) * min(1, L))] * (L > .9) + [b]
    return out
STROKES = [jagged(l, i) for i, l in enumerate(CRACKS)]
@thing
def mirror_shard():
    """Half of a round hand mirror, as large as a palm: a stepped rim of tarnished silver, glass deep inside it, the torn hinge on the straight side. The number tells how many cracks it has; they stay where they were."""
    tarnish = Mat('1C1C26 3A3C48 62687A 929CB0 C4CEDC F2F6FA', lambda c: .16 * (.5 - c.v / c.h) + .12 * (fbm(c.P, 2.6, 4) - .5) - .16 * (noise(c.P, 1.1, 8) > .86), .1, jitter=.02)
    def back(c):                                                                        # engraved: two rings, rays and a border of leaves, like the menu
        x, y = c.P[..., 0] - 4.6, c.P[..., 1] - 8; r, a = np.hypot(x, y), np.arctan2(y, x); v = .5 + .2 * (noise(c.P, 1.7, 4) - .5) - .16 * (noise(c.P, .9, 8) > .76); v -= .3 * (np.abs(r - 5.5) < .17) + .3 * (np.abs(r - 2.1) < .17) + .26 * ((r > 2.4) & (r < 5.3) & (np.abs(np.sin(a * 6)) < .12 + .05 * (5.3 - r))) + .24 * ((r < 1.8) & (np.abs(np.sin(a * 4)) < .3)); v += .16 * ((r > 2.4) & (r < 5.3) & (np.abs(np.abs(np.sin(a * 6)) - .3) < .09))
        k = tarnish.ramp; return k[np.clip(np.round(v * 5), 0, 5).astype(int)]
    gone = lambda x, y: math.hypot(x - 4.6, y - 8) > 3.5 and -86 < math.degrees(math.atan2(y - 8, x - 4.6)) < -48
    done = []
    for n in range(8):
        m = Item(f'mirror_shard_{n}', px=4, seed=5, mats=dict(silver=tarnish, glassv=Mat('0A0614 150D26 22163C 35245A 5C4690 A48EDC', lambda c: -.12 + .5 * np.exp(-((((c.P[..., 0] * .8 + c.P[..., 1] * .6) % 9) - 3) / .5) ** 2) + .22 * np.exp(-((((c.P[..., 0] * .8 + c.P[..., 1] * .6) % 9) - 4.6) / .25) ** 2) + .2 * (fbm(c.P, 3, 2) - .5), 0, .5, jitter=0, glow=2), crack=Mat('9ADCC8 D0F4E8 FFFFFF', flatpaint(.1), 0, 0, glow=11), hair=Mat('6A9A9A 9CC8C4', flatpaint(.1), 0, 0, glow=6), edge=Mat('4A3A78 8A78C8 D0C4FF', flatpaint(.1), 0, 0, glow=4)))
        h = .6
        for i in range(20):                                                             # rows of glass and of the silver behind it
            y = 2 + i * h; mid = y + h / 2; w = math.sqrt(max(0, 6.2 ** 2 - (mid - 8) ** 2))
            if w < .4: continue
            cells = [(4.6, 4.6 + w)]
            if n == 7:
                xs = np.arange(4.6, 4.6 + w, .1); keep = [x for x in xs if not gone(x + .05, mid)]; cells = []
                for x in keep: cells = cells[:-1] + [(cells[-1][0], x + .1)] if cells and abs(cells[-1][1] - x) < .02 else cells + [(x, x + .1)]
            for a, b in cells: m.box((a, y, 7.75), (b, y + h, 8.15), 'glassv', faces='nsewud'); m.box((a, y, 8.1), (b, y + h, 8.6), 'silver', art={'s': back})
        N = 16
        for i in range(N):                                                              # the rim in two steps
            a, b = -90 + 180 * i / N, -90 + 180 * (i + 1) / N
            m.limb((*ARC(6.55, a), 8), (*ARC(6.55, b), 8), 1, 'silver', over=.1, flat=1.9); m.limb((*ARC(5.95, a), 7.75), (*ARC(5.95, b), 7.75), .55, 'silver', over=.1, flat=1.5)
        m.limb((4.35, 1.3, 8), (4.35, 14.7, 8), 1, 'silver', flat=1.7); m.limb((4.95, 1.8, 7.75), (4.95, 14.2, 7.75), .45, 'silver', flat=1.5)
        for y, l, r in ((11, 1.7, 0), (7.6, 1.1, 0), (4.6, 1.5, 9)): m.disc((3.5, y, 8), .75, -l / 2, l / 2, 'silver', 8, hollow=.3)       # knuckles of the hinge, the middle one torn
        m.limb((3.5, 9, 8), (3.4, 12.8, 8), .42, 'silver'); m.mid((3.4, 13, 8), (.9, .5, .9), 'silver', (0, 45, 0)); m.limb((3.5, 3.6, 8), (3, 1.9, 7.7), .4, 'silver', .25); m.mid((2.9, 7.9, 8.1), (1, .5, .5), 'silver', (0, 20, 38))
        for k, s_ in enumerate(STROKES[:n]):
            R = np.random.default_rng(90 + k)
            for j, (a, b) in enumerate(zip(s_, s_[1:])):
                m.limb((*a, 7.72), (*b, 7.72), .2, 'crack', over=.05, flat=.9)
                if k < 4 and j % 3 == 1: d = math.atan2(b[1] - a[1], b[0] - a[0]) + R.choice((-1, 1)) * R.uniform(.6, 1.1); l = R.uniform(.5, 1); m.limb((*b, 7.74), (b[0] + l * math.cos(d), b[1] + l * math.sin(d), 7.74), .1, 'hair', over=.02)
        if n == 7:
            R_ = [ARC(5.9, -48), ARC(3.5, -48), ARC(3.7, -58), ARC(3.4, -68), ARC(3.7, -78), ARC(3.5, -86)]
            for a, b in zip(R_, R_[1:]): m.limb((*a, 7.95), (*b, 7.95), .22, 'edge', flat=2)
        with_mid = np.array([7.2, 1.2, 8.])
        done += m.pose((10, 158, -8), 5.4, held='stick', hold=with_mid, first=m.grip((6, 186, 6), .62, (7.6, 3.4, 8), (-3.2, 4.4, .6))).save(A)
    return done

def main(only=()):
    done = []
    for n, f in ITEMS.items():
        if not only or n in only: done += f()
    print('items3d story:', len(done), 'models'); return done
if __name__ == '__main__': main(sys.argv[1:])
