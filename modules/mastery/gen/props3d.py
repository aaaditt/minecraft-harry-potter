#!/usr/bin/env python3
"""The sculpted furniture and tools of the lessons: python props3d.py [name ...]. art.py calls main(). Same kit as items3d.py.
They are drawn without a display transform (Draw.java), so sizes here are sizes in the world: 16 units are one block, y 0 is the floor for things that stand, the front looks north (-z).
Things that move are several models: wardrobe + wardrobe_door, pod + pod_sepal, vine_0 to vine_2, bird + bird_wing, dial + dial_hand, orrery rings. Draw.java puts them together."""
import math, sys
import numpy as np
from items3d import *
from symbols import SYMBOL
PROPS = {}
def made(f): PROPS[f.__name__.strip('_')] = f; return f
def new(name, mats=None, **k): return Item(L + name, mats=mats, **k)
cs = lambda a, r=1.: (r * math.cos(a), r * math.sin(a))
def ring_at(n, r, c=(8, 8), off=0.): return [(c[0] + r * math.cos(TAU * i / n + off), c[1] + r * math.sin(TAU * i / n + off), TAU * i / n + off) for i in range(n)]
MET = lambda ramp, k=.1, edge=.2: Mat(ramp, lambda c: .16 * (.5 - c.v / c.h) * (c.N not in ('up', 'down')) + k * (fbm(c.P, 2.2, 4) - .5), edge, jitter=.03)     # light above, dark below, one quiet dent here and there
BRASS = MET('4A2E10 77501A A5752A C99A42 E8C878 FAEBB4'); IRON = MET('16181E 2A2D35 41454F 5C626E 7E8692 AAB2BE'); SILVER = MET('3E4658 66728A 93A0B6 BCC8D8 E0E8F0 FFFFFF')
STONE = Mat('3E3E48 56565E 72727A 8E8C8E AEAAA4 CCC8BE', crust(.14), .14); STRAW = Mat('6A4A1E 936A2C B98E42 D6B060 EED08A FBE8B4', strands(.2, .8), .1)
VELVET = Mat('3E0C16 641420 8C2230 B23A40 D46258', lambda c: .12 * np.sin(c.u * 1.5 + 2 * noise(c.P, 4, 2)) + .1 * (.5 - c.v / c.h), .12)
TINT = Mat('7A7A82 A4A4AA CACACE E6E6E8 FFFFFF', gloss(.16), .14, tint=True)

def other(m, name):
    """The same thing for the other side. Mirroring it in the game would turn the faces inside out."""
    S = np.diag([-1., 1, 1]); q = Item(L + name, px=m.px, seed=11); q.mats = m.mats
    for b in m.boxes: c = np.array(b['c'], float); c[0] = 16 - c[0]; q.boxes.append({**b, 'c': c, 'R': S @ b['R'] @ S, 'faces': [{'east': 'west', 'west': 'east'}.get(f, f) for f in b['faces']]})
    return q.save(A)

# ================================================================ Charms, Herbology
@made
def basket():
    m = new('basket', dict(straw=STRAW, dk=Mat('5A3C18 80582A A67C40 C89C58', strands(.16, .8), .1)))
    m.disc((8, 0, 8), 6, 0, .9, 'dk', 8)
    for i in range(6): m.disc((8, 0, 8), 6.1 + i * .32, .5 + i * 1.5, 2.1 + i * 1.5, 'straw' if i % 2 else 'dk', 12, hollow=1, spin=15 * (i % 2))
    for x, z, a in ring_at(12, 7.2): m.limb((8 + 5.7 * math.cos(a), .3, 8 + 5.7 * math.sin(a)), (8 + 7.7 * math.cos(a), 9.6, 8 + 7.7 * math.sin(a)), .8, 'dk')
    m.disc((8, 0, 8), 8, 9.2, 10.6, 'straw', 12, hollow=1.5)
    for dz in (-.5, .5): m.path([(8 + 7.4 * math.cos(a), 9.6 + 8 * math.sin(a), 8 + dz) for a in np.linspace(0, math.pi, 10)], 1, 'dk' if dz > 0 else 'straw')
    return m.save(A)
@made
def stand():
    m = new('stand', dict(red=VELVET, card=MATS['paper']))
    for x, z, a in ring_at(3, 1, off=.52): m.path([(8, 2.6, 8), (8 + 3.6 * math.cos(a), 2, 8 + 3.6 * math.sin(a)), (8 + 6 * math.cos(a), .5, 8 + 6 * math.sin(a))], 1.4, 'dark', 1); m.mid((8 + 6.1 * math.cos(a), .5, 8 + 6.1 * math.sin(a)), (1.7, 1, 1.7), 'brass')
    m.lathe((8, 0, 8), [(1.7, 1.6, 3), (1.1, 3, 5.4), (1.9, 5.4, 6.2), (1.5, 6.2, 8), (1, 8, 11), (2.4, 11, 12), (6.4, 12, 13.2, 'wood'), (6.8, 13.2, 13.9, 'dark'), (5.6, 13.7, 14.5, 'red')], 'dark')
    m.box((4, 9.4, 1), (12, 13.6, 1.5), 'card', (-12, 0, 0), art={'n': lines(16, 8, (2, 4, 6), 3, margin=2)}); m.mid((8, 13.4, 1.2), (1.2, 1.2, .9), 'wax')
    return m.save(A)
@made
def pot():
    m = new('pot', dict(clay=Mat('5E2A1C 86402A AE5E3C CC8054 E6A678 F8CCA0', lambda c: .14 * (.5 - c.v / c.h) + .12 * (fbm(c.P, 2.4, 5) - .5) - .25 * ((c.P[..., 1] > 5.2) & (c.P[..., 1] < 5.7)), .1), soil=Mat('20120C 342016 4A3022 664632', crust(.2), 0), moss=Mat('3A4A22 54682E 748A40', crust(.2), 0)))
    m.lathe((8, 0, 8), [(5.6, 0, .7), (4.1, .7, 2.4), (4.7, 2.4, 4.4), (5.3, 4.4, 6.6), (5.8, 6.6, 7.6)], 'clay'); m.disc((8, 0, 8), 6.5, 7.4, 10, 'clay', 8, hollow=1.5); m.disc((8, 0, 8), 5.2, 7.5, 9.2, 'soil', 8)
    for i, (x, z, a) in enumerate(ring_at(5, 3.1, off=.4)): m.mid((x, 9.2, z), (1.5, .8, 1.3), 'soil' if i % 2 else 'moss', (0, 40 * i, 12))
    return m.save(A)
@made
def pod():
    """A swollen bulb with veins. The sepals (pod_sepal, hinge at 8 0 8) are closed by the renderer and open when it is picked."""
    M = dict(b=Mat('5A1C40 863058 B2507A D67CA0 F2B0C4 FFE0E4', lambda c: .2 * np.sin(c.u * 2.1 + .8 * noise(c.P, 2, 3)) + .12 * (.5 - c.v / c.h), .08, glow=3), vein=Mat('8C2C5C C45488 F294B8', flatpaint(.1), 0, glow=5), sep=Mat('24421E 3A662C 5A8C3C 86B454 B8DC7E', leaf(), .12), rt=Mat('3A2A1E 58422C 7A6042', strands(.14), .08))
    m = new('pod', M); m.lathe((8, 0, 8), [(2, 1.4, 2.6), (3.2, 2.6, 3.8), (3.9, 3.8, 6.6), (3.5, 6.6, 8), (2.5, 8, 9.2), (1.3, 9.2, 10.2), (.5, 10.2, 11.4, 'vein')], 'b')
    for x, z, a in ring_at(6, 1): m.path([(8 + r * math.cos(a), y, 8 + r * math.sin(a)) for r, y in ((2.2, 2), (3.5, 3.6), (3.95, 5.2), (3.6, 7.4), (2.4, 9))], .55, 'vein', .3)
    for x, z, a in ring_at(5, 1, off=.3): m.path([(8 + r * math.cos(a), y, 8 + r * math.sin(a)) for r, y in ((1.2, 1.4), (3.4, 1), (5.4, .1))], 1, 'rt', .4)
    for x, z, a in ring_at(3, 1, off=1): m.limb((8 + 1.6 * math.cos(a), .8, 8 + 1.6 * math.sin(a)), (8 + 7 * math.cos(a), 2.4, 8 + 7 * math.sin(a)), 3, 'sep', .8, n=4, flat=.16)
    out = m.save(A); m = new('pod_cup', M); m.disc((8, 0, 8), 2.6, 0, 1.2, 'sep'); m.disc((8, 0, 8), 1.9, 1.2, 1.7, 'rt'); m.ball((8, 1.6, 8), 1, 'vein', 6, 3)
    for x, z, a in ring_at(5, 1, off=.3): m.path([(8 + r * math.cos(a), y, 8 + r * math.sin(a)) for r, y in ((1.2, 1.4), (3.4, 1), (5.4, .1))], 1, 'rt', .4)
    out += m.save(A); m = new('pod_sepal', M)
    P = [(8, 0, 8), (8, 2.6, 6.4), (8, 5.6, 6.1), (8, 8, 7), (8, 9.6, 8.2)]
    for i, w in enumerate((3.2, 3.6, 2.8, 1.5)): m.limb(P[i], P[i + 1], w, 'sep', w * .9, over=.12, flat=.2)
    m.path([(p[0], p[1], p[2] - .4) for p in P], .5, 'rt'); return out + m.save(A)
def vines(name, skin):
    """Three thicknesses of one joint, 4 units long, growing up from 8 0 8. The renderer hangs six or seven into a chain."""
    out = []
    for i, (w, v) in enumerate(((2.9, 2.4), (2.2, 1.7), (1.5, .7))):
        m = new(f'vine{name}_{i}', dict(v=skin[0], t=skin[1], l=skin[2]), seed=i + 3)
        m.disc((8, 0, 8), w * .62, -.5, .7, 'v', 6); m.limb((8, 0, 8), (8, 4, 8), w, 'v', v, n=2, over=.15); m.limb((8, .2, 8), (8, 3.9, 8), w * .9, 'v', v * .9, n=2, roll=45)
        for k in range(2 if i else 3):
            a = k * 2.2 + i; y = 1 + k * 1.1; m.limb((8 + w * .42 * math.cos(a), y, 8 + w * .42 * math.sin(a)), (8 + (w * .5 + 1.5) * math.cos(a), y + .9, 8 + (w * .5 + 1.5) * math.sin(a)), .75, 't', .2, n=2)
        if i != 1: pass
        a = 3.6 + i; m.limb((8 + w * .4 * math.cos(a), 2.4, 8 + w * .4 * math.sin(a)), (8 + 4 * math.cos(a), 3.6, 8 + 4 * math.sin(a)), 2.2, 'l', .6, n=3, flat=.18)
        if i == 2: m.limb((8, 4, 8), (8, 6, 8), .7, 'v', .2, n=2)
        out += m.save(A)
    return out
@made
def vine():
    calm = (Mat('16281C 24402A 38603A 54824A 7AA862', strands(.16, .9), .08), Mat('5A6A3A 8C9A54 C4CC86', flatpaint(), 0), Mat('1E4A2A 347240 54A056 84CC74', leaf(), .12))
    wild = (Mat('2A1420 4A1E2A 6E2E34 965044 C07E5C', strands(.18, .9), .1), Mat('B06A3A E8A45A FFE0A0', flatpaint(.2), 0, glow=5), Mat('4A1A20 7A2A2A AE4838 DC7C50', leaf(), .12))
    return vines('', calm) + vines('_wild', wild)
@made
def flower():
    m = new('flower', dict(w=Mat('A88CC8 CCB4E4 ECE0F8 FBF6FF FFFFFF', strands(.1, 1.1), .1, glow=8), i=Mat('D878A8 F4A8C8 FFD8E4 FFF2F0', strands(.1, 1), .1, glow=10), h=Mat('C88A1E F4C444 FFEE9A FFFFE0', crust(.2), .1, glow=14), g=Mat('1E3E30 305E44 4C8660 78B484', leaf(), .12)))
    m.path([(8, 0, 8), (8.5, 3, 8.2), (8.1, 6, 8), (8, 8.2, 7.8)], 1, 'g', .8)
    for i in range(5): leaf_(m, 72 * i + 10, 7.5 - i % 2, 2.8, 'g', .36)
    with m.at((8, 9, 7.8), (-16, 0, 0)):
        for lay, (n, l, w, lift, mat) in enumerate(((8, 5.4, 2.5, .3, 'w'), (7, 4.2, 2.2, 1.5, 'w'), (6, 2.9, 1.7, 2.6, 'i'))):
            for i in range(n):
                with m.at((0, lay * .35, 0), (0, 360 / n * i + lay * 22, 0)): m.limb((0, 0, -.5), (0, lift, -l * .6), w * .8, mat, w, flat=.18); m.limb((0, lift, -l * .6), (0, lift + .5 * lay - .3, -l), w, mat, w * .3, n=2, flat=.18)
        m.disc((0, 0, 0), 1.3, .4, 2, 'h'); [m.limb((.7 * math.cos(a), 1.8, .7 * math.sin(a)), (1.5 * math.cos(a), 3.6, 1.5 * math.sin(a)), .28, 'h') for a in np.linspace(0, TAU, 7)[:-1]]
    return m.save(A)
def caps(name, star):
    m = new(name, dict(st=Mat('8E88A0 B4AEC0 D8D4DC F4F0F0', strands(.12), .1), cap=Mat('1E2A5A 2F4488 4A68B4 7A98D8 B0C8F4', lambda c: gloss(.2)(c) + .1 * (fbm(c.P, 1.6, 4) - .5), .1), gill=Mat('6A6A8E 9090B0 B8B8D0', strands(.26, .7), 0), star=Mat('C8D8FF F0F4FF FFFFFF', flatpaint(.2), 0, glow=9), skirt=Mat('B4AEC0 DCD8E0 FAF8F8', strands(.16), .1)), seed=5)
    def one(x, z, h, r):
        m.lathe((x, 0, z), [(r * .34, 0, h * .2), (r * .27, h * .2, h)], 'st'); m.disc((x, 0, z), r * .93, h - .4, h + .1, 'gill'); m.lathe((x, 0, z), [(r, h, h + r * .26), (r * .88, h + r * .26, h + r * .46), (r * .62, h + r * .46, h + r * .62), (r * .32, h + r * .62, h + r * .72)], 'cap')
        if star:
            for i in range(7): a = i * .9 + x; q = r * (.3 + .58 * (i % 2)); y = h + r * (.64 if i % 2 == 0 else .36); k = r * .2; m.mid((x + q * math.cos(a), y + .15, z + q * math.sin(a)), (k, .5, k), 'star', (0, 0, 0)); m.mid((x + q * math.cos(a), y + .17, z + q * math.sin(a)), (k, .5, k), 'star', (0, 45, 0))
        else: m.disc((x, 0, z), r * .58, h * .58, h * .68, 'skirt'); m.disc((x, 0, z), r * .44, h * .68, h * .76, 'skirt')
    one(7.4, 8.4, 6.2, 5.4); one(12.6, 5, 4, 2.7); one(4, 3.6, 2.8, 2); return m.save(A)
@made
def starcap(): return caps('starcap', True)
@made
def dullcap(): return caps('dullcap', False)
def leaf_up(m, a, r, l, w, mat, c=(8, 8), y=11., up=.7):
    with m.at((c[0], y, c[1]), (0, a, 0)): m.limb((0, 0, 0), (0, l * up, -r * .6), w * .6, mat, w, n=2, flat=.16); m.limb((0, l * up, -r * .6), (0, l * up * .9, -r), w, mat, w * .25, n=3, flat=.16)
def root_child(name, held):
    """A mandrake: wrinkled forked root, a squeezed-up face, thin rootlets, big leaves."""
    M = dict(r=Mat('4A2E1E 6E4A30 967048 BC9664 DCBE8C F2DEB4', lambda c: .2 * np.sin(c.P[..., 1] * 3.1 + 1.6 * noise(c.P, 1.8, 4)) + .16 * (fbm(c.P, 1.4, 6) - .5), .1), d=Mat('1C100E 2E1A16 4A2A22', flatpaint(-.1), 0), to=Mat('8A3A3A B85A50', flatpaint(), 0), l=Mat('1E3E1C 32602A 4E8A3A 78B452 AEDC78', leaf(), .14), h=Mat('5E4028 866040', strands(.1), 0))
    m = Item((L if not held else '') + name, mats=M, seed=8)
    m.lathe((8, 0, 8), [(2.5, 2.8, 4), (3.3, 4, 5.8), (2.9, 5.8, 7), (3.5, 7, 9.2), (3, 9.2, 10.6), (1.9, 10.6, 11.6)], 'r')
    m.path([(6.8, 3.4, 8), (5.9, 1.8, 7.6), (5.8, .5, 7.1)], 2, 'r', 1.1); m.path([(9.3, 3.4, 8), (10.4, 2, 8.3), (10.2, .3, 7.8)], 2.1, 'r', 1)                                              # legs, uneven
    m.path([(5.2, 6.4, 7.8), (3, 6.2, 7), (2.2, 8.2, 6.4), (2.6, 9.6, 6)], 1.5, 'r', .7); m.path([(10.9, 6.2, 7.8), (13.1, 5.2, 7.2), (13.8, 3, 6.6)], 1.5, 'r', .7)
    for p, a in (((2.6, 9.6, 6), 2), ((13.8, 3, 6.6), -1.4)): [m.limb(p, (p[0] + .9 * math.cos(a + k), p[1] + 1 * math.sin(a + k), p[2] - .3), .4, 'r', .2) for k in (-.7, 0, .7)]
    for i in range(7): a = i * .9 + .3; m.limb((8 + 2.6 * math.cos(a), 3.4 + i % 3 * 2.2, 8 + 2.6 * math.sin(a)), (8 + 4.9 * math.cos(a), 2 + i % 3 * 2.2, 8 + 4.9 * math.sin(a)), .35, 'h', .15, n=2)
    m.limb((5.5, 9, 4.6), (7.3, 8.3, 4.5), .6, 'd'); m.limb((10.5, 9.1, 4.6), (8.8, 8.3, 4.5), .6, 'd'); m.limb((5.4, 9.9, 4.9), (7.5, 9, 4.5), .9, 'r'); m.limb((10.6, 10, 4.9), (8.6, 9, 4.5), .9, 'r'); m.mid((8, 7.9, 4.3), (1.1, 1.2, .9), 'r')
    m.mid((8, 6.1, 4.75), (2.7, 1.9, .5), 'd'); m.mid((8, 5.55, 4.6), (1.5, .6, .4), 'to'); m.mid((8, 7.15, 4.6), (3.1, .5, .6), 'r'); m.mid((8, 5, 4.7), (2.6, .5, .6), 'r')
    for i, (a, l, r) in enumerate(((10, 5.6, 5.6), (80, 4.4, 6), (150, 6.2, 4.6), (215, 4.8, 6.2), (290, 5.4, 5.2), (330, 7, 2.6))): leaf_up(m, a, r, l, 3.1, 'l')
    return (m.pose((16, 158, 0), 7, held='pinch') if held else m).save(A)
@made
def mandrake(): return root_child('mandrake', True) + root_child('mandrake', False)
@made
def snare_seed():
    m = Item('snare_seed', mats=dict(b=Mat('2A3A1A 42582A 62803C 8CAA56 BCD484', crust(.16), .1), t=Mat('4A2A1A 7E4A28 B87C42 F0C888', strands(.1), 0), s=Mat('A8E05A DCFF9A FFFFE0', flatpaint(.1), 0, 0, glow=13), c=Mat('3A5A24 5E8A38 90BC58', leaf(), .1)))
    m.ball((8, 7, 8), 4.4, 'b', 8, 6); m.disc((8, 7, 8), 4.55, -.3, .3, 's', 8, 'z')
    for lay, n, e in ((-.75, 5, 0), (-.1, 7, .4), (.6, 6, .2)):
        for i in range(n):
            a = TAU * i / n + e; q = math.cos(lay); d = np.array([q * math.cos(a), math.sin(lay), q * math.sin(a)]); p = np.array([8, 7, 8]) + d * 4.1
            if abs(p[2] - 8) < .8: continue
            m.limb(p, p + d * 2.1, 1, 't', .6); m.limb(p + d * 2, p + d * 2.5 + np.array([0, 1.1, 0]), .6, 't', .2)
    m.path([(8, 11, 8), (8.3, 12.8, 8), (9.4, 14, 8.2)], .8, 'c', .5)
    for a in (40, 200): leaf_up(m, a, 3.6, 2, 2, 'c', y=11)
    return m.pose((18, 150, 0), 5, held='carry').save(A)
@made
def earmuffs():
    M = dict(f=Mat('A84C6C CC7494 E8A0B6 F8CCD6 FFF0F0', lambda c: .3 * (noise(c.P, .55, 3) - .5) + .1 * (.5 - c.v / c.h), .05), i=Mat('6A3048 8E4662 B06480', crust(.1), 0), w=Mat('3A2A24 5C4234 7E5E48 A4805E', leather(), .1), brass=BRASS)
    m = Item('earmuffs', mats=M)
    # Heads are square: the band goes straight up, turns at rounded corners and lies flat on top, just outside the second layer of a skin (half width 9 here, at the scale below).
    for w, mat, r, dz in ((1, 'brass', 10.5, 2.2), (.8, 'w', 9.95, 2.9)):
        P = [(8 + q * (r - c), 8 + h, 8) for q, c, h in ((1, 0, 1), (1, 0, r - 3), (1, .9, r - .9), (1, 3, r), (-1, 3, r), (-1, .9, r - .9), (-1, 0, r - 3), (-1, 0, 1))]
        for a, b in zip(P, P[1:]): a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); ang = math.degrees(math.atan2(d[1], d[0])); q = (a + b) / 2; m.mid(q, (np.linalg.norm(b - a) + .35, w * .6, dz), mat, (0, 0, ang))
    for q in (-1, 1):
        x = 8 + q * 10.6; m.mid((x + q * .3, 12.4, 8), (1, 1.1, 1.5), 'brass')
        with m.at((x, 8.2, 8)):
            m.disc((0, 0, 0), 3.5, -1.2 if q < 0 else -.4, .4 if q < 0 else 1.2, 'f', 8, 'x'); m.disc((0, 0, 0), 2.6, -1.9 if q < 0 else -.4, .4 if q < 0 else 1.9, 'f', 8, 'x'); m.disc((0, 0, 0), 2.7, -.4 if q < 0 else -1, 1 if q < 0 else .4, 'i', 8, 'x'); m.disc((0, 0, 0), .9, -2.3 if q < 0 else 1.8, -1.8 if q < 0 else 2.3, 'brass', 8, 'x')
            for i in range(10): a = TAU * i / 10; m.mid((q * .5, 3.35 * math.cos(a), 3.35 * math.sin(a)), (1.3, 1.2, 1.2), 'f', (30 * i, 20, 0))
    head = {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [.8] * 3}
    return m.pose((14, 155, 0), 7, held='carry', head=head).save(A)
@made
def thorns():
    m = new('thorns', dict(s=Mat('1E120E 32201A 4A3226', crust(.2), 0), b=Mat('2A1418 46202A 66323A 8C5250', strands(.16), .08), t=Mat('7A4A3A B47A5C F0CCA0', flatpaint(.1), 0), r=Mat('7A101C B0202E E04C50', gloss(.2), .1, glow=4)), seed=3)
    m.box((.3, 0, .3), (15.7, .9, 15.7), 's')
    for i, (p0, p1, p2, p3) in enumerate((((1, 0, 2), (4, 7, 3), (10, 9, 5), (14.5, 1, 4)), ((14, 0, 9), (11, 8, 8), (5, 11, 10), (1, 1, 12)), ((3, 0, 14.5), (6, 6, 11), (11, 7, 13), (15, .6, 14)), ((8, 0, 1), (6, 6, 6), (9, 12, 8), (12, 15, 11)), ((2, 0, 7), (3, 7, 8), (2, 12, 5), (4.4, 14.5, 3)))):
        P = [np.array(p, float) for p in (p0, p1, p2, p3)]; Q = [(1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3] for t in np.linspace(0, 1, 7)]; m.path(Q, 1.6, 'b', 1)
        for k in range(1, 6): d = np.array([math.cos(k * 2.3 + i), .5, math.sin(k * 2.3 + i)]); m.limb(Q[k], Q[k] + d * 2.1, .7, 't', .15, n=2)
        if i % 2 == 0: m.ball(Q[3] + np.array([0, 1, 0]), .85, 'r', 6, 3)
    return m.save(A)
@made
def water():
    m = new('water', dict(b=STONE, w=Mat('123E62 1E5C8A 2F84B0 58B0CE A0DEEA', lambda c: .2 * np.sin(c.P[..., 2] * 1.3 + 1.4 * np.sin(c.P[..., 0] * .7)) , 0, glow=2), f=Mat('C8ECF2 F4FFFF', flatpaint(.1), 0)), px=1.5)
    m.box((0, 0, 0), (16, .9, 16), 'b'); m.box((1, .9, 1), (15, 1.9, 15), 'w')
    for q in range(4):
        with m.at((8, 0, 8), (0, 90 * q, 0)): [m.box((-8 + i * 4 + .1, 0, -8), (-4 + i * 4 - .1, 2.5 + .3 * (i % 2), -6.8), 'b') for i in range(4)]
    for x, z, w, a in ((4.5, 5, 3.4, 12), (10.6, 9.6, 3, -14), (6, 12, 2.4, 6), (11, 4.4, 2, 20)): m.mid((x, 2, z), (w, .3, .6), 'f', (0, a, 0)); m.mid((x + w * .5, 2, z + .5), (w * .5, .3, .5), 'f', (0, a + 24, 0))
    return m.save(A)
@made
def bridge():
    m = new('bridge', dict(w=Mat('4A3020 6E4A30 92683F B68C58 D4B07C', woodgrain(), .12), i=IRON)); [m.box((x, 0, .2), (x + 1.6, 1.4, 15.8), 'dark') for x in (1.4, 13)]
    for i in range(5): m.box((.1 + .2 * (i % 2), 1.3, i * 3.2 + .2), (15.8 - .2 * (i % 3), 2.7 + .12 * (i % 2), i * 3.2 + 3), 'w', (0, (i % 3 - 1) * .8, 0)); [m.mid((x, 2.9, i * 3.2 + 1.6), (.8, .4, .8), 'i') for x in (2.2, 13.8)]
    return m.save(A)

# ================================================================ Defence, Potions
@made
def lantern():
    m = new('lantern', dict(i=IRON, fl=Mat('E0662A F8A83C FFE08A FFFFE0', lambda c: .5 - c.v / c.h, 0, 0, glow=15), g=MATS['glass'], wax=Mat('C8B890 E8DCB8 FFF8DC', grain(.06), .1, glow=6), brass=BRASS))
    m.lathe((8, 0, 8), [(4.6, 0, .8), (4, .8, 1.6)], 'i'); [m.mid((x, .3, z), (1.2, .8, 1.2), 'brass') for x, z, a in ring_at(4, 4.1, off=.785)]
    for x, z, a in ring_at(6, 3.7): m.limb((x, 1.4, z), (x, 9.2, z), .55, 'i')
    m.lathe((8, 0, 8), [(1.3, 1.5, 4.2, 'wax'), (.3, 4.2, 4.9, 'i')], 'wax'); m.mid((8, 5.9, 8), (1.5, 2, 1.5), 'fl', (0, 45, 0)); m.mid((8, 7.2, 8), (.8, 1.6, .8), 'fl', (0, 20, 0)); m.disc((8, 0, 8), 3.3, 1.7, 9, 'g', 6)
    m.lathe((8, 0, 8), [(4.5, 9, 9.8), (3.8, 9.8, 10.6), (2.8, 10.6, 11.4), (1.6, 11.4, 12.2), (.7, 12.2, 13)], 'i'); m.disc((8, 0, 8), 4.65, 9.2, 9.5, 'brass')
    m.path([(8 + 2.2 * math.cos(a), 13.6 + 2 * math.sin(a), 8) for a in np.linspace(-.9, math.pi + .9, 9)], .55, 'brass'); return m.save(A)
@made
def wardrobe():
    """Crooked, narrow, clawed. Drawn 1.5 times as large: three blocks tall. The doors are one model, mirrored by the renderer: hinge at x 8, 0, z 8, the leaf goes to +x."""
    W = dict(w=Mat('170F12 2A1C1C 402C28 5C4234 7C5E46 A08260', woodgrain(.2), .14), d=Mat('0E090C 1C1214 2E2020 443230', woodgrain(.2), .1), void=Mat('040408 08080E 0E0E18', flatpaint(-.2), 0, 0), cut=Mat('7C5E46 A8875E', flatpaint(), 0, 0), brass=MET('3A2410 5E3E18 8A6226 B48A3E DCBC70', .2), glass=Mat('2A3A4A 42586A 6A8698 A8C4CE E0F0F2', lambda c: .3 * ((c.u + c.v) % 5 < 1) + .2 * (.5 - c.v / c.h), .1, glow=2), iron=IRON)
    m = new('wardrobe', W)
    with m.at((8, 0, 8), (0, 0, -1.6)):
        m.box((-6.6, 2.6, -4.4), (6.6, 26, 5), 'd', faces='sweud'); m.box((-5.8, 3.2, -4.5), (5.8, 25.4, -4.3), 'void')
        for q in (-1, 1):
            m.box((q * 5.8, 2.6, -5.4), (q * 7.3, 26.4, 5.4), 'w'); m.lathe((q * 6.9, 0, -5.4), [(1, 3, 4.4), (.7, 4.4, 24), (1, 24, 26)], 'w'); [m.disc((q * 6.9, 0, -5.4), .95, y, y + .7, 'w') for y in (9, 14.5, 20)]
            m.path([(q * 6.3, 3.2, -5), (q * 7.2, 1.8, -6.2), (q * 6.8, .6, -6.8)], 2, 'w', 1.5); [m.limb((q * 6.8 + k, .8, -7), (q * 6.8 + k * 1.5, .1, -8.2), .6, 'brass', .25, n=2) for k in (-.7, 0, .7)]; m.box((q * 5.6, 0, 3), (q * 7.2, 3, 5), 'w')
        m.box((-7.4, 1.8, -5.6), (7.4, 3.3, 5.2), 'w'); m.box((-7.8, 25.8, -6), (7.8, 27, 5.6), 'w'); m.box((-7.2, 27, -5.4), (7.2, 27.6, 5), 'd')
        for i in range(-3, 4): h = 3.7 - .45 * i * i; m.box((i * 2 - 1.05, 27.2, -5.4), (i * 2 + 1.05, 27.6 + max(.3, h), -4.3), 'w', (0, 0, -i * 5))
        m.mid((0, 29.2, -5.6), (2.3, 2.1, .9), 'w', (0, 0, 45)); [m.mid((q * .7, 29.4, -6.15), (.7, .45, .3), 'brass', (0, 0, q * 24)) for q in (-1, 1)]; m.mid((0, 28.4, -6.1), (1.3, .4, .3), 'brass')        # a face in the carving
        for q in (-1, 1): m.path([(q * 1.6, 28.6, -5.2), (q * 4, 29.6, -5.4), (q * 6, 28.2, -5.4), (q * 7.3, 29.4, -5.4), (q * 7, 30.6, -5.2)], 1, 'w', .6)
        for y in (8, 17): m.box((-5.4, y, -4.6), (5.4, y + .4, -4.35), 'd')
    out = m.save(A); m = new('wardrobe_door', W)
    with m.at((8, 0, 8)):
        m.box((0, .2, -.6), (5.7, 22, .5), 'w'); m.box((.9, 1.2, -1), (4.9, 9, -.5), 'd'); [m.box(a, b, 'w') for a, b in (((.5, .8, -1.2), (5.3, 1.5, -.5)), ((.5, 8.6, -1.2), (5.3, 9.4, -.5)), ((.5, .8, -1.2), (1.2, 21.4, -.5)), ((4.6, .8, -1.2), (5.3, 21.4, -.5)), ((.5, 20.7, -1.2), (5.3, 21.4, -.5)))]
        m.box((1.2, 9.6, -.9), (4.6, 20.6, -.55), 'glass'); m.limb((1.4, 18, -1), (4.4, 12.5, -1), .2, 'cut'); m.limb((2.8, 15.4, -1), (4.5, 16.6, -1), .2, 'cut')
        for i in range(4): m.limb((1.4 + i * .8, 7.8, -1.05), (1 + i * .8, 3 + i * .5, -1.05), .25, 'cut')
        m.disc((5, 10.9, -1.3), .7, -.4, .4, 'brass', 8, 'z'); m.mid((5, 9.6, -1.5), (.5, 1.6, .5), 'brass'); [m.mid((.4, y, -.8), (1.5, 1.1, .7), 'iron') for y in (3.4, 18.6)]
    return out + m.save(A) + other(m, 'wardrobe_door_r')
def round_pot(m, c=(8, 8), big=1.):
    k = big; m.lathe((c[0], 0, c[1]), [(3.6 * k, 1.8 * k, 2.7 * k), (5.4 * k, 2.7 * k, 3.9 * k), (6.6 * k, 3.9 * k, 5.2 * k), (7.1 * k, 5.2 * k, 7.6 * k), (6.7 * k, 7.6 * k, 9 * k)], 'i', 8)
    m.disc((c[0], 0, c[1]), 6.1 * k, 9 * k, 10.2 * k, 'i', 8, hollow=1.2 * k); m.disc((c[0], 0, c[1]), 6.9 * k, 10 * k, 11.3 * k, 'i', 8, hollow=1.9 * k); m.disc((c[0], 0, c[1]), 7.25 * k, 6.1 * k, 6.6 * k, 'j', 8)
@made
def cauldron():
    m = new('cauldron', dict(i=IRON, j=MET('24262E 3E424C 5A606C 7C8490', .1), w=Mat('12323E 1E5060 2E7484 58A4A8 A8E0D8', liquid(), 0), e=Mat('3A1A12 8A2E16 E0662A FFB84A', crust(.3), 0, 0, glow=11), log=MATS['bark']))
    round_pot(m); m.disc((8, 0, 8), 5.4, 8.6, 9.4, 'w', 8)
    for x, z, a in ring_at(3, 4.6, off=.52): m.limb((8 + 4 * math.cos(a), 3.2, 8 + 4 * math.sin(a)), (8 + 5.6 * math.cos(a), .1, 8 + 5.6 * math.sin(a)), 1.5, 'j', 1.1, n=2)
    for q in (-1, 1): m.mid((8 + q * 7.1, 9, 8), (1.1, 1.6, 2), 'j'); m.path([(8 + q * (7.9 + .9 * math.sin(t)), 8.8 - 1.5 + 1.5 * math.cos(t), 8 + 1.7 * math.sin(t * 1.0) * 0 + 1.6 * math.sin(t - 1.57) * 0 + 0) for t in np.linspace(0, math.pi, 5)], .6, 'j')
    for i, (a, b) in enumerate((((4, .7, 6), (12, .7, 10)), ((4, .7, 10.4), (12, .9, 5.8)), ((8, .6, 3.6), (8, 1, 12.4)))): m.limb(a, b, 1.3, 'log'); m.mid((7 + i, .9, 7.4 + i * .5), (1.6, .8, 1.6), 'e', (0, 30 * i, 0))
    return m.save(A)
@made
def ladle():
    """Hangs with the bowl at 8 0 8 and the handle up: the renderer leans and turns it."""
    m = new('ladle', dict(w=Mat('5A3A20 80562F A67A48 CAA06A E8C898', woodgrain(.14), .14), brass=BRASS)); m.limb((8, 1.2, 8), (8, 15.5, 8), .9, 'w', .75, n=3); m.lathe((8, 0, 8), [(1.2, -.8, 0), (1.9, 0, 1.2)], 'w'); m.disc((8, 0, 8), 1.05, 11.6, 12.2, 'brass'); m.ball((8, 15.9, 8), .75, 'w', 6, 3); return m.save(A)
@made
def brew():
    """What is in a pot, in any colour: the liquid, a bubble, a puff of smoke."""
    m = new('liquid', dict(t=Mat('8C8C92 ACACB0 CCCCCE E8E8EA FFFFFF', lambda c: .24 * np.sin(np.hypot(c.P[..., 0] - 8, c.P[..., 2] - 8) * 1.7 + 1.2 * np.arctan2(c.P[..., 2] - 8, c.P[..., 0] - 8)) + .1 * (noise(c.P, 1.6, 3) - .5), 0, 0, glow=6, tint=True))); m.disc((8, 0, 8), 5.7, 7.6, 8, 't', 8); out = m.save(A)
    m = new('bubble', dict(t=Mat('A8A8AE D0D0D4 F4F4F6 FFFFFF', gloss(.3), .14, glow=7, tint=True), w=MATS['white'])); m.ball((8, 8, 8), 4, 't', 8, 5); m.mid((6.4, 10.4, 5), (1.3, 1.3, .8), 'w'); out += m.save(A)
    m = new('puff', dict(t=Mat('9C9CA4 B8B8BE D4D4D8 ECECEE FFFFFF', lambda c: .28 * (c.P[..., 1] - 8) / 8 + .16 * (fbm(c.P, 2.4, 5) - .5), 0, .5, tint=True, glow=4))); [m.ball(c, r, 't', 8, 4) for c, r in (((8, 8, 8), 4.6), ((4.6, 7, 7), 3), ((11.2, 7.4, 9), 3.2), ((8.6, 11, 6.6), 2.9), ((7, 6.4, 11.4), 2.8), ((9, 6, 4.6), 2.6))]; return out + m.save(A)
@made
def jar():
    """A labelled jar; the renderer puts the ingredient inside. The label looks north."""
    m = new('jar', dict(g=Mat('9CC0C8 B8D8DE D8EEF2 F4FCFE FFFFFF', glassy(), .3, 0, 64, jitter=0), rim=MATS['rim'], cork=Mat('7A5636 9C7448 BE9462 DCB888', crust(.2), .1), p=MATS['paper'], brass=BRASS))
    m.disc((8, 0, 8), 5.2, 0, .8, 'rim'); m.lathe((8, 0, 8), [(5.2, .8, 11)], 'g'); m.disc((8, 0, 8), 4.4, 11, 11.8, 'rim', hollow=1); m.disc((8, 0, 8), 4.8, 11.8, 12.6, 'rim', hollow=1.3); m.lathe((8, 0, 8), [(3.6, 11.6, 13.8), (4, 13.8, 14.4)], 'cork')
    m.box((4.9, .9, 2.5), (11.1, 3.7, 2.9), 'p', art={'n': lines(12, 6, (2, 4), 5, margin=1)}); m.disc((8, 0, 8), 4.65, 10.2, 10.8, 'brass'); return m.save(A)
@made
def bottle():
    m = new('bottle', dict(t=TINT, g=Mat('A8C8D0 C2DCE2 DCEEF2 F2FBFD FFFFFF', glassy(), .34, 0, 70, jitter=0), rim=MATS['rim'], cork=Mat('7A5636 9C7448 BE9462 DCB888', crust(.2), .1), p=MATS['paper'], thread=MATS['red']))
    m.lathe((8, 0, 8), [(3.4, 1.2, 2), (4.2, 2, 3.4), (4.5, 3.4, 5.4), (4, 5.4, 6.8)], 't'); m.lathe((8, 0, 8), [(3.8, .7, 1.2), (4.7, 1.2, 2.2), (5.1, 2.2, 6), (4.5, 6, 7.4), (3.4, 7.4, 8.5), (2.2, 8.5, 9.4)], 'g')
    m.lathe((8, 0, 8), [(1.8, 9.4, 11.6, 'g'), (2.3, 11.6, 12.4, 'rim'), (1.5, 12, 14.4, 'cork')], 'g'); m.disc((8, 0, 8), 2, 9.6, 10.2, 'thread'); m.box((5.6, 2.8, 2.6), (10.4, 5.8, 2.9), 'p', art={'n': lines(10, 6, (2, 4), 8)}); m.mid((9.9, 9, 5.9), (.4, 2, .4), 'thread', (0, 0, 20)); return m.save(A)

# ================================================================ things that are lifted, turned and sorted
@made
def goblet():
    M = dict(b=Mat('5A3408 8E5A14 C48A28 EBB844 FFDE80 FFF6CC', lambda c: .2 * (.5 - c.v / c.h) * (c.N not in ('up', 'down')) + .05 * (fbm(c.P, 2, 3) - .5), .2, jitter=.03), r=VELVET, j=Mat('5A0E1E 9C1E30 E04858 FFA0A0', gloss(.3), .1, glow=4), dk=Mat('3A2008 5E3A10', flatpaint(), 0), w=Mat('3A0A18 5E1428 8A2438', liquid(), 0)); G = (8, 0, 8)
    m = new('goblet', M); foot = [(4.2, 0, .7), (3.5, .7, 1.3), (1.9, 1.3, 2), (1, 2, 4), (1.8, 4, 5), (1, 5, 6.3)]; m.lathe(G, foot + [(2.2, 6.3, 7.1), (3.4, 7.1, 8), (4.1, 8, 9.2)], 'b'); m.disc(G, 4.3, 9.2, 13.4, 'b', 8, hollow=.9); m.disc(G, 4.7, 13.2, 14.2, 'b', 8, hollow=1.2); m.disc(G, 3.6, 9, 12, 'w')
    for x, z, a in ring_at(6, 4.35): m.mid((x, 10.9, z), (.9, 1.3, .9), 'j' if round(a * 3 / math.pi) % 2 == 0 else 'b', (45, -math.degrees(a), 0))
    m.disc(G, 4.45, 9.3, 9.8, 'b'); out = m.save(A); m = new('goblet_broken', M); m.lathe(G, foot[:4], 'b'); m.limb((8, 3.6, 8), (8.7, 5.4, 8.3), 1.7, 'b', .9, n=2)
    for (x, z, a, t, k), h in zip(((12.4, 9, 20, 76, 1), (3.2, 5, 130, 82, .8), (4.6, 12.4, 220, 70, .9), (11.6, 3.2, 300, 84, .7)), (4.4, 3.4, 4, 3)):
        with m.at((x, .9, z), (0, a, 0), k):
            with m.at((0, 0, 0), (t, 0, 0)):
                for i in range(3): m.box((-1.7, -h / 2, -4.3), (1.7, h / 2 - .9 * (i % 2), -3.4), 'b', (0, 45 * (i - 1), 0), (0, 0, 0)) if False else m.mid(((i - 1) * 2.3, -.3 * abs(i - 1), .55 * abs(i - 1)), (2.5, h - .8 * i, .8), 'b', (0, (i - 1) * 26, 0))
    for x, z in ((6, 2.6), (13.6, 12), (2, 9)): m.mid((x, .4, z), (.9, .8, .8), 'j', (20, 40 * x, 10))
    return out + m.save(A)
@made
def bird():
    """A plump blue tit. Wings apart (bird_wing, hinge at 8 8 8, stretched to -x)."""
    M = dict(b=Mat('1E3468 2F5298 4A78C4 7CA6E4 B8D4F8', strands(.14, .9), .1), y=Mat('B8862A DCB44A F6DA7C FFF2B8', crust(.12), .08), w=Mat('A8B0C8 D4DAE8 F4F6FC FFFFFF', grain(.06), .1), k=Mat('10121C 20243A', flatpaint(.3), 0), be=Mat('5A3E1E 8E6830 C89C50', gloss(.2), .1))
    m = new('bird', M); m.ball((8, 7.6, 8.6), 3.9, 'b', 8, 5, .95); m.ball((8, 6.9, 7.2), 3.4, 'y', 8, 5); m.ball((8, 12, 5.6), 3, 'w', 8, 5); m.lathe((8, 0, 5.8), [(2.9, 13, 13.9), (2.1, 13.9, 14.8), (1, 14.8, 15.3)], 'b'); m.disc((8, 0, 5.6), 3.1, 11.5, 12.2, 'k')
    m.limb((8, 11.6, 3), (8, 11.2, 1), 1.1, 'be', .4, n=2); [m.mid((8 + q * 1.9, 12.3, 3.2), (.7, 1, .7), 'k') for q in (-1, 1)]; [m.mid((8 + q * 2, 12.6, 2.9), (.3, .3, .3), 'w') for q in (-1, 1)]
    for i in range(3): m.limb((8 + (i - 1) * .8, 7.4, 11.6), (8 + (i - 1) * 1.5, 7, 17.4 - abs(i - 1)), 1.7, 'b', 1.3, n=2, flat=.3)
    for q in (-1, 1): m.limb((8 + q * 1.5, 4.4, 8), (8 + q * 1.5, 2.6, 7.6), .55, 'be'); [m.limb((8 + q * 1.5, 2.6, 7.6), (8 + q * 1.5 + k, 2.2, 5.8 + abs(k) * .5), .4, 'be') for k in (-.8, 0, .8)]
    out = m.save(A); m = new('bird_wing', M)
    for i, (l, w) in enumerate(((5.6, 1.5), (6.2, 1.5), (5.8, 1.4), (4.6, 1.3), (3.2, 1.2))): m.limb((8, 8 - i * .1, 6 + i * 1.1), (8 - l, 8.3 - i * .1, 6.8 + i * 1.5), w, 'b' if i % 2 else 'w' if i == 2 else 'b', w * .6, n=2, flat=.3)
    m.limb((8.2, 8.2, 5.6), (4.4, 8.6, 6), 1.6, 'b', 1, n=2); return out + m.save(A) + other(m, 'bird_wing_r')
@made
def stone():
    m = new('stone', dict(s=STONE, m=Mat('3A4A26 566A34 7C8E4C A8B870', crust(.24), 0), r=Mat('3A6A8A 7AC0D8 D0F4FA', flatpaint(.1), 0, glow=7)), seed=2)
    for c, s_, r in (((8, 5.6, 8), (10.4, 6.4, 9), (4, 14, -3)), ((7, 8, 8.4), (7.6, 6, 7.4), (-8, 40, 6)), ((10.4, 5, 7), (6.4, 6.4, 7), (10, -24, 12)), ((5, 4.4, 9.4), (6, 5, 6.4), (-6, 20, -10)), ((8, 10.6, 8), (4.6, 2.4, 4.6), (4, 24, -6))): m.mid(c, s_, 's', r)
    for c, s_, r in (((7, 11, 8.6), (4.4, 1, 3.6), (-8, 40, 6)), ((11.6, 8.3, 7.4), (3.4, .9, 3.4), (10, -24, 12)), ((3.6, 6.9, 9.6), (3, .8, 3), (-6, 20, -10))): m.mid(c, s_, 'm', r)
    for a, b in (((6.4, 9, 3.55), (6.4, 5, 3.2)), ((6.4, 9, 3.55), (8.8, 7.6, 3.2)), ((8.8, 7.6, 3.2), (6.4, 6.6, 3.3)), ((6.6, 6.6, 3.3), (9, 4.6, 3.1))): m.limb(a, b, .6, 'r')
    return m.save(A)
@made
def flame():
    F = lambda a: Mat(a, lambda c: .5 * (.5 - c.v / c.h) + .16 * (noise(c.P, 1.6, 2) - .5), 0, 0, glow=15); m = new('flame', dict(o=F('A8280E E0501A F8842A FFB84A'), y=F('F08A24 FFC044 FFE88A FFFFD8'), log=MATS['bark'], c=Mat('30100A 8A2A12 E86A24', crust(.3), 0, glow=10)))
    for i, a in enumerate((20, 80, 140)): m.mid((8, 1.4 + i * .2, 8), (11, 1.7, 1.9), 'log', (0, a, 0)); m.disc((8, 0, 8), 3, .6, 2.4, 'c')
    for i, (x, z, h, w, lx, lz) in enumerate(((8, 8, 12, 4.4, .6, 0), (5.2, 7.2, 8, 3, -1.2, -.4), (10.8, 8.8, 8.6, 3, 1.1, .6), (7.4, 10.8, 7, 2.8, -.3, 1), (8.8, 5.2, 6.4, 2.6, .5, -1))):
        P = [(x + lx * t * t * 1.6 + .7 * math.sin(t * 5 + i), 2 + h * t, z + lz * t * t * 1.6) for t in np.linspace(0, 1, 5)]; m.path(P, w, 'o', .7); m.path([(p[0], p[1] * .62 + .8, p[2] - .9 if i == 0 else p[2]) for p in P], w * .72, 'y', .5)
    return m.save(A)
@made
def cushion():
    m = new('cushion', dict(r=VELVET, brass=BRASS, g=Mat('8A5A14 C99A3A F2D078', strands(.2, .6), 0)))
    for s_, y0, y1 in ((12.6, 6.4, 9.6), (11.6, 5.2, 10.8), (9, 4.4, 11.6), (5.4, 4, 12)): m.box((8 - s_ / 2, y0, 8 - s_ / 2), (8 + s_ / 2, y1, 8 + s_ / 2), 'r'); m.box((8 - s_ / 2 - .5, y0 + .3, 8 - s_ / 2 + 1), (8 + s_ / 2 + .5, y1 - .3, 8 + s_ / 2 - 1), 'r'); m.box((8 - s_ / 2 + 1, y0 + .3, 8 - s_ / 2 - .5), (8 + s_ / 2 - 1, y1 - .3, 8 + s_ / 2 + .5), 'r')
    for q in range(4):
        with m.at((8, 8, 8), (0, 90 * q, 0)): m.box((-6.6, -.35, -6.95), (6.6, .35, -6.3), 'g'); m.mid((6.9, 0, 6.9), (1.6, 1.6, 1.6), 'g', (0, 45, 0)); m.limb((7.3, -.4, 7.3), (8.2, -2.6, 8.2), 1.2, 'g', 1.7, n=2)
    for y in (3.9, 12.1): m.disc((8, y, 8), 1, -.3, .3, 'brass')
    return m.save(A)
@made
def book():
    m = new('book', dict(c=Mat('3A1020 5E1A2C 842C3C A84A50 CC7468', leather(), .18), p=Mat('A88E5E CDB484 EADCB0 FBF2D4', lambda c: .2 * np.where(np.floor(c.v * 2) % 2 == 0, 1, -1), 0), brass=BRASS, rib=Mat('1E4A6A 3A7AA0 6AB0CC', cloth(), .1)))
    m.box((2.2, 5, 1.2), (14, 6, 14.8), 'c'); m.box((2.2, 10.2, 1.2), (14, 11.2, 14.8), 'c'); m.box((2.9, 6, 1.9), (13.4, 10.2, 14.1), 'p'); [m.mid((13.9 - .3 * abs(k), 8.1 + k * 1.9, 8), (1.4, 1.9, 13.6), 'c', (0, 0, -k * 14)) for k in (-1, 0, 1)]; [m.box((14, 5.4, z), (14.9, 10.8, z + .9), 'c') for z in (3, 7.5, 12)]
    for y, e in ((11.2, .4), (4.6, .4)): [m.mid((x, y + e / 2 if y > 8 else y + .2, z), (2, .5, 2), 'brass') for x in (3.2, 12.8) for z in (2.2, 13.8)]
    m.disc((8, 0, 8), 2.5, 11.2, 11.6, 'brass'); m.mid((8, 11.75, 8), (1.9, .5, 1.9), 'c', (0, 45, 0)); [m.box((1.3, 7.2, z), (4, 9, z + 1.4), 'brass') for z in (4, 10.6)]; m.box((7, 5.6, .6), (7.9, 6.2, 2), 'rib'); m.box((7, 2.6, .5), (7.9, 6, .9), 'rib'); return m.save(A)
@made
def weight():
    m = new('weight', dict(i=IRON, brass=BRASS)); m.lathe((8, 0, 8), [(6.4, 0, 1.2), (5.9, 1.2, 7.6), (5.2, 7.6, 8.8), (3.6, 8.8, 9.8), (1.8, 9.8, 11)], 'i'); m.path([(8 + 2.3 * math.cos(a), 12.6 + 2.2 * math.sin(a), 8) for a in np.linspace(-1.1, math.pi + 1.1, 11)], 1, 'i'); m.disc((8, 4.6, 2.2), 2.4, -.4, .4, 'brass', 8, 'z'); m.disc((8, 0, 8), 6.05, 1.6, 2.2, 'brass')
    for a, b in (((7.2, 5.6, 1.7), (8, 3.4, 1.7)), ((8.8, 5.6, 1.7), (8, 3.4, 1.7))): m.limb(a, b, .5, 'i')
    return m.save(A)
@made
def bell():
    m = new('bell', dict(b=BRASS, i=IRON, d=MATS['dark']))
    for q in (-1, 1): m.limb((8 + q * 6.9, 0, 8), (8 + q * 6.2, 19, 8), 1.8, 'd', 1.5, n=2); m.box((8 + q * 6.9 - 1.4, 0, 4.6), (8 + q * 6.9 + 1.4, 1.5, 11.4), 'd'); [m.limb((8 + q * 6.8, 1.4, 8 + z * 2.8), (8 + q * 6.6, 5.6, 8 + z * .6), .9, 'd') for z in (-1, 1)]
    m.box((.2, 18.6, 6.8), (15.8, 20.6, 9.2), 'd'); m.box((1.2, 20.6, 7.2), (14.8, 21.4, 8.8), 'd'); m.path([(8 + 1.1 * math.cos(a), 17.6 + 1.2 * math.sin(a), 8) for a in np.linspace(0, TAU, 8)], .5, 'i')
    m.lathe((8, 0, 8), [(1.1, 15.8, 16.8), (2.4, 15, 15.8), (3.1, 13.6, 15), (3.4, 10.4, 13.6), (3.9, 8.6, 10.4), (4.7, 7.2, 8.6), (5.5, 6, 7.2)], 'b'); [m.disc((8, 0, 8), r, y, y + .4, 'i') for r, y in ((3.5, 11.8), (4.05, 9))]; m.limb((8, 7, 8), (8, 5, 8), .6, 'i'); m.ball((8, 4.6, 8), 1.1, 'i', 8, 3); return m.save(A)
STRAW_MAN = dict(s=STRAW, sack=Mat('6E5638 94784E B89A68 D6BC8A EEDCB4', lambda c: .16 * np.where((np.floor(c.u * 2) + np.floor(c.v * 2)) % 2 == 0, 1, -1) + .14 * (fbm(c.P, 2, 4) - .5), .08), rope=Mat('5A3E20 866036 B48C54', strands(.24, .6), 0), red=Mat('8A1E26 B83A3A DC665A', grain(.1), .06), w=MATS['white'], k=Mat('1E1418 3A2A2A', flatpaint(.2), 0), iron=IRON, cloth=VELVET)
@made
def dummy():
    """Straw man on a turning post. In two pieces for the duelling lessons: dummy_trunk and dummy_arm (hinge at 8 8 8, hangs down). Also the body that stands in when another module's people are missing."""
    out = []
    for name in ('dummy', 'dummy_trunk'): out += straw_man(name)
    m = new('dummy_arm', STRAW_MAN, seed=4); m.limb((8, 9, 8), (8, 1.6, 8), 3.4, 'sack', 2.8, n=3, roll=10); m.disc((8, 1.8, 8), 1.7, -.5, .5, 'rope')
    for i in range(8): a = TAU * i / 8; m.limb((8 + math.sin(a), 1.4, 8 + math.cos(a)), (8 + 2 * math.sin(a), -1.4, 8 + 2 * math.cos(a)), .6, 's', .25, n=2)
    return out + m.save(A)
def straw_man(name):
    m = new(name, STRAW_MAN, seed=4)
    for a in (0, 90): m.box((2, 0, 7.1), (14, 1.3, 8.9), 'dark', (0, a + 45, 0), (8, 0, 8))
    m.lathe((8, 0, 8), [(1.7, 1.1, 2.6, 'iron'), (1, 2.6, 11, 'wood')], 'wood'); m.lathe((8, 0, 8), [(3.2, 9.4, 11, 's'), (4, 11, 14.4), (4.4, 14.4, 18), (3.9, 18, 20.6), (2.4, 20.6, 22)], 'sack')
    for i in range(14): a = TAU * i / 14; m.limb((8 + 2.8 * math.cos(a), 10, 8 + 2.8 * math.sin(a)), (8 + 4 * math.cos(a), 7.2 - i % 3 * .7, 8 + 4 * math.sin(a)), .7, 's', .3, n=2)
    m.disc((8, 0, 8), 4.3, 12.6, 13.4, 'rope'); (m.limb((-3, 18.8, 8), (19, 18.8, 8), 1.2, 'wood') if name == 'dummy' else m.limb((2.6, 19, 8), (13.4, 19, 8), 2.6, 'sack'))
    for q in (-1, 1) if name == 'dummy' else ():
        m.limb((8 + q * 3, 18.9, 8), (8 + q * 9.4, 18.6, 8), 3.4, 'sack', 2.8, n=3, roll=10); m.disc((8 + q * 9.2, 18.6, 8), 1.7, -.5, .5, 'rope', 8, 'x')
        for i in range(8): a = TAU * i / 8; m.limb((8 + q * 9.6, 18.6 + math.sin(a), 8 + math.cos(a)), (8 + q * 12.2, 18.6 + 2 * math.sin(a), 8 + 2 * math.cos(a)), .6, 's', .25, n=2)
    m.lathe((8, 0, 8), [(2.6, 21.8, 22.8, 'rope'), (3.2, 22.8, 24), (3.9, 24, 27.4), (3.4, 27.4, 28.8), (2, 28.8, 29.6), (1, 29.6, 30.4, 'rope')], 'sack'); [m.limb((8, 30, 8), (8 + 1.9 * math.cos(a), 31, 8 + 1.9 * math.sin(a)), .7, 's', .3) for a in (0, 1.4, 2.9, 4.2)]
    for q in (-1, 1): [m.mid((8 + q * 1.6, 26.4, 4.15), (1.7, .4, .5), 'k', (0, 0, 45 * k)) for k in (-1, 1)]
    m.path([(5.9, 24.9, 4.5), (7, 24.4, 4.15), (9, 24.4, 4.15), (10.1, 24.9, 4.5)], .35, 'k'); [m.mid((x, 24.5, 4), (.3, 1, .4), 'k') for x in (6.8, 8, 9.2)]
    for r, k in ((3.1, 'red'), (2.1, 'w'), (1, 'red')): m.disc((8, 16.3, 3.85), r, -.3 + .0 * r, .5 + (3.1 - r) * .28, k, 8, 'z', ) if False else m.disc((8, 16.3, 4 - (3.1 - r) * .2), r, -.35, .35, k, 8, 'z')
    for i in range(6): m.limb((4.6 + i * 1.3, 21.9, 5.2), (4.3 + i * 1.5, 20.2 - i % 2, 4.4), 1.1, 'cloth', .6, flat=.3)
    return m.save(A)
@made
def stone_rat():
    m = new('stone_rat', dict(s=STONE, d=Mat('2A2A32 44444C', flatpaint(), 0)), seed=6); m.ball((8, 3.2, 9.4), 3.5, 's', 8, 5, .9); m.ball((8, 3.1, 5.4), 2.5, 's', 8, 4, .95); m.limb((8, 3.1, 4.6), (8, 2.2, .8), 2.8, 's', 1, n=4); m.mid((8, 2.4, .6), (.8, .7, .6), 'd')
    for q in (-1, 1): m.disc((8 + q * 1.7, 5.4, 4.8), 1.2, -.3, .3, 's', 8, 'z'); m.mid((8 + q * 1.3, 3.7, 3), (.5, .6, .5), 'd'); m.limb((8 + q * 1.4, .8, 5), (8 + q * 1.8, .4, 3), .9, 's', .6); m.limb((8 + q * 2.4, .9, 11), (8 + q * 2.9, .4, 8.6), 1.3, 's', .7)
    m.path([(8, 1.6, 12.4), (8.8, 1, 14.4), (10.4, .6, 16), (12.6, .6, 16.2), (14, .6, 15)], 1, 's', .4); m.limb((5.2, 5.4, 10), (8.4, 6.5, 8.4), .25, 'd'); return m.save(A)
@made
def sign():
    m = new('sign', dict(w=MATS['wood'], p=MATS['paper'], i=IRON)); m.limb((8, 0, 8.6), (8, 21, 8.6), 1.7, 'dark'); m.mid((8, .8, 8.6), (4, 1.6, 4), 'stone', (0, 20, 0)); [m.box((.3 + e, y, 6.8), (15.7 - e, y + 3, 8), 'w', (0, 0, r)) for y, e, r in ((9.4, .4, .8), (12.5, 0, -.5), (15.6, .5, .6))]
    m.box((2, 10.3, 6.2), (14, 17.9, 6.7), 'p', (0, 0, -1.2), art={'n': lines(24, 15, (2, 4, 7, 9, 12), 11, margin=3)}); m.disc((8, 17.3, 6), .7, -.3, .3, 'wax', 8, 'z'); [m.mid((x, 11, 6.1), (.6, .6, .5), 'i') for x in (2.8, 13.2)]; m.limb((8, 21, 8.6), (8, 22.4, 8.6), 2.4, 'dark', .6, n=3); return m.save(A)
@made
def roast():
    m = new('roast', dict(pl=SILVER, r=Mat('5A2410 8A3E1A B8642C DC9248 F8C47C', gloss(.24), .1), b=Mat('B8A888 DCD0B4 F8F0DC', grain(.06), .1), l=MATS['leaf'], pt=Mat('A8762E D4A44E F0CC7C', crust(.12), .1))); m.lathe((8, 0, 8), [(5, 0, .5), (7.4, .5, 1.1)], 'pl'); m.disc((8, 0, 8), 7.8, .9, 1.6, 'pl', hollow=1.2)
    m.ball((7.4, 4.2, 8.4), 4, 'r', 8, 5, .8); m.ball((9.2, 4.4, 7), 2.9, 'r', 8, 4, .8)
    for q in (-1, 1): m.path([(8 + q * .6, 5, 8 - q * 2.6), (11.4, 6, 8 - q * 3.4), (13, 7, 8 - q * 3.4)], 2.3, 'r', 1.1); m.limb((12.9, 7, 8 - q * 3.4), (15, 8.2, 8 - q * 3.4), .9, 'b'); [m.mid((15.2, 8.3 + k * .5, 8 - q * 3.4 + k * .4), (1, .9, .9), 'b', (0, 0, 30)) for k in (-1, 1)]
    for i, (x, z, a) in enumerate(ring_at(7, 5.7, off=.3)): m.mid((x, 2, z), (1.9, 1.5, 1.6), 'pt', (10, 50 * i, 0)) if i % 2 else m.limb((x, 1.4, z), (8 + 7.2 * math.cos(a), 2.6, 8 + 7.2 * math.sin(a)), 1.9, 'l', .6, n=2, flat=.3)
    return m.save(A)
@made
def coin():
    m = new('coin', dict(c=MATS['coin'], e=Mat('6A3A0C 9A5E16 C98A22 F0C048', strands(.3, .6), .1))); m.disc((8, 0, 8), 4.2, 0, 1.1, 'e', 8); m.disc((8, 0, 8), 4.3, .2, 1.4, 'c', 8, hollow=.8); m.disc((8, 0, 8), 2, 1, 1.5, 'c', 8, hollow=.5); m.mid((8, 1.3, 8), (1.1, .5, 2.4), 'c', (0, 20, 0)); return m.save(A)
def track(name, mat, deep):
    """Hooves behind and a broad clawed foot in front, pressed into the ground with a raised edge. Fresh: wet earth, a broken twig."""
    m = new(name, dict(h=mat[0], e=mat[1], tw=MATS['bark'], l=MATS['leaf']), seed=2)
    for x, z, r in ((8, 9.6, 3),): m.disc((x, 0, z), r + .8, .02, deep, 'e', 8, hollow=1.1); m.disc((x, 0, z), r, .02, .12, 'h')
    for x, z, a in ((3.8, 5.6, -28), (6.7, 4, -9), (9.6, 4, 9), (12.3, 5.6, 28)):
        with m.at((x, 0, z), (0, -a, 0)): m.box((-1, .02, -2), (1, .1, 2), 'h'); [m.box((q * 1, .02, -1.8), (q * 1.5, deep * .8, 2), 'e') for q in (-1, 1)]; m.limb((0, .1, -2), (0, .08, -3.6), .8, 'h', .2, n=2, flat=.2)
    if name == 'track_fresh': m.limb((1, .7, 12.6), (6.6, 1, 14.2), .9, 'tw'); m.limb((6.9, 1.2, 14.1), (10, .5, 12.8), .9, 'tw', .5); m.limb((3, .8, 13.1), (2.2, 1.6, 10.6), .6, 'tw', .3); m.limb((2.2, 1.5, 10.8), (1.2, 2, 9), 1.5, 'l', .4, n=2, flat=.2)
    else: [m.mid((x, .3, z), (1.3, .6, 1), 'l' if x < 8 else 'e', (0, x * 20, 6)) for x, z in ((4, 11), (11, 12), (13, 8))]
    return m.save(A)
@made
def track_fresh(): return track('track_fresh', (Mat('140C08 22140E 342018', liquid(.1), 0), Mat('3A241A 563828 745038', crust(.2), .1)), .9)
@made
def track_old(): return track('track_old', (Mat('3E3A34 524C44', crust(.16), 0), Mat('5E584E 78726A 948E84', crust(.2), .06)), .45)
@made
def bludger():
    m = new('bludger', dict(i=IRON, d=MET('12141A 22252D 383C46', .1), b=BRASS)); m.ball((8, 8, 8), 5.6, 'i', 8, 7); m.disc((8, 8, 8), 5.75, -.45, .45, 'd'); m.disc((8, 8, 8), 5.75, -.45, .45, 'd', 8, 'x'); [m.disc(c, .9, -.3, .3, 'b', 8, ax) for c, ax in (((8, 13.7, 8), 'y'), ((8, 2.3, 8), 'y'), ((13.7, 8, 8), 'x'), ((2.3, 8, 8), 'x'), ((8, 8, 2.3), 'z'), ((8, 8, 13.7), 'z'))]
    for i in range(8): a = .785 * i + .39; m.mid((8 + 4.1 * math.cos(a), 8 + 3.9 * (1 if i % 2 else -1), 8 + 4.1 * math.sin(a)), (.9, .9, .9), 'd', (30, 45 * i, 30))
    m.mid((5.2, 10.4, 3.6), (1.6, .6, 1), 'd', (30, 30, 20)); return m.save(A)
@made
def wrong_chart():
    """Page for a field note: a star chart with a sun where the moon should be."""
    m = new('wrong_chart', dict(sky=Mat('0C1030 161C46 222C66 34428C', grain(.16, 2.6), 0, .5), line=Mat('C99A42 E8C878', flatpaint(.1), 0, 0, glow=6), red=Mat('C03A3A F08060', flatpaint(.1), 0, glow=4))); m.box((1, 2, 7.7), (15, 14.4, 8.2), 'paper'); m.box((1.8, 2.8, 7.5), (14.2, 13.6, 7.8), 'sky'); m.ball((5, 10.4, 7.3), 1.6, 'line', 8, 4); m.ball((10.6, 10.4, 7.3), 1.6, 'plate', 8, 4)
    for y in (1.4, 15): m.disc((8, y, 8), .7, -8, 8, 'dark', 8, 'x'); [m.disc((8 + q * 8.2, y, 8), 1, -.5, .5, 'brass', 8, 'x') for q in (-1, 1)]
    S = [(3.6, 4.4), (6, 6.4), (8.6, 4.8), (11, 6.8), (12.8, 4.2)]; [m.limb((*a, 7.4), (*b, 7.4), .25, 'line') for a, b in zip(S, S[1:])]; [m.mid((x, y, 7.35), (.7, .7, .4), 'spark', (0, 0, 45)) for x, y in S]; m.path([(5 + 2.5 * math.cos(a), 10.4 + 2.4 * math.sin(a), 6.6) for a in np.linspace(.3, TAU + .1, 10)], .35, 'red'); return m.save(A)

# ================================================================ instruments: narrow waists, curved outlines
@made
def instruments():
    M = dict(v=Mat('5A2410 863C1A B2602C D48C48 F0BC78', lambda c: woodgrain(.1)(c) + gloss(.14)(c), .14), d=MATS['ebony'], s=Mat('B8BCC8 E8ECF4 FFFFFF', flatpaint(.1), 0), b=BRASS, w=MATS['wood'], skin=Mat('B8A078 DCC8A0 F4E8CC FFFAEA', gloss(.1), .08), red=Mat('5A1220 84202E AE3840 D0605A', cloth(.06), .1), rope=MATS['cream'], iron=IRON); out = []; C8 = (8, 0, 8)
    def n(i): return new(f'instrument{i}', M)
    m = n(0); m.lathe(C8, [(5.8, 2, 10.6)], 'red', 12 if False else 8); [m.disc(C8, 6.4, a, b, 'b', 8, hollow=1) for a, b in ((1.4, 2.6), (9.8, 11.2))]; m.disc(C8, 5.6, 10.6, 11.4, 'skin'); m.disc(C8, 5.6, 1.5, 2.1, 'skin')
    for i in range(8): a = TAU * i / 8; b = a + TAU / 16; m.limb((8 + 6.1 * math.cos(a), 9.8, 8 + 6.1 * math.sin(a)), (8 + 6.1 * math.cos(b), 2.6, 8 + 6.1 * math.sin(b)), .4, 'rope'); m.limb((8 + 6.1 * math.cos(b), 2.6, 8 + 6.1 * math.sin(b)), (8 + 6.1 * math.cos(a + TAU / 8), 9.8, 8 + 6.1 * math.sin(a + TAU / 8)), .4, 'rope')
    for q in (-1, 1): m.limb((8 + q * 1, 11.9, 6.6), (8 + q * 7, 13.6, 10), .7, 'w', .6); m.ball((8 + q * .8, 11.9, 6.5), .8, 'skin', 6, 3)
    out += m.save(A)
    def body(m, outline, z0, z1, mat, c=8):
        for y0, y1, w in outline: m.box((c - w, y0, z0), (c + w, y1, z1), mat)
    m = n(1); body(m, ((.6, 1.4, 2.4), (1.4, 2.4, 3.6), (2.4, 4.6, 4.2), (4.6, 5.4, 3.5), (5.4, 6.2, 2.8), (6.2, 7, 2.6), (7, 7.8, 2.9), (7.8, 9.6, 3.4), (9.6, 10.4, 2.8), (10.4, 11, 1.8)), 6.8, 9.2, 'v'); body(m, ((1, 2, 2.6), (2, 4.8, 3.6), (4.8, 7.4, 2.2), (7.4, 10, 2.9)), 6.5, 6.9, 'v'); m.box((7.3, 7.6, 5.9), (8.7, 16.4, 6.8), 'd'); m.limb((8, 16, 6.8), (8, 18.4, 7.4), 1.3, 'v', 1); m.disc((8, 18.6, 7.6), 1, -.7, .7, 'v', 8, 'x'); [m.limb((8 + q * .5, 17 + k, 7.2), (8 + q * 2, 17 + k, 7.2), .5, 'd') for q, k in ((-1, .2), (1, .2), (-1, 1.1), (1, 1.1))]
    [m.limb((7.5 + i * .33, 2.6, 5.9), (7.5 + i * .33, 17, 5.9), .14, 's') for i in range(4)]; m.box((6.9, 4.6, 5.7), (9.1, 5.2, 6.5), 'w'); m.box((7.3, 1, 5.9), (8.7, 3, 6.5), 'd'); [m.path([(8 + q * 1.9, 4, 6.4), (8 + q * 1.6, 5.2, 6.4), (8 + q * 1.9, 6.2, 6.4)], .3, 'd') for q in (-1, 1)]; m.limb((13.6, 1, 6), (12.4, 17, 6), .5, 'd'); m.limb((12.8, 1.4, 5.8), (11.8, 16.6, 5.8), .3, 's'); m.mid((13.5, 1.6, 6), (1.2, 1.4, .8), 'd'); out += m.save(A)
    m = n(2); m.path([(3, 2, 8), (2.4, 6, 8), (2.6, 11, 8), (4, 15.4, 8)], 1.6, 'b'); m.path([(4, 15.4, 8), (6, 17, 8), (8.6, 15.8, 8), (11, 15.4, 8), (13.4, 17, 8)], 1.5, 'b'); m.path([(13.4, 17, 8), (12.4, 11, 8), (9, 5, 8), (4, 2, 8)], 2, 'v', 2.6); m.box((1.6, .2, 6), (7, 1.8, 10), 'b'); m.ball((13.6, 17.2, 8), 1.2, 'b', 8, 3); [m.limb((4.4 + i * 1.05, 2.8 + i * .9 + max(0, i - 4) * .5, 8), (4.9 + i * 1.02, 15.8, 8), .18, 's') for i in range(8)]; out += m.save(A)
    m = n(3); m.path([(.6, 9, 8), (3, 9, 8), (11, 9, 8)], 1, 'b'); m.lathe((0, 9, 8), [(1, -.6, .4), (.6, .4, 1.6)], 'b', axis='x'); [m.disc((11 + i * .9, 9, 8), 1 + .25 * i + .11 * i * i, -.5, .5, 'b', 8, 'x') for i in range(6)]; m.path([(9, 9, 8.9), (10.6, 7.6, 8.9), (9.4, 5.8, 8.9), (5, 5.8, 8.9), (3.4, 7.2, 8.9), (4.6, 9, 8.9)], .9, 'b')
    [(m.lathe((5.4 + i * 1.4, 0, 8.3), [(.65, 5.4, 10), (.3, 10, 11 - .3 * (i == 1)), (.7, 11 - .3 * (i == 1), 11.5 - .3 * (i == 1))], 'iron' if False else 'b')) for i in range(3)]; out += m.save(A)
    m = n(4); m.limb((.6, 15.2, 8), (15.4, 15.2, 8), 1.4, 'w'); [m.ball((8 + q * 7.6, 15.2, 8), 1.1, 'b', 8, 3) for q in (-1, 1)]
    for i, x in enumerate((2.6, 6.2, 9.8, 13.2)): k = 1.15 - i * .13; y = 13.2 - i * .1; m.limb((x, 15, 8), (x, y, 8), .3, 'iron'); m.lathe((x, 0, 8), [(.5 * k, y - .9 * k, y - .2), (1.1 * k, y - 2 * k, y - .9 * k), (1.35 * k, y - 4 * k, y - 2 * k), (1.8 * k, y - 5.2 * k, y - 4 * k), (2 * k, y - 5.9 * k, y - 5.2 * k)], 'b'); m.ball((x, y - 6.1 * k, 8), .5, 'iron', 6, 3)
    out += m.save(A)
    m = n(5); body(m, ((1, 1.8, 2.4), (1.8, 2.8, 3.8), (2.8, 6.4, 4.7), (6.4, 7.8, 4.2), (7.8, 9, 3.4), (9, 10.2, 2.4), (10.2, 11.4, 1.5)), 6.5, 7.6, 'skin' if False else 'w'); body(m, ((2, 3, 3), (3, 7, 3.9), (7, 9, 2.8), (9, 10.6, 1.6)), 7.6, 9.2, 'v'); body(m, ((3, 7, 2.6), (7, 8.6, 1.6)), 9.2, 10.2, 'v'); m.box((7.2, 9, 5.8), (8.8, 17, 6.9), 'd'); m.limb((8, 16.6, 6.4), (8, 19.4, 9), 1.7, 'd', 1.3); [m.limb((8 - 1.6, 17 + i * .8, 6.9 + i * .7), (8 + 1.6, 17 + i * .8, 6.9 + i * .7), .35, 'b') for i in range(4)]; m.disc((8, 5.8, 6.3), 1.6, -.15, .15, 'd', 8, 'z'); m.disc((8, 5.8, 6.3), 2, -.1, .1, 'b', 8, 'z', hollow=.35); [m.limb((7.4 + i * .3, 2.6, 6), (7.4 + i * .3, 16.6, 5.7), .13, 's') for i in range(5)]; m.box((6.4, 2.2, 5.9), (9.6, 2.9, 6.6), 'd'); return out + m.save(A)

# ================================================================ Astronomy
@made
def dial():
    """Tinted ring, eight marks; the pointer is dial_hand. Looks up (+y), leans towards the player in the renderer."""
    M = dict(b=BRASS, t=TINT, e=MATS['night'], k=Mat('1A1420 2E2436', flatpaint(), 0), sp=MATS['spark'], i=IRON); m = new('dial', M)
    m.lathe((8, 0, 8), [(5.4, 5.6, 6.4), (6.6, 6.4, 7.4), (5.4, 7.4, 7.9, 'e')], 'b', 8); m.disc((8, 0, 8), 7.2, 6.6, 8.2, 'b', 16, hollow=.9); m.disc((8, 0, 8), 6.3, 7.2, 8.5, 't', 16, hollow=.9)
    for i, (x, z, a) in enumerate(ring_at(8, 4.6, off=-TAU / 4)): m.mid((x, 8, z), (.7, .4, 1.5 if i % 2 == 0 else .9), 'sp' if i == 0 else 'b', (0, -math.degrees(a) + 90, 0))
    for i, (x, z, a) in enumerate(ring_at(16, 7.3)): m.mid((x, 7.3, z), (1.1, 1.3, .8), 'b', (0, -math.degrees(a), 0))
    m.ball((8, 5, 8), 1.7, 'b', 8, 4); out = m.save(A); m = new('dial_foot', M); m.lathe((8, 0, 8), [(1.1, -5.5, 5), (1.7, -1, 0), (1.9, -7, -5.5), (2.6, -8.4, -7)], 'b'); [m.limb((8, -7, 8), (8 + 5 * math.cos(a), -11, 8 + 5 * math.sin(a)), 1.2, 'b', .9, n=2) for a in (.5, 2.6, 4.7)]; out += m.save(A)
    m = new('dial_hand', M); m.disc((8, 0, 8), 1.5, 8, 9.4, 'b'); m.disc((8, 0, 8), .8, 9.4, 10.2, 't'); m.limb((8, 8.8, 9), (8, 8.8, 4), .8, 'b', .6, n=2); m.limb((8, 8.8, 4.2), (8, 8.8, 2.3), 2, 'b', .2, n=4, flat=.4); m.ball((8, 8.8, 10.8), .7, 'b', 6, 3); return out + m.save(A)
def globe(m, r, mat, c=(8, 8, 8), layers=7): m.ball(c, r, mat, 8, layers)
@made
def patients():
    """What the hospital wing gives its patients, and what ails them. Hung on the joints of a student (joint at 8 8 8)."""
    M = dict(g=Mat('7E96A8 A2B8C6 C6D6DE E2ECEE F6FAF8', lambda c: .07 * np.where(np.floor(c.u * .7) % 2 == 0, 1, -1) + .1 * (.5 - c.v / c.h), .08), t=Mat('4A7A8A 6AA0AE', flatpaint(), 0), n=Mat('A83A30 D0584A EC8070 FFB8A4', gloss(.3), .1), i=Mat('8CC4E0 C4E8F6 F2FCFF FFFFFF', facets(), .14, glow=5))
    m = new('gown_body', M)
    for y0, y1, w, d in ((10.2, 13.4, 7.7, 4.9), (6.6, 10.4, 7.9, 5.1), (3.4, 6.8, 8.5, 5.9), (0, 3.6, 9.2, 6.8)): m.box((8 - w / 2, y0, 8 - d / 2), (8 + w / 2, y1, 8 + d / 2), 'g')
    m.box((6.6, 12.6, 5.3), (9.4, 13.7, 6), 'g'); [m.mid((8, y, 5.1 if y < 7 else 5.4), (.7, .7, .5), 't') for y in (5.4, 8.4, 11.2)]; m.box((3.3, -.3, 4.5), (12.7, .5, 11.5), 't'); out = m.save(A)
    m = new('gown_sleeve', M); m.box((6, 2.4, 6), (10, 9.4, 10), 'g'); out += m.save(A)
    m = new('gown_cuff', M); m.box((6.1, 4.4, 6.1), (9.9, 8.6, 9.9), 'g'); m.box((5.9, 4, 5.9), (10.1, 4.9, 10.1), 't'); out += m.save(A)
    m = new('nose', M); m.ball((8, 8, 8), 2.1, 'n', 8, 5); m.mid((8, 10.2, 8.7), (1.4, 1.6, 1.6), 'n'); out += m.save(A)
    m = new('frost', M, seed=4)
    for i in range(17): a = i * 2.4; r = 4 * math.sqrt(i / 17); h = 1.3 + (i * 7 % 5) * .45; m.limb((8 + r * math.cos(a), 7.2, 8.3 + r * math.sin(a)), (8 + r * 1.25 * math.cos(a), 8 + h * (1.2 - r * .12), 8.3 + r * 1.25 * math.sin(a)), 1.3, 'i', .2, n=2)
    [m.limb((x, 7.4, 4), (x, 4.9 - (k % 2) * .9, 3.9), 1, 'i', .15, n=2) for k, x in enumerate((5.2, 6.8, 9, 10.8))]
    return out + m.save(A)
@made
def planets():
    band = lambda *s: (lambda c: .34 * np.sin(c.P[..., 1] * 2.1 + .8 * noise(c.P, 2.4, 4)) + .12 * (fbm(c.P, 1.6, 3) - .5)); out = []
    def n(i, **k): return new(f'planet{i}', dict(b=BRASS, **k), seed=i)
    def finish(m, r): m.disc((8, 8, 8), .6, -r - 1.6, -r + .2, 'b'); return m.save(A)
    m = n(0, p=Mat('7A4A20 A8702E D0A050 EACB82 FAEBC0', band(), 0, .4, glow=3), q=Mat('8A6A40 B89A64 DCC698 F4E8CC', strands(.3, .5), 0, glow=3), mo=STONE); globe(m, 4.7, 'p', layers=9)                       # a giant with bands, a round ring and a moon
    with m.at((8, 8, 8), (16, 0, 14)): m.disc((0, 0, 0), 7.8, -.16, .16, 'q', 16, hollow=1); m.disc((0, 0, 0), 6.5, -.12, .12, 'q', 16, hollow=.8)
    m.ball((14.6, 12.4, 4), 1.1, 'mo', 8, 3); out += finish(m, 4.7)
    m = n(1, p=Mat('12386A 1E5C9A 3488C4 5CB4DC A4E0F0', lambda c: .2 * (fbm(c.P, 2.8, 5) - .5) + .1 * (c.P[..., 1] - 8) / 4, 0, .4, glow=3), l=Mat('2A5A2E 4C8A3E 86B85C', crust(.2), 0), c=MATS['white']); globe(m, 4.3, 'p', layers=7); [m.mid((8 + 4.1 * math.cos(b) * math.cos(a), 8 + 4.1 * math.sin(b), 8 + 4.1 * math.cos(b) * math.sin(a)), (2.4, 1.9, .9), 'l', (math.degrees(b), 90 - math.degrees(a), 20)) for a, b in ((.3, .2), (1.5, -.3), (2.8, .4), (4, -.1), (5.1, .35))]; m.disc((8, 8, 8), 1.7, 3.8, 4.4, 'c'); out += finish(m, 4.3)
    m = n(2, p=Mat('6A2018 963620 C05A32 DE8850 F4BC84', crust(.2), 0, .4, glow=3), k=Mat('4A140E 742818', flatpaint(), 0), r=Mat('D88A5A F8C090', flatpaint(), 0), c=MATS['white']); globe(m, 3.4, 'p')                                                             # red, with craters
    for a, b, s_ in ((4.9, .1, 1.1), (4.2, .7, .8), (5.7, -.4, .9), (1, .2, 1.2), (2.3, -.3, .9), (3.2, .5, .7)):
        d = np.array([math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)]); m.limb(np.array([8, 8, 8]) + d * 3, np.array([8, 8, 8]) + d * 3.65, s_ * 1.9, 'r'); m.limb(np.array([8, 8, 8]) + d * 3, np.array([8, 8, 8]) + d * 3.75, s_ * 1.15, 'k')
    m.disc((8, 8, 8), 1.1, 3, 3.5, 'c'); out += finish(m, 3.4)
    m = n(3, p=Mat('4E2A7A 7444A8 9E6CCE C8A0EA EED8FF', lambda c: .3 * np.sin(c.P[..., 1] * 1.4 + 2.4 * noise(c.P, 3, 8)), 0, .4, glow=4), q=Mat('B8A0D8 E8DCF8', strands(.2, .5), 0, glow=4)); globe(m, 3.9, 'p')                                            # violet, swirls, an upright thin ring
    with m.at((8, 8, 8), (4, 20, 74)): m.disc((0, 0, 0), 6, -.14, .14, 'q', 16, hollow=.6)
    out += finish(m, 3.9); m = n(4, p=Mat('4A6A74 76A0A8 A4CCD0 D2EEEE FFFFFF', lambda c: .24 * (fbm(c.P, 1.5, 6) - .5) + .24 * (noise(c.P, .9, 2) > .8), 0, .4, glow=4), ice=Mat('A8E0F0 E0FAFF FFFFFF', facets(), .1, glow=7)); globe(m, 2.9, 'p')                 # a small world of ice with spikes
    for a, b in ((.4, .9), (1.9, 1.1), (3.4, .8), (5, 1), (4.4, -.6), (1.2, -.7)): d = np.array([math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)]); m.limb(np.array([8, 8, 8]) + d * 2.4, np.array([8, 8, 8]) + d * 4.2, 1.1, 'ice', .3, n=2)
    return out + finish(m, 2.9)
@made
def orrery():
    """Centre: a sun in a brass cage on a geared column. orrery_ring: radius 15 units, lies in the xz plane, the arm goes to -z; drawn at the size each ring needs."""
    M = dict(b=BRASS, d=MET('2E1C0A 54381A 7E582A A87C40', .1), s=Mat('E8862A FFB83C FFE27A FFFFD8', crust(.2), 0, 0, glow=15), e=MATS['night'], sp=MATS['spark']); m = new('orrery', M)
    m.ball((8, 8, 8), 3.2, 's', 8, 7)
    for i in range(12): a = TAU * i / 12; m.limb((8 + 3.1 * math.cos(a), 8 + 3.1 * math.sin(a), 8), (8 + (5 if i % 2 else 4.3) * math.cos(a), 8 + (5 if i % 2 else 4.3) * math.sin(a), 8), .9, 's', .2, n=2)
    m.lathe((8, 0, 8), [(1.2, 2.4, 4.9), (2.2, 1.4, 2.4), (.8, -15.9, 1.4)], 'b'); [m.disc((8, 0, 8), r, y, y + .9, 'd', 8) for r, y in ((3.4, -.2), (2.6, -2), (4.2, -4.4))]
    for r, y in ((3.4, -.2), (2.6, -2), (4.2, -4.4)): [m.mid((x, y + .45, z), (1, .8, .7), 'd', (0, -math.degrees(a), 0)) for x, z, a in ring_at(12, r + .2)]
    out = m.save(A); m = new('orrery_foot', M); m.lathe((8, 0, 8), [(7, 0, 1), (6.2, 1, 2), (4, 2, 3), (2.4, 3, 4.6), (1.4, 4.6, 9), (2.2, 9, 10), (1.1, 10, 27), (1.9, 27, 28), (.9, 28, 31.9)], 'b'); [m.ball((x, .9, z), 1.3, 'd', 8, 3) for x, z, a in ring_at(4, 6.6, off=.78)]; [m.mid((8 + 6.65 * math.cos(a), 1.5, 8 + 6.65 * math.sin(a)), (.5, .6, .9), 'sp', (0, -math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]; out += m.save(A)
    for i, (t, w) in enumerate(((.5, .55), (.7, .8), (1.15, 1.3))):                                     # the same ring, thinner the larger it is drawn
        m = new(f'orrery_ring{i}', M); m.disc((8, 8, 8), 15, -t / 2, t / 2, 'b', 24, hollow=w); m.disc((8, 8, 8), 15 - w, -t * .3, t * .3, 'e', 24, hollow=w * .6)
        for x, z, a in ring_at(8, 15 - w / 2, off=TAU / 4): m.mid((x, 8, z), (w * 1.5, t * 1.9, t * 1.1), 'd' if False else 'b', (0, -math.degrees(a), 0)); m.mid((x, 8 + t * .95, z), (w * .5, t * .3, t * .5), 'sp', (0, -math.degrees(a), 0))
        m.limb((8, 8, 7), (8, 8, -6.4), t * 1.1, 'b', t * .9, n=2); m.limb((8, 8, 9), (8, 8, 13), t * 1.1, 'b'); m.ball((8, 8, 13.4), t * 1.5, 'd', 8, 3); m.disc((8, 8, 8), w * 2.2, -t, t, 'b'); out += m.save(A)
    return out

# ================================================================ Transfiguration
@made
def rack():
    """Nine niches in dark oak, drawn 1.25 times as large; a brass number of dots under each."""
    m = new('rack', dict(o=Mat('1C1210 30201A 483226 644836 86644A', woodgrain(.2), .12), t=Mat('0E3434 184C4A 246662 3A8880', lambda c: .2 * ((np.floor(c.u) + np.floor(c.v)) % 4 == 0) + .1 * (fbm(c.P, 3, 2) - .5), 0), b=BRASS, k=Mat('2A1A08 4A3010', flatpaint(), 0)), px=1.5); W, H, N = 22.6, 22.6, 14.72
    with m.at((8, 8, 8)):
        m.box((-W, -H, 4.6), (W, H, 5.8), 'o', faces='sweud'); m.box((-W + .6, -H + .6, 4.2), (W - .6, H - .6, 4.7), 't', faces='n')
        for i in range(4):
            x = -N * 1.5 + i * N; m.box((x - .9, -H, -4.6), (x + .9, H, 5), 'o'); m.box((-W, x - .9, -4.8), (W, x + .9, 5), 'o')
            for j in range(4): y = -N * 1.5 + j * N; m.mid((x, y, -5), (2.6, 2.6, .8), 'o', (0, 0, 45)); m.mid((x, y, -5.4), (1, 1, .6), 'b', (0, 0, 45))
        m.box((-23.9, 22.4, -5.6), (23.9, 23.8, 5.9), 'o'); m.box((-23.9, -23.9, -5.6), (23.9, -22.4, 5.9), 'o')
        for r in range(3):
            for c_ in range(3):
                n = r * 3 + c_ + 1; x, y = -(c_ - 1) * N, (1 - r) * N - N / 2; m.box((x - 2.4, y - .7, -5.5), (x + 2.4, y + .7, -4.9), 'b')
                for d in range(n): m.mid((x + (1.8 - d % 5 * .9), y + (.28 if n > 5 and d < 5 else -.28 if n > 5 else 0), -5.6), (.42, .42, .3), 'k')
    return m.save(A)
@made
def drape():
    """One large cloth with folds, hangs in front of and over the rack."""
    m = new('drape', dict(v=Mat('1A0E2A 2E1A48 46286A 64408E 8C66B4', lambda c: .1 * (.5 - c.v / c.h) + .1 * (fbm(c.P, 5, 3) - .5), .06), g=Mat('8A5A14 C99A3A F2D078', strands(.2, .6), 0), s=Mat('B88A3A F0D080', flatpaint(.1), 0, glow=3)), px=1)
    with m.at((8, 8, 8)):
        N = 15; m.box((-23.6, -22, -6.2), (23.6, 23.2, -5.9), 'v')                          # behind the folds: no light may come through, this is a memory lesson
        for i in range(N): x = (i - 7) * 3.15; z = -6.6 - 1.1 * math.cos(i * 1.9) - .4 * (i % 2); lo = -22.4 - .9 * math.sin(i * 1.3); m.box((x - 1.75, lo, z - .6), (x + 1.75, 23.2, z + .6), 'v', (1.2 * math.sin(i * 2.1), 9 * math.sin(i * 1.9), 0)); m.mid((x, lo + .4, z), (3.5, .9, 1.5), 'g', (0, 9 * math.sin(i * 1.9), 0))
        m.box((-23.8, 22.6, -7.4), (23.8, 23.9, 6.6), 'v')
        for x, y in ((-14, 12), (4, 15), (13, 4), (-5, 1), (-15, -10), (8, -12)): [m.mid((x, y, -8.6), (.9, 3, .4), 's', (0, 0, r)) for r in (0, 45, 90, 135)]
    return m.save(A)
@made
def plinth():
    """Three places on a broken gallery wall: a stone shelf on brackets."""
    m = new('plinth', dict(s=STONE, b=BRASS)); m.box((-12, 8.6, 2.6), (28, 10.4, 13.4), 's'); m.box((-11, 7.4, 3.6), (27, 8.6, 12.4), 's')
    for x in (-5, 8, 21): m.lathe((x, 0, 8), [(3.6, 0, 1.4), (2, 1.4, 6), (3, 6, 7.6)], 's'); m.box((x - 2.4, 8.9, 2.2), (x + 2.4, 10, 2.7), 'b')
    return m.save(A)
@made
def frame():
    m = new('frame', dict(g=MATS['gold'], c=Mat('201A2A 322A40 463C56', lambda c: .2 * (fbm(c.P, 5, 3) - .5), 0))); m.box((-8, 2, 9.4), (24, 14, 10), 'c')
    for y, r in ((1.4, 0), (14.6, 0)): m.box((-9.4, y - .9, 8.2), (25.4, y + .9, 10.2), 'g'); m.box((-9, y - .4, 7.8), (25, y + .4, 8.4), 'g')
    for x in (-8.5, 24.5): m.box((x - .9, .6, 8.2), (x + .9, 15.4, 10.2), 'g'); [m.disc((x, y, 8.2), 1.7, -.6, .6, 'g', 8, 'z') for y in (1.4, 14.6)]
    m.disc((8, 15.6, 8.2), 1.9, -.5, .7, 'g', 8, 'z'); return m.save(A)
@made
def tail():
    """The joke: what a goblet keeps for a second after it was a bird."""
    m = new('tail', dict(b=Mat('1E3468 2F5298 4A78C4 7CA6E4 B8D4F8', strands(.14, .9), .1))); [m.limb((8 + k * .5, 6.4, 11), (8 + k * 2.3, 9.4 - abs(k), 17), 1.9, 'b', 1.5, n=2, flat=.3) for k in (-1, 0, 1)]; [m.limb((8 + q * 4, 9, 8), (8 + q * 8, 11, 9), 2, 'b', .8, n=2, flat=.3) for q in (-1, 1)]; return m.save(A)
@made
def chessboard():
    """64 raised squares with a frame, 6 units each; drawn four times as large, so one square is 1.5 blocks and a texel a texel."""
    M = dict(l=Mat('9A9284 B4AC9A CCC4B0 E0D8C4 F0EAD8', lambda c: .12 * (fbm(c.P, 1.3, 2) - .5) - .3 * (np.abs(noise(c.P, 1.1, 9) - .5) < .02), .12), d=Mat('1C2424 2A3836 3C4E4A 52665E 6E8478', lambda c: .14 * (fbm(c.P, 1.3, 4) - .5) - .25 * (np.abs(noise(c.P, 1.2, 5) - .5) < .02), .12), f=Mat('3A3A44 52525C 6E6E76 8C8A8C A8A4A0', crust(.14), .14), b=BRASS); m = new('chessboard', M, px=4, seed=3)
    with m.at((8, 0, 8)):
        for x in range(8):
            for y in range(8): m.box((x * 6 - 24 + .06, 0, y * 6 - 24 + .06), (x * 6 - 18 - .06, .22, y * 6 - 18 - .06), 'l' if (x + y) % 2 else 'd', faces='nsweu')
    return m.save(A)
@made
def board_edge():
    """One side of the board's frame with hinge and gear, 12.2 blocks long when drawn four times as large."""
    m = new('board_edge', dict(f=STONE, b=BRASS, d=MET('2E1C0A 54381A 7E582A A87C40', .1)), px=3); [m.box((-15.95 + i * 5.97, 0, 7.2), (-10.1 + i * 5.97, .5 + .04 * (i % 2), 8.5), 'f') for i in range(8)]; [m.disc((x, .3, 8), .7, -.1, .35, 'b', 8) for x in (-15.2, 8.3, 31.2)]; [m.mid((x, .62, z), (.34, .2, .34), 'd', (0, a * 57, 0)) for x in (-15.2, 8.3, 31.2) for z in (8,) for a in (0, .78)]; return m.save(A)
CHN = dict(CH, ivory=Mat('14161E 262A34 3A404C 545C6A 78828E A4AEB6', crust(.12), .18))
@made
def pawn():
    """Stone pieces in the way: dark, scarred, as tall as a pupil's chest."""
    m = new('pawn', CHN); m.lathe((8, 0, 8), [(6.2, 0, 1.4), (6.6, 1.4, 3), (5.4, 3, 4), (3.8, 4, 5.2), (2.9, 5.2, 8), (2.4, 8, 12.6), (3, 12.6, 13.6), (4.8, 13.6, 14.8), (3.4, 14.8, 15.6)], 'ivory'); m.ball((8, 18.8, 8), 3.9, 'ivory', 8, 6); m.limb((6, 21, 4.6), (9.4, 17, 4.1), .4, 'gold'); return m.save(A)
@made
def broken_piece():
    m = new('broken_piece', CHN, seed=5)
    with m.at((9, 3.4, 8), (0, 20, 84), 1, (8, 8, 8)): m.lathe((8, 0, 8), [(4.6, 0, 1.2), (4, 1.2, 2.2), (2.8, 2.2, 3), (2.2, 3, 7.4)], 'ivory')
    m.ball((2, 2.6, 4), 2.8, 'ivory', 8, 5); [m.mid((x, .7, z), (s_, s_ * .8, s_ * 1.1), 'ivory', (20 * x, 33 * z, 12)) for x, z, s_ in ((13, 13, 1.9), (5, 12, 1.5), (15, 4, 1.3), (8, 2, 1.7), (11, 15, 1))]; return m.save(A)

# ================================================================ Charms desk, rank-up seal, thrown light
@made
def desk():
    m = new('desk', dict(o=Mat('3E281A 5E4028 825C38 A8804E C8A470', woodgrain(.18), .12), p=MATS['paper'], i=MATS['night'], b=BRASS), px=2); m.box((-6, 11.4, 1), (22, 13, 15), 'o'); m.box((-5, 9, 2), (21, 11.4, 14), 'o')
    for x in (-4.4, 20.4): [m.lathe((x, 0, z), [(.9, 0, 1), (1.3, 1, 2), (.8, 2, 8), (1.3, 8, 9.4)], 'o') for z in (3, 13)]; m.limb((x, 2.6, 3), (x, 2.6, 13), .9, 'o')
    m.limb((-4.4, 2.6, 8), (20.4, 2.6, 8), .9, 'o'); m.mid((15.6, 13.1, 7), (6, .3, 8), 'p', (0, 14, 0), art={'u': lines(12, 16, None, 7, margin=2)}); m.lathe((-2.4, 0, 4), [(1.4, 13, 14.6, 'i'), (.8, 14.6, 15.2, 'b')], 'i'); m.mid((-3, 13.6, 10), (4, 1.2, 5.4), 'wax', (0, -10, 0)); return m.save(A)
@made
def seals():
    """A wax seal as large as a plate: two halves that can break apart and, for each subject, its sign in gold."""
    M = dict(t=Mat('6A6A70 98989E C4C4C8 E4E4E6 FFFFFF', gloss(.14), 0, tint=True, jitter=.03, glow=3), g=Mat('B8862A E8BC4E FFE08A FFF8D0', gloss(.2), .16, glow=9)); out = []
    for name, q in (('wax_a', -1), ('wax_b', 1)):
        m = new(name, M, seed=9)
        for i in range(8):                                                                # slices of a disc left and right of a jagged line
            y = -6 + i * 1.5; w = math.sqrt(max(0, 46 - (y + .75) ** 2)) + .5 * math.sin(i * 2.3); c = .8 * (1 if i % 2 else -1) + .3; a, b = sorted((c, q * w)); m.box((8 + a, 8 + y, 7), (8 + b, 9.5 + y, 9), 't'); e = q * (w - .8); m.mid((8 + e, 8.75 + y, 6.7), (1.8, 1.6, 1.2), 't')
        out += m.save(A)
    for s, rows in SYMBOL.items():
        m = new('mark_' + s, dict(g=Mat('E0AC38 F2CC60 FFE9A0', flatpaint(.1), .1, glow=10), h=Mat('9A6A1C B8862A', flatpaint(), 0, glow=5)), px=2); rows = rows.split(); k = 9.4 / len(rows)
        for y, r in enumerate(rows):
            x = 0
            while x < len(r):
                if r[x] == '.': x += 1; continue
                e = x
                while e < len(r) and r[e] == r[x]: e += 1
                X = lambda v: 8 - (v - len(r) / 2) * k; Y = 8 + (len(rows) / 2 - y) * k; m.box((X(e), Y - k, 5.7 if r[x] == '#' else 6.2), (X(x), Y, 7.1), 'g' if r[x] == '#' else 'h'); x = e
        out += m.save(A)
    return out
@made
def snitch_parts():
    """Body and one wing of the lesson's Snitch apart, so that the wings can beat. The wing's hinge is at 8 8 8, it goes to +x."""
    m = new('snitch_ball', px=3); m.mats['feather'] = MATS['white']; snitch(m, (8, 8, 8), 2.9); m.boxes = [b for b in m.boxes if b['mat'] in ('gold', 'brass') and abs(b['c'][0] - 8) < 3.2]
    for b in m.boxes: b['glow'] = 5
    out = m.save(A); m = new('snitch_wing', dict(f=Mat('8E9AB8 B4C0D8 D4DEEC EEF3FA FFFFFF', strands(.16, 1.1), .16)), px=3)
    for i, (l, w, y) in enumerate(((6.4, .95, .5), (5.9, .95, -.25), (5.1, .9, -.95), (4, .85, -1.55), (2.8, .8, -2.05))): m.limb((8, 8 + y * .35, 8 + i * .13), (8 + l, 8 + y + .1 * i, 8.5 + i * .13), w, 'f', w * .55, n=2, flat=.2, over=.05)
    m.limb((8, 8.3, 7.9), (13, 8.8, 8.2), .5, 'gold', .3, n=2); return out + m.save(A) + other(m, 'snitch_wing_r')

def main(only=()):
    done = []; bad = []
    for n, f in PROPS.items():
        if only and n not in only: continue
        try: done += f()
        except AssertionError as e: bad.append((n, e))
    assert not bad, bad
    print('props3d mastery:', len(done), 'models'); return done
if __name__ == '__main__': main(sys.argv[1:])
