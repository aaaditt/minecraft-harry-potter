"""Aragog, the fire crab and the blast-ended skrewt."""
from kit import *

# ---------- eight or more legs
def spider_leg(m, parent, name, root, yaw, up, seg, w, mat, tip):
    """hip, thigh, shin and foot in one plane turned by yaw (0 = to the left, 90 = back). seg: lengths; up: angles of the segments against the ground."""
    p = np.array(root, float); d = np.array((math.cos(math.radians(yaw)), 0, math.sin(math.radians(yaw)))); parts = ('hip', 'thigh', 'shin', 'foot'); b = parent
    for i, (L, a) in enumerate(zip(seg, up)):
        e = p + L * (d * math.cos(math.radians(a)) + np.array((0, math.sin(math.radians(a)), 0))); b = m.bone(parts[i] + name, b, tuple(p)); m.limb(b, p, e, w[i], w[i + 1], tip if i == len(seg) - 1 else mat, 2 if L > 12 else 1, over=1); p = e
        if i in (0, 1): m.mid(b, p, (w[i + 1] * 1.25, w[i + 1] * 1.2, w[i + 1] * 1.25), mat, (0, -yaw, 45))
def crawl(L, legs, lift, sweep, n=8):
    """legs: {name: (phase in turns, side)}; swings the hip about y and lifts it about z."""
    out = {}
    for k, (ph, s) in legs.items(): out['hip' + k] = rot(wave(n, L, lambda p, ph=ph, s=s: (0, -s * sweep * math.sin(p + ph * TAU), -s * lift * max(0, math.cos(p + ph * TAU)))))
    return out
def bristles(m, bone, p, d, rng, L=5., n=3, mat='hair', w=.8, spread=.35):
    """A clump of stiff hairs with a body, from p along d."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    for _ in range(n): v = d + rng.normal(0, spread, 3); v /= np.linalg.norm(v); a = np.array(p) + rng.uniform(-.5, .5, 3); m.limb(bone, a - v * .6, a + v * L * rng.uniform(.7, 1.2), w, w * .4, mat, 2, over=.3)
def aragog():
    shell = lambda c: .2 * (fbm(c.P, (6, 5, 7), 1) - .5) + .07 * np.sin(c.P[:, 2] * 1.3 + 2 * noise(c.P, 6, 3))
    def belly(c):                                       # a worn pale pattern: a row of hearts along the back
        x, z = np.abs(c.P[:, 0]), c.P[:, 2]; k = (z - 7) % 7.4; w = (7.4 - (z - 7) * .16) * np.where(k < 3.2, np.sqrt(np.clip(k / 3.2, 0, 1)), np.clip(1 - (k - 3.2) / 3.6, 0, 1)); on = (x < w) & (c.P[:, 1] > 25) & (z > 7) & (z < 33); return shell(c) + .12 * on * (noise(c.P, 1.6, 4) - .2), 1, (on & (noise(c.P, 1.3, 8) > .26)).astype(int)
    M = {'shell': Mat('0f0b09 1b1511 2a221c 3b3027 4d3f32 5c4a38 77634d', shell), 'back': Mat('0f0b09 1b1511 2a221c 3b3027 4d3f32 5c4a38 77634d', belly, extra=('3a2c20 5e4a34 836a4a a48a62 bfa67c',)), 'leg': Mat('120d0a 1e1712 2e251d 41352a 5c4a38 75604a', lambda c: .14 * (fbm(c.P, 4, 2) - .5) + .1 * np.sin(c.y * 1.4)), 'tip': Mat('0a0807 16110e 262019 3a3128', skin(.12)), 'hair': Mat('2a2019 4a3b2c 6c5842', plain()), 'grey': Mat('6e685e 98918482 b8b2a4'.replace('98918482', '989184'), plain()),
         'eye': Mat('8a949a b4c0c4 d4dcdc f0f4f2', lambda c: .3 * (.6 - c.v), glow=.3, ao=0), 'mist': Mat('6c7880 98a4aa', plain(), glow=.15, ao=0), 'socket': Mat('060404 0e0a08 1a1410', plain()), 'fang': Mat('0d0a09 1f1813 3b2f25 5e4d3c 8a7458', lambda c: .3 * (.5 - c.v)), 'shine': SHINE, 'web': Mat('9aa0a4 c4c8ca e8eaea', plain(.1), ao=.3)}
    m = Sculpt('aragog', (512, 256), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 20, -4)); r = np.random.default_rng(9); H = np.array
    loft(m, b, [(0, 20, -15.5, 11, 9), (0, 20.6, -12, 17, 11.6), (0, 21, -6, 20, 13), (0, 20.6, 0, 16, 11), (0, 20.6, 5, 8, 7.4)], 'shell'); [m.mid(b, (6.6 * s, 25, z), (3.4, 3, 3.6), 'shell', (0, 30 * s, 30 * s)) for _, s in S for z in (-11, -6.4, -1.8)]
    a = m.bone('abdomen', b, (0, 21, 3)); loft(m, a, [(0, 21.6, 4, 10, 9), (0, 24, 7.6, 21, 19), (0, 26.6, 13, 29, 26), (0, 28, 19.6, 31, 28), (0, 28, 26.4, 27, 25), (0, 26.4, 32, 18, 17), (0, 24.4, 36, 9, 9)], 'back', round_=.76, over=1.4)
    for x, y in ((-1.8, 23.6), (1.8, 23.6), (-1.2, 21.4), (1.2, 21.4)): m.limb(a, (x, y, 36), (x * 1.6, y - .8, 40.6), 2.2, 1, 'fang', 2)
    for i in range(46):                                # bristles all over the back half, grey at the shoulders
        t, u = r.uniform(-1.25, 1.25), r.uniform(-.75, .95); n_ = H((math.sin(t) * math.cos(u), math.cos(t) * math.cos(u), math.sin(u))); p = H((0, 27.4, 20)) + n_ * (14.2, 12.8, 15); bristles(m, a, p, n_ + (0, 0, .9), r, 4.6, 3, 'grey' if i % 5 == 0 else 'hair')
    for i in range(12): x = -8 + 16 * (i % 6) / 5; z = -9 + 6 * (i // 6); bristles(m, b, (x, 26.8 - .05 * x * x, z), (x * .06, 1, .7), r, 4.4, 3, 'grey' if i % 3 == 0 else 'hair')
    h = m.bone('head', b, (0, 20, -14)); m.mid(h, (0, 20.6, -17), (11, 8.4, 7), 'shell', (4, 0, 0)); m.mid(h, (0, 20.8, -16.6), (13, 6, 6), 'shell'); m.mid(h, (0, 25, -16.8), (8.6, 2.6, 5.4), 'shell', (12, 0, 0)); m.mid(h, (0, 17.4, -19.6), (7.6, 3, 3), 'shell', (-12, 0, 0))
    for x, y, w in ((2.25, 22.3, 3.4), (5, 23.4, 1.7), (1.4, 25.2, 1.5), (5.3, 20.6, 1.4)):
        for _, s in S:
            m.mid(h, (x * s, y, -20.7), (w * 1.36, w * 1.36, 1), 'socket', (0, 0, 45 if w < 2 else 0)); w < 2 or m.mid(h, (x * s, y, -20.75), (w * 1.05, w * 1.05, 1), 'socket', (0, 0, 45)); m.mid(h, (x * s, y, -21.1), (w, w * .72, w * .55), 'eye'); m.mid(h, (x * s, y, -21.1), (w * .72, w, w * .5), 'eye')
            if w > 2: m.mid(h, (x * s, y - .2, -22.05), (1.5, 1.5, .3), 'mist'); m.mid(h, (x * s - .8, y + .8, -22.1), (.7, .7, .3), 'shine'); m.mid(h, (x * s, y + 2.4, -20.9), (w * 1.5, 1.1, 1.8), 'shell', (10, 0, -10 * s))
    for i in range(8): bristles(m, h, (-4.4 + 8.8 * i / 7, 26, -18.4), (0, 1, -.35), r, 3.4, 3, 'grey' if i % 2 else 'hair', .7)
    for q, s in S:
        f = m.bone('fang' + q, h, (2.6 * s, 17.4, -20)); m.mid(f, (2.7 * s, 16.4, -21.4), (4, 4.8, 4.4), 'shell', (12, 0, -4 * s)); m.mid(f, (2.8 * s, 14.2, -22.2), (3.2, 2.4, 3.4), 'shell', (12, 0, 0)); m.limb(f, (2.9 * s, 13.6, -22.8), (2.6 * s, 9.6, -24), 2.1, 1.6, 'fang', 2); m.limb(f, (2.6 * s, 9.8, -24), (1.5 * s, 6.6, -22.6), 1.5, .6, 'fang', 2); [bristles(m, f, (2.7 * s + e, 15, -23.6), (0, -.6, -1), r, 2.4, 2, 'grey', .5) for e in (-1.2, 1.2)]
        pp = m.bone('palp' + q, h, (5 * s, 17, -18)); m.limb(pp, (5 * s, 17, -18), (7.4 * s, 15, -26), 3, 2.4, 'leg', 2); m.mid(pp, (7.4 * s, 15, -26), (3, 3, 3), 'leg', (30, 20 * s, 0)); m.limb(pp, (7.4 * s, 15, -26), (6 * s, 5.4, -29.4), 2.4, 1.7, 'leg', 2); [bristles(m, pp, (6.8 * s, 12 - 3 * i, -27.4 - i), (s * .4, -.5, -1), r, 2.8, 2, 'hair', .6) for i in range(3)]
    L = {}
    for q, s in S:
        for i, (z, yaw, k) in enumerate(((-11, -58, 1.1), (-6, -20, 1.0), (-1, 18, 1.0), (3, 54, 1.12))):
            nm = f'{i}{q}'; yw = yaw if s > 0 else 180 - yaw; ln = (6 * k, 24 * k, 20 * k, 27.6 * k if k > 1 else 26); spider_leg(m, b, nm, (8 * s, 19, z), yw, (12, 52, -38, -78), ln, (5, 4.6, 3.8, 3, 1.2), 'leg', 'tip'); L[nm] = ((i % 2) * .5 + (s < 0) * .5 + .06 * i, s)
            d = H((math.cos(math.radians(yw)), 0, math.sin(math.radians(yw)))); p = H((8. * s, 19, z)) + ln[0] * (d * math.cos(.21) + H((0, .21, 0)))
            for bo, an, l, c0 in (('thigh', 52, ln[1], 5), ('shin', -38, ln[2], 4)):
                v = d * math.cos(math.radians(an)) + H((0, math.sin(math.radians(an)), 0)); up = H((-v[0] * v[1], 1 - v[1] ** 2, -v[2] * v[1])); up /= np.linalg.norm(up); [bristles(m, bo + nm, p + v * l * (g + .5) / c0 + up * 1.8, up + v * .7 + H((-d[2], 0, d[0])) * .5 * (-1) ** g, r, 3.6, 2, 'grey' if (g + i) % 4 == 0 else 'hair', .65) for g in range(c0)]; p = p + v * l
            if i in (0, 3):                             # old threads hang between the joints
                e = p + H((-d[0] * 15, -5, -d[2] * 15)); m.limb('shin' + nm, p, p + H((d[0] * -1.5, -9, d[2] * -1.5)), .4, .3, 'web', 2); m.limb('shin' + nm, p + H((0, -5, 0)), e * (1, 1, 1), .35, .3, 'web', 2)
    [m.limb(a, (-9 + 6 * i, 41 - .16 * (-3 + 2 * i) ** 2, 17), (-10 + 7 * i, 34, 30 + (i % 2) * 2), .5, .4, 'web', 3) for i in range(4)]; [m.limb(a, (-9 + 6 * i, 39.6, 20 + i), (-3 + 6 * i, 39.8, 21 - i), .4, .4, 'web', 1) for i in range(3)]
    A = {'idle': anim(8, {'abdomen': {'scale': wave(8, 8, lambda p: (1 + .012 * math.sin(p), 1 + .012 * math.sin(p), 1))}, 'palp_r': rot({0: (0, 0, 0), 6: (0, 0, 0), 6.3: (-7, 0, 0), 6.6: (0, 0, 0), 8: (0, 0, 0)})}),
         'speak': anim(3, {'head': rot(swing(3, 5, 0, L=3)), 'fang_r': rot(wave(24, 3, lambda p: (0, 0, 7 + 7 * math.sin(4 * p)))), 'fang_l': rot(wave(24, 3, lambda p: (0, 0, -7 - 7 * math.sin(4 * p + .7)))), 'palp_r': rot(swing(-10, 0, 0, L=3, cycles=2)), 'palp_l': rot(swing(-10, 0, 0, 2, L=3, cycles=2)), 'hip0_l': rot(swing(0, 0, 5, L=3, mid=(0, 0, -5))), 'body': {'position': wave(8, 3, lambda p: (0, .6 + .6 * math.sin(p), 0))}}),
         'rise': anim(3, {'body': {'position': {0: (0, 0, 0), .8: (0, 7, 0, 'easeInOutSine'), 2.4: (0, 7, 0), 3: (0, 0, 0, 'easeInOutSine')}, 'rotation': {0: (0, 0, 0), .8: (-13, 0, 0, 'easeInOutSine'), 2.4: (-13, 0, 0), 3: (0, 0, 0)}}, **{f'hip0{q}': rot({0: (0, 0, 0), .8: (0, 26 * s, -34 * s, 'easeOutBack'), 1.6: (0, 26 * s, -26 * s), 2.4: (0, 26 * s, -34 * s), 3: (0, 0, 0)}) for q, s in S}, **{f'shin0{q}': rot({0: (0, 0, 0), .8: (0, 0, -20 * s), 2.4: (0, 0, -20 * s), 3: (0, 0, 0)}) for q, s in S}, **{'fang' + q: rot({0: (0, 0, 0), .8: (-24, 0, -14 * s), 2.4: (-24, 0, -14 * s), 3: (0, 0, 0)}) for q, s in S}}, loop=False),
         'walk': anim(2, {**crawl(2, L, 13, 13), 'body': {'position': wave(8, 2, lambda p: (0, .6 * math.sin(2 * p), 0))}})}
    return m, A, (9, 5, 1.6)

def fire_crab():
    gems = ('7a1f1a c0382c f0705a', '1a4f7a 2f86c0 7ac8f0', '7a5a12 d0a030 ffe07a', '1d6a3a 35a860 86e0a0')
    M = {'shell': Mat('0f332e 1a4a42 24675c 2f8c7a 49ab96 74c9b4', scales(.22, 4.4)), 'rim': Mat('4a3510 7a5a1c a57f28 d0a030 ecc661', skin(.14, 3)), 'skin': Mat('3a2016 5a3222 7e4830 a0623f bd8058', skin(.16, 3)), 'belly': Mat('6a4a2c 94703f bc9a62 dabf8c', skin(.1)), 'eye': EYE, 'shine': SHINE, 'claw': Mat('2a1a12 5a3f2a 8c6a48', plain()), 'vent': glowing('ffb04a ffe08a fff4c0', .95), 'ember': glowing('6a1a0a a02a10 e0503a', .8), 'scorch': Mat('0c0a09 1e1613 32261f', plain()), **{f'gem{i}': Mat(g, lambda c: .5 * (.5 - (c.u + c.v) / 2) + .1, glow=.35, ao=0) for i, g in enumerate(gems)}}
    m = Sculpt('fire_crab', (256, 128), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 5, 0)); m.box(b, (-6.4, 3.4, -7), (12.8, 2.4, 14.4), 'belly'); m.box(b, (-7.6, 4.8, -8), (15.2, 2, 16.4), 'rim')
    s_ = m.bone('shell', b, (0, 6, 0)); m.box(s_, (-6.8, 6.4, -7), (13.6, 3, 14.4), 'shell'); m.box(s_, (-5.6, 9, -5.6), (11.2, 2.4, 11.6), 'shell'); m.box(s_, (-3.8, 11, -3.8), (7.6, 1.8, 8), 'shell'); r = np.random.default_rng(2)
    def gem(p, w, k, kind):
        """0: a round cut with a flat table, 1: a long step cut, 2: a pointed drop; each one sits in a gold ring."""
        x, y, z = p; n = math.degrees(math.atan2(math.hypot(x, z) * .9, 7)) * (1 if math.hypot(x, z) > .1 else 0); a = (-math.copysign(1, z) * 0 + (n * (z / max(math.hypot(x, z), .1))) * 1, 0, n * (x / max(math.hypot(x, z), .1)) * 1); mt = f'gem{k}'; o = (x, y, z)
        def put(dy, sz, turn, mat): m.box(s_, (x - sz[0] / 2, y + dy - sz[1] / 2, z - sz[2] / 2), sz, mat, (a[0], turn, a[2]) if turn == 0 else (a[0] * .7, turn, a[2] * .7), o)
        if kind == 0: put(-.3, (w * 1.35, .8, w * 1.35), 0, 'rim'); put(.2, (w, w * .7, w), 0, mt); put(.2, (w * .98, w * .66, w * .98), 45, mt); put(w * .5, (w * .62, w * .3, w * .62), 0, mt)
        elif kind == 1: put(-.3, (w * 1.1, .8, w * 1.8), 0, 'rim'); put(.2, (w * .8, w * .6, w * 1.5), 0, mt); put(w * .4, (w * .5, w * .4, w * 1.1), 0, mt)
        else: put(-.3, (w * 1.2, .8, w * 1.2), 45, 'rim'); put(.3, (w * .9, w * .8, w * .9), 45, mt); put(w * .8, (w * .55, w * .7, w * .55), 45, mt); put(w * 1.25, (w * .28, w * .5, w * .28), 45, mt)
    for i, (x, y, z, w, kd) in enumerate([(0, 12.8, 0, 3.2, 0), (0, 11.6, -4.6, 1.7, 2), (0, 11.6, 5, 2.1, 1), (4.7, 11.2, .4, 2, 1), (-4.7, 11.2, -.4, 1.7, 2), (4.3, 9.6, -5, 1.4, 0), (-4.3, 9.6, -5, 1.9, 0), (4.3, 9.6, 5.2, 1.5, 2), (-4.3, 9.6, 5.2, 1.6, 1), (6.4, 9, -1.6, 1.2, 0), (6.5, 8.6, 2.6, 1, 2), (-6.4, 9, 1.2, 1.4, 0), (0, 9.2, -6.6, 1.3, 1), (2.6, 11.6, 3.4, 1, 0), (-2.8, 11.6, 2.8, 1.2, 0), (2.4, 11.6, -2.8, 1.1, 0)]): gem((x, y, z), w, (i * 3 + i // 4) % 4, kd)
    h = m.bone('head', b, (0, 5.6, -7)); m.limb(h, (0, 5.4, -6), (0, 7, -9.4), 3.6, 3.2, 'skin', 1); m.mid(h, (0, 7.6, -11), (4.6, 3.8, 4.4), 'skin'); m.mid(h, (0, 6.6, -13.2), (3, 1.8, 1), 'belly', (18, 0, 0)); eyes(m, h, 2.3, 8.3, -11.8, (1.1, 1.3, .4), side=True); m.mid(h, (0, 9.6, -10.6), (3.4, .8, 3), 'rim', (-8, 0, 0))
    for q, s, z, y in (('_fr', -1, -5, 26), ('_fl', 1, -5, 26), ('_br', -1, 5.4, -24), ('_bl', 1, 5.4, -24)): a = m.bone('thigh' + q, b, (5.6 * s, 4.6, z)); m.limb(a, (5.4 * s, 5, z), (8 * s, 1.4, z + (1 if 'b' in q else -1)), 3.6, 3, 'skin', 2); f = m.bone('foot' + q, a, (8 * s, 2, z)); m.mid(f, (8.4 * s, 1, z + (1 if 'b' in q else -1.4)), (3.6, 2, 4.2), 'skin', (0, -y * s, 0)); [m.mid(f, (8.4 * s + d, .5, z - (3.6 if 'f' in q else 1.2)), (.8, .9, 1.4), 'claw') for d in (-1.1, 0, 1.1)]
    lids(m, h, 2.35, 8.3, -11.8, (1.1, 1.3, .4), 'skin', side=True, rest=.3)
    v = m.bone('vent', b, (0, 6, 8)); [m.mid(v, (0, 6.3 + 1.75 * s, 9), (4.8, 1.1, 3.4), 'skin', (-6 * s, 0, 0)) for s in (-1, 1)]; [m.mid(v, (1.95 * s, 6.3, 9), (1.1, 3.2, 3.4), 'skin', (0, 6 * s, 0)) for s in (-1, 1)]; [m.mid(v, (0, 6.3 + 1.3 * s, 9.9), (3, .5, 1), 'scorch') for s in (-1, 1)]; m.mid(v, (0, 6.3, 8.4), (3, 2.6, .8), 'ember'); m.mid(v, (0, 6.3, 8.7), (1.6, 1.4, .8), 'vent')
    legs = {'_fr': 0, '_bl': 0, '_fl': .5, '_br': .5}; w = lambda L, a: {'thigh' + q: rot(wave(8, L, lambda p, ph=ph, s=(1 if q[-1] == 'l' else -1): (0, -s * a * math.sin(p + ph * TAU), -s * 16 * max(0, math.cos(p + ph * TAU))))) for q, ph in legs.items()}
    A = {'idle': anim(5, {'body': {'position': wave(8, 5, lambda p: (0, .25 * math.sin(p), 0))}, 'head': rot({0: (0, 0, 0), 1.4: (-12, 18, 0, 'easeInOutSine'), 2.6: (-12, 18, 0), 3.6: (-6, -14, 0, 'easeInOutSine'), 5: (0, 0, 0, 'easeInOutSine')}), 'vent': {'scale': wave(16, 5, lambda p: (1 + .08 * math.sin(5 * p), 1 + .08 * math.sin(5 * p), 1))}}),
         'walk': anim(.9, {**w(.9, 26), 'body': {'rotation': swing(0, 0, 4, L=.9), 'position': wave(8, .9, lambda p: (0, .4 * math.sin(2 * p), 0))}, 'head': rot(swing(4, 0, 0, L=.9, cycles=2))}),
         'aim': anim(1.0, {'body': {'rotation': {0: (0, 0, 0), .7: (22, 0, 0, 'easeOutCubic'), 1: (24, 0, 0)}, 'position': {0: (0, 0, 0), .7: (0, 1.4, 0)}}, 'vent': {'scale': wave(16, 1.0, lambda p: (1.2 + .3 * p / TAU + .12 * math.sin(6 * p),) * 2 + (1,))}, 'head': rot({0: (0, 0, 0), .7: (10, 0, 0)}), **{'thigh' + q: rot({0: (0, 0, 0), .7: (0, 0, (-24 if q[-1] == 'l' else 24) if 'f' in q else 0)}) for q in legs}}, loop=False, hold=True),
         'blast': anim(.8, {'body': {'rotation': {0: (24, 0, 0), .08: (-18, 0, 0, 'easeOutCubic'), .4: (6, 0, 0), .8: (0, 0, 0)}, 'position': {0: (0, 1.4, 0), .12: (0, 4, 0, 'easeOutCubic'), .4: (0, 0, 0, 'easeInQuad'), .8: (0, 0, 0)}}, 'vent': {'scale': {0: (1.6, 1.6, 1), .1: (2.4, 2.4, 1.6), .5: (1, 1, 1), .8: (1, 1, 1)}}, **{'thigh' + q: rot({0: (0, 0, 0), .12: (0, 0, 30 if q[-1] == 'l' else -30), .45: (0, 0, 0), .8: (0, 0, 0)}) for q in legs}}, loop=False),
         'hide': anim(1, {**shut(m), 'head': {'position': {0.: (0, -1.4, 5)}, 'scale': {0.: (.8, .8, .8)}}, 'body': {'position': {0.: (0, -2.6, 0)}}, **{'thigh' + q: rot(still((0, 0, 0))['rotation']) | {'scale': {0.: (.7, .7, .7)}} for q in legs}}), 'blink': blink(m, 3)}
    return m, A, (2, 2, .5)

def skrewt():
    M = {'plate': Mat('24211c 38332c 4a4238 685f52 8c8478 aaa294 c6bfb0', scales(.18, 5)), 'soft': Mat('6a5a50 94826f b9a68c d6c6a8', skin(.18, 3)), 'leg': Mat('1c1713 302820 4a4238 675d4f', skin(.18, 3)), 'spike': Mat('3a3026 665847 95846c c2b294', skin(.1)), 'vent': glowing('ffa040 ffd080 fff0c0', .95), 'ember': glowing('5a1404 8a2a08 d8541a', .8), 'burnt': Mat('2a120a 4a2010 7a3414', plain()), 'scorch': Mat('0c0a09 191513 2a2320 3f3530', skin(.2, 3)), 'sucker': Mat('4a2a2a 7a4a46 a66e64', skin(.1))}
    m = Sculpt('blast_ended_skrewt', (256, 256), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 7, 0)); n = 6; prev, zs = b, [-15 + 5.6 * i for i in range(n + 1)]
    for i in range(n):
        w, hh = (9 + 4.2 * math.sin((i + .8) / n * math.pi), 6.4 + 3.6 * math.sin((i + .8) / n * math.pi)); z = zs[i]; q = m.bone(f'seg{i}', prev, (0, 7, z)) if i else m.bone('seg0', b, (0, 7, z)); prev = q
        m.box(q, (-w / 2, 3.6, z), (w, 2, 5.8), 'soft'); m.box(q, (-w / 2 - .6, 5, z - .5), (w + 1.2, hh - 1.6, 6.6), 'plate', (-4, 0, 0)); m.box(q, (-w / 2 + 1.4, 4.4 + hh - 1.6, z), (w - 2.8, 1.8, 6), 'plate', (-7, 0, 0))
        m.mid(q, (0, 5.6 + hh, z + 4.6), (1.3, 3.4, 1.8), 'spike', (-38, 0, 0)); [m.mid(q, ((w / 2 - .2) * s, 4 + hh * .72, z + 4.6), (1.2, 2.8, 1.5), 'spike', (-30, 0, 38 * s)) for _, s in S]
        for t, s in S:
            for k in range(2): zz = z + 1.4 + k * 2.9; a = m.bone(f'leg{i}{k}{t}', q, (w / 2 * s, 5, zz)); g = (1.25, .82, 1.08, .74, 1.3, .9, 1.12, .8, 1.2, .95, .78, 1.1)[(2 * i + k + (s > 0) * 5) % 12]; x0 = w / 2 * s; kn = (x0 + 3.2 * g * s, 4.8 + 1.7 * g, zz); m.limb(a, (x0 - .4 * s, 4.6, zz), kn, 1.7, 1.4, 'leg', 1); m.mid(a, kn, (1.8, 1.8, 1.8), 'leg', (0, 0, 45)); c = m.bone(f'claw{i}{k}{t}', a, kn); m.limb(c, kn, (x0 + 4.7 * g * s, 2.2, zz + .3), 1.3, 1., 'leg', 1); m.limb(c, (x0 + 4.7 * g * s, 2.3, zz + .3), (x0 + 4.9 * g * s, -.05, zz + .5), .9, .45, 'spike', 1)
    m.mid('seg0', (0, 6.4, -15.6), (6.6, 4.6, 2), 'soft', (6, 0, 0)); [m.mid('seg0', (0, 5.8, -16.6), z, 'sucker', (0, 0, a_)) for z, a_ in (((5, 3.4, 1.4), 0), ((3.6, 4.6, 1.3), 0))]; m.mid('seg0', (0, 5.8, -17.2), (2.4, 2.4, .5), 'scorch')
    for i in range(8):                                 # a ring of hooks that close inwards
        a = TAU * (i + .5) / 8; c, s = math.cos(a), math.sin(a); hk = m.bone(f'hook{i}', 'seg0', (2.2 * c, 5.8 + 2 * s, -17)); m.limb(hk, (2.2 * c, 5.8 + 2 * s, -16.8), (3 * c, 5.8 + 2.7 * s, -19), 1, .8, 'spike', 1); m.limb(hk, (3 * c, 5.8 + 2.7 * s, -18.8), (1.3 * c, 5.8 + 1.2 * s, -20.6), .75, .35, 'spike', 1)
    t = m.bone('tail', prev, (0, 8, zs[-1] - .4)); m.mid(t, (0, 8.4, zs[-1] + 1.4), (7.4, 6.6, 4.4), 'scorch', (-6, 0, 0)); m.mid(t, (0, 8.8, zs[-1] + 3.4), (5.2, 4.8, 2.2), 'scorch', (-10, 0, 0)); 
    for k, (rr, zz, l) in enumerate(((2.7, 6, 2.6), (2, 5.6, 1.8))):     # two collars, one inside the other, and the fire deep in them
        for i in range(8): a = TAU * i / 8; w_ = 2 * rr * math.tan(math.pi / 8) * 1.08; m.mid(t, (rr * math.sin(a), 9 + rr * math.cos(a), zs[-1] + zz), (w_, .8, l), 'scorch' if k == 0 else 'burnt', (0, 0, math.degrees(a)))
    m.mid(t, (0, 9, zs[-1] + 4.9), (3.2, 3.2, .8), 'ember'); m.mid(t, (0, 9, zs[-1] + 5.2), (1.7, 1.7, .9), 'vent', (0, 0, 45)); [m.mid(t, (3 * s, 11.6, zs[-1] + 2.6), (1.2, 3.2, 1.4), 'spike', (-40, 0, 20 * s)) for _, s in S]
    def scuttle(L, a, up): return {f'leg{i}{k}{t}': rot(wave(8, L, lambda p, j=2 * i + k, s=s: (0, a * s * math.sin(p - j * 1.05 + (s > 0) * math.pi), -s * up * max(0, math.cos(p - j * 1.05 + (s > 0) * math.pi))))) for i in range(n) for k in range(2) for t, s in S}
    hooks = lambda L, a, c=1: {f'hook{i}': rot(wave(8, L, lambda p, i=i: (a * math.sin(p + i * .8) * math.sin(TAU * (i + .5) / 8), -a * math.sin(p + i * .8) * math.cos(TAU * (i + .5) / 8), 0), c)) for i in range(8)}
    sn = lambda L, a, up=0: {f'seg{i}': rot(wave(8, L, lambda p, i=i: (up * math.sin(p - i), a * math.sin(p - i * .9), 0))) for i in range(1, n)}
    A = {'idle': anim(3, {**hooks(3, 12), **sn(3, 4), 'tail': {'rotation': swing(6, 8, 0, L=3), 'scale': wave(12, 3, lambda p: (1 + .05 * math.sin(4 * p),) * 2 + (1,))}, **scuttle(3, 5, 4)}), 'walk': anim(.8, {**hooks(.8, 9), **sn(.8, 7), **scuttle(.8, 20, 20), 'body': {'position': wave(8, .8, lambda p: (0, .3 * math.sin(2 * p), 0))}}),
         'aim': anim(.9, {**{f'seg{i}': rot({0: (0, 0, 0), .8: (7 if i > 2 else -4, 0, 0, 'easeOutCubic')}) for i in range(1, n)}, 'tail': {'rotation': {0: (0, 0, 0), .8: (12, 0, 0)}, 'scale': wave(12, .9, lambda p: (1 + .3 * p / TAU + .1 * math.sin(7 * p),) * 2 + (1,))}, **scuttle(.9, 0, 0)}, loop=False, hold=True),
         'blast': anim(1.0, {'body': {'rotation': {0: (0, 0, 0), .12: (-14, 0, 0, 'easeOutCubic'), .5: (8, 0, 0), 1: (0, 0, 0)}, 'position': {0: (0, 0, 0), .2: (0, 5, 0, 'easeOutCubic'), .6: (0, 0, 0, 'easeInQuad'), 1: (0, 0, 0)}}, 'tail': {'scale': {0: (1.4, 1.4, 1), .1: (2, 2, 1.5), .5: (1, 1, 1), 1: (1, 1, 1)}}, **{f'leg{i}{k}{t}': rot({0: (0, 0, 0), .15: (0, 0, 40 * s), .6: (0, 0, 0), 1: (0, 0, 0)}) for i in range(n) for k in range(2) for t, s in S}}, loop=False),
         'flipped': anim(1.2, {**hooks(1.2, 22, 2), 'body': {'rotation': {0.: (0, 0, 180)}, 'position': {0.: (0, -1, 0)}}, **scuttle(1.2, 34, 30), **sn(1.2, 9)})}
    return m, A, (4, 2, .6)

MODELS = {'aragog': aragog, 'fire_crab': fire_crab, 'blast_ended_skrewt': skrewt}
SHOTS = {'aragog': [('idle', 0, 25, 14), ('idle', 0, 90, 6), ('idle', 0, 0, 3), ('rise', 1, 35, 6), ('walk', .4, 150, 25)], 'fire_crab': [('idle', 0, 30, 18), ('idle', 1.5, 90, 8), ('walk', .2, 160, 20), ('aim', .9, 150, 10), ('hide', 0, 30, 12)], 'blast_ended_skrewt': [('idle', 0, 20, 20), ('walk', .2, 90, 8), ('aim', .8, 150, 14), ('blast', .15, 60, 8), ('flipped', .2, 40, 20)]}
