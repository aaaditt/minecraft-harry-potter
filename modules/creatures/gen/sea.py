"""What lives in the Black Lake: merpeople, grindylows and the giant squid."""
from kit import *
import figure, folk
from figure import cloth, solid, strand
from ghosts import bare, stream
Z = lambda *k: rot({t: v for t, v in k})

# ---------- merperson: a wild face, an eel's tail
def merperson():
    def scale(c):                                       # regular rows round the tail, every second one half a scale further
        a = np.arctan2(c.P[:, 0], -c.P[:, 2] + .9) / TAU * 20; y = c.P[:, 1] / 1.7; row = np.floor(y); u = (a + .5 * (row % 2)) % 1 - .5; v = y % 1; edge = v - .75 * (np.abs(u) * 2) ** 2; back = np.clip((c.P[:, 2] - .5) / 3.6, -.6, 1); return .16 * np.where(edge < .16, -1.1, .5 * edge + .25) - .17 * back + .1 * np.clip((c.P[:, 1] - 8) / 14, -.5, 1)
    def flesh_(c): return .16 * (fbm(c.P, 4, 3) - .5) - .1 * np.clip(c.P[:, 2] / 3, 0, 1) - .06 * (np.sin(c.P[:, 1] * 2.2) > .86)
    web = lambda c: .12 * np.sin((c.x + c.y) * 1.3) + .1 * (.5 - c.v)
    f = dict(scale=Mat('16302c 22483e 327058 4c9474 74b894 a8d8b0', scale), belly=Mat('4c7460 769c80 a4c4a0 ccdcba', lambda c: .12 * np.where((c.y.astype(int) % 2) == 0, -.8, .4)), fin=Mat('2a4438 46705a 6e9c78 a4c890', web), ray=Mat('5a4a28 8e7a44 c4b070', plain()), skinb=Mat('24423a 3a6252 547f69 749c82 9abb9c bcd2b2', flesh_), gill=solid('16241f'), gold=solid('b89a50', .05, k=.2), stone=Mat('4c5a58 7a8a86 aab8b2 dce6e0', lambda c: .3 * (.5 - c.u)), shell=solid('e6d2b8', .1), kelp=cloth('3a5a2a'), hair=strand('1e4a3c', '2e6a50', k=.34, step=1.2), brow=solid('24423a'), white=Mat('c0b440 ece070', plain(.2), glow=.35, ao=0))
    m = folk.start('merperson', '6f967c', '1e4a3c', 38, (6.4, 7.6, 6.4), 1., (256, 128), '8a7a20', f, lip='3a5a4c'); m.mats['skin'] = m.mats['skinb']; y = m.rig(38, hip=20, head=(6.4, 7.6, 6.4), W=9.4, D=4.8, waist=6.6, hips=6.6, neck=1.6, armw=2.8, top='skin', low='scale', sleeve='skin', legs='scale', hand='skin'); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l', 'skirt') if 'skirt' in m.bones else bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l')
    H, c, sh, D, w, d = 'head', y['c'], y['sh'], y['D'], y['w'], y['d']; hd = d / 2; m.face('snub', eye=1.16, lid=.26, brow=(1.5, -16, .2), jaw=.7, mouth=(.5, -14), cheek=1.4, chin=.4, ears=0)
    m.mid(H, (0, c + 5, -hd - .3), (5.8, 1.1, 1.3), 'skin', (12, 0, 0)); [m.mid(H, (2.35 * s, c + 2.7, -hd - .1), (1.9, .9, 1.2), 'skin', (0, 0, -24 * s)) for _, s in S]; [m.mid('jaw', (x, c + 1.55, -hd + .05), (.4, .9, .4), 'tooth', (0, 0, 8 * x)) for x in (-1.3, -.5, .4, 1.2)]
    for _, s in S:
        for i in range(3): m.mid(H, ((w / 2 - .1) * s, c + 1 + .3 * i, .2 + 1.05 * i), (.5, 2.1, .45), 'gill', (-18, 0, 0)); m.mid(H, ((w / 2 + .12) * s, c + 1 + .3 * i, .62 + 1.05 * i), (.5, 2.2, .4), 'skin', (-18, 0, 0))
        fan(m, m.bone('headfin' + ('_l' if s > 0 else '_r'), H, ((w / 2) * s, c + 4.4, .4)), (w / 2 * s, c + 4.4, .4), [(180 - a if s < 0 else a, l) for a, l in ((56, 4.6), (28, 5.4), (2, 5), (-24, 3.6))], 'ray', 'fin', 'z', .6, .5)
    for i in range(6): fan(m, H, (0, c + 6.6 - .1 * i, -1.6 + 1.1 * i), [(74 - 9 * i, 3.4 - .1 * i)], 'ray', None, 'x', .8, n=2)
    m.mid(H, (0, c + 7.7, .6), (.6, 2, 6), 'fin', (4, 0, 0)); m.cap(.7, .6, .7, .16, part=0.); m.mane((5, 5, 4.6, 3.6), n=11, arc=236, w=2.1, lean=7, uneven=.3, gain=1., thick=1.3, bend=-3, grow=-.14)
    [m.lock(m.bone(f'weed{i}', H, (2.9 * s, c + 5, -2)), (2.9 * s, c + 5.4, -2), (4.2 * s, c - 4.4, -3 + 1.4 * i), 1.5, .7, n=3) for i, s in ((0, -1), (1, 1))]; [m.hang(f'weed{i}', 2, 0, .8) for i in (0, 1)]
    for i in range(9): a = -60 + 15 * i; r = math.radians(a); m.mid('chest', (-3.4 * math.sin(r), sh - .5 - 1.5 * math.cos(r), -1 - 2.2 * math.cos(r)), (.9, 1.9 if i % 2 else 1.3, .7), 'tooth' if i % 2 else 'shell', (6, a, 7 * (i - 4)))
    [m.mid('chest', (1.9 * s, sh - 3.2, -D / 2 - .2), (3.7, 2.8, .9), 'skin', (6, 0, -5 * s)) for _, s in S]; [m.mid('chest', (1.2 * s, sh - 6 - 1.8 * i, -D / 2 - .05), (2.1, 1.5, .6), 'skin') for _, s in S for i in range(2)]; m.mid('chest', (0, y['wy'] + .5, 0), (7.6, 1.3, D + .9), 'kelp', (0, 0, 5)); [m.mid('chest', (x, y['wy'] - .8, -D / 2 - .5), (1, 2.6 + (i % 2), .5), 'kelp', (-6, 0, 6 * x)) for i, x in enumerate((-2.4, -1, .6, 2.2))]
    for i in range(5): fan(m, 'chest', (0, sh - 1.4 - 1.7 * i, D / 2 - .2), [(28 - 8 * i, 3.6 - .2 * abs(i - 2))], 'ray', None, 'x', .7)
    m.mid('chest', (0, sh - 4.6, D / 2 + .9), (.5, 8, 2.2), 'fin', (-3, 0, 0))
    for q, s in S:
        X = y['X'] * s; yy = y['p'] - y['A'] * .5; f_ = 'fore' + q; m.mid(f_, (X, yy - 1.4, 0), (3.1, 1.2, 3.1), 'gold'); m.mid(f_, (X, yy - 2.8, 0), (2.9, .5, 2.9), 'kelp')
        for i, (a, l) in enumerate(((66, 2.2), (40, 3.4), (14, 3.6), (-12, 2.8))): r = math.radians(a); m.limb(f_, (X + .9 * s, yy - 3 - .7 * i, .8), (X + 1.2 * s, yy - 3 - .7 * i + l * math.sin(r), .8 + l * math.cos(r)), .6, .35, 'ray', 1); i and m.mid(f_, (X + 1.05 * s, yy - 2.4 - .7 * i + l * .42 * math.sin(r + .2), .8 + l * .5 * math.cos(r + .2)), (.4, 1.8, l * .8), 'fin', (-a - 10, 0, 0))
    p, at, T = 'body', np.array((0, 20.4, .1)), []; n = 10; W = [6.9, 6.8, 6.4, 5.8, 5.1, 4.4, 3.7, 3., 2.4, 1.9, 1.5]
    for i in range(n):
        e = at + np.array((0, -2.35 + .06 * i, .16 * i)); p = m.bone(f'tail{i}', p, tuple(at)); loft(m, p, [(*at, W[i], W[i] * .86), (*e, W[i + 1], W[i + 1] * .86)], 'scale', over=.9, round_=.72); m.mid(p, (at + e) / 2 + np.array((0, 0, -W[i] * .4)), (W[i] * .5, 2.5, .6), 'belly')
        l = 2.6 - .1 * abs(i - 3); bk = (at + e) / 2 + np.array((0, 0, W[i] * .38)); m.limb(p, bk, bk + np.array((0, -1.5, l)), .7, .4, 'ray', 1); m.mid(p, bk + np.array((0, -.6, l * .45)), (.5, 2.7, l * .8), 'fin', (-24, 0, 0)); T.append(p); at = e
    tip = m.bone('fluke', p, tuple(at))
    for s in (-1, 1):
        for a, l in ((12, 4.6), (27, 7), (41, 8.6), (55, 7.4)): r = math.radians(a) * s; m.limb(tip, at, at + np.array((math.sin(r) * l, -math.cos(r) * l, .15 * l)), .95, .45, 'ray', 2)
        for a, l, w_ in ((19, 5.6, 1.7), (34, 7.6, 2), (48, 7, 1.9)): m.box(tip, (at[0] - w_ / 2, at[1] - l, at[2] - .2), (w_, l * .86, .5), 'fin', (-8, 0, a * s), tuple(at))
    q = m.palm('_r'); sp = m.bone('spear', 'hold_r', q); m.mid(sp, q + np.array((0, 0, -2)), (1, 1, 34), 'wood'); [m.mid(sp, q + np.array((0, 0, z)), (1.5, 1.5, 1.1), 'gold') for z in (-19, -6, 14)]; m.mid(sp, q + np.array((0, 0, -20)), (5, 1, 1.4), 'stone')
    for x, l in ((-2.2, 6.4), (0, 9), (2.2, 6.4)): m.mid(sp, q + np.array((x, 0, -20 - l / 2)), (1.1, .8, l), 'stone'); m.mid(sp, q + np.array((x, 0, -20 - l - .3)), (.7, .6, 1.4), 'stone'); [m.mid(sp, q + np.array((x + .6 * s, 0, -20 - l + 1.4)), (.5, .5, 1.6), 'stone', (0, 30 * s, 0)) for s in (-1, 1)]
    folk.settle(m, dict(fing_r=62, fing_l=14))
    tw = lambda L, a, x=0., n=8: {f'tail{i}': rot(wave(n, L, lambda p, i=i: (a * math.sin(p - i * .55) * (.35 + .1 * i) + x, a * .3 * math.cos(p - i * .55), 0))) for i in range(10)} | {'fluke': rot(wave(n, L, lambda p: (a * 1.6 * math.sin(p - 6), 0, 0)))}
    hold = {'arm_r': (-20, 0, 10), 'fore_r': (-30, 0, 0), 'spear': (-36, 0, 0), 'arm_l': (4, 0, -12), 'fore_l': (-20, 0, 0)}; hf = lambda L, a, mid=0.: {'headfin' + q: rot(swing(0, a * s, 0, L=L, mid=(0, mid * s, 0))) for q, s in S}
    A = {'idle': anim(3, {**stream(m, 3, 8, 5), **tw(3, 8), **hf(3, 9), 'body': {'position': wave(8, 3, lambda p: (0, 1.2 * math.sin(p), 0))}, 'arm_l': rot(swing(8, 0, 6, L=3)), 'head': rot(swing(0, 9, 0, L=3))}, base=hold),
         'swim': anim(1.1, {**stream(m, 1.1, 9, 30), **tw(1.1, 15), **hf(1.1, 5, 24), 'body': {'rotation': swing(5, 0, 0, L=1.1, mid=(72, 0, 0)), 'position': {0.: (0, -4, 0)}}, 'head': rot(still((-58, 0, 0))['rotation']), 'arm_l': rot(swing(10, 0, 0, L=1.1, mid=(30, 0, -10)))}, base={'arm_r': (-66, 0, 8), 'fore_r': (-10, 0, 0), 'spear': (0, 0, 0)}),
         'point': anim(2.2, {**stream(m, 2.2, 6, 5), **tw(2.2, 7), 'arm_l': Z((0, (4, 0, -12)), (.5, (-84, 6, -8, 'easeOutCubic')), (1.6, (-86, 6, -8)), (2.2, (4, 0, -12))), 'fore_l': Z((0, (-20, 0, 0)), (.5, (-4, 0, 0)), (1.6, (-4, 0, 0)), (2.2, (-20, 0, 0))), 'jaw': Z((0, (0, 0, 0)), (.5, (14, 0, 0)), (.8, (4, 0, 0)), (1.1, (16, 0, 0)), (1.6, (0, 0, 0)), (2.2, (0, 0, 0))), 'head': Z((0, (0, 0, 0)), (.5, (14, 0, 0)), (1.6, (14, 0, 0)), (2.2, (0, 0, 0)))}, loop=False, base={k: v for k, v in hold.items() if k[-2:] != '_l'}),
         'stab': anim(.9, {**stream(m, .9, 8, 6), 'arm_r': Z((0, (-20, 0, 10)), (.35, (30, 0, 14, 'easeOutCubic')), (.48, (-84, 0, 0, 'easeInExpo')), (.9, (-20, 0, 10))), 'fore_r': Z((0, (-30, 0, 0)), (.35, (-96, 0, 0)), (.48, (-6, 0, 0)), (.9, (-30, 0, 0))), 'spear': Z((0, (-36, 0, 0)), (.35, (66, 0, 0)), (.48, (90, 0, 0)), (.9, (-36, 0, 0))), 'jaw': Z((0, (0, 0, 0)), (.35, (10, 0, 0)), (.48, (24, 0, 0)), (.9, (0, 0, 0))), 'chest': Z((0, (0, 0, 0)), (.35, (0, -22, 0)), (.48, (12, 18, 0)), (.9, (0, 0, 0)))}, loop=False), 'blink': blink(m)}
    return m, A, (4, 4, 1.4)

# ---------- grindylow: a wedge of a head, needle teeth, fingers that hold on
def grindylow():
    sk = lambda c: .16 * (fbm(c.P, 2.4, 3) - .5) - .16 * np.clip(c.P[:, 2] / 2.4, -.4, 1) - .1 * (cells(c.P, 1.8, 4)[0] < .3)
    M = {'skin': Mat('162a22 24463a 3a6a4a 5c905c 88b46c b4cc88', sk), 'belly': Mat('6f8a58 95a970 b8c88a d8e2b0', skin(.1)), 'horn': Mat('3e3c2a 6c6a4c 9e9a74 ccc8a0', lambda c: .2 * (.5 - c.v)), 'socket': Mat('0c1612 16281f', plain()), 'eye': glowing('9ab030 d8ec58 f4ffb0', .6), 'pupil': Mat('0a0e08 141a10', plain(), ao=0), 'maw': Mat('2a1014 46181e', plain(), ao=0), 'tooth': Mat('b0b48c e4e8c8 f8fae8', plain()), 'fin': Mat('24463a 3f7a5c 74a878 b0d098', lambda c: .2 * (.5 - c.v)), 'ray': Mat('5a6a34 8a9a50 bcc87c', plain()), 'cup': Mat('8aa878 b8cc9c dce8c4', plain())}
    m = Sculpt('grindylow', (128, 128), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 8, 0)); loft(m, b, [(0, 5.6, 0, 2.6, 2.4), (0, 7, 0, 3.8, 3), (0, 8.8, -.1, 4.2, 3), (0, 10, -.1, 3.4, 2.4), (0, 10.9, -.1, 1.7, 1.6)], 'skin', over=.4); m.mid(b, (0, 7.9, -1.4), (2.4, 3.6, .7), 'belly'); [m.mid(b, (1.2 * s, 9 - .9 * i, -1.55), (1.3, .3, .4), 'skin', (0, 0, 16 * s)) for _, s in S for i in range(3)]; fan(m, b, (0, 9.6, 1), [(58, 1.9), (30, 2.4), (2, 2.6), (-26, 2.2), (-50, 1.6)], 'ray', 'fin', 'x', .5, .4)
    h = m.bone('head', b, (0, 10.6, 0)); loft(m, h, [(0, 13.4, 2.4, 3.4, 2.6), (0, 13.6, 1, 5.6, 4), (0, 13.4, -.8, 5.8, 4.2), (0, 12.6, -2, 3.2, 2.8), (0, 12.1, -3.6, 1.9, 1.7)], 'skin', over=.4); m.mid(h, (0, 15, -1), (3.8, 1, 3.4), 'skin', (-14, 0, 0)); [m.mid(h, (.45 * s, 12.5, -3.4), (.4, .4, .3), 'socket') for _, s in S]
    j = m.bone('jaw', h, (0, 11.6, -.6), (12, 0, 0)); m.mid(j, (0, 11, -1.8), (2.6, .9, 3), 'skin'); m.mid(j, (0, 11.45, -1.8), (2.1, .3, 2.6), 'maw'); m.mid(j, (0, 10.8, -.2), (3.4, 1.2, 1.6), 'skin')
    for i, x in enumerate((-1.15, -.75, -.3, .1, .5, .95, 1.25)): l = (.9, 1.5, .8, 1.3, 1.7, .7, 1.2)[i]; m.mid(h, (x, 11.5 - l / 2 + .3, -3.3 + .4 * abs(x)), (.26, l, .26), 'tooth', (0, 0, 9 * x)); i % 2 and m.mid(j, (x * .9, 11.5 + l * .4, -3 + .3 * abs(x)), (.24, l * .9, .24), 'tooth', (0, 0, -9 * x))
    lids(m, h, 1.85, 13.7, -2.05, (1.7, 1.6, .5), 'skin', rest=.24, tilt=-14)
    for q, s in S:
        m.mid(h, (1.85 * s, 13.6, -1.9), (2.2, 2.1, .5), 'socket'); m.mid(h, (1.85 * s, 13.6, -2.1), (1.6, 1.6, .5), 'eye'); m.mid(h, (1.75 * s, 13.6, -2.3), (.4, 1.3, .3), 'pupil'); m.mid(h, (1.8 * s, 14.9, -2.1), (2.5, .7, 1.1), 'skin', (6, 0, 14 * s)); m.mid(h, (1.5 * s, 12.2, -2.4), (1.5, .6, 1), 'skin', (0, 0, 16 * s))
        m.limb(h, (1.7 * s, 14.8, -.4), (2.5 * s, 16.6, .2), (1.2, 1.2), (.85, .85), 'horn', 2); m.limb(h, (2.5 * s, 16.4, .2), (2.3 * s, 18, 1.4), (.8, .8), (.35, .35), 'horn', 2)
        fan(m, m.bone('ear' + q, h, (2.6 * s, 13.2, .6)), (2.6 * s, 13.2, .6), [(180 - a if s < 0 else a, l) for a, l in ((58, 2.6), (34, 3.8), (10, 4), (-14, 3), (-36, 2))], 'ray', 'fin', 'z', .42, .35)
        a = m.bone('arm' + q, b, (1.8 * s, 9.8, 0)); m.limb(a, (1.7 * s, 9.8, 0), (4 * s, 6.6, .2), 1.15, .85, 'skin', 2); m.mid(a, (4 * s, 6.6, .3), (1.1, 1.1, 1.1), 'skin', (0, 0, 45)); f = m.bone('fore' + q, a, (4 * s, 6.6, .2)); m.limb(f, (4 * s, 6.6, .2), (4.7 * s, 2.8, -1.4), .85, .75, 'skin', 2); m.mid(f, (4.75 * s, 2.5, -1.5), (1.5, 1, 1), 'skin')
        for d, l in ((-.75, 2.3), (-.15, 2.9), (.45, 2.7), (.95, 1.7)): k = (4.7 * s + d * s * 1.4, 2.4 - l * .55, -2 - .2 * l); m.limb(f, (4.7 * s + d * .8 * s, 2.4, -1.6), k, .4, .34, 'skin', 1); m.mid(f, k, (.5, .5, .5), 'skin', (0, 0, 45)); fg = m.bone(f'fing{int(d * 100 + 75)}{q}', f, k); m.limb(fg, k, (k[0] - .1 * s, k[1] - l * .6, k[2] + .1), .34, .28, 'skin', 1); m.limb(fg, (k[0] - .1 * s, k[1] - l * .6, k[2] + .1), (k[0] - .3 * s, k[1] - l * .95, k[2] + .4), .26, .12, 'horn', 1)
    T = []; FG = [n for n in m.order if n.startswith('fing')]
    for k in range(6):
        an = TAU * (k + .5) / 6; p = b; at = np.array((1.1 * math.cos(an), 6.2, 1 * math.sin(an)))
        for i in range(4): e = at + np.array((.4 * math.cos(an) + .15 * math.sin(3 * k + i), -1.6, .4 * math.sin(an))); nm = f'leg{k}_{i}'; p = m.bone(nm, p, tuple(at)); m.limb(p, at, e, 1.4 - .3 * i, 1.1 - .3 * i, 'skin', 1, over=.4); i < 3 and m.mid(p, (at + e) / 2 - np.array((math.cos(an), 0, math.sin(an))) * (.62 - .14 * i), (.5, .5, .5), 'cup', (0, 45, 0)); T.append((k, i, an)); at = e
    sw = lambda L, a, out=6: {f'leg{k}_{i}': rot(wave(8, L, lambda p, k=k, i=i, an=an: ((a * math.sin(p - i * .9 + k) - out) * math.sin(an) * -1, 0, (a * math.sin(p - i * .9 + k) + out) * math.cos(an)))) for k, i, an in T}
    fg = lambda L, a, mid: {n: rot(swing(a, 0, 0, i, L=L, mid=(mid, 0, 0))) for i, n in enumerate(FG)}; er = lambda L, a, c=1: {'ear' + q: rot(swing(0, a * s, 0, L=L, cycles=c)) for q, s in S}
    A = {'idle': anim(3, {**sw(3, 9), **fg(3, 12, -6), **er(3, 10, 2), 'jaw': rot(swing(4, 0, 0, L=3)), 'body': {'position': wave(8, 3, lambda p: (0, .7 * math.sin(p), 0))}, 'arm_r': rot(swing(9, 0, 7, L=3)), 'arm_l': rot(swing(-9, 0, -7, L=3)), 'head': rot(swing(0, 12, 4, L=3))}),
         'swim': anim(.9, {**sw(.9, 16, 2), **fg(.9, 8, 10), **er(.9, 6), 'body': {'rotation': {0.: (66, 0, 0)}, 'position': wave(8, .9, lambda p: (0, .5 * math.sin(p), 0))}, 'head': rot(still((-52, 0, 0))['rotation']), 'arm_r': rot(swing(30, 0, 0, L=.9, mid=(-60, 0, -10))), 'arm_l': rot(swing(-30, 0, 0, L=.9, mid=(-60, 0, 10)))}),
         'grab': anim(1, {**sw(1, 14), **fg(1, 9, 46), **er(1, 12, 2), 'jaw': rot(swing(9, 0, 0, L=1, cycles=2, mid=(16, 0, 0))), 'arm_r': rot(swing(10, 0, 0, L=1, mid=(-120, 24, 0))), 'arm_l': rot(swing(-10, 0, 0, L=1, mid=(-120, -24, 0))), 'fore_r': rot(still((-20, 0, 20))['rotation']), 'fore_l': rot(still((-20, 0, -20))['rotation']), 'head': rot(swing(8, 0, 0, L=1, cycles=2, mid=(-24, 0, 0)))}),
         'limp': anim(2, {**sw(2, 3, -4), **shut(m), 'jaw': rot(still((14, 0, 0))['rotation']), 'body': {'rotation': swing(0, 0, 4, L=2, mid=(30, 0, 14))}, 'arm_r': rot(still((30, 0, -40))['rotation']), 'arm_l': rot(still((30, 0, 40))['rotation'])}), 'blink': blink(m)}
    return m, A, (2, 1.6, .5)

# ---------- the giant squid
def giant_squid():
    def hide(c):                                        # dark above, pale below, large blotches with a lighter rim
        d, e, k = cells(c.P * (1, 1, .7), 13, 3); t = np.clip((c.P[:, 1] - 24) / 15, -1, 1); spot = (d < .36) & (k > .4) & (t > -.7); halo = (d >= .36) & (d < .46) & (k > .4) & (t > -.7); return -.26 * t - .06 + .1 * (fbm(c.P, 7, 1) - .5) - .17 * spot + .1 * halo
    M = {'skin': Mat('1e0c1a 341426 4e1f32 6c2f40 8c4650 b0705f d49c84 f0ceb4', hide), 'arm': Mat('1e0c1a 341426 4e1f32 6c2f40 8c4650 aa6660 cc9080', lambda c: .12 * (fbm(c.P, 7, 1) - .5) - .12 * (cells(c.P, 8, 3)[0] < .34) + .05 * np.sin(c.P[:, 2] * 1.1)), 'pale': Mat('a87468 cc9c8a e8c4ae f8e4d2', skin(.12, 5)), 'cup': Mat('8a5a54 c49c90 ecd2c2 fff0e4', lambda c: .35 * (np.maximum(np.abs(c.u - .5), np.abs(c.v - .5)) * 2 - .5)), 'white': glowing('a89040 d8bc58 f4e08a', .45), 'iris': glowing('d08a20 ffc040 ffe890', .8), 'pupil': Mat('050508 0c0c12', plain(), ao=0), 'lid': Mat('451c2e 652c3e 884450', skin(.12)), 'shine': glowing('ffffff', .8), 'fin': Mat('341426 4e1f32 6c2f40 8c4650 aa6660', lambda c: .12 * np.sin(c.P[:, 0] * .9) - .08 * (np.abs(c.P[:, 0]) > 24))}
    m = Sculpt('giant_squid', (512, 512), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 24, 0))
    prof = [(-84, 3), (-79, 9), (-72, 16), (-63, 23), (-52, 28.6), (-40, 31.6), (-28, 32), (-16, 30), (-6, 27), (2, 24)]     # the mantle points forward, the arms trail behind
    for (z0, w0), (z1, w1) in zip(prof, prof[1:]):
        w = (w0 + w1) / 2; L = z1 - z0 + 1.4; zc = (z0 + z1) / 2; k = math.tan(math.pi / 8)
        for t in range(4): m.mid(b, (0, 24, zc), (w * k * 1.03, w - .1 * (t % 2), L - .1 * (t % 2)), 'skin', (0, 0, 45 * t))
    for i in range(12): a = TAU * i / 12; m.mid(b, (12.6 * math.sin(a), 24 + 12.6 * math.cos(a), 3), (7, 2.6, 5), 'skin', (0, 0, -math.degrees(a)))
    sf = m.bone('siphon', b, (0, 13, 2)); [m.mid(sf, (0, 12, 6), (w, h_, 10), 'pale', (12, 0, 0)) for w, h_ in ((7, 4.6), (4.8, 6.4))]; m.mid(sf, (0, 10.9, 11), (4, 3.4, .8), 'pupil', (12, 0, 0))
    FN = []
    for q, s in S:                                      # each fin: two links outwards in five strips that ripple one after another
        for i in range(6):
            z = -77 + 8 * i; l = (16, 26, 31, 30, 24, 13)[i]; x0 = (3.6, 8, 11, 13, 14, 14)[i] * s; a = m.bone(f'fin{i}{q}', b, (x0, 24, z)); m.box(a, (min(x0 - 2 * s, x0 + l * .55 * s), 22.7, z - 4.6), (l * .55 + 2, 2.8, 9.2), 'fin', (0, 7 * s, 0), (x0, 24, z)); x1 = x0 + l * .5 * s; c = m.bone(f'fin{i}b{q}', a, (x1, 24, z)); m.box(c, (min(x1, x1 + l * .5 * s), 23.1, z - 4.5), (l * .5, 1.9, 9), 'fin', (0, 9 * s, 0), (x1, 24, z)); FN += [(a, i, 0, s), (c, i, 1, s)]
    h = m.bone('head', b, (0, 24, 6)); 
    for z0, w, L in ((9, 22, 9), (16, 25, 9), (23, 23, 8)):
        for t in range(4): m.mid(h, (0, 24, z0), (w * math.tan(math.pi / 8) * 1.03, w - .1 * (t % 2), L), 'skin', (0, 0, 45 * t))
    for q, s in S:                                      # an eye more than a block wide, round in every direction
        X = 10.4 * s; e = m.bone('eye' + q, h, (X, 25, 16)); [m.mid(h, (10.6 * s, 25, 16), (4, z[0], z[1]), 'lid', (t, 0, 0)) for z, t in (((22, 15), 0), ((15, 22), 0), ((19.4, 19.4), 45))]
        for d, r in ((0, 19.2), (1.4, 18), (2.8, 15.6), (4.2, 11.8)): [m.mid(e, (X + d * s, 25, 16), (3 - .06 * (t // 45), r - .1 * (t // 45), r * .43), 'white', (t, 0, 0)) for t in (0, 45, 90, 135)]
        [m.mid(e, (X + 5.7 * s, 25, 16), (3 - .06 * (t // 45), 11.4, 4.9), 'iris', (t, 0, 0)) for t in (0, 45, 90, 135)]; m.mid(e, (X + 6.4 * s, 25, 16), (2.6, 3.4, 9.4), 'pupil'); m.mid(e, (X + 6.4 * s, 25, 16), (2.5, 5, 6.4), 'pupil'); m.mid(e, (X + 7.4 * s, 27.6, 13.4), (1.2, 2.2, 2.2), 'shine')
        n_ = 'lid' + q; m.lid = getattr(m, 'lid', {}); L_ = m.bone(n_, h, (X, 35, 16)); [m.mid(L_, (X + 1.4 * s + d * s, 32.8 + dy, 16), (6 - d, hh, w), 'lid', (0, 0, -16 * s)) for d, dy, hh, w in ((0, 0, 5, 20), (1.6, -.6, 3.6, 16))]; m.lid[n_] = (1.12, 3.6, 1)
    arms, r = [], np.random.default_rng(8)
    for i in range(8):
        a = TAU * (i + .5) / 8; rad = np.array((math.cos(a), math.sin(a), 0)); at = np.array((0, 24, 25.)) + rad * 7.6; p = h; L = 13.6 * (.88 + .22 * ((i * 3) % 4) / 3); 
        for k in range(8):
            e = at + (rad * (.17 - .02 * k) + np.array((0, 0, 1.))) * L; p = m.bone(f'arm{i}_{k}', p, tuple(at)); w0, w1 = (12.4 * (1 - j / 8) ** 1.15 + 1.1 for j in (k, k + 1)); loft(m, p, [(*at, w0, w0), (*e, w1, w1)], 'arm', over=1.6, round_=.72); arms.append((i, k))
            for j in range(2 if k < 6 else 1):          # suckers in pairs along the inner side
                c = at + (e - at) * (.28 + .46 * j); w = w0 + (w1 - w0) * (.28 + .46 * j); side = np.array((-rad[1], rad[0], 0)); u = max(1., w * .3)
                for g in ((-1, 1) if k < 5 else (0,)): m.mid(p, c - rad * w * .5 + side * g * w * .2, (u * .62, u, u), 'cup', (0, 0, math.degrees(a)))
            at = e
    for q, s in S:
        at = np.array((3.2 * s, 21, 27.)); p = h
        for k in range(9): e = at + np.array((.55 * s, -.3, 15)); p = m.bone(f'long{q}{k}', p, tuple(at)); w0, w1 = 4.6 - .3 * k, 4.6 - .3 * (k + 1); loft(m, p, [(*at, w0, w0), (*e, w1, w1)], 'arm', over=1); at = e
        club = m.bone('club' + q, p, tuple(at)); loft(m, club, [(*at, 3, 3), (*(at + (0, 0, 5)), 8, 4), (*(at + (0, 0, 14)), 8.4, 4), (*(at + (0, 0, 21)), 4, 3), (*(at + (0, 0, 26)), 1.6, 1.6)], 'arm'); [m.mid(club, at + (x, -2.2, 4 + 3.4 * j), (2.2, .9, 2.2), 'cup') for j in range(5) for x in (-2, 1.6)]
    sw = lambda L, a, mid=0.: {f'arm{i}_{k}': rot(wave(8, L, lambda p, i=i, k=k: (a * math.sin(p - k * .6 + i) + mid * math.sin(TAU * (i + .5) / 8) * -1, a * math.cos(p - k * .6 + i * 1.7) + mid * math.cos(TAU * (i + .5) / 8), 0))) for i, k in arms} | {f'long{q}{k}': rot(wave(8, L, lambda p, k=k, s=s: (a * .7 * math.sin(p - k * .6), a * .7 * s * math.cos(p - k * .6), 0))) for q, s in S for k in range(9)}
    fins = lambda L, a, c=1: {b_: rot(wave(8 * c, L, lambda p, i=i, j=j, s=s: (0, 0, s * a * (1 + .5 * j) * math.sin(c * p - i * .75 - j * .8)))) for b_, i, j, s in FN}
    A = {'idle': anim(6, {**sw(6, 7, 1.2), **fins(6, 15, 2), 'siphon': {'scale': wave(8, 6, lambda p: (1 + .1 * math.sin(p), 1 + .1 * math.sin(p), 1))}, 'body': {'position': wave(8, 6, lambda p: (0, 3 * math.sin(p), 0))}}), 'swim': anim(3, {**sw(3, 4, -.6), **fins(3, 20, 2), 'body': {'scale': wave(8, 3, lambda p: (1 + .05 * math.sin(p), 1 + .05 * math.sin(p), 1 - .03 * math.sin(p)))}}),
         # stands upright below something and lifts one arm out of the water
         'lift': anim(6, {'body': {'rotation': {0: (0, 0, 0), 1.6: (62, 0, 0, 'easeInOutSine'), 4.6: (62, 0, 0), 6: (0, 0, 0, 'easeInOutSine')}}, **{f'arm{i}_{k}': rot({0: (0, 0, 0), 1.6: ((-7 if i in (1, 2) else 11) * (1 if k < 5 else -1.6), 0, 0, 'easeInOutSine'), 4.6: ((-9 if i in (1, 2) else 9) * (1 if k < 5 else -1.6), 0, 0), 6: (0, 0, 0)}) for i, k in arms}, **fins(6, 12, 3)}, loop=False), 'blink': blink(m, 3)}
    return m, A, (24, 9, 1.6)

MODELS = {'merperson': merperson, 'grindylow': grindylow, 'giant_squid': giant_squid}
SHOTS = {'merperson': [('idle', 0, 25, 4), ('idle', 1, 110, 4), ('swim', .3, 80, 8), ('point', 1, 40, 4), ('stab', .48, 60, 4)], 'grindylow': [('idle', 0, 25, 6), ('idle', 1, 120, 6), ('swim', .2, 70, 8), ('grab', .3, 30, 4), ('limp', 0, 40, 6)], 'giant_squid': [('swim', 0, 60, 12), ('swim', 1, 90, 2), ('idle', 2, 200, 14), ('lift', 2.5, 80, 6), ('lift', 2.5, 20, 6)]}
