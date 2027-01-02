"""What flies or lies about in the fights: club, chandelier, barrel, golden egg, roast, cup, diary, phoenix, and the chain of the dragon. python things.py <preview folder> [name ...]"""
import math, sys
from forms import *
import geo
import troll
Z = (0, 0, 0); TAU = 2 * math.pi
def key(*k): return dict(rot=[(t, v, *e) for t, v, *e in k])
def shine(k=.2, seed=3): return lambda c: k * (np.sin(c.P[:, 1] * 1.1 + c.P[:, 0] * .7 + 2 * noise(c.P, 3, seed)) * .5) + .16 * (noise(c.P, 1.4, seed + 1) - .5) + .12 * (c.v < .25)
SILVER = Mat('20242e 3a4150 5b6577 828d9f abb5c4 d2dae4 f4f8fc', shine(.3)); IRON = Mat('0f1013 1b1d21 2a2d32 3d4147 545a61 727980 989fa5', lambda c: .3 * (fbm(c.P, 2.4, 6) - .5) + .1 * (noise(c.P, .9, 9) > .82), extra=('2a150c 4a2413 6e3719 8f4e26',))
GOLD = Mat('3a1d06 63390b 93600f c08a20 e2b440 f8dc7a fff6c4', shine(.26))
def one(name, tex, mats, bounds, build, anims=None):
    m = Sculpt(name, tex, mats); m.bone('root', None, Z); build(m); m.bake(bounds, reach=5); a = Anim()
    if anims: anims(a)
    else: a.loop('idle', 2, {'root': dict(rot=[(0, Z), (2, Z)])})
    a.save(name); return m, a.a

def cup():
    """The cup lies on its side, half sunk in the grass; the crystal in it lights up (bone `light`) when it wakes."""
    ice = Mat('0a1630 122a58 1f4a8c 3474c0 5fa4e4 a4d4fa e8f8ff', lambda c: .3 * (cells(c.P, 2.2, 3)[2] - .5) + .16 * (c.u + (1 - c.v) < .7)); lit = Mat('2a78d8 5fb4ff a8e0ff e4faff ffffff', lambda c: .2 + .3 * (cells(c.P, 2.2, 3)[2] - .5), glow=1, ao=0)
    def build(m):
        b = m.bone('cup', 'root', (0, 3.4, 0), (72, 24, 14)); c = V(0, -2, 0)
        shell(m, b, c, [(3.9, 0), (3.6, .8), (2.2, 1.4), (1.2, 2.2)], 'silver', 8, .9); ring(m, b, c + (0, .5, 0), 3.9, (.6, .8), 'dark', 8)
        tube(m, b, [c + (0, y, 0) for y in (1.6, 2.6, 3.4, 4.2)], [1.7, 1.2, 1.3, 1.7], 'silver'); shell(m, b, c, [(1.2, 2.5), (1.9, 3), (1.2, 3.6)], 'ice', 8, .8)
        shell(m, b, c, [(1.4, 4), (3.1, 4.8), (3.9, 6.4), (4.1, 8.6), (4.0, 10.6), (4.6, 12.2)], lambda r, i: 'silver' if r in (0, 4) or i % 2 else 'ice', 12, .8, wide=1.06); ring(m, b, c + (0, 12.3, 0), 4.6, (.8, .9), 'silver', 12); ring(m, b, c + (0, 6.2, 0), 3.95, (.5, .6), 'dark', 12)
        shell(m, b, c, [(3.2, 6), (3.3, 11.6)], 'dark', 8, .3)                          # the dark inside
        for k in range(3):                                                             # three handles, each a dragon's neck
            a = k * TAU / 3 + .5; o = V(math.sin(a), 0, math.cos(a)); at = lambda r, y: c + o * r + (0, y, 0); p = curve([at(4.2, 11.4), at(6.4, 11.9), at(7.3, 9.8), at(6.3, 7.4), at(4.4, 6.2), at(3.4, 5)], 8); tube(m, b, p, [1.1, 1.0, 1.1, 1.2, 1.1, 1.0, .9, .8, .6], 'silver', up=o, sides=4); put(m, b, at(6.9, 12.2), (1.3, 1.1, 2), 'silver', frame((0, 1, 0), o)); put(m, b, at(7.5, 12.4), (.5, .5, .4), 'ice', frame((0, 1, 0), o)); bar(m, b, at(6.2, 12.4), at(5.4, 13.6), .5, 'dark', o)
        l = m.bone('light', b, c + (0, 8, 0)); shell(m, l, c, [(3.2, 4.75), (4.02, 6.4), (4.22, 8.6), (4.12, 10.5)], lambda r, i: 'lit', 12, .3, skip={(r, i) for r in range(3) for i in range(12) if i % 2}); shell(m, l, c, [(2.05, 2.95), (2.05, 3.1)], 'lit', 8, .3); shell(m, l, c, [(3.0, 6.4), (3.0, 11.4)], 'lit', 8, .3)
        r = np.random.default_rng(4)                                                   # torn turf where it hit the ground
        for i in range(9): a = TAU * i / 9; m.mid('root', (6 * math.cos(a) * r.uniform(.6, 1.1), .3, 5 * math.sin(a) * r.uniform(.6, 1.1) + 1), (r.uniform(1.6, 3.4), r.uniform(.8, 1.6), r.uniform(1.6, 3)), 'earth', (r.uniform(-20, 20), r.uniform(0, 90), r.uniform(-20, 20)))
    def anims(a):
        off = {'scale': {0.: (.001,) * 3}}; a.loop('idle', 2, {}, {'light': off})
        a.loop('awake', 1.2, {'cup': dict(rot=[(0, Z), (.1, (1.5, 0, 2)), (.2, (-1, 0, -2)), (.3, (1, 0, 1.4)), (.4, Z), (1.2, Z)], pos=[(0, Z), (.6, (0, .5, 0)), (1.2, Z)]), 'light': dict(scale=[(0, (1, 1, 1)), (.3, (1.05, 1.03, 1.05)), (.6, (1, 1, 1)), (.9, (1.04, 1.02, 1.04)), (1.2, (1, 1, 1))])})
    return one('prop_cup', (128, 128), dict(silver=SILVER, dark=Mat('0c0e14 1a1e28 2c3240 444c5e 646e82', shine(.2)), ice=ice, lit=lit, earth=Mat('15120c 241d13 37301c 4a4a26 5e6632', lambda c: .3 * (fbm(c.P, 2, 4) - .5))), (2, 1.5, .4), build, anims)

def diary():
    """An old black book lies open and its pages will not lie still; `awake` is after the blow: the fang stands in it and it bleeds ink."""
    ink = Mat('020203 07070b 0e0e16 191926 34344e', lambda c: .3 * (noise(c.P, 2.4, 3) > .72) + .1 * c.n[1], ao=.4)
    def lines(c):                                                                     # writing that nobody wrote, eaten by the ink from the middle outwards
        row = (c.P[:, 2] * 1.0) % 1.5; word = noise(np.stack([c.P[:, 0] * 1.4, c.P[:, 0] * 0, np.floor(c.P[:, 2] / 1.5)], 1), .9, 7); d = np.hypot(c.P[:, 0] - 1.2, c.P[:, 2] * .8); wet = d + 2.4 * (noise(c.P, 2, 5) - .5) < 3.2; return .12 * (fbm(c.P, 3, 2) - .5) - .1 * (np.abs(c.P[:, 0]) < 1.2), 1, np.where(wet, 1, np.where((row < .5) & (word > .42) & (np.abs(np.abs(c.P[:, 0]) - 4.4) < 3), 2, 0))
    def build(m):
        for s in (-1, 1):
            q = '_l' if s > 0 else '_r'; h = m.bone('half' + q, 'root', (.6 * s, .7, 0), (0, 0, -5 * s)); m.box(h, (min(.4 * s, 9 * s), .2, -6.6), (8.6, .8, 13.2), 'leather')
            for x, z in ((8.5, -6.1), (8.5, 6.1), (1.4, -6.1), (1.4, 6.1)): m.mid(h, (x * s, .6, z), (1.7, 1.15, 1.7), 'brass', (0, 45, 0)); m.mid(h, (x * s + .2 * s, .55, z * 1.02), (1.2, 1, 1.2), 'brass')
            for k, (w, y, r) in enumerate(((8.2, 1.3, 0), (8, 2.0, 2), (7.6, 2.6, 5))): m.mid(h, (s * (w / 2 + .3), y, 0), (w, .75, 12.2 - .3 * k), 'page', (0, .8 * (k - 1), r * s))           # the block of pages, higher towards the back of the book
            for k in range(3):                                                         # single leaves that will not lie still
                g = m.bone(f'leaf{k}' + q, h, (.5 * s, 3 - .2 * k, 0), (0, 0, -(14 + 17 * k) * s)); m.box(g, (min(.5 * s, 4.4 * s), 2.9 - .2 * k, -5.8), (3.9, .22, 11.6), 'paper'); g2 = m.bone(f'leaf{k}b' + q, g, (4.4 * s, 3 - .2 * k, 0), (0, 0, 16 * s)); m.box(g2, (min(4.4 * s, 7.9 * s), 2.9 - .2 * k, -5.8), (3.5, .2, 11.6), 'paper')
        m.mid('root', (0, .6, 0), (2.4, 1, 13.2), 'leather'); [m.mid('root', (0, .5, z), (2.8, 1.2, .8), 'leather') for z in (-4, 0, 4)]
        f = m.bone('fang', 'root', (1.2, 2, 0), (10, 0, -8)); p = curve([(1.2, .8, 0), (1.4, 4, .3), (2.2, 7.6, .9), (3.8, 11, 1.8), (6, 13.6, 2.8)], 8); tube(m, f, p, [.4, 1.0, 1.6, 2.2, 2.7, 3.2, 3.6, 3.9, 4.2], 'ivory', up=(0, 0, 1)); shell(m, f, p[-1], [(2.1, -.4), (2.3, .6), (1.6, 1.4)], 'root', 7, .9, axis=p[-1] - p[-2])
        i = m.bone('ink', 'root', (1.2, .1, 0)); r = np.random.default_rng(6); shell(m, i, (1.2, 3.1, 0), [(.4, .5), (1.4, .1), (2.6, -.1)], 'ink', 7, .5)
        for k in range(13): a = TAU * k / 13 + r.uniform(-.2, .2); d = r.uniform(7, 12.5); w = r.uniform(2.6, 5); m.mid(i, (d * math.cos(a), .12 + .02 * k, d * math.sin(a) * .85), (w, .3 + .02 * (k % 4), w * r.uniform(.6, 1.2)), 'ink', (0, r.uniform(0, 90), 0))
        for k in range(8): z = r.uniform(-5.6, 5.6); s = 1 if k % 2 else -1; m.mid(i, (9 * s, .8, z), (.7, 1.9, r.uniform(.7, 1.6)), 'ink', (0, 0, 10 * s))
        m.mid(i, (0, .12, 0), (15, .26, 11), 'ink', (0, 30, 0)); m.mid(i, (1, .14, 0), (12, .24, 15), 'ink', (0, 10, 0))
    def anims(a):
        L = 1.2; flap = lambda k: {f'leaf{i}{b}{q}': dict(rot=wave(L, k * (1 - .2 * i) * (1.3 if b else 1), i * .27 + (.5 if q == '_l' else 0), (0, 0, 0), 6, 2)) for i in range(3) for b in ('', 'b') for q in ('_r', '_l')}
        off = {'scale': {0.: (.001,) * 3}}; a.loop('idle', L, flap(9), {'ink': off, 'fang': off})
        a.loop('awake', L / 2, {k: dict(rot=[(t / 2, v, *e) for t, v, *e in w['rot']]) for k, w in flap(26).items()} | {'fang': key((0, Z), (.15, (3, 0, 4)), (.3, Z), (.45, (-3, 0, -4)), (.6, Z)), 'ink': dict(scale=[(0, (1, 1, 1)), (.3, (1.25, 1, 1.25)), (.6, (1, 1, 1))])})
    pg = '7a6a4c a08e68 c4b288 dccca4 ece0c0 f8f0da'
    return one('prop_diary', (128, 128), dict(leather=Mat('050506 0d0c0f 17151a 242128 36313a 4e4852', lambda c: .3 * (fbm(c.P, 1.6, 2) - .5) - .14 * (cells(c.P, 2.4, 6)[1] < .08)), brass=Mat('2c1c08 553a12 86601f b48a38 dcb866 f6e2a4', shine(.3)), page=Mat(pg, lambda c: .14 * np.sin(c.P[:, 1] * 9) - .04 if c.f != 'up' else .1 * (fbm(c.P, 3, 2) - .5)), paper=Mat(pg, lines, extra=('030305 0a0a10 14141e 24243a', '3a2c24 5a4636 7a6450')), ivory=Mat('4a3a22 7a6440 a8916a cfbd94 ebe0c4 fdf8e8', lambda c: .2 * (noise(c.P, (.6, 4, .6), 3) - .5)), root=Mat('240c0c 481818 742c28 9c483e', lambda c: .3 * (fbm(c.P, 1.5, 3) - .5)), ink=ink), (3, 2, .5), build, anims)

def phoenix():
    """The bird of the creatures module with movements of its own: it comes down like a hawk, claws first, and then circles."""
    import shutil
    C = geo.MODULE.parent / 'creatures/assets/hogwarts_saga'; src = C / 'geckolib/models/entity/phoenix.geo.json'; t = A / 'textures/entity'; own = A / 'geckolib/models/entity/prop_phoenix.geo.json'
    if src.exists(): own.write_text(src.read_text('utf-8').replace('geometry.phoenix', 'geometry.prop_phoenix'), 'utf-8', newline='\n'); [shutil.copyfile(C / f'textures/entity/phoenix{g}.png', t / f'prop_phoenix{g}.png') for g in ('', '_glowmask') if (C / f'textures/entity/phoenix{g}.png').exists()]
    m = loaded('prop_phoenix', own, t / 'prop_phoenix.png'); a = Anim(); L = .7; away = {'scale': {0.: (0, 0, 0)}}; S = (('_r', -1), ('_l', 1)); no = {'rest_r': away, 'rest_l': away}; st = lambda v: dict(rot=[(0, v)])
    def beat(mid, amp, fold, L): return {**{'wing' + q: dict(rot=[(L * k / 12, (0, 0, s * (mid + amp * math.sin(TAU * k / 12)))) for k in range(13)]) for q, s in S}, **{'fore' + q: dict(rot=[(L * k / 12, (0, 0, s * fold * math.sin(TAU * k / 12 - 1.1))) for k in range(13)]) for q, s in S}}
    tail = lambda base, L: {f'tail{x}{k}': dict(rot=wave(L, 7, -.2 * (x == 'B') + k / 3, (base * (x == 'B'), 0, 0))) for x in 'AB' for k in range(3)}
    a.loop('idle', L, {**beat(8, 44, 30, L), **tail(0, L), 'body': dict(rot=[(0, (22, 0, 0)), (L, (22, 0, 0))], pos=wave(L, -1.4, 0, Z, 8, 1)), 'neck': st((34, 0, 0)), 'head': st((-44, 0, 0)), 'thigh_r': st((60, 0, 0)), 'thigh_l': st((60, 0, 0))}, no)
    a.loop('strike', .3, {**beat(-26, 26, 16, .3), **tail(26, .3), 'body': st((-52, 0, 0)), 'neck': st((58, 0, 0)), 'head': st((10, 0, 0)), 'thigh_r': dict(rot=[(0, (-46, 0, 10)), (.15, (-66, 0, 6)), (.3, (-46, 0, 10))]), 'thigh_l': dict(rot=[(0, (-66, 0, -6)), (.15, (-46, 0, -10)), (.3, (-66, 0, -6))]), 'tail0': st((38, 0, 0))}, no)
    a.loop('glide', 2, {**{'wing' + q: dict(rot=wave(2, 3, 0, (0, 0, 10 * s), 4, 2)) for q, s in S}, **{'fore' + q: st((0, 0, -8 * s)) for q, s in S}, **tail(0, 2), 'body': st((30, 0, 0)), 'neck': st((30, 0, 0)), 'head': st((-50, 0, 0)), 'thigh_r': st((60, 0, 0)), 'thigh_l': st((60, 0, 0))}, no)
    a.loop('sit', 3, {'tail0': st((-32, 0, 0)), **{f'tailB{k}': dict(rot=wave(3, 3, k / 3, (24, 0, 0))) for k in range(3)}, 'neck': dict(rot=wave(3, 7, 0, (-12, 0, 0))), 'head': dict(rot=wave(3, 7, .5, (-18, 0, 0))), **{f'crest{i}': st((-28, 0, 0)) for i in range(3)}}, {'wing_r': away, 'wing_l': away}); a.save('prop_phoenix'); return m, a.a

LINKS = 36
def chain():
    """The stake in the ground with its ring, and the links; the game lays them on their line (client/ChainRenderer.java)."""
    def build(m):
        s = 'root'; m.limb(s, (0, -6, 0), (.8, 9, .5), 5.2, 4.6, 'iron', 3); m.mid(s, (.9, 9.8, .5), (7.4, 2.4, 7.4), 'iron', (4, 20, -5)); m.mid(s, (.9, 11, .5), (5.6, 1, 5.6), 'iron', (4, 50, -5)); r = np.random.default_rng(2)
        for i in range(9): a = TAU * i / 9; d = r.uniform(5, 8); w = r.uniform(3, 6); m.mid(s, (d * math.cos(a), .4, d * math.sin(a)), (w, r.uniform(1.6, 3.4), w * .8), 'stone', (r.uniform(-20, 20), r.uniform(0, 90), r.uniform(-20, 20)))
        ring(m, m.bone('eye', s, (0, 7, 0)), (0, 6.4, 0), 4.6, (1.5, 1.6), 'iron', 8, axis=(.25, 1, 0))
        for i in range(LINKS):
            b = m.bone(f'link{i}', 'root', (0, 0, 0)); e = (1, 0, 0) if i % 2 else (0, 1, 0); f = (0, 1, 0) if i % 2 else (1, 0, 0); E, F = V(*e), V(*f); q = i % 3 if i % 2 else 3 + i % 3
            for k, x in enumerate((-1, 1)): put(m, b, E * x * 2.9, (2, 8.2, 2), 'iron', (E, V(0, 0, 1), F), share=('side', q, k))
            for k, z in enumerate((-1, 1)): put(m, b, V(0, 0, z * 5.6), (3.6, 2, 2), 'iron', (E, V(0, 0, 1), F), share=('end', q, k)); [put(m, b, V(0, 0, z * 4.75) + E * x * 2.2, (3, 1.9, 1.94), 'iron', frame(V(0, 0, z) - E * x * 1.1, f), share=('bow', q, k, x)) for x in (-1, 1)]
    def rusty(c): v = .34 * (fbm(c.P, 2.4, 6) - .5) + .12 * c.n[1]; return v, 1, (fbm(c.P + 40, 3, 11) > .6) * 1
    return one('prop_chain', (128, 128), dict(iron=Mat('121315 202226 32353a 484c52 656a71 8b9197', rusty, extra=('241209 40200f 623118 854a24 a8683a',)), stone=Mat('24221f 3a3732 55514a 726d64 908a80', lambda c: .3 * (fbm(c.P, 3, 6) - .5))), (4, 3, 1), build)

def club(): return one('prop_club', (256, 128), troll.MATS, (5, 3, .5), lambda m: troll.club(m, 'root', (0, 8, 17)), lambda a: (a.loop('idle', 2, {'root': dict(rot=[(0, Z), (2, Z)])}), a.loop('roll', .9, {'club': dict(rot=[(0, Z, 'linear'), (.9, (0, 0, -360), 'linear')])})))
def egg():
    """A smooth oval of thin rings, each turned a little against the last; engraved bands, a hinge at the back and a clasp in front."""
    def carved(c): a = np.arctan2(c.P[:, 0], c.P[:, 2]); y = c.P[:, 1] - 7.6; leaf = np.abs(np.sin(a * 4 + y * .9)) < .22; leaf2 = np.abs(np.sin(a * 4 - y * .9)) < .22; return .1 * (fbm(c.P, 2.5, 2) - .5) + .12 * (1 - np.abs(y) / 8) - .26 * (leaf | leaf2) * (np.abs(y) > 1.8) * (np.abs(y) < 6)
    def build(m):
        H = 15.2; r = lambda t: 5.5 * math.sin(math.pi * t ** .92) ** .72 * (1.06 - .16 * t); ts = [.02, .07, .15, .25, .36, .47, .58, .69, .79, .88, .95, .99]
        shell(m, 'root', (0, .15, 0), [(r(t), H * t) for t in ts], 'gold', 16, 1.2, dens=2, wide=1.02, faces='sud')
        for t in (.3, .52, .74): ring(m, 'root', (0, H * t + .15, 0), r(t) + .1, (.7, .55), 'band', 16)
        for a in (0, 90, 180, 270):                                                    # four ribs from pole to pole
            q = math.radians(a + 45); p = [V(math.sin(q) * (r(t) + .05), .15 + H * t, math.cos(q) * (r(t) + .05)) for t in np.linspace(.06, .97, 9)]; [bar(m, 'root', p[k], p[k + 1], (.6, .5), 'band', (math.sin(q), 0, math.cos(q)), over=.1) for k in range(8)]
        m.mid('root', (0, H + .5, 0), (1.8, .9, 1.8), 'band', (0, 45, 0)); m.mid('root', (0, H + 1.2, 0), (.9, 1, .9), 'band', (0, 20, 0)); ring(m, 'root', (0, H + 2, 0), .9, .4, 'band', 8, axis=(0, 0, 1)); disc(m, 'root', (0, .4, 0), 2.7, .8, 'band')
        y = H * .52 + .15; f = r(.52); m.mid('root', (0, y, -f - .35), (2.6, 3, .7), 'band'); m.mid('root', (0, y - .1, -f - .8), (1.2, 1.6, .6), 'gold', (0, 0, 45)); m.mid('root', (0, y, -f - 1.1), (.5, .5, .4), 'dark'); [m.mid('root', (x, y, f + .35), (1.2, 1.4, 1.2), 'band', (45, 0, 0)) for x in (-1.6, 0, 1.6)]
    return one('prop_egg', (128, 128), dict(gold=Mat('3a1d06 63390b 93600f c08a20 e2b440 f8dc7a fff6c4', carved), band=Mat('2a1404 542e08 86540e b8801e e4b848 ffe698', shine(.3)), dark=Mat('120804 2a1408', None)), (2, 2, .5), build)
def roast():
    """A ham on the bone: rounded, with a scored crust and a slice already taken from it."""
    def crust(c): g = np.minimum(np.abs(np.sin(c.P[:, 0] * .85 + c.P[:, 2] * .85)), np.abs(np.sin(c.P[:, 0] * .85 - c.P[:, 2] * .85))) < .16; return .34 * (fbm(c.P, 2.6, 2) - .5) - .24 * (g & (c.P[:, 1] > 4)) + .14 * c.n[1] + .16 * (noise(c.P, 1, 4) > .84)
    def cutface(c): r = np.where(c.P[:, 0] < -9.2, np.hypot(c.P[:, 0] + 11.4, c.P[:, 2] - .6), np.hypot(c.P[:, 1] - 4.8, c.P[:, 2])); return .16 * np.sin(r * 2.2 + 2 * noise(c.P, 2, 4)) + .1, 1, np.where(r > 3.1, 1, np.where(r < 1.2, 2, 0))
    def build(m):
        xs = [-7.4, -6.6, -4.8, -2.4, .2, 2.8, 5, 6.8, 8.2]; ws = [7.6, 8.8, 9.8, 10.2, 9.8, 8.6, 6.8, 4.8, 3.2]; b = m.bone('ham', 'root', (0, 4, 0), (4, 0, 5)); tube(m, b, [(x, 4.8 - .06 * (x + 7) + .25 * math.sin(x), .2 * math.sin(x * .7)) for x in xs], ws, 'crust', up=(0, 0, 1), over=.04)
        disc(m, b, (-7.9, 4.85, 0), 3.95, 1, 'cut', (1, 0, 0))
        put(m, b, (-8.3, 4.8, 0), (2.2, 1.2, 2.2), 'bone', frame((1, 0, 0), (0, 0, 1), 45)); s = m.bone('slice', 'root', (-11, 1, 1), (0, 20, 8)); disc(m, s, (-11.4, .9, .6), 3.6, .9, 'cut', (-.3, 1, .1))
        tube(m, b, [(7.6, 4.2, 0), (10, 4.4, 0), (12.6, 4.8, 0)], [2.2, 1.6, 1.9], 'bone', over=.1); [m.mid(b, (13.4, 4.9 + d, .9 * d), (2.2, 2.1, 2.1), 'bone', (20 * d, 10, 12 * d)) for d in (-.8, .8)]
        r = np.random.default_rng(3)
        for i in range(12): x = r.uniform(-6, 4); a = r.uniform(-1.2, 1.2); q = np.interp(x, xs, ws) / 2; m.mid(b, (x, 4.8 + math.cos(a) * q, math.sin(a) * q), (r.uniform(1.6, 3), .7, r.uniform(1.4, 2.6)), 'glaze', (math.degrees(a), r.uniform(-30, 30), 0))                    # crackling
        for i in range(5): x = -5 + 2.4 * i; m.mid(b, (x, 9.4 - .3 * abs(i - 1.6), .8 * (-1) ** i), (.5, 1.2, .5), 'clove', (12, 0, 10))
    return one('prop_roast', (128, 64), dict(crust=Mat('240b05 45170a 6c2a10 964719 bf6c2a e09a4a f6c67c', crust), glaze=Mat('5a1e08 8e3a10 c0641e e8963a ffc870 fff0b8', lambda c: .3 * (noise(c.P, .9, 3) - .5)), clove=Mat('140a06 2a160c 44260f', None), bone=troll.MATS['bone'], cut=Mat('6a2a26 8e4038 b05e50 cc8068 e2a486', cutface, extra=('b08a5a d8b888 f2deb8', '8a7a5a c4b48a ece0c0'))), (2, 1, .3), build)
def chandelier():
    """A wheel of oak on four chains that meet in a ring; twelve candles, long since run down over the iron."""
    def build(m):
        b = 'root'; r = np.random.default_rng(7)
        for i in range(16):
            a = TAU * i / 16; m.mid(b, (30 * math.cos(a), 4, 30 * math.sin(a)), (4.4, 4.6, 12.4), 'wood', (0, -i * 22.5, r.uniform(-2, 2))); m.mid(b, (30 * math.cos(a), 4, 30 * math.sin(a)), (5.4, 1.2, 12.6), 'iron', (0, -i * 22.5, 0))
            if i % 2: m.mid(b, (30 * math.cos(a), 4, 30 * math.sin(a)), (5.6, 5.6, 2), 'iron', (0, -i * 22.5, 0)); [m.mid(b, (32.9 * math.cos(a), 4 + d, 32.9 * math.sin(a)), (1, 1.2, 1.2), 'iron', (45, -i * 22.5, 0)) for d in (-1.4, 1.4)]
        for i in range(4): m.mid(b, (0, 4, 0), (58, 2.6, 2.8), 'iron' if i % 2 else 'wood', (0, i * 45, 0))
        for i in range(12):
            a = TAU * i / 12 + .13; x, z = 30 * math.cos(a), 30 * math.sin(a); h = r.uniform(3, 7); shell(m, b, (x, 6.4, z), [(1.6, 0), (3, .9)], 'iron', 6, .5); m.mid(b, (x, 7 + h / 2, z), (2.5, h, 2.5), 'wax', (0, r.uniform(0, 45), r.uniform(-3, 3))); m.mid(b, (x, 7 + h / 2 - .3, z), (2.4, h - .4, 2.4), 'wax', (0, 45, 0))
            for k in range(4): q = r.uniform(0, TAU); l = r.uniform(1.4, 4.4); m.mid(b, (x + 1.45 * math.cos(q), 7 + h - l / 2 - r.uniform(0, 1), z + 1.45 * math.sin(q)), (.8, l, .8), 'wax', (0, r.uniform(0, 90), 0))
            l = r.uniform(2, 5); m.mid(b, (x + 2.8 * math.cos(a), 6.6 - l / 2, z + 2.8 * math.sin(a)), (.9, l, .9), 'wax', (0, 30, 0))                # what has run over the edge
            f = m.bone(f'flame{i}', b, (x, 7.2 + h, z)); m.mid(f, (x, 7.4 + h, z), (.4, 1, .4), 'wick'); m.mid(f, (x, 8.8 + h, z), (1.4, 1.9, 1.4), 'flame', (0, 45, 0)); m.mid(f, (x, 10 + h, z), (.9, 1.5, .9), 'flame', (0, 20, 0)); m.mid(f, (x, 11 + h, z), (.4, 1.1, .4), 'flame', (0, 45, 0))
        shell(m, b, (0, 0, 0), [(2, -1.5), (5, 1), (5.4, 5), (3, 8)], 'iron', 8, 1.2); m.mid(b, (0, -2.6, 0), (2.4, 2.6, 2.4), 'iron', (45, 0, 35)); ring(m, b, (0, 43, 0), 3.4, 1.5, 'iron', 8, axis=(1, 0, 0))
        for i in range(4):                                                             # links that really hold each other
            a = TAU * i / 4 + TAU / 8; p, q = V(28.6 * math.cos(a), 6, 28.6 * math.sin(a)), V(1.6 * math.cos(a), 40.4, 1.6 * math.sin(a)); d = unit(q - p); n = 11; L = np.linalg.norm(q - p) / n; X, Y, W = frame(d, (0, 1, 0))
            for k in range(n):
                c = p + d * L * (k + .5); E, F = (X, W) if k % 2 else (W, X)
                for s in (-1, 1): put(m, b, c + E * s * 1.25, (.8, L + .2, .8), 'iron', (E, Y, F), share=('cs', k % 4, s)); put(m, b, c + Y * s * (L / 2 + .35), (3.2, .8, .8), 'iron', (E, Y, F), share=('ce', k % 4, s))
    def anims(a): a.loop('idle', .6, {f'flame{i}': dict(scale=[(.6 * k / 4, (1 + .12 * math.sin(i * 2 + k * 2.4) * (0 < k < 4), 1 + .3 * math.sin(i * 3 + k * 1.9) * (0 < k < 4), 1)) for k in range(5)]) for i in range(12)})
    return one('prop_chandelier', (256, 256), dict(wood=troll.MATS['wood'], iron=IRON, wax=Mat('6e5e42 988762 bfae86 dccfa8 f0e8cc fffbea', lambda c: .14 * (1 - c.v) + .16 * (noise(c.P, (1, 4, 1), 3) - .5)), wick=Mat('080605 1a1410', None), flame=Mat('f07a1e ffb84a ffe9a0 ffffff', lambda c: .4 * c.v - .1, glow=1, ao=0)), (6, 5, 1), build, anims)
def barrel():
    def build(m):
        for i in range(12):                                                            # staves, bent in three pieces
            a = 30 * i; w = 3.7; st = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
            for (r0, y0), (r1, y1) in (((5.6, .6), (6.9, 5.2)), ((6.9, 5.2), (6.9, 10.8)), ((6.9, 10.8), (5.6, 15.4))): bar(m, 'root', st * (r0 - .6) + (0, y0, 0), st * (r1 - .6) + (0, y1, 0), (w * (.96 if (r0 + r1) < 13 else 1.02), 1.3 + .1 * (i % 2)), 'wood', st, over=.1, share=None)
        for y, r in ((2.6, 6.3), (5.4, 7.05), (10.6, 7.05), (13.4, 6.3)): ring(m, 'root', (0, y, 0), r - .1, (.7, 1.3), 'iron', 12); [m.mid('root', (r * math.sin(q), y, r * math.cos(q)), (.8, .8, .8), 'iron', (45, math.degrees(q), 0)) for q in (.4, 3.5)]
        for y in (1.4, 14.2): [m.mid('root', (0, y - .01 * j, 0), (4, .9, 9.6), 'cut', (0, 45 * j, 0)) for j in range(4)]
        m.mid('root', (0, 8.4, -7), (1.6, 1.6, 1.2), 'cut', (0, 0, 45))
    return one('prop_barrel', (128, 128), dict(wood=troll.MATS['wood'], iron=IRON, cut=troll.MATS['cut']), (2, 2, .5), build)
ALL = dict(prop_club=club, prop_chandelier=chandelier, prop_barrel=barrel, prop_egg=egg, prop_roast=roast, prop_cup=cup, prop_diary=diary, prop_phoenix=phoenix, prop_chain=chain)
def small(names=None): return {n: ALL[n]() for n in names or ALL}
if __name__ == '__main__':
    s = small(sys.argv[2:]); k = dict(size=(460, 460)); shots = []
    for n, (m, a) in s.items():
        if n == 'prop_chain': shots += [(n, view(m, {'bones': {f'link{i}': {'position': {0: (0, 9 + .3 * i, 11 * i)}} for i in range(LINKS)}}, yaw=60, pitch=15, at=(0, .8, -2), dist=6, **k))]; continue
        for q in a: shots += [(f'{n} {q}', view(m, a[q], .1, yaw=y, pitch=p, **k)) for y, p in (((30, 24), (150, 12)) if len(a) == 1 else ((35, 26),))]
    sheet(sys.argv[1] + '/things.png', shots, 5)
