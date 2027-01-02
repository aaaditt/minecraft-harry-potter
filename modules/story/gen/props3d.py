#!/usr/bin/env python3
"""The things that stand in scenes, sculpted one by one, each with a texture of its own: python props3d.py [name ...]. art.py calls main(). itemview.py shows them (story/story/<name>).

The front looks north (-z). Three ways to stand, the same as in server/Props.java:
  rest   bottom at y 0, middle at x 8, z 8: lies on the floor or a table
  wall   middle at 8 8, its back at z 8: hangs on a wall
  free   middle at 8 8 8: floats, or is carried"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True
from itemkit import *
from itemkit import _hash
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; TAU = 2 * math.pi
EXTRA = dict(
    flame=Mat('B8321A E8641E FF9C34 FFD070 FFF4C0', lambda c: .5 * (.5 - c.v / c.h) + .2 * (noise(c.P, 1, 3) - .5), 0, 0, glow=14), blue=Mat('1438A0 2A6CE0 58A8FF A8DCFF F0FCFF', lambda c: .45 * (c.v / c.h - .5) + .25 * (noise(c.P, 1, 3) - .5), 0, 0, glow=14, alpha=215),
    water=Mat('1A4A66 2A7094 4C9CB8 86CCD8 DDF6F8', liquid(.1), .06, .4, alpha=190), soil=Mat('1E1410 33231A 4C3526 674A34 82634A', crust(.3)), clay=Mat('50241A 7E3C28 A85636 C87450 E4A07C', crust(.16)), mortar=Mat('8C857A AAA294 C4BCAC D8D2C4', crust(.14)),
    moss=Mat('28331A 40502A 5C703A 80924C AAB66E', crust(.24)), robe=Mat('14111E 221D30 352E48 4E4666 6E6488', cloth()), pink=Mat('7A2E50 B04E74 DC7E9E F4AEC2 FFDCE6', cloth(.1)), navy=Mat('16204A 26387A 3E58A8 6C88D0 A8C0F0', cloth()), yellow=Mat('8A5A10 C08A1E E8B83A FADA78 FFF2C0', cloth(.1)),
    straw=Mat('5A4218 8A6A2A B8923E DCBC66 F4E0A0', strands(.3, .6)), sackcloth=Mat('5A452A 7E6540 A4875A C4A87A E0CCA4', knit(.2)), rope=Mat('5A4426 8A6C40 B49262 D8BC8C F0DEB8', lambda c: .28 * np.sin((c.u * 1.2 + c.v * 2.4) * 2.2) + .1 * (noise(c.P, 1, 2) - .5), .06),
    skin=Mat('6E4028 9A6444 C48C66 E2B48C F6D8B4', grain(.06)), pale=MATS['pale'], ghost=Mat('3A4A48 627874 90A8A2 BCD0C8 E4F0EA', gloss(.15), .1, glow=5), granite=Mat('3A3C44 565860 74767C 94959A B4B5B8 D4D4D4', lambda c: .2 * (fbm(c.P, 1.1, 4) - .5) + .18 * (noise(c.P, .5, 9) > .86) - .14 * (noise(c.P, .5, 11) > .86)),
    dull=Mat('1C1E24 2C2F37 444852 626772 8A909C', metal(.12), .12), tar=Mat('08070C 12101A 1E1A2A 302A42 4A4264', gloss(.2), .1), tint=Mat('6A6A6A 9A9A9A C8C8C8 E8E8E8 FFFFFF', liquid(.12), .1, .4, alpha=205, tint=True, glow=3), tintc=Mat('6A6A6A 9A9A9A C8C8C8 E8E8E8 FFFFFF', cloth(.1), tint=True), red2=Mat('4A0E14 7A1A22 AE2E32 D65248 F49078', cloth(.1)), radish=Mat('7A1430 B8264A E4506A FFA0A8 FFF0E8', gloss(.2)),
    icy=Mat('5A8EB4 88BCD8 B4DEEE DCF4FA FFFFFF', facets(.3), .3, .3, alpha=170, glow=2), fur=Mat('1C1612 32261E 503C2E 74583F 9C7C58', strands(.24, .7)), ginger=Mat('5A2C10 8E4A1C C4722E E89E50 FFD090', strands(.2, .8)), pearl=Mat('A8B8D8 D0DCF0 F0F4FF FFFFFF', gloss(.3), .1, 0, glow=15), ember=Mat('2A0C06 6A1E0A C84A14 FF9A30 FFE090', crust(.6), 0, 0, glow=11))
PROPS = {}; KIND = {}
def thing(kind, px=2, k=1., **mats):
    def deco(f):
        n = f.__name__.rstrip('_'); KIND[n] = kind
        def make():
            m = Item('story/' + n, px=px, mats={**EXTRA, **mats})
            with m.at((8, 0, 8), k=k, about=(8, 0, 8)): f(m)
            return m.save(A)
        PROPS[n] = make; return f
    return deco
C8 = (8, 0, 8)
def ringpts(n, r, c=(8, 8), a0=0.): return [(c[0] + r * math.cos(a0 + TAU * i / n), c[1] + r * math.sin(a0 + TAU * i / n)) for i in range(n)]
def words(w, h, text, ink, size=10, a=255, wob=0):
    """Hand lettered lines. Hard dots, no grey."""
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); d.fontmode = '1'; f = ImageFont.load_default(size); t = text.split('/'); step = h / len(t); R = np.random.default_rng(len(text))
    for i, l in enumerate(t):
        x = (w - d.textlength(l, font=f)) / 2
        for ch in l: d.text((x, i * step + (step - size * 1.25) / 2 + (R.integers(-wob, wob + 1) if wob else 0)), ch, font=f, fill=(*[int(v) for v in rgb(ink)], a)); x += d.textlength(ch, font=f)
    return im
def rosette(m, c, r, petal, heart, n=8, tip=-.4, k=1.): 
    """A flower that looks up: two rings of petals round a heart."""
    with m.at(c):
        for ring, (q, h, w) in enumerate(((1, 0, 1), (.66, .5, .85))):
            for i in range(n): a = TAU * (i + ring * .5) / n; m.limb((.3 * math.cos(a), h * r * .3, .3 * math.sin(a)), (q * r * math.cos(a), h * r * .5 + (.34 - ring * .1) * r * (1 if tip > 0 else .5), q * r * math.sin(a)), 2.2 * r * w / n * 1.3, petal, 1.2 * r * w / n, n=2, flat=.3)
        m.ball((0, r * .3, 0), r * .28, heart, 8, 3)
def leafy(m, a, b, w, mat='leaf'): m.limb(a, b, w, mat, w * .35, n=3, flat=.22)
def flames(m, c, r, h, n=7, mat='flame', seed=1):
    R = np.random.default_rng(seed)
    for i in range(n): a, q = TAU * i / n, r * (0 if i == 0 else .55 + .4 * R.random()); x, z = c[0] + q * math.cos(a), c[2] + q * math.sin(a); k = h * (1 if i == 0 else .5 + .35 * R.random()); m.path([(x, c[1], z), (x + .3, c[1] + k * .45, z), (x - .4 + .5 * R.random(), c[1] + k * .8, z + .3), (x + .2, c[1] + k, z)], r * .5, mat, .25, roll=45)

# ================================================================ relics
def handle(m, x, q, pts, w, mat): m.path([(x + q * a, b, 8) for a, b in pts], w, mat, w * .8)
@thing('free', 3)
def locket(m):
    c = (8, 6.6, 8); E = Mat('08351E 0E5C34 1C8C50 48C47C B8F4CC', facets(.3), .14, glow=6); m.mats['emerald'] = E
    for r, d in ((4.9, .9), (4.5, 1.35)): m.disc(c, r, -d, d, 'gold', 16, 'z')
    for i in range(24): a = TAU * i / 24; m.mid((c[0] + 4.85 * math.cos(a), c[1] + 4.85 * math.sin(a), 8), (.5, .5, 2.1), 'brass', (0, 0, math.degrees(a)))
    m.disc(c, 3.7, -1.55, -1.3, 'brass', 16, 'z', hollow=.35)                         # the sign: a snake like an S, set with stones
    pts = [(9.9, 8.9), (8.9, 9.7), (7.4, 9.5), (6.5, 8.5), (7, 7.3), (8.4, 6.6), (9.4, 5.8), (9.3, 4.5), (8.1, 3.7), (6.5, 3.9), (5.9, 4.7)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): w = .95 - .05 * abs(i - 5); m.limb((*a, 6.4), (*b, 6.4), w, 'emerald', over=.18); m.mid(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 5.95), (w * .5, w * .5, .3), 'emerald', (0, 0, 45), glow=10)
    m.mid((10.2, 8.5, 6.3), (1.2, .9, .9), 'emerald', (0, 0, -40)); m.mid((10.3, 8.7, 5.8), (.25, .25, .2), 'spark', glow=12)
    m.mid((3, 6.6, 8), (1, 2.2, 1.2), 'brass'); m.mid((13, 6.6, 7.6), (.8, 1.1, 1.4), 'gold'); m.disc((8, 12.1, 8), .95, -.3, .3, 'gold', 8, 'z', hollow=.35)
    for q in (-1, 1):                                                                  # two falling lines of chain
        for i in range(9): t = i / 8; x, y = 8 + q * (.4 + 4.2 * math.sin(t * 2.2)), 12.9 + 5.4 * t; m.mid((x, y, 8 - .3 * (i % 2)), (.8, .5, .4) if i % 2 else (.5, .8, .5), 'gold', (0, 0, q * (-62 + 62 * t)))
@thing('free', 3)
def diadem(m):
    S = 'silver'; m.mats['sapphire'] = Mat('0A1E5A 1A3E9E 3A70DC 84B4FF E4F4FF', facets(.34), .12, glow=7)
    n = 16; pts = [(8 + 6 * math.cos(a), 8 + 6.6 * math.sin(a), a) for a in (math.radians(-90 + d) for d in np.linspace(-150, 150, n))]
    for (x, z, a), (x2, z2, _) in zip(pts, pts[1:]): m.limb((x, 5.2, z), (x2, 5.2, z2), 1.1, S, over=.1, flat=.6); m.limb((x, 6.3, z), (x2, 6.3, z2), .4, 'brass', over=.1)
    for i, (x, z, a) in enumerate(pts[3:-3]):                                         # wings that rise to the middle
        d = abs(i - 4.5); h = 5.6 - d * .95; y = math.degrees(-a) - 90
        with m.at((x, 6.2, z), (0, y, 0)):
            if h > 1: m.limb((0, 0, 0), (.2 * (1 if i > 4 else -1) * d, h, .5), .9, S, .3, n=3, flat=.45); m.limb((0, 0, .1), (.7 * (1 if i > 4 else -1), h * .6, .5), .6, S, .2, n=2, flat=.45)
            if int(d * 2) % 2 == 1: m.mid((0, .1, -.5), (.6, .6, .4), 'sapphire', (0, 0, 45))
    with m.at((8, 6, 1.3), (-8, 0, 0)):                                               # the eagle's breast: one great stone in a frame
        m.disc((0, 2.3, 0), 1.75, -.35, .35, S, 8, 'z'); m.disc((0, 2.3, -.3), 1.25, -.5, .4, 'sapphire', 8, 'z'); m.mid((0, 2.3, -.85), (1, 1, .3), 'sapphire', (0, 0, 45)); m.limb((0, 3.8, 0), (0, 7.3, .5), .9, S, .25, n=3); m.mid((0, 5.3, -.3), (.55, .9, .4), 'sapphire', (0, 0, 45)); m.limb((0, .7, 0), (0, -.9, 0), .8, S, .3, n=2)
        for q in (-1, 1): m.path([(q * 1.5, 2.4, 0), (q * 3.2, 3.6, .2), (q * 4.1, 5.6, .7)], .8, S, .3, flat=.5); m.path([(q * 1.4, 1.7, 0), (q * 3.4, 2, .3), (q * 4.8, 3.3, 1)], .7, S, .3, flat=.5)
def cupbody(m, mat, k=1., y=0.): m.lathe((8, y, 8), [(3.6 * k, 0, .6), (3.2 * k, .6, 1.1), (2 * k, 1.1, 1.7), (1 * k, 1.7, 3.1), (1.5 * k, 3.1, 3.9), (1 * k, 3.9, 4.8), (2.3 * k, 4.8, 5.6), (3.3 * k, 5.6, 6.6)], mat, 16)
def bowl(m, mat, prof, wall=.7, y=0., inner='tar'):
    for r, a, b in prof: m.disc((8, y, 8), r, a, b, mat, 16, hollow=wall)
@thing('free', 3)
def relic_cup(m):
    G = 'gold'; cupbody(m, G); bowl(m, G, ((3.9, 6.5, 7.8), (4.2, 7.8, 10.4), (4, 10.4, 11.6))); m.disc(C8, 3.6, 6.6, 7, G, 8); m.disc(C8, 4.4, 11.5, 12.2, 'brass', 16, hollow=.8); m.disc(C8, 4.35, 7.5, 7.9, 'brass', 16, hollow=.5)
    for q in (-1, 1): handle(m, 8, q, [(3.9, 10.6), (5.4, 11.5), (6.9, 10.8), (6.9, 9), (5.6, 7.6), (3.6, 7.2)], .8, G); m.mid((8 + q * 7.2, 11, 8), (1, 1, 1), 'brass', (0, 0, 45))
    with m.at((8, 9.4, 3.75)):                                                        # the badger, walking, in relief
        m.disc((0, 0, .15), 1.95, -.15, .15, 'brass', 16, 'z', hollow=.3); m.mid((.1, .15, 0), (2, 1, .5), G); m.mid((-1.1, .1, -.1), (.9, .7, .5), G, (0, 0, 20)); m.mid((-1.2, .15, -.4), (.9, .2, .2), 'silver', (0, 0, 20)); [m.mid((x, -.6, 0), (.4, .7, .4), G) for x in (-.6, -.1, .6, 1)]; m.limb((1, .3, 0), (1.6, .5, 0), .4, G, .2)
    for i in range(8):
        if i == 6: continue
        a = TAU * i / 8 + .39; m.mid((8 + 4.15 * math.cos(a), 9.1, 8 + 4.15 * math.sin(a)), (.7, .7, .7), 'topaz', (0, -math.degrees(a), 45))
EXTRA['topaz'] = Mat('6A3A04 B87410 F0B030 FFE084 FFFBE0', facets(.3), .1, glow=6)
@thing('rest', 3)
def cup(m):
    """The prize of the three schools: silver with crystal, blue light inside, dragons for handles."""
    S = 'silver'; m.mats['crystal'] = Mat('4A8ACC 78B8EC B0E0FC E4F8FF FFFFFF', facets(.3), .3, 0, alpha=150, glow=9); cupbody(m, S, 1.1)
    bowl(m, S, ((4.1, 6.5, 7.6), (4.7, 12.6, 13.6)), .8); m.disc(C8, 3.7, 6.5, 7, S, 8); bowl(m, 'crystal', ((4.2, 7.5, 12.7),), .7); m.disc(C8, 3.3, 7, 11.8, 'blue', 8, glow=14)
    for i in range(8): a = TAU * i / 8; m.limb((8 + 4.25 * math.cos(a), 7.3, 8 + 4.25 * math.sin(a)), (8 + 4.6 * math.cos(a), 12.8, 8 + 4.6 * math.sin(a)), .55, S); m.mid((8 + 4.8 * math.cos(a), 13.9, 8 + 4.8 * math.sin(a)), (.8, 1.3, .6), S, (0, -math.degrees(a), 45))
    for q in (-1, 1):
        handle(m, 8, q, [(4.2, 7.6), (5.8, 8), (6.9, 9.6), (6.5, 11.6), (5.6, 12.4), (6, 13.8), (7.2, 14.6)], 1, S); m.mid((8 + q * 7.8, 14.7, 8), (1.8, 1, 1.1), S, (0, 0, q * -12)); m.limb((8 + q * 7, 15, 8), (8 + q * 6.1, 16.3, 8), .5, S, .2); m.mid((8 + q * 7.7, 15, 7.5), (.3, .3, .3), 'blue', glow=14)
        for i in range(4): m.limb((8 + q * (6.9 - .2 * i), 9.2 + i, 8), (8 + q * (8.7 - .5 * i), 9.9 + i * 1.2, 8 + .3), .6, S, .2, flat=.3)
@thing('rest', 2)
def goblet(m):
    """A rough wooden cup, big enough for a secret, full of blue fire."""
    W = Mat('2A1A12 46301E 6A4A2C 8E6A40 B8935C', woodgrain(.36)); m.mats['oak'] = W
    m.lathe(C8, [(4.4, 0, .8), (3.8, .8, 1.8), (2.4, 1.8, 2.8), (1.5, 2.8, 5), (2.1, 5, 6), (1.6, 6, 7), (2.6, 7, 7.8), (3.7, 7.8, 8.8)], 'oak', 8); bowl(m, 'oak', ((4.3, 8.6, 10), (4.7, 10, 13), (4.5, 13, 14.4)), .9); m.disc(C8, 3.8, 8.6, 9.2, 'oak', 8); m.disc(C8, 4.9, 12.2, 12.9, 'dull', 16, hollow=.5); m.disc(C8, 4.5, .1, .7, 'dull', 16, hollow=.4)
    for i in range(6): a = TAU * i / 6; x, z = math.cos(a), math.sin(a); m.path([(8 + 3.9 * x, .8, 8 + 3.9 * z), (8 + 1.9 * x, 3.2, 8 + 1.9 * z), (8 + 2.1 * x, 6, 8 + 2.1 * z), (8 + 4 * x, 8.8, 8 + 4 * z), (8 + 4.9 * x, 11, 8 + 4.9 * z)], .8, 'bark', .5)
    for i in range(8): a = TAU * i / 8 + .3; m.mid((8 + 4.75 * math.cos(a), 14.5, 8 + 4.75 * math.sin(a)), (.9, .8 + .5 * (i % 3), 1.3), 'oak', (0, -math.degrees(a), 0))
    m.disc(C8, 3.9, 12.6, 13, 'blue', 8, glow=14); flames(m, (8, 12.8, 8), 3.2, 9, 9, 'blue', 4)
# ================================================================ papers and books
def sheetbend(m, x0, x1, y0, y1, z, art=None, n=4, mat='paper', bow=.8):
    """A sheet of paper that bows a little: n strips."""
    h = (y1 - y0) / n
    for i in range(n):
        q = (i + .5) / n * 2 - 1; zz = z - bow * (1 - q * q); m.box((x0, y0 + h * i, zz - .14), (x1, y0 + h * (i + 1) + .05, zz + .14), mat, (math.degrees(math.atan2(2 * bow * q * 2 / n, h)) * .55, 0, 0), art=None if art is None else {'n': art.crop((0, round(art.height * (1 - (i + 1) / n)), art.width, round(art.height * (1 - i / n))))})
@thing('free', 3)
def letter(m):
    """Folded and closed with a domed seal, like the letters of the school."""
    m.box((2, 4.2, 7.6), (14, 11.8, 8.4), 'old', art={'s': words(36, 23, 'To the / one who / waits', '3A2A4C', 9)}); m.box((2.3, 4.5, 7.45), (13.7, 11.5, 7.7), 'paper')
    for q in (-1, 1): m.limb((8 - q * 5.9, 11.7, 7.35), (8 + q * .2, 7.5, 7.15), 1, 'paper', over=.2, flat=.3); m.limb((8 - q * 5.8, 4.4, 7.4), (8 - q * 1.4, 7.4, 7.3), .5, 'old', over=.1, flat=.4)
    for i in range(6): w = 5.4 - i * .92; m.box((8 - w, 11 - i * .62, 7.22 - i * .02), (8 + w, 11.7 - i * .62, 7.5), 'paper')
    seal(m, (8, 7.7, 7.15), 1.75)
@thing('free', 3)
def page(m):
    im = lines(33, 45, range(5, 42, 3), 7, '3A2C48', margin=3); d = ImageDraw.Draw(im); d.rectangle((14, 20, 31, 34), fill=(0, 0, 0, 0)); d.ellipse((17, 21, 28, 33), outline=(140, 40, 44, 255)); d.line((22, 19, 22, 35), fill=(140, 40, 44, 255)); d.line((16, 27, 29, 27), fill=(140, 40, 44, 255))
    with m.at((8, 8, 8), (0, 0, 7)):
        sheetbend(m, -5.5, 5.5, -7.5, 7.5, .3, im, 5); [m.box((-5.7, y, .1), (-5.2, y + h, .5), 'old', (0, 0, r)) for y, h, r in ((-6, 2.2, 8), (-2.6, 2.8, -6), (1, 2, 10), (4, 2.6, -8))]
        m.mid((4.9, 6.9, -.1), (1.9, 1.7, .25), 'old', (0, 0, 45))
@thing('wall', 2)
def decree(m):
    body = words(52, 34, 'DECREE/NUMBER/ONE', '4A1430', 10)
    full = Image.new('RGBA', (52, 64)); full.paste(body, (0, 4)); full.paste(lines(52, 22, range(1, 20, 4), 5, '4A3444', margin=5), (0, 36))
    m.box((-.5, -3, 7.2), (16.5, 19, 7.9), 'ebony'); m.box((.8, -1.4, 6.9), (15.2, 17.4, 7.3), 'pink'); m.box((1.5, -.6, 6.7), (14.5, 16.6, 7), 'paper', art={'n': full})
    for a, b in (((-1, -3.2), (-1, 19.2)), ((17, -3.2), (17, 19.2)), ((-1, -3.4), (17, -3.4)), ((-1, 19.4), (17, 19.4))): m.limb((*a, 7.1), (*b, 7.1), 1.5, 'gold', over=.3); m.limb((*a, 6.5), (*b, 6.5), .6, 'brass', over=.4)
    for x in (-1, 17):
        for y in (-3.4, 19.4): m.disc((x, y, 7), 1.5, -.8, .8, 'gold', 8, 'z'); m.ball((x, y, 6), .7, 'brass', 8, 3)
    with m.at((8, 21, 6.9)): m.path([(-4.5, 0, 0), (-2.6, 1.5, 0), (0, .6, 0), (2.6, 1.5, 0), (4.5, 0, 0)], 1.1, 'gold', flat=.6); m.ball((0, 1.3, -.2), 1.1, 'pink', 8, 3)
    seal(m, (11.6, 1.6, 6.7), 1.5); m.limb((11, .6, 6.5), (10.4, -2.3, 6.6), 1, 'pink', flat=.25); m.limb((12.2, .6, 6.5), (12.9, -2.1, 6.6), 1, 'pink', flat=.25)
@thing('wall', 2)
def portrait(m):
    """A knight who does not like this wall."""
    def sky(c): q = np.stack([c.P[..., 0], c.P[..., 1] * 1.4, c.P[..., 2] * 0], -1); n = fbm(q, 5, 3)[..., None]; y = (c.v / c.h)[..., None]; return np.clip(rgb('6A5A78') * (1 - y) + rgb('B88A5A') * y + (n - .5) * 60, 0, 255) * .8
    m.box((1, -2, 7.1), (15, 18, 7.9), 'ebony', art={'n': sky})
    for a, b in (((.4, -2.8), (.4, 18.8)), ((15.6, -2.8), (15.6, 18.8)), ((.4, -2.6), (15.6, -2.6)), ((.4, 18.6), (15.6, 18.6))): m.limb((*a, 7), (*b, 7), 1.9, 'gold', over=.4, flat=.9); m.limb((*a, 6.2), (*b, 6.2), .8, 'brass', over=.5)
    for x in (.4, 15.6):
        for y in (-2.6, 18.6): m.disc((x, y, 6.8), 1.8, -.9, .9, 'gold', 8, 'z'); [m.limb((x, y, 5.9), (x + 1.7 * math.cos(a), y + 1.7 * math.sin(a), 6), .6, 'brass', .2, n=2) for a in (.78, 2.36, 3.93, 5.5)]
    m.mid((8, 20, 6.8), (5, 1.3, 1.2), 'gold'); m.ball((8, 20.8, 6.6), 1.2, 'gold', 8, 3)
    # the man himself stands out of the canvas
    m.box((3.4, -1.6, 6.3), (12.6, 5, 7.2), 'iron'); m.limb((3.6, 4.4, 6.6), (6, 6.4, 6.6), 2, 'iron'); m.limb((12.4, 4.4, 6.6), (10, 6.4, 6.6), 2, 'iron'); m.box((5, -1.6, 5.8), (11, 5.6, 6.5), 'silver'); m.box((7.6, -1.6, 5.6), (8.4, 5.6, 6), 'brass')
    for q in (-1, 1): m.disc((8 + q * 4, 4.6, 6.2), 1.9, -.5, .7, 'silver', 8, 'z')
    m.mid((8, 6.2, 6.3), (4.4, 1.2, 1.4), 'red2'); m.box((6, 6.6, 5.7), (10, 11.6, 7.2), 'skin'); m.box((7.5, 8, 5.1), (8.5, 9.9, 5.8), 'skin')
    for q in (-1, 1): m.mid((8 + q * 1.1, 9.8, 5.62), (.8, .5, .2), 'white'); m.mid((8 + q * 1.1, 9.75, 5.52), (.35, .45, .2), 'black'); m.mid((8 + q * 1.15, 10.5, 5.5), (1.4, .45, .4), 'ginger', (0, 0, q * 14)); m.limb((8 + q * .3, 7.9, 5.3), (8 + q * 2.6, 7.1, 5.5), .7, 'ginger', .3, n=2); m.mid((8 + q * 2.2, 9, 6.4), (.9, 4, 1.5), 'ginger')
    m.mid((8, 7.25, 5.6), (1.1, .3, .3), 'choc'); m.mid((8, 6.2, 5.6), (2, 1.6, .8), 'ginger'); m.mid((8, 12, 6.4), (5, 1.4, 1.9), 'ginger'); m.disc((8, 13, 6.5), 2.5, -.5, .9, 'silver', 8); m.limb((8, 13.6, 6.5), (10.6, 16.6, 6.6), 1.4, 'red2', .7, n=3)
@thing('rest', 3)
def diary(m):
    m.box((3, 0, 2), (13, .7, 14), 'black'); m.box((3.1, 2.9, 2.05), (12.9, 3.6, 13.95), 'black', (0, 0, 1.5)); m.limb((3, 1.8, 2), (3, 1.8, 14), 3.5, 'black', flat=.45, roll=90); m.box((3.6, .6, 2.5), (12.4, 3, 13.5), 'old', art={k: lambda c: np.repeat((130 + 70 * (np.floor(c.v * 6) % 2) + 20 * noise(c.P, 1, 3))[..., None], 3, -1) * (1, .88, .66) for k in 'nes'})
    for z in (4, 7.9, 12): m.mid((3, 1.9, z), (1.9, 3.8, .7), 'hide')
    for x, z in ((12.2, 2.9), (12.2, 13.1), (4.3, 2.9), (4.3, 13.1)): m.mid((x, 3.65, z), (1.9, .35, 1.9), 'brass'); m.mid((x, 3.9, z), (.7, .25, .7), 'gold', (0, 45, 0)); m.mid((x, 0, z), (1.9, .3, 1.9), 'brass')
    m.mid((8, 3.75, 8), (4.6, .2, 1.4), 'gold', art={'u': words(14, 5, 'TMR', '2A1404', 5).rotate(180)}); m.mid((12.8, 2, 8), (.7, 4.2, 1.8), 'hide'); m.mid((13.1, 2.2, 8), (.6, 1.4, 1.4), 'brass')
    m.disc((8.6, 3.72, 5), 1, 0, .12, 'tar', 8); m.limb((8.6, 3.78, 5), (10.4, 3.78, 3.6), .4, 'tar')
@thing('rest', 3)
def magazine(m):
    im = Image.new('RGBA', (30, 39), (236, 226, 190, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 29, 9), fill=(120, 60, 150, 255)); im.alpha_composite(words(30, 9, 'QUIBBLES', 'F8E68A', 6), (0, 0)); d.ellipse((7, 14, 22, 30), fill=(90, 170, 150, 255)); d.ellipse((10, 18, 13, 22), fill=(255, 255, 255, 255)); d.ellipse((16, 18, 19, 22), fill=(255, 255, 255, 255)); d.point([(11, 20), (17, 20)], fill=(20, 20, 30, 255)); d.line((11, 26, 18, 26), fill=(40, 60, 60, 255)); [d.line((14, 14, x, 10), fill=(230, 120, 60, 255)) for x in (8, 14, 21)]; d.rectangle((3, 33, 26, 34), fill=(200, 70, 90, 255)); d.rectangle((3, 36, 18, 36), fill=(90, 80, 100, 255))      # upside down for whoever finds it
    with m.at((8, 0, 8), (0, 24, 0)):
        for i, r in enumerate((0, 2.5, 5)): m.box((-5, .1 + i * .32, -6.5), (5, .4 + i * .32, 6.5), 'paper', (0, 0, r * .5), (-5, 0, 0))
        m.box((-5, 1.1, -6.5), (0, 1.35, 6.5), 'paper', (0, 0, 4), (-5, 1.1, 0), art={'u': im.crop((0, 0, 15, 39))}); m.box((0, 1.45, -6.5), (5, 1.7, 6.5), 'paper', (0, 0, 14), (0, 1.5, 0), art={'u': im.crop((15, 0, 30, 39))})
@thing('rest', 3)
def list_(m):
    im = words(30, 48, 'Diary/Ring/Locket/Cup/Diadem/Snake/ ', '3A2A4C', 7); d = ImageDraw.Draw(im); [d.line([(2, y), (4, y + 2), (8, y - 3)], fill=(60, 110, 60, 255)) for y in (4, 11)]; [d.line([(5, 43 + i), (25, 43 - i)], fill=(40, 20, 40, 255)) for i in (-1, 0, 1)]
    im = im.rotate(180)
    with m.at((8, 0, 8), (0, -12, 0)):
        for i in range(5): z = -6.4 + i * 2.56; h = (.1, .35, .5, .35, .15)[i]; m.box((-5, h, z), (5, h + .25, z + 2.6), 'paper', ((-5, -3, 0, 4, 5)[i], 0, 0), art={'u': im.crop((0, round(i * 48 / 5), 30, round((i + 1) * 48 / 5)))})
        m.disc((0, 1.05, -7), 1, -5.5, 5.5, 'paper', 8, 'x'); m.disc((0, 1.05, -7), .5, -5.7, 5.7, 'old', 4, 'x'); m.disc((0, .8, 7), .8, -5.5, 5.5, 'paper', 8, 'x')
        m.limb((6.4, .5, -3), (8, 1, 5), .35, 'pale'); m.limb((6.3, .5, -4), (6.4, .6, -3), .3, 'dull', .1)
        for q in (-1, 1): m.limb((7.3, .8, 1), (8 + q * .9, 1.1, 5.6), 1.1, 'white', .6, n=3, flat=.2)

# ================================================================ small finds
@thing('rest', 3)
def handmirror(m):
    m.mats['glass2'] = Mat('5A7C98 86AAC0 B4D2DE DEF0F4 FFFFFF', lambda c: .3 * (np.abs((c.P[..., 0] + c.P[..., 2] * .7) % 6 - 2) < .6) - .1, 0, .3, glow=2)
    with m.at((8, .8, 8), (0, 30, 0)):
        m.disc((0, 0, -3.2), 4.7, -.6, .5, 'silver', 16); m.disc((0, 0, -3.2), 4.9, .3, .9, 'silver', 16, hollow=.9); m.disc((0, 0, -3.2), 4, .45, .62, 'glass2', 16)
        for i in range(12): a = TAU * i / 12; m.mid((4.75 * math.cos(a), .85, -3.2 + 4.75 * math.sin(a)), (.7, .4, .7), 'silver', (0, 45 - math.degrees(a), 0))
        m.path([(0, .1, 1.2), (0, .2, 3), (0, .1, 5.5), (0, .1, 7.8)], 1.2, 'silver', .9); m.mid((0, .2, 2), (2.1, .9, .9), 'silver', (0, 45, 0)); m.ball((0, .1, 8.3), .8, 'silver', 8, 3)
        m.path([(-3.2, .68, -5), (-1, .68, -3.4), (-.6, .68, -1.6), (2.2, .68, -.6)], .22, 'ink'); m.limb((-1, .68, -3.4), (2.6, .68, -5.2), .2, 'ink')
@thing('rest', 1.5)
def puddle(m):
    for x, z, r, h in ((6, 8, 5.4, .22), (11, 10, 4, .26), (3, 4.6, 2.8, .2), (12.6, 4.4, 2, .18), (8.4, 13.4, 2.6, .2)): m.disc((x, 0, z), r, 0, h, 'water', 16)
    for x, z, a in ((15.6, 5.2, 24), (17.4, 9, 18), (20.6, 6.6, 30), (22.4, 11, 22)):                  # somebody stepped in it and walked away
        with m.at((x, 0, z), (0, a, 0)): m.box((-.8, 0, -.8), (.8, .14, .5), 'water'); m.box((-.9, 0, -2.4), (.9, .13, -1), 'water')
    for i, (x, z) in enumerate(((1, 9), (0, 12.6), (14, 14.6), (4, 14), (9.6, 2))): m.disc((x, 0, z), .5 + .1 * i, 0, .2, 'water', 8)
@thing('wall', 2)
def writing(m):
    m.mats['wet'] = Mat('16303A 24505C 3E7C88 78B8BC C8F0EC', liquid(.1), .2, 0, alpha=235); m.mats['none'] = Mat('000000', flatpaint(), 0, 0, alpha=0); R = np.random.default_rng(4)
    T = ['THE WALLS', 'REMEMBER', 'WHO BUILT', 'THEM']; f = ImageFont.load_default(9); n = 0
    for row, t in enumerate(T):                                                         # thick wet strokes: runs of dots become bars that stand out from the wall
        im = Image.new('1', (52, 12)); d = ImageDraw.Draw(im); d.fontmode = '1'; w = d.textlength(t, font=f); d.text((0, 0), t, font=f, fill=1); a = np.array(im); k = .8; x0 = 8 + w * k / 2; y0 = 24 - row * 9
        for y in range(12):
            x = 0
            while x < 52:
                if not a[y, x]: x += 1; continue
                e = x
                while e < 52 and a[y, e]: e += 1
                j = .12 * math.sin(x * .9 + row); m.box((x0 - e * k, y0 - (y + 1) * k + j - .05, 7.35), (x0 - x * k, y0 - y * k + j + .05, 7.99), 'wet', faces='nud' if e - x > 3 else 'nudew')
                if y > 7 and (y == 11 or not a[y + 1, x]) and R.random() < .32: l = 1 + 3.4 * R.random(); m.box((x0 - x * k - .55, y0 - (y + 1) * k - l, 7.55), (x0 - x * k - .15, y0 - (y + 1) * k, 7.99), 'wet', faces='newd')
                x = e; n += 1
@thing('rest', 3)
def shoe(m):
    m.mats['canvas'] = Mat('5A7A8A 86A8B4 B2CED4 DCECEC FFFFFF', cloth(.1))
    with m.at((8, 0, 8), (0, 0, 0)), m.at((0, .4, 0), (0, 28, 0)):
        m.box((-2.3, -.4, -6), (2.3, .5, 6), 'white'); m.disc((0, 0, -5.2), 2.3, -.4, .5, 'white', 8); m.box((-2.1, .4, 0), (2.1, 3.4, 5.6), 'canvas'); m.box((-2.1, .4, -5), (2.1, 2, 0.4), 'canvas'); m.disc((0, 0, -4.8), 2.15, .4, 1.9, 'white', 8); m.box((-1.9, 1.9, -3.4), (1.9, 2.9, 1), 'canvas', (-16, 0, 0))
        m.box((-1.4, 3, .2), (1.4, 4.2, 5), 'black'); m.box((-1, 2.3, -3.6), (1, 4.8, -2.8), 'canvas', (-62, 0, 0)); m.box((-2.2, 3.2, 3), (2.2, 4.6, 5.7), 'canvas')
        for i in range(4): z = -2.8 + i * 1.05; y = 2.65 + i * .36; m.limb((-1.3, y, z), (1.3, y + .1, z + .5), .35, 'yellow'); [m.mid((q * 1.5, y, z), (.45, .3, .45), 'silver') for q in (-1, 1)]
        for q in (-1, 1): m.path([(0, 4.1, .8), (q * 1.5, 4.9, .4), (q * 2.5, 4, -.3), (q * 2.9, 1.4, -1)], .3, 'yellow')
        for i in range(5): a = TAU * i / 5; m.mid((2.15, 2 + .8 * math.cos(a), 2.6 + .8 * math.sin(a)), (.2, .6, .6), 'yellow', (0, 0, 0))
@thing('rest', 3)
def earring(m):
    with m.at((8, 2.1, 8), (78, 0, 35)):
        m.ball((0, 0, 0), 2.6, 'radish', 8, 6, 1.1); m.path([(0, -2.5, 0), (.2, -4, 0), (-.2, -5.4, .2)], .8, 'radish', .2); m.disc((0, 2.6, 0), .9, 0, .5, 'stem', 8)
        for i, a in enumerate((-50, -20, 12, 45)): r = math.radians(a); leafy(m, (0, 2.8, 0), (4.2 * math.sin(r), 2.8 + 3.8 * math.cos(r), .5 * (i % 2)), 1.8)
        m.path([(0, 3, -.6), (-.8, 5.2, -1), (-2.2, 6.3, -1), (-3, 5.2, -1), (-2.4, 4.2, -1)], .35, 'brass')
@thing('rest', 3)
def ring_cloth(m):
    m.mats['gold'] = EXTRA['oldgold']; m.mats['velvet'] = Mat('280A1C 46142E 6C2444 8E3C5C B87088', cloth(.16, 2.3))
    for x, z, a, h in ((8, 8, 0, .5), (8, 8, 45, .4), (4, 6, 20, .9), (11.6, 11, -15, 1), (5.4, 12, 60, .8)): m.mid((x, h / 2, z), (11 if h < .7 else 5, h, 11 if h < .7 else 3), 'velvet', (0, a, 0))
    with m.at((8, 3.6, 8), (-26, 25, 0)):
        n = 14
        for i in range(n):
            if i == 9: continue                                                       # the gold is split here
            a = TAU * i / n; b = TAU * (i + 1) / n; m.limb((3 * math.cos(a), 3 * math.sin(a), 0), (3 * math.cos(b), 3 * math.sin(b), 0), 1.05, 'gold', over=.12, flat=.8)
        m.mid((2.3, -2.5, -.3), (.5, 1.6, .5), 'gold', (0, 0, 20)); m.disc((0, 3.3, 0), 1.9, -.3, .5, 'gold', 8); m.disc((0, 3.3, 0), 2, .4, 1.1, 'gold', 8, hollow=.5); [m.limb((1.6 * math.cos(a), 3.9, 1.6 * math.sin(a)), (1.3 * math.cos(a), 5.3, 1.3 * math.sin(a)), .5, 'gold', .2) for a in (.78, 2.36, 3.93, 5.5)]; m.disc((0, 3.3, 0), 1.3, .5, .62, 'tar', 8); m.path([(-1, 3.95, -.8), (.2, 3.95, 0), (-.3, 3.95, .6), (.8, 3.95, 1)], .2, 'black')
EXTRA['oldgold'] = Mat('33200E 5A3E18 8A662A B48E42 DCBC74', metal(.18), .2)
@thing('rest', 2)
def parcel(m):
    m.mats['brown'] = Mat('5A3E22 7E5A34 A47C4C C49E6C E0C296', paper(.14)); m.box((2.6, 0, 4), (13.4, 5.6, 12), 'brown', art={'u': (lines(22, 16, range(8, 15, 3), 3, '3A2A4C', margin=9))})
    for q in (-1, 1): [m.limb((8 + q * 5.45, .3 + 2.5 * (1 + s_), 8), (8 + q * 5.45, 2.8, 8 + 0), .2, 'brown') for s_ in (-1, 1)]; m.box((8 + q * 5.4 - .2, 1.2, 5), (8 + q * 5.4 + .2, 4.2, 11), 'brown', (45, 0, 0))
    m.box((2.4, -.05, 7.6), (13.6, 5.8, 8.4), 'rope'); m.box((7.6, -.05, 3.8), (8.4, 5.8, 12.2), 'rope'); m.ball((8, 6, 8), .8, 'rope', 8, 3)
    for q in (-1, 1): m.path([(8, 6, 8), (8 + q * 1.8, 7.6, 7.4), (8 + q * 3.4, 7.2, 7), (8 + q * 2.6, 6.1, 7.4), (8, 6, 8)], .5, 'rope'); m.path([(8, 6, 8), (8 + q * 1.4, 6, 9.6), (8 + q * 2.4, 5.9, 11)], .45, 'rope')
    m.box((9.6, 5.6, 4.6), (12.8, 5.85, 6.8), 'paper', (0, 14, 0), art={'u': words(16, 10, 'for you', '3A2A4C', 6).rotate(180)})
@thing('rest', 2)
def candle(m):
    m.disc(C8, 4.8, 0, .6, 'brass', 16); m.disc(C8, 5.1, .5, 1.2, 'brass', 16, hollow=.7); m.disc(C8, 2.3, .6, 1.6, 'brass', 8); m.disc((13.2, 2, 8), 1.5, -.35, .35, 'brass', 8, 'z', hollow=.5)
    m.mats['tallow'] = Mat('B89868 D8C090 F0E0B8 FCF4DC FFFFFF', gloss(.14), .12, glow=3); m.disc(C8, 1.7, 1.4, 9.4, 'tallow', 8); m.disc(C8, 1.9, 8.8, 9.7, 'tallow', 8, hollow=.5)
    for a, l in ((.4, 3.5), (1.9, 5.4), (3.4, 2.6), (4.9, 4.4)): x, z = 8 + 1.75 * math.cos(a), 8 + 1.75 * math.sin(a); m.limb((x, 9.2, z), (x, 9.2 - l, z), .7, 'tallow'); m.ball((x, 9.1 - l, z), .5, 'tallow', 8, 3)
    m.disc(C8, 2.4, 1.5, 2, 'tallow', 8); m.limb((8, 9.3, 8), (8.1, 10.3, 8), .3, 'black'); flames(m, (8, 10, 8), 1.1, 3.6, 1)
@thing('rest', 2)
def scarf(m):
    m.mats.update(green=Mat('10301E 1C5032 2E7A4C 54A272 90CCA4', cloth(.1, .7)), grey=Mat('5A6068 868E98 B0B8C0 D4DAE0 F4F6F8', cloth(.08, .7))); R = np.random.default_rng(2)
    pts = [(.6, .6, 13), (4, 1, 13.4), (7.6, 1.9, 11.6), (9.4, 1.3, 7.4), (6.6, 2.1, 4.4), (3.2, 2.9, 6), (4.6, 3.7, 9.2), (8.4, 4, 9.4), (11.8, 2.5, 7.6), (13.6, 1, 4.2), (12.8, .6, .6)]; q = []
    for a, b in zip(pts, pts[1:]): q += [tuple(a[k] + (b[k] - a[k]) * t for k in range(3)) for t in (0, .5)]
    q.append(pts[-1])
    for i, (a, b) in enumerate(zip(q, q[1:])): m.limb(a, b, 3, 'green' if i % 4 < 2 else 'grey', over=.4, flat=.32, roll=90)
    for p, d in ((pts[0], (-1.6, .3)), (pts[-1], (-.2, -1.7))): [m.limb((p[0] + o * (d[1] != .3), .5, p[2] + o * (d[1] == .3)), (p[0] + o * (d[1] != .3) + d[0], .3, p[2] + o * (d[1] == .3) + d[1]), .4, 'grey') for o in (-1.1, -.4, .4, 1.1)]
@thing('rest', 2)
def bucket(m):
    for r, a, b in ((3.9, 0, 2), (4.3, 2, 5), (4.7, 5, 8), (5.1, 8, 10.4)): m.disc(C8, r, a, b, 'dull', 16, hollow=.7)
    m.disc(C8, 3.7, .2, .8, 'dull', 8); m.disc(C8, 5.4, 9.9, 10.7, 'iron', 16, hollow=.8); m.disc(C8, 4.55, 4.5, 5.1, 'iron', 16, hollow=.5); m.disc(C8, 4.4, 7.2, 7.5, 'water', 16); m.ball((9.4, 7.8, 7), 1.2, 'foam', 8, 3); m.ball((6.6, 7.7, 9), .9, 'foam', 8, 3)
    for q in (-1, 1): m.disc((8 + q * 5.2, 9.2, 8), 1, -.4, .4, 'iron', 8, 'x')
    m.path([(2.6, 9.2, 8), (2.4, 7, 4.6), (4.4, 5.3, 2.3), (8, 4.8, 1.6), (11.6, 5.3, 2.3), (13.6, 7, 4.6), (13.4, 9.2, 8)], .5, 'iron'); m.limb((6.4, 4.8, 1.6), (9.6, 4.8, 1.6), 1.1, 'wood')
    m.limb((4.5, 2, 15.4), (12, 15, 9), .9, 'pale'); m.box((9, 10.6, 3.6), (12.4, 11.2, 8.4), 'sackcloth', (0, 12, -8)); m.box((11.9, 7.4, 4), (12.6, 11, 8), 'sackcloth', (0, 12, 8))
@thing('rest', 3, cat=Mat('1E1A18 38302A 5C4E40 86725A B49C7C', lambda c: .3 * np.sin(c.P[..., 2] * 2.6 + 1.4 * noise(c.P, 2, 3)) + .12 * (noise(c.P, .8, 2) - .5)), chest=Mat('A8967C CCBCA0 EADFC8 FFFAEC', strands(.16, .7)), eye=Mat('4A7A10 9ACC28 E0F06A', flatpaint(.1), 0, 0, glow=7))
def cat(m):
    """She sits with her tail round her feet and looks straight at you."""
    m.limb((8, 2, 11), (8, 6.4, 8.6), 5.4, 'cat', 4.4, n=3); m.limb((8, 5, 8.8), (8, 9.4, 6.4), 4.2, 'cat', 3.3, n=3); m.limb((8, 4, 6.2), (8, 8.6, 4.9), 2.6, 'chest', 2.1, n=3)
    for q in (-1, 1): m.ball((8 + q * 2.6, 2.3, 10.6), 2.2, 'cat', 8, 4); m.limb((8 + q * 1.2, 6.6, 5.9), (8 + q * 1.3, .6, 5), 1.5, 'cat', 1.2, n=3); m.mid((8 + q * 1.3, .45, 4.5), (1.5, .9, 2), 'chest'); m.mid((8 + q * 2.9, .5, 7.8), (1.7, 1, 3.4), 'cat')
    m.path([(8, 1.2, 13.2), (11.4, .8, 13.4), (13.6, .7, 10.6), (13.2, .7, 7), (10.8, .8, 4.2), (8.4, .9, 3.2)], 1.5, 'cat', 1)
    with m.at((8, 11.2, 5.4), (0, -8, 6)):
        m.ball((0, 0, 0), 2.7, 'cat', 8, 5, .9); m.mid((0, -.7, -2.2), (2.1, 1.3, 1.3), 'chest'); m.mid((0, -.25, -2.95), (.7, .45, .4), 'pink'); m.mid((0, -1.1, -2.9), (.9, .15, .2), 'black')
        for q in (-1, 1): m.limb((q * 1.5, 1.6, -.3), (q * 2.1, 4.2, -.1), 1.9, 'cat', .5, n=3, flat=.5); m.limb((q * 1.5, 1.7, -.7), (q * 1.95, 3.4, -.5), 1, 'pink', .3, n=2, flat=.3); m.mid((q * 1.15, .35, -2.45), (1.15, .85, .5), 'eye', (0, 0, q * 10)); m.mid((q * 1.1, .35, -2.72), (.3, .85, .2), 'black'); [m.limb((q * .8, -.7 + o * .3, -2.8), (q * 3.8, -.6 + o * .9, -2.5), .12, 'white') for o in (-1, 0, 1)]
# ================================================================ stones, doors, walls
def flowers(m, pts, seed=3):
    R = np.random.default_rng(seed)
    for i, (x, z) in enumerate(pts): a, l = R.random() * TAU, 2.2 + R.random(); x2, z2 = x + l * math.cos(a), z + l * math.sin(a); m.limb((x, .4, z), (x2, .8, z2), .35, 'stem'); leafy(m, (x, .4, z), (x + 1.6 * math.cos(a + .8), .8, z + 1.6 * math.sin(a + .8)), .9); rosette(m, (x2, .9, z2), 1.3, ('white', 'pink', 'yellow', 'navy')[i % 4], 'yellow', 6)
@thing('rest', 2)
def gravestone(m):
    m.box((1, 0, 6.4), (15, 1.6, 11), 'granite'); m.box((2.4, 1.4, 7), (13.6, 12, 10), 'granite', art={'n': words(34, 32, 'CORVIN/THALE', '23242A', 10)})
    for i in range(6): a = math.radians(15 + 30 * i); m.limb((8, 12, 8.5), (8 + 5.6 * math.cos(a), 12 + 4 * math.sin(a), 8.5), 3, 'granite', flat=.99 - .01 * i)
    m.disc((8, 13.1, 7), 1.6, -.2, .4, 'stone', 8, 'z', hollow=.4)
    for x, y, z, s in ((3, 1.6, 6.6, 2), (12.6, 1.5, 7, 1.6), (3.4, 14, 8, 1.8), (12.8, 11.8, 9.6, 2)): m.ball((x, y, z), s * .7, 'moss', 8, 3, .6)
    flowers(m, ((5, 3.4), (8, 2.6), (11, 3.8), (6.6, 4.8)))
@thing('rest', 2)
def memorial(m):
    m.box((-1, 0, 4), (17, 1.8, 12), 'granite'); m.box((.4, 1.8, 5), (15.6, 3, 11), 'granite'); im = Image.new('RGBA', (52, 62)); R = np.random.default_rng(8)
    for i in range(7): im.alpha_composite(words(52, 8, ['COLIN V', 'R. ALDER', 'N. TONK', 'MAE BRIGG', 'S. OAKES', 'F. W.', 'TOM LARK'][i], '2A2B30', 7), (0, 2 + i * 7))
    ImageDraw.Draw(im).rectangle((8, 53, 43, 54), fill=(42, 43, 48, 120)); m.box((1.4, 2.8, 6), (14.6, 20, 10), 'granite', art={'n': im}); m.box((.8, 20, 5.6), (15.2, 21.4, 10.4), 'granite'); m.limb((8, 21, 8), (8, 24, 8), 9, 'granite', 4, n=3, flat=.4)
    with m.at((8, 23, 5.9)): [m.limb((0, 0, 0), (1.7 * math.cos(a), 1.7 * math.sin(a), 0), .7, 'brass', .2, n=2) for a in (TAU * i / 8 for i in range(8))]; m.disc((0, 0, 0), .8, -.4, .3, 'gold', 8, 'z')
    flowers(m, ((1, 2.6), (4, 1.8), (7.6, 2.4), (11, 1.6), (14.6, 2.6)), 5); m.disc((15.6, 1.8, 7), .9, 0, 2.2, 'cream', 8); flames(m, (15.6, 4, 7), .6, 1.8, 1); m.disc((.4, 1.8, 7), .8, 0, 1.4, 'cream', 8); flames(m, (.4, 3.2, 7), .6, 1.8, 1)
@thing('wall', 2)
def clock(m):
    im = Image.new('RGBA', (44, 44)); d = ImageDraw.Draw(im); [d.line([(22 + r * math.sin(a), 22 - r * math.cos(a)) for r in (15, 20)], fill=(44, 30, 40, 255), width=2 if i % 3 == 0 else 1) for i, a in enumerate(TAU * i / 12 for i in range(12))]
    m.disc((8, 9, 6.9), 7, -.6, 1, 'dark', 16, 'z'); m.disc((8, 9, 6.6), 7.4, -.9, .6, 'brass', 16, 'z', hollow=1.1); m.box((2.6, 3.6, 6.1), (13.4, 14.4, 6.35), 'paper', art={'n': im}); m.disc((8, 9, 6.25), 6.2, -.05, .2, 'paper', 16, 'z')
    m.limb((8, 9, 5.9), (11, 11.7, 5.9), .7, 'black', .3, n=2, over=.3); m.limb((8, 9, 5.7), (5.9, 13.6, 5.7), .5, 'black', .2, n=2, over=.3); m.disc((8, 9, 5.7), .7, -.25, .2, 'brass', 8, 'z'); m.path([(4.4, 8, 5.9), (4.2, 10, 5.9), (5.2, 11.6, 5.9)], .3, 'wax'); m.limb((4.1, 7.6, 5.9), (5.1, 8.6, 5.9), .3, 'wax')
    m.box((5, -5.6, 6.2), (11, 2.6, 8), 'dark'); m.box((5.6, -5, 6), (10.4, 1.6, 6.3), 'black'); m.limb((8, 1.6, 5.8), (9, -3, 5.8), .35, 'brass'); m.disc((9, -3.4, 5.8), 1.3, -.2, .3, 'gold', 8, 'z'); m.limb((8, 16, 7), (8, 18.4, 7.2), 5, 'dark', 2, n=3, flat=.4); m.ball((8, 18.6, 7), .9, 'brass', 8, 3); m.limb((5, -5.8, 7), (11, -5.8, 7), 1.2, 'dark')
@thing('wall', 2)
def window(m):
    m.mats['pane'] = Mat('8CB0C8 B0D0DE D6ECF0 F4FCFC FFFFFF', glassy(), .3, 0, alpha=70, jitter=0, glow=4)
    for a, b in (((-2, -5), (-2, 21)), ((18, -5), (18, 21)), ((-2, -5), (18, -5)), ((-2, 21), (18, 21))): m.limb((*a, 7), (*b, 7), 1.9, 'stone', over=.9)
    m.box((-3.6, -7.2, 4.8), (19.6, -5.6, 8), 'stone'); m.box((-1, -4, 7.5), (17, 20, 7.95), 'night')
    for hinge, q, ang in ((-1, 1, 14), (17, -1, -62)):                                # one wing is open
        with m.at((hinge, 0, 6.6), (0, ang, 0)):
            for a, b in (((.4, -4), (.4, 20)), ((8.6, -4), (8.6, 20)), ((.4, -4), (8.6, -4)), ((.4, 20), (8.6, 20))): m.limb((q * a[0], a[1], 0), (q * b[0], b[1], 0), .9, 'dark', over=.3)
            m.box((q * .6, -3.8, -.1), (q * 8.4, 19.8, .1), 'pane')
            for i in range(4): m.limb((q * .6, -4 + i * 8, 0), (q * 8.4, 4 + i * 8, 0) if i < 3 else (q * .6, 20, 0), .35, 'dull'); m.limb((q * .6, 4 + i * 8, 0), (q * 8.4, -4 + i * 8, 0), .35, 'dull') if i < 3 else None
            m.mid((q * 7.9, 8, -.7), (.8, 2.2, .7), 'brass')
@thing('rest', 2, .93)
def door(m):
    for i in range(5): x = .2 + i * 3.14; m.box((x, 0, 6.8 + .15 * (i % 2)), (x + 3.05, 29 + (0, 1.3, 1.9, 1.3, 0)[i], 9.2 - .15 * (i % 2)), 'wood')
    for y in (4, 15, 25):
        m.limb((.2, y, 6.5), (11.5, y, 6.5), 1.7, 'dull', 1.2, n=3, flat=.5); [m.limb((11.3, y, 6.5), (13.2, y + q * 1.5, 6.5), .9, 'dull', .3, n=2, flat=.5) for q in (-1, 1)]; [m.ball((x, y, 6), .5, 'iron', 8, 3) for x in (1.5, 4.5, 7.5, 10.5)]
    m.box((11.8, 10.4, 6.3), (14.8, 14.6, 6.9), 'dull'); m.disc((13.3, 12.6, 5.7), 1.5, -.3, .3, 'brass', 8, 'z', hollow=.5); m.box((13, 10.8, 6.2), (13.6, 11.9, 6.5), 'black')
    for x in (-.8, 16.5): m.box((x - .9, 0, 6), (x + .9, 29, 10), 'stone')
    for i in range(7): a = math.radians(12 + 26 * i); m.limb((7.85 + 9 * math.cos(a - .24), 28 + 3.4 * math.sin(a - .24), 8), (7.85 + 9 * math.cos(a + .24), 28 + 3.4 * math.sin(a + .24), 8), 1.5, 'stone', flat=2.4)
# The door that closes a whole arch of the corridor, in three models that PropRenderer puts together: the carved screen "gate" and two leaves that turn in it. Measured in blocks:
# x from the middle, y from the floor, z from the middle of the wood. Both sides are finished, because one walks through it.
GATE, LEAF = 3., 1.5                                                                   # how much larger than an item each is drawn; the same numbers stand in PropRenderer
def metres(m, k): return m.at((8, -15.7, 8), k=16 / k)
@thing('free', 2.6)
def gate(m):
    m.mats['moon'] = Mat('2A3A78 4C6CB8 86A8E4 C8DCFA F4F8FF', facets(.2), .1, glow=9); W = .165
    with metres(m, GATE):
        for q in (-1, 1):
            m.box((q * 2.1, 0, -.24), (q * 2.5, 8, .24), 'dark'); m.box((q * 2.06, 0, -.3), (q * 2.5, .5, .3), 'ebony'); m.box((q * 2.06, 4.3, -.3), (q * 2.5, 4.9, .3), 'ebony')
            for z in (-.27, .27): m.box((q * 2.24, .7, z - .03), (q * 2.36, 4.1, z + .03), 'wood')
        m.box((-2.1, 4.34, -.25), (2.1, 4.8, .25), 'ebony')
        for i in range(9): x = -2.05 + i * 4.1 / 9; m.box((x + .01, 4.8, -.07 - .012 * (i % 2)), (x + 4.1 / 9 - .01, 8, .07 + .012 * (i % 2)), 'wood' if i % 2 else 'dark')
        for i in range(6): x = -1.5 + i * .5; m.box((x + .01, 8, -.07), (x + .49, 8.86, .07), 'dark' if i % 2 else 'wood')
        for z in (-.13, .13):
            for i in range(13): m.disc((-1.92 + i * .32, 4.57, z * 2), .055, -.03, .03, 'brass', 8, 'z')
            for q in (-1, 1):                                                          # two small pointed arches, a large one over them
                for x0, x1 in ((.08, 1.02), (1.08, 2.02)):
                    c, h = (x0 + x1) / 2, .5; m.path([(q * x0, 4.8, z), (q * x0, 5.35, z), (q * (x0 + .12), 5.72, z), (q * c, 6.05, z)], W * .7, 'ebony'); m.path([(q * x1, 4.8, z), (q * x1, 5.35, z), (q * (x1 - .12), 5.72, z), (q * c, 6.05, z)], W * .7, 'ebony')
                m.path([(q * 2.02, 5.4, z), (q * 1.95, 6.3, z), (q * 1.66, 7.2, z), (q * 1.1, 8, z), (q * .42, 8.5, z), (0, 8.74, z)], W, 'ebony')
            m.disc((0, 6.95, z), .74, -.05, .05, 'ebony', 16, 'z', hollow=.15); m.disc((0, 6.95, z * .8), .62, -.03, .03, 'moon', 16, 'z')
            m.path([(-.34, 6.98, z * 1.2), (-.17, 6.85, z * 1.2), (0, 6.81, z * 1.2), (.17, 6.85, z * 1.2), (.34, 6.98, z * 1.2)], .07, 'ebony'); [m.limb((x, 6.84 + abs(x) * .2, z * 1.2), (x * 1.35, 6.66 + abs(x) * .2, z * 1.2), .05, 'ebony') for x in (-.27, -.1, .1, .27)]   # an eye, asleep
def leaf_(m, q):
    """q 1: the hinge is at the left end, x from 0 to 2.05 in blocks."""
    X = lambda v: (v - 1.025) * q; H = 4.3
    with metres(m, LEAF):
        for i in range(5): x = .03 + i * .4; m.box((X(x), .04, -.07 - .01 * (i % 2)), (X(x + .39), H - .04, .07 + .01 * (i % 2)), ('wood', 'dark', 'wood', 'wood', 'dark')[i])
        for z in (-.11, .11):
            m.box((X(.02), .03, z - .035), (X(2.03), .42, z + .035), 'dark'); m.box((X(.02), H - .3, z - .035), (X(2.03), H - .03, z + .035), 'dark')
            for y in (.95, 2.95):                                                      # long hinges that end in a curl
                m.limb((X(.04), y, z * 1.15), (X(1.5), y, z * 1.15), .17, 'dull', .09, n=4, flat=.4)
                for o in (-1, 1): m.path([(X(1.2), y, z * 1.15), (X(1.45), y + o * .1, z * 1.15), (X(1.55), y + o * .24, z * 1.15), (X(1.42), y + o * .32, z * 1.15)], .07, 'dull', .05)
                m.path([(X(1.5), y, z * 1.15), (X(1.72), y, z * 1.15), (X(1.82), y + .01, z * 1.15)], .08, 'dull', .03); [m.ball((X(x), y, z * 1.5), .045, 'iron', 8, 3) for x in (.18, .55, .92)]
            m.box((X(1.68), 1.72, z * 1.1 - .03), (X(1.98), 2.3, z * 1.1 + .03), 'dull'); m.disc((X(1.83), 2, z * 1.7), .15, -.025, .025, 'brass', 12, 'z', hollow=.045); m.ball((X(1.83), 2.15, z * 1.5), .05, 'brass', 8, 3); m.box((X(1.8), 1.78, z * 1.35 - .02), (X(1.86), 1.88, z * 1.35 + .02), 'black')
            for i in range(5): m.ball((X(.22 + i * .4), .22, z * 1.35), .04, 'iron', 8, 3); m.ball((X(.22 + i * .4), H - .16, z * 1.35), .04, 'iron', 8, 3)
        m.box((X(-.02), .1, -.09), (X(.05), H - .1, .09), 'iron')
@thing('free', 1.5)
def gate_left(m): leaf_(m, 1)
@thing('free', 1.5)
def gate_right(m): leaf_(m, -1)
@thing('rest', 1.5)
def wardrobe(m):
    m.box((-1, 1.4, 3), (17, 29, 14), 'dark'); m.box((-2, 0, 2), (18, 1.8, 15), 'ebony'); m.box((-2, 28.6, 2), (18, 30.2, 15), 'ebony'); m.limb((8, 30, 3.5), (8, 31.9, 3.5), 12, 'ebony', 6, n=2, flat=.2)
    for q in (-1, 1):
        x = 8 + q * 4.4; m.box((x - 4.2, 2.4, 2.3), (x + 4.2, 28, 3.2), 'wood'); [m.box((x - 3, a, 1.9), (x + 3, b, 2.5), 'dark') for a, b in ((3.8, 13), (15, 26.6))]; [m.box((x - 2.2, a, 1.6), (x + 2.2, b, 2.1), 'wood') for a, b in ((4.8, 12), (16, 25.6))]
        m.ball((8 + q * 1.1, 14, 1.5), .7, 'brass', 8, 3); [m.mid((8 + q * 8.5, y, 2.4), (.8, 2.4, .8), 'brass') for y in (6, 24)]; m.path([(x - 1.2, 18, 1.5), (x, 20.8, 1.4), (x + 1.2, 18, 1.5)], .4, 'ebony'); m.disc((x, 22.6, 1.5), 1, -.2, .2, 'ebony', 8, 'z', hollow=.35); m.ball((8 + q * 8, .2, 3.6), 1.4, 'ebony', 8, 3)
    for i, h in enumerate((9, 11.4, 7.8)): m.limb((7.9, h, 2), (7.3 - i * .5, h + .2, 1.1), .5, 'tar', .2, n=2)      # fingers in the gap
@thing('rest', 2)
def trunk(m):
    m.box((0, .6, 3), (16, 8, 13), 'hide'); m.disc((8, 8, 8), 5, -7.9, 7.9, 'hide', 8, 'x'); [m.box((x, .3, 2.5), (x + 1.4, 8.4, 13.5), 'wood') for x in (1, 13.6)]; m.box((-.2, 7.4, 2.6), (16.2, 8.6, 13.4), 'brass')
    for x in (1.7, 14.3): m.disc((x, 8, 8), 5.5, -.7, .7, 'wood', 8, 'x')
    for x in (.3, 15.7):
        for z in (3.2, 12.8): m.mid((x, 1.2, z), (1.8, 2, 1.8), 'brass')
    m.box((6.6, 6, 2), (9.4, 9.6, 3), 'brass'); m.box((7.7, 6.6, 1.7), (8.3, 8, 2.2), 'black'); m.box((3.6, 2, 2.6), (12.4, 5.4, 3.1), 'hide', art={'n': words(26, 10, 'T. RIDDLE', 'E8D8A8', 6)})
    for x, y, w in ((3.4, 5.1, 2.4), (10.4, 1.9, 2.6), (5.2, 1.7, 1.6)): m.mid((x + w / 2, y, 2.55), (w, .9, .35), 'black', (0, 0, 8))        # rests of the paint over the name
@thing('rest', 1.5)
def shadow(m):
    """A boy's shadow on the floor. Its hand holds a wand."""
    m.mats['dusk'] = Mat('04030A 0A0814 120E20', flatpaint(), 0, 0)
    def b(*p, w=3, w2=None): m.limb(p[0], p[1], w, 'dusk', w2, n=3 if w2 else 1, flat=.02 if w > 3 else .03, roll=0, over=.2)
    f = lambda x, z: (x, .15, z); m.box((4.6, 0, 1), (11.4, .12, 12), 'dusk'); m.box((5.6, .02, 12), (7.8, .14, 24), 'dusk'); m.box((8.4, .02, 12), (10.6, .14, 24), 'dusk'); m.disc((8, .02, -3), 3.1, 0, .12, 'dusk', 16); m.box((7, .01, -.8), (9, .13, 1.4), 'dusk')
    m.box((2.2, .03, 1.4), (4.8, .15, 11), 'dusk', (0, 8, 0), (4.8, 0, 2)); m.box((11, .03, 1.6), (13.4, .15, 7), 'dusk', (0, -36, 0), (11, 0, 2)); m.box((13.4, .04, 3.4), (20, .16, 5.2), 'dusk', (0, 40, 0), (13.6, 0, 5)); m.box((17, .05, -4.6), (17.9, .17, 2), 'dusk', (0, -18, 0))
@thing('rest', 2)
def stove(m):
    m.disc(C8, 5.6, 2, 2.9, 'iron', 8); m.disc(C8, 5, 2.8, 12, 'dull', 8); m.disc(C8, 5.7, 11.6, 12.8, 'iron', 8); m.disc(C8, 3, 12.6, 13.2, 'dull', 8); m.disc((8, 0, 10), 1.5, 12.6, 28, 'dull', 8); [m.disc((8, 0, 10), 1.8, y, y + .8, 'iron', 8) for y in (17, 24)]
    for a in (45, 135, 225, 315): r = math.radians(a); m.path([(8 + 4 * math.cos(r), 2.6, 8 + 4 * math.sin(r)), (8 + 5.4 * math.cos(r), 1.4, 8 + 5.4 * math.sin(r)), (8 + 5.8 * math.cos(r), 0, 8 + 5.8 * math.sin(r))], 1.2, 'iron')
    m.box((4.8, 4, 2.4), (11.2, 10.4, 3.4), 'iron'); m.box((5.6, 4.8, 2.2), (10.4, 9.6, 2.7), 'ember'); [m.box((5.6, y, 1.9), (10.4, y + .6, 2.4), 'iron') for y in (5.8, 7, 8.2)]; m.limb((11.6, 7.6, 2.2), (11.6, 5.6, 1.6), .7, 'brass')
    for i, (x, z) in enumerate(((6.2, 1.4), (9.8, 1))): m.ball((x, .7, z), .8, 'black', 8, 3)
@thing('rest', 2)
def basin(m):
    m.disc(C8, 3.4, 0, 1, 'plate', 16); bowl(m, 'plate', ((4.6, 1, 2.4), (5.9, 2.4, 4), (6.9, 4, 6)), 1.2); m.disc(C8, 4.4, .9, 1.6, 'plate', 8); m.disc(C8, 7.4, 5.7, 6.4, 'plate', 16, hollow=1.3); m.disc(C8, 6.95, 4.7, 5, 'navy', 16, hollow=.3); m.disc(C8, 5.9, 4.4, 4.8, 'water', 16)
    with m.at((9, 5, 7), (0, 35, 0)): m.mats['shard'] = Mat('141022 241C3A 3E3460 685C94 A8A0D0', gloss(.3), .2, glow=4); m.limb((-2.4, 0, 0), (2.2, .3, 0), 2.6, 'shard', 1.4, n=2, flat=.25); m.limb((-2.4, .2, 1.1), (2, .5, .8), .5, 'silver')
    m.box((-.4, 5.9, 5), (2.6, 6.8, 11), 'white', (0, 0, 14)); m.box((-.9, 1.4, 5), (-.3, 6.4, 11), 'white', (0, 0, -6))
@thing('wall', 1.5, tintc=EXTRA['tintc'])
def face(m):
    """He looks out of the water, and out of the bell."""
    for r, d in ((7.6, .35), (6, .7), (4.6, 1.05)): m.disc((8, 8, 8), r, -d, 0, 'water', 16, 'z'); m.disc((8, 8, 8), r + .2, -d - .12, 0, 'icy', 16, 'z', hollow=.35)
    G = 'ghost'
    with m.at((8, 8, 7), (6, 0, 0)):
        for y, w, d in ((4.2, 3, 1.2), (3, 4, 1.8), (1.4, 4.4, 2.3), (-.2, 4.2, 2.5), (-1.8, 3.6, 2.4), (-3.2, 2.7, 2.1), (-4.3, 1.8, 1.6)): m.mid((0, y, -d / 2), (w * 1.3, 1.7, d), G); m.mid((0, y, -d / 2 - .3), (w * .8, 1.7, d), G)
        for q in (-1, 1): m.limb((q * .5, 1.5, -2.9), (q * 2.5, 2.3, -2.1), .9, G, .6); m.mid((q * 1.35, .6, -2.55), (1.5, .8, .5), 'black', (0, 0, q * 14)); m.mid((q * 1.3, .6, -2.85), (.65, .5, .2), 'eye', glow=14); m.mid((q * 2.1, -.9, -2.3), (1.1, 1, .7), G, (0, 0, q * 30)); m.mid((q * .35, -1.1, -2.98), (.22, .8, .2), 'black', (0, 0, -q * 12)); m.limb((q * 2.3, -1.6, -1.8), (q * 1.1, -4.2, -1.6), .6, 'black', .4)
        m.mid((0, -2.5, -2.72), (2.2, .32, .3), 'black'); m.mid((0, -.4, -2.75), (.7, 1.9, .5), G)
EXTRA['eye'] = Mat('7A0808 D01818 FF5A3A', flatpaint(.1), 0, 0, glow=14)
@thing('wall', 2)
def brick(m):
    """Loose: it stands out of the wall, and its mortar is fresh."""
    for a, b in (((1.2, 3.2), (14.8, 3.2)), ((1.2, 12.8), (14.8, 12.8)), ((1, 3), (1, 13)), ((15, 3), (15, 13))): m.limb((*a, 7.7), (*b, 7.7), .9, 'mortar', over=.3)
    m.box((1.9, 4, 5.2), (14.1, 12, 8), 'clay', (0, 3, -2)); [m.mid(p, s, 'clay', (10, 20, 30)) for p, s in (((2.2, 11.6, 5.4), (1.2, 1, 1)), ((13.6, 4.6, 5.4), (1.4, 1.2, 1)), ((9, 4.1, 5.3), (1.6, .7, .7)))]
    for x, y in ((3, 2.6), (6.4, 2.2), (11.2, 2.5)): m.mid((x, y, 7.2), (1, .6, 1), 'mortar', (0, 30, 20))
    m.path([(4, 10.6, 5.1), (5.6, 8.6, 5.1), (5, 7, 5.1)], .25, 'choc')
@thing('wall', 2)
def tap(m):
    S = 'silver'; m.disc((8, 9, 7.2), 2.6, -.5, .8, S, 8, 'z'); m.disc((8, 9, 6.6), 1.9, -.4, .4, 'brass', 8, 'z'); m.path([(8, 9, 7), (8, 9.3, 4.4), (8, 8.6, 1.6), (8, 6.6, .4), (8, 4.8, .2)], 1.8, S, 1.5); m.disc((8, 0, .2), 1.2, 4, 5, 'brass', 8); m.disc((8, 0, 4.6), 1, 9.8, 12, S, 8)
    for a in (45, 135): r = math.radians(a); m.limb((8 - 3 * math.cos(r), 12.4, 4.6 - 3 * math.sin(r)), (8 + 3 * math.cos(r), 12.4, 4.6 + 3 * math.sin(r)), .9, 'brass'); [m.ball((8 + q * 3.1 * math.cos(r), 12.4, 4.6 + q * 3.1 * math.sin(r)), .75, 'plate', 8, 3) for q in (-1, 1)]
    m.ball((8, 12.9, 4.6), .9, 'brass', 8, 3); m.path([(9.1, 8, 3.2), (9.2, 9.1, 2.7), (9.1, 9.3, 3.8), (9.2, 10.2, 4)], .35, 'moss'); m.mid((8, 3.5, .2), (.5, .9, .5), 'water')         # a small snake is scratched into its side
# ================================================================ furniture of scenes
@thing('rest', 2)
def brazier(m):
    bowl(m, 'dull', ((3.6, 6, 7.4), (5.2, 7.4, 9), (6.4, 9, 11)), 1); m.disc(C8, 3.4, 5.8, 6.6, 'dull', 8); m.disc(C8, 6.9, 10.6, 11.5, 'iron', 16, hollow=.9); m.disc(C8, 5.4, 8.6, 9.6, 'black', 8); R = np.random.default_rng(3)
    for i in range(12): a = TAU * R.random(); r = 4.6 * R.random() ** .5; m.mid((8 + r * math.cos(a), 9.9 + .5 * R.random(), 8 + r * math.sin(a)), (1.9, 1.4, 1.7), 'black', (R.random() * 60, R.random() * 90, 20))
    for i in range(3): a = TAU * i / 3 + .5; x, z = math.cos(a), math.sin(a); m.path([(8 + 6.4 * x, 10.6, 8 + 6.4 * z), (8 + 6.4 * x, 7, 8 + 6.4 * z), (8 + 3.4 * x, 4.4, 8 + 3.4 * z), (8 + 4.6 * x, 1.6, 8 + 4.6 * z), (8 + 6.4 * x, .5, 8 + 6.4 * z)], 1, 'iron'); m.ball((8 + 6.6 * x, .7, 8 + 6.6 * z), .9, 'iron', 8, 3); m.mid((8 + 6.6 * x, 11.9, 8 + 6.6 * z), (1, 1.6, 1), 'iron', (0, 30, 45))
    m.disc(C8, 3.6, 3.4, 4, 'iron', 8, hollow=.6)
@thing('rest', 1.5)
def cauldron(m):
    for r, a, b in ((5, 2, 3.2), (6.6, 3.2, 5), (7.5, 5, 9), (6.9, 9, 11)): m.disc(C8, r, a, b, 'dull', 16, hollow=1.3)
    m.disc(C8, 4.8, 1.8, 2.8, 'dull', 8); m.disc(C8, 7.9, 10.8, 12.2, 'iron', 16, hollow=1.5); m.disc(C8, 7.7, 6.6, 7.2, 'iron', 16, hollow=.5); m.mats['brew'] = Mat('2A4A3A 4E7A62 86B49A C4E4CC F4FFF4', liquid(.3), 0, .5, glow=8); m.disc(C8, 6.2, 9.4, 10, 'brew', 8); [m.ball((x, 10, z), r, 'brew', 8, 3) for x, z, r in ((6, 6, 1.1), (10, 7, .8), (8.6, 10.6, 1.3), (5.2, 9.8, .6))]
    for i in range(3): a = TAU * i / 3 + .5; m.path([(8 + 4.4 * math.cos(a), 2.6, 8 + 4.4 * math.sin(a)), (8 + 6 * math.cos(a), 1.4, 8 + 6 * math.sin(a)), (8 + 6.2 * math.cos(a), 0, 8 + 6.2 * math.sin(a))], 1.5, 'iron', 1)
    for q in (-1, 1): m.disc((8 + q * 7.9, 9, 8), 1.5, -.4, .4, 'iron', 8, 'x', hollow=.5)
    for i in range(7): a = TAU * i / 7; r = math.cos(a * 3) * .5 + 1.4; x, z = 8 + 7.55 * math.cos(a), 8 + 7.55 * math.sin(a); m.mid((x, 8.1, z), (.3, 1, .9), 'silver', (45, -math.degrees(a), 0))
    m.limb((10, 9, 6), (15, 17.4, 3.4), .8, 'pale'); R = np.random.default_rng(1)
    for i in range(7): a = TAU * i / 7; m.limb((8 + 7 * math.cos(a), .5, 8 + 7 * math.sin(a)), (8 + 2.4 * math.cos(a + .5), .9, 8 + 2.4 * math.sin(a + .5)), 1.2, 'bark'); m.mid((8 + 3.4 * math.cos(a), .9, 8 + 3.4 * math.sin(a)), (1.3, .9, 1.3), 'ember', (20, 30 * i, 0))
@thing('free', 2)
def box(m):
    """A narrow box for one wand, its lid a little open."""
    m.mats['plum'] = Mat('2A1420 4A2436 6E3A52 94586E BC8498', paper(.1)); m.box((.4, 5.6, 5.4), (15.6, 8.6, 10.6), 'plum', faces='nswed'); m.box((.8, 6, 5.8), (15.2, 8.5, 10.2), 'navy')
    m.limb((2, 8.7, 8), (13.8, 8.7, 8), .6, 'pale', .35, n=4); m.limb((2, 8.7, 8), (5.4, 8.7, 8), .95, 'ebony', .7, n=2)
    with m.at((8, 10.3, 9.4), (-14, 0, 0)): m.box((-7.8, -.9, -3.6), (7.8, .9, 2.2), 'plum'); m.box((-7.9, -1, -3.7), (7.9, -.4, 2.3), 'gold'); m.box((-3, .8, -2.6), (3, 1.05, 1), 'paper', art={'u': words(14, 8, 'No. 7', '3A2A4C', 6).rotate(180)})
    m.box((6, 6.2, 5.15), (10, 8, 5.5), 'paper', art={'n': lines(10, 5, range(1, 4, 2), 2)})
@thing('rest', 2)
def drawer(m):
    """Filch's: marked twice."""
    m.box((0, 0, 4), (16, 9, 15), 'wood'); m.box((-.6, 8.8, 3.4), (16.6, 10, 15.4), 'dark'); m.box((.9, 1.2, 3.6), (15.1, 8, 4.2), 'ebony')
    with m.at((0, 0, -4.6)):
        m.box((1, 1.4, 4), (15, 7.8, 5.2), 'dark'); m.box((1.4, 1.4, 5), (2.4, 6.6, 12), 'wood'); m.box((13.6, 1.4, 5), (14.6, 6.6, 12), 'wood'); m.box((2, 1.4, 5), (14, 2.2, 12), 'wood'); m.box((3.4, 3, 3.6), (12.6, 6.6, 4.1), 'paper', art={'n': words(27, 11, 'DANGER', 'A02020', 5)}); m.path([(6, 2.6, 4), (6, 2.2, 3), (10, 2.2, 3), (10, 2.6, 4)], .6, 'brass'); m.box((3, 2.2, 6), (12, 5, 10.8), 'old', (0, 6, 0)); m.box((4, 5, 6.4), (11, 5.3, 10.6), 'paper', (4, -12, 0)); m.disc((12.4, 5, 8), 1.2, 0, 2.6, 'iron', 8, hollow=.4); m.limb((4, 5.4, 9), (8, 7.6, 7), .5, 'dull')
@thing('rest', 2)
def chest(m):
    m.box((0, .8, 3), (16, 7.6, 13), 'wood'); [m.box((0 - .1, y, 2.9), (16.1, y + .25, 13.1), 'ebony') for y in (3, 5.3)]
    for i in range(5): a = math.radians(18 + 36 * i); m.limb((0, 7.6 + 4 * math.sin(a), 8 + 4.2 * math.cos(a)), (16, 7.6 + 4 * math.sin(a), 8 + 4.2 * math.cos(a)), 2.7, 'wood', flat=.55, roll=math.degrees(-a) + 90)
    m.box((.2, 7.4, 3.4), (15.8, 10.4, 12.6), 'wood')
    for x in (2.6, 13.4):
        m.box((x - .9, .6, 2.6), (x + .9, 7.8, 13.4), 'dull')
        for i in range(6): a, b = math.radians(30 * i), math.radians(30 * i + 30); m.limb((x, 7.7 + 5.2 * math.sin(a), 8 + 5.3 * math.cos(a)), (x, 7.7 + 5.2 * math.sin(b), 8 + 5.3 * math.cos(b)), 1.8, 'dull', over=.1, flat=.35, roll=90)
    m.box((-.3, 6.9, 2.5), (16.3, 8, 13.5), 'dull'); m.box((6.4, 5, 2), (9.6, 9.4, 3), 'brass'); m.disc((8, 7.4, 1.8), .7, -.3, .3, 'black', 8, 'z'); m.box((7.75, 5.8, 1.6), (8.25, 7.2, 2.1), 'black'); [m.mid((x, .7, z), (2, 1.5, 2), 'dull') for x in (.7, 15.3) for z in (3.7, 12.3)]; [m.disc((x, 4.6, 8), 1.5, -.3, .3, 'iron', 8, 'x', hollow=.45) for x in (-.5, 16.5)]
@thing('free', 1.5)
def bell(m):
    m.mats['bronze'] = Mat('3A220E 6A4416 9C6C26 C89844 E8C474 FFF0B8', polish((8, 5, 8), .34, True, lambda a, y, r: (np.abs(y + 3.2) < .17) | (np.abs(y + 2.6) < .17) | (np.abs(y - 3.1) < .17) | (np.abs(y - 3.7) < .17) | (np.abs(y - 1.2 - .5 * np.sin(a * 8)) < .17)), 0, .8, jitter=0)
    m.spun(C8, [(7.5, 0), (7.55, .7), (6.5, 2), (5.7, 4), (5.25, 6.6), (4.95, 9), (4.3, 10.7), (2.9, 11.9), (.6, 12.3)], 'bronze', 16, .7, core=False); m.disc(C8, 4, 9.6, 10.4, 'bronze', 8); m.disc(C8, 1.7, 12, 13, 'brass', 8)
    for q in (-1, 1): m.path([(8 + q * .3, 12.8, 8), (8 + q * 1.7, 13.4, 8), (8 + q * 1.8, 15, 8), (8, 15.9, 8)], .9, 'brass')
    m.path([(8, 14.6, 5.2), (8, 15.2, 8), (8, 14.6, 10.8)], .8, 'dull'); m.limb((8, 10, 8), (8, 1, 8), .7, 'dull'); m.ball((8, .1, 8), 1.5, 'dull', 8, 4)
@thing('rest', 2)
def rope(m):
    """Coils round somebody who stands in them, tied in front."""
    for j, y in enumerate((1.2, 3.6, 6, 8.4, 10.8)):
        n = 12; r = 5.4 - .25 * abs(j - 2)
        for i in range(n): a, b = TAU * i / n, TAU * (i + 1) / n; m.limb((8 + r * math.cos(a), y + 2.4 * i / n, 8 + r * .8 * math.sin(a)), (8 + r * math.cos(b), y + 2.4 * (i + 1) / n, 8 + r * .8 * math.sin(b)), 1.35, 'rope', over=.15)
    m.ball((8, 7, 3), 1.7, 'rope', 8, 4)
    for q in (-1, 1): m.path([(8, 7, 2.8), (8 + q * 2.6, 9.2, 1.8), (8 + q * 4, 7.4, 1.6), (8 + q * 2.2, 6, 2.2), (8, 7, 2.8)], .9, 'rope'); m.path([(8, 6.6, 2.6), (8 + q * 1.4, 4, 1.9), (8 + q * 2, 1, 2.2)], .9, 'rope'); [m.limb((8 + q * 2, 1, 2.2), (8 + q * 2 + o, -.0, 2 + o * .4), .3, 'rope') for o in (-.5, 0, .5)]
@thing('rest', 1.5)
def vine(m):
    m.mats['vine'] = Mat('16281A 26452A 3E6A3C 62904E 98BC74', strands(.24, 1)); R = np.random.default_rng(6)
    for i, (x, z, h) in enumerate(((8, 8, 15), (3.6, 6, 10), (12.4, 10, 11.6), (6, 12.4, 8), (11, 4, 7.4))):
        s = 1 if i % 2 else -1; P = [(x + s * 1.7 * math.sin(t * 5 + i) * (.4 + t), h * t * (1.25 - .35 * t), z + 1.3 * math.cos(t * 4 + i) * (.4 + t)) for t in np.linspace(0, 1, 7)]; m.path(P, 1.9 if i == 0 else 1.5, 'vine', .6); e = P[-1]; m.path([e, (e[0] + s * 1.5, e[1] + .6, e[2]), (e[0] + s * 2, e[1] - .6, e[2] - .4), (e[0] + s * 1.1, e[1] - 1.1, e[2] - .4)], .5, 'vine', .25)
        for p in P[1:-1]: a = R.random() * TAU; leafy(m, p, (p[0] + 2.6 * math.cos(a), p[1] + .9, p[2] + 2.6 * math.sin(a)), 1.9); m.limb(p, (p[0] - 1.3 * math.cos(a), p[1] + .5, p[2] - 1.3 * math.sin(a)), .45, 'wax', .1)
    for i in range(6): a = TAU * i / 6; m.path([(8, .5, 8), (8 + 4 * math.cos(a), .9, 8 + 4 * math.sin(a)), (8 + 7.6 * math.cos(a + .2), .3, 8 + 7.6 * math.sin(a + .2))], 1.5, 'vine', .5)
@thing('free', 1.5)
def web(m):
    m.mats['silk'] = Mat('8E98A8 B8C2CE DDE4EA FFFFFF', flatpaint(.15), .1, 0, glow=2); n = 9; R = np.random.default_rng(5); D = [(TAU * i / n + .12 * R.random(), 9.6 + 2 * R.random()) for i in range(n)]
    for a, l in D: m.limb((8, 8, 8), (8 + l * math.cos(a), 8 + l * math.sin(a), 8 + R.random() - .5), .42, 'silk', .7)
    for q in (.2, .36, .53, .7, .88):
        for (a, l), (b, k) in zip(D, D[1:] + D[:1]): p, s = (8 + q * l * math.cos(a), 8 + q * l * math.sin(a)), (8 + q * k * math.cos(b), 8 + q * k * math.sin(b)); mid = ((p[0] + s[0]) / 2 * .93 + 8 * .07, (p[1] + s[1]) / 2 * .93 + 8 * .07); m.limb((*p, 8), (*mid, 8.2), .26, 'silk'); m.limb((*mid, 8.2), (*s, 8), .26, 'silk')
    m.limb((11.4, 9.6, 7.5), (12.6, 12.2, 7.5), 1.3, 'silk', .7, n=2); m.ball((5, 5.4, 7.6), .9, 'silk', 8, 3); [m.ball((8 + r * math.cos(a), 8 + r * math.sin(a), 7.8), .28, 'water', 4, 3) for r, a in ((4, 1), (6, 2.2), (5, 4), (7, 5.4), (3, 3))]
@thing('rest', 1.5)
def ice(m):
    m.disc((8, 0, 8), 9, 0, 1.3, 'icy', 8); R = np.random.default_rng(7)
    for x, z, h, w, a, b in ((8, 8, 15, 4, 4, -5), (4.4, 7, 10, 3.2, -6, 16), (11.8, 9, 11, 3.4, 8, -17), (7, 12, 8, 3, 20, 6), (9.4, 4, 7.4, 2.8, -22, -6), (2.4, 11, 5, 2, 12, 24), (13.6, 5, 5.4, 2.2, -12, -24)):
        with m.at((x, .6, z), (a, R.random() * 90, b)): m.limb((0, 0, 0), (0, h * .7, 0), w, 'icy'); m.limb((0, h * .7, 0), (0, h, 0), w * .8, 'icy', .5, n=3)
    for i in range(6): a = TAU * i / 6 + .3; m.mid((8 + 7 * math.cos(a), 1.4, 8 + 7 * math.sin(a)), (2, 1, 1.5), 'white', (0, 50 * i, 8))
@thing('rest', 2)
def rail(m):
    """A piece of track, torn apart."""
    for i, x in enumerate((-8, -2.5, 3, 9.5, 15.5, 21)): m.box((x, 0, -1), (x + 2.8, 1.5, 17), 'dark', (0, (0, 4, -7, 11, -3, 2)[i], (0, 0, 6, -5, 0, 0)[i]))
    for z in (2.6, 13.4):
        for x0, x1, ry, rz in ((-10, 5.6, 0, 0), (9.6, 25, 7 if z < 5 else -5, 9 if z > 5 else 3)):
            with m.at((x0 if x0 < 0 else x1, 1.5, z), (0, ry, -rz if x0 > 0 else rz), about=(x0 if x0 < 0 else x1, 0, 0)): m.box((x0, 0, -1), (x1, .5, 1), 'iron'); m.box((x0, .5, -.35), (x1, 1.5, .35), 'dull'); m.box((x0, 1.4, -.6), (x1, 2.1, .6), 'iron')
        [m.mid((x + 1.4, 2, z + q * 1.3), (1, .7, .6), 'dull') for x in (-8, -2.5, 15.5, 21) for q in (-1, 1)]
    for i, (x, z) in enumerate(((6, 5), (8, 9), (7.4, 14), (6.8, 1))): m.mid((x, .5, z), (1.3, 1, 1.2), 'stone', (10, 40 * i, 20))
@thing('rest', 3)
def ingot(m):
    for i, (w, y0, y1) in enumerate(((3.9, 0, 1.4), (3.6, 1.4, 2.8), (3.2, 2.8, 4.2))): m.box((8 - w - 3.3, y0, 8 - w), (8 + w + 3.3, y1, 8 + w), 'gold')
    m.box((3.4, 4.05, 5.8), (12.6, 4.35, 10.2), 'brass'); m.box((3.9, 4.1, 6.3), (12.1, 4.45, 9.7), 'gold', art={'u': words(24, 10, 'GR 1', '6A3A0C', 8).rotate(180)}); m.mid((11.2, 4.5, 8), (1.1, .2, 1.1), 'brass', (0, 45, 0))
@thing('rest', 2)
def sack(m):
    S = 'sackcloth'; m.lathe(C8, [(5.4, 0, 1.6), (6.1, 1.6, 4.6), (5.6, 4.6, 6.8), (4.4, 6.8, 8.4), (2.9, 8.4, 9.4), (2, 9.4, 10.4)], S, 8); R = np.random.default_rng(2)
    for i in range(9): a = TAU * i / 9; x, z = math.cos(a), math.sin(a); m.path([(8 + 5.9 * x, 2, 8 + 5.9 * z), (8 + 5.4 * x, 6, 8 + 5.4 * z), (8 + 2.2 * x, 9.6, 8 + 2.2 * z)], 1, S, .7); m.limb((8 + 1.6 * x, 10, 8 + 1.6 * z), (8 + 3.4 * x, 12.6 + .6 * (i % 2), 8 + 3.4 * z), 1.9, S, 1.5, flat=.35)
    m.disc(C8, 2.5, 9.3, 10.2, 'rope', 8); m.path([(8, 9.8, 5.6), (7, 8.2, 4.4), (6.6, 6.4, 3.2)], .6, 'rope'); m.path([(8, 9.8, 5.6), (9.4, 8.6, 4.2), (9.2, 7, 2.9)], .6, 'rope')
    m.box((9, 2.6, 1.8), (12, 5.4, 2.4), 'red2', (0, -14, 8)); [m.limb((9.2 + i * .9, 2.4, 1.7), (9.3 + i * .9, 3, 1.6), .2, 'cream') for i in range(4)]
    for i, (x, z, r) in enumerate(((13.4, 2.4, 0), (14.6, 5, 20), (1.6, 2.6, 0), (3.6, .6, 30), (12, 1, 0))): m.disc((x, 0, z), 1.25, 0, .4, ('gold', 'silver')[i % 2], 8); m.disc((x, 0, z), .7, .4, .5, 'brass', 8)
    m.path([(14.6, .5, 8), (15.6, .5, 9), (15, .5, 10.4), (13.8, .5, 9.6)], .5, 'gold')
@thing('rest', 2)
def dish(m):
    """A silver plate under a roast, hot."""
    m.disc(C8, 4, 0, .5, 'silver', 16); m.disc(C8, 6.4, .4, .9, 'silver', 16); m.disc(C8, 7.3, .8, 1.3, 'silver', 16, hollow=1.3); [m.mid((8 + 7.1 * math.cos(a), 1.35, 8 + 7.1 * math.sin(a)), (.6, .3, .6), 'brass', (0, 45, 0)) for a in (TAU * i / 12 for i in range(12))]
    m.mats['roast'] = Mat('3A160A 6A2E12 A0501E CC7E38 F0B468', gloss(.34), .12); m.ball((8, 3.3, 8.6), 3.5, 'roast', 8, 5, .8); m.ball((8, 3.5, 5.8), 2.5, 'roast', 8, 4, .9)
    for q in (-1, 1): m.ball((8 + q * 2.9, 2.9, 9.8), 1.7, 'roast', 8, 4); m.limb((8 + q * 3.2, 3.2, 10.2), (8 + q * 4.2, 4.8, 12.6), 1.3, 'roast', .7, n=2); m.limb((8 + q * 4.1, 4.6, 12.4), (8 + q * 4.5, 5.4, 13.4), .8, 'cream'); m.limb((8 + q * 3.1, 3.6, 7), (8 + q * 4.2, 2.6, 4.8), 1, 'roast', .6, n=2)
    for i, a in enumerate((-.3, .4, 2.8, 3.5, 4.2, 5.2)): x, z = 8 + 5.3 * math.cos(a), 8 + 5.3 * math.sin(a); m.ball((x, 1.9, z), 1.15, ('straw', 'wax', 'yellow')[i % 3] if i % 3 else 'yellow', 8, 4, .9)
    for a in (.1, 3.1, 4.7, 5.6): x, z = 8 + 5 * math.cos(a), 8 + 5 * math.sin(a); leafy(m, (x, 1.4, z), (x + 1.8 * math.cos(a + 1), 2.1, z + 1.8 * math.sin(a + 1)), 1.5)
@thing('rest', 2)
def dummy(m):
    for a in (0, 90): r = math.radians(a); m.limb((8 - 6.4 * math.cos(r), .7, 8 - 6.4 * math.sin(r)), (8 + 6.4 * math.cos(r), .7, 8 + 6.4 * math.sin(r)), 1.4, 'dark')
    m.limb((8, .6, 8), (8, 9, 8), 1.5, 'wood'); m.limb((1, 15.6, 8), (15, 15.6, 8), 1.4, 'wood'); m.mats['bag'] = EXTRA['sackcloth']; m.lathe(C8, [(3, 8, 9.2), (4, 9.2, 12), (4.3, 12, 15.4), (3.6, 15.4, 17)], 'bag', 8); m.disc(C8, 4.2, 10.6, 11.4, 'rope', 8)
    for q in (-1, 1):
        m.limb((8 + q * 3.6, 15.6, 8), (8 + q * 6.4, 15.2, 8), 2.4, 'bag', 1.9, n=2); [m.limb((8 + q * 6.2, 15.2 + o * .5, 8 + p * .5), (8 + q * 8.3, 14.6 + o, 8 + p), .4, 'straw', .2) for o in (-1, 0, 1) for p in (-1, 1)]; m.disc((8 + q * 6.1, 15.2, 8), 1.15, -.35, .35, 'rope', 8, 'x')
    m.ball((8, 20, 8), 3.2, 'bag', 8, 5); m.disc((8, 0, 8), 2, 16.6, 17.4, 'rope', 8); [m.limb((8 + q * 1.2 - .5, 20.9 - .5, 4.85), (8 + q * 1.2 + .5, 20.9 + .5, 4.85), .3, 'black') for q in (-1, 1)]; [m.limb((8 + q * 1.2 - .5, 20.9 + .5, 4.85), (8 + q * 1.2 + .5, 20.9 - .5, 4.85), .3, 'black') for q in (-1, 1)]; m.path([(6.6, 18.8, 5), (8, 18.4, 4.7), (9.4, 18.8, 5)], .3, 'black')
    m.disc((8, 0, 8), 4.4, 21.8, 22.5, 'robe', 16); m.limb((8, 22.3, 8), (8.6, 27, 9), 4.6, 'robe', 1.4, n=4); m.limb((8.6, 26.6, 9), (10.6, 27.6, 10), 1.5, 'robe', .6)
    for r, c_ in ((2.8, 'paper'), (2, 'red2'), (1.1, 'paper'), (.5, 'red2')): m.disc((8, 13, 4), r, -.35 + r * .08, .6, c_, 8, 'z')
    m.box((9.6, 9.4, 4), (11.6, 11, 4.6), 'red2', (0, -20, 8))
    [m.limb((8 + 2.6 * math.cos(a), 8.3, 8 + 2.6 * math.sin(a)), (8 + 3.6 * math.cos(a), 6.2, 8 + 3.6 * math.sin(a)), .45, 'straw', .2) for a in (TAU * i / 9 for i in range(9))]
def pod(m, r, h): m.lathe(C8, [(r * .8, 0, 1), (r * .92, 1, h * .6), (r, h * .6, h)], 'clay', 8); m.disc(C8, r + .6, h - .4, h + 1, 'clay', 16, hollow=1.2); m.disc(C8, r, h - .2, h + .4, 'soil', 8)
@thing('rest', 2)
def flower(m):
    pod(m, 3.6, 4.2)
    for i, (dx, dz, h, r) in enumerate(((0, 0, 13, 3), (3, 1, 9.4, 2), (-2.6, 1.6, 8, 1.8))):
        m.path([(8 + dx * .2, 4, 8 + dz * .2), (8 + dx * .7, 4 + (h - 4) * .5, 8 + dz * .7), (8 + dx, h, 8 + dz)], .8, 'stem', .5); rosette(m, (8 + dx, h, 8 + dz), r, 'pink', 'yellow', 8); [leafy(m, (8 + dx * .6, 5.5 + j * 1.6, 8 + dz * .6), (8 + dx * .6 + 2.8 * math.cos(j * 2.4 + i), 6.4 + j * 1.7, 8 + dz * .6 + 2.8 * math.sin(j * 2.4 + i)), 1.6) for j in range(3)]
@thing('free', 2)
def bouquet(m):
    m.limb((8, 1, 8), (8, 9, 8), 3, 'paper', 8.4, n=5, flat=.9); m.limb((8, 1, 8), (8, 8.6, 8), 2.8, 'cream', 8, n=4, roll=45); m.disc(C8, 2.9, 3.6, 4.6, 'red2', 8)
    for q in (-1, 1): m.path([(8, 4.1, 5.2), (8 + q * 2.2, 5.4, 4.6), (8 + q * 2.8, 3.8, 4.5), (8, 4.1, 5.2)], .7, 'red2'); m.limb((8, 4, 5.1), (8 + q * 1.4, .8, 4.9), .8, 'red2', flat=.3)
    for i, (x, z, h, c_) in enumerate(((8, 8, 13.4, 'red2'), (4.8, 7, 11.6, 'pink'), (11.2, 7, 11.8, 'navy'), (6.4, 11, 12, 'white'), (10, 11, 11.6, 'yellow'), (8, 4.4, 11.4, 'white'), (11.8, 10, 10.6, 'pink'), (4.2, 10, 10.6, 'yellow'))): m.limb((8 + (x - 8) * .6, 7, 8 + (z - 8) * .6), (x, h, z), .5, 'stem'); rosette(m, (x, h, z), 1.9, c_, 'yellow' if c_ != 'yellow' else 'choc', 6)
    for i in range(8): a = TAU * i / 8 + .2; leafy(m, (8 + 3 * math.cos(a), 8.6, 8 + 3 * math.sin(a)), (8 + 6 * math.cos(a), 10.6 + (i % 2), 8 + 6 * math.sin(a)), 2)
@thing('rest', 3)
def bottle(m):
    """Clear glass; the colour of the scene stands in it to the shoulder."""
    m.lathe(C8, [(3.6, .7, 1.4), (4.3, 1.4, 5.8), (3.7, 5.8, 6.6)], 'tint', 8); m.lathe(C8, [(4.1, .3, 1.1), (4.9, 1.1, 7.2), (4.1, 7.2, 8.4), (2.7, 8.4, 9.4), (1.6, 9.4, 12.6)], 'glass', 8); m.disc(C8, 4.3, 0, .5, 'rim', 8); m.disc(C8, 2.2, 12.2, 13.1, 'rim', 16, hollow=.7); m.disc(C8, 1.4, 11.6, 14, 'pale', 8); m.disc(C8, 1.7, 13.6, 14.6, 'pale', 8); m.disc(C8, 1.9, 10, 10.6, 'rope', 8)
    m.box((5.6, 3, 2.9), (10.4, 6.4, 3.3), 'paper', art={'n': lines(14, 10, (3, 5, 7), 4, margin=2)}); [m.ball((8 + x, y, 8 + z), .35, 'rim', 4, 3) for x, y, z in ((2, 5.2, -2), (-1.6, 4, -2.4), (1, 2.6, 2.6), (-2.6, 5, 1))]
@thing('free', 3)
def potion(m):
    """Lupin's goblet, smoking."""
    cupbody(m, 'iron', .9, 1); bowl(m, 'iron', ((3.6, 7.5, 9), (4.2, 9, 12.6)), .8); m.disc(C8, 3.2, 7.5, 8.2, 'iron', 8); m.disc(C8, 4.5, 12.2, 13, 'silver', 16, hollow=.9); m.mats['wolf'] = Mat('16304E 285884 4C8CBC 8CC4E4 D8F4FF', liquid(.3), 0, .4, glow=6); m.disc(C8, 3.5, 11, 11.7, 'wolf', 8); [m.ball((8 + x, 11.8, 8 + z), r, 'wolf', 8, 3) for x, z, r in ((1.2, -1, .8), (-1.4, .6, 1), (.6, 1.8, .6))]
    m.mats['steam'] = Mat('A8C8DC D0E4F0 F4FCFF', flatpaint(.1), 0, 0, alpha=120, glow=8); m.path([(8, 12.2, 8), (9.2, 14, 8.6), (7.6, 16, 7.6), (8.8, 18.4, 8.2)], 1.6, 'steam', .5)
    with m.at((8, 10.6, 3.7)): m.disc((0, 0, .1), 1.2, -.2, .2, 'silver', 8, 'z')
@thing('free', 2)
def quaffle(m):
    c = (8, 8, 8); m.mats['hide2'] = Mat('5A1812 8E2C1E BC4630 DC6A48 F4A07C', lambda c_: polish(c, .3, False, lambda a, y, r: (np.abs(y) < .2) | (np.abs(r * np.cos(a)) < .2) | (np.abs(r * np.sin(a)) < .2), .15)(c_) + .1 * (fbm(c_.P, 1.6, 7) - .5), 0, .8, jitter=0); m.globe(c, 6.2, 'hide2', 16, 9)
    for p, t in (((0, 0), 0), ((0, 90), 0), ((0, 180), 0), ((0, 270), 0), ((90, 0), 1), ((-90, 0), 1)):      # a dent with a grip on each side
        with m.at(c, (0, p[1], 0)), m.at((0, 0, 0), (p[0], 0, 0)): m.disc((0, 0, -6.15), 1.9, -.16, .3, 'hide', 8, 'z', hollow=.5); m.disc((0, 0, -6.1), 1.5, -.05, .3, 'choc', 8, 'z'); m.path([(-1.6, 0, -6.2), (-.7, 0, -6.75), (.7, 0, -6.75), (1.6, 0, -6.2)], .75, 'hide', flat=.5)
@thing('free', 1.5)
def boat(m):
    """Lies along z, its bow with the lantern to the north."""
    L = [(-14, 1.2, 7), (-10, 4.4, 5.8), (-4, 6.6, 5), (4, 7.2, 4.6), (13, 7, 4.6), (22, 6.2, 5.2), (27, 5, 5.8)]
    for (z, w, h), (z2, w2, h2) in zip(L, L[1:]):
        for q in (-1, 1): [m.limb((8 + q * w * k, y * h / 5 - .4, z), (8 + q * w2 * k, y * h2 / 5 - .4, z2), 2.1, ('wood', 'dark', 'wood')[j], over=.3, flat=.42, roll=0) for j, (k, y) in enumerate(((.78, .9), (.92, 2.7), (1, 4.6)))]; m.limb((8 + q * (w + .1), h + .5, z), (8 + q * (w2 + .1), h2 + .5, z2), 1, 'ebony', over=.3)
        m.box((8 - min(w, w2) * .82 - .4, -.3, z), (8 + min(w, w2) * .82 + .4, .7, z2 + .1), 'dark')
    m.box((3.2, 0, 26.2), (12.8, 6.4, 27.6), 'dark'); [m.box((8 - w, 3.4, z), (8 + w, 4.4, z + 3.4), 'pale') for z, w in ((-3, 6.2), (8, 6.8), (18, 6.4))]
    m.path([(8, 2, -13.6), (8, 7, -15), (8, 13, -14.6), (8, 16, -12.6)], 1.3, 'ebony', .9); m.limb((8, 15.6, -12.6), (8, 14, -11), .6, 'dull')
    m.disc((8, 0, -10.6), 1.9, 13.4, 14.1, 'brass', 8); m.disc((8, 0, -10.6), 1.3, 9.8, 13.5, 'flame', 8); [m.limb((8 + 1.5 * math.cos(a), 9.4, -10.6 + 1.5 * math.sin(a)), (8 + 1.5 * math.cos(a), 13.6, -10.6 + 1.5 * math.sin(a)), .4, 'brass') for a in (.78, 2.36, 3.93, 5.5)]; m.disc((8, 0, -10.6), 1.9, 9, 9.7, 'brass', 8); m.disc((8, 0, -10.6), 1.1, 14, 14.9, 'brass', 8)
@thing('wall', 2)
def doorlamp(m):
    """A lantern on an arm: here one can go through."""
    m.box((6.6, 9, 7.2), (9.4, 15, 8), 'dull'); m.path([(8, 13.8, 7.4), (8, 14.8, 4.6), (8, 14, 2.4)], .8, 'dull'); m.limb((8, 9.8, 7.4), (8, 13.8, 4.2), .6, 'dull'); c = (8, 0, 2.4); m.disc(c, .5, 11.6, 14, 'dull', 4); m.disc(c, 1.3, 11, 11.8, 'brass', 8); m.disc(c, 2.7, 10, 11, 'brass', 8); m.disc(c, 2.9, 3.2, 4.2, 'brass', 8); m.disc(c, 1.7, 2.4, 3.2, 'brass', 8)
    m.mats['amber'] = Mat('E8A040 FFC868 FFE8A8 FFFBE0', flatpaint(), .2, 0, alpha=90, glow=14); m.disc(c, 2.2, 4.1, 10.1, 'amber', 8); [m.limb((8 + 2.35 * math.cos(a), 4, 2.4 + 2.35 * math.sin(a)), (8 + 2.35 * math.cos(a), 10.2, 2.4 + 2.35 * math.sin(a)), .45, 'brass') for a in (TAU * i / 6 for i in range(6))]; m.disc(c, .9, 4.1, 6, 'cream', 8); flames(m, (8, 6, 2.4), .9, 3, 1)
# ================================================================ marks on the ground, badge
@thing('rest', 2)
def claw(m):
    m.disc((8, 0, 8), 7.4, 0, .25, 'soil', 8)
    for x, a in ((-4, 9), (0, 2), (4, -7)):
        with m.at((8 + x, .2, 8), (0, a, 0)):
            m.path([(0, .1, -6.4), (.5, .1, -2), (.2, .1, 2.6), (-.4, .1, 6.4)], 1.7, 'tar', .6, flat=.3); [m.limb((q * 1.2, .2, -5), (q * 1.1, .3, 4.6), .8, 'soil', .5, n=3) for q in (-1, 1)]
    for i in range(7): a = TAU * i / 7; m.mid((8 + 6.9 * math.cos(a), .5, 8 + 6.9 * math.sin(a)), (1.5, .9, 1.2), 'stone' if i % 2 else 'soil', (15, 50 * i, 12))
@thing('rest', 2)
def footprint(m):
    m.disc((8, 0, 10.6), 4.2, 0, .4, 'soil', 8); m.disc((8, 0, 10.6), 3.3, .3, .5, 'tar', 8)
    for x, z, r in ((3.8, 5.8, 1.7), (7, 4, 1.8), (10.4, 4.2, 1.7), (13, 6.6, 1.5)): m.disc((x, 0, z), r + .6, 0, .4, 'soil', 8); m.disc((x, 0, z), r, .3, .5, 'tar', 8); m.limb((x, .4, z - r), (x, .4, z - r - 1.6), .7, 'tar', .2, n=2, flat=.5)
    for i in range(6): a = TAU * i / 6; m.mid((8 + 6.4 * math.cos(a), .3, 9 + 6 * math.sin(a)), (1.1, .7, 1), 'soil', (10, 40 * i, 10))
@thing('rest', 2)
def dirt(m):
    m.ball((7, 0, 8), 5, 'soil', 8, 6, .5); m.ball((11.4, 0, 10.6), 3, 'soil', 8, 4, .5); m.ball((4, 0, 4.6), 2.4, 'soil', 8, 4, .5); m.mats['slime'] = Mat('3A4A12 62781C 96AE34 C8DC6C F0FAB4', gloss(.4), .1, .5, alpha=215); m.disc((8, 0, 7), 6.6, 0, .35, 'slime', 8); m.disc((12.4, 0, 5), 2.6, 0, .3, 'slime', 8); m.ball((6.6, 2, 6.8), 1.9, 'slime', 8, 4, .7)
    m.path([(5, 2.4, 10), (7, 3.2, 11), (9, 2.2, 11.6), (10, .6, 12.8)], .7, 'bark'); m.limb((8, 2.4, 6), (11.6, 4, 4.4), 1.3, 'old', .9, flat=.15); m.ball((3, .6, 11.6), 1, 'wax', 8, 3); m.limb((9.6, 1.6, 9), (12.6, 3, 7.6), .5, 'cream'); [m.ball((x, y, 7.6), .7, 'cream', 8, 3) for x, y in ((12.7, 3.5), (13, 2.7))]
@thing('free', 3)
def badge(m):
    """Head Girl."""
    def shield(r, z0, z1, mat): [m.box((8 - r * w, 8 + r * a, z0), (8 + r * w, 8 + r * b, z1), mat) for w, a, b in ((.95, .1, .95), (.9, -.2, .15), (.78, -.45, -.15), (.6, -.68, -.4), (.38, -.88, -.64), (.15, -1.08, -.84))]
    shield(6.2, 7.6, 8.6, 'gold'); shield(5.3, 7.3, 8, 'brass'); shield(4.9, 7.1, 7.9, 'navy')
    for a, b in (((6, 11), (6, 6.4)), ((10, 11), (10, 6.4)), ((6, 8.8), (10, 8.8))): m.limb((*a, 6.9), (*b, 6.9), 1.15, 'gold', over=.3)
    m.path([(3.4, 14, 8), (5.4, 15.4, 8), (8, 14.6, 7.8), (10.6, 15.4, 8), (12.6, 14, 8)], .9, 'gold', flat=.7); m.ball((8, 15.6, 7.9), .9, 'sapph', 8, 3); m.limb((4, 12.6, 9), (12, 12.6, 9), .5, 'silver')
EXTRA['sapph'] = Mat('0A1E5A 1A3E9E 3A70DC 84B4FF E4F4FF', facets(.34), .12, glow=5)
# ================================================================ the battle: barricades of school furniture in three states, and Neville's snares
def planks(m, seed, bits):
    R = np.random.default_rng(seed)
    for a, b, w, mat in bits: m.limb(a, b, w, mat, flat=.35, roll=float(R.uniform(-12, 12)))
def desk(m, at, rot, k=1.):
    with m.at(at, rot): m.box((-5 * k, 4.6, -3), (5 * k, 5.6, 3), 'wood'); [m.box((x - .5, 0, z - .5), (x + .5, 4.6, z + .5), 'dark') for x in (-4.3 * k, 4.3 * k) for z in (-2.4, 2.4)]; m.box((-4.3 * k, 1.4, -.3), (4.3 * k, 2.1, .3), 'dark')
@thing('rest', 2)
def barricade(m):
    """Desks on end, a cauldron, benches and rope: whole."""
    desk(m, (3.6, 0, 8), (0, 8, 0)); desk(m, (12.6, 0, 8.6), (0, -10, 0)); desk(m, (8, 5.6, 8), (4, 4, 0), 1.1); desk(m, (4.2, 15.2, 8.4), (180, 12, 6), .9); m.disc((12.2, 0, 8), 3, 10.9, 15, 'iron', 8, hollow=.8); m.disc((12.2, 0, 8), 3.3, 14.6, 15.4, 'iron', 8, hollow=.9)
    planks(m, 3, [((-2, .6, 5), (18, 9.8, 4.2), 2.2, 'dark'), ((18, 1, 4.6), (-1.4, 10.6, 4), 2.2, 'wood'), ((1, 14.6, 5.6), (15.6, 12.4, 5), 1.9, 'wood')]); [m.limb((x, 0, 1), (x + d, 8.6, 5.4), 1.4, 'dark', .5) for x, d in ((1, .6), (5.6, -.4), (10.4, .5), (15, -.6))]; m.path([(0, 6, 4), (4, 7.4, 3.4), (9, 6, 3.4), (14, 7.6, 3.4), (16.6, 6, 4)], .7, 'rope')
@thing('rest', 2)
def barricade_hurt(m):
    """One desk has lost its legs, planks are split, the kettle hangs."""
    desk(m, (3.6, 0, 8), (0, 8, 0)); desk(m, (12.8, -1.4, 9), (0, -22, -16)); desk(m, (7.4, 5.2, 8), (4, 14, 9), 1.1); m.disc((14.6, 0, 11), 3, 0, 4, 'iron', 8, hollow=.8)
    planks(m, 4, [((-2, .6, 5), (9, 6, 4.2), 2.2, 'dark'), ((18, 1, 4.6), (7.4, 6.4, 3.8), 2.2, 'wood'), ((11, .3, 1.5), (17.6, .5, 3.6), 1.8, 'wood')]); [m.limb((x, 0, 1), (x + d, y, 5), 1.4, 'dark', .5) for x, d, y in ((1, .6, 8), (5.6, -.4, 5), (15, -.6, 4.2))]; m.path([(0, 6, 4), (4, 5, 3.2), (6, 2.6, 2.8), (6.8, .4, 2)], .7, 'rope')
@thing('rest', 2)
def barricade_down(m):
    """A heap that still knows what it was."""
    R = np.random.default_rng(8); desk(m, (4, -2.2, 9), (0, 24, 28)); m.disc((13.2, 2.9, 8), 3, -2, 2, 'iron', 8, 'x', hollow=.8)
    planks(m, 5, [((float(x), .5 + .5 * (i % 3), float(z)), (float(x + 6 * math.cos(a)), .6 + 1.4 * (i % 2), float(z + 6 * math.sin(a))), 1.7, 'wood' if i % 2 else 'dark') for i, (x, z, a) in enumerate(zip(R.uniform(0, 14, 11), R.uniform(3, 12, 11), R.uniform(0, 6.28, 11)))]); m.path([(1, .5, 3), (5, .6, 1.6), (9, .5, 3), (13, .6, 1.8)], .7, 'rope')
@thing('rest', 3)
def snare(m):
    """A pod in a ring of tendrils, open and waiting."""
    m.mats['vine'] = Mat('16281A 26452A 3E6A3C 62904E 98BC74', strands(.24, 1)); m.ball((8, 1.6, 8), 2.3, 'vine', 8, 4, .9); m.ball((8, 2.9, 8), 1.2, 'yellow', 8, 3)
    for i in range(8): a = TAU * i / 8; c, s = math.cos(a), math.sin(a); m.path([(8 + 1.8 * c, 1, 8 + 1.8 * s), (8 + 5 * c, .5, 8 + 5 * s), (8 + 7.4 * c, 1.2, 8 + 7.4 * s), (8 + 7.9 * c - .9 * s, 3.4, 8 + 7.9 * s + .9 * c), (8 + 6.7 * c - 1.2 * s, 4.2, 8 + 6.7 * s + 1.2 * c)], 1.1, 'vine', .35); [m.limb((8 + r * c, .8, 8 + r * s), (8 + r * c - .8 * s, 2, 8 + r * s + .8 * c), .4, 'wax', .1) for r in (4, 6)]
@thing('rest', 3)
def snare_shut(m):
    """Closed round an ankle."""
    m.mats['vine'] = Mat('16281A 26452A 3E6A3C 62904E 98BC74', strands(.24, 1))
    for i in range(8): a = TAU * i / 8; m.path([(8 + (5.6 - t * .55) * math.cos(a + t * .5), .6 + t * 2.1, 8 + (5.6 - t * .55) * math.sin(a + t * .5)) for t in range(7)], 1.3, 'vine', .5); b = a + 1.2; leafy(m, (8 + 4.6 * math.cos(b), 5.6, 8 + 4.6 * math.sin(b)), (8 + 7 * math.cos(b), 7.4, 8 + 7 * math.sin(b)), 1.9)
# ================================================================ what lies beside the way
@thing('rest', 3)
def coins(m):
    """A spilled handful: bronze, silver, and one of gold."""
    R = np.random.default_rng(12); m.mats['bronze'] = Mat('4A2410 7C4420 B06A34 DC9A58 FFD0A0', metal(.2), .16)
    for i, (x, z, y, mat, r) in enumerate(((8, 8, 0, 'bronze', 2.3), (8.4, 7.7, .75, 'bronze', 2.3), (7.8, 8.2, 1.5, 'silver', 2.5), (8.2, 8, 2.25, 'gold', 2.8), (4.2, 9.6, 0, 'bronze', 2.3), (4.6, 9.4, .75, 'silver', 2.5), (11.9, 10.2, 0, 'silver', 2.5), (10.8, 4.6, 0, 'bronze', 2.3), (5.4, 4.4, 0, 'bronze', 2.3))):
        m.disc((x, y, z), r, 0, .6, mat, 16); m.disc((x, y, z), r, .55, .75, mat, 16, hollow=.45); m.mid((x, y + .68, z), (r * .7, .16, r * .7), mat, (0, R.random() * 90, 0))
    with m.at((11.6, 2.1, 7.6), (0, 0, 62)): m.disc((0, 0, 0), 2.5, -.3, .3, 'bronze', 16); m.disc((0, 0, 0), 2.5, -.4, .4, 'bronze', 16, hollow=.45)
@thing('free', 3)
def feather(m):
    """A long grey owl's feather; the shaft bends, the vane is two rows of barbs."""
    m.mats['vane'] = Mat('4A3E34 7A6A58 A8967E D2C4AA F2EADA', strands(.26, .8)); m.mats['bar'] = Mat('2E2620 4C4036 6E5E4E 94826C', strands(.2, .8)); P = lambda t: (8 + 1.6 * math.sin(t * 2.4), 1 + 14 * t, 8 + .9 * math.sin(t * 3.1))
    with m.at((8, 8, 8), (18, 0, -28), about=(8, 8, 8)):
        m.path([P(t) for t in np.linspace(0, 1, 8)], .5, 'pale', .15); m.ball(P(.2), .5, 'white', 6, 3)
        for i in range(17):
            t = .2 + i * .047; w = 2.7 * math.sin(min(1, (t - .12) * 1.25) * math.pi) ** .6 + .35; a = P(t)
            for q in (-1, 1): m.limb(a, (a[0] + q * w, a[1] + 1.3 + w * .25, a[2] + .45 * q), 1.05, 'bar' if i % 5 in (2, 3) else 'vane', .6, flat=.22)
        for q in (-1, 1): m.limb(P(.17), (P(.17)[0] + q * 1.3, P(.17)[1] - .6, 8.8), .6, 'white', .2, n=2)
@thing('rest', 3)
def inkwell(m):
    """A glass well with a quill standing in it."""
    m.lathe(C8, [(3.4, .5, 1.2), (3.9, 1.2, 3.4), (3.2, 3.4, 4)], 'tar', 8); m.lathe(C8, [(4, 0, 1.1), (4.5, 1.1, 4), (3.7, 4, 5), (2.3, 5, 5.8)], 'glass', 8); m.disc(C8, 2.6, 5.7, 6.5, 'brass', 16, hollow=.8); m.disc(C8, 4.6, 0, .5, 'brass', 8)
    m.mats['vane'] = Mat('1E2A4A 34487A 5A76B0 94B0DC DCE8FA', strands(.22, .7)); P = lambda t: (8 + 5.4 * t + .8 * math.sin(t * 3), 3 + 14.5 * t, 8 + 1.2 * t)
    m.path([P(t) for t in np.linspace(0, 1, 7)], .5, 'pale', .18)
    for i in range(13):
        t = .36 + i * .05; w = 2 * math.sin(min(1, (t - .28) * 1.3) * math.pi) ** .6 + .3; a = P(t)
        for q in (-1, 1): m.limb(a, (a[0] + q * w * .8, a[1] + 1 + (.5 - q * .5) * w * .5, a[2] + q * w * .55), .95, 'vane', .5, flat=.24)
    m.disc((12.3, 0, 5), 1.3, 0, .14, 'tar', 8); m.disc((13.6, 0, 6.4), .6, 0, .12, 'tar', 8)
@thing('rest', 3)
def orchid(m):
    """A wild one between its leaves, with two buds still closed."""
    m.mats['blue2'] = Mat('12406E 1E6CA8 3C9CD8 7CC8F4 D4F0FF', leaf(.1), .1, glow=3)
    for i in range(6): a = TAU * i / 6 + .3; r = 4.6 + (i % 2); leafy(m, (8, .3, 8), (8 + r * math.cos(a), 1.6 + (i % 2) * 1.2, 8 + r * math.sin(a)), 2.2)
    m.path([(8, 0, 8), (7.4, 4.5, 8), (8, 8.4, 7.6), (9.6, 11.6, 7)], .8, 'stem', .4)
    for x, y, z, r in ((9.4, 11.2, 6.6, 2.5), (6.8, 8, 7.4, 2.1)):
        with m.at((x, y, z), (30, 24 if x > 8 else -40, 0)):
            for a, l, w in ((90, 1.15, 1), (18, 1, 1.3), (162, 1, 1.3), (-50, .95, .9), (-130, .95, .9)): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); m.limb((c * .3, s * .3, 0), (c * r * l, s * r * l, -.5), r * .5 * w, 'blue2', r * .28 * w, n=2, flat=.25)
            m.limb((0, -.2, -.2), (0, -1.1, -1.2), 1, 'pale', .5, n=2); m.ball((0, .1, -.5), .5, 'yellow', 6, 3)
    for x, y, z in ((8.6, 13, 7.6), (9.6, 13.8, 7)): m.limb((9.2, 11.8, 7.2), (x, y, z), .35, 'stem'); m.ball((x, y + .5, z), .75, 'blue2', 6, 4, 1.3)
@thing('rest', 3)
def camp_lantern(m):
    """Somebody put it down and walked on."""
    m.mats['amber'] = Mat('E8A040 FFC868 FFE8A8 FFFBE0', flatpaint(.1), 0, 0, glow=15); m.disc(C8, 3.6, 0, 1, 'dull', 8); m.disc(C8, 3, 1, 1.8, 'brass', 8); m.disc(C8, 2.9, 7.8, 8.6, 'brass', 8); m.disc(C8, 3.5, 8.5, 9.2, 'dull', 8); m.disc(C8, 2.2, 9.1, 10.2, 'dull', 8); m.disc(C8, 1, 10.1, 11, 'brass', 8)
    m.disc(C8, 2.5, 1.8, 7.8, 'glass', 8); m.disc(C8, 1, 1.8, 4, 'pale', 8); m.path([(8, 4, 8), (8.2, 5.2, 8), (7.9, 6.8, 8)], 1.1, 'amber', .3); [m.limb((8 + 2.9 * math.cos(a), 1.6, 8 + 2.9 * math.sin(a)), (8 + 2.9 * math.cos(a), 8, 8 + 2.9 * math.sin(a)), .55, 'dull') for a in (.785, 2.356, 3.927, 5.498)]
    m.path([(4.8, 9, 8), (4.9, 12.4, 8), (8, 14.2, 8), (11.1, 12.4, 8), (11.2, 9, 8)], .5, 'dull')
@thing('free', 3)
def flying_book(m):
    """It has got away and beats its covers like wings."""
    m.mats['hide'] = Mat('2A1030 48204E 6C3474 965A9C C890C8', leather())
    for q in (-1, 1):
        with m.at((8, 7, 8), (0, 0, q * 24)):
            m.box((min(0, q * 7), 0, -5) if q < 0 else (0, 0, -5), (max(0, q * 7), .6, 5), 'hide'); m.box((min(q * .2, q * 6.4), .5, -4.5), (max(q * .2, q * 6.4), 1.9, 4.5), 'paper', art={'u': lines(20, 27, range(3, 25, 3), 5 + q, margin=3)})
            m.box((min(q * .4, q * 6.1), 1.8, -4.3), (max(q * .4, q * 6.1), 2.2, 4.3), 'cream', (0, 0, q * 7), art={'u': lines(18, 26, range(3, 24, 3), 8 + q, margin=3)})
            for z in (-4.6, 4.6): m.mid((q * 6.5, .3, z), (1.3, .9, 1.1), 'brass')
    m.limb((8, 6.9, 2.9), (8, 6.9, 13.1), 1.2, 'hide'); m.path([(8, 7.6, 3), (8.2, 6.6, 1.2), (7.8, 4.4, .6), (8.3, 2.6, .9)], .6, 'red2', flat=.3)
@thing('rest', 3)
def rocket(m):
    """A joke shop rocket: striped paper, a pointed cap, a stick and a fuse that hopes."""
    for i in range(6): m.disc((8, 0, 8), 2.5, 4 + i * 1.5, 5.5 + i * 1.5, 'red2' if i % 2 else 'cream', 12)
    m.disc(C8, 2.8, 3.6, 4.3, 'gold', 12); m.disc(C8, 2.8, 12.8, 13.5, 'gold', 12); [m.disc(C8, 2.6 - j * .55, 13.4 + j * .9, 14.4 + j * .9, 'navy', 12) for j in range(5)]; m.ball((8, 18.2, 8), .6, 'gold', 6, 3)
    m.limb((10.9, 0, 8), (10.9, 11, 8), .8, 'wood'); [m.mid((9.8, y, 8), (3, .5, 1.3), 'rope') for y in (5.4, 10.6)]
    for q in (0, 120, 240): a = math.radians(q + 40); m.limb((8 + 2.3 * math.cos(a), 6.4, 8 + 2.3 * math.sin(a)), (8 + 4.4 * math.cos(a), 0, 8 + 4.4 * math.sin(a)), 1.5, 'navy', .8, n=2, flat=.3)
    m.path([(8, 3.8, 8), (7.4, 2.4, 7.2), (8.2, 1.3, 6.2)], .4, 'rope'); m.ball((8.3, 1.2, 6), .45, 'flame', 6, 3, glow=14)
# ================================================================ a toad, in three parts that move (client/PropRenderer)
TOAD = dict(toad=Mat('2A2E14 484E22 6E7434 969A4C BEBE74 E4E0A8', lambda c: .2 * c.n[1] + .26 * (fbm(c.P, 1.6, 4) - .5) - .3 * (noise(c.P, 1.5, 9) > .74)), belly=Mat('8A7E54 B4A878 D8CEA0 F2EAC8', grain(.1)), iris=Mat('8A5A0A D89A1E FFD65A', flatpaint(.1), .2, 0, glow=4), wart=Mat('5A4A22 86703A B09858', grain(.1)))
@thing('rest', 3, **TOAD)
def toad(m):
    for y, r, z in ((2.2, 4.5, 8.4), (3.6, 5, 8.6), (5, 4.6, 8.8), (6.3, 3.6, 9)): m.disc((8, 0, z), r, y - .8, y + .8, 'belly' if y < 3 else 'toad', 8)
    m.mid((8, 5, 4.6), (6.8, 3.4, 5), 'toad', (-14, 0, 0)); m.disc((8, 0, 3.6), 3.5, 3.6, 5.6, 'toad', 8); m.disc((8, 0, 3.7), 3.3, 2.6, 3.7, 'belly', 8); m.path([(4.4, 4, 4.4), (5.6, 3.7, 1), (8, 3.5, -.05), (10.4, 3.7, 1), (11.6, 4, 4.4)], .35, 'black')
    for q in (-1, 1):
        m.ball((8 + q * 2.5, 6.8, 3.6), 1.6, 'toad', 8, 4); m.ball((8 + q * 2.95, 7, 3.2), 1.25, 'iris', 8, 4); m.mid((8 + q * 3.55, 7, 2.4), (.9, .45, 1.1), 'black', (0, -q * 42, 0)); m.disc((8 + q * 2.5, 0, 3.7), 1.5, 7.6, 8.3, 'toad', 8); m.mid((8 + q * .8, 5.3, .2), (.35, .3, .3), 'black')
        m.limb((8 + q * 3.4, 4, 6), (8 + q * 5, 2.2, 4.8), 1.9, 'toad', 1.5, n=2); m.limb((8 + q * 5, 2.4, 4.8), (8 + q * 4.6, .4, 3.4), 1.4, 'toad', 1.1, n=2); [m.limb((8 + q * 4.6, .3, 3.5), (8 + q * 4.6 + o, .2, 1.6 + abs(o) * .4), .6, 'belly', .4, flat=.6) for o in (-1.1, 0, 1.1)]
    R = np.random.default_rng(5)
    for i in range(20): a, r = R.random() * TAU, 4.2 * R.random() ** .5; x, z = r * math.cos(a), r * math.sin(a); m.mid((8 + x, 7.1 - .16 * (x * x + z * z) ** .9 * .45, 9 + z), (.8, .7, .8), 'wart', (0, R.random() * 90, 0))
@thing('free', 3, **TOAD)
def toad_leg(m):
    """Folded; its middle is the hip."""
    m.ball((8, 8, 7.4), 2.3, 'toad', 8, 4); m.limb((8, 8.4, 8.6), (8, 7.4, 3.6), 2.5, 'toad', 1.9, n=3); m.limb((8, 7, 3.8), (8, 4.6, 8.8), 1.7, 'toad', 1.3, n=3); m.limb((8, 4, 9), (8, 3.5, 4.6), 1.3, 'belly', 1, n=2); [m.limb((8, 3.4, 5), (8 + o, 3.3, 2), .7, 'belly', .5, flat=.5) for o in (-1.5, -.5, .5, 1.5)]
@thing('free', 3, **TOAD)
def toad_throat(m): m.ball((8, 8, 8), 2.7, 'belly', 8, 5, .8)
# ================================================================ the empty frame, a block
def frame():
    m = Item('mirror_frame', px=2, mats={**EXTRA, 'silver': Mat('1C1C26 3A3C48 62687A 929CB0 C4CEDC F2F6FA', lambda c: .2 * (.5 - c.v / c.h) + .26 * (noise(c.P, 1.7, 4) - .5) - .24 * (noise(c.P, .9, 8) > .76), .1)}); n = 16
    m.disc((8, 8, 15.3), 6.6, -.4, .55, 'ebony', 16, 'z'); P = [(8 + 6.3 * math.cos(TAU * i / n), 8 + 7 * math.sin(TAU * i / n)) for i in range(n)]
    for (x, y), (x2, y2) in zip(P, P[1:] + P[:1]): m.limb((x, y, 15), (x2, y2, 15), 1.5, 'silver', over=.15, flat=1.2); m.limb((8 + (x - 8) * .88, 8 + (y - 8) * .88, 14.7), (8 + (x2 - 8) * .88, 8 + (y2 - 8) * .88, 14.7), .6, 'brass', over=.1)
    for a in (90, 270, 0, 180): r = math.radians(a); x, y = 8 + 6.4 * math.cos(r), 8 + 6.9 * math.sin(r); m.disc((x, y, 14.3), 1.1, -.5, .5, 'silver', 8, 'z'); m.mid((x, y, 13.7), (.8, .8, .5), 'sapph', (0, 0, 45))
    m.limb((8, 2.2, 14.6), (8, 13.8, 14.6), .5, 'tar')                                # where the two halves met
    m.pose((0, 180, 0), 9); m.save(A); import json; q = A / 'models/item/mirror_frame.json'; d = json.loads(q.read_text('utf-8')); d.pop('gui_light', None); d['textures'] = {k: NS + 'block/mirror_frame' for k in d['textures']}; t = A / 'textures/item/mirror_frame.png'; u = A / 'textures/block/mirror_frame.png'; u.parent.mkdir(parents=True, exist_ok=True); t.replace(u); o = A / 'models/block/mirror_frame.json'; o.parent.mkdir(parents=True, exist_ok=True); o.write_text(json.dumps({'ambientocclusion': False, **d}, separators=(',', ':')) + '\n', 'utf-8', newline='\n'); q.unlink()
# ================================================================ keepsake: the egg
def egg(name, opened):
    """Polished gold with engraved feathers, closed by three petals with silver seams. While it sings the petals lie open round a pearl."""
    def cut(a, y, r):
        o = (np.abs(y + 3.6) < .17) | (np.abs(y + 1.2) < .17) | (np.abs(y + 2.4 - .7 * np.sin(a * 9)) < .18)
        for j, h in enumerate((1, 2.9, 4.8)): o = o | (y > .6) & (np.abs(y - h - 1.35 * np.abs(np.sin(a * 4.5 + j * 1.571))) < .2)
        return o
    c0 = (8, 7.8, 8); G = MATS['gold']; m = Item(name, px=4, mats={**EXTRA, 'polished': G.but(fn=polish(c0, .34, True, cut), edge=0, jitter=0, ao=.6), 'petal': G.but(fn=polish((8, 9, 8), .34, True, None, 1.), edge=.1, jitter=0), 'inner': MATS['silver'].but(fn=polish((8, 9, 8), .2, True, None, 1.), edge=.08, jitter=0)}); c = (8, 1.6, 8)
    low = [(1.9, 0), (3.5, .7), (4.7, 2.2), (5.25, 4.2), (5.3, 6)]; up = [(5.3, 6), (5, 7.9), (4.35, 9.8), (3.3, 11.5), (1.9, 12.8), (.3, 13.5)]
    m.spun((8, 0, 8), [(3.7, 0), (3.5, .6), (2.1, 1.1), (1.8, 1.8)], 'brass', 12, .5); [m.mid((8 + 3.5 * math.cos(a), .5, 8 + 3.5 * math.sin(a)), (.9, 1, 1.4), 'brass', (0, -math.degrees(a), 0)) for a in (.52, 2.62, 4.71)]
    m.spun(c, low if opened else low + up[1:], 'polished', 18, .5); m.disc(c, 5.55, 5.5, 6, 'brass', 16, hollow=.5); m.disc(c, 5.5, 6.25, 6.6, 'silver', 16, hollow=.45)
    for i in range(9): a = TAU * (i + .5) / 9; m.mid((8 + 5.6 * math.cos(a), 7.65, 8 + 5.6 * math.sin(a)), (.5, .85, .85), 'sapph' if i % 3 == 1 else 'gold', (45, -math.degrees(a), 0), glow=5 if i % 3 == 1 else None)
    if opened:
        m.disc(c, 5, 5.3, 5.7, 'inner', 16); m.globe((8, 9.5, 8), 2.5, 'pearl', 12, 6); [m.path([(8 + 3.4 * math.cos(a), 7.2, 8 + 3.4 * math.sin(a)), (8 + 3.1 * math.cos(a), 8.8, 8 + 3.1 * math.sin(a)), (8 + 2.3 * math.cos(a), 10.6, 8 + 2.3 * math.sin(a))], .5, 'silver', .25) for a in (TAU * i / 6 for i in range(6))]
        for k in range(3):                                                             # each petal is a third of the upper shell, turned about its hinge
            with m.at((8, 7.9, 8), (0, 120 * k - 30, 0)), m.at((0, 0, -5.3), (-66, 0, 0), about=(0, 0, -5.3)):
                up0 = [(r, y - 6.3) for r, y in up]
                with m.at((0, 0, 0), (0, 60 + 180 - 240, 0)): m.spun((0, 0, 0), up0, 'petal', 18, .4, core=False, arc=(0, 60)); m.spun((0, 0, 0), up0, 'petal', 18, .4, core=False, arc=(300, 360)); m.spun((0, 0, 0), [(r - .32, y) for r, y in up0], 'inner', 18, .2, core=False, arc=(0, 50)); m.spun((0, 0, 0), [(r - .32, y) for r, y in up0], 'inner', 18, .2, core=False, arc=(310, 360))
                m.path([(0, y, -r - .12) for r, y in up0], .5, 'silver', .35); m.disc((0, 0, -5.4), .6, -1.6, 1.6, 'brass', 8, 'x')
    else:
        for k in range(3):                                                             # the seams of the petals
            a = TAU * k / 3 + .52; m.path([(8 + (r + .05) * math.cos(a), 1.6 + y, 8 + (r + .05) * math.sin(a)) for r, y in up[:-1]], .55, 'silver', .4); m.disc((8 + 5.55 * math.cos(a), 7.9, 8 + 5.55 * math.sin(a)), .75, -.7, .7, 'brass', 8)
        m.ball((8, 15.1, 8), .85, 'brass', 8, 3); m.limb((8, 15.4, 8), (8, 17, 8), .7, 'gold', .25, n=2)
        for a in (TAU * k / 3 + .52 for k in range(3)): m.path([(8, 14.8, 8), (8 + 1.3 * math.cos(a), 15, 8 + 1.3 * math.sin(a)), (8 + 1.9 * math.cos(a), 15.9, 8 + 1.9 * math.sin(a))], .45, 'silver', .25)
    return m.pose((20, 150, 0), 6.4, first_k=.85 if opened else .95, left=2.2 if opened else .6).save(A)
def one(n): return PROPS[n]()
def main(only=()):
    from concurrent.futures import ProcessPoolExecutor
    names = [n for n in PROPS if not only or n in only]
    with ProcessPoolExecutor(4) as pool: done = [x for l in pool.map(one, names) for x in l]
    if not only or 'golden_egg' in only: egg('golden_egg', False); egg('golden_egg_open', True)
    if not only or 'mirror_frame' in only: frame()
    print('props3d:', len(done), 'props'); return KIND
if __name__ == '__main__': main(sys.argv[1:])
