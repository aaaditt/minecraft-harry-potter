#!/usr/bin/env python3
"""The sculpted items of this module: python items3d.py [name ...]. resources.py calls main() after it has written the item definitions. itemkit.py is this module's copy of the kit the saga's items are made with; test/itemview.py shows the result."""
import math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
from itemkit import *
from PIL import ImageDraw
A = HERE.parent.parent / 'assets/hogwarts_saga'
TAU = 2 * math.pi; ITEMS = {}
MATS.setdefault('coin', Mat('6A3A0C 9A5E16 C98A22 EDB93C FFDC70 FFF6C4', lambda c: .2 + .16 * (fbm(c.P, 2.2, 3) - .5), 0, 1.6, jitter=0))
def thing(f): ITEMS[f.__name__] = f; return f

@thing
def niffler_treat():
    """A coat button: a raised rim and four holes you can look through."""
    m = Item('niffler_treat', px=3)
    with m.at((8, 8, 8), (-12, 0, 0)):
        m.disc((0, 0, 0), 5.3, -.95, .95, 'coin', 16, 'z', hollow=2.3); m.disc((0, 0, 0), 6, -1.5, 1.5, 'gold', 16, 'z', hollow=1.5)
        a, b, c = .62, 1.98, 3.5                                                     # bars between the holes, from a to b is open
        for lo, hi in ((-c, -b), (-a, a), (b, c)): m.box((-c, lo, -.9), (c, hi, .9), 'coin')
        for y in ((-b, -a), (a, b)):
            for lo, hi in ((-c, -b), (-a, a), (b, c)): m.box((lo, y[0], -.88), (hi, y[1], .88), 'coin')
        m.disc((0, 0, 0), 3.9, -1.1, 1.1, 'brass', 16, 'z', hollow=.4)
        for i in range(16): q = TAU * i / 16; m.mid((5.3 * math.cos(q), 5.3 * math.sin(q), -1.5), (.6, .6, .4), 'brass', (0, 0, 45 + math.degrees(q)))
        for x, y, k in ((-3.6, 3.9, 1.3), (4.3, -2.9, .9)): m.limb((x - k, y, -1.75), (x + k, y, -1.75), .28, 'spark'); m.limb((x, y - k, -1.75), (x, y + k, -1.75), .28, 'spark')
    return m.pose((14, 152, 0), 4, first_k=.8).save(A)
@thing
def creature_whistle():
    m = Item('creature_whistle', px=3, mats=dict(ribbon=Mat('8A3438', cloth()), drum=Mat('3E4658 66728A 93A0B6 BCC8D8 E0E8F0 FFFFFF', lambda c: .16 + .2 * (fbm(c.P, 1.8, 3) - .5), 0, 1, jitter=0)))
    with m.at((8, 7, 8), (0, 0, 8)):
        m.disc((2.6, 0, 0), 3.3, -2.1, 2.1, 'drum', 16, 'z'); [m.disc((2.6, 0, 0), 3.5, z - .3, z + .3, 'gold', 16, 'z', hollow=.7) for z in (-1.9, 1.9)]; [m.disc((2.6, 0, z), 1.3, -.2, .2, 'gold', 8, 'z') for z in (-2.2, 2.2)]
        m.box((-6.6, .9, -1.7), (2.4, 3.3, 1.7), 'silver'); m.box((-7.6, 1.2, -1.45), (-6.4, 3, 1.45), 'silver'); m.box((-7.75, 1.6, -1), (-7.5, 2.6, 1), 'black'); m.box((-5.6, .75, -1.85), (-4.8, 3.45, 1.85), 'gold'); m.box((-1.5, 2.9, -1.3), (.3, 3.5, 1.3), 'black'); m.box((.1, 2.9, -1.6), (1.2, 3.9, 1.6), 'silver', (0, 0, -18))
        for i, (x, y) in enumerate(((-3.6, 2.6), (-2.9, 2), (-2.2, 2.6))): m.mid((x, y, -1.8), (.6, .6, .3), 'gold', (0, 0, 45))
        m.disc((6.9, .6, 0), 1.1, -.3, .3, 'gold', 8, 'z', hollow=.4)
    m.path([(15.2, 8.6, 8), (15.8, 11, 7.6), (14, 14, 7), (10.4, 15.4, 7.2), (7, 14.2, 8), (6.6, 12, 8.6), (9, 11.4, 9), (12.6, 12.4, 8.8), (15, 11.4, 8.4), (15.3, 8.8, 8.2)], .6, 'ribbon')
    return m.pose((16, 152, 0), 5, first_k=.95).save(A)
COVER = Mat('3A2012 5C341E 7A4A2A 9C6840 C08C5C', leather(), .16)
def pencil(m, at, rot, L=10.):
    with m.at(at, rot): m.limb((0, 1.6, 0), (0, L, 0), 1.15, 'gold', roll=45); m.limb((0, 0, 0), (0, 1.7, 0), .3, 'pale', 1.05, n=3); m.limb((0, -.5, 0), (0, .2, 0), .35, 'black'); m.limb((0, L, 0), (0, L + .9, 0), 1.3, 'silver'); m.limb((0, L + .9, 0), (0, L + 1.8, 0), 1.1, 'wax')
def hippogriff(share, w=22, h=30):
    """The drawing on the page, `share` of its strokes done."""
    im = lines(w, h, (24, 26) if share >= 1 else (), 8, '6A5A5A', margin=2); D = ImageDraw.Draw(im); dark, soft = (52, 62, 98, 255), (112, 124, 160, 255)
    P = [[(3, 9), (5, 6), (8, 6), (10, 8), (10, 11)], [(3, 9), (6, 10), (7, 13), (8, 15)], [(10, 11), (14, 11), (18, 13), (20, 10)], [(8, 15), (14, 15), (18, 13)], [(8, 15), (7, 21), (5, 21)], [(14, 15), (15, 21), (17, 21)], [(18, 13), (19, 21)], [(10, 11), (13, 4), (19, 2), (15, 11)], [(12, 10), (18, 4)], [(13, 10), (17, 6)], [(6, 5), (7, 3)], [(11, 16), (11, 18)]]
    n = round(len(P) * share)
    for i, p in enumerate(P[:n]): D.line(p, fill=soft if i in (8, 9, 11) else dark)
    if n: im.putpixel((6, 8), dark)
    return im
@thing
def sketchbook():
    """Shut: a strap round it, the pencil in its loop."""
    m = Item('sketchbook', mats=dict(cover=COVER, ribbon=Mat('A83434', cloth()), strap=Mat('4A2A1C', leather(), .14)))
    with m.at((8, 0, 8)):
        m.box((-5.4, .6, -1.9), (5.4, 15, -1.1), 'cover'); m.box((-5.4, .6, 1.3), (5.4, 15, 2.1), 'cover'); m.box((-4.9, 1.1, -1.15), (5, 14.5, 1.35), 'paper'); [m.box((-4.95, 1.05, z), (5.05, 14.55, z + .12), 'old') for z in (-.7, -.1, .5)]      # two and a half pixels of pages
        m.box((-5.9, .6, -1.8), (-5.1, 15, 2), 'cover'); m.box((-6.15, .9, -1.2), (-5.5, 14.7, 1.4), 'cover')
        for y in (2.4, 12.3): m.box((-6.35, y, -2.05), (-4.2, y + .9, 2.25), 'gold')
        for y in (.5, 13.4): m.box((4.1, y, -2.1), (5.65, y + 1.7, -1.05), 'gold'); m.box((4.1, y, 1.25), (5.65, y + 1.7, 2.3), 'gold')
        m.box((1.9, .35, -2.2), (3.2, 15.25, -1.75), 'strap'); m.box((1.9, .35, 1.95), (3.2, 15.25, 2.4), 'strap'); m.box((1.9, .3, -2.2), (3.2, .75, 2.4), 'strap'); m.box((1.9, 14.85, -2.2), (3.2, 15.3, 2.4), 'strap'); m.box((1.5, 6.6, -2.65), (3.6, 8.8, -2.1), 'gold'); m.box((2.1, 7.2, -2.85), (3, 8.2, -2.5), 'strap')
        [m.mid((-1.6 + 1.5 * math.cos(q), 9 + 1.5 * math.sin(q), -2), (.75, .75, .45), 'gold', (0, 0, math.degrees(q))) for q in (0, 1.05, 2.1, 3.14)]; m.mid((-1.6, 7.6, -2), (2.3, 1.9, .5), 'gold', (0, 0, 45))      # a paw in gold
        m.box((-1.4, -1, 0), (-.3, 1.3, .35), 'ribbon')
        m.box((5.2, 4.2, -.9), (6.9, 5.4, 1.1), 'strap'); m.box((5.2, 9.6, -.9), (6.9, 10.8, 1.1), 'strap')
    pencil(m, (14, 2.2, 8.1), (0, 0, 0), 10.4)
    return m.pose((14, 152, 0), 6.2, tilt=-20).save(A)
def opened(i, share):
    m = Item(f'sketchbook_open_{i}', mats=dict(cover=COVER, ribbon=Mat('A83434', cloth())), seed=5)
    with m.at((8, 1, 8.6)):
        m.box((-.9, 0, .5), (.9, 14, 1.3), 'cover')
        for s in (-1, 1):
            with m.at((0, 0, .8), (0, 16 * s, 0)):
                m.box((min(0, 10.8 * s), 0, 0), (max(0, 10.8 * s), 14, .7), 'cover'); m.box((min(.1 * s, 10.3 * s), .5, -1.1), (max(.1 * s, 10.3 * s), 13.5, .1), 'paper'); m.box((min(.1 * s, 10.25 * s), .55, -1.35), (max(.1 * s, 10.25 * s), 13.45, -1.05), 'paper', art={'n': hippogriff(share) if s < 0 else lines(20, 26, None, 4, '6A5A5A', margin=3)}); [m.box((min(9.2 * s, 11 * s), y, -.2), (max(9.2 * s, 11 * s), y + 1.4, .9), 'gold') for y in (-.15, 12.75)]
        m.box((-.5, -1.6, -.6), (.5, 1, -.3), 'ribbon')
    x, y = ((3.4, 8.6), (1.6, 5.6), (.2, 4))[i - 1]; pencil(m, (x, y, 5.6), (-38, 0, 34), 8.6)                     # its point rests on the page
    return m.pose((18, 160, 0), 7, held='sheet', first=m.grip((10, 184, 2), .31, (8, 1, 8), (-3.2, .5, -.5))).save(A)
@thing
def sketchbook_open():
    """Open, with the drawing as far as it has come: what you hold while you draw."""
    return opened(1, .34) + opened(2, .67) + opened(3, 1)
@thing
def peeves_balloon():
    """A wobbling bag of water with a knot. Peeves has the same one in his hand."""
    skin = lambda c: Mat(c, lambda q: .2 * (q.P[..., 1] - 8) / 4.5 + .1 * q.n[1], 0, 0, jitter=0)
    m = Item('peeves_balloon', px=3, mats=dict(rubber=skin('1C3E7A 2C62B4 3F8CE0 74B8F6 BCE2FF FFFFFF'), glint=Mat('DFF2FF FFFFFF', flatpaint(.3), 0, 0)))
    with m.at((8, 7.9, 8)): m.sphere((0, 0, 0), 4.1, 'rubber', 14, 9)
    m.disc((8, 11.3, 8), 1.7, 0, .7, 'rubber', 8)
    m.mid((8, 12.1, 8), (1.2, .7, 1.2), 'rubber', (0, 45, 0)); [m.limb((8, 12.3, 8), (8 + 1.1 * math.cos(q), 13.5, 8 + 1.1 * math.sin(q)), .8, 'rubber', .5) for q in (.4, 2.5, 4.6)]
    m.mid((6, 9.3, 4.65), (1, 1.5, .4), 'glint', (-18, 20, 14)); m.mid((7.3, 10.4, 5.5), (.6, .6, .4), 'glint', (-34, 10, 0))
    return m.pose((14, 152, 0), 5).save(A, {'': {}})
@thing
def peeves_chalk():
    """Two by two by six, one end worn round."""
    m = Item('peeves_chalk', px=3, mats=dict(chalk=Mat('A8A6B8 CDCBD6 E8E6EA F8F6F4 FFFFFF', grain(.08), .1)))
    with m.at((8, 8, 8)): m.disc((0, 0, 0), 1.5, -4.6, 3.4, 'chalk', 8, 'z'); m.disc((.1, 0, 0), 1.15, 3.4, 4.1, 'chalk', 8, 'z'); m.disc((.2, .1, 0), .7, 4.1, 4.6, 'chalk', 8, 'z'); m.mid((1.1, 1, -4.5), (1, 1, .5), 'chalk', (20, 30, 10))
    return m.pose((20, 130, 0), 6).save(A)
@thing
def spawn_egg():
    """One egg for all creatures; each has its own two colours."""
    from resources import NAMES, palette
    tone = lambda c: '%02x%02x%02x' % tuple(c)
    m = Item('spawn_egg', px=2, mats=dict(shell=Mat('CCCCCC', crust(.12), .04, jitter=.03), spot=Mat('888888', crust(.16), .06), band=Mat('888888', crust(.1), .06)))
    R = [2.6, 4, 4.9, 5.4, 5.5, 5.3, 4.8, 4.1, 3.2, 2.1, 1]; Y = [0, .9, 2.2, 3.8, 5.6, 7.4, 9, 10.5, 11.9, 13.1, 14, 14.6]
    for r, a, b in zip(R, Y, Y[1:]): m.disc((8, 0, 8), r, a, b, 'shell', 16 if r > 3 else 8)
    for i, (y, a, k) in enumerate(((5.6, 200, 2.6), (9.4, 250, 2.2), (3, 262, 2), (8.2, 312, 2.6), (4.2, 330, 1.8), (11.6, 300, 1.7), (6.6, 20, 2.4), (10.4, 60, 2), (3.6, 80, 2.2), (7.4, 110, 2.4), (11, 150, 1.6), (4.4, 150, 1.8), (12.2, 215, 1.4))):
        r = float(np.interp(y, [(p + q) / 2 for p, q in zip(Y, Y[1:])], R)); a = math.radians(a)
        with m.at((8 + r * math.cos(a), y, 8 + r * math.sin(a)), (0, -math.degrees(a) - 90, 0)): lean = 14 if y > 8 else -16 if y < 3.4 else 0; m.mid((0, 0, 0), (k, k * .62, .75), 'spot', (lean, 0, 0)); m.mid((0, 0, 0), (k * .62, k, .7), 'spot', (lean, 0, 0))
    m.pose((16, 150, 0), 5)
    skins = {}
    for n in NAMES: p = palette(n); skins[n] = {'shell': m.mats['shell'].but(tone(p['a'])), 'spot': m.mats['spot'].but(tone(p['b']))}
    names = m.save(A, {'_' + n: v for n, v in skins.items()}); out = []
    for n in NAMES:                                                                     # ids are <creature>_spawn_egg
        for d, x in (('models/item', 'json'), ('textures/item', 'png')):
            a, b = A / d / f'spawn_egg_{n}.{x}', A / d / f'{n}_spawn_egg.{x}'; a.replace(b)
        q = A / f'models/item/{n}_spawn_egg.json'; q.write_text(q.read_text().replace(f'spawn_egg_{n}', f'{n}_spawn_egg'), newline='\n'); out.append(f'{n}_spawn_egg')
    q = A / 'models/item/spawn_egg.json'; first = next(iter(NAMES)); q.write_text(q.read_text().replace(f'spawn_egg_{first}', f'{first}_spawn_egg'), newline='\n')
    return out

def main(only=()):
    done = []
    for n, f in ITEMS.items():
        if not only or n in only: done += f()
    print('items3d creatures:', len(done), 'models'); return done
if __name__ == '__main__': main(sys.argv[1:])
