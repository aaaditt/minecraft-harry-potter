#!/usr/bin/env python3
"""Our own bodies for things of The Four Houses: its potions (flat there) and its four brooms. Only the item definitions in assets/four_houses point here; no file of that mod is copied. fh3d.py [name...]"""
import sys; sys.dont_write_bytecode = True
from itemkit import *
from items3d import bottle, label, A, MATS
F = A.parent / 'four_houses'; THINGS = {}; TAU = 2 * math.pi
def thing(f): THINGS[f.__name__] = f; return f
def put(p, o): p = F / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
def M(n): return {'type': 'minecraft:model', 'model': 'hogwarts_saga:item/' + n}
TINT = Mat('8C8C8C B4B4B4 D2D2D2 ECECEC FFFFFF', liquid(.26), .1, 0, tint=True, glow=5)

@thing
def fh_potion():
    """For every drink from the cauldron; the liquid takes the colour of the recipe."""
    def more(m):
        m.disc((8, 1, 8), 1.9, 8.4, 9, 'brass', hollow=.6); m.path([(6.3, 9.8, 6.4), (8, 9.4, 5.6), (9.7, 9.8, 6.4)], .45, 'twine'); m.path([(8.6, 9.5, 5.7), (9.6, 8, 4), (9.8, 6.9, 3.2)], .35, 'twine'); label(m, 4.6, 2.7, 3.6, 2.8, 21, tilt=-5)
        for x, y, z in ((6.4, 6.1, 7), (9.4, 5.8, 9), (8.6, 6.3, 6.6)): m.mid((x, y + 1, z), (.9, .5, .9), 'liq', (0, x * 31, 0))
    MATS.update(twine=Mat('97762F', strands())); return put('models/item/potion.json', {'parent': 'hogwarts_saga:item/fh_potion'}) or bottle('fh_potion', [(3.2, .2, 1), (4.6, 1, 2.2), (5.2, 2.2, 5), (4.6, 5, 6.4), (3, 6.4, 7.6), (1.6, 7.6, 10.8), (2.1, 10.5, 11.1)], [(4.2, 1.1, 2.3), (4.75, 2.3, 4.9), (4.3, 4.9, 6)], TINT, (1.3, 11), more)
@thing
def fh_throwable():
    """A thin bulb on a cord, made to break."""
    def more(m):
        m.disc((8, 1, 8), 2, 8.6, 9.3, 'iron', hollow=.6)
        for i in range(4): a = TAU * (i + .5) / 4; q = lambda r, y: (8 + r * math.cos(a), y, 8 + r * math.sin(a)); m.path([q(1.9, 10), q(4.6, 8.3), q(5.5, 5.6), q(4.4, 2.6), q(1.2, 1)], .5, 'twine')
        for r, y in ((5.3, 5.2), (4.7, 8)): m.disc((8, y, 8), r + .2, -.22, .22, 'twine', 8, hollow=.5)
        m.path([(8, 14, 8), (9.6, 15.2, 8), (11, 14, 8), (10.6, 12.2, 8), (9.2, 11.6, 8)], .55, 'twine')
    MATS.update(twine=Mat('97762F', strands())); return put('models/item/throwable_potion.json', {'parent': 'hogwarts_saga:item/fh_throwable'}) or bottle('fh_throwable', [(2.6, .3, 1.2), (4.2, 1.2, 2.6), (5, 2.6, 6.4), (4.2, 6.4, 7.8), (2.7, 7.8, 8.8), (1.5, 8.8, 11.6)], [(3.8, 1.5, 2.8), (4.6, 2.8, 6.2), (3.9, 6.2, 7.2)], TINT, (1.25, 11.6), more)
def own(n): put(f'items/{n}.json', {'model': M(n)})
@thing
def essence_of_dittany():
    """Brown chemist's bottle with a dropper and a leaf on the label."""
    def more(m):
        label(m, 4.4, 4.3, 5, 4, 8, '2E4A24'); m.mid((7.4, 4.8, 4.1), (1.1, 2.1, .2), 'leaf', (0, 0, 28)); m.mid((8.7, 4.6, 4.08), (.9, 1.7, .2), 'leaf', (0, 0, -34)); m.disc((8, 1, 8), 1.9, 10, 11.4, 'dark'); m.ball((8, 14, 8), 1.35, 'rubber', 8, 4, 1.25); m.disc((8, 1, 8), .55, 3, 10, 'rim', 4)
    MATS.update(rubber=Mat('3A1A18 5E2A24 843C30 B05C48', gloss(.3))); m = dict(own('essence_of_dittany') or {}); brown = MATS['glass']; MATS['glass'] = brown.but('7A4416 945A20 B0752E D09A50 F0CC90', alpha=120)
    try: return bottle('essence_of_dittany', [(3.6, .2, .9), (4, .9, 7), (3.2, 7, 8), (1.9, 8, 10)], [(3.5, .6, 5.6)], Mat('5A3C10 7C5818 A07A28 C8A448', liquid(.2), .1, 0), None, more)
    finally: MATS['glass'] = brown
@thing
def wiggenweld_potion():
    """Tall green flask in a wooden foot, a sprig tied to its neck."""
    def more(m):
        m.disc((8, 0, 8), 4.2, 0, 1.3, 'wood'); m.disc((8, 0, 8), 3.6, 1.2, 2.2, 'wood', hollow=.8); m.disc((8, 1, 8), 1.9, 9.4, 10, 'twine', hollow=.5)
        for a, l in ((-20, 3.4), (-60, 3), (-96, 2.5)): m.mid((8 - 1.2 + l * .36 * math.cos(math.radians(a)), 10.1 + l * .5 * math.sin(math.radians(a)), 5.9), (.9, l, .25), 'leaf', (0, 0, a + 90))
        for x, y, z in ((7, 4, 7), (9, 6, 7.4), (8, 7.6, 7)): m.mid((x, y, z), (.7, .7, .7), 'pale2', (45, 0, 45), glow=10)
    MATS.update(twine=Mat('97762F', strands()), pale2=Mat('B8F49A E4FFD0', flatpaint(), 0)); own('wiggenweld_potion')
    return bottle('wiggenweld_potion', [(3.2, .6, 2), (4, 2, 4.6), (3.3, 4.6, 6.6), (2.3, 6.6, 8.6), (1.5, 8.6, 12.4), (2, 12, 12.6)], [(3.5, 1.4, 4.4), (2.8, 4.4, 6.4), (1.8, 6.4, 7.6)], Mat('1E6A2A 2E9440 54C05C 90E486 D8FFC8', liquid(.3), .1, 0, glow=7), (1.2, 12.4), more)
@thing
def wit_sharpening_potion():
    """Cut like a crystal; a silver quill nib is its stopper."""
    def more(m):
        m.disc((8, 1, 8), 1.9, 10, 10.7, 'silver'); m.limb((8, 11.4, 8), (8, 14.2, 8), 1.7, 'silver', .9, n=2, flat=.5); m.limb((8, 14.2, 8), (8, 16.2, 8), .9, 'silver', .25, n=2, flat=.5); m.mid((8, 13, 7.5), (.3, 1.8, .2), 'ink')
        for i in range(3): a = TAU * i / 3 + .5; m.mid((8 + 4.3 * math.cos(a), 5, 8 + 4.3 * math.sin(a)), (.7, 7.4, .7), 'silver', (0, 45 - math.degrees(a), 0))
        for x, y, z in ((6.8, 3.6, 6.6), (9, 5.4, 6.4), (7.6, 7, 6.8)): m.mid((x, y, z), (.5, 1.1, .5), 'spark', (20, 0, 30), glow=13)
    own('wit_sharpening_potion'); return bottle('wit_sharpening_potion', [(3, .2, 1.2), (4.2, 1.2, 4.6), (4.5, 4.6, 8), (3.2, 8, 9.2), (1.6, 9.2, 11.4)], [(3.6, 1.2, 4.6), (4, 4.6, 7.4)], Mat('8A4A0C BE7414 EAA42A FFD264 FFF4C0', facets(.24), .12, 0, glow=6), None, more, n=6)

# ================================================================ money, a club and the handbook: flat pictures there
def money(n, mats, r, t, notch, relief):
    """A struck coin: raised rim, notched edge, the same sign on both sides."""
    M_ = mats['metal']; m = Item(n, px=3, mats={**mats, 'field': M_.but(fn=flatpaint(-.08), edge=0, jitter=0, ao=.3), 'sign': M_.but(fn=flatpaint(.3), edge=.2, jitter=0)}); c = (8, 8, 8); m.disc(c, r, -t, t, 'field', 16, 'z'); m.disc(c, r + .35, -t - .35, t + .35, 'metal', 16, 'z', hollow=.9)
    for i in range(notch): a = TAU * i / notch; m.mid((8 + (r + .35) * math.cos(a), 8 + (r + .35) * math.sin(a), 8), (.5, .55, 2 * t + .5), 'metal', (0, 0, math.degrees(a)))
    for turn_ in (0, 180):
        with m.at(c, (0, turn_, 0)): relief(m, -t)
    own(n); return m.pose((8, 158, 0), 3.4, held='pinch').save(A)
@thing
def galleon():
    """Gold, the sun with a stag's crown of rays."""
    def sign(m, z):
        m.disc((0, 0, z), 1.9, -.6, .1, 'sign', 8, 'z')
        for i in range(12): a = TAU * i / 12; k = 3.9 if i % 2 else 3.1; m.limb((1.9 * math.cos(a), 1.9 * math.sin(a), z - .1), (k * math.cos(a), k * math.sin(a), z - .05), .9, 'sign', .3, n=2, flat=.7)
    return money('galleon', dict(metal=MATS['gold']), 5.6, .75, 28, sign)
@thing
def sickle():
    """Silver, smaller: a crescent and a star."""
    def sign(m, z):
        P = [(1.1 + 3 * math.cos(a), 3 * math.sin(a), z - .15) for a in np.linspace(math.radians(70), math.radians(290), 11)]
        for i in range(10): w = .5 + 1.3 * math.sin(math.pi * (i + .5) / 10); m.limb(P[i], P[i + 1], w, 'sign', over=.15, flat=.5)
        for i in range(5): a = TAU * i / 5 + math.pi / 2; m.limb((1.9, .1, z - .15), (1.9 + 1.5 * math.cos(a), .1 + 1.5 * math.sin(a), z - .05), .8, 'sign', .15, n=2, flat=.6)
    return money('sickle', dict(metal=MATS['silver']), 5, .6, 20, sign)
@thing
def knut():
    """Bronze, small and worn: a knot."""
    def sign(m, z):
        for q in (0, 90):
            with m.at((0, 0, 0), (0, 0, 45 + q)): P = [(1.1 * math.sin(a * 1) * 1.2, 2.9 * math.cos(a), z - .15 - .12 * (i % 2)) for i, a in enumerate(np.linspace(0, TAU, 13))]; [m.limb(a, b, .75, 'sign', over=.15, flat=.6) for a, b in zip(P, P[1:])]
    return money('knut', dict(metal=Mat('4A2410 7C4420 B06A34 DC9A58 FFD0A0', metal(.2), .16)), 4.3, .6, 0, sign)
@thing
def troll_club():
    """Half a tree, with its knots, an iron band and what stuck in it."""
    m = Item('troll_club', px=2, mats=dict(log=Mat('2E2014 4A3422 6A4C32 8C6844 AE875C', woodgrain(.4)), grip=Mat('4E3A26 6E5438 8E7048', strands(.24)))); S = [(8, -6, 8, 2), (8.3, -1, 8.1, 2.2), (7.8, 4, 7.9, 2.9), (8.2, 9, 8.1, 4.4), (8, 14, 8, 6), (8.1, 18.5, 8, 6.4), (8, 21, 8, 5)]
    for a, b in zip(S, S[1:]): m.limb(a[:3], b[:3], (a[3] + b[3]) / 2, 'log', over=.14); m.limb(a[:3], b[:3], (a[3] + b[3]) / 2 * .92, 'log', over=.14, roll=45)
    for y in (-4.6, -3.2, -1.8, -.4): m.disc((8.1, y, 8), 1.5, -.5, .5, 'grip', 8)
    m.disc((8, 13.2, 8), 3.5, -.7, .7, 'iron', 8, hollow=.8)
    for a, y, l in ((.3, 16.5, 2.2), (2.2, 18.2, 2.6), (4, 15.8, 1.9), (5.2, 10.4, 1.6)): m.limb((8 + 2.4 * math.cos(a), y, 8 + 2.4 * math.sin(a)), (8 + (2.6 + l) * math.cos(a), y + 1, 8 + (2.6 + l) * math.sin(a)), 1.9, 'log', 1, n=2)
    for i in range(6): a = TAU * i / 6 + .2; y = 17.4 + (i % 2) * 1.6; m.limb((8 + 2.9 * math.cos(a), y, 8 + 2.9 * math.sin(a)), (8 + 4.7 * math.cos(a), y + .2, 8 + 4.7 * math.sin(a)), .8, 'iron', .15, n=2)
    own('troll_club'); return m.pose((0, 0, -42), 15, hold=(8, -2, 8), held='stick').save(A)
@thing
def wizard_book():
    """The handbook: red leather, brass corners, a star on the cover, a ribbon."""
    m = Item('wizard_book', px=2, mats=dict(cover=Mat('3E0C10 64161A 8A2624 AE4034 D06A50', leather(), .18), ribbon=Mat('1E3A6A 30589C 5A86CC', cloth())))
    m.box((3, 1, 6), (12.6, 15, 10), 'cream', art={s: lines(8, 28, range(1, 27, 1), 4, 'B8A27C', margin=0, k=.5) for s in 'e'}); [m.box((2.6, .5, z), (13.2, 15.5, z + .8), 'cover') for z in (5.3, 9.9)]; m.box((2.2, .5, 5.6), (3.4, 15.5, 10.4), 'cover')
    for y in (3.2, 7.8, 12.4): m.box((1.9, y - .45, 5.4), (3.2, y + .45, 10.6), 'brass')
    for z in (5.2, 10.8):
        for x, y in ((12.6, 1.2), (12.6, 14.8), (3.9, 1.2), (3.9, 14.8)): m.mid((x, y, z), (1.7, 1.7, .5), 'brass'); m.mid((x, y, z + (-.3 if z < 8 else .3)), (.7, .7, .3), 'brass', (0, 0, 45))
    m.disc((8.2, 8.6, 5.25), 3, -.2, .2, 'brass', 16, 'z', hollow=.45)
    for i in range(5): a = TAU * i / 5 + math.pi / 2; m.limb((8.2, 8.6, 5.1), (8.2 + 2.5 * math.cos(a), 8.6 + 2.5 * math.sin(a), 5.15), 1.1, 'gold', .2, n=2, flat=.5)
    m.ball((8.2, 8.6, 4.95), .6, 'spark', 8, 3); m.box((12.6, 7, 5.6), (13.6, 9, 10.4), 'brass'); m.path([(7, 1.2, 8), (7.2, -.4, 7.4), (6.8, -2, 7)], .9, 'ribbon', flat=.25)
    own('wizard_book'); m.pose((20, 152, 0), 6.5); r = m.show['firstperson_righthand']; m.show['firstperson_righthand'] = m.grip(r['rotation'], .27, (8, -2, 8), (-.4, 2.6, .6)); return m.save(A)

# ================================================================ brooms. The stick runs along z through x 8, y 8, tip to the front (-z): the rider sits on z 4 to 10, as on the brooms they replace.
def spline(p, n):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(n + 1): t = i / n * (len(p) - 1); k = min(int(t), len(p) - 2); f = t - k; a, b, c, d = q[k:k + 4]; o.append(tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)))
    return o
def broom(name, mats, stick, prof, build, twigs=30, wild=.3, thick=1., px=2):
    """stick: points and thickness. prof: the tail as (z, radius). Two models: as it is, and for the slot a short stick with a big tail."""
    out = []
    for icon in (0, 1):
        m = Item(name + '_icon' * icon, px=px, mats=mats, seed=77); z = (lambda v: v if not icon else 4 + (v - 4) * .5 if v < 15 else 9.5 + (v - 15) * .92); g = 1.55 if icon else 1; P = lambda x, y, v: (8 + (x - 8) * (g if v > 13 else 1), 8 + (y - 8) * (g if v > 13 else 1), z(v))
        s = spline([q[:3] for q in stick], 9 if not icon else 6); w = np.interp(np.linspace(0, 1, len(s) - 1), np.linspace(0, 1, len(stick)), [q[3] for q in stick])
        for i in range(len(s) - 1): a, b = s[i], s[i + 1]; m.limb(P(*a), P(*b), w[i] * (1.5 if icon else 1), 'stick', over=.16, roll=i * 11 if wild > .2 else 0)
        R = np.random.default_rng(5); n = twigs; zs = [q[0] for q in prof]; rs = [q[1] for q in prof]
        for ring, (f, c) in enumerate(((1, n), (.62, n * 2 // 3), (.25, n // 3))):       # outside first, then what shows between
            for i in range(c):
                a = TAU * (i + .5 * ring) / c + R.normal(0, .05 * wild * 5); end = zs[-1] - R.uniform(0, 1.6 + 4 * wild) - (1 - f) * .5; end = end + (1 - f) * 1.2 if wild < .2 else end; zz = np.linspace(zs[0], min(end, zs[-1]), len(zs)); k = f * (1 + R.normal(0, .12 * wild * 2))
                pts = [P(8 + math.cos(a) * np.interp(v, zs, rs) * k, 8 + math.sin(a) * np.interp(v, zs, rs) * k, v) for v in zz]; t = ('twig', 'twig2', 'twig3')[int(R.integers(0, 3))]
                for j in range(len(pts) - 1): m.limb(pts[j], pts[j + 1], g * thick * (.95 - .3 * j / len(pts)), t, over=.1)
        build(m, P, g); D = lambda r, t, k: {'rotation': r, 'translation': t, 'scale': [k] * 3}; hand = D([110, 0, 0], [0, 0, 0], .65); first = D([0, 0, 0], [0, 0, 0], .95); m.light = 'front'
        m.show = {'gui': m.fit((28, 132, 0), 15.6)} if icon else {'thirdperson_righthand': hand, 'thirdperson_lefthand': hand, 'firstperson_righthand': first, 'firstperson_lefthand': first, 'ground': D([0, 0, 0], [0, 3, 0], .4), 'gui': m.fit((28, 132, 0), 15.6)}
        out += m.save(A)
    put(f'items/{name[6:]}.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:display_context', 'cases': [{'when': 'gui', 'model': M(name + '_icon')}], 'fallback': M(name)}}); return out
def ring(m, P, g, v, r, w, mat, n=8): x, y, z = P(8, 8, v); m.disc((x, y, z), r * g, -w / 2, w / 2, mat, n, 'z', spin=5)
def rests(m, P, g, mat, v=12.4, drop=3.6, out=3.4, w=.55):
    """Two stirrups below the stick."""
    for q in (-1, 1): a = P(8 + q * .6, 7.6, v); b = (8 + q * out, 8 - drop, a[2] + .8); m.path([a, (8 + q * out * .7, 8 - drop * .35, a[2] + .2), b], w, mat); m.limb((b[0] - q * .3, b[1], b[2] - .2), (b[0] + q * 2, b[1], b[2] - .2), w * 1.15, mat); m.limb((b[0] + q * 1.9, b[1] - .1, b[2] - .2), (b[0] + q * 1.9, b[1] + 1, b[2] - .2), w * .8, mat)
@thing
def broom_shooting_star():
    def more(m, P, g):
        for v, r in ((15, 1.75), (15.8, 1.95), (16.6, 2.1)): ring(m, P, g, v, r, .7, 'cord')
        x, y, z = P(8, 8, 15.8); m.path([(x + 1.6 * g, y + .6, z), (x + 2.6 * g, y - .6 * g, z + .8), (x + 2.4 * g, y - 2.2 * g, z + 1)], .5 * g, 'cord')
        a = P(8.1, 8.2, -3); m.limb(a, (a[0] + 1.8, a[1] + 1.6, a[2] - 1.6), .8, 'stick', .4, n=2); a = P(7.9, 8, 2); m.limb(a, (a[0] - 1.5, a[1] + .9, a[2] - 1), .7, 'stick', .4)
        for v in (-9, -8.2, -7.4): i = P(8, 8, v); m.disc((7.9, 8.75, i[2]), .95, -.25, .25, 'cord', 8, 'z')
        rests(m, P, g, 'iron', drop=3.2, out=2.8, w=.45)
    return broom('broom_shooting_star', dict(stick=Mat('4A3018 6A4826 8C6438 AC8450 CCA870', woodgrain(.34)), twig=Mat('6E5224 8E6C32 B08C48 CCAC68', woodgrain(.3)), twig2=Mat('5A4420 7A5C2C 9A7A3E', woodgrain(.3)), twig3=Mat('8A6A30 B09048 D4B870', woodgrain(.3)), cord=Mat('7A2A1E 9E4030 C06048 DC8A68', strands(.2))),
        [(7.4, 9.9, -15, .95), (8.4, 9, -10, 1.05), (7.5, 8.4, -4, 1.2), (8.3, 7.8, 3, 1.25), (7.8, 8.2, 9, 1.3), (8, 8, 17, 1.35)], [(15.5, 1.2), (18.5, 2.3), (23, 3.5), (27.5, 3.5), (31, 3)], more, 15, .55, 1.1)
@thing
def broom_nimbus_2000():
    def more(m, P, g):
        for v, r, t in ((14.6, 1.5, 'gold'), (15.6, 1.8, 'dark2'), (16.6, 2, 'gold')): ring(m, P, g, v, r, .9 if t == 'dark2' else .6, t)
        ring(m, P, g, 22, 3.4, .55, 'gold'); i = P(8, 9, -9); m.mid((8, i[1] + .5, i[2]), (.9, .25, 4.2 if g == 1 else 2.6), 'gold', (-5, 0, 0)); e = P(8, 9.9, -15); m.disc((8, e[1], e[2] + .4), .85, -.5, .5, 'gold', 8, 'z'); rests(m, P, g, 'gold')
    return broom('broom_nimbus_2000', dict(stick=Mat('36120A 54200F 78341A 9E4E2A C87848 ECB080', gloss(.3), .2), dark2=Mat('3A1A10 5A2A18', cloth()), twig=Mat('7A4C1C A06C2A C48E42 E4B668', woodgrain(.2)), twig2=Mat('6A4016 8E5C22 B47E38', woodgrain(.2)), twig3=Mat('946024 BC8638 DCAC5C', woodgrain(.2))),
        [(8, 9.9, -15.2, .95), (8, 9.2, -10, 1.1), (8, 8.2, -3, 1.2), (8, 7.8, 4, 1.25), (8, 8, 11, 1.3), (8, 8, 17, 1.4)], [(15.5, 1.3), (18, 2.5), (22, 3.1), (26.5, 2.9), (31.2, 1.7)], more, 16, .08, 1.15)
@thing
def broom_nimbus_2001():
    def more(m, P, g):
        for v, r, t in ((14.4, 1.5, 'silver'), (15.5, 1.85, 'band'), (16.7, 2.1, 'silver')): ring(m, P, g, v, r, 1.1 if t == 'band' else .5, t)
        ring(m, P, g, 20.6, 3.25, .5, 'silver'); ring(m, P, g, 24.6, 3.15, .5, 'silver'); i = P(8, 9, -8); m.mid((8, i[1] + .25, i[2]), (.8, .25, 5 if g == 1 else 3), 'silver', (-4, 0, 0)); rests(m, P, g, 'silver', out=3.6)
        for q in (-1, 1): a = P(8 + q * .6, 8.1, -12); m.limb((8 + q * .5, a[1] + 1, a[2] - 1.4), (8 + q * 1.5, a[1] - .1, a[2] + 3), .5, 'silver', .2, n=2)
        a = P(8, 8, 30.4); m.limb((8, 8, a[2] - 1.5), (8, 8, a[2] + .8), 1 * g, 'silver', .3 * g, n=2)
    return broom('broom_nimbus_2001', dict(stick=Mat('0A0C12 161A24 262C3A 3E4658 66728A AEB8CC', gloss(.34), .24), band=Mat('0E3A26 1A5C3C 2C8058', cloth()), twig=Mat('1A1C24 2A2E3A 404656 5E667A', woodgrain(.16)), twig2=Mat('12141A 20242E 343A48', woodgrain(.16)), twig3=Mat('262A36 3C4252 5A6276 8088A0', woodgrain(.16))),
        [(8, 9, -15.4, .8), (8, 8.7, -11, 1.1), (8, 8.1, -4, 1.25), (8, 7.8, 4, 1.25), (8, 8, 11, 1.3), (8, 8, 17, 1.4)], [(15.5, 1.35), (18, 2.7), (21, 3), (26, 2.6), (31, .9)], more, 16, .02, 1.15)
@thing
def broom_firebolt():
    def more(m, P, g):
        for v, r, t in ((14, 1.45, 'gold'), (15.1, 1.85, 'red2'), (16.3, 2.2, 'gold')): ring(m, P, g, v, r, 1.1 if t == 'red2' else .6, t)
        for i in range(6): a = TAU * i / 6 + .5; q = lambda r, v: P(8 + r * math.cos(a), 8 + r * math.sin(a), v); m.path([q(1.9, 16.4), q(3.5, 19.5), q(4, 22.6)], .5 * g, 'gold', .25 * g)      # gold tongues hold the birch
        e = P(8, 10.2, -15); m.disc((8, e[1] - .2, e[2] + .6), .8, -.7, .5, 'gold', 8, 'z'); i = P(8, 9, -6); m.mid((8, i[1] + .1, i[2]), (.7, .25, 3 if g == 1 else 2), 'gold', (-8, 0, 0)); rests(m, P, g, 'gold', drop=4, out=3.8, w=.6)
        for q in (-1, 1): a = P(8, 8, 6); m.limb((8 + q * .8, 8.1, a[2] - 2.4), (8 + q * 1.1, 8.1, a[2] + 2.4), .3, 'gold', flat=1)
    return broom('broom_firebolt', dict(stick=Mat('5A2A10 82441C AC6A30 D4964E F0C484 FFEAC0', gloss(.3), .2), red2=Mat('5E0E10 8A1A18 B83028', cloth()), twig=Mat('7A1A0C A83014 D85420 F88838 FFC060', woodgrain(.2)), twig2=Mat('5E120A 8A2210 B43C18', woodgrain(.2)), twig3=Mat('B04A14 DC7A22 F8AC40 FFDC80', woodgrain(.2))),
        [(8, 10.4, -15.4, .85), (8, 9.7, -11, 1.05), (8, 8.3, -4, 1.25), (8, 7.7, 4, 1.35), (8, 7.9, 11, 1.35), (8, 8, 17, 1.4)], [(15.5, 1.4), (18, 2.9), (21.5, 3.7), (26, 3.2), (31.4, 1)], more, 17, .1, 1.1)
def main(names=()): print('fh3d magic:', sum(len(f()) for k, f in THINGS.items() if not names or k in names), 'models')
if __name__ == '__main__': main(sys.argv[1:])
