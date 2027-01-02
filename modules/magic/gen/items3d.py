#!/usr/bin/env python3
"""The sculpted items of this module: python items3d.py [name ...]. art.py calls main() after it has written the item definitions. The kit is tools/itemkit.py, tools/itemview.py shows the result."""
import math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
from itemkit import *
A = HERE.parent.parent / 'assets/hogwarts_saga'
HOUSE = ['none', 'gryffindor', 'hufflepuff', 'ravenclaw', 'slytherin']; CLOTH = {'none': ('5A5662', 'C9C2B4'), 'gryffindor': ('A3262C', 'E0B04A'), 'hufflepuff': ('E0AE34', '2B2622'), 'ravenclaw': ('2B4F94', 'B98F56'), 'slytherin': ('1F6B45', 'C3CCD1')}
TAU = 2 * math.pi; ITEMS = {}
def thing(f): ITEMS[f.__name__] = f; return f
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

# ================================================================ the chocolate frog
def frog(m, leap=0., pitch=0.):
    """Looks north, sits on y 0 around x 0, z 0; about 12 wide. leap 0 sits, 1 is stretched out in the air."""
    with m.at((0, 0, 0), (-pitch, 0, 0), about=(0, 0, 0)):
        with m.at((0, 3.2, 1.4), (-16 * (1 - leap), 0, 0), about=(0, 3.2, 1.4)):
            m.mid((0, 3.3, 1.2), (7, 4.4, 6.4), 'choc'); m.mid((0, 3.2, 1.2), (8, 3, 5.2), 'choc'); m.mid((0, 5.3, 1), (5.2, 1.2, 5), 'choc'); m.mid((0, 3, 4.6), (4.8, 3, 1.6), 'choc'); m.mid((0, 1.7, -.4), (5.6, 2, 5), 'milk')
            for x in (-1.5, 1.5): m.mid((x, 5.9, 1.2), (.7, .5, 4.2), 'shine')
        with m.at((0, 5.2, -3.4), (4 * (1 - leap), 0, 0)):
            m.mid((0, .5, .2), (7.8, 2.6, 4.4), 'choc'); m.mid((0, .3, -2.4), (6, 2.2, 1.6), 'choc'); m.mid((0, .2, -3.4), (3.8, 1.7, .9), 'choc'); m.mid((0, -1.15, -.1), (7.2, .5, 4.4), 'line'); m.mid((0, -1.15, -2.7), (5.4, .5, 1.5), 'line'); m.mid((0, -1.9, -.3), (6.8, 1.1, 5), 'milk'); m.mid((0, 2, .6), (4.4, .6, 3), 'choc')
            for q in (-1, 1):
                m.mid((q * 2.6, 2.3, -.4), (2.5, 2.2, 2.6), 'choc'); m.mid((q * 2.6, 3.5, -.3), (1.8, .5, 1.9), 'shine'); m.mid((q * 2.9, 2.4, -1.75), (1.5, 1.4, .3), 'eye'); m.mid((q * 3.95, 2.4, -.7), (.3, 1.4, 1.3), 'eye'); m.mid((q * 2.6, 2.85, -1.95), (.5, .5, .2), 'cream'); m.mid((q * .7, .8, -3.95), (.35, .35, .2), 'line')
        P = lambda a, b: lerp(a, b, leap)
        for q in (-1, 1):
            X = lambda p: (p[0] * q, p[1], p[2]); hip, knee = X(P((3, 3, 3.8), (2.8, 3.2, 3.6))), X(P((6.1, 4.4, -.2), (4.4, 2.6, 7.6))); heel, toe = X(P((5, .9, 4), (3.6, 1.6, 11.6))), X(P((6.5, .5, -.9), (3.8, .2, 14.6)))
            m.limb(hip, knee, 3, 'choc', 2.5, over=.6, n=2); m.limb(knee, heel, 1.9, 'choc', 1.4, over=.5, n=2); m.limb(heel, toe, 1.2, 'choc', 1.1, over=.3); d = np.array(toe) - np.array(heel); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s)
            for k in (-1, 0, 1): e = np.array(toe) + d * (1.5 - .3 * abs(k)) + s * k * 1.3; m.limb(np.array(toe) - d * .5, e, .75, 'choc', over=.2); m.mid(e, (.95, .8, .95), 'choc')
            sh, el, ha = X(P((3, 3.6, -2.2), (3, 3.6, -2.4))), X(P((4.5, 2.4, -2.4), (4, 2.6, -5.2))), X(P((3.8, .6, -4), (3.6, 2.6, -8)))
            m.limb(sh, el, 1.7, 'choc', over=.4); m.limb(el, ha, 1.35, 'choc', over=.3)
            for k in (-1, 0, 1): m.limb(ha, (ha[0] + q * .3 + k * .95, ha[1] - .15, ha[2] - 1.5 + .35 * abs(k)), .65, 'choc', over=.15)
FROG = dict(milk=Mat('2E140A 4A2412 6A3A1E 8A5330 AC7648 D8A878', gloss(.2)), line=Mat('1A0905 26100A 34180E', flatpaint(), 0), shine=Mat('5A2E16 7E4826 A86C40 D09A66 F0C898', gloss(.3)), eye=Mat('0C0504 1A0B07 2A130C 6A4028', flatpaint(-.1), .1),
    card=Mat('1E1648 2C2266 3E3288 5648A8 7A6CCC B0A4EC', cloth(.05, 3), .14), inner=Mat('8A6A9A B498C0 D4BEDC EADCEE F8F0FA', paper(), .1))
def star(m, c, r, mat, h=.3):
    for i in range(5): a = math.radians(90 + 72 * i); m.limb((c[0], c[1], c[2]), (c[0] + r * math.cos(a), c[1], c[2] - r * math.sin(a)), r * .5, mat, r * .12, n=3, roll=90, flat=h / (r * .5))
def pentagon(m, r, y0, y1, mat, **k):
    side = 2 * r * math.tan(math.pi / 5)
    for i in range(5): m.box((-side / 2, y0 + .006 * i, -r), (side / 2, y1 - .006 * i, 0), mat, (0, 72 * i, 0), (0, 0, 0), **k)
def wall(m, r, w, y0, y1, mat, **k):
    side = 2 * r * math.tan(math.pi / 5)
    for i in range(5): m.box((-side / 2, y0, -r), (side / 2, y1, -r + w), mat, (0, 72 * i, 0), (0, 0, 0), **k)
def frog_box(name, leap=0., pitch=0., lift=0.):
    m = Item(name, mats=FROG, seed=9)
    with m.at((8, 1, 8), (0, 36, 0)):
        pentagon(m, 6.6, 0, .8, 'card'); wall(m, 6.6, .7, .5, 2.6, 'card'); wall(m, 6.8, .5, 2.3, 2.9, 'gold'); wall(m, 6.75, .5, 0, .6, 'gold'); pentagon(m, 5.9, .8, 1.1, 'inner')
        for i in range(5):
            with m.at((0, 0, 0), (0, 72 * i, 0)): m.mid((0, 1.5, -6.65), (1.5, 1.5, .3), 'gold', (0, 0, 45)); m.mid((0, 1.5, -6.75), (.8, .8, .3), 'card', (0, 0, 45))
    with m.at((8, 3, 13.2), (-54, 0, 0)):                                             # the lid leans at the back
        with m.at((0, 0, 6.8), (0, 180, 0)): pentagon(m, 6.9, -.35, .35, 'card'); wall(m, 7.1, .6, -.5, .5, 'gold'); star(m, (0, -.45, 0), 4.6, 'gold'); pentagon(m, 6, .35, .5, 'inner'); star(m, (0, .55, 0), 3.6, 'gold')
    with m.at((8, 2.6 + lift, 7), (0, 0, 0), 1.0): frog(m, leap, pitch)
    return m.pose((24, 155, 0), 6.4, fill=15.8, tilt=-14).save(A)
def frog_model(name, leap, pitch, lift, size=5.2):
    m = Item(name, mats=FROG, seed=11)
    with m.at((8, 3 + lift, 8), (0, 0, 0), .8): frog(m, leap, pitch)
    m.mats['none'] = Mat('000000', flatpaint(), 0, 0, 0); b = m.box((7.9, 2.9, 7.9), (8.1, 3, 8.1), 'none', faces='d'); m.ghost.append((len(m.boxes) - 1, 'down'))   # an unseen dot on the floor: the game sets things down on their lowest point
    m.pose((22, 150, 0), size, tilt=-20); k = 1.15 * size / 12; m.show['ground'] = {'rotation': [0, 0, 0], 'translation': [0, round(5 * k - 5, 3), 0], 'scale': [round(k, 3)] * 3}; return m.save(A)
HOP = [(0, 0, 0), (.25, 14, .6), (1, 34, 5), (.9, 14, 9.6), (.7, -8, 9.4), (.35, -20, 4.6)]
@thing
def chocolate_frog():
    """The open box. Set down on the ground the frog jumps in it: chocolate_frog_hop_1 to 3 are those moments, with the size and place of the box unchanged."""
    rest = frog_box('chocolate_frog'); ground = json.loads((A / 'models/item/chocolate_frog.json').read_text())['display']['ground']; out = list(rest)
    for i, (leap, pitch, lift) in enumerate(((.15, 10, 1.2), (.5, 16, 4.6), (.35, -6, 5.6)), 1):
        out += frog_box(f'chocolate_frog_hop_{i}', leap, pitch, lift); p = A / f'models/item/chocolate_frog_hop_{i}.json'; d = json.loads(p.read_text()); d['display'] = {'ground': ground}; p.write_text(json.dumps(d, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
    return out
@thing
def frog_leap(): return frog_model('frog_leap', 0, 0, 0)
@thing
def frog_hop(): return [n for i, (l, p, y) in enumerate(HOP[1:]) for n in frog_model(f'frog_hop_{i + 1}', l, p, y)]

# ================================================================ bottles and glasses
def bottle(name, prof, inside, liq, cork=None, more=None, n=8, **pose):
    """prof: the glass from below; inside: what is in it."""
    m = Item(name, mats={'liq': liq}); c = (8, 1, 8)
    m.lathe(c, inside, 'liq', n); m.lathe(c, prof, 'glass', n)
    if cork: r, y = cork; m.disc(c, r, y - .5, y + 1.6, 'cork', n); m.disc(c, r + .35, y + 1.2, y + 2, 'cork', n)
    m.mats['cork'] = Mat('A87848', crust(.24))
    if more: more(m)
    return m.pose(**{'gui': (18, 148, 0), 'size': 5.4, **pose}).save(A)
def label(m, y, z, w, h, seed, ink='4A3444', tilt=0): m.mid((8, y, z), (w, h, .3), 'paper', (0, 0, tilt), art={'n': lines(int(w * 4), int(h * 4), None, seed, ink, k=.75)}, px=4)
@thing
def felix_felicis():
    def more(m):
        m.disc((8, 1, 8), 2, 9.2, 9.8, 'gold', hollow=.6); m.disc((8, 1, 8), 1.1, 12.2, 13, 'gold'); m.ball((8, 15, 8), 1.2, 'gold', layers=3)
        for i in range(6): a = TAU * i / 6; m.limb((8 + 3.2 * math.cos(a), 1.2, 8 + 3.2 * math.sin(a)), (8 + 4.6 * math.cos(a), 3.4, 8 + 4.6 * math.sin(a)), .5, 'gold'); m.limb((8 + 4.6 * math.cos(a), 3.4, 8 + 4.6 * math.sin(a)), (8 + 4.4 * math.cos(a + .3), 5.4, 8 + 4.4 * math.sin(a + .3)), .45, 'gold')
        m.disc((8, 0, 8), 3.4, .5, 1.3, 'gold')
        for x, y, z in ((6.6, 4.4, 6.4), (9, 6, 6.2), (8, 3.4, 6)): m.mid((x, y + 1, z - 1.6), (.5, .5, .5), 'spark', (45, 0, 45), glow=12)
    return bottle('felix_felicis', [(3.2, .3, 1.2), (4.4, 1.2, 2.4), (5, 2.4, 5.6), (4.4, 5.6, 7), (3, 7, 8.2), (1.7, 8.2, 12)], [(2.8, .7, 1.4), (4, 1.4, 2.6), (4.5, 2.6, 5.4), (4, 5.4, 6.4)], Mat('B4700C DC9A1E F6C440 FFE27A FFF6C8', liquid(.2), .1, 0, glow=7), None, more)
@thing
def polyjuice_potion():
    def more(m):
        label(m, 4.6, 2.85, 5, 3.4, 3, '3A4418', 4); m.path([(6.2, 11, 6.4), (8, 10.7, 5.7), (9.8, 11, 6.4), (10.3, 11, 8), (9.6, 11, 9.7), (6.4, 11, 9.6), (5.7, 11, 8), (6.2, 11, 6.4)], .5, 'twine'); m.path([(8, 10.7, 5.7), (7.2, 9.2, 5), (7, 8, 4.4)], .4, 'twine')
        for x, y, z, r in ((6, 8.1, 7, 1.1), (9.4, 8.2, 8.6, 1.3), (8, 8.1, 6, .8)): m.ball((x, y - .1, z), r, 'liq', 6, 3)
    m = {'twine': Mat('97762F', strands())}; MATS.update(m)
    return bottle('polyjuice_potion', [(4.6, .2, 1), (5.2, 1, 6.6), (4.6, 6.6, 7.8), (3, 7.8, 8.8), (2, 8.8, 11.4), (2.5, 11, 11.8)], [(4.7, .8, 6.4)], Mat('2E3414 4A5220 6A7430 8C9640 B0B860', crust(.4), .1, 0), (1.6, 11.8), more)
@thing
def amortentia():
    def more(m):
        m.disc((8, 1, 8), 2, 7.6, 8.2, 'gold', hollow=.6); m.disc((8, 1, 8), .9, 11.6, 12.4, 'rim'); m.mid((7.35, 13.9, 8), (1.5, 1.7, .9), 'heart', (0, 0, 40)); m.mid((8.65, 13.9, 8), (1.5, 1.7, .9), 'heart', (0, 0, -40)); m.mid((8, 13.3, 8), (1.5, 1.5, .95), 'heart', (0, 0, 45))
        for s, x in ((1, 5.2), (-1, 10.8)): m.path([(8 + (x - 8) * r, 9 + t * 1.15, 8 + s * .9 * math.sin(t)) for t, r in ((0, .7), (1, 1.05), (2, .85), (3, 1.15), (4, .95), (4.8, 1.2))], .75, 'steam', .3)
    MATS.update(heart=Mat('8A1A40 B82C58 E04A78 F47EA0 FFC4D4', gloss()), steam=Mat('F0B8CC F8D4E0 FFECF2', flatpaint(), 0, 0, 150))
    return bottle('amortentia', [(2.4, .2, .9), (3.8, .9, 2), (4.7, 2, 4.8), (4, 4.8, 6), (2.6, 6, 7), (1.5, 7, 11.4), (2, 11, 11.6)], [(3.4, 1, 2.1), (4.2, 2.1, 4.6), (3.6, 4.6, 5.4)], Mat('B84478 DC6C9C F296BC FFC2D8 FFF0F6', liquid(.3), .1, 0, glow=5), None, more)
@thing
def veritaserum():
    def more(m):
        m.disc((8, 1, 8), 2.3, 9, 9.7, 'silver', hollow=.6); m.disc((8, 0, 8), 3, .4, 1.2, 'silver'); m.disc((8, 1, 8), 1.2, 11.4, 12.2, 'silver'); m.mid((8, 14.2, 8), (1.7, 1.7, 1.7), 'rim', (45, 0, 35)); m.mid((8, 15.7, 8), (.5, 1, .5), 'silver')
        for i in range(4): a = TAU * i / 4 + TAU / 8; m.limb((8 + 2.9 * math.cos(a), 1, 8 + 2.9 * math.sin(a)), (8 + 2.5 * math.cos(a), 10.2, 8 + 2.5 * math.sin(a)), .45, 'silver')
    return bottle('veritaserum', [(2.8, .2, 1), (3.2, 1, 7.4), (2.8, 7.4, 8.4), (1.7, 8.4, 11.4)], [(2.75, .7, 6.4)], Mat('8CB4CC B2D4E4 D4EAF4 F0FAFF FFFFFF', liquid(.14), .1, 0, glow=4), None, more)
@thing
def draught_of_peace():
    def more(m):
        m.disc((8, 1, 8), 1.7, 9.6, 10.3, 'silver', hollow=.5); m.path([(5.4, 9.2, 5.7), (8, 8.7, 4.9), (10.6, 9.2, 5.7)], .4, 'silver'); m.disc((8, 8.2, 4.6), 1.1, -.2, .2, 'silver', 8, 'z'); m.mid((8.35, 8.2, 4.35), (.9, 1.2, .2), 'liq'); m.disc((8, 0, 8), 4.4, .6, 1.3, 'silver', 6)
    return bottle('draught_of_peace', [(4.2, .2, 1), (5, 1, 4.8), (4.2, 4.8, 6.4), (3, 6.4, 7.6), (1.5, 7.6, 11)], [(3.8, .8, 1.2), (4.55, 1.2, 4.6), (3.8, 4.6, 5.6)], Mat('3E5CA8 5C80CC 88A8EC B4CCFC E6F0FF', liquid(.26), .1, 0, glow=6), (1.3, 11), more, n=6)
@thing
def butterbeer():
    m = Item('butterbeer', mats=dict(beer=Mat('7A3E08 A85E12 CE8420 E8A83C F8CE74', liquid(.22), .1, 0, glow=3))); c = (7.2, 1, 8)
    m.disc(c, 4.7, 0, 1.3, 'rim'); m.disc(c, 4.1, 1.1, 10, 'beer'); m.disc(c, 4.75, 1.3, 10.8, 'glass'); m.disc(c, 5, 10.2, 11.2, 'rim', hollow=.6); m.disc(c, 4.95, 3, 3.6, 'rim', hollow=.4)
    for i in range(8): a = TAU * (i + .5) / 8; m.limb((c[0] + 4.85 * math.cos(a), 2, 8 + 4.85 * math.sin(a)), (c[0] + 4.85 * math.cos(a), 11.2, 8 + 4.85 * math.sin(a)), .5, 'rim')
    m.disc(c, 4.3, 10, 12.2, 'foam'); m.disc(c, 3.4, 12.2, 13.4, 'foam')
    for x, y, z, r in ((-2.6, 12.4, -2.2, 1.7), (2, 12.6, -2.8, 1.8), (3.2, 12.2, 1.4, 1.6), (-3, 12.3, 1.8, 1.7), (.2, 13.8, .2, 2), (-.6, 12.4, -3.6, 1.4)): m.ball((c[0] + x, y, 8 + z), r, 'foam', 6, 3)
    m.mid((c[0] - 1.9, 10.4, 3.1), (1.7, 3, .9), 'foam'); m.mid((c[0] - 1.9, 8.8, 3), (1, 1.2, .8), 'foam'); m.mid((c[0] + 2.2, 11, 3.4), (1.5, 2, .9), 'foam')
    m.path([(c[0] + 4.4, 10, 8), (14, 10, 8), (15.2, 8.6, 8), (15.2, 5.4, 8), (14, 4, 8), (c[0] + 4.4, 4, 8)], 1.3, 'rim')
    return m.pose((20, 158, 0), 5.8).save(A)
@thing
def pumpkin_juice():
    m = Item('pumpkin_juice', mats=dict(juice=Mat('A84A0C D06A16 EE8C2A FBB050 FFD890', liquid(.24), .1, 0), pump=Mat('9A430C C86414 E8842A F8A850 FFD08A', gloss(.2)), pulp=Mat('F0A040 FBC868 FFE4A0', flatpaint(), .1))); c = (8, .4, 8)
    m.lathe(c, [(3.6, 0, .7), (2.9, .6, 1.3), (1.5, 1.2, 2), (1.1, 1.9, 3), (1.7, 2.9, 3.7), (1.2, 3.6, 4.3), (2.6, 4.2, 5), (3.7, 4.9, 6), (4.3, 5.9, 10.6), (4.5, 10.4, 11.4)], 'brass'); m.disc(c, 4.6, 11.2, 11.9, 'gold', 8, hollow=.7); m.disc(c, 3.9, 10.9, 11.5, 'juice'); m.disc(c, 4.42, 6.3, 6.8, 'gold'); m.disc(c, 4.42, 9.6, 10, 'gold')
    for i in range(8): a = i * TAU / 8 + .39; m.mid((8 + 4.35 * math.cos(a), 8.6, 8 + 4.35 * math.sin(a)), (1.2, 1.2, .5), 'copper', (0, 90 - math.degrees(a), 0)); m.mid((8 + 4.5 * math.cos(a), 8.6, 8 + 4.5 * math.sin(a)), (.7, .7, .4), 'gold', (0, 90 - math.degrees(a), 45))
    with m.at((11.3, 12.6, 6.6), (6, 34, -14)):                                         # a slice of pumpkin on the rim
        for i in range(6): a = math.pi * (i + .5) / 6; m.limb((0, 0, 0), (2.6 * math.cos(a), 2.6 * math.sin(a), 0), 1.35, 'pulp', flat=.5); m.mid((2.7 * math.cos(a), 2.7 * math.sin(a), 0), (1.5, .8, 1), 'pump', (0, 0, math.degrees(a) - 90))
        for x in (-1, .1, 1.1): m.mid((x, 1.1, -.4), (.3, .6, .2), 'cream')
    for x, z in ((6.4, 9.4), (8.6, 9.8), (7, 6.8)): m.mid((x, 11.9, z), (1.2, .4, 1.2), 'foam', (0, x * 20, 0))
    return m.pose((20, 152, 0), 5.8).save(A)
@thing
def remembrall():
    m = Item('remembrall', mats=dict(smoke=Mat('B8C4D8 D0DAE8 E8EEF6 FFFFFF', crust(.2), 0, 0)))
    for x, y, z, r in ((6.4, 6.6, 7.2, 2.3), (9.2, 8.2, 8.8, 2.6), (7.2, 10, 7.4, 2), (9.6, 6, 6.8, 1.8), (6.6, 8.4, 10, 2), (9.2, 10.6, 9.4, 1.5), (7.8, 4.6, 9, 1.6)): m.ball((x, y, z), r, 'smoke', 6, 3)
    m.ball((8, 8, 8), 5.6, 'glass', 8, 7); m.disc((8, 8, 8), 5.95, -.7, .7, 'gold', 16, hollow=.7); m.disc((8, 8, 8), 6.05, -.25, .25, 'brass', 16, hollow=.6)
    m.disc((8, 8, 2.1), 1.3, -.3, .3, 'gold', 8, 'z'); m.disc((8, 8, 1.8), .7, -.3, .3, 'wax', 8, 'z')
    return m.pose((20, 155, 0), 4.6).save(A, {'': {}, '_red': {'smoke': Mat('7A1010 A81C18 D83428 F86A4C FFB090', crust(.3), 0, 0, glow=9), 'glass': MATS['glass'].but('D88080 E8A8A0 F8D0C8 FFF0EC FFFFFF')}})

# ================================================================ letters, map, card
def tri(m, y0, half, high, z, t, mat, rows=8, up=False, **k):
    for i in range(rows): h = high / rows; w = half * (1 - (i + .35) / rows); y = y0 + i * h if up else y0 - (i + 1) * h; m.box((8 - w, y, z), (8 + w, y + h + .02, z + t), mat, **k)
@thing
def enchanted_letter():
    m = Item('enchanted_letter', px=3, mats=dict(blue=Mat('2F4488', cloth())))
    m.box((1, 3.4, 7.6), (15, 12.4, 8.5), 'paper', art={'s': lines(42, 27, (12, 15, 18), 5)}); m.box((2, 8.4, 7.9), (14, 14, 8.2), 'cream', (4, 0, 3), art={'n': lines(36, 17, (2, 4, 6), 9), 's': lines(36, 17, None, 8)})
    tri(m, 3.5, 6.8, 5.4, 7.2, .4, 'old', 9, True)
    with m.at((8, 12.3, 7.5), (13, 0, 0), about=(8, 12.3, 7.5)): tri(m, 12.4, 6.9, 6.4, 7.05, .45, 'cream', 9)
    m.box((7.4, 3.2, 6.8), (8.6, 6.2, 7.1), 'blue'); m.box((7.4, 3.2, 8.5), (8.6, 12.5, 8.75), 'blue'); seal(m, (8, 6.6, 5.9), 1.9, mat='bluewax'); m.mats['bluewax'] = Mat('16245A 24387E 3A54A8 6484D4 A8C0F4', gloss())
    m.mats['q0'] = Mat('3A5A9A 5E82C0 8CB0E0 BCD4F4 F0F8FF', strands(.2, .7), .12); m.mats['q1'] = m.mats['q0'].but('4A6CB0 7094D0 A0C0EC D0E4FA FFFFFF'); feather(m, [(9.4, 6, 9.4), (10.4, 10, 9.3), (12, 14, 9.4), (14.4, 17.4, 10)], 2.3, ['q0', 'q1'], 4)      # the quill that wrote it, stuck behind
    return m.pose((14, 160, 0), 6.2, held='carry').save(A)
@thing
def howler():
    m = Item('howler', px=3, mats=dict(env=Mat('4E0C0C 7E1614 AE2420 D23C30 EC6A50 FFB090', paper(.12), .14), hot=Mat('E0661A F8963A FFC860 FFF0B0', flatpaint(.1), 0, 0, glow=13), mouth=Mat('1C0406 34080A 4C0E10', flatpaint(), 0), puff=Mat('6A5A5A 8E7C78 B4A49C D8CCC4', grain(), .1, 0)))
    m.box((1, 2.6, 7.4), (15, 7, 8.6), 'env'); m.box((1.4, 6.6, 8.2), (14.6, 12, 8.8), 'env', (-14, 0, 0), (8, 6.8, 8.5)); m.box((2, 6.4, 7.9), (14, 9.8, 8.3), 'mouth')
    with m.at((8, 7, 7.6), (0, 0, 0)):                                                 # the lower lip, a jaw of paper, and the flap as upper lip
        m.box((-6, -1.2, -1.3), (6, .1, .2), 'env', (12, 0, 0)); m.box((-4.6, -1.5, -2), (4.6, -.4, -1), 'env', (12, 0, 0))
        for i in range(6): x = -4.4 + i * 1.76; m.limb((x, -.2, -1.1), (x + .1, 1.5, -1.1), .9, 'cream', .3, n=2)
    with m.at((8, 12, 8.4), (-34, 0, 0), about=(8, 12, 8.4)):
        tri(m, 12.2, 6.9, 4.4, 7.6, .5, 'env', 7)
        for i in range(5): x = 4.6 + i * 1.7; m.limb((x, 9.6 - (2 - abs(i - 2)) * .7, 7.7), (x, 7.9 - (2 - abs(i - 2)) * .8, 7.6), .85, 'cream', .3, n=2)
    seal(m, (8, 4.6, 7.35), 1.6, mat='gold'); m.box((4.6, 9.9, 7.9), (6.4, 11.3, 8.25), 'hot', (0, 0, -18)); m.box((9.6, 9.9, 7.9), (11.4, 11.3, 8.25), 'hot', (0, 0, 18))
    for x, y, z, r in ((2.6, 13, 8.6, 1.1), (1.8, 14.6, 8.4, 1.4), (13.6, 13, 8.6, 1.2), (14.4, 14.8, 8.8, 1.4)): m.ball((x, y, z), r, 'puff', 6, 3)
    m.mid((8, 8, 7.7), (3, .7, 3), 'wax', (14, 0, 0)); m.mid((8, 7.6, 5.9), (2.4, .7, 1.4), 'wax', (34, 0, 0))
    return m.pose((14, 156, 0), 6.2).save(A)
def plan(w, h, seed):
    """A page of the map: rooms, corridors, stairs, and pairs of footprints."""
    im = np.zeros((h, w, 4), np.uint8); R = np.random.default_rng(seed); ink = (*rgb('5A3A2A'), 235); soft = (*rgb('8A6444'), 170)
    def rect(x0, y0, x1, y1, c): x0, x1 = max(1, x0), min(w - 2, x1); y0, y1 = max(1, y0), min(h - 2, y1); im[y0, x0:x1 + 1] = c; im[y1, x0:x1 + 1] = c; im[y0:y1 + 1, x0] = c; im[y0:y1 + 1, x1] = c
    y = 2
    while y < h - 6:
        q = int(R.integers(5, 9)); x = 1
        while x < w - 4: k = int(R.integers(4, 8)); rect(x, y, x + k, y + q - 2, ink if R.random() < .75 else soft); im[min(h - 2, y + q - 2), min(w - 2, x + k // 2)] = 0; x += k + (0 if R.random() < .6 else 2)
        y += q
    for _ in range(max(2, w * h // 220)):
        x, y = int(R.integers(2, w - 4)), int(R.integers(3, h - 6)); red = (*rgb('9A2420'), 255)
        for i in range(2): im[min(h - 2, y + i * 3), min(w - 2, x + i)] = red; im[min(h - 2, y + 1 + i * 3), min(w - 2, x + 2 + i)] = red
    return Image.fromarray(im, 'RGBA')
def crest():
    return picture('''....................
.kkkkkkkkkkkkkkkkkk.
.k................k.
.k..kk.k.k.kk.k.k.k.
.k................k.
.k.......kk.......k.
.k......krrk......k.
.k.....krggrk.....k.
.k.....krggrk.....k.
.k....kbbkkyyk....k.
.k....kbbkkyyk....k.
.k.....kbkkyk.....k.
.k......kkkk......k.
.k.......kk.......k.
.k................k.
.k..kkk.kk.kkkk.k.k.
.k...kk.kkk.kk....k.
.k................k.
.kkkkkkkkkkkkkkkkkk.
....................''', dict(k='5A3A2A', r='9A2A24', g='C08A2A', b='2A4A7A', y='2F6A44'))
@thing
def marauders_map():
    m = Item('marauders_map', px=4, mats=dict(old=Mat('9A7C4C C0A068 DCC292 ECD8AE F8EACA', paper(.07), .08))); y0, y1, w, a = 1.4, 14.2, 3.5, 33; x, z = 1.2, 8.
    for i in range(5):                                                                 # a sheet in five folds, standing like a screen
        s = 1 if i % 2 == 0 else -1; c, q = w * math.cos(math.radians(a)), w * math.sin(math.radians(a)) * s; mid = (x + c / 2, 0, z + q / 2)
        with m.at(mid, (0, -a * s, 0)): m.box((-w / 2 - .08, y0, -.17), (w / 2 + .08, y1, .17), 'old', art={'n': plan(14, 51, 3 + i), 's': plan(14, 51, 23 + i)}); m.box((-w / 2, y0 + (.6 if i % 2 else 0), -.3), (w / 2, y0 + 4.2, -.18), 'old', (7, 0, 0), (0, y0 + 4.2, -.2), art={'n': plan(14, 15, 43 + i)})
        x, z = x + c, z + q
    with m.at((3.4, 8.2, 5.4), (-6, -24, 5)): m.box((-3, -3.6, -.2), (3, 3.6, .1), 'paper', art={'n': crest().resize((24, 29), 0)}); m.box((-2.7, -3.3, .1), (3, 3.5, .5), 'old')      # its cover flap
    return m.pose((20, 164, 0), 6.6, frame=(0, 0, 0), first_k=1.08).save(A)
# ================================================================ jokes and tools
@thing
def every_flavour_beans():
    m = Item('every_flavour_beans', mats=dict(card=Mat('B8A070 E0CDA0 F4E8C8 FFFAEA', grain(.05), .1)))
    stripe = lambda c: np.where(((np.floor(c.u / (c.w / 5)) % 2) == 0)[..., None], np.where((c.v01 > .62)[..., None], rgb('E8685A'), np.where((c.v01 < .4)[..., None], rgb('9A1E22'), rgb('C8322E'))), c.col)
    x0, x1, z0, z1 = 3, 13, 5, 11; m.box((x0, 0, z0), (x1, .6, z1), 'card')
    m.box((x0, 0, z0), (x1, 9.4, z0 + .5), 'card', art={'n': stripe}); m.box((x0, 0, z1 - .5), (x1, 12.4, z1), 'card', art={'n': stripe, 's': stripe}); m.box((x0, 0, z0 + .5), (x0 + .5, 9.4, z1 - .5), 'card', art={'w': stripe}); m.box((x1 - .5, 0, z0 + .5), (x1, 9.4, z1 - .5), 'card', art={'e': stripe})
    m.box((x0, 12.4, z1 - .5), (x1, 15.6, z1), 'card', (-24, 0, 0), (8, 12.4, z1), art={'n': stripe, 's': stripe}); m.box((x0 - .3, 8.6, z0 - .3), (x1 + .3, 9.5, z0 + .2), 'gold'); m.box((x0 - .3, 0, z0 - .3), (x1 + .3, .8, z0 + .2), 'gold')
    m.disc((8, 4.7, z0 - .1), 3, -.25, .25, 'gold', 8, 'z'); m.disc((8, 4.7, z0 - .3), 2.4, -.2, .2, 'night', 8, 'z'); star(m2(m, (8, 4.7, z0 - .5)), (0, 0, 0), 2, 'gold')
    m.box((x0 + .5, 5, z0 + .5), (x1 - .5, 8, z1 - .5), 'black'); R = np.random.default_rng(4)
    for i, h in enumerate('D8432A 4FA96A E8B23A 4A68B4 B070F0 F08BB4 7A4A2A F4F0E6 5CC8D0 C8E04A'.split()): m.mats[f'b{i}'] = Mat(h, gloss(.36), .12)
    k = 0
    for y in (8.4, 9.6):
        for x in np.arange(4.4, 12, 1.75):
            for z in (6.4, 8, 9.6):
                if y > 9 and (x < 5 or x > 11.4): continue
                bean(m, (x + R.uniform(-.3, .3), y + R.uniform(-.2, .3), z + R.uniform(-.2, .2)), f'b{k % 10}', (R.uniform(-30, 30), R.uniform(0, 180), R.uniform(-30, 30))); k += 3
    for i, (x, z, a) in enumerate(((2.2, 2.6, 30), (5.4, 1.8, 100), (12, 2.4, -40), (14.6, 5, 60))): bean(m, (x, .65, z), f'b{(i * 3 + 1) % 10}', (0, a, 0))
    return m.pose((26, 150, 0), 5.8).save(A)
def m2(m, c):
    """The same item with its plane turned upright: for stars on walls."""
    class T:
        def limb(s, a, b, w, mat, w2=None, **k):
            f = lambda p: (c[0] + p[0], c[1] - p[2], c[2] + p[1]); fl = k.pop('flat', 1); k.pop('roll', 0); m.limb(f(a), f(b), w, mat, w2, flat=fl, **k)
    return T()
def bean(m, c, mat, rot):
    with m.at(c, rot): m.mid((0, 0, 0), (2.1, 1.05, 1.1), mat); m.mid((0, .05, 0), (1.5, 1.3, 1.25), mat); m.mid((-1, -.1, .1), (.5, .8, .8), mat); m.mid((1, -.1, .1), (.5, .8, .8), mat)
@thing
def deluminator():
    m = Item('deluminator', px=3)
    with m.at((7.4, 0, 8), (0, 0, 6)):
        m.disc((0, 0, 0), 2.7, 0, .7, 'gold'); m.disc((0, 0, 0), 2.5, .7, 8, 'silver'); m.disc((0, 0, 0), 2.7, 7.6, 8.4, 'gold'); m.disc((0, 0, 0), 2.62, 3.6, 4.1, 'brass'); m.disc((0, 0, 0), 1.3, 8.4, 9.6, 'iron'); m.disc((0, 0, 0), .8, 9.6, 10.3, 'spark', glow=15)
        for i in range(8): a = TAU * (i + .5) / 8; m.limb((2.6 * math.cos(a), .7, 2.6 * math.sin(a)), (2.6 * math.cos(a), 7.7, 2.6 * math.sin(a)), .4, 'gold')
        m.mid((0, 5.9, -2.6), (1.8, 1.8, .5), 'night', (0, 0, 45)); m.mid((0, 5.9, -2.8), (.7, .7, .5), 'spark', (0, 0, 45), glow=12)
        with m.at((2.5, 8.6, 0), (0, 0, -68)):
            m.disc((-2.6, .1, 0), 2.6, 0, 3, 'silver', hollow=.6); m.disc((-2.6, .1, 0), 2.6, 3, 3.6, 'silver'); m.disc((-2.6, .1, 0), 1.2, 3.6, 4.3, 'gold'); m.disc((-2.6, .1, 0), 2.75, -.1, .5, 'gold', hollow=.5)
    m.mats['orb'] = Mat('FFC860 FFE08A FFF2C0 FFFFFF', flatpaint(.15), 0, 0, glow=15); m.mats['halo'] = Mat('FFD880 FFE9A8', flatpaint(), 0, 0, 90, glow=15)
    for x, y, z, r in ((4.2, 13.4, 7, 1.5), (8.4, 14.4, 8.6, 1.15), (2.4, 10.4, 9, .9)): m.ball((x, y, z), r * .72, 'orb', 6, 3); m.ball((x, y, z), r * 1.15, 'halo', 8, 3)
    return m.pose((16, 158, 0), 4.6).save(A)
@thing
def extendable_ears():
    skin = Mat('8A4E34 B87654 DCA07C F2C4A0 FFE2C8', gloss(.14), .14); m = Item('extendable_ears', mats=dict(skin=skin, inner=Mat('7A3E2C A06048 C08466', grain()), cord=Mat('D8A07A', strands(.2)))); 
    def ear(c, k, rot):
        with m.at(c, rot, k):
            pts = [(1.6, -3.4, 0), (2.4, -1.2, 0), (3, 1.6, 0), (2.2, 3.9, 0), (0, 4.7, 0), (-2, 3.6, 0), (-2.7, 1.2, 0), (-2, -1, 0), (-1.4, -2.8, 0), (-.2, -4.2, 0)]; m.path(pts, 1.35, 'skin'); m.mid((.1, .9, .5), (4.4, 6.4, .8), 'inner'); m.mid((.2, -2.4, .4), (2.8, 3, .8), 'inner')
            m.path([(1.7, 1.8, -.2), (.4, 2.9, -.3), (-.9, 1.8, -.3), (-.6, .4, -.3), (.6, -.4, -.2)], .8, 'skin'); m.mid((-.1, -4, -.1), (2.3, 1.8, 1.5), 'skin'); m.mid((1.7, -1.4, -.4), (1.1, 1.5, .8), 'skin'); m.mid((.4, .2, .9), (3, 5, .9), 'skin'); m.disc((.4, .2, 1.9), .8, -.8, .4, 'brass', 8, 'z')
    ear((6, 9.6, 6.6), 1.18, (0, -8, 6)); ear((13, 4, 8), .56, (0, 20, -14)); loop = [(6.4, 9.6, 9.2)]
    for i in range(26): a = i * .62; loop.append((7.6 + 4.4 * math.cos(a) * (1 - i * .008), 1 + i * .06, 9.2 + 3.6 * math.sin(a)))
    m.path([loop[0], (6.8, 6, 10.4), (9, 3, 11.6), *loop[1:]][:3] + loop[3:], .72, 'cord'); m.path([loop[-1], (12, 3, 9.6), (13, 4, 9.2)], .6, 'cord')
    return m.pose((18, 158, 0), 5.4).save(A)
@thing
def dungbomb():
    m = Item('dungbomb', mats=dict(dung=Mat('2A1E0C 463414 66501F 86702E A89048 C8B470', crust(.42), .12), goo=Mat('4A6A1C 74982C A0C84A D0EC84', gloss(.3), .1, glow=4), fume=Mat('8AB040 A8CC5C C8E48C', crust(.2), .06, 0)))
    m.ball((8, 6.4, 8), 5.2, 'dung', 8, 6)
    for x, y, z, r in ((4, 7.4, 5, 1.6), (11.6, 5, 5, 1.7), (11, 9.6, 6.6, 1.5), (5.4, 3.6, 5.4, 1.5), (8, 7.4, 2.9, 1.4), (4, 5, 10.6, 1.7), (11.4, 6.6, 10.8, 1.8)): m.ball((x, y, z), r, 'dung', 6, 3)
    for x, y, z, s in ((6.4, 9.6, 3.9, 1.6), (9.6, 8.6, 3.2, 1.3), (6.8, 5.6, 2.8, 1.4), (10.4, 3.4, 4.2, 1.3)): m.mid((x, y, z), (s, s * 1.2, .9), 'goo', (20, 0, x * 9)); m.mid((x, y - s * .9, z - .1), (s * .5, s, .7), 'goo')
    m.disc((8, 11, 8), 1.7, 0, 1.2, 'iron'); m.path([(8, 12, 8), (8.2, 13.4, 7.6), (9.4, 14.4, 7.2), (10.6, 14.6, 6.8)], .7, 'pale'); m.mid((11, 14.8, 6.7), (1.3, 1.3, 1.3), 'spark', (45, 0, 45), glow=14)
    for x, y, z, r in ((3, 12.4, 7, 1.3), (2, 14.6, 7.6, 1), (13.8, 11, 9, 1.3), (14.6, 13.4, 9.4, .9), (6, 14.6, 10, 1.1)): m.ball((x, y, z), r, 'fume', 6, 3)
    return m.pose((20, 150, 0), 5).save(A)
@thing
def bouquet():
    m = Item('bouquet', mats=dict(wrap=Mat('A8A294 CEC8B8 EAE4D4 FAF7EC FFFFFF', paper(.07)), ribbon=Mat('A83434', cloth()), pa=Mat('E0506A', gloss(.16), .12), pb=Mat('F2C84A', gloss(.16), .12), pc=Mat('8A72E0', gloss(.16), .12), heart=Mat('B8741C E8AE3A FFE08A FFF6C8', crust(.3), .1))); c = (8, 0, 8)
    for i in range(9): a = TAU * i / 9; m.limb((8 + 1.2 * math.cos(a), 1.2, 8 + 1.2 * math.sin(a)), (8 + 4.4 * math.cos(a), 8.6 + (i % 2) * .9, 8 + 4.4 * math.sin(a)), 2.2, 'wrap', 3.4, n=2, flat=.9)
    for i in range(7): a = TAU * i / 7; m.limb((8 + .7 * math.cos(a), 0, 8 + .7 * math.sin(a)), (8 + .5 * math.cos(a), 2, 8 + .5 * math.sin(a)), .6, 'stem')
    m.disc(c, 2.3, 2.2, 3.2, 'ribbon'); m.mid((8, 2.8, 5.2), (1.1, 1.1, .9), 'ribbon')
    for q in (-1, 1): m.limb((8, 2.8, 5.2), (8 + q * 2.4, 3.8, 5), 1.3, 'ribbon', flat=.4); m.limb((8, 2.6, 5.1), (8 + q * 1.4, .2, 4.6), .8, 'ribbon', flat=.3)
    def flower(p, r, mat, face, kind):
        with m.at(p, face):
            m.limb((0, -4, 0), (0, 0, 0), .6, 'stem'); n = (6, 5, 8)[kind]
            for i in range(n):
                with m.at((0, 0, 0), (0, 360 / n * i, 0)): m.mid((0, .35, -r * .62), (r * (.8, .95, .5)[kind], .45, r * .95), mat, (22, 0, 0))
            if kind == 0:
                for i in range(4):
                    with m.at((0, .3, 0), (0, 90 * i + 45, 0)): m.mid((0, .7, -r * .3), (r * .7, 1.2, .5), mat, (12, 0, 0))
                m.mid((0, .8, 0), (r * .5, 1, r * .5), mat, (0, 30, 0))
            else: m.disc((0, 0, 0), r * .36, .1, .95, 'heart'); m.disc((0, 0, 0), r * .2, .9, 1.2, 'heart')
    for i, (x, y, z, r, rot) in enumerate(((8, 12.6, 7.4, 2.7, (-14, 0, 0)), (4.4, 11, 6, 2.5, (-20, 0, 26)), (11.8, 11.2, 5.8, 2.5, (-22, 0, -26)), (5, 11.6, 11, 2.3, (16, 0, 22)), (11.4, 12, 10.6, 2.4, (16, 0, -22)), (8, 10.2, 3.6, 2.2, (-42, 0, 0)), (8.2, 13.2, 11.4, 2, (24, 0, 0)))): flower((x, y, z), r, ('pa', 'pb', 'pc')[i % 3], rot, i % 3)
    for i in range(7): a = TAU * (i + .3) / 7; m.limb((8 + 3 * math.cos(a), 8.4, 8 + 3 * math.sin(a)), (8 + 6.4 * math.cos(a), 11, 8 + 6.4 * math.sin(a)), 1.5, 'leaf', .7, n=2, flat=.2)
    look = (('6FA7E8', '8A72E0', 'F4F0E6'), ('F2C84A', 'F2E25A', 'F08A3C'), ('E0506A', 'F2C84A', '8A72E0'), ('F4F0E6', 'E08AB0', '6FA7E8'), ('F08A3C', 'D8432A', 'F2E25A'), ('9A6AE0', 'F4F0E6', 'E0506A'))
    return m.pose((26, 150, 0), 6, held='carry').save(A, {f'_{i}': {k: m.mats[k].but(h) for k, h in zip(('pa', 'pb', 'pc'), t)} for i, t in enumerate(look)})

# ================================================================ for wands and brooms
def feather(m, pts, w, mats, seed=3, shaft='cream', sw=.6, droop=.35):
    """A real feather: a bent shaft, on both sides barbs that lean to the tip and overlap."""
    P = np.array(pts, float); n = len(P) - 1; m.path(pts, sw, shaft, sw * .3); R = np.random.default_rng(seed); L = 15
    for i in range(L):
        t = .16 + .84 * i / (L - 1); q = t * n; k = min(int(q), n - 1); p = P[k] + (P[k + 1] - P[k]) * (q - k); d = P[k + 1] - P[k]; d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1.)); s /= np.linalg.norm(s); size = w * (math.sin(math.pi * min(1, .12 + t * .86)) ** .7)
        for g in (-1, 1): e = p + s * g * size + d * (1.5 + size * .5) + np.array([0, 0, droop * size * (.6 + .4 * R.random())]); m.limb(p, e, 1.35, mats[int(t * len(mats) * .999)] if (i + g) % 4 else mats[min(len(mats) - 1, int(t * len(mats)) + 1)], .6, n=2, flat=.2, over=.05)
@thing
def wand_core_phoenix_feather():
    m = Item('wand_core_phoenix_feather', mats=dict(f0=Mat('FFD870', strands(.2, .7)), f1=Mat('F8A03C', strands(.2, .7)), f2=Mat('E8602A', strands(.2, .7)), f3=Mat('C0301E', strands(.2, .7))))
    feather(m, [(2.4, 1, 8), (4, 3.6, 7.6), (6, 7, 7.3), (8.4, 10.4, 7.4), (11.2, 13.2, 7.9), (14, 14.8, 8.8)], 3.1, ['f0', 'f1', 'f2', 'f3', 'f3'], 5)
    for i, (x, y) in enumerate(((3.4, 4), (4.6, 2.6), (4.2, 5.4), (6, 4.2))): m.limb((3.6 + i * .3, 3 + i * .3, 7.6), (x - .8, y + .6, 7.2 + i * .4), .7, 'f0', .3, n=2, flat=.4)
    m.disc((12.2, 13.4, 7.4), .9, -.25, .25, 'gold', 8, 'z')
    for b in m.boxes: b['glow'] = 6 if b['mat'] in ('f0', 'f1') else 3
    return m.pose((14, 165, 0), 5.6, held='stick', hold=(2.6, 1.4, 8)).save(A)
@thing
def wand_core_unicorn_hair():
    m = Item('wand_core_unicorn_hair', px=3, mats=dict(h0=Mat('A8B0D0 CCD2E8 E8ECF8 FFFFFF', strands(.2, .6)), h1=Mat('B8A8D0 D8CCEC F0E8FC FFFFFF', strands(.2, .6)))); R = np.random.default_rng(6)
    for i in range(9):                                                                 # a loop of long hairs, tied once
        o = (i - 4) * .34; w = R.uniform(-.5, .5); pts = []
        for t in np.linspace(0, 1, 13): a = -2.2 + t * 2 * math.pi * .98 + w * .15; r = 4.6 + o * .55 + .4 * math.sin(t * 9 + i); pts.append((8.2 + r * math.cos(a), 9 + r * 1.05 * math.sin(a), 8 + o * .5 * math.cos(t * 5 + i)))
        m.path(pts, .42, 'h0' if i % 3 else 'h1'); x = 5.4 + o * .5; m.path([pts[0], (4.2 + o * .6, 3.2 + w, 8 + o * .3), (2.6 + o * .9, .8 + abs(w) * 2, 8 + o * .5)], .4, 'h0', .25)
    with m.at((5.6, 5.2, 8), (0, 0, -40)): m.disc((0, 0, 0), 1.5, -.9, .9, 'gold'); m.disc((0, 0, 0), 1.7, -.3, .3, 'brass')
    for b in m.boxes: b['glow'] = 5 if b['mat'][0] == 'h' else None
    return m.pose((12, 158, 0), 5.2, held='carry').save(A)
@thing
def wand_core_dragon_heartstring():
    m = Item('wand_core_dragon_heartstring', mats=dict(r0=Mat('4A0C10 7C1A1A AC2E26 D4523A F08A60', strands(.3, .8), .12), r1=Mat('7A2016 B04024 E0703A F8AC68 FFE0A8', strands(.3, .8), .1, glow=7), end=Mat('3A1216 5A1E20 82302C', crust())))
    line = [(3.2, 1.2), (5.4, 2.6), (6.2, 5), (5.6, 7.4), (6.6, 9.6), (9, 10.4), (10.6, 12.4), (12.6, 14.6)]; P = np.array(line, float); ts = np.linspace(0, len(P) - 1.001, 22)
    def at(t, ph, r): k = int(t); p = P[k] + (P[k + 1] - P[k]) * (t - k); a = t * 2.7 + ph; return (p[0] + r * math.cos(a) * .8, p[1] + r * math.cos(a) * -.5, 8 + r * math.sin(a))
    m.path([at(t, 0, 1) for t in ts], 1.5, 'r0'); m.path([at(t, math.pi, 1) for t in ts], 1.4, 'r0'); m.path([at(t, math.pi / 2, .95) for t in ts], .75, 'r1')
    for p in (line[0], line[-1]): m.ball((*p, 8), 1.9, 'end', 6, 3); m.mid((p[0], p[1], 8), (2.6, 1.1, 2.6), 'gold', (0, 30, -30))
    for i, (x, y) in enumerate(((3.4, 5.4), (9, 7), (8.4, 13), (12.8, 10.6))): p = line[(i * 2 + 1) % 8]; m.limb((*p, 8), (p[0] + (x - p[0]) * .7, p[1] + (y - p[1]) * .7, 7.4), .5, 'r0', .25, n=2)
    return m.pose((14, 160, 0), 5.2, held='stick', hold=(3.4, 1.6, 8)).save(A)
@thing
def broom_twigs():
    m = Item('broom_twigs', mats=dict(t0=Mat('97762F', woodgrain(.26)), t1=Mat('7A5A24', woodgrain(.26)), t2=Mat('B8924A', woodgrain(.26)), cord=Mat('A83434', strands(.24)))); R = np.random.default_rng(8)
    for i in range(15):
        a = i * 2.4; r = .35 * math.sqrt(i); q = 1.2 + r * 1.7; top = (8 + q * math.cos(a) * 1.5, 14 + R.uniform(-1.6, 1.8), 8 + q * math.sin(a) * 1.5); mid = (8 + r * math.cos(a) * 1.1, 6, 8 + r * math.sin(a) * 1.1); low = (8 + r * 1.5 * math.cos(a), R.uniform(.4, 2), 8 + r * 1.5 * math.sin(a)); m.path([low, mid, top], .8, f't{i % 3}', .55)
        if i % 2: m.limb(lerp(mid, top, .55), (top[0] + math.cos(a + 1) * 1.4, top[1] - 1, top[2] + math.sin(a + 1) * 1.4), .5, f't{i % 3}', .3)
    for y in (5.2, 6, 6.8): m.disc((8, 0, 8), 2, y, y + .75, 'cord')
    m.mid((8, 6.2, 5.8), (1, 1.1, .8), 'cord'); m.limb((8, 6.2, 5.8), (9.6, 4, 5.2), .5, 'cord'); m.limb((8, 6.2, 5.8), (6.8, 3.8, 5.3), .5, 'cord')
    return m.pose((14, 155, -24), 6, held='stick', hold=(8, 5, 8)).save(A)
@thing
def broom_kit():
    m = Item('broom_kit', mats=dict(lin=Mat('7A2430', cloth()), wood2=MATS['wood'])); m.box((1, 0, 4), (15, .8, 13), 'leather')
    for a, b in (((1, .8, 4), (15, 4, 4.8)), ((1, .8, 12.2), (15, 4, 13)), ((1, .8, 4.8), (1.8, 4, 12.2)), ((14.2, .8, 4.8), (15, 4, 12.2))): m.box(a, b, 'leather')
    m.box((1.8, .8, 4.8), (14.2, 1.4, 12.2), 'lin')
    with m.at((8, 4, 13), (-14, 0, 0), about=(8, 4, 13)):
        m.box((1, 4, 12.6), (15, 13, 13.6), 'leather'); m.box((1.7, 4.7, 12.3), (14.3, 12.3, 12.7), 'lin'); m.box((3, 9.6, 12), (13, 10.4, 12.4), 'hide')
        for x in (4, 11.2): m.box((x, 4, 13.5), (x + .9, 13.1, 13.9), 'hide')
        for q in (-1, 1): m.limb((8 + q * .3, 10, 11.8), (8 + q * 1.5, 5.6, 11.8), .7, 'iron', .4, n=2); m.limb((8 + q * .3, 10, 11.8), (8 - q * 1.2, 11.6, 11.8), .6, 'brass')
        m.disc((8, 10, 11.6), .5, -.2, .2, 'gold', 4, 'z'); m.limb((4.6, 5.4, 11.9), (4.6, 11.6, 11.9), .8, 'wood'); m.mid((4.6, 6, 11.8), (1.8, 1.6, .9), 'pale'); m.limb((11.6, 5.4, 11.9), (11.6, 11.6, 11.9), .7, 'silver')
    for x in (1, 15):
        for z in (4, 13): m.mid((x, .7, z), (1.4, 1.5, 1.4), 'brass')
    m.mid((8, 3, 3.8), (2, 2, .6), 'brass'); m.mid((8, 2.6, 3.5), (1, 1, .5), 'gold'); m.path([(5.6, 2.4, 3.8), (6, 2, 2.4), (10, 2, 2.4), (10.4, 2.4, 3.8)], .8, 'hide')
    m.disc((4.6, 0, 8.6), 2.2, 1.4, 4.4, 'brass'); m.disc((4.6, 0, 8.6), 2.4, 4.4, 5.4, 'gold'); m.disc((4.6, 0, 8.6), 1.2, 5.4, 5.7, 'wax')     # polish
    m.disc((9, 0, 7), 1.3, 1.4, 5, 'rim'); m.disc((9, 0, 7), .8, 5, 6.2, 'dark'); m.mid((11.8, 2.4, 9.4), (3.6, 1.8, 3), 'white', (0, 14, 0)); m.mid((11.6, 3.5, 9.4), (3, .7, 2.4), 'white', (0, 4, 5))
    for i in range(5): m.limb((7, 2 + i * .4, 9.6 + i * .3), (10, 3.6 + i * .3, 11.4), .4, 'pale')
    return m.pose((28, 146, 0), 6.4).save(A)

# ================================================================ clothes: as if somebody unseen wore them
def cloak(m, top, hem, y0, y1, mat, lin, open_=54, n=12, fold=.35, w=1.12, steps=2, thick=.45, sag=0.):
    """A mantle of n folds around the back, open in front. top, hem: (across, deep) half sizes at y1 and y0."""
    for i in range(n):
        a = math.radians(open_ / 2 + (360 - open_) * (i + .5) / n); d = 1 + (fold if i % 2 else 0) / 4; e = (math.sin(a), -math.cos(a)); low = y0 + sag * abs(math.sin(i * 1.7)); span = math.radians(360 - open_) / n
        P = lambda k: (8 + e[0] * (top[0] + (hem[0] - top[0]) * k) * (1 + (d - 1) * k), y1 + (low - y1) * k, 8 + e[1] * (top[1] + (hem[1] - top[1]) * k) * (1 + (d - 1) * k))
        for j in range(steps):
            k0, k1 = j / steps, (j + 1) / steps; p, q = np.array(P(k0)), np.array(P(k1)); L = np.linalg.norm(q - p); r = np.array([e[0] * hem[1], 0, e[1] * hem[0]]); r /= np.linalg.norm(r); y = (p - q) / L; z = r - y * (r @ y); z /= np.linalg.norm(z); x = np.cross(y, z); half = span * (np.linalg.norm([hem[0], hem[1]]) / 1.42 * (k0 + k1) / 2 + np.linalg.norm(top) / 1.42 * (1 - (k0 + k1) / 2)) * w / 2
            s = np.stack([x, y, z], 1); m.M.append((m.M[-1][0] @ s, m.M[-1][1] + m.M[-1][2] * (m.M[-1][0] @ ((p + q) / 2)), m.M[-1][2])); m.box((-half, -L / 2 - .08, 0), (half, L / 2 + .08, thick), mat); m.box((-half, -L / 2 - .08, -.25), (half, L / 2 + .08, 0), lin); m.M.pop()
def sleeve(m, q, sh, el, wr, w0, w1, mat, lin, cuff=None):
    f = lambda p: (8 + q * p[0], p[1], p[2]); m.limb(f(sh), f(el), w0, mat, over=.4, n=1); m.limb(f(el), f(wr), (w0 + w1) / 2, mat, w1, over=.2, n=2); d = np.array(f(wr)) - np.array(f(el)); d /= np.linalg.norm(d); e = np.array(f(wr))
    m.limb(e - d * .1, e + d * .35, w1 + .35, cuff or lin); m.limb(e + d * .3, e + d * .42, w1 * .72, 'black')
def crest_of(m, c, k=1.):
    x, y, z = c; m.mid((x, y, z), (1.9 * k, 1.9 * k, .5), 'lining'); m.mid((x, y - 1 * k, z), (1.3 * k, .9 * k, .48), 'lining'); m.mid((x, y, z - .2), (1 * k, 1.2 * k, .4), 'second')
def house_skins(): return {f'_{h}': {'lining': Mat(a, cloth(.1)), 'second': Mat(b, cloth(.08), .14)} for h, (a, b) in CLOTH.items()}
@thing
def school_robe():
    m = Item('school_robe', mats=dict(robe=Mat('0E0C14 1A1822 282532 38344A 504B66 706A8C', cloth(.16, 2.1), .12), lining=Mat('5A5662'), second=Mat('C9C2B4'), shirt=MATS['white'].but('8A8AA2 B8BAC8 DCDEE6 F2F3F6 FFFFFF'), jumper=Mat('5E5C6C', knit())))
    cloak(m, (2.9, 1.7), (5.9, 3.9), .6, 13.6, 'robe', 'lining', 62, 12); m.mid((8, 13.6, 8.2), (8.6, 1.7, 4.2), 'robe'); m.mid((8, 14.5, 8.5), (5.4, .9, 3.4), 'robe')
    for q in (-1, 1): m.limb((8 + q * 1.7, 14.6, 6.2), (8 + q * 2.7, .9, 3.7), 1.1, 'lining', flat=.6); m.mid((8 + q * 4, 13.2, 8.1), (2.6, 2, 4), 'robe', (0, 0, -q * 18)); sleeve(m, q, (4.2, 12.9, 8), (6, 9.4, 7.8), (7.1, 5.6, 6.8), 3, 4.2, 'robe', 'lining')
    m.box((5.9, 7, 6.3), (10.1, 14, 7.2), 'jumper'); m.box((6.6, 11, 5.9), (9.4, 14.4, 6.5), 'shirt')
    for q in (-1, 1): m.mid((8 + q * 1.2, 14, 5.8), (1.9, 1.1, .7), 'shirt', (0, 0, q * 24)); m.limb((8 + q * .2, 11, 5.95), (8 + q * 1.9, 14, 5.95), .5, 'second')
    m.mid((8, 13.4, 5.5), (1.1, 1, .7), 'lining'); m.limb((8, 13, 5.6), (8, 8.6, 5.9), 1.15, 'lining', 1.4, n=2, flat=.4)
    for y in (12, 10.6, 9.2): m.mid((8, y, 5.55), (1.45, .5, .5), 'second', (0, 0, 24))
    with m.at((8, 14.2, 10), (0, 0, 0)):                                               # the hood lies on the back and shoulders
        m.disc((0, 0, -1), 3.1, -.5, 1.1, 'robe', 8, hollow=1); m.mid((0, -1.6, 1.6), (4.8, 3.6, 1.6), 'robe', (-14, 0, 0)); m.mid((0, -3.6, 1.7), (3, 1.4, 1.4), 'robe'); m.disc((0, .3, -1), 2.4, 0, .9, 'lining', 8, hollow=.6)
    crest_of(m, (10.9, 10.8, 5.3)); m.mid((8, 14.6, 5.2), (1.2, .7, .6), 'silver')
    return m.pose((14, 152, 0), 9, held='pinch', hold=(8, 14.6, 8), first_k=1.2).save(A, house_skins())
@thing
def dress_robe():
    m = Item('dress_robe', mats=dict(robe=Mat('1A1428 2A2140 3E3258 54467A 7464A0 A294C8', cloth(.2, 1.6), .14), lining=Mat('5A5662'), second=Mat('C9C2B4'), shirt=MATS['white']))
    cloak(m, (2.7, 1.6), (5.6, 3.9), .6, 13.4, 'robe', 'lining', 70, 12, fold=.5); m.mid((8, 13.4, 8.2), (8.4, 1.7, 4.2), 'robe'); m.mid((8, 14.4, 8.8), (5, 1.6, 2.6), 'robe')
    for i in range(12): a = math.radians(35 + 290 * (i + .5) / 12); m.mid((8 + math.sin(a) * 6.05, 1.3, 8 - math.cos(a) * 4.45), (2.6, .7, .7), 'second', (0, -math.degrees(math.atan2(math.cos(a) * 6, math.sin(a) * 4.4)) + 90, 0))
    for q in (-1, 1):
        m.limb((8 + q * 2, 14.6, 6), (8 + q * 2.9, 6.4, 4.9), 1.7, 'lining', 1, n=3, flat=.4); m.limb((8 + q * 2.9, 6.4, 4.9), (8 + q * 3.2, .8, 3.8), .8, 'second', flat=.6); m.mid((8 + q * 4, 13, 8.1), (2.4, 2, 3.8), 'robe', (0, 0, -q * 18)); m.disc((8 + q * 3.7, 13.8, 6.6), .7, -.3, .4, 'gold')
        sleeve(m, q, (4.1, 12.8, 8), (5.8, 9.2, 7.8), (6.6, 5.4, 6.8), 2.7, 3.2, 'robe', 'lining', 'second'); m.mid((8 + q * 6.8, 4.6, 6.6), (2.6, 1.2, 2.6), 'shirt', (0, 30, q * 10)); m.mid((8 + q * 1.35, 13.1, 4.9), (1.8, 1.4, .7), 'lining', (0, 0, q * 12))
    m.box((5.9, 5.6, 6.2), (10.1, 14.2, 7), 'shirt'); [m.box((x, 6, 5.8), (x + .7, 12.6, 6.4), 'shirt') for x in (6.4, 7.3, 8.2, 9.1)]; m.box((5.7, 5, 5.9), (10.3, 7, 6.8), 'lining'); m.mid((8, 13.1, 4.8), (.9, .9, .9), 'second')
    for y in (11.6, 10, 8.4): m.mid((8, y, 5.5), (.55, .55, .4), 'gold')
    m.mid((8, 14.6, 7), (3.8, .9, 2), 'shirt'); m.path([(8.6, 7.4, 5.3), (9.6, 6.2, 5.1), (10.8, 7.2, 4.8)], .4, 'gold')
    return m.pose((14, 152, 0), 9, held='pinch', hold=(8, 14.6, 8), first_k=1.2).save(A, house_skins())
@thing
def dragonhide_coat():
    m = Item('dragonhide_coat', mats=dict(robe=Mat('2A0E0A 4A1A12 74301E 9A4A2C C87444 F0AE74', scales(.26, 1.3), .1), lining=Mat('3A2418', leather()), plate=Mat('2E100C 5A2016 8A3A22 B8643A E8A468', gloss(.2), .16), horn=Mat('5A4630 96805A C8B48C EEE2C0', strands(.12), .1)))
    cloak(m, (2.8, 1.7), (4.6, 3.1), 1, 13.4, 'robe', 'lining', 46, 11, fold=.2); m.mid((8, 13.4, 8.2), (8.6, 1.8, 4.4), 'robe'); m.box((5.7, 4.4, 5.9), (10.3, 13.8, 6.8), 'robe')
    for q in (-1, 1):
        sleeve(m, q, (4.2, 12.6, 8), (6, 9, 7.8), (6.8, 5, 6.8), 3.1, 2.7, 'robe', 'lining', 'hide'); m.mid((8 + q * 6.35, 7.6, 7.3), (3.3, .8, 3.3), 'hide', (0, 0, q * 14)); m.mid((8 + q * 6.35, 7.6, 5.6), (.9, 1.1, .5), 'gold')
        for i in range(3): m.mid((8 + q * (3.7 + i * .9), 14.1 - i * .75, 8), (2.2, .8, 4.8 - i * .3), 'plate', (0, 0, -q * (20 + i * 12))); m.limb((8 + q * (3.8 + i * 1.1), 14.2 - i * .6, 8), (8 + q * (4.4 + i * 1.3), 15.6 - i * .5, 8.3), 1, 'horn', .35, n=2)
        m.mid((8 + q * 2.1, 14.8, 7.2), (1, 2.6, 3), 'lining', (0, q * 14, q * -12)); m.mid((8 + q * 1.5, 12.8, 5.5), (2, 2.6, .7), 'lining', (0, 0, q * 20)); m.mid((8 + q * 3.1, 6.4, 5), (2.2, 1.8, .7), 'plate')
    m.mid((8, 14.9, 9.6), (4.4, 2.8, 1), 'lining')
    for y in (11.4, 9.2, 7): m.box((6.6, y - .4, 5.4), (9.6, y + .4, 6), 'hide'); m.mid((8.2, y, 5.3), (1, 1.1, .5), 'gold')
    m.box((4.9, 4.4, 5), (11.1, 5.6, 6), 'hide'); m.mid((8, 5, 4.8), (1.9, 1.7, .6), 'gold'); m.mid((8, 5, 4.6), (.9, .7, .6), 'black')
    return m.pose((14, 152, 0), 9, held='pinch', hold=(8, 14.8, 8), first_k=1.2).save(A)
@thing
def invisibility_cloak():
    def veil(c):
        y = c.P[..., 1]; q = c.fbm(c.P, 2.2, 4); a = np.clip((y - 1 + 3 * (q - .5)) / 7, .12, 1) * 235; s = c.noise(c.P, .62, 9) > .86; col = np.where(s[..., None], rgb('F6E8B0'), c.col); return np.dstack([col, np.where(s, np.maximum(a, 150), a)])
    m = Item('invisibility_cloak', mats=dict(veil=Mat('34406E 5064A0 7A92C8 A4B8E4 CCDCF8 F6FAFF', cloth(.24, 1.9), .12, 1, 254, soft=True), deep=Mat('10142A 1A2042 283262 3C4A84', cloth(.12), .06, 1, 254, soft=True))); box = m.box
    def painted(a, b, mat, *r, **k): return box(a, b, mat, *r, **({'art': {f: veil for f in 'nsweud'}} if mat in ('veil', 'deep') else {}) | k)
    m.box = painted; cloak(m, (2.9, 2), (6.4, 4.6), .5, 10.4, 'veil', 'deep', 50, 13, fold=.55, steps=3, sag=1.4)
    for q in (-1, 1): m.mid((8 + q * 2.7, 10.2, 8), (3.6, 1.7, 4.6), 'veil', (0, 0, -q * 24)); m.limb((8 + q * 1.5, 10.4, 5.7), (8 + q * 2.9, 1.2, 4), 1.3, 'veil', 1.6, n=3, flat=.4)
    for r, w, z in ((3.2, 1, 7), (3.3, 1.2, 8.2), (2.9, 1.2, 9.4)):                        # the hood, a tunnel with a point at the back
        for i in range(7): a = math.radians(-128 + 256 * i / 6); m.mid((8 + r * math.sin(a), 12.9 + r * math.cos(a) * 1.05, z), (2.1, .7, w + .35), 'veil', (0, 0, -math.degrees(a)))
    m.disc((8, 12.9, 10), 2.8, -.2, .5, 'veil', 8, 'z'); m.disc((8, 12.9, 9.6), 2.6, -.2, .2, 'deep', 8, 'z'); m.mid((8, 13.8, 11), (2.6, 2.6, 1.6), 'veil', (20, 0, 45)); m.mid((8, 13.4, 12), (1.4, 1.4, 1.6), 'veil', (20, 0, 45)); m.box = box
    m.disc((8, 9.9, 5), 1.1, -.35, .35, 'silver', 8, 'z'); m.disc((8, 9.9, 4.7), .55, -.3, .3, 'spark', 4, 'z', glow=10); m.path([(6.2, 10.1, 5.4), (7, 9.8, 5)], .4, 'silver'); m.path([(9, 9.8, 5), (9.8, 10.1, 5.4)], .4, 'silver')
    return m.pose((16, 150, 0), 9, held='pinch', hold=(8, 13.6, 9), first_k=1.15).save(A)

# ================================================================ food from the long tables
def plate(m, r=7, y=0, mat='plate', rim='gold'): m.disc((8, y, 8), r * .62, 0, .5, mat); m.disc((8, y, 8), r * .84, .35, .85, mat); m.disc((8, y, 8), r, .7, 1.2, mat, 16, hollow=r * .26); m.disc((8, y, 8), r + .12, .95, 1.35, rim, 16, hollow=.4)
@thing
def treacle_tart():
    m = Item('treacle_tart', mats=dict(crust=Mat('7A4418 A86C2A CE9444 E8BC74 F8DCA4', crust(.24), .16), syrup=Mat('4A1C08 743010 A0501A C87A2A ECA850 FFDC98', gloss(.4), .06, glow=2))); plate(m)
    m.disc((8, 0, 8), 4.9, .8, 3, 'crust', 16); m.disc((8, 0, 8), 4.4, 2.8, 3.3, 'syrup', 16)
    for i in range(16): a = TAU * i / 16; m.mid((8 + 5.05 * math.cos(a), 3.1, 8 + 5.05 * math.sin(a)), (1.5, 1.2, 1.9), 'crust', (0, -math.degrees(a), 14))
    for i in range(4): o = -2.7 + i * 1.8; h = math.sqrt(4.5 ** 2 - o * o); m.mid((8 + o, 3.5, 8), (.8, .5, 2 * h), 'crust'); m.mid((8, 3.75, 8 + o), (2 * h, .5, .8), 'crust')
    m.disc((8, 0, 8), 1, 3.8, 4.7, 'cream', 8); m.disc((8, 0, 8), .7, 4.6, 5.3, 'cream', 8); m.mid((8.1, 5.5, 8), (.5, .7, .5), 'cream'); m.mid((9.3, 4.4, 7.2), (1.4, .25, .8), 'leaf', (0, 30, 16)); m.mid((9.2, 4.4, 8.5), (1.3, .25, .8), 'leaf', (0, -30, 16))
    return m.pose((34, 150, 0), 6.4).save(A)
@thing
def shepherds_pie():
    m = Item('shepherds_pie', mats=dict(dish=Mat('2A4A78 3C66A0 5C88C4 8CB0E0 C4DAF4', gloss(.24), .2), mash=Mat('A86E24 D09A44 ECC878 F8E4B0 FFF6DC', crust(.3), .16), meat=Mat('3A1A0E 5A2C18 7E4426 A46A40', crust(.4))))
    m.box((2.4, 0, 3.6), (13.6, .8, 12.4), 'dish'); [m.box(a, b, 'dish') for a, b in (((1.8, .4, 3), (14.2, 4.4, 4)), ((1.8, .4, 12), (14.2, 4.4, 13)), ((1.8, .4, 4), (2.8, 4.4, 12)), ((13.2, .4, 4), (14.2, 4.4, 12)))]; [m.box(a, b, 'rim') for a, b in (((1.5, 4, 2.7), (14.5, 4.9, 3.7)), ((1.5, 4, 12.3), (14.5, 4.9, 13.3)), ((1.5, 4, 3.7), (2.5, 4.9, 12.3)), ((13.5, 4, 3.7), (14.5, 4.9, 12.3)))]
    for x in (.6, 14.4): m.box((x, 3.4, 6), (x + 1, 4.4, 10), 'dish')
    m.box((2.8, .8, 4), (13.2, 4.3, 12), 'meat')
    for i in range(6):
        for j in range(5):
            if i == 5 and j == 0: continue
            x, z = 3.9 + i * 1.65, 4.9 + j * 1.55; h = .5 * math.sin(i * 1.3) * math.cos(j * 1.1); m.mid((x, 4.9 + h, z), (1.6, 1.7, 1.5), 'mash', (18, 0, 12)); m.mid((x, 5.7 + h, z), (1, .7, .9), 'mash', (18, 20, 12))
    for x, z in ((5, 6), (8.4, 9), (10.6, 6.6)): m.mid((x, 6.4, z), (1.5, .25, .6), 'leaf', (0, x * 40, 10)); m.mid((x + .5, 6.45, z + .4), (.6, .25, 1.4), 'leaf', (0, x * 40, 10))
    m.mid((12.3, 4.5, 4.8), (1.2, .5, 1.2), 'meat')
    return m.pose((32, 146, 0), 6.4).save(A)
@thing
def sunday_roast():
    m = Item('sunday_roast', mats=dict(beef=Mat('2E1208 4E2010 763418 9C5028 C8824A F0BC84', gloss(.26), .12), cut=Mat('8A2E2A B04A40 CC6A5A E49A86', crust(.24), .1), pot=Mat('A86E1C D09A3A ECC468 FAE29C FFF4CC', gloss(.2), .14), carrot=Mat('E87A24', strands(.1)), pea=Mat('4A8A34', gloss(.36), .1), pud=Mat('8A5018 B87C2E DCA850 F4D48C', crust(.3), .14))); plate(m, 7.4)
    with m.at((8.4, 1, 9.4), (0, -14, 0)):
        for x0, x1, r in ((-4.2, -3.4, 2.1), (-3.4, 1.6, 2.7), (1.6, 3, 2.4), (3, 3.8, 1.6)): m.disc((0, 2.6, 0), r, x0, x1, 'beef', 8, 'x')
        m.disc((0, 2.6, 0), 1.9, -4.5, -4.1, 'cut', 8, 'x'); m.limb((3.4, 3, 0), (6.6, 4.4, 0), 1, 'cream'); m.ball((6.8, 4.6, -.4), .8, 'cream', 6, 3); m.ball((6.8, 4.6, .6), .8, 'cream', 6, 3)
        for x in (-2.4, -1, .4): m.disc((x, 2.6, 0), 2.85, -.22, .22, 'white', 8, 'x')
        for i in range(2): m.disc((-5.3 - i * 1, 1.4 - i * .35, -.6), 2, -.25, .25, 'cut', 8, 'x'); 
    for x, z, a in ((3.6, 6, 10), (5.4, 4.4, 40), (3.4, 8.2, 70)): m.mid((x, 1.9, z), (2.1, 1.7, 1.8), 'pot', (10, a, 8)); m.mid((x, 2.2, z), (1.5, 1.8, 2.1), 'pot', (0, a + 20, 0))
    for i in range(5): m.limb((7 + i * .55, 1.4 + (i % 2) * .5, 3), (8 + i * .5, 1.5 + (i % 2) * .5, 6), .7, 'carrot', .35, n=2)
    for i in range(11): m.mid((10.4 + (i % 4) * .8, 1.5 + (.6 if i > 7 else 0), 4 + (i // 4) * .85), (.8, .8, .8), 'pea', (0, i * 20, 0))
    m.disc((12.4, 1, 8.6), 1.7, 0, 1.6, 'pud'); m.disc((12.4, 1, 8.6), 2, 1.3, 2.4, 'pud', 8, hollow=.8); m.disc((12.4, 1, 8.6), 1.4, 1.4, 1.9, 'beef')
    m.mid((8, 1.3, 7), (6, .3, 3), 'beef', (0, 10, 0))
    return m.pose((32, 150, 0), 6.8).save(A)
@thing
def sherry_trifle():
    m = Item('sherry_trifle', mats=dict(jelly=Mat('6A0A1C 981428 C42A40 E8586A FFA8A8', liquid(.3), .1, 0, glow=2), sponge=Mat('A8702C CC9848 E8C078 F8E0A8', crust(.3), .08), custard=Mat('D09A20 ECC040 FBDC6C FFF0AC', gloss(.16), .1), cherry=Mat('5A0410 940C1C CC2434 F0606A FFC0C0', gloss(.4), .1))); c = (8, 0, 8)
    m.disc(c, 3.4, 0, .7, 'rim'); m.disc(c, 1, .7, 3, 'rim'); m.disc(c, 1.7, 2.6, 3.4, 'rim'); m.lathe(c, [(3.6, 3.6, 5.6, 'sponge'), (4.4, 5.6, 7.4, 'jelly'), (4.8, 7.4, 9, 'custard'), (5, 9, 10, 'cream')], 'jelly'); m.lathe(c, [(3.3, 3.2, 3.6), (4.2, 3.5, 5.6), (5, 5.6, 7.4), (5.4, 7.4, 10.8)], 'glass'); m.disc(c, 5.7, 10.4, 11.1, 'rim', 8, hollow=.6)
    for i in range(8): a = TAU * i / 8; x, z = 8 + 3.8 * math.cos(a), 8 + 3.8 * math.sin(a); m.disc((x, 9.8, z), 1.25, 0, 1.1, 'cream', 6); m.disc((x, 10.8, z), .8, 0, .8, 'cream', 6); m.mid((x, 11.8, z), (.5, .7, .5), 'cream')
    m.disc(c, 2.4, 9.8, 11.4, 'cream'); m.disc(c, 1.6, 11.4, 12.4, 'cream'); m.ball((8, 13.4, 8), 1.35, 'cherry', 8, 4); m.path([(8.1, 14.5, 8), (8.6, 15.7, 8.2), (9.6, 16.6, 8.4)], .35, 'stem')
    for i, col in enumerate(('leaf', 'cherry', 'custard', 'leaf', 'cherry')): a = i * 1.3 + .4; m.mid((8 + 2.1 * math.cos(a), 11.6, 8 + 2.1 * math.sin(a)), (.4, .4, .9), col, (0, i * 50, 0))
    return m.pose((22, 150, 0), 5.8).save(A)
@thing
def porridge():
    m = Item('porridge', mats=dict(oat=Mat('A89068 CCB48A E4D2AC F4E8CC FFF8E8', crust(.3), .06), honey=Mat('8A4A08 C47C14 ECA82C FFD468 FFF0B8', gloss(.36), .08, glow=2), berry=Mat('2A3A7A', gloss(.4), .1), bowl=Mat('4E2C18 6E4224 90603A B4854F DCB47C', woodgrain(.2), .16))); c = (8, 0, 8)
    m.lathe(c, [(3, 0, .8), (4.2, .8, 2), (5.4, 2, 3.4)], 'bowl'); m.disc(c, 6.2, 3.2, 5.8, 'bowl', 16, hollow=.9); m.disc(c, 6.4, 5.4, 6.1, 'dark', 16, hollow=1); m.disc(c, 5.5, 3.2, 5.3, 'oat', 16)
    for x, z, r in ((5.4, 9.4, 1.6), (9.4, 10.2, 1.8), (10.6, 7, 1.5)): m.disc((x, 5.1, z), r, 0, .4, 'oat')
    m.path([(8 + (.5 + t * .42) * math.cos(t * 1.05), 5.5, 7.6 + (.5 + t * .42) * math.sin(t * 1.05)) for t in range(9)], .75, 'honey')
    for x, z, k in ((5.2, 5.6, 'berry'), (6.4, 4.6, 'berry'), (4.6, 7, 'wax'), (11, 9.4, 'berry'), (5.6, 6.6, 'wax')): m.mid((x, 5.9, z), (1.2, 1.1, 1.2), k, (0, x * 30, 0)); m.mid((x, 6.4, z), (.7, .3, .7), k)
    m.limb((9.4, 5.2, 9.4), (14.6, 11, 12), .9, 'silver', .7, n=2, flat=.6); m.ball((15, 11.5, 12.2), .8, 'gold', 6, 3); m.mid((9, 5.1, 9), (2.4, .7, 1.8), 'silver', (0, -26, 40))
    return m.pose((34, 150, 0), 6).save(A)
@thing
def pumpkin_pasty():
    m = Item('pumpkin_pasty', mats=dict(crust=Mat('8A5010 B87A24 DCA446 F2CC7C FCE8B4', crust(.28), .14), fill=Mat('C85A10 E8842A FBB050 FFE09A', gloss(.3), .06, glow=3)))
    for i in range(9):                                                                 # a half moon, high in the middle
        x = -5.6 + i * 1.4; h = math.sqrt(max(.1, 1 - (x / 6.6) ** 2)); d = 7.6 * h; m.mid((8 + x, 1.1 + h * .3, 11.4 - d / 2), (1.46, 1.8, d), 'crust', (0, 0, 0)); m.mid((8 + x, 1.6 + h * 1.4, 11 - d * .46), (1.5, 2.6 * h, d * .72), 'crust'); m.mid((8 + x, 2.6 + h * 1.9, 10.8 - d * .44), (1.45, 1.2, d * .4), 'crust')
    for i in range(13): a = math.pi * (i + .5) / 13; m.mid((8 + 6.7 * math.cos(a), 1.2, 11.2 - 8 * math.sin(a)), (1.7, 1.5, 1.9), 'crust', (12, 90 + math.degrees(a), 0))
    m.box((1.6, .4, 10.6), (14.4, 1.9, 11.9), 'crust')
    for x in (5.6, 8, 10.4): y = 5 + (.25 if x == 8 else -.1); m.mid((x, y, 7.6), (.8, .5, 2.6), 'fill', (0, 18, 0)); m.mid((x - .7, y, 7.6), (.5, .55, 2.6), 'crust', (0, 18, 20)); m.mid((x + .7, y, 7.6), (.5, .55, 2.6), 'crust', (0, 18, -20))
    return m.pose((38, 152, 0), 5.8).save(A)

def main(only=()):
    import things3d
    done = []
    for n, f in ITEMS.items():
        if not only or n.strip('_') in only: done += f()
    print('items3d magic:', len(done), 'models'); return done
if __name__ == '__main__': import items3d; items3d.main(sys.argv[1:])
