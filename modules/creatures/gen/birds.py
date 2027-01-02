"""Owl and phoenix. A sitting bird shows its folded wings (rest_r, rest_l); the spread ones are shrunk away meanwhile, and the other way round in the air."""
from kit import *
AWAY = {'scale': {0.: (0, 0, 0)}}
def plates(m, bone, c, r, rows, size, mats, arc=150, tilt=-14, th=.5, mid=0.):
    """Overlapping rows of small feathers on an egg. rows: [(height, share of the radius)] from below; mats: one paint a row."""
    for j, ((y, k), mt) in enumerate(zip(rows, mats)):
        n = max(2, round(arc / 360 * TAU * (r[0] + r[1]) / 2 * k / size[0])); 
        for i in range(n): a = mid - arc / 2 + arc * (i + .5 * (j % 2) + .25) / n; q = math.radians(a); m.mid(bone, (c[0] - r[0] * k * math.sin(q), c[1] + y, c[2] - r[1] * k * math.cos(q)), (size[0] * 1.12, size[1], th), mt, (tilt, a, 0))
def ring(m, bone, c, r, n, s, mat, a0=0., a1=360., ry=None):
    """Small feathers round a circle on the front of a head."""
    for i in range(n): a = math.radians(a0 + (a1 - a0) * (i + .5) / n); m.mid(bone, (c[0] + r * math.sin(a), c[1] + (ry or r) * math.cos(a), c[2]), s, mat, (0, 0, math.degrees(a) * -1 if False else -math.degrees(a)))
def envelope(m, name, parent, pivot, c, rot_, k=1.):
    """The letter of the school on a bone of its own: thick paper, the lines of the flap and a raised seal of red wax."""
    b = m.bone(name, parent, pivot, rot_); x, y, z = c; m.mid(b, c, (4.4 * k, 2.9 * k, 1. * k), 'paper'); m.mid(b, (x, y - .1 * k, z), (4.1 * k, 2.6 * k, 1.12 * k), 'paper')
    for s in (-1, 1): m.mid(b, (x + 1.02 * k * s, y + .55 * k, z - .6 * k), (2.5 * k, .24 * k, .2 * k), 'line', (0, 0, -33 * s)); m.mid(b, (x + 1.35 * k * s, y - .9 * k, z - .58 * k), (1.7 * k, .16 * k, .14 * k), 'line', (0, 0, 33 * s))
    m.mid(b, (x, y - .1 * k, z - .75 * k), (1.25 * k, 1.25 * k, .5 * k), 'wax', (0, 0, 20)); m.mid(b, (x, y - .1 * k, z - .72 * k), (1.65 * k, .85 * k, .4 * k), 'wax', (0, 0, 8)); m.mid(b, (x, y - .1 * k, z - .98 * k), (.6 * k, .6 * k, .2 * k), 'wax2', (0, 0, 45)); return b

# ---------- three owls on one body: tawny, snowy, barn
def owl_mats(body, breast, face, wing, tip, eye, pupil='0a0a0c 15151a', streak='2c1f14 4a3521', bar=.16, glow=.2):
    return {'body': Mat(body, lambda c: bar * np.where(np.sin(c.P[:, 1] * 2.6 + 1.2 * np.sin(c.P[:, 0] * 2)) > .55, -1, .12) + .12 * (fbm(c.P, 2, 3) - .5)), 'breast': Mat(breast, lambda c: .1 * (fbm(c.P, 2, 5) - .5) - .08 * c.v), 'face': Mat(face, lambda c: .12 * (.5 - c.v)), 'edge': Mat(tip, plain()), 'wing': Mat(wing, lambda c: bar * np.where(np.sin(c.P[:, 2] * 2.1 + c.P[:, 0] * .8) > .4, -.9, .2)), 'plume': Mat(wing, lambda c: bar * 1.4 * np.where((c.y.astype(int) % 3) == 1, -1, .25) - .06 * c.v), 'tipf': Mat(tip, plain()), 'streak': Mat(streak, plain()), 'eye': Mat(eye, plain(.1), glow=glow, ao=0), 'pupil': Mat(pupil, plain(-.2), ao=0), 'shine': SHINE, 'beak': Mat('4a3c20 8a7038 c4a458', lambda c: .3 * (.5 - c.v)), 'claw': Mat('8a7040 b89a58 dcc484', plain()), 'talon': Mat('1a1612 38302a', plain()), 'lid': Mat(face, plain(-.25)),
            'paper': Mat('c4b48c e4d8b4 f8f0d4', plain(.1)), 'line': Mat('8a7850 a89468', plain()), 'wax': Mat('7a1418 a82226 d0403a', plain(.05)), 'wax2': Mat('d0403a f08070', plain(.1))}
def owl():
    m = Sculpt('owl', (128, 128), owl_mats('3a2918 5a4128 80603e a68658 c8aa7c', '9a7c54 c4a67a e4cda4 f6e8c8', 'a88458 ccae80 ecd8b0', '2e2014 4c3622 6e5236 987650', '241810 3a281a', 'c07c10 f4b430 ffe080'))
    m.skins = {'owl_2': owl_mats('b4bec8 d8dee4 eef2f5 fbfdfe ffffff', 'dce2e8 f2f5f8 ffffff', 'e4eaee f8fafb ffffff', 'a4b0bc d0d8e0 f0f4f7 ffffff', '7a8490 b0bac4', 'c89810 f8d430 fff4a0', streak='5a6470 7e8894', bar=.22), 'owl_3': owl_mats('8a5e28 b4823c d6a656 ecc886 f8e2b4', 'e0d0b0 f4eada fffaf0', 'e4dcd0 fbf7f0 ffffff', '80562a ac7a3c d2a256 ecc88a', '6e4a24 9a7040', '1c120e 2c1e18', streak='8a6a44 ac8a5c', bar=.1, glow=0)}
    m.apart = {k: tuple(h) for k, h in CAST['owl']}; m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 3, .2)); r = np.random.default_rng(4)
    loft(m, b, [(0, .9, 1.5, 2.2, 2), (0, 2, 1.1, 3.9, 3.3), (0, 3.4, .7, 4.9, 4.2), (0, 4.9, .3, 5, 4.3), (0, 6.2, 0, 4.2, 3.8), (0, 7, -.1, 3.4, 3.2)], 'body', over=.5, round_=.76)
    plates(m, b, (0, 0, .35), (2.35, 2.3), [(1.9, .82), (3, .97), (4.1, 1.02), (5.2, .98), (6.1, .84)], (1.05, 1.5), ('breast',) * 5, 150, -10, .4)
    for y, k, n in ((2.4, .92, 3), (3.5, 1.04, 4), (4.6, 1.06, 4), (5.6, .96, 3)):      # short upright streaks
        for i in range(n): a = (-46 + 92 * (i + .5 * (n % 2)) / n + 10); q = math.radians(a); m.mid(b, (-2.45 * k * math.sin(q), y, .3 - 2.5 * k * math.cos(q)), (.34, .95, .3), 'streak', (-10, a, 0))
    h = m.bone('head', b, (0, 6.6, -.1)); loft(m, h, [(0, 6.2, -.1, 3.6, 3.4), (0, 7, -.2, 5, 4), (0, 8, -.2, 5.3, 4.1), (0, 9, -.1, 4.7, 3.7), (0, 9.8, .1, 3.5, 2.9), (0, 10.3, .2, 2, 1.7)], 'body', over=.3, round_=.8)
    F = -2.3; m.mid(h, (0, 7.9, F + .15), (4.2, 3.4, .5), 'face'); m.mid(h, (0, 9.1, F - .1), (.7, 1.6, .7), 'body', (-8, 0, 0)); jaw = m.bone('jaw', h, (0, 7.1, F)); m.mid(jaw, (0, 6.95, F - .3), (.5, .5, .7), 'beak', (16, 0, 0)); m.mid(h, (0, 7.75, F - .45), (.8, .9, .9), 'beak', (20, 0, 0)); m.mid(h, (0, 7.2, F - .85), (.5, .9, .5), 'beak', (-6, 0, 0))
    d = m.bone('disc', h, (0, 8, F)); t = m.bone('tufts', h, (0, 9.6, -.6)); hb = m.bone('heart', h, (0, 8, F))
    for q, s in S:
        ring(m, d, (1.22 * s, 8, F - .25), 1.5, 12, (.82, .28, .6), 'edge'); [m.mid(d, (1.22 * s + .95 * math.sin(a), 8 + .95 * math.cos(a), F - .14), (.3, .8, .2), 'face', (0, 0, -math.degrees(a))) for a in np.arange(6) * TAU / 6 + .4]
        m.limb(t, (1.7 * s, 9.5, -1), (2.7 * s, 11.6, -.7), (1.2, .9), (.5, .5), 'body', 2); m.limb(t, (1.5 * s, 9.6, -1.3), (2.3 * s, 11, -1.2), (.6, .5), (.3, .3), 'streak', 1)
        pts = [(0, 9.3), (.7, 10), (1.6, 10), (2.4, 9.3), (2.5, 8.2), (2, 7), (1.1, 6.1), (0, 5.7)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): m.limb(hb, (x0 * s, y0, F - .35), (x1 * s, y1, F - .35), (.5, .8), (.5, .8), 'edge', 1, over=.2)
        m.mid(h, (1.2 * s, 8, F - .1), (1.5, 1.5, .3), 'eye'); m.mid(h, (1.2 * s, 8, F - .2), (.8, .85, .3), 'pupil'); m.mid(h, (1.2 * s - .3, 8.32, F - .3), (.35, .35, .2), 'shine')
        g = m.bone('thigh' + q, b, (1 * s, 1.8, .2)); m.mid(g, (1 * s, 1.5, 0), (1.5, 1.7, 1.6), 'breast'); m.mid(g, (1 * s, .6, -.1), (.7, .9, .7), 'claw')
        for x, l in ((-.55, 1.1), (0, 1.35), (.55, 1.1)): m.mid(g, (1 * s + x, .22, -.3 - l / 2), (.4, .42, l), 'claw', (0, x * -24, 0)); m.mid(g, (1 * s + x * 1.35, .16, -.4 - l), (.24, .3, .5), 'talon', (14, 0, 0))
        m.mid(g, (1 * s, .2, .6), (.4, .4, .8), 'claw')
        z = m.bone('rest' + q, b, (2.3 * s, 6, 0)); loft(m, z, [(2.35 * s, 6.2, -.9, 1, 1.6), (2.65 * s, 5.2, -.1, 1.3, 2.9), (2.6 * s, 3.8, .7, 1.2, 2.7), (2.2 * s, 2.6, 1.5, .9, 1.7)], 'wing', over=.3)
        for i, (l, y, zz) in enumerate(((4.6, 4.6, .6), (4.4, 3.9, .7), (3.9, 3.3, .6), (3.2, 2.8, .4))): quill(m, z, (2.75 * s - .12 * i * s, y, zz), l, .95, 'plume', -9 * s, -46 + 5 * i, 80 * s, .4, .7, 'tipf')
        w = m.bone('wing' + q, b, (2 * s, 5.9, 0)); m.limb(w, (1.8 * s, 5.9, -.5), (5.6 * s, 6, -.7), (1.3, 1.6), (1, 1.3), 'wing', 2); [m.mid(w, ((2.6 + 1.05 * i) * s, 5.9, .5), (1.15, .6, 1.9), 'wing', (4, 3 * i * s, 0)) for i in range(4)]
        [quill(m, w, ((2.4 + 1.05 * i) * s, 5.75, .8), 3.5 + .12 * i, 1.15, 'plume', (2 + 4 * i) * s, 2, 4 * s, .4, .8, 'tipf') for i in range(4)]
        f = m.bone('fore' + q, w, (5.6 * s, 6, -.4)); m.limb(f, (5.4 * s, 6, -.7), (8.6 * s, 6, -.3), (.9, 1.2), (.6, .8), 'wing', 2); [m.mid(f, ((6.1 + .95 * i) * s, 5.95, .3 + .1 * i), (1.1, .5, 1.6), 'wing', (4, (12 + 9 * i) * s, 0)) for i in range(3)]
        for i, (l, a) in enumerate(((4, 20), (4.6, 33), (5, 47), (4.7, 61), (3.8, 76))): quill(m, f, ((5.9 + .68 * i) * s, 5.85 + .03 * i, .2), l, 1.05 - .06 * i, 'plume', a * s, 1, 4 * s, .42 - .03 * i, .6, 'tipf')
    lids(m, h, 1.2, 8, F - .2, (1.6, 1.6, .5), 'lid', rest=.16)
    tl = m.bone('tail', b, (0, 2.2, 2)); [quill(m, tl, (.35 * k, 2.1 - .1 * abs(k), 1.8), 3.8 - .28 * abs(k), 1., 'plume', 12 * k, -52, 3 * k, .4, .8, 'tipf') for k in (-2, -1, 1, 2, 0)]
    envelope(m, 'letter_foot', 'thigh_r', (-1, .2, 0), (-1, -1.5, -.4), (-12, 0, 24)); envelope(m, 'letter_beak', h, (0, 6.9, F - .9), (.4, 5.5, F - 1.3), (-10, 0, -9), .9)
    sit = {'wing_r': AWAY, 'wing_l': AWAY, 'letter_foot': AWAY}; air = {'rest_r': AWAY, 'rest_l': AWAY, 'letter_beak': AWAY}
    flap = lambda L, a, m0: {**{'wing' + q: rot(wave(12, L, lambda p, s=s: (0, 0, s * (m0 + a * math.sin(p))))) for q, s in S}, **{'fore' + q: rot(wave(12, L, lambda p, s=s: (0, 0, s * (a * .7 * math.sin(p - 1))))) for q, s in S}}
    A = {'idle': anim(6, {**sit, 'head': rot({0: (0, 0, 0), .8: (0, 0, 0), 1.1: (0, 80, 0, 'easeInOutSine'), 1.8: (0, 80, 0), 2.6: (0, 235, 0, 'easeInOutSine'), 3.4: (0, 235, 0), 3.7: (0, 0, 0, 'easeInOutSine'), 4.4: (0, 0, 24, 'easeInOutSine'), 5.2: (0, 0, 24), 5.5: (0, 0, 0), 6: (0, 0, 0)}), 'body': {'scale': wave(12, 6, lambda p: (1 + .015 * math.sin(3 * p),) * 3)}, 'tail': rot({0: (0, 0, 0), 5.5: (0, 0, 0), 5.65: (-8, 0, 0), 5.8: (0, 0, 0), 6: (0, 0, 0)})}),
         'walk': anim(.4, {**sit, 'body': {'position': wave(8, .4, lambda p: (0, .9 * abs(math.sin(p)), 0)), 'rotation': swing(0, 0, 6, L=.4)}, 'thigh_r': rot(swing(24, 0, 0, L=.4)), 'thigh_l': rot(swing(-24, 0, 0, L=.4))}),
         'fly': anim(.42, {**air, **flap(.42, 44, 6), 'body': {'rotation': {0.: (48, 0, 0)}, 'position': wave(8, .42, lambda p: (0, -.6 * math.sin(p), 0))}, 'head': rot(still((-44, 0, 0))['rotation']), 'thigh_r': rot(still((30, 0, 0))['rotation']), 'thigh_l': rot(still((52, 0, 0))['rotation']), 'tail': rot(still((40, 0, 0))['rotation']), 'letter_foot': rot(swing(7, 0, 5, L=.42, mid=(-52, 0, 0)))}),
         'glide': anim(2, {**air, **{'wing' + q: rot(swing(0, 0, 3 * s, L=2, mid=(0, 0, 8 * s))) for q, s in S}, **{'fore' + q: rot(swing(0, 0, 3 * s, 1, L=2, mid=(0, 0, 5 * s))) for q, s in S}, 'body': {'rotation': swing(0, 0, 5, L=2, mid=(60, 0, 0))}, 'head': rot(still((-54, 0, 0))['rotation']), 'thigh_r': rot(still((26, 0, 0))['rotation']), 'thigh_l': rot(still((56, 0, 0))['rotation']), 'tail': rot(still((44, 0, 0))['rotation']), 'letter_foot': rot(swing(4, 0, 5, L=2, mid=(-60, 0, 0)))}),
         'ruffle': anim(1, {**sit, 'jaw': rot({0: (0, 0, 0), .15: (26, 0, 0), .4: (8, 0, 0), .55: (26, 0, 0), .85: (0, 0, 0), 1: (0, 0, 0)}), 'rest_r': rot({0: (0, 0, 0), .2: (0, 0, -16), .7: (0, 0, -14), 1: (0, 0, 0)}), 'rest_l': rot({0: (0, 0, 0), .2: (0, 0, 16), .7: (0, 0, 14), 1: (0, 0, 0)}), 'body': {'scale': {0: (1, 1, 1), .2: (1.2, 1.06, 1.2), .7: (1.2, 1.06, 1.2), 1: (1, 1, 1)}, 'rotation': wave(16, 1, lambda p: (0, 8 * math.sin(6 * p), 0))}}, loop=False), 'blink': blink(m, 2.2)}
    return m, A, (2, 1.2, .4)

def phoenix():
    tipd = lambda c: .55 * (c.v - .4) + .08 * np.sin(c.y * 1.7); red = lambda c: .12 * (fbm(c.P, 3, 3) - .5)
    M = {'red': Mat('4a0a10 6e1012 a01c14 cc301a e84e24', red), 'dark': Mat('4a0a10 6a1014 8e1816 ac2618', tipd), 'scarlet': Mat('8e1816 b82418 de3e1e f25c2a', tipd), 'orange': Mat('b8301a e05a20 f58a2a ffb040', tipd, glow=.12), 'gold': Mat('c0701a e89c26 ffc848 ffe894', tipd, glow=.3), 'pale': Mat('e8a030 ffd060 fff0b0', plain(.1), glow=.45), 'plume': Mat('8e1816 c42a18 ea5a22 f8942c ffc848', lambda c: .5 * (c.P[:, 2] - 6) / 30 - .18 + .1 * np.sin(c.y * 1.6), glow=.2), 'spot': glowing('7a2ab0 b050e0', .5), 'spot2': glowing('ffe070 fffac8', .9), 'shaft': Mat('ffd060 fff0b0', plain(.2), glow=.4),
         'eye': Mat('120608 241014', plain(), ao=0), 'iris': glowing('e08a18 ffc040', .5), 'shine': SHINE, 'beak': Mat('9a7018 d0a430 f8dc78', lambda c: .3 * (.5 - c.v)), 'claw': Mat('9a7018 d0a430 f8dc78', plain()), 'talon': Mat('241a10 4a3a22', plain()), 'lid': Mat('6e1012 a01c14', plain())}
    m = Sculpt('phoenix', (256, 128), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 7, 0))
    loft(m, b, [(0, 10.6, -3.2, 3.8, 4), (0, 9.4, -2.2, 5.4, 6), (0, 8.2, .2, 5.9, 6.3), (0, 7.2, 2.8, 4.9, 5), (0, 6.6, 5.2, 3, 3.2)], 'red', over=.8); m.mid(b, (0, 7.2, -3), (4.6, 4.6, 3), 'red', (28, 0, 0))
    plates(m, b, (0, 0, -.8), (2.7, 3.7), [(5.6, .8), (6.7, .98), (7.8, 1.07), (8.9, 1.08), (10, .98)], (1.3, 1.7), ('scarlet', 'orange', 'gold', 'gold', 'orange'), 170, -16, .55)
    n = m.bone('neck', b, (0, 10.6, -2.6)); loft(m, n, [(0, 9.8, -2.4, 4.2, 4.4), (0, 11.8, -3.1, 3.2, 3.3), (0, 13.6, -3.3, 2.5, 2.6), (0, 15, -3.3, 2.5, 2.7)], 'red', over=.5); plates(m, n, (0, 0, -2.7), (1.7, 1.75), [(10.8, 1.2), (12.1, .98), (13.4, .84)], (1.05, 1.7), ('gold', 'gold', 'orange'), 190, -10, .45)
    h = m.bone('head', n, (0, 14.4, -3.2)); loft(m, h, [(0, 15.6, -1.4, 1.9, 1.9), (0, 15.8, -2.4, 3.1, 3), (0, 15.7, -4, 3, 2.9), (0, 15.4, -5.2, 2, 2)], 'red', over=.3); m.mid(h, (0, 14.9, -4.2), (2.4, 1.1, 2.2), 'gold'); jaw = m.bone('jaw', h, (0, 14.9, -5)); m.mid(jaw, (0, 14.7, -5.9), (.9, .5, 1.7), 'beak', (4, 0, 0)); m.mid(h, (0, 15.4, -5.9), (1.2, 1, 1.7), 'beak', (12, 0, 0)); m.mid(h, (0, 15.1, -7), (.9, 1, .9), 'beak', (26, 0, 0)); m.mid(h, (0, 14.5, -7.4), (.5, .8, .5), 'beak')
    lids(m, h, 1.5, 16, -4, (1.1, 1.1, .3), 'lid', side=True, rest=.24)
    for k in range(5): z0 = -4 + .7 * k; c = m.bone(f'crest{k}', h, (0, 16.9, z0)); x = (0, .5, -.5, .35, 0)[k]; quill(m, c, (x, 16.8, z0), 3.4 + .55 * k, .75, 'orange' if k % 2 else 'gold', x * 26, 52 - 9 * k, 0, .5, .6, 'pale'); m.mid(c, (x + math.sin(math.radians(x * 26)) * (3.4 + .55 * k), 16.8 + math.sin(math.radians(52 - 9 * k)) * (3.4 + .55 * k), z0 + math.cos(math.radians(52 - 9 * k)) * (3.4 + .55 * k)), (.8, .8, .8), 'spot2', (45, 0, 45))
    t0 = m.bone('tail0', b, (0, 7, 5)); [quill(m, t0, (.6 * k, 7.2 - .2 * abs(k), 4.6), 6.4 - .6 * abs(k), 1.5, 'orange' if k % 2 else 'scarlet', 13 * k, -4 + 2 * abs(k), 10 * k, .6, .75, 'gold') for k in (-2, -1, 1, 2, 0)]
    T = []
    for k in range(5):                                 # five long plumes, four links each; the end carries an eye
        a = (-17, -9, 0, 9, 17)[k]; r = math.radians(a); d = np.array((math.sin(r), (-.02, .06, .13, .06, -.02)[k], math.cos(r))); d /= np.linalg.norm(d); p, q = t0, np.array((.55 * (k - 2), 7 + .25 * (2 - abs(k - 2)), 5.)); ln = np.array((7, 7.4, 7.2, 5)) * (1 - .1 * abs(k - 2)); up = math.degrees(math.asin(d[1]))
        for i in range(4):
            p = m.bone(f'tail{"ABCD"[i]}{k}', p, q); T.append((p, k, i)); w = (.9, 1.2, 1.5, 1.3)[i]; m.limb(p, q, q + d * ln[i], .45, .4, 'shaft', 1); e = np.cross(d, (0, 1, 0)); e /= np.linalg.norm(e)
            for j in range(3): c = q + d * ln[i] * (j + .5) / 3; [m.box(p, (c[0] + (0 if s < 0 else -w * 1.1) if False else c[0] - w / 2 + s * w * .5, c[1] - .28, c[2] - ln[i] / 6 - .2), (w, .55, ln[i] / 3 + .7), 'plume', (up, a - 13 * s, 12 * s), tuple(c)) for s in (-1, 1)]
            q = q + d * ln[i]
        c = q + d * 1.2; m.mid(p, c, (3.2, .8, 3.2), 'gold', (up, a + 45, 0)); m.mid(p, c + np.array((0, .1, 0)), (2.2, .9, 2.2), 'spot', (up, a + 45, 0)); m.mid(p, c + np.array((0, .15, 0)), (1.1, 1, 1.1), 'spot2', (up, a + 45, 0)); m.mid(p, c + d * 2.4, (.8, .6, 1.8), 'pale', (up, a, 0))
    for q, s in S:
        [m.mid(h, (1.5 * s, 16, -4), z, mt) for z, mt in (((.3, 1.1, 1.1), 'iris'), ((.4, .65, .65), 'eye'))]; m.mid(h, (1.68 * s, 16.2, -4.2), (.2, .3, .3), 'shine')
        w = m.bone('wing' + q, b, (2.4 * s, 10, -1)); m.limb(w, (2.2 * s, 10, -1.8), (9.4 * s, 10.2, -2.2), (1.7, 2.2), (1.3, 1.8), 'red', 2)
        rows = (('dark', 9.95, -.9, 2.4, 6, 1.4), ('scarlet', 9.8, .5, 3, 5, 1.6), ('orange', 9.6, 2.2, 3.4, 5, 1.6))
        for j, (mt, y, z, l, c_, wd) in enumerate(rows): [m.box(w, ((2.6 + (i + .5) * 7.2 / c_) * s - wd / 2, y - .3, z - .6), (wd, .6, l), mt, (3 + j, 4 * i * s / c_ * 3, 0), ((2.6 + (i + .5) * 7.2 / c_) * s, y, z - .6)) for i in range(c_)]
        [quill(m, w, ((3.1 + 1.45 * i) * s, 9.4, 3), 3.6 + .35 * i, 1.55, 'orange', (3 + 3 * i) * s, 2, 0, .5, .8, 'gold') for i in range(5)]
        f = m.bone('fore' + q, w, (9.4 * s, 10.2, -1.6)); m.limb(f, (9.2 * s, 10.2, -2.2), (15.4 * s, 10.2, -1.4), (1.2, 1.7), (.7, 1), 'red', 2)
        for j, (mt, y, z, l) in enumerate((('dark', 10.1, -1, 2), ('scarlet', 9.95, .1, 2.6))): [m.box(f, ((9.9 + 1.3 * i) * s - .75, y - .27, z - .5), (1.5, .55, l), mt, (3, (6 + 9 * i) * s, 0), ((9.9 + 1.3 * i) * s, y, z - .5)) for i in range(4)]
        for i, (l, a) in enumerate(((7.6, 12), (8.6, 24), (9.4, 36), (9.6, 49), (8.8, 62), (7, 76))): quill(m, f, ((9.9 + 1.05 * i) * s, 9.75 + .04 * i, -.2), l, 1.45 - .1 * i, 'orange', a * s, 1.5, 0, .5 - .03 * i, .62, 'gold')
        z = m.bone('rest' + q, b, (2.4 * s, 10, -2)); loft(m, z, [(2.5 * s, 10.4, -3.4, 1.4, 2.2), (3.1 * s, 9.6, -1.6, 1.8, 4.2), (3.2 * s, 8.5, 1.2, 1.6, 4), (2.8 * s, 7.4, 3.8, 1.2, 2.6)], 'dark', over=.4)
        for j, (mt, y0, z0, n_, l) in enumerate((('scarlet', 10.6, -1.6, 4, 3), ('orange', 9.8, .6, 4, 3.4), ('gold', 8.7, 3, 3, 3.6))): [quill(m, z, ((3.95 - .06 * i) * s, y0 - 1.15 * i - .1 * j, z0 - .25 * i), l, 1.25, mt, -2 * s, -20 - 2 * i, 86 * s, .5, .75) for i in range(n_)]
        for i in range(4): quill(m, z, ((3.5 - .12 * i) * s, 8.2 - .55 * i, 3.4), 6.6 - .8 * i, 1.1, 'orange', -8 * s, -18 - 3 * i, 84 * s, .45, .7, 'gold')
        g = m.bone('thigh' + q, b, (1.3 * s, 5.8, .4)); m.limb(g, (1.3 * s, 6.2, .3), (1.3 * s, 3, .5), 2.4, 1.3, 'scarlet', 2); sh = m.bone('shin' + q, g, (1.3 * s, 3, .5)); m.limb(sh, (1.3 * s, 3.1, .5), (1.3 * s, .4, .1), .75, .65, 'claw', 2)
        for x, l in ((-.7, 1.5), (0, 1.9), (.7, 1.5)): m.mid(sh, (1.3 * s + x, .28, -.1 - l / 2), (.5, .55, l), 'claw', (0, -x * 22, 0)); m.mid(sh, (1.3 * s + x * 1.35, .22, -.2 - l), (.3, .4, .8), 'talon', (14, 0, 0))
        m.mid(sh, (1.3 * s, .28, .9), (.5, .55, 1.4), 'claw')
    sit = {'wing_r': AWAY, 'wing_l': AWAY}; air = {'rest_r': AWAY, 'rest_l': AWAY}; C = range(5)
    trail = lambda L, a, side, mid=(0, 0, 0, 0), n=8: {b_: rot(wave(n, L, lambda p, i=i, k=k: (a * (.5 + .3 * i) * math.sin(p - .9 * i - .25 * k) + mid[i], side * math.sin(p - .9 * i + k), 0))) for b_, k, i in T}
    hang = (-10, -7, 5, 16); low = {'tail0': (-5, 0, 0)}
    A = {'idle': anim(6, {**sit, **trail(6, 2, 2, hang), 'neck': rot(swing(3, 0, 0, L=6)), 'head': rot({0: (0, 0, 0), 1: (0, 24, 0, 'easeInOutSine'), 2.2: (0, 24, 12), 3: (0, -30, 0, 'easeInOutSine'), 4.6: (0, -30, -8), 5.4: (0, 0, 0, 'easeInOutSine'), 6: (0, 0, 0)}), **{f'crest{i}': rot({0: (0, 0, 0), 3.2: (0, 0, 0), 3.4: (-22 + 3 * i, 0, 0), 4.4: (-16 + 2 * i, 0, 0), 5: (0, 0, 0), 6: (0, 0, 0)}) for i in C}, 'body': {'scale': wave(12, 6, lambda p: (1 + .014 * math.sin(2 * p),) * 3)}}, base=low),
         'sing': anim(3, {**sit, **trail(3, 3, 3, hang), 'neck': rot(swing(8, 6, 0, L=3, mid=(-12, 0, 0))), 'head': rot(swing(-7, 10, 0, 1, L=3, cycles=2, mid=(-20, 0, 0))), 'jaw': rot(wave(24, 3, lambda p: (15 + 10 * math.sin(4 * p) * math.cos(p), 0, 0))), **{f'crest{i}': rot(swing(4, 0, 0, i, L=3, mid=(-24 + 3 * i, 0, 0))) for i in C}, 'rest_r': rot(swing(0, 0, 5, L=3, mid=(0, 0, -9))), 'rest_l': rot(swing(0, 0, -5, L=3, mid=(0, 0, 9)))}, base=low),
         'fly': anim(.8, {**air, **trail(.8, 7, 3), **{'wing' + q: rot(wave(12, .8, lambda p, s=s: (0, 0, s * (8 + 42 * math.sin(p))))) for q, s in S}, **{'fore' + q: rot(wave(12, .8, lambda p, s=s: (0, 0, s * 30 * math.sin(p - 1.1)))) for q, s in S}, 'body': {'rotation': {0.: (14, 0, 0)}, 'position': wave(8, .8, lambda p: (0, -1.2 * math.sin(p), 0))}, 'neck': rot(still((40, 0, 0))['rotation']), 'head': rot(still((-46, 0, 0))['rotation']), 'tail0': rot(swing(5, 0, 0, L=.8, mid=(-24, 0, 0))), **{f'crest{i}': rot(swing(4, 0, 0, i, L=.8, mid=(20 - 4 * i, 0, 0))) for i in C}, **{'thigh' + q: rot(still((58, 0, 0))['rotation']) for q, _ in S}, **{'shin' + q: rot(still((34, 0, 0))['rotation']) for q, _ in S}}),
         'tears': anim(2.6, {**sit, **trail(2.6, 1, 1, hang), 'neck': rot({0: (0, 0, 0), .7: (56, 0, 0, 'easeInOutSine'), 1.9: (56, 0, 0), 2.6: (0, 0, 0, 'easeInOutSine')}), 'head': rot({0: (0, 0, 0), .7: (6, 14, 0), 1.9: (6, 14, 0), 2.6: (0, 0, 0)}), **{'lid' + q: {'scale': {0: (1, 1, 1), .7: (1, 3.4, 1), 1.9: (1, 3.4, 1), 2.6: (1, 1, 1)}} for q, _ in S}}, loop=False, base=low), 'blink': blink(m, 1.2)}
    return m, A, (5, 2, .8)

MODELS = {'owl': owl, 'phoenix': phoenix}
SHOTS = {'owl': [('idle', 0, 25, 6), ('idle', 0, 90, 6), ('idle', 0, 150, 10), ('fly', .1, 40, 20), ('glide', 0, 20, 40)], 'phoenix': [('idle', 0, 30, 6), ('idle', 0, 90, 4), ('sing', 1, 30, 4), ('fly', .2, 40, 20), ('fly', .6, 150, 24)]}
CAST = {'owl': [('owl', {'heart': None, 'letter_foot': None, 'letter_beak': None}), ('owl_2', {'heart': None, 'tufts': None, 'letter_foot': None}), ('owl_3', {'disc': None, 'tufts': None, 'letter_foot': None})]}
