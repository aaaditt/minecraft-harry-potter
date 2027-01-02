#!/usr/bin/env python3
"""Balls, bats, scarf, wands and the blocks of this module, sculpted with itemkit.py. items3d.main() builds them too. python things3d.py [name ...]"""
import json, shutil
from items3d import *
from items3d import ITEMS as _ALL
def house_mats(h): a, b = CLOTH[h]; return {'first': Mat(a, cloth(.12), .16), 'second': Mat(b, cloth(.1), .16)}
SK = lambda f: {f'_{h}': f(h) for h in HOUSE}
def block(m, skins=None, gui=(24, 148, 0), size=9., **k):
    """The same shape as a block model: models/block/<name>.json, textures/block/<name>.png."""
    m.pose(gui, size, **k); m.bake(skins)
    def put(p, o): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
    out = []; first = next(iter(m.images)); put(A / f'models/block/{m.name}.json', m.json(f'block/{m.name}{first}'))
    for x, im in m.images.items():
        p = A / f'textures/block/{m.name}{x}.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, optimize=True); out.append(m.name + x)
        if x: put(A / f'models/block/{m.name}{x}.json', {'parent': NS + 'block/' + m.name, 'textures': {k: NS + f'block/{m.name}{x}' for k in ('m', 'particle')}})
    return out
def ring(r, n, off=0): return [(math.cos((i + off) * TAU / n) * r, math.sin((i + off) * TAU / n) * r, (i + off) * 360 / n) for i in range(n)]

# ================================================================ Quidditch
@thing
def quaffle():
    m = Item('quaffle', mats=dict(hide=Mat('5A1210 86201A AE3426 CC5038 E88860 FFC8A0', leather(), .12, jitter=.03), seam=Mat('2E0A0A 4A1412 6A201A', strands(.1), .06), strap=Mat('4A2412 74401F 9A5E32 C68A54', leather(), .16))); c = (8, 8, 8)
    m.sphere(c, 6, 'hide', 14, 7)
    for ax in 'yxz': m.disc(c, 6.12, -.24, .24, 'seam', 16, ax, hollow=.8)
    for lat, lon in ((0, 45), (0, 135), (0, 225), (0, 315), (52, 0), (52, 180), (-52, 90), (-52, 270)):   # grips pressed into the leather
        with m.onball(c, 5.9, lat, lon, 90 if lat == 0 else 0): m.disc((0, 0, 0), 2, -.3, .3, 'seam', 8, hollow=.45); m.mid((0, .75, 0), (.9, .45, 3), 'strap'); [m.mid((0, .4, z), (1.4, .7, .8), 'strap') for z in (-1.5, 1.5)]
    return m.pose((26, 145, 0), 6.5).save(A)
@thing
def bludger():
    m = Item('bludger', mats=dict(core=Mat('0C0C12 1A1B22 2A2C36 3E424E 5E6472 929AAC', metal(.12), .2, jitter=.02), rimm=Mat('3A3E48 5A606C 7E8694 A6AEBC D8DEE8', metal(), .2), dent=Mat('08080C 12131A 1E2028', flatpaint(), .05), heat=Mat('5A0E08 9A1E10 D84020 FF8A4A', crust(.3), 0, 0, glow=9))); c = (8, 8, 8)
    m.sphere(c, 5.4, 'core', 14, 7); m.disc(c, 5.75, -.65, .65, 'rimm', 16, hollow=.9); m.disc(c, 5.72, -.65, .65, 'rimm', 16, 'x', hollow=.9)
    for i in range(16):
        with m.onball(c, 5.75, 0, 22.5 * i): m.mid((0, .1, 0), (.75, .5, .75), 'iron', (0, 45, 0))
        with m.onball(c, 5.72, 22.5 * (i % 8) - 78.75, 90 if i < 8 else 270): m.mid((0, .1, 0), (.75, .5, .75), 'iron', (0, 45, 0))
    for lat, lon, r in ((38, 40, 1.3), (-34, 210, 1.5), (-40, 320, 1.1), (30, 140, 1.2), (44, 250, 1.4), (-20, 50, 1)):   # dents
        with m.onball(c, 5.4, lat, lon, lon): m.disc((0, 0, 0), r, -.2, .12, 'core', 8, hollow=.35); m.disc((0, 0, 0), r * .7, -.2, .05, 'dent', 8)
    for lat, lon, rl in ((28, 335, 20), (-30, 20, -30), (24, 200, 50), (-28, 130, 10)):    # it glows in the cracks
        with m.onball(c, 5.4, lat, lon, rl): m.mid((0, 0, -.9), (.35, .2, 1.8), 'heat', (0, 24, 0)); m.mid((.25, 0, .7), (.35, .2, 1.8), 'heat', (0, -28, 0)); m.mid((-.6, 0, .3), (.3, .2, 1.2), 'heat', (0, 62, 0))
    return m.pose((26, 150, 0), 6).save(A)
def snitch_wing(m, at, q, up, back=16, k=1.):
    """Swept back, eight feathers in two rows along a golden bone."""
    with m.at(at, (0, -q * back, q * up)):
        tip = lambda t: (q * (.4 + 7.6 * t) * k, (1.7 * math.sin(t * 2.6)) * k, (.2 + 1.9 * t * t) * k)
        m.path([tip(t) for t in (0, .3, .6, .85, 1)], .72 * k, 'gold', .3 * k)
        for i in range(7):
            t = .12 + i * .14; b = np.array(tip(t)); l = (3 + 2.4 * math.sin(t * 2.4)) * k; d = np.array((q * (.42 + t * .5), -.72 + t * .32, .38)); d /= np.linalg.norm(d); m.limb(b, b + d * l, 1.3 * k, 'feather', .5 * k, n=3, flat=.17, over=.06)
            if i < 5: m.limb(b + (0, .05, -.12 * k), b + d * l * .5 + (0, 0, -.14 * k), 1.15 * k, 'fluff', .8 * k, n=1, flat=.2)
SNITCH = dict(ballg=Mat('7A4208 B0701A DCA02C F8CC52 FFE98A FFFCE0', gloss(.3), .12, jitter=.01), feather=Mat('9AA4C0 C0CADC DEE6F0 F4F8FC FFFFFF', strands(.14, 1.1), .16), fluff=Mat('C09A4A E0C078 F4DEA4 FFF4D0', strands(.1), .1), groove=Mat('5A3008 84500E B07A1E', flatpaint(), .05))
def snitch_ball(m, c, r):
    m.sphere(c, r, 'ballg', 12, 6)
    for ax in 'yz': m.disc(c, r * 1.02, -r * .06, r * .06, 'groove', 16, ax, hollow=r * .2)
    for q in (0, 1):
        for lon in (0, 180):
            with m.onball(c, r, 0, 90 + 180 * q): m.disc((0, 0, 0), r * .42, -.1, r * .1, 'brass', 8, hollow=r * .14)
            with m.onball(c, r, 38 if q else -38, lon + 28): m.path([(-r * .35, .04, r * .2), (0, .06, -r * .1), (r * .35, .04, r * .1)], r * .1, 'brass')
@thing
def golden_snitch():
    m = Item('golden_snitch', mats=SNITCH); c = (8, 7, 8); snitch_ball(m, c, 2.6)
    for q in (-1, 1): snitch_wing(m, (8 + q * 2.4, 7.4, 8.2), q, 40, 12)
    m.pose((14, 170, 0), 5, fill=16); m.show['firstperson_righthand'] = m.grip((10, 208, 0), .62, (8, 4.4, 8), (-1.6, 4.6, 1)); return m.save(A)
@thing
def snitch_body(): m = Item('snitch_body', mats=SNITCH, px=3); snitch_ball(m, (8, 8, 8), 2.6); return m.pose(size=3).save(A)
@thing
def snitch_wing_():
    m = Item('snitch_wing', mats=SNITCH); snitch_wing(m, (8, 8, 8), 1, 0, 0); return m.pose((14, 180, 0), 4).save(A)
@thing
def beater_bat():
    m = Item('beater_bat', mats=dict(ash=Mat('6E4A24 96693A BC8C54 DCB47C F2D8A8', woodgrain(.16), .16), grip=Mat('2A140E 4A261A 6E3C28 9A6040', strands(.2, 1.2), .16)))
    m.lathe((8, 0, 8), [(1.25, 0, 1, 'dark'), (.98, .9, 6.4, 'grip'), (1.1, 6.2, 7.1, 'iron'), (1.15, 7, 8.6, 'ash'), (1.55, 8.5, 10, 'ash'), (2, 9.9, 11.6, 'ash'), (2.35, 11.5, 13.2, 'ash'), (2.55, 13.1, 18.2, 'ash'), (2.3, 18.1, 19.1, 'ash'), (1.7, 19, 19.7, 'ash')], 'ash')
    for i in range(5): m.disc((8, 1.4 + i, 8), 1.12, 0, .42, 'hide', 8, spin=i * 11)
    m.lathe((8, 0, 8), [(2.7, 14.1, 15.2), (2.7, 16.9, 17.5)], 'iron')
    for x, z, a in ring(2.72, 6): m.mid((8 + x, 14.65, 8 + z), (.5, .55, .55), 'brass', (0, -a, 0))
    m.disc((8, 0, 8), 2.62, 15.5, 16.6, 'red'); m.path([(8.9, .8, 8), (10.6, -.6, 8), (11, -3, 8.2), (9.8, -4.2, 8), (8.8, -2.6, 7.8), (8.2, .4, 8)], .42, 'hide')
    for p in ((9.9, 17.7, 6.6), (6.4, 13, 6.3)): m.mid(p, (.8, .3, .8), 'dark', (20, 40, 0))
    return m.pose((0, 180, -45), 12, hold=(8, 3.6, 8), held='stick', first=dict(rotation=[-24, 24, 16], translation=[-1.4, 2.6, 1], scale=[.55] * 3)).save(A)

# ================================================================ the decoy, the scarf
DECOY = dict(rubber=Mat('0C0A10 1C1920 302C36 4C4654 7A7286 B8B0C4', gloss(.24), .16), boot=Mat('6A2A10 9A4218 C8642C EC9250 FFCE9A', leather(), .16), eyew=Mat('B8BCC8 DDE2EA F6F8FC FFFFFF', gloss(.1), .1))
def decoy(m, rig=False):
    """Trumpet horn, rubber bulb, staring eyes, two boots. As a rig it has the bones body, bulb, eye_r, eye_l, leg_r, leg_l, foot_r, foot_l."""
    import contextlib; bone = m.bone if rig else (lambda *a, **k: contextlib.nullcontext()); step = 0 if rig else 1
    with bone('body', (8, 5, 10)):
        with bone('bulb', (8, 7.2, 10)): m.ball((8, 7.2, 10), 3.5, 'rubber', 8, 6, .95); m.disc((8, 7.2, 10), 3.7, -.35, .35, 'brass', 8)
        for r, z in ((1.5, 6.3), (1.3, 5.2), (1.6, 4.2), (2.2, 3.2), (3, 2.2)): m.disc((8, 7.2 + (10 - z) * .16, z), r, -.62, .62, 'brass', 8, 'z')
        m.disc((8, 8.6, 1.3), 3.8, -.4, .5, 'gold', 8, 'z', hollow=.8); m.disc((8, 8.6, 1.6), 3, -.1, .2, 'black', 8, 'z')
        for q, n in ((1, 'r'), (-1, 'l')):
            with bone('eye_' + n, (8 + q * 1.7, 11.6, 8.6)): m.ball((8 + q * 1.7, 11.6, 8.6), 1.75, 'eyew', 8, 5); m.mid((8 + q * 1.7 + q * .25, 11.7 - q * .3, 6.95), (1, 1, .5), 'black')
            m.limb((8 + q * 1.5, 9.6, 9), (8 + q * 1.7, 10.4, 8.8), 1, 'brass')
            hip = (8 + q * 1.8, 4.6, 10); kn = (8 + q * 2.4, 2.8, 10 + (q * 1.4 if step else 0) - .6); an = (8 + q * 2.3, 1.4, 10 + (q * 2.6 if step else .3))
            with bone('leg_' + n, hip):
                m.path([hip, kn, an], .8, 'iron')
                with bone('foot_' + n, an): r = (-q * 8 * step, 0, 0); m.mid((an[0], .8, an[2] - .8), (2, 1.6, 3.6), 'boot', r); m.mid((an[0], .2, an[2] - .8), (2.2, .5, 3.9), 'dark', r); m.mid((an[0], 1.9, an[2] + .3), (1.7, 1.2, 1.6), 'boot')
        m.limb((8, 10.2, 12), (8, 11.8, 14.4), .6, 'red'); m.mid((8, 12, 14.8), (1.2, 1.2, 1.2), 'gold', (45, 0, 45))
@thing
def decoy_detonator(): m = Item('decoy_detonator', mats=DECOY); decoy(m); return m.pose((16, 138, 0), 6).save(A)
@thing
def house_scarf():
    """Folded once and coiled: for the hand, the ground and the icon. Worn it is mesh 'scarf', see clothes3d.py."""
    m = Item('house_scarf', mats={**house_mats('none'), 'glow': Mat('E0B04A')})
    for j, (r, y, tilt) in enumerate(((4.7, 2.2, 5), (4.3, 4.6, -7))):
        n = 10; side = 2 * r * math.tan(math.pi / n)
        with m.at((8, y, 7.6), (tilt, 24 * j, tilt)):
            for i in range(n): m.box((-side / 2 - .15, -1.45, -r - 1), (side / 2 + .15, 1.45, -r + 1.1), 'first' if (i // 1) % 2 else 'second', (0, 360 / n * i, 0), (0, 0, 0)); m.box((-side / 2, 1.2, -r - .6), (side / 2, 1.75, -r + .7), 'first' if i % 2 else 'second', (0, 360 / n * i, 0), (0, 0, 0))
    m.mid((10.6, 3.9, 2.3), (3.6, 3.4, 2), 'first', (0, 0, 14))                          # the knot
    for q, L, z in ((0, 5, 1.8), (1, 3, 2.7)):
        for i in range(L): m.mid((11 + q * -2.6 + i * (.25 - q * .5), 2 - i * 1.75, z - (.25 if i % 2 else 0)), (3.1, 1.85, .9), 'second' if (i + q) % 2 else 'first', (0, 0, 7 - 12 * q))
        for i in range(5): m.limb((11 + q * -2.6 + L * (.25 - q * .5) - 1.25 + i * .62, 2.7 - L * 1.75, z), (11.1 + q * -2.6 + L * (.25 - q * .5) - 1.3 + i * .66, .9 - L * 1.75, z), .42, 'glow' if i % 2 else 'second')
    sk = {}
    for g in (0, 1):
        for h in HOUSE: sk[f'_{h}_{g}'] = {**house_mats(h), 'glow': Mat('E0B04A', glow=6) if g else Mat(CLOTH[h][0], cloth())}
    return m.pose((26, 152, 0), 7.5, head=dict(rotation=[0, 0, 0], translation=[0, 0, 0], scale=[0, 0, 0])).save(A, sk)   # worn it is a mesh, so the head shows nothing

# ================================================================ wands from the bench: one silhouette for each core, the wood is dyed by the game
@thing
def bench_wand():
    out = []; wood = Mat('6E6E6E 969696 BCBCBC DCDCDC F4F4F4 FFFFFF', woodgrain(.2), .14, tint=True); mats = dict(tint=wood, ivory=Mat('9A8E7A C4B8A0 E4DCC8 F6F0E2 FFFFFF', gloss(.14), .16), char=Mat('140C0C 281A18 402A26 64463C 987060', woodgrain(.3), .16), horn=Mat('3A2A20 6A5038 A08460 D6BE94', strands(.16), .14))
    for c in range(3):
        for f in (0, 3):
            m = Item(f'bench_wand_{c}_{f}', px=3, mats=mats, seed=40 + c)
            if c == 0:                                                                   # unicorn: straight, an ivory spiral
                m.lathe((8, 0, 8), [(.8, 0, .7, 'silver'), (.62, .6, 5, 'tint'), (.85, 5, 5.6, 'silver'), (.55, 5.5, 9.4), (.45, 9.3, 13), (.34, 12.9, 16.4), (.24, 16.3, 18.6)], 'tint', 8)
                for i in range(11): a = i * 50; m.mid((8 + math.cos(math.radians(a)) * .58, .9 + i * .38, 8 + math.sin(math.radians(a)) * .58), (.5, .62, .95), 'ivory', (24, -a, 0))
                m.disc((8, 0, 8), .5, -.7, .05, 'ivory', 4, spin=45)
            elif c == 1:                                                                 # dragon: knotted, a hooked pommel like a claw
                m.path([(8, 1, 8), (8.15, 3.4, 8), (7.9, 6, 8.1), (8.1, 9, 7.9), (7.95, 12, 8.05), (8.1, 15.4, 8), (8, 18.2, 8)], 1.3, 'tint', .42); m.path([(8, 1.2, 8), (8.3, -.2, 8), (9.3, -1, 8), (10.3, -.6, 8), (10.7, .4, 8)], 1.15, 'horn', .35)
                for y, x, s in ((2.2, .5, 1), (4.3, -.5, .9), (6.6, .45, .9), (9.6, -.35, .7), (12.4, .3, .6)): m.mid((8 + x, y, 8 + x * .4), (s, s * .9, s), 'tint', (20, 40, 30))
                m.lathe((8, 0, 8), [(.95, 5, 5.5, 'char'), (.95, 1.2, 1.7, 'char')], 'char'); [m.limb((8 + q * .5, 5.6, 8), (8 + q * 1.1, 7.2, 7.8), .45, 'char', .2, n=2) for q in (-1, 1)]
            else:                                                                        # phoenix: a gentle curve, a feather carved along the grip
                P = [(8 + .9 * math.sin(t * 2.4) - .3, -.2 + 18.4 * t, 8) for t in np.linspace(0, 1, 9)]; m.path(P, 1.25, 'tint', .36); m.mid(P[0], (1.5, .9, 1.5), 'gold', (0, 45, 0)); m.disc(P[3], .85, -.3, .3, 'gold')
                for i in range(5): p = np.array(lerp(P[0], P[3], .16 + i * .17)); m.limb(p + (0, -.4, -.62), p + (.75 - i * .06, .55, -.55), .42, 'gold', .2, n=2); m.limb(p + (0, -.4, -.62), p + (-.75 + i * .06, .55, -.55), .42, 'gold', .2, n=2)
                m.limb(np.array(P[0]) + (0, .3, -.7), np.array(P[3]) + (0, .8, -.66), .3, 'gold')
            if f: m.disc((8, 0, 8), .52 if c != 1 else .8, 14.6, 15, 'gold'); m.disc((8, 0, 8), .56 if c != 1 else .84, 13.7, 13.95, 'gold')
            m.pose((0, 180, -45), 9.5, hold=(8, 3, 8), held='stick'); m.show['firstperson_righthand'] = m.grip((-34, 14, 12), .62, (8, 3, 8), (.6, 1.6, 1.6)); m.show['thirdperson_righthand'] = m.grip((-58, 0, 0), .6, (8, 3, 8), (0, 1.4, 0)); out += m.save(A)
    return out

# ================================================================ blocks
@thing
def house_cup():
    m = Item('house_cup', mats={**house_mats('none'), 'enamel': Mat('5A5662', gloss(.2), .16)}); c = (8, 0, 8)
    m.lathe(c, [(4.2, 0, .9, 'ebony'), (3.7, .8, 1.7, 'ebony'), (3, 1.6, 2.3), (2, 2.2, 2.9), (1, 2.8, 5.2), (1.7, 3.7, 4.6, 'enamel'), (1.8, 5, 5.7), (2.8, 5.6, 6.4), (3.5, 6.3, 7.4), (3.8, 7.3, 11.4), (4.05, 11.2, 12.1)], 'silver'); m.disc(c, 4.05, 12, 12.6, 'gold', 8, hollow=.6); m.disc(c, 3.3, 11.9, 12.2, 'black')
    m.disc(c, 3.92, 7.7, 9.9, 'enamel'); m.disc(c, 3.98, 7.5, 7.8, 'gold'); m.disc(c, 3.98, 9.8, 10.1, 'gold')
    for q in (-1, 1): m.path([(8 + q * 3.6, 11, 8), (8 + q * 5.4, 11.7, 8), (8 + q * 6.5, 10.4, 8), (8 + q * 6.3, 8.4, 8), (8 + q * 5, 7.2, 8), (8 + q * 3.4, 6.8, 8)], .8, 'silver'); m.mid((8 + q * 6.4, 11.6, 8), (.8, .8, .8), 'gold', (45, 0, 45))
    m.mid((8, 8.8, 3.9), (2.2, 2.2, .6), 'gold'); m.mid((8, 7.6, 3.9), (1.6, 1.6, .58), 'gold', (0, 0, 45)); m.mid((8, 8.8, 3.6), (1.4, 1.5, .4), 'second')
    for q in (-1, 1): m.limb((8, 1.5, 4.6), (8 + q * 2.4, .7, 4.1), 1, 'first', flat=.3)       # ribbon on the foot
    m.mid((8, 1.6, 4.4), (1.2, 1, .8), 'first')
    return block(m, SK(lambda h: {**house_mats(h), 'enamel': Mat(CLOTH[h][0], gloss(.2), .16)}), size=8)
@thing
def wandmakers_bench():
    m = Item('wandmakers_bench', mats=dict(felt=Mat('1E3A2A 2C5540 3E7256 5E9474', cloth(.1), .1)))
    for i, z in enumerate((2, 6, 10, 14)): m.box((-.4, 11.4, z - 2.02), (16.4, 13, z + 1.98), 'pale' if i % 2 else 'wood')
    m.box((.4, 9.8, .6), (15.6, 11.5, 15.4), 'dark')
    for x in (1.6, 14.4):
        for z in (1.8, 14.2): m.lathe((x, 0, z), [(1.1, 0, 1), (.8, .9, 3), (1.15, 2.8, 4.2), (.85, 4, 8), (1.2, 7.8, 9.9)], 'dark')
    m.box((1.4, 2.6, 1.6), (14.6, 3.4, 14.4), 'wood')
    for i, (x, w, c) in enumerate(((2, 1.8, 'leather'), (4, 1.6, 'red'), (5.8, 2, 'night'), (8, 1.6, 'leather'))): m.box((x, 3.4, 4), (x + w, 6.6 + i % 2, 12), c); m.box((x + .15, 3.6, 3.9), (x + w - .15, 5, 4.2), 'paper')
    m.box((10.4, 3.4, 4), (14, 5, 12), 'dark'); m.box((10.8, 5, 4.4), (13.6, 6.2, 11.4), 'leather')
    m.box((5.4, 7.6, .2), (10.6, 9.9, 1.4), 'wood'); m.mid((8, 8.7, 0), (1.2, .7, .7), 'brass')          # drawer
    m.mid((7, 13.05, 7), (9.4, .3, 6), 'felt', (0, 6, 0)); m.limb((2.8, 13.7, 8.6), (11.6, 13.7, 5.8), .62, 'dark', .3, n=4); m.limb((2.8, 13.7, 8.6), (5, 13.7, 7.9), .85, 'ivory' if 'ivory' in m.mats else 'white')
    m.box((12.4, 13, 9.6), (15.4, 14.4, 14.4), 'iron'); m.box((12.4, 14.2, 9.6), (13.4, 16.4, 14.4), 'iron'); m.box((14.5, 14.2, 9.6), (15.4, 16.4, 14.4), 'iron'); m.limb((11.2, 15.3, 12), (12.6, 15.3, 12), .7, 'silver'); m.limb((11.3, 14.1, 12), (11.3, 16.5, 12), .4, 'brass')   # vice
    m.lathe((2.8, 13, 13.2), [(1.4, 0, 2), (1.6, 1.8, 2.2)], 'copper'); [m.limb((2.8 + a, 14, 13.2 + b), (2.8 + a * 2.4, 18 + i % 3 * .7, 13.2 + b * 2.4), .36, 'dark' if i % 2 else 'brass') for i, (a, b) in enumerate(((.5, .2), (-.5, .3), (.1, -.5), (-.1, .5)))]
    for i, (x, z) in enumerate(((5, 11.6), (6.4, 12.8), (7.6, 11.3), (9.2, 12.3), (8.6, 3.2), (12.6, 4.6))): m.mid((x, 13.3, z), (1.6, .5, .7), 'pale', (20, i * 47, 24)); m.mid((x + .5, 13.5, z + .3), (.6, .8, .6), 'pale', (0, i * 31, 40))
    m.lathe((13.4, 13, 3), [(1.3, 0, .5, 'brass'), (.9, .4, 2.4, 'cream')], 'cream'); m.mid((13.4, 15.9, 3), (.5, 1.1, .5), 'spark', (0, 45, 0)); m.mid((13.4, 15.4, 3), (.2, .5, .2), 'black')
    return block(m, size=10)
@thing
def quidditch_crate():
    m = Item('quidditch_crate', mats=dict(hide2=Mat('5A1210 86201A AE3426 CC5038 E88860', leather()), **{k: SNITCH[k] for k in ('ballg', 'feather', 'fluff', 'groove')}, core=Mat('0C0C12 1A1B22 2A2C36 3E424E 5E6472', metal(.12), .2)))
    m.box((1, 0, 3), (15, 1, 13), 'dark'); m.box((1, .8, 3), (15, 7, 4), 'leather'); m.box((1, .8, 12), (15, 7, 13), 'leather'); m.box((1, .8, 4), (2, 7, 12), 'leather'); m.box((14, .8, 4), (15, 7, 12), 'leather')
    for x in (1, 15):
        for z in (3, 13): m.box((x - .5, 0, z - .5), (x + .5, 7.3, z + .5), 'brass')
    for y in (.4, 6.6): m.box((.8, y, 2.8), (15.2, y + .7, 3.5), 'brass')
    m.box((.8, 6.6, 3), (1.5, 7.3, 13), 'brass'); m.box((14.5, 6.6, 3), (15.2, 7.3, 13), 'brass'); m.mid((8, 5.2, 2.7), (2.2, 2.6, .8), 'gold'); m.mid((8, 5, 2.3), (.5, .9, .3), 'black'); [m.path([(x, 4.4, 8 - 1.6), (x + q * 1.1, 3.6, 8 - 1), (x + q * 1.1, 3.6, 8 + 1), (x, 4.4, 8 + 1.6)], .5, 'hide') for x, q in ((.9, -1), (15.1, 1))]
    with m.at((8, 7, 13), (106, 0, 0)):                                                # lid, standing open
        m.box((-7, -.6, -10), (7, .5, 0), 'leather'); m.box((-6.3, -1.1, -9.3), (6.3, -.5, -.7), 'red')
        for x in (-6.8, 6.8): m.box((x - .5, -.8, -10.2), (x + .5, .8, .2), 'brass')
        m.box((-7.2, -.8, -10.3), (7.2, .8, -9.6), 'brass'); m.limb((-4, -1.5, -7.6), (3.4, -1.5, -2.6), 1.1, 'pale', 1.6, n=3); m.limb((-4, -1.5, -7.6), (-2, -1.5, -6.2), 1.2, 'hide'); [m.mid((x, -1.4, z), (.7, 1.6, 2.2), 'hide', (0, -34, 0)) for x, z in ((-1.2, -5.7), (2, -3.6))]
    m.box((2, 2.6, 4), (14, 3.6, 12), 'red'); m.ball((5, 5.8, 8.6), 2.9, 'hide2', 8, 5); m.disc((5, 5.8, 8.6), 3, -.2, .2, 'dark', 8)
    for x, z in ((9.9, 6), (12.2, 9.8)): m.ball((x, 5, z), 1.85, 'core', 8, 5); m.path([(x - 2, 4.4, z), (x - 1.2, 6.6, z), (x + 1.2, 6.6, z), (x + 2, 4.4, z)], .5, 'hide'); m.mid((x, 7, z), (.7, .4, .8), 'brass')
    m.ball((9.2, 4.9, 10.4), .9, 'ballg', 8, 4)
    for q in (-1, 1): m.limb((9.2 + q * .8, 5.1, 10.4), (9.2 + q * 2.2, 6.6, 10.8), .8, 'feather', .3, n=2, flat=.2)
    return block(m, size=10)
@thing
def owl_post_box():
    m = Item('owl_post_box', mats=dict(post=Mat('4A1A18 742A24 9A4034 BE6450 E09C7C', woodgrain(.14), .16), slate=Mat('2A2E3C 3E4456 5A6276 7E889C AAB4C4', crust(.12), .14), snow=Mat('A8A296 CFC9BC EDE8DC FCFAF4 FFFFFF', grain(.1, .9), .12), wing=Mat('8A7A64 B4A488 D8CAB0 F2EADA', scales(.3, 1.2), .12), face=Mat('D8CDB8 EEE6D6 FBF7EE FFFFFF', grain(.04), .1)))
    m.lathe((8, 0, 8), [(3.2, 0, .9, 'stone'), (2.5, .8, 1.8, 'stone')], 'stone'); m.box((6.9, 1.6, 6.9), (9.1, 6.2, 9.1), 'dark')
    for q in (-1, 1): m.limb((8 + q * .9, 3.4, 8), (8 + q * 4, 6.2, 8), .9, 'dark')
    m.box((2.6, 6, 3.8), (13.4, 12.6, 12.6), 'post'); m.box((2.2, 5.7, 3.4), (13.8, 6.5, 13), 'dark')
    for x in (2.6, 13.4):
        for z in (3.8, 12.6): m.box((x - .45, 6, z - .45), (x + .45, 12.8, z + .45), 'dark')
    for i in range(4):                                                                 # shingled roof
        w = 7.2 - i * 1.75
        for q in (-1, 1): m.box((8 + q * w, 12.6 + i * .95, 2.4 + .1 * i), (8 + q * (w - 2.3), 13.5 + i * .95, 14 - .1 * i), 'slate', (0, 0, -q * 20))
    m.box((7.3, 15.8, 2.6), (8.7, 16.7, 13.8), 'slate')
    m.box((4, 10.2, 3.4), (12, 11.6, 4), 'black'); m.box((3.7, 11.5, 2.9), (12.3, 12.2, 4), 'brass', (14, 0, 0)); m.box((3.7, 9.8, 3.1), (12.3, 10.3, 4), 'brass')
    m.mid((8, 11.2, 2.4), (5.4, .3, 3.4), 'paper', (24, 6, 4)); seal(m, (8.4, 11.6, 1.7), .7, 'y')
    m.box((5.6, 6.9, 3.3), (10.4, 9.3, 3.9), 'dark'); m.mid((8, 8, 3.1), (1, 1.2, .5), 'brass'); m.mid((8, 7.9, 2.8), (.4, .7, .3), 'black')
    m.limb((14, 8.2, 8), (14, 13.2, 8), .5, 'brass'); m.box((13.8, 11.2, 8.1), (14.3, 13.4, 11.6), 'red'); m.mid((14, 8, 8), (.8, 1, 1), 'brass')
    with m.at((8, 16.5, 8.4), (0, 14, 0)):                                              # a snowy owl waits on the ridge
        m.lathe((0, 0, 0), [(1.7, .2, 1.2), (2.1, 1, 3.6), (1.8, 3.4, 4.4)], 'snow'); m.disc((0, 0, 0), 1.9, 4.2, 5.4, 'snow'); m.disc((0, 0, 0), 2.05, 5.2, 7, 'snow'); m.disc((0, 0, 0), 1.6, 6.9, 7.6, 'snow')
        for q in (-1, 1):
            m.mid((q * 2, 2.6, .3), (.7, 3.4, 2.9), 'wing', (8, 0, q * 6)); m.mid((q * 1.7, .8, 1.6), (.6, 1.7, 1.6), 'wing', (24, 0, 0)); m.disc((q * .85, 6, -1.85), .95, -.25, .2, 'face', 8, 'z'); m.mid((q * .8, 6.05, -2.15), (.7, .7, .3), 'gold'); m.mid((q * .8, 6.05, -2.3), (.35, .4, .2), 'black'); m.limb((q * .3, 6.9, -2), (q * 1.6, 7.3, -1.7), .45, 'wing'); [m.limb((q * .7 + t * .35, .2, -.7), (q * .7 + t * .45, -.2, -1.5), .35, 'gold') for t in (-1, 1)]
        m.limb((0, 5.9, -2.1), (0, 5.2, -2.5), .55, 'black', .3, n=2); m.box((-1.2, -.3, 1), (1.2, .5, 3.4), 'wing', (-16, 0, 0))
    return block(m, size=11)
def lantern(hang):
    m = Item('dark_lantern' + ('_hanging' if hang else ''), mats=dict(smoke=Mat('1A1626 2A2438 3C3450 584E70', crust(.24), .1, 1, 120), blackiron=Mat('0E0D12 1C1B22 2E2D38 484858 747488 A8A8BC', metal(.12), .2))); d = 1.4 if hang else 0; c = (8, d, 8)
    m.disc(c, 3.7, 0, .8, 'blackiron'); m.disc(c, 3.2, .7, 1.3, 'blackiron'); m.disc(c, 2.7, 1.3, 6.8, 'smoke'); m.disc(c, 3.3, 6.7, 7.3, 'blackiron')
    for x, z, a in ring(3.1, 8, .5): m.mid((8 + x, d + 4, 8 + z), (.5, 5.8, .5), 'blackiron', (0, -a, 0)); m.mid((8 + x * 1.12, d + 7.4, 8 + z * 1.12), (.7, .7, .7), 'blackiron', (0, -a, 45))
    m.lathe(c, [(3.9, 7.2, 7.8), (3.1, 7.7, 8.5), (2.2, 8.4, 9.2), (1.3, 9.1, 9.9), (.7, 9.8, 10.5)], 'blackiron'); m.lathe(c, [(1.1, 1.2, 2.9)], 'cream'); m.mid((8.6, d + 1.7, 7.2), (.7, 1.2, .7), 'cream'); m.mid((8, d + 3.1, 8), (.25, .7, .25), 'black')
    m.path([(8, d + 3.6, 8), (8.4, d + 4.3, 7.8), (7.7, d + 5, 8.1), (8.2, d + 5.8, 8)], .5, 'smoke', .9)
    r = [(8, d + 10.4, 8), (6.9, d + 11, 8), (6.7, d + 12, 8), (8, d + 12.8, 8), (9.3, d + 12, 8), (9.1, d + 11, 8), (8, d + 10.4, 8)]; m.path(r, .5, 'blackiron')
    if hang: m.path([(8, d + 12.4, 8), (8, 16, 8)], .7, 'blackiron'); m.disc((8, 15.4, 8), 1.4, 0, .6, 'blackiron')
    return block(m, size=7)
@thing
def dark_lantern(): return lantern(False) + lantern(True)

# ================================================================ 24 cards: one frame, 24 people who blink
def person(m, o):
    """o: words that say what is built. The bust stands out of the card; x 4..12, y 4.4..14."""
    M = lambda c, z, mat, rot=None, **k: m.mid(c, z, mat, rot, **k); w = o.get('w', 3.4); Q = (-1, 1); has = o['is'].split().__contains__
    M((8, 5.4, 7), (6.4, 2.6, .8), 'robe'); M((8, 6.7, 6.95), (4.4, 1.2, .8), 'robe'); M((8, 6.9, 6.75), (1.6, 1.4, .9), 'skin'); M((8, 9, 6.8), (w, 3.7, 1), 'skin'); M((8, 8.6, 6.2), (.7, 1.1, .6), 'skin')
    for q in Q:
        M((8 + q * .85, 9.5, 6.28), (.75, .7, .2), 'eye'); M((8 + q * .78, 9.45, 6.2), (.36, .5, .2), 'pupil'); M((8 + q * .9, 10.15, 6.25), (1.1, .32, .3), 'hair', (0, 0, q * o.get('brow', 8))); M((8 + q * (w / 2 + .15), 9.1, 7), (.4, 1, .5), 'skin'); M((8 + q * 1.6, 6.2, 6.6), (.7, 2, .5), 'trim', (0, 0, q * 22))
    M((8, 7.7, 6.25), (1, .28, .2), 'lip'); M((8, 10.9, 6.9), (w + .3, .9, 1.2), 'hair')
    if has('long'): [M((8 + q * (w / 2 + .35), 8.3, 6.95), (.9, 5.4, 1), 'hair', (0, 0, q * 4)) for q in Q]
    if has('short'): [M((8 + q * (w / 2 + .1), 10, 6.95), (.6, 1.7, 1), 'hair') for q in Q]
    if has('wavy'): [M((8 + q * (w / 2 + .4 + .35 * (i % 2)), 10.4 - i * 1.1, 6.9), (1.2, 1.2, 1.1), 'hair', (0, 0, 20 * q)) for q in Q for i in range(5)]
    if has('curls'): [M((8 + 2.1 * math.cos(a), 10.7 + 1.5 * math.sin(a), 6.85), (1.3, 1.3, 1.2), 'hair', (0, 0, i * 25)) for i, a in enumerate(np.linspace(-.5, 3.64, 8))]
    if has('braids'): [M((8 + q * (2 + (i % 2) * .25), 9.2 - i * .95, 6.6), (.9, 1, .8), 'trim' if i == 4 else 'hair', (0, 0, 45)) for q in Q for i in range(6)]
    if has('bun'): M((8, 12, 7), (1.9, 1.7, 1.3), 'hair', (0, 0, 45)); M((8, 11.5, 6.6), (2.4, .4, .9), 'trim')
    if has('bald'): m.boxes = [b for b in m.boxes if not (b['mat'] == 'hair' and abs(b['c'][1] - 10.9) < .01)]; M((8, 11, 6.85), (w - .5, .7, .95), 'skin')
    if has('mane'): [M((8 + 2.4 * math.cos(a), 9.6 + 2.5 * math.sin(a), 7.05), (1.5, 1.5, 1), 'hair', (0, 0, i * 31)) for i, a in enumerate(np.linspace(-1.1, 4.24, 11))]
    if has('beard'): M((8, 7, 6.5), (3, 2, .8), 'hair'); M((8, 8.15, 6.3), (2.4, .5, .5), 'hair')
    if has('chops'): [M((8 + q * 1.5, 8.2, 6.4), (.8, 1.8, .6), 'hair') for q in Q]
    if has('longbeard'): M((8, 6.6, 6.45), (2.9, 2.9, .8), 'hair'); M((8, 5.2, 6.45), (1.8, 1.8, .72), 'hair'); M((8, 8.15, 6.3), (2.6, .6, .55), 'hair')
    if has('goatee'): M((8, 6.9, 6.35), (.9, 1.7, .6), 'hair'); M((8, 8.05, 6.25), (2, .3, .4), 'hair')
    if has('tash'): [M((8 + q * .8, 8.05, 6.2), (1.5, .45, .45), 'hair', (0, 0, -q * 14)) for q in Q]
    if has('point'): M((8, 11.3, 6.75), (5.8, .6, 1.4), 'hat', (0, 0, 3)); M((8, 12.2, 6.85), (3.3, 1.6, 1.1), 'hat'); M((8.3, 13.4, 6.9), (1.9, 1.4, .9), 'hat', (0, 0, -14)); M((8.9, 14.2, 6.95), (.9, 1, .7), 'hat', (0, 0, -34)); M((8, 11.75, 6.6), (3.4, .5, 1.1), 'trim')
    if has('patched'): M((7.2, 12.5, 6.25), (.9, .8, .2), 'trim', (0, 0, 12)); M((8.6, 13.4, 6.4), (.7, .6, .2), 'robe', (0, 0, -20))
    if has('crown'): M((8, 11.5, 6.65), (3.8, .7, 1.1), 'metal'); [M((8 + i * 1.2, 12.1, 6.65), (.6, 1.1, .9), 'metal', (0, 0, 45)) for i in (-1, 0, 1)]; M((8, 11.6, 6.05), (.6, .6, .3), 'gem', (0, 0, 45))
    if has('diadem'): [m.limb((8 + q * 1.9, 11, 6.3), (8, 10.6, 6.1), .4, 'metal') for q in Q]; M((8, 10.8, 6), (.7, .9, .3), 'gem', (0, 0, 45)); [m.limb((8 + q * .3, 11, 6.3), (8 + q * 1.6, 12.4, 6.6), .4, 'metal') for q in Q]
    if has('cap'): M((8, 11.6, 6.85), (4, 1.3, 1.2), 'hat'); M((9.2, 12.2, 6.8), (2.6, 1.2, 1.1), 'hat', (0, 0, -16)); M((8, 11, 6.7), (3.9, .5, 1.3), 'trim')
    if has('feather'): m.path([(9.6, 11.8, 6.2), (11, 13, 6.2), (11.4, 14.2, 6.4)], .8, 'white', .3)
    if has('helm'): M((8, 11.7, 6.85), (4.1, 1.9, 1.3), 'metal'); M((8, 12.8, 6.85), (2.6, .7, 1.1), 'metal'); M((8, 10.1, 6.05), (.5, 1.6, .3), 'metal'); [m.path([(8 + q * 2, 12, 6.8), (8 + q * 3.1, 12.7, 6.7), (8 + q * 3.2, 14, 6.6)], 1, 'cream', .4) for q in Q]
    if has('hood'): [M((8 + q * 2.3, 9.2, 6.85), (1, 5.6, 1.5), 'hat', (0, 0, q * 5)) for q in Q]; M((8, 11.9, 6.85), (4.6, 1.2, 1.5), 'hat'); M((8, 12.9, 6.9), (2.4, 1, 1.2), 'hat')
    if has('veil'): [M((8 + q * 2.2, 8.4, 6.95), (.9, 6, 1), 'white', (0, 0, q * 4)) for q in Q]; M((8, 11.6, 6.85), (4.4, 1, 1.4), 'white'); M((8, 11, 6.25), (3.8, .35, .4), 'trim')
    if has('turban'): [M((8, 11.2 + i * .75, 6.8), (4.3 - i * .7, .95, 1.5), 'white' if i % 2 else 'hat', (0, 0, (-1) ** i * 9)) for i in range(4)]; M((8, 11.8, 5.95), (.8, .8, .3), 'gem', (0, 0, 45))
    if has('laurel'): [m.limb((8 + q * 2.1, 10.4 + i * .5, 6.4), (8 + q * (2.5 - i * .5), 11.2 + i * .5, 6.2), .65, 'leaf', .25, n=2) for q in Q for i in range(4)]
    if has('glasses'): [m.disc((8 + q * .9, 9.5, 6.1), .85, -.1, .1, 'metal', 8, 'z', hollow=.22) for q in Q]; M((8, 9.6, 6.05), (.5, .25, .2), 'metal')
    if has('patch'): M((8.85, 9.5, 6.1), (1.2, 1.1, .3), 'black'); m.limb((6.2, 10.6, 6.2), (9.9, 9.4, 6.2), .3, 'black')
    if has('hump'): M((10.6, 7.4, 7.1), (2.8, 3, .9), 'robe', (0, 0, 30))
    if has('ruff'): [M((8 + math.cos(a) * 2.2, 6.7 + math.sin(a) * .7, 6.5), (.9, 1, .9), 'white', (0, 0, 45)) for a in np.linspace(3.14, 6.28, 7)]
    # what they hold, and what is behind them
    if has('hawthorn'): m.path([(4.4, 4.6, 7.3), (4.9, 8, 7.3), (4.6, 11, 7.3), (6, 13.4, 7.3)], .6, 'dark'); [M(p, (1.2, 1.1, .3), 'leaf', (0, 0, i * 30)) for i, p in enumerate(((4.7, 11.6, 7.2), (5.4, 13, 7.2), (6.6, 13.6, 7.2), (4.6, 9, 7.2)))]; M((5.3, 12.2, 7), (.5, .5, .3), 'white')
    if has('raven'): M((11.3, 8, 6.8), (1.7, 2.1, .9), 'black', (0, 0, 24)); M((10.8, 9.4, 6.7), (1.2, 1.1, .9), 'black'); m.limb((10.3, 9.3, 6.6), (9.6, 9, 6.5), .4, 'gold', .2, n=2); M((10.6, 9.6, 6.2), (.25, .25, .2), 'gold'); m.limb((11.9, 7.2, 6.9), (12, 5.6, 7), .8, 'black')
    if has('sword'): m.limb((4.8, 4.6, 6.4), (4.8, 11.6, 6.4), .7, 'silver', flat=.4); m.limb((3.9, 6.2, 6.3), (5.7, 6.2, 6.3), .5, 'gold'); M((4.8, 4.6, 6.3), (.9, .9, .6), 'gem', (0, 0, 45))
    if has('cup'): m.lathe((11.2, 4.6, 6.4), [(.8, 0, .3), (.3, .2, 1), (.9, 1, 2.3)], 'gold')
    if has('book'): M((10.8, 5.7, 6.2), (2, 2.4, .8), 'trim', (0, 0, -10)); M((10.75, 5.7, 5.8), (1, 1.2, .2), 'gold', (0, 0, -10))
    if has('snake'): m.path([(4.2, 4.8, 6.3), (5.6, 5.4, 6.1), (6, 6.6, 6.1), (4.7, 7.3, 6.2), (4.5, 8.7, 6.2), (5.2, 9.5, 6.1)], .8, 'leaf', .6); M((5.4, 9.7, 5.9), (1.1, .7, .8), 'leaf', (0, 0, -14)); M((5.6, 9.85, 5.5), (.25, .25, .2), 'gold')
    if has('phoenix'): M((11.2, 11.5, 7.1), (1.2, 1.8, .5), 'red', (0, 0, -20)); m.limb((11.2, 10.8, 7.2), (11.8, 8.6, 7.2), .7, 'gold', .3, n=2); m.limb((11.2, 12, 7), (12, 13.6, 7.1), .9, 'red', .4, n=2); M((10.8, 12.7, 7), (.7, .7, .5), 'red')
    if has('stone'): M((11.1, 6, 6.2), (1.5, 1.7, 1), 'gem', (20, 30, 45), glow=9); M((11.1, 4.9, 6.4), (1.7, 1, .9), 'skin')
    if has('pig'): M((11, 5.6, 6.3), (2.2, 1.9, 1), 'pig'); M((10.7, 5.4, 5.7), (1.1, .8, .4), 'pig2'); [M((10.7 + q * .25, 5.4, 5.45), (.22, .3, .1), 'black') for q in Q]; [M((11 + q * .8, 6.7, 6.2), (.6, .6, .4), 'pig2', (0, 0, 45)) for q in Q]; [M((11 + q * .55, 6, 5.75), (.25, .3, .1), 'black') for q in Q]
    if has('flask'): M((11.1, 5.4, 6.3), (1.8, 1.7, .9), 'leaf', (0, 0, 0)); M((11.1, 6.6, 6.3), (.7, .9, .7), 'white'); M((11.1, 7.2, 6.3), (.9, .5, .8), 'wood')
    if has('birds'): [(M((x, y, 7.1), (1.1, .7, .4), c, (0, 0, 14)), m.limb((x, y, 7), (x + .9, y + .9, 7), .6, c, .25, n=2), M((x - .6, y + .2, 7), (.4, .4, .4), 'gold')) for x, y, c in ((4.9, 12.8, 'red'), (11.3, 13, 'leaf'), (4.7, 9.6, 'white'))]
    if has('bars'): [m.box((x - .15, 4.4, 5.75), (x + .15, 14.2, 6), 'iron') for x in (4.6, 6.2, 9.8, 11.4)]
    if has('stars'): [M((x, y, 7.2), (z, z, .2), 'spark', (0, 0, 45)) for x, y, z in ((4.7, 13, .6), (5.6, 11.4, .35), (11.2, 13.4, .5), (11.5, 10.7, .35), (4.6, 9, .35))]; m.disc((11, 6, 6.3), 1.5, -.1, .15, 'gold', 8, 'z', hollow=.25); m.limb((9.8, 5, 6.2), (12, 7.2, 6.2), .25, 'gold')
    if has('houses'): [(M((x, y, 7.2), (1.8, 2, .3), 'cream'), M((x, y + 1.3, 7.15), (1.7, 1.7, .3), 'red', (0, 0, 45)), M((x, y - .3, 7), (.6, .8, .2), 'spark')) for x, y in ((4.9, 9.4), (11.2, 9.8))]
    if has('hammer'): m.limb((11, 4.6, 6.2), (11, 9, 6.2), .5, 'wood'); M((11, 9.3, 6.1), (2.2, 1.2, 1), 'iron')
    if has('snitch'): M((4.9, 11.6, 6.6), (1, 1, .8), 'gold', (0, 0, 45)); [m.limb((4.9 + q * .5, 11.8, 6.7), (4.9 + q * 1.2, 12.9, 6.8), .6, 'white', .2, n=2) for q in Q]
    if has('case'): M((10.8, 5.2, 6.1), (2.8, 1.8, 1), 'leather'); M((10.8, 6.3, 6.1), (1, .4, .4), 'brass'); M((10.8, 5.3, 5.55), (.6, .6, .2), 'brass'); m.path([(11.6, 6, 5.9), (12, 7, 5.9), (11.5, 7.5, 5.9)], .4, 'leaf')
    if has('beans'): [M((9.4 + (i % 4) * .8, 4.8 + i // 4 * .75, 6), (.65, .5, .5), c, (0, 0, i * 40)) for i, c in enumerate(('red', 'gold', 'leaf', 'white', 'pig2', 'gem', 'gold', 'red'))]
    if has('fire'): [m.limb((4.4 + i * 1.02, 4.3, 5.9 + (i % 2) * .3), (4.5 + i * 1.02, 6 + (i * 7 % 4) * .55, 6.1), 1, 'flame', .3, n=3) for i in range(8)]
    if has('owl'): M((8, 12.9, 6.6), (1.9, 2.2, 1.1), 'wood'); [M((8 + q * .5, 13.3, 6), (.7, .7, .2), 'cream') for q in Q]; [M((8 + q * .5, 13.3, 5.9), (.3, .3, .2), 'black') for q in Q]; M((8, 12.9, 6), (.3, .4, .3), 'gold'); [M((8 + q * .8, 14.1, 6.5), (.5, .6, .5), 'wood', (0, 0, 45)) for q in Q]
    if has('seven'): M((4.9, 12.6, 7.2), (1.8, .5, .3), 'gold'); m.limb((5.5, 12.5, 7.2), (4.7, 10, 7.2), .5, 'gold'); [M((11, 13.2 - i * .75, 7.2), (.4, .4, .3), 'gold', (0, 0, 45)) for i in range(7)]
    if has('powder'): [m.limb((x, 4.4, 6.9), (x + .2, 8 + i % 3 * 1.4, 7.1), 1.1, 'green', .3, n=3) for i, x in enumerate((4.6, 5.4, 11, 11.7))]; [M((9.8 + i * .5, 5 + i % 2 * .5, 6), (.4, .4, .3), 'green', (0, 0, 45)) for i in range(4)]
    if has('sea'): [M((4.6 + i * 1.15, 4.8 + (i % 2) * .3, 6.05), (1.25, 1.2, .5), 'wave', (0, 0, 45)) for i in range(7)]
    if has('serpent'): m.path([(10.6, 5, 7), (12, 7, 6.9), (11, 9, 6.9), (11.8, 11, 6.8), (10.8, 12.4, 6.7)], 1.2, 'leaf', .8); M((10.4, 12.6, 6.5), (1.7, 1, 1), 'leaf', (0, 0, 10)); M((10.2, 12.8, 5.95), (.3, .3, .2), 'gold')
    if has('fish'): M((4.9, 11.2, 7), (1.9, 1.1, .4), 'gem', (0, 0, 20)); m.limb((5.6, 11.5, 7), (6.3, 12.2, 7), 1, 'gem', .5, flat=.3); M((4.3, 11.1, 6.8), (.25, .25, .2), 'black'); [M((11.2, 9 + i * 1.4, 7.1), (.5 + i % 2 * .3,) * 2 + (.2,), 'white', (0, 0, 45)) for i in range(4)]
SKIN = dict(pale='8E6A5A BC947E E8C4A8 F8DCC4 FFF0E0', fair='8A5A3C B88058 DEAA7E F2CCA2 FFE8CC', tan='6E4424 976238 C08A56 DCAE7C F2D2A6', brown='44281A 6A4228 8E5E3C B07E54 D0A47A', green='4E6244 74886A A4B690 C8D4B0 E4ECD0')
CARDS = [                                                                              # who, sky, skin, hair, robe, trim, hat, what
    ('2A3A6A', 'fair', 'DCDCE6', '2C4A8C', 'E0B04A', '2C4A8C', 'long longbeard point patched hawthorn'), ('3A2450', 'pale', '1E1822', '3E1A4A', 'C3CCD1', '3E1A4A', 'long diadem raven'), ('7A3A22', 'tan', 'B8541E', 'A3262C', 'E0B04A', '8A5A34', 'mane beard point sword'), ('6A6A3A', 'fair', 'B4742A', 'D8A02A', '2B2622', '2B2622', 'braids bun cup'), ('3A5A8A', 'pale', '241C24', '2B4F94', 'B98F56', '2B4F94', 'long diadem book'), ('1E4034', 'fair', '6A6A66', '1F5A40', 'C3CCD1', '16382A', 'bald goatee hood snake'),
    ('4A3472', 'fair', 'F0F0F6', '6A3A8E', 'E0B04A', '6A3A8E', 'long longbeard glasses phoenix cap'), ('5A4A2A', 'pale', 'D4CEC4', '7A2A3A', 'E0B04A', '4A1A28', 'short beard cap stone'), ('2A6A7A', 'tan', '3A2016', 'E8E0D0', 'E0B04A', 'E8E0D0', 'wavy laurel pig'), ('3E4A3A', 'fair', '7A5638', '4A3A2A', 'A83434', '1E1A18', 'short chops cap flask ruff'), ('2A6070', 'pale', 'C8642C', '2E6E62', 'E0D0A0', '2E6E62', 'wavy crown birds'), ('2E2A34', 'fair', '4A342A', '2A3A52', 'D0B070', '141620', 'short beard cap bars book'),
    ('141C4A', 'brown', '2A1C18', '8A4A2A', 'E8D8A8', 'C85A2A', 'beard turban stars'), ('5A7A4A', 'tan', 'D8B060', '5A4A34', 'B8A070', '5A4A34', 'mane tash helm houses'), ('5A2E1A', 'brown', '241A18', '6A4A30', '3A2A20', '6A4A30', 'curls beard hammer snitch'), ('4A6A5A', 'fair', 'B87A34', '2E6A7A', 'E0C050', '2E6A7A', 'curls short case'), ('8A4A6A', 'fair', '8A5A30', 'E07AA0', 'F4F0E6', 'F2C84A', 'bald tash short beans'), ('3A1A1A', 'pale', 'D86A2A', '4A3A6A', 'E0B04A', '4A3A6A', 'wavy veil fire'),
    ('3A3A5A', 'fair', 'A8A0A0', '6A8A3A', 'E07A3A', '6A8A3A', 'mane tash owl'), ('5A5A3A', 'green', 'A8A494', '6A5440', '9A8A6A', '4A3A2E', 'long patch hump hood'), ('2E3E5E', 'brown', '1E1614', '7A4A9A', 'E0B04A', '7A4A9A', 'bun glasses seven'), ('2A4A34', 'pale', '7A3A1E', '1E6A4A', 'D8E0A0', '1E6A4A', 'curls short powder'), ('2A4A6A', 'tan', '6A5A48', 'D8B03A', '2A4A6A', 'D8B03A', 'chops beard hood sea serpent'), ('1E6A7A', 'fair', 'E8C070', '3AA0A0', 'F4F0E6', '3AA0A0', 'wavy laurel fish')]
@thing
def frog_card():
    out = []
    for i, (sky, skin, hair, robe, trim, hat, what) in enumerate(CARDS):
        m = Item(f'frog_card_{i}', px=3, seed=200 + i, mats=dict(back=Mat('1E1648 2C2266 3E3288 5648A8 7A6CCC', grain(.06)), sky=Mat(sky, grain(.14, 3)), skin=Mat(SKIN[skin], grain(.05)), hair=Mat(hair, strands(.18)), robe=Mat(robe, cloth()), trim=Mat(trim, cloth(.06), .14), hat=Mat(hat, cloth(.12), .16), lip=Mat('8A3A3A A05048 B86A5C', flatpaint(), 0), eye=Mat('D8D4D0 F8F6F2 FFFFFF', flatpaint(.1), 0), pupil=Mat('14101C 201828 2A2030', flatpaint(-.1), 0), metal=Mat('6A5A2A A88A3A D8BC58 F6E49A FFFAD8', metal(.2), .18) if skin != 'tan' or 'glasses' in what else MATS['iron'], gem=Mat('2A5A9A 3E86CE 6AB4EE B4E0FF FFFFFF', facets(), .1) if 'stone' not in what else Mat('8A0E1A C82030 F05048 FFA08A', facets(), .1),
            pig=Mat('B87A7A DCA0A0 F2C0BC FFDCD4', grain(.06)), pig2=Mat('A86066 CE8486 E8A6A4', grain(.05)), flame=Mat('C83A10 F07A1E FFB83A FFE48A FFFBD0', flatpaint(.05), 0, 0, glow=10), green=Mat('1A8A3A 3AC05A 7CEC8A D0FFD0', flatpaint(.05), 0, 0, glow=10), wave=Mat('1E4A7A 2E6EA4 5A9ECC B0DCF0 FFFFFF', gloss(), .14)))
        m.box((3, 1, 7.6), (13, 15, 8.4), 'back'); m.box((3.9, 4.2, 7.35), (12.1, 14.2, 7.65), 'sky')
        for a, b in (((2.8, .8), (3.9, 15.2)), ((12.1, .8), (13.2, 15.2)), ((3.9, 14.2), (12.1, 15.2)), ((3.9, .8), (12.1, 1.7)), ((3.9, 3.7), (12.1, 4.4))): m.box((*a, 7.0), (*b, 8.75), 'gold')
        for x in (3.3, 12.7):
            for y in (1.3, 14.7): m.mid((x, y, 7.9), (1.7, 1.7, 2.1), 'gold', (0, 0, 45))
        m.box((3.9, 1.7, 7.3), (12.1, 3.7, 7.7), 'paper', art={'n': lines(25, 6, (2, 3), i + 4, '2C1E40')}); person(m, {'is': what, 'brow': 8 if i % 3 else -4, 'w': 3.4 + (i * 5 % 3 - 1) * .22})
        with m.at((8, 8, 8.45), (90, 0, 0)): star(m, (0, .15, 0), 4.2, 'gold', .4); m.disc((0, 0, 0), 4.9, 0, .3, 'gold', 16, hollow=.6)
        shut = {'eye': m.mats['skin'], 'pupil': m.mats['skin'].but(m.mats['skin'].tones[:3] if hasattr(m.mats['skin'], 'tones') else None)}; m.pose((12, 156, 0), 5.2, fill=15.4); m.bake({'': {}, 'shut': shut})
        a, b = m.images[''], m.images['shut']; im = Image.new('RGBA', (a.width, a.height * 2)); im.paste(a, (0, 0)); im.paste(b, (0, a.height)); p = A / f'textures/item/{m.name}.png'; im.save(p, optimize=True)
        (p.parent / (p.name + '.mcmeta')).write_text(json.dumps({'animation': {'frames': [{'index': 0, 'time': 50 + i * 7}, {'index': 1, 'time': 3}, {'index': 0, 'time': 9 + i % 5 * 11}, {'index': 1, 'time': 3}]}}) + '\n', 'utf-8', newline='\n'); (A / f'models/item/{m.name}.json').write_text(json.dumps(m.json(), separators=(',', ':')) + '\n', 'utf-8', newline='\n'); out.append(m.name)
    return out

THINGS = {k: v for k, v in _ALL.items() if v.__module__ == __name__}
if __name__ == '__main__':
    n = 0
    for k, f in THINGS.items():
        if len(sys.argv) < 2 or k.strip('_') in sys.argv[1:]: n += len(f())
    print('things3d magic:', n, 'models')
