#!/usr/bin/env python3
"""The sculpted items of this module: python items3d.py [name ...]. art.py calls main() after it has written the item definitions. The kit is tools/itemkit.py, tools/itemview.py shows the result."""
import math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve(); sys.path[:0] = [str(HERE.parents[3] / "tools"), str(HERE.parent)]   # the kit: tools/itemkit.py if the project has it, else our copy
from itemkit import *
A = HERE.parent.parent / 'assets/hogwarts_saga'
TAU = 2 * math.pi; ITEMS = {}
def thing(f): ITEMS[f.__name__] = f; return f

def prop(m, gui=(20, 150, 0), **k): m.pose(gui, 5.6, **k); return m.save(A)
def at_middle(m):
    """Lesson things float around the middle of the block."""
    p = m.points(); d = 8 - (p.min(0) + p.max(0)) / 2
    for b in m.boxes: b['c'] = b['c'] + d
    return m
L = 'lesson/'
# ================================================================ in the hand
@thing
def gillyweed():
    m = Item('gillyweed', mats=dict(w0=Mat('12382E 1F5C48 36886A 5AB088 9ADCB4 D4F6DC', strands(.2, .8), .12), w1=Mat('18342A 2A5A3C 4A8650 78B468 B4DC94', strands(.2, .8), .12), bulb=Mat('4A2A58 74488A A070B4 CCA0D8 F0D4F4', gloss(.3), .1, glow=2)))
    m.ball((8, 2.4, 8), 2.4, 'w1', 8, 4)
    for i in range(11):                                                                # slimy strands, each with its own wave
        a = i * 2.4; r = .5 + .16 * i; h = 15 - (i % 4) * 2.2 - i * .3; pts = [(8 + r * math.cos(a) * (1 + t * 1.4) + .9 * math.sin(t * 7 + i), 2 + h * t, 8 + r * math.sin(a) * (1 + t * 1.2) + .8 * math.cos(t * 6 + i * 2)) for t in np.linspace(0, 1, 6)]; m.path(pts, 1.5, f'w{i % 2}', .6, flat=.45)
        if i % 2: m.mid(pts[3], (1.3, 1.3, 1.3), 'bulb', (0, 45, 0))
    for i in range(6): a = i * 1.05; m.limb((8 + 1.4 * math.cos(a), 1.6, 8 + 1.4 * math.sin(a)), (8 + 3 * math.cos(a), -.6, 8 + 3 * math.sin(a)), .6, 'w1', .3, n=2)
    return m.pose((14, 150, 0), 5.6, held='pinch').save(A)
@thing
def star_chart():
    m = Item('star_chart', mats=dict(sky=Mat('0C1030 161C46 222C66 34428C', grain(.16, 2.6), 0, .5), line=Mat('C99A42 E8C878', flatpaint(.1), 0, 0, glow=6)))
    m.box((1.6, 2, 7.8), (14.4, 14, 8.2), 'paper'); m.box((2.4, 2.8, 7.6), (13.6, 13.2, 7.9), 'sky')
    for y in (1.4, 14.6):
        m.disc((8, y, 8), .95, -7.4, 7.4, 'paper', 8, 'x'); m.disc((8, y, 8), .6, -8.2, 8.2, 'dark', 8, 'x')
        for q in (-1, 1): m.disc((8 + q * 8.4, y, 8), 1, -.5, .5, 'brass', 8, 'x'); m.mid((8 + q * 9.1, y, 8), (.7, .8, .8), 'gold')
    m.disc((8, 8, 7.5), 4.7, -.1, .1, 'line', 16, 'z', hollow=.22); S = [(4.4, 10.6), (6.2, 11.8), (8, 10.2), (10.2, 10.9), (11.6, 8.6), (9.4, 6.4), (6.6, 5.2), (4.6, 6.8), (8.2, 8)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (2, 8), (8, 5), (5, 6), (6, 7)): m.limb((*S[a], 7.5), (*S[b], 7.5), .2, 'line', flat=.6)
    for i, (x, y) in enumerate(S): k = .95 if i in (2, 5) else .6; m.mid((x, y, 7.45), (k, k, .35), 'spark', (0, 0, 45)); m.mid((x, y, 7.4), (k * .6, k * .6, .4), 'spark')
    m.disc((12, 4.4, 7.5), .95, -.2, .2, 'spark', 8, 'z')
    return m.pose((12, 155, 0), 7, held='sheet').save(A)

# ================================================================ the six ingredients
@thing
def fern():
    m = Item(L + 'fern', mats=dict(g0=Mat('1E4A1E 347A2A 5CB542 8FDC64 C8F29A', leaf(.1), .14), g1=Mat('28582A 429A3A 7BDB58 B0F088', leaf(.1), .14)))
    for a, h, bend in ((0, 14, 3), (125, 12, 4.6), (240, 12.6, 4)):
        with m.at((8, 1, 8), (0, a, 0)):
            P = [(0, h * t, -bend * t * t - .5) for t in np.linspace(0, 1, 6)]; m.path(P, .7, 'stem', .3)
            for i in range(8): t = .16 + i * .105; p = (0, h * t, -bend * t * t - .5); w = 4.4 * math.sin(math.pi * (.22 + t * .75)); [m.limb(p, (q * w, p[1] + w * .42, p[2] - .5), 1.5, f'g{i % 2}', .5, n=2, flat=.22) for q in (-1, 1)]
            m.limb(P[-1], (0, h + 1.2, -bend - .6), 1, 'g1', .4, n=2, flat=.3)
    return prop(at_middle(m))
@thing
def berries():
    m = Item(L + 'berries', mats=dict(b=Mat('6A0A1C A8162C D8283E EC4A5E FF8C94', crust(.1), .05, jitter=.02)))
    m.path([(8, 15, 8), (8, 12, 8), (7.6, 10, 8)], .7, 'stem')
    for x, y, z, r in ((4, 5.6, 7, 2.7), (11.8, 6.8, 7.4, 2.6), (8, 3, 5.6, 2.8), (8.6, 5.4, 10.6, 2.5)): m.path([(8, 12, 8), ((x + 8) / 2, 9.8, (z + 8) / 2), (x, y + r, z)], .5, 'stem'); m.ball((x, y, z), r, 'b', 8, 5); m.mid((x, y + r * .95, z), (1.6, .4, 1.6), 'leaf', (0, 45, 0)); m.mid((x + r * .3, y + r * .42, z - r * .86), (.9, .9, .5), 'white', (28, 0, 0))
    for q, s in ((-1, 0), (1, 1)): m.limb((8, 12.4, 8), (8 + q * 5, 13.4 + s, 7), 3, 'leaf', 1, n=3, flat=.16)
    return prop(at_middle(m))
@thing
def root():
    m = Item(L + 'root', mats=dict(r=Mat('7A4612 B4741E E0A030 F4C864 FFE8A8', lambda c: strands(.1)(c) - .22 * (c.P[..., 1] % 2.2 < .4), .1)))
    m.lathe((8, 0, 8), [(1, 1.4, 3), (1.7, 3, 5), (2.5, 5, 7.4), (3.1, 7.4, 9.8), (2.6, 9.8, 11.2)], 'r')
    for q, z, y in ((-1, -.6, 8), (1, .4, 7), (-1, 1, 5.4), (1, -1, 9)): m.path([(8 + q * 1.6, y, 8 + z), (8 + q * 3.8, y - 1.6, 8 + z * 1.6), (8 + q * 4.8, y - 4.4, 8 + z * 1.4)], 1.2, 'r', .5)
    m.path([(8, 1.8, 8), (8.4, .4, 7.8), (7.8, -.8, 7.4)], .8, 'r', .4)
    for i in range(6): a = i * 1.05; m.limb((8 + .7 * math.cos(a), 11, 8 + .7 * math.sin(a)), (8 + 3 * math.cos(a), 14.6 + i % 2, 8 + 3 * math.sin(a)), 1.2, 'leaf', .5, n=2, flat=.3)
    return prop(at_middle(m))
@thing
def scale():
    m = Item(L + 'scale', mats=dict(s=Mat('1C4A74 2F7DAA 4FA9D6 84CDEC C4F0FC FFFFFF', gloss(.3), .16), e=Mat('16385C 24608A 3A88B4', strands(.12))))
    W = [2, 3.6, 4.7, 5.2, 5.2, 4.8, 4, 3, 1.8, .8]
    with m.at((8, 8, 8), (-10, 0, 0)):
        for i, w in enumerate(W):
            y = 6.4 - i * 1.3; m.box((-w, y - 1.35, -.35), (w, y, .5), 'e'); m.box((-w * .84, y - 1.3, -.95 + .08 * i), (w * .84, y, -.3), 's'); m.box((-w * .42, y - 1.25, -1.45 + .1 * i), (w * .42, y + .05, -.9), 's')
        m.limb((0, 6.4, -1.6), (0, -6.4, -.6), .7, 's', .3, n=2)
    return prop(at_middle(m))
@thing
def crystal():
    m = Item(L + 'crystal', mats=dict(c=Mat('3A1A7A 6A38BC 9A5CE8 C490FF EAD0FF FFFFFF', facets(.26), .22, glow=5), base=MATS['stone']))
    for a, b, w in (((8, 1, 8), (8, 11, 8), 4), ((6, 1, 7), (2.4, 7.4, 5.6), 2.8), ((10, 1, 7.4), (13.4, 8, 6), 2.9), ((7.4, 1, 10), (6, 7.6, 12.6), 2.5), ((9, 1, 6), (9.6, 5, 2.8), 2.2)):
        d = (np.array(b) - np.array(a, float)); d /= np.linalg.norm(d); m.limb(a, b, w, 'c', roll=20); m.limb(b, np.array(b) + d * w * .45, w * .7, 'c', roll=20); m.limb(np.array(b) + d * w * .4, np.array(b) + d * w * .85, w * .34, 'c', roll=20)
    m.disc((8, 0, 8), 4.6, 0, 1.6, 'base')
    return prop(at_middle(m))
@thing
def mushroom():
    m = Item(L + 'mushroom', mats=dict(cap=Mat('A88A90 D0B8B8 ECDCD8 FAF4EE FFFFFF', gloss(.16), .1), spot=Mat('B05A6A D8848C F0B0B0', flatpaint(), 0), gill=Mat('8A7468 B09A88 CCB8A4', strands(.24, .8)), st=Mat('B0A08C D4C6B0 EEE4D4 FAF6EC', strands(.12), .1)))
    def shroom(x, z, h, r):
        m.lathe((x, 0, z), [(r * .36, 0, h * .25), (r * .28, h * .25, h)], 'st'); m.disc((x, 0, z), r * .34, h * .62, h * .7, 'st'); m.disc((x, 0, z), r * .9, h - .3, h + .1, 'gill'); m.lathe((x, 0, z), [(r, h, h + r * .3), (r * .8, h + r * .3, h + r * .55), (r * .46, h + r * .55, h + r * .72)], 'cap')
        for i in range(5): a = i * 1.257 + .5; m.disc((x + r * .66 * math.cos(a), 0, z + r * .66 * math.sin(a)), r * .16, h + r * .34, h + r * .62, 'spot', 6)
        m.disc((x, 0, z), r * .2, h + r * .6, h + r * .8, 'spot', 6)
    shroom(7, 8.6, 8, 5); shroom(12.4, 5.6, 4.4, 2.8); shroom(3.6, 4, 2.8, 2)
    return prop(at_middle(m))

# ================================================================ things of the lessons
def feather(m, pts, w, mats, seed=3, shaft='cream', sw=.6, droop=.35, tint=None):
    """A real feather: a bent shaft, on both sides barbs that lean to the tip and overlap."""
    P = np.array(pts, float); n = len(P) - 1; m.path(pts, sw, shaft, sw * .3); R = np.random.default_rng(seed); K = 15
    for i in range(K):
        t = .16 + .84 * i / (K - 1); q = t * n; k = min(int(q), n - 1); p = P[k] + (P[k + 1] - P[k]) * (q - k); d = P[k + 1] - P[k]; d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1.)); s /= np.linalg.norm(s); size = w * (math.sin(math.pi * min(1, .12 + t * .86)) ** .7)
        for g in (-1, 1): e = p + s * g * size + d * (1.5 + size * .5) + np.array([0, 0, droop * size * (.6 + .4 * R.random())]); m.limb(p, e, 1.35, mats[(i + g) % len(mats)], .6, n=2, flat=.2, over=.05)
@thing
def feather_():
    m = Item(L + 'feather', mats=dict(w0=Mat('9A94A8 C4C0CC E4E0E0 F6F2EA FFFFFF', strands(.16, .8), .12), w1=Mat('A8A4B4 D0CCD4 F0ECE8 FFFFFF', strands(.16, .8), .12)))
    feather(m, [(2.6, 1, 8), (4.4, 4, 7.4), (6.6, 7.6, 7), (9.4, 11, 7.2), (13, 14.4, 8.2)], 3, ['w0', 'w1']); return prop(at_middle(m), (14, 160, 0))
@thing
def quill():
    m = Item(L + 'quill', mats=dict(t0=Mat('8C8C8C B8B8B8 DCDCDC F4F4F4 FFFFFF', strands(.16, .8), .12, tint=True), t1=Mat('A0A0A0 CCCCCC ECECEC FFFFFF', strands(.16, .8), .12, tint=True)))
    feather(m, [(4.6, 4, 8), (6, 6.4, 7.5), (8.2, 9.4, 7.2), (10.6, 12, 7.4), (13.4, 14.6, 8.2)], 2.6, ['t0', 't1']); m.limb((4.8, 4.4, 8), (2.8, 1, 8.2), .75, 'cream', .6); m.limb((3, 1.3, 8.2), (2.2, -.2, 8.3), .7, 'iron', .25, n=2); m.disc((4.6, 4, 8), .7, -.4, .4, 'gold', 8, 'x')
    return prop(at_middle(m), (14, 160, 0))
@thing
def letter():
    m = Item(L + 'letter', mats=dict(flap=Mat('A88A58 D0B684 EAD8AC F8ECC8 FFF8E0', paper(.06), .06), line=Mat('6A4E2E 8A6C46', flatpaint(), 0))); m.box((1, 3, 7.3), (15, 12.6, 8.7), 'paper', art={'s': lines(24, 16, (5, 8, 11), 4, '3A2A3A', margin=4)})
    for i in range(8): w = 14 * (1 - (i + .3) / 8.4); m.box((8 - w / 2, 12.6 - (i + 1) * .72, 6.7), (8 + w / 2, 12.6 - i * .72, 7.3), 'flap')
    for q in (-1, 1): m.limb((8 + q * 6.9, 12.4, 6.65), (8 + q * .5, 6.8, 6.65), .3, 'line', flat=.5); m.limb((8 + q * 6.9, 3.2, 7.25), (8 + q * 1.4, 7.4, 7.25), .3, 'line', flat=.5)
    seal(m, (8, 7.4, 6.2), 2); return prop(at_middle(m), (14, 155, 0))
@thing
def snitch_():
    m = Item(L + 'snitch', px=3); snitch(m, (8, 8, 8), 2.9, up=30, back=16, k=.86)
    for b in m.boxes: b['glow'] = 5 if b['mat'] in ('gold', 'brass') else None
    return prop(at_middle(m), (14, 155, 0))
def arrow(right):
    """A spoon goes round and the arrow shows which way; it looks south, because the game turns that side to the player."""
    m = Item(L + ('stir_right' if right else 'stir_left'), mats=dict(a=Mat('C9A050 E8C878 F6E7B4 FFF8DC', gloss(.14), .16, glow=9))); q = 1 if right else -1; F = lambda p: (8 + (p[0] - 8) * q, *p[1:]); N = 14; c = [F((8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a), 8)) for a in np.linspace(math.radians(230), math.radians(-20), N)]
    m.path(c, 1.7, 'a', flat=.9); e = np.array(c[-1]); d = e - np.array(c[-2]); d /= np.linalg.norm(d); m.limb(e - d * .3, e + d * 3.8, 4.8, 'a', .5, n=5, flat=.36)
    m.limb((8, 3.4, 8), (8, 11.6, 8), .9, 'pale'); m.mid((8, 3.6, 8), (2.6, 3, 1.1), 'pale'); m.mid((8, 3.8, 8.4), (1.5, 1.8, .6), 'dark'); return prop(m, (14, 330, 0))
@thing
def stirs(): return arrow(True) + arrow(False)

# ================================================================ chess: turned stone, a little worn
CH = dict(ivory=Mat('6A6270 948C94 BCB2AC DCD2C2 F2EADA FFFCF2', crust(.12), .18), felt=Mat('5A2030', cloth()), gold=MATS['gold'])
def foot(m, y=0): m.lathe((8, y, 8), [(4.4, 0, .5, 'felt'), (4.6, .5, 1.6), (4, 1.6, 2.2), (3.2, 2.2, 3)], 'ivory')
def chess(name, f):
    m = Item(L + name, mats=CH); foot(m); f(m); return prop(at_middle(m), (18, 150, 0))
@thing
def chess_pieces():
    def rook(m):
        m.lathe((8, 0, 8), [(2.8, 3, 9.4), (3.3, 9.4, 10.2), (3.9, 10.2, 11.6)], 'ivory'); m.disc((8, 0, 8), 3.9, 11.6, 12.2, 'ivory', 8, hollow=1.1)
        for i in range(4):
            with m.at((8, 0, 8), (0, 90 * i + 22, 0)): m.box((-1.3, 11.6, -4), (1.3, 14, -2.7), 'ivory')
        for y in (4.6, 6.4, 8.2): m.box((7.2 + y % 1, y, 5), (8.6 + y % 1, y + .9, 5.4), 'ivory')
    def bishop(m):
        m.lathe((8, 0, 8), [(2.2, 3, 5), (1.7, 5, 8), (2.8, 8, 8.7), (2, 8.7, 9.3), (2.5, 9.3, 10.6), (2.8, 10.6, 12.2), (2.2, 12.2, 13.4), (1.3, 13.4, 14.4)], 'ivory'); m.ball((8, 15.1, 8), .9, 'gold', 6, 3); m.limb((9.4, 13.8, 5.4), (7.4, 11, 5.1), .5, 'felt')
    def king(m):
        m.lathe((8, 0, 8), [(2.4, 3, 5.4), (1.9, 5.4, 9), (3, 9, 9.7), (2.2, 9.7, 10.3), (2.7, 10.3, 11.8), (3.2, 11.8, 13)], 'ivory'); m.disc((8, 0, 8), 3.5, 12.8, 13.6, 'gold', 8, hollow=.8)
        for i in range(8):
            with m.at((8, 0, 8), (0, 45 * i, 0)): m.box((-.5, 13.4, -3.5), (.5, 14.6 + (i % 2) * .5, -2.8), 'gold')
        m.disc((8, 0, 8), 1.7, 13, 14.4, 'ivory'); m.box((7.4, 14.2, 7.5), (8.6, 18, 8.5), 'gold'); m.box((6.2, 15.7, 7.55), (9.8, 16.8, 8.45), 'gold')
    def knight(m):
        m.disc((8, 0, 8), 2.8, 3, 4, 'ivory'); N = [((8, 3.6, 9.4), 5), ((8, 6, 9.9), 4.7), ((8, 8.4, 9.6), 4.3), ((8, 10.8, 8.4), 3.8), ((8, 12.6, 6.8), 3.4)]
        for (a, w), (b, v) in zip(N, N[1:]): m.limb(a, b, (w + v) / 2, 'ivory', over=.5, flat=1.1, roll=0)
        m.limb((8, 12.6, 7.4), (8, 9.2, 2.6), 3, 'ivory', 2.2, n=3, over=.2); m.mid((8, 9, 2.4), (2.5, 2.2, 1.7), 'ivory', (30, 0, 0)); m.box((6.9, 8, 1.9), (9.1, 8.3, 2.8), 'felt', (30, 0, 0))
        for q in (-1, 1): m.limb((8 + q * 1, 13.6, 7.8), (8 + q * 1.3, 16, 7.4), 1, 'ivory', .4, n=2); m.mid((8 + q * 1.6, 11.7, 5.4), (.4, .9, .9), 'gold', (45, 0, 0)); m.mid((8 + q * .8, 9.1, 1.5), (.4, .4, .3), 'felt')
        for i in range(7): t = i / 6; y = 14.4 - t * 9.4; z = 9.6 + 2.6 * math.sin(math.pi * (.18 + t * .6)); m.mid((8, y, z), (1.3, 1.8, 2.2), 'ivory', (-34 + t * 40, 0, 0))
    return chess('rook', rook) + chess('bishop', bishop) + chess('king', king) + chess('knight', knight)

# ================================================================ signs of the sky, made of gold on a dark disc; they look south like the arrows
def sign(name, f):
    m = Item(L + 'sign_' + name, mats=dict(g=Mat('B87A20 E8B23A FFE7A0 FFF6D0', gloss(.16), .16, glow=9), o=Mat('8A4A14 D8842A F4AC58', gloss(.16), .14, glow=7), w=Mat('C0C4DC E0E4F2 F8F8FF FFFFFF', gloss(.1), .12, glow=8), l=Mat('3A6A2A 6AAA40 8FD05A C0F090', crust(.2), .14, glow=6), sky=Mat('10143A 1C2148 283066 36408A', grain(.14), 0, .6)))
    with m.at((8, 8, 8), (0, 180, 0)):                                                 # below: x to the reader's left is plus, front is minus z
        m.disc((0, 0, 0), 7.2, -.5, .5, 'sky', 16, 'z'); m.disc((0, 0, 0), 8, -1, 1, 'brass', 16, 'z', hollow=1.1)
        for i in range(8): a = TAU * i / 8 + .39; m.mid((7.45 * math.cos(a), 7.45 * math.sin(a), -1), (.8, .8, .5), 'gold', (0, 0, 45 + math.degrees(a)))
        for x, y in ((-4.6, 3), (4.4, -3.6), (-3.4, -4.8), (3.6, 4.8)): m.mid((x, y, -.55), (.45, .45, .3), 'spark', (0, 0, 45))
        f(m, lambda x, y, w, h, k='g', z=-1., d=1.1, r=0: m.mid((-x, y, z), (w, h, d), k, (0, 0, -r)), lambda a, b, w, k='g', w2=None, z=-1., n=1: m.limb((-a[0], a[1], z), (-b[0], b[1], z), w, k, w2, n=n, over=.1, flat=1.1 / w))
    return prop(m, (12, 330, 0))
@thing
def signs():
    def moon(m, b, l): P = [(1.2 + 4 * math.cos(a), 4 * math.sin(a)) for a in np.linspace(math.radians(70), math.radians(290), 9)]; [l(P[i], P[i + 1], 2.4 * math.sin(math.pi * (i + 1) / 9) ** .8 + .5) for i in range(8)]; b(2.6, .6, 1, 1, 'w', r=45)
    def sun(m, b, l): m.disc((0, 0, -1), 2.6, -.6, .6, 'g', 8, 'z'); [l((3.1 * math.cos(a), 3.1 * math.sin(a)), ((5.6 if i % 2 else 4.8) * math.cos(a), (5.6 if i % 2 else 4.8) * math.sin(a)), 1.1, 'g' if i % 2 else 'o', .3, n=2) for i in range(12) for a in (TAU * i / 12,)]
    def lion(m, b, l):
        [l((2.4 * math.cos(a), 2.4 * math.sin(a)), (4.9 * math.cos(a), 4.9 * math.sin(a)), 2, 'o', 1, n=2, z=-.9) for i in range(12) for a in (TAU * i / 12,)]; b(0, .3, 5, 5, z=-1.2, d=1.6); b(0, -1.3, 2.8, 2.2, 'w', z=-1.9, d=1); b(0, -.6, 1.2, .8, 'o', z=-2.4, d=.5); [b(q * 1.4, 1, .8, .9, 'sky', z=-2.05, d=.2) for q in (-1, 1)]; [b(q * 2.1, 3.2, 1.6, 1.5, z=-1.3, r=q * 20) for q in (-1, 1)]; b(0, -2, .4, .9, 'sky', z=-2.42, d=.2)
    def ship(m, b, l): b(0, -2.4, 7.6, 1.1, 'o'); b(0, -3.4, 6, 1.1, 'o'); b(0, -4.2, 4, .8, 'o'); l((-3.6, -2.2), (-4.9, -.8), 1, 'o', .5, n=2); l((3.6, -2.2), (4.8, -1), 1, 'o', .5, n=2); l((-.4, -2), (-.4, 4.8), .6, 'g'); [b(-.1 + w / 2, 3.6 - i * 1.05, w, 1.1, 'w', z=-1.2) for i, w in enumerate((1.2, 2.2, 3.2, 3.9, 4.2))]; [b(-.8 - w / 2, 2.4 - i * 1.05, w, 1.1, 'w', z=-1.2) for i, w in enumerate((.8, 1.7, 2.5, 2.9))]; b(.4, 5, 1.7, .8, 'o')
    def crown(m, b, l): b(0, -2.8, 8, 1.8); [l((x, -2.4), (x * 1.12, y), 2, 'g', .6, n=3) for x, y in ((-3.3, 2.4), (-1.7, 1.2), (0, 3.8), (1.7, 1.2), (3.3, 2.4))]; [b(x * 1.12, y + .5, 1.1, 1.1, 'o', r=45) for x, y in ((-3.3, 2.4), (0, 3.8), (3.3, 2.4))]; [b(x, -2.8, .9, .9, 'o', z=-1.6, d=.5, r=45) for x in (-2.6, 0, 2.6)]
    def tree(m, b, l): l((0, -5.2), (0, 0), 1.5, 'o'); l((0, -1.6), (-2.4, .8), .8, 'o'); l((0, -1), (2.4, 1), .8, 'o'); [b(x, y, w, h, 'l', z=-1.1 - .2 * (i % 3), d=1.3) for i, (x, y, w, h) in enumerate(((0, 1.2, 7.6, 2.6), (0, 3, 6, 2.4), (0, 4.6, 3.4, 1.6), (-2.6, 2, 3, 2.8), (2.6, 2.2, 3, 2.6)))]; [b(x, y, .7, .7, 'g', z=-2, d=.4, r=45) for x, y in ((-2.4, 1.4), (1.6, 3.4), (.4, 1.4), (3, 1.6), (-1, 3.6))]; l((0, -4.8), (-1.8, -5.4), .7, 'o'); l((0, -4.8), (1.8, -5.4), .7, 'o')
    def key(m, b, l): m.disc((0, 2.9, -1), 2.5, -.6, .6, 'g', 8, 'z', hollow=1.05); l((0, .6), (0, -5.2), 1.2); b(1.3, -4.4, 1.6, .9); b(1.1, -2.9, 1.3, .9); b(0, .3, 2, .8, 'o', d=1.4); b(0, 2.9, .9, .9, 'o', r=45)
    def swan(m, b, l):
        b(.8, -2.2, 6.4, 2.8, 'w'); b(.6, -3.4, 5, 1.2, 'w'); l((3, -1.6), (4.9, .4), 1.8, 'w', .5, n=3); m.path([(-x, y, -1.1) for x, y in ((-1.8, -2), (-3, -.4), (-2.6, 1.4), (-1.5, 2.8), (-1.8, 4.2))], 1.3, 'w', 1.1); b(-2.3, 4.4, 2, 1.5, 'w', z=-1.2, d=1.4); l((-3.1, 4.3), (-4.6, 3.9), .8, 'o', .4, n=2, z=-1.2); b(-2.5, 4.7, .4, .4, 'sky', z=-1.95, d=.2); [b(1.2 + i * .7, -1 - i * .4, 3.6 - i * .5, .9, 'w', z=-1.7 - .1 * i, d=.6, r=-22) for i in range(3)]; b(0, -4.6, 9, .5, 'g', z=-.8)
    return [x for n, f in dict(moon=moon, sun=sun, lion=lion, ship=ship, crown=crown, tree=tree, key=key, swan=swan).items() for x in sign(n, f)]

# ================================================================ forest plants in pairs that differ in one clear detail; they stand on the ground (y 0)
def leaf_(m, a, L_, w, mat, lift=.4, y=0.):
    with m.at((8, y, 8), (0, a, 0)): m.limb((0, .2, -.4), (0, L_ * lift, -L_ * .6), w, mat, w * 1.05, flat=.14); m.limb((0, L_ * lift, -L_ * .6), (0, L_ * lift * .9, -L_), w, mat, w * .3, n=2, flat=.14)
@thing
def flowers():
    """Moon petal: blue leaves, silver heart. Sun petal: green leaves, golden heart."""
    out = []
    for n, leafc, heart in (('moonpetal', Mat('26406A 3E68A0 6C9AD0 A0C8F0 D8ECFF', leaf(), .14), Mat('8890B8 C8CCE8 F0F2FF', crust(.2), .1, glow=7)), ('sunpetal', Mat('26501E 3E7A2C 5F9A3E 94C862 CCF09A', leaf(), .14), Mat('B87414 F2B82E FFE070', crust(.2), .1, glow=7))):
        m = Item(L + n, seed=4, mats=dict(l=leafc, h=heart, p=Mat('B0A4CC D8D0E8 F6F2FA FFFFFF', strands(.1, 1.2), .12))); m.path([(8, 0, 8), (8.3, 4.4, 8.2), (8, 8.6, 7.8)], .9, 'l', .7)
        for i in range(5): leaf_(m, 72 * i + 20, 6.4, 2.6, 'l', .5)
        with m.at((8, 9.2, 7.7), (-24 if n == 'sunpetal' else -10, 0, 0)):
            if n == 'moonpetal':                                                          # a closed cup like a lantern, its rim folded in over a silver light
                m.disc((0, 0, 0), 2.2, -.4, .6, 'p'); m.ball((0, 3, 0), 1.5, 'h', 8, 4)
                for i in range(6):
                    with m.at((0, 0, 0), (0, 60 * i, 0)): m.path([(0, 0, -1.6), (0, 2, -3.1), (0, 4.4, -3), (0, 6.2, -1.9)], 2.9, 'p', 2.2, flat=.22); m.limb((0, 6.1, -1.9), (0, 7.3, -2.5), 1.5, 'p', .5, n=2, flat=.3)
                    with m.at((0, 0, 0), (0, 60 * i + 30, 0)): m.limb((0, -.2, -1.2), (0, 2, -3.3), 1.5, 'l', .5, n=2, flat=.3)
            for i in range(7 if n == 'sunpetal' else 0):
                with m.at((0, 0, 0), (0, 360 / 7 * i, 0)): m.limb((0, 0, -.6), (0, 1.1, -3), 2.3, 'p', 2.7, flat=.2); m.limb((0, 1.1, -3), (0, 1, -5), 2.5, 'p', 1.1, n=2, flat=.2)
            if n == 'sunpetal': m.disc((0, 0, 0), 2.2, 0, 1.4, 'h'); m.disc((0, 0, 0), 1.5, 1.4, 2.3, 'h')
        out += m.pose((18, 150, 0), 5.6).save(A)
    return out
@thing
def ferns():
    """Silver fern: the tips roll up. Bell fern: small violet bells hang below."""
    out = []
    for n in ('silverfern', 'bellfern'):
        m = Item(L + n, seed=4, mats=dict(f=Mat('5A7A6C 88A898 B4CCC0 DCEEE4 FFFFFF', strands(.12), .12), bell=Mat('4A3490 6A4CBC 8A6AD0 B8A0F0 E4D8FF', gloss(.24), .14, glow=5)))
        for j, (a, h, b) in enumerate(((0, 13, 3), (72, 11, 4), (144, 12, 4), (216, 11, 4), (288, 12, 3.6))):
            with m.at((8, 0, 8), (0, a + 20, 0)):
                P = [(0, h * t, -b * t ** 1.8 - .6) for t in np.linspace(0, 1, 5)]; m.path(P, .7, 'f', .45)
                for i in range(6): t = .2 + i * .13; p = (0, h * t, -b * t ** 1.8 - .6); w = 3 * (1 - t * .55); [m.limb(p, (q * w, p[1] + w * .3, p[2] - .4), 1.15, 'f', .5, n=2, flat=.25) for q in (-1, 1)]
                e = P[-1]
                if n == 'silverfern': m.path([e] + [(0, e[1] + 1.1 * math.sin(k) + .4, e[2] - 1.2 + 1.2 * math.cos(k)) for k in np.linspace(.4, 5.2, 7)], .7, 'f', .5)
                else:
                    m.limb(e, (0, e[1] + .9, e[2] - .6), .6, 'f', .3, n=2)
                    for q, t in ((-1, .46), (1, .72)): y, z = h * t, -b * t ** 1.8 - .6; m.limb((q * 1.6, y + .4, z - .2), (q * 1.6, y - .8, z - .2), .3, 'f'); m.disc((q * 1.6, y - 2.4, z - .2), .7, .7, 1.8, 'bell', 6); m.disc((q * 1.6, y - 2.4, z - .2), 1.05, 0, .8, 'bell', 6); m.mid((q * 1.6, y - 2.6, z - .2), (.4, .5, .4), 'spark')
        out += m.pose((18, 150, 0), 5.6).save(A)
    return out
@thing
def roots():
    """Blood root: one round leaf. Honey root: three pointed leaves."""
    out = []
    for n in ('bloodroot', 'honeyroot'):
        m = Item(L + n, seed=4, mats=dict(r=Mat('5A1018 8E1E26 C03A3A E0685A F8A890', lambda c: strands(.1)(c) - .2 * (c.P[..., 1] % 1.8 < .35), .12), l=Mat('2E5420 4A7E32 7AA64A AAD070 DCF4A8', leaf(), .16)))
        m.lathe((8, 0, 8), [(.8, 0, 1.2), (1.7, 1.2, 2.6), (2.5, 2.6, 4.6), (2, 4.6, 5.6)], 'r')
        for i in range(5): a = i * 1.257; m.path([(8 + 1.4 * math.cos(a), 3, 8 + 1.4 * math.sin(a)), (8 + 3.4 * math.cos(a), 1.6, 8 + 3.4 * math.sin(a)), (8 + 4.8 * math.cos(a), .1, 8 + 4.8 * math.sin(a))], .9, 'r', .35)
        m.path([(8, 5, 8), (8.2, 7.4, 8), (8, 9.6, 7.8)], .9, 'stem', .8)
        if n == 'bloodroot':
            with m.at((8, 11.4, 7.6), (-34, 0, 0)):
                for i in range(4): m.mid((0, 0, 0), (9.4 - i * .02, .6 - .05 * i, 4), 'l', (0, 45 * i, 0))
                for i in range(6): a = i * 1.047; m.limb((0, .35, 0), (4.2 * math.cos(a), .35, 4.2 * math.sin(a)), .35, 'stem', flat=.6)
        else:
            for a in (0, 120, 240):
                with m.at((8, 9.4, 7.8), (0, a, 0)): m.limb((0, 0, 0), (0, 3, -2.4), 1.8, 'l', 3.4, n=2, flat=.16); m.limb((0, 3, -2.4), (0, 4.8, -6), 3.4, 'l', .5, n=5, flat=.16)
        out += m.pose((18, 150, 0), 5.6).save(A)
    return out

def main(only=()):
    done = []
    for n, f in ITEMS.items():
        if not only or n in only: done += f()
    print('items3d mastery:', len(done), 'models'); return done
if __name__ == '__main__': main(sys.argv[1:])
