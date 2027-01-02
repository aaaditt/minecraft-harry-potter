"""Thestral, unicorn and centaur: three horses that must never look like the same horse."""
from kit import *

# ---------- thestral: a horse of bones under a tent of leather wings
def membrane(c):
    """The skin between two fingers: dark along the bones, thin and lighter in the middle, a few veins, a torn lower edge."""
    d = np.abs(c.u - .5) * 2; j = noise(np.stack([c.x, c.x * 0, c.P[:, 0] * .05], 1), 2.2, 4); sag = .10 * (1 - d ** 2) + .16 * np.clip(j - .45, 0, 1) * (1 - d); vein = np.abs(np.sin((c.u - .5) * 9 * (.35 + .65 * c.v) + .8 * noise(c.P, 6, 9))) < .13
    return .22 * (1 - d) ** .8 - .16 * d ** 4 + .1 * c.v - .12 * (vein & (c.v > .12)), np.where(c.v > 1 - sag, 0, 1)
FING = [(18, 34), (48, 33), (78, 29), (104, 22)]
def thestral():
    M = {'hide': Mat('08080b 101014 17161b 201f26 2b2932 3a343c 4b4550', skin(.18, 6)), 'rib': Mat('0c0b0f 17151a 26232b 3a343c 544c56 716874', skin(.2, 3)), 'web': Mat('0d0b10 17131a 221c25 2f2731 40343f 55454f', membrane), 'bone': Mat('0f0e12 1c1a20 2c2830 433c46 5d545f', skin(.2, 3)),
         'eye': Mat('8f9290 b8bab4 dcdcd4 f4f4ee', plain(.2), glow=.55, ao=0), 'ring': Mat('6a6e70 868a8a', plain(), glow=.25, ao=0), 'shine': SHINE, 'hoof': Mat('0a0a0c 141417 222228 34343c', skin(.1)), 'claw': Mat('1a181c 38343a 6a6468 98928f', plain()), 'mane': Mat('060608 0d0d11 16161c 22222a 30303a', hairs(.16, 1.6)), 'beak': Mat('0d0c0f 1a181d 2c2930 454048 676068', skin(.12))}
    m = Sculpt('thestral', (256, 256), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 27, 0)); r = np.random.default_rng(3)
    # trunk: a thin barrel, ribs and a row of vertebrae on it
    m.box(b, (-3.6, 21.5, -11), (7.2, 9.5, 12), 'hide'); m.box(b, (-2.8, 24, 0), (5.6, 6.6, 9), 'hide'); m.box(b, (-4, 23.5, 7), (8, 7.8, 6.5), 'hide', (-6, 0, 0)); m.mid(b, (0, 24.5, -11.6), (6.2, 8.4, 4), 'hide', (14, 0, 0))
    for i in range(6): z = -9.6 + i * 2; m.box(b, (-4.3 + .12 * i, 21.6 + .55 * i, z), (8.6 - .24 * i, 8.6 - .6 * i, .9), 'rib', (-10, 0, 0))
    for i in range(12): m.mid(b, (0, 31.4 - .02 * (i - 3) ** 2 + (.5 if i > 9 else 0), -10.4 + i * 2.05), (1.8, 2 + .5 * (i % 2), 1.2), 'rib', (-18, 0, 0))
    for _, s in S: m.mid(b, (3.9 * s, 28.4, 9), (1.6, 5, 5), 'rib', (0, 0, -10 * s)); m.mid(b, (3.5 * s, 28, -8.5), (1.4, 7, 3.4), 'rib', (14, 0, -6 * s))
    # neck and the dragon-like head
    n = m.bone('neck', b, (0, 29, -11)); m.limb(n, (0, 27, -10.5), (0, 36.5, -17), (4.4, 7.4), (3.2, 5), 'hide', 3); [m.mid(n, (0, 31.2 + i * 1.95, -10.2 - i * 1.7), (1.5, 1.9, 1.9), 'rib', (35, 0, 0)) for i in range(5)]
    h = m.bone('head', n, (0, 37, -17)); m.mid(h, (0, 38, -18.6), (5, 5.4, 5.6), 'hide'); m.box(h, (-1.9, 35.4, -27), (3.8, 3.8, 7.4), 'hide', (10, 0, 0)); m.mid(h, (0, 35.1, -27.4), (3, 3, 3), 'beak', (28, 0, 0)); m.mid(h, (0, 39.6, -21.6), (4.2, 1.2, 4), 'rib', (16, 0, 0))
    for _, s in S: m.mid(h, (1.2 * s, 36.2, -28.4), (.5, .7, .7), 'claw'); m.mid(h, (2.2 * s, 37.6, -23.4), (.9, 2, 5), 'rib', (12, 0, 0))
    eyes(m, h, 2.5, 38.8, -20.2, (2, 1.9, .5), side=True, shine=False); [m.mid(h, (2.62 * s, 38.8, -20.2), (.5, .95, 1), 'ring') for _, s in S]; [m.mid(h, (2.7 * s, 38.8, -20.2), (.5, .4, .44), 'eye') for _, s in S]; lids(m, h, 2.55, 38.8, -20.2, (1.9, 1.8, .7), 'hide', side=True, rest=.26); jw = m.bone('jaw', h, (0, 35.6, -19.5)); m.box(jw, (-1.5, 33.2, -26.4), (3, 1.7, 7.6), 'hide', (6, 0, 0)); m.mid(jw, (0, 33.4, -26.4), (2.2, 1.5, 1.6), 'beak', (6, 0, 0))
    for q, s in S: e = m.bone('ear' + q, h, (1.8 * s, 40.5, -17.4)); m.mid(e, (2.3 * s, 42.2, -17), (1.5, 4.2, 1), 'hide', (-14, 0, 14 * s))
    for i in range(8): strip(m, n, (.35 * (-1) ** i, 31.4 + i * 1.3, -9.2 - i * 1.0), 5 + 1.4 * ((i * 3) % 4) / 2, 2, 'mane', (-24 - 5 * (i % 3), 90 + 12 * (-1) ** i, 5 * (-1) ** i), .7, .45)      # wisps, not a full mane
    # legs: joints wider than the bones between them
    for q, s, x, z in (('_fr', -1, 2.8, -9), ('_fl', 1, 2.8, -9)):
        leg(m, b, q, (x * s, 24, z), (x * s, 13, z + .6), (x * s, 3.4, z), ((2.6, 4), 2, 1.7), 'hide', hoof((2.9, 2.6, 3.6))); m.mid('shin' + q, (x * s, 13, z + .2), (2.9, 3, 2.9), 'rib'); m.mid('foot' + q, (x * s, 3.8, z), (2.5, 1.9, 2.5), 'rib')
    for q, s, x, z in (('_br', -1, 3, 10), ('_bl', 1, 3, 10)):
        leg(m, b, q, (x * s, 26, z), (x * s, 14.5, z + 3.4), (x * s, 3.4, z + 1.4), ((3.2, 5.4), 2.2, 1.7), 'hide', hoof((2.9, 2.6, 3.6))); m.mid('shin' + q, (x * s, 14.8, z + 3.7), (2.8, 3.2, 3.2), 'rib'); m.mid('foot' + q, (x * s, 3.8, z + 1.4), (2.5, 1.9, 2.5), 'rib')
    t = tail(m, b, (0, 30, 13), (0, -2.2, 3.2), 4, 1.7, .9, 'rib'); [strip(m, t[3], (.7 * math.sin(a), 22.4 - .5 * (i % 2), 24.6 + .7 * math.cos(a)), 9.5 + 1.6 * (i % 3), 1.8, 'mane', (24 + 6 * math.cos(a), math.degrees(a), 7 * math.sin(a)), .8, .5) for i in range(6) for a in [TAU * i / 6]]
    bat_wing(m, b, (3, 31, -7), 13, 16, FING, bone='bone', thick=1.7)
    F = {}
    for q, s in S:                                    # shut like an umbrella: arm up and back, forearm down along the flank, fingers together
        F['wing' + q] = (0, -38 * s, -52 * s); F['fore' + q] = (0, -104 * s, 0)
        for i, (d, _) in enumerate(FING): F[f'finger{i}' + q] = (0, (d - 14 - i * 5) * s, 0)
    flick = lambda i: {0: (0, 0, 0), .9: (4, 0, 0), 1.0 + .06 * i: (6, 26 - 4 * i, 0, 'easeOutQuad'), 1.3 + .06 * i: (4, -20 + 3 * i, 0), 1.7 + .05 * i: (0, 0, 0, 'easeInOutSine'), 4: (0, 0, 0)}
    A = {'idle': anim(4, {'neck': rot(swing(3, 2, 0, L=4, mid=(4, 0, 0))), 'head': rot(swing(3, 5, 0, 1.5, L=4)), 'ear_r': rot({0: (0, 0, 0), 2.4: (0, 0, 0), 2.5: (0, 24, 0), 2.7: (0, 0, 0), 4: (0, 0, 0)}), 'body': {'scale': wave(6, 4, lambda p: (1 + .014 * math.sin(p), 1, 1))}, **{f'tail{i}': rot(flick(i)) for i in range(4)}}, base=F),
         'walk': anim(1.2, {**gait(1.2, WALK4, 22, 34, 24), 'body': {'position': wave(8, 1.2, lambda p: (0, .5 * math.sin(2 * p), 0))}, 'neck': rot(swing(4, 0, 0, L=1.2, cycles=2, mid=(8, 0, 0))), 'tail0': rot(swing(0, 9, 0, L=1.2)), 'tail2': rot(swing(0, 12, 0, 1, L=1.2))}, base=F),
         'run': anim(.6, {**gait(.6, RUN4, 42, 62, 34), 'body': {'position': wave(8, .6, lambda p: (0, 1.4 * math.sin(p), 0)), 'rotation': swing(5, 0, 0, 1, L=.6)}, 'neck': rot(swing(8, 0, 0, 2, L=.6, mid=(24, 0, 0))), 'tail0': rot(swing(8, 6, 0, L=.6, mid=(38, 0, 0)))}, base=F)}
    legs = {**{f'thigh{q}': (-32 if 'f' in q else 38, 0, 0) for q in WALK4}, **{f'shin{q}': (58 if 'f' in q else -34, 0, 0) for q in WALK4}, 'neck': (22, 0, 0), 'tail0': (34, 0, 0)}
    flap = lambda L, a, mid: {**{'wing' + q: rot(wave(10, L, lambda p, s=s: (6 * math.cos(p), 6 * s * math.cos(p), -s * (mid + a * math.sin(p))))) for q, s in S}, **{'fore' + q: rot(wave(10, L, lambda p, s=s: (0, -8 * s * (1 + math.cos(p)), -s * (a * .55 * math.sin(p - 1.0))))) for q, s in S}, 'body': {'position': wave(10, L, lambda p: (0, -2.2 * math.sin(p - .4), 0))}, 'tail1': rot(swing(6, 0, 0, L=L))}
    A['fly'] = anim(1.1, flap(1.1, 38, 10), base=legs); A['glide'] = anim(3, flap(3, 5, 8), base=legs)
    A['rear'] = anim(1.6, {'body': {'rotation': {0: (0, 0, 0), .5: (-34, 0, 0, 'easeOutCubic'), 1.1: (-30, 0, 0), 1.6: (0, 0, 0, 'easeInOutSine')}, 'position': {0: (0, 0, 0), .5: (0, 3, 4), 1.1: (0, 3, 4), 1.6: (0, 0, 0)}}, **{'wing' + q: rot({0: F['wing' + q], .5: (0, -8 * s, -34 * s, 'easeOutBack'), 1.1: (0, -8 * s, -20 * s), 1.6: F['wing' + q]}) for q, s in S}, **{'fore' + q: rot({0: F['fore' + q], .5: (0, -10 * s, 0), 1.1: (0, -10 * s, 0), 1.6: F['fore' + q]}) for q, s in S},
                      **{f'finger{i}' + q: rot({0: F[f'finger{i}' + q], .5: (0, 0, 0), 1.1: (0, 0, 0), 1.6: F[f'finger{i}' + q]}) for q, s in S for i in range(4)}, 'thigh_fr': rot({0: (0, 0, 0), .5: (-44, 0, 0), .8: (-20, 0, 0), 1.1: (-44, 0, 0), 1.6: (0, 0, 0)}), 'thigh_fl': rot({0: (0, 0, 0), .5: (-20, 0, 0), .8: (-44, 0, 0), 1.1: (-20, 0, 0), 1.6: (0, 0, 0)}), 'shin_fr': rot({0: (0, 0, 0), .5: (66, 0, 0), 1.6: (0, 0, 0)}), 'shin_fl': rot({0: (0, 0, 0), .5: (66, 0, 0), 1.6: (0, 0, 0)}), 'thigh_br': rot({0: (0, 0, 0), .5: (32, 0, 0), 1.1: (28, 0, 0), 1.6: (0, 0, 0)}), 'thigh_bl': rot({0: (0, 0, 0), .5: (32, 0, 0), 1.1: (28, 0, 0), 1.6: (0, 0, 0)})}, loop=False)
    A['eat'] = anim(2, {'neck': rot({0: (0, 0, 0), .5: (62, 0, 0, 'easeInOutSine'), 1.5: (62, 0, 0), 2: (0, 0, 0, 'easeInOutSine')}), 'head': rot({0: (0, 0, 0), .5: (-14, 0, 0), 2: (0, 0, 0)}), 'jaw': rot(swing(9, 0, 0, L=2, n=24, cycles=5, mid=(9, 0, 0)))}, loop=False, base=F)
    A['blink'] = blink(m, 1.3); return m, A, (6, 4, 1.5)

# ---------- unicorn: half deer, light in the coat
def unicorn():
    M = {'coat': Mat('9d98bc c0bad8 dcd6e4 f1ece6 fbf7ec fffdf6', lambda c: np.clip(.04 * (c.P[:, 1] - 20.5), -.16, .12) + .03, light=.9, ao=.62), 'mane': Mat('a3b0d2 c6d2e8 e2eaf4 ffffff', lambda c: .13 * np.sin(c.x * 2.7 + c.P[:, 2]) - .16 * c.v + .12), 'horn': Mat('c0a868 ecd898 fff2c4 fffdf0', plain(.24), glow=.7, ao=.3), 'groove': Mat('8f7440 b0935a', plain(), glow=.2), 'hoof': Mat('8a7a55 b39f6e d2c08d ebdfb5', plain(.04)), 'nose': Mat('9c8fae b9aabf d6c6cf', plain(.06), ao=.15),
         'eye': Mat('0e1534 1c2a60 3a52a0', lambda c: .3 * (c.v > .6) - .1, ao=0), 'shine': SHINE, 'ear': Mat('c9a9b4 dcc2c9 ecd9dc', plain()), 'lash': Mat('6d6890 8a84a8', plain())}
    m = Sculpt('unicorn', (256, 128), M); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 21, 0)); r = np.random.default_rng(9)
    loft(m, b, [(0, 22.3, -11.2, 4.6, 6), (0, 21.8, -8.8, 6.9, 8.8), (0, 21.6, -5.4, 7.2, 8.8), (0, 22.1, -2, 6.4, 7.4), (0, 22.5, 1.6, 5.9, 6.4), (0, 22.6, 5, 6.8, 7.2), (0, 22.4, 8, 7, 7.6), (0, 22.2, 10.4, 5.2, 5.6)], 'coat', over=.9, round_=.7)
    for _, s in S:
        m.limb(b, (2.2 * s, 25, -5.4), (2.3 * s, 18.4, -7.5), (2.9, 3), (2.7, 3.9), 'coat', 3); m.limb(b, (2.5 * s, 23.6, -6), (2.4 * s, 19.4, -7.4), (2.9, 2), (2.9, 2.2), 'coat', 2); m.limb(b, (2.2 * s, 25.2, 6), (2.4 * s, 19, 8.4), (2.9, 4), (2.9, 5.2), 'coat', 3); m.limb(b, (2.5 * s, 24, 6.8), (2.5 * s, 19.6, 8.4), (3, 2.4), (3, 3), 'coat', 2)      # shoulder and haunch run into the legs
    m.mid(b, (0, 25.9, -6), (2.4, 1.4, 5), 'coat', (10, 0, 0))
    n = m.bone('neck', b, (0, 23.5, -8.5)); loft(m, n, [(0, 22.6, -8.6, 5.4, 8), (0, 26, -10.2, 4.4, 6.6), (0, 29.4, -11.8, 3.6, 5.2), (0, 33, -13, 3.3, 4.4)], 'coat', over=.8, round_=.7)
    h = m.bone('head', n, (0, 32, -13)); loft(m, h, [(0, 33.4, -11.6, 3.2, 3.8), (0, 33.5, -13.8, 4.3, 5), (0, 32.8, -16.4, 3.8, 4.3), (0, 31.6, -18.8, 2.8, 3.1), (0, 30.8, -20.8, 2.6, 2.6)], 'coat', over=.6, round_=.72)
    m.mid(h, (0, 30.75, -21.4), (2.5, 2.3, 1), 'nose', (14, 0, 0)); [m.mid(h, (.8 * s, 31.2, -21.85), (.5, .6, .4), 'lash') for _, s in S]; j = m.bone('jaw', h, (0, 31.4, -15.4)); m.mid(j, (0, 29.8, -18.2), (2, 1.1, 5.2), 'coat', (16, 0, 0)); [m.mid(h, (1.9 * s, 32, -14.6), (1, 2.6, 2.6), 'coat', (0, 0, 6 * s)) for _, s in S]
    eyes(m, h, 2.15, 33.7, -15.8, (1.9, 1.9, .5), side=True); lids(m, h, 2.2, 33.7, -15.8, (1.9, 1.9, .6), 'coat', side=True, rest=.22); [m.mid(h, (2.42 * s, 34.55, -15.8), (.3, .3, 2.2), 'lash', (-8, 0, 0)) for _, s in S]
    k = m.bone('horn', h, (0, 35.2, -15.8), (26, 0, 0)); w = lambda t: 1.75 - 1.45 * t      # a twist: each piece is turned further, with a dark groove below it
    for i in range(8): m.mid(k, (0, 35.3 + i * 1.5, -15.8), (w(i / 8), 1.45, w(i / 8)), 'horn', (0, 27 * i, 0)); i < 7 and m.mid(k, (0, 36.05 + i * 1.5, -15.8), (w(i / 8) * .92, .4, w(i / 8) * .92), 'groove', (12, 27 * i + 14, 0))
    for q, s in S: ea = m.bone('ear' + q, h, (1.5 * s, 35.2, -12.8)); m.mid(ea, (1.9 * s, 36.4, -12.7), (1.5, 2.6, 1), 'coat', (-8, 0, 16 * s)); m.mid(ea, (2.3 * s, 38, -12.8), (.9, 1.6, .7), 'coat', (-8, 0, 22 * s)); m.mid(ea, (1.95 * s, 36.5, -13.25), (.8, 2.2, .3), 'ear', (-8, 0, 16 * s))
    P = [(0, 34.9, -11.4), (0, 33.2, -10.2), (0, 31, -8.8), (0, 28.8, -7.6), (0, 26.8, -6.2)]      # the crest
    for i, p in enumerate(P):
        z = m.bone(f'mane{i}', n, p)
        for _, s in S:
            for d, L in ((0, (5.6, 6.6, 7, 6, 4.2)[i]), (1.2, (6.2, 7.8, 7.8, 6.6, 3.6)[i])): m.box(z, (min(.4 * s, 1.3 * s), p[1] - L - .4, p[2] + d - 1.5), (.9, L + r.uniform(0, 1), 2.5), 'mane', (9 + r.uniform(-7, 7), 0, (17 + 5 * d) * s), (.8 * s, p[1], p[2] + d)); m.box(z, (min(.4 * s, 1.2 * s), p[1] - L - 2.8, p[2] + d - .9), (.8, 3, 1.5), 'mane', (9 + r.uniform(-7, 7), 0, (17 + 5 * d) * s), (.8 * s, p[1], p[2] + d))
        m.mid(z, (0, p[1] + .1, p[2] + .5), (1.5, 1.6, 2.8), 'mane', (38, 0, 0))
    f = m.bone('forelock', h, (0, 35.8, -13.4)); [strip(m, f, (x, 36, -14), L, 1.3, 'mane', (-38, a, 0), .8) for x, L, a in ((-.7, 3.6, 24), (.7, 4.4, -24))]
    def cloven(m_, bo, p):
        for s in (-1, 1): m_.mid(bo, (p[0] + .66 * s, 1.1, p[1] - .6), (1.15, 2.2, 2.7), 'hoof', (0, 5 * s, 0)); m_.mid(bo, (p[0] + .6 * s, .55, p[1] - 1.7), (1, 1.1, 1), 'hoof', (0, 5 * s, 0))
        m_.mid(bo, (p[0], 2.7, p[1] - .1), (2.1, 1.5, 2.1), 'coat'); [strip(m_, bo, (p[0] + .7 * math.sin(a), 3.7, p[1] + .1 + .7 * math.cos(a)), 2.9, 1.3, 'mane', (-9, math.degrees(a), 0), .6) for a in (0, 1.3, -1.3)]
    for q, s, z in (('_fr', -1, -7.4), ('_fl', 1, -7.4)): leg(m, b, q, (2.3 * s, 19, z), (2.3 * s, 10.6, z + .4), (2.3 * s, 3, z), ((2.5, 3.6), 1.6, 1.3), 'coat', cloven); m.mid('shin' + q, (2.3 * s, 10.7, z + .2), (2, 2.3, 2.1), 'coat', (0, 0, 0))
    for q, s, z in (('_br', -1, 8), ('_bl', 1, 8)): leg(m, b, q, (2.4 * s, 21, z), (2.4 * s, 11.6, z + 2.6), (2.4 * s, 3, z + 1.2), ((2.8, 5.2), 1.8, 1.35), 'coat', cloven); m.mid('shin' + q, (2.4 * s, 11.8, z + 2.9), (1.9, 2.4, 2.3), 'coat', (20, 0, 0))
    t = tail(m, b, (0, 24.6, 10.4), (0, -3.3, 2), 4, 1.5, 1.2, 'mane')
    for i, x in enumerate(t):
        for a in np.arange(5 if i else 4) * TAU / (5 if i else 4) + .6 * i: strip(m, x, (.75 * math.sin(a), 24.8 - 3.3 * i, 10.5 + 2 * i + .75 * math.cos(a)), 6.2 + i + r.uniform(-.5, 1), 2, 'mane', (-7, math.degrees(a), 0), 1, .6)
    mane = lambda L, a, up=0: {f'mane{i}': rot(swing(a * .5, 0, a, i * .7, L=L, mid=(-up, 0, 0))) for i in range(5)}
    A = {'idle': anim(5, {'neck': rot({0: (0, 0, 0), 1: (3, 0, 0), 2: (98, 0, 0, 'easeInOutSine'), 3.6: (100, 5, 0), 4.6: (0, 0, 0, 'easeInOutSine'), 5: (0, 0, 0)}), 'head': rot({0: (0, 0, 0), 2: (-46, 0, 0), 2.6: (-38, 6, 0), 3.2: (-46, -6, 0), 4.6: (0, 0, 0), 5: (0, 0, 0)}), 'tail0': rot(swing(0, 9, 4, L=5, cycles=2)), 'tail2': rot(swing(0, 12, 6, 1, L=5, cycles=2)), 'body': {'scale': wave(8, 5, lambda p: (1 + .012 * math.sin(2 * p), 1, 1))}, 'ear_l': rot({0: (0, 0, 0), 4.2: (0, 0, 0), 4.35: (0, -30, 8), 4.6: (0, 0, 0), 5: (0, 0, 0)}), 'jaw': rot({0: (0, 0, 0), 2: (0, 0, 0), 2.2: (9, 0, 0), 2.4: (0, 0, 0), 2.6: (9, 0, 0), 2.8: (0, 0, 0), 3: (9, 0, 0), 3.2: (0, 0, 0), 5: (0, 0, 0)}), **mane(5, 3)}),
         'walk': anim(1.0, {**mane(1, 5), **gait(1.0, WALK4, 24, 40, 26), 'body': {'position': wave(8, 1, lambda p: (0, .5 * math.sin(2 * p), 0))}, 'neck': rot(swing(4, 0, 0, L=1, cycles=2)), 'tail0': rot(swing(0, 8, 0, L=1))}),
         'run': anim(.52, {**mane(.52, 9, -16), **gait(.52, RUN4, 48, 74, 36), 'body': {'position': wave(8, .52, lambda p: (0, 2 * math.sin(p), 0)), 'rotation': swing(7, 0, 0, 1, L=.52)}, 'neck': rot(swing(9, 0, 0, 2, L=.52, mid=(16, 0, 0))), 'tail0': rot(swing(10, 5, 0, L=.52, mid=(48, 0, 0)))}),
         'listen': anim(2.4, {'ear_r': rot({0: (0, 0, 0), .2: (0, 46, -8, 'easeOutQuad'), 1.9: (0, 46, -8), 2.4: (0, 0, 0)}), 'neck': rot({0: (0, 0, 0), .5: (0, 0, 0), 1.1: (-10, -34, 0, 'easeInOutSine'), 1.9: (-10, -34, 0), 2.4: (0, 0, 0, 'easeInOutSine')}), 'ear_l': rot({0: (0, 0, 0), .8: (0, 0, 0), 1: (0, 30, 0), 2.4: (0, 0, 0)}), 'thigh_fr': rot({0: (0, 0, 0), 1: (-24, 0, 0), 1.9: (-24, 0, 0), 2.4: (0, 0, 0)}), 'shin_fr': rot({0: (0, 0, 0), 1: (44, 0, 0), 1.9: (44, 0, 0), 2.4: (0, 0, 0)})}, loop=False),
         'bow': anim(3, {'neck': rot({0: (0, 0, 0), .9: (58, 0, 0, 'easeInOutSine'), 2.3: (58, 0, 0), 3: (0, 0, 0, 'easeInOutSine')}), 'head': rot({0: (0, 0, 0), .9: (18, 0, 0), 2.3: (18, 0, 0), 3: (0, 0, 0)}), 'body': {'rotation': {0: (0, 0, 0), .9: (9, 0, 0, 'easeInOutSine'), 2.3: (9, 0, 0), 3: (0, 0, 0)}, 'position': {0: (0, 0, 0), .9: (0, -1.6, 0), 2.3: (0, -1.6, 0), 3: (0, 0, 0)}}, 'thigh_fr': rot({0: (0, 0, 0), .9: (-46, 0, 0), 2.3: (-46, 0, 0), 3: (0, 0, 0)}), 'thigh_fl': rot({0: (0, 0, 0), .9: (-12, 0, 0), 2.3: (-12, 0, 0), 3: (0, 0, 0)}), 'shin_fl': rot({0: (0, 0, 0), .9: (36, 0, 0), 2.3: (36, 0, 0), 3: (0, 0, 0)}), 'thigh_br': rot({0: (0, 0, 0), .9: (-9, 0, 0), 2.3: (-9, 0, 0), 3: (0, 0, 0)}), 'thigh_bl': rot({0: (0, 0, 0), .9: (-9, 0, 0), 2.3: (-9, 0, 0), 3: (0, 0, 0)})}, loop=False)}
    A['blink'] = blink(m); return m, A, (4, 4, 1.4)

# ---------- centaur: wide chest, a bow taller than you
COATS = {'': ('2a190f 3d2618 5a3a26 744e33 8c6a48 a88560 c4a47c', '120d0a 1e1510 2e2118 44311f 5c4430', '6b4630 8a5f43 a97a58 c39672 d8b18c ecccaa'), '_2': ('1c1a1c 2b282b 3e3a3e 565055 706a6e 8d868a aaa3a5', '3a3a40 565660 787884 9c9ca6 c2c2c8 e4e4e6', '4a3024 654535 83604a a07a61 bb967c d4b39b'), '_3': ('4b3a24 6b5433 8f7146 ae8f5e c9b28a dcc9a6 efe2c8', '5c4526 7d6238 a08250 c2a570 dfc798 f3e4c0', '7d5238 9c6d4e ba8a68 d1a684 e4c1a3 f5dcc4')}
def coat(v):
    c, hair, sk = COATS[v]
    return {'coat': Mat(c, fur(.2, (4, 6, 4), 1)), 'hair': Mat(hair, hairs(.13, 2.4)), 'lid': Mat(sk, plain(-.14)), 'maw': Mat('2a0f0e 48201c', plain(), ao=0), 'gem': Mat('2e6e62 5cb8a0 b4f0dc', plain(.2), glow=.3), 'skin': Mat(sk, skin(.12, 5)), 'eye': EYE, 'shine': SHINE, 'white': Mat('c8c4ba ece8de', plain(.2), ao=.3), 'hoof': Mat('17120e 2a211a 41342a 5c4b3c', skin(.12)), 'strap': Mat('1d130c 332215 4f3621 6d4d30 8c6842', folds(.08, 3)),
            'wood': Mat('24160d 3b2616 573a22 755132 936c45', hairs(.12, 1.8)), 'string': Mat('b9b2a0 e2dccb', plain()), 'metal': Mat('4a4e55 6d737c 959ca6 bfc6ce', skin(.1)), 'feather': Mat('3a4a5c 5a6f86 88a0b6 c0d0dc', feather()), 'paint': Mat('2a3f63 3c5c8f 5c84bd', plain())}
def at(m, an, t, bone, p):
    """Where the point p of a bone is at the time t, as (matrix of the bone, point), in the pixels of the model."""
    import geo
    M = {}
    for n in m.order:
        b = m.bones[n]; o = np.array([-b['pivot'][0], b['pivot'][1], b['pivot'][2]]); ch = an['bones'].get(n, {}); r = np.array(b['rotation'], float) + (np.array(geo.sample(ch['rotation'], t)) if 'rotation' in ch else 0); R = geo._R(geo.rad(-r[0]), geo.rad(-r[1]), geo.rad(r[2])); X = np.eye(4); X[:3, :3] = R; X[:3, 3] = o - R @ o; M[n] = (M[b['parent']] if b['parent'] else np.eye(4)) @ X
    return M[bone], (M[bone] @ np.array([-p[0], p[1], p[2], 1]))[:3]
def draw_bow(m, an, t0=.7, t1=1.3, t2=1.42):
    """Bends the string to the drawing hand and points the arrow over the grip, by the pose at each moment."""
    times = [t0 + (t1 - t0) * i / 6 for i in range(7)]; S_ = {q: {'rotation': {0: (0, 0, 0), t0 - .02: (0, 0, 0)}, 'scale': {0: (1, 1, 1), t0 - .02: (1, 1, 1)}} for q in ('_up', '_dn')}; ar = {0: (0, 0, 0)}
    for t in times:
        B, _ = at(m, an, t, 'bow', (0, 0, 0)); H, nock = at(m, an, t, 'hand_r', (-8.7, 18.2, -7.6)); q = (np.linalg.inv(B) @ np.array([*nock, 1]))[:3]; q = np.array([-q[0], q[1], q[2]])
        if t == times[-1]: m.nock = [round(float(v), 1) for v in q]
        for k, s in (('_up', 1), ('_dn', -1)):
            d = q - np.array((8.8, 19.6 + 18.6 * s, -4.2)); L = np.linalg.norm(d); d = d * -s / L; S_[k]['rotation'][t] = (-math.degrees(math.asin(np.clip(d[2], -1, 1))), 0, math.degrees(math.atan2(d[0], d[1]))); S_[k]['scale'][t] = (1, L / 18.6, 1)
        grip = (B @ np.array([-8.8, 21.4, -10.4, 1]))[:3]; A_ = m.bones['arrow']['pivot']; tail_ = (H @ np.array([-A_[0], A_[1], A_[2], 1]))[:3]; d = H[:3, :3].T @ (grip - tail_); d = np.array([-d[0], d[1], d[2]]) / np.linalg.norm(d)      # the arrow's own front is -z
        ar[t] = (math.degrees(math.asin(np.clip(-d[1], -1, 1))), math.degrees(math.atan2(-d[0], -d[2])), 0)
    for k in S_: S_[k]['rotation'] |= {t2: (-6, 0, 0), t2 + .06: (4, 0, 0), t2 + .12: (0, 0, 0)}; S_[k]['scale'] |= {t2: (1, 1, 1)}
    ar[2.] = (0, 0, 0); an['bones']['arrow']['rotation'] = ar; an['bones'] |= {'string' + k: v for k, v in S_.items()}
KIND = {'': dict(w=1., hair=13, beard=5.2), '_2': dict(w=.93, hair=16, beard=10), '_3': dict(w=.97, hair=5, beard=0)}
def centaur(v=''):
    """'' the dark warrior with war paint, '_2' the old star-gazer with a long beard and a cloak, '_3' the young one, fair and beardless."""
    m = Sculpt('centaur' + v, (256, 256), coat(v)); K = KIND[v]; W = K['w']; r = np.random.default_rng(5); m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, 22, 2))
    loft(m, b, [(0, 24.2, -11, 5, 5), (0, 23, -9.3, 8.6, 8.6), (0, 22.2, -6.8, 11, 11.2), (0, 22, -2.6, 11.4, 11.4), (0, 22.6, 2.4, 10, 9.6), (0, 22.8, 6.6, 10.6, 9.8), (0, 22.4, 11, 11.8, 11), (0, 22, 15.4, 8.4, 8)], 'coat', over=1, round_=.72)
    for _, s in S: m.limb(b, (3.6 * s, 26, -5), (3.9 * s, 18.4, -6.8), (4.4, 4.6), (4, 5.6), 'coat', 3); m.limb(b, (3.6 * s, 26, 9), (4 * s, 18.6, 11.8), (4.8, 6), (4.8, 7.4), 'coat', 3)
    m.mid(b, (0, 28, 11), (6, 1.2, 6), 'coat', (-6, 0, 0))
    shag(m, b, [(-2.6, 23.4, -11), (0, 24, -11.6), (2.6, 23.4, -11), (-1.4, 21.4, -10.4), (1.4, 21.4, -10.4)], 4.4, 2.6, 'coat', r, (14, 0, 0), 6, 1)      # a ruff on the breast
    m.box(b, (-6.1, 16.9, 1), (12.2, 11.2, 1.8), 'strap'); m.mid(b, (6.4, 22, 4.6), (2.4, 6.2, 5.4), 'strap'); m.mid(b, (6.7, 24.2, 4.6), (2.7, 2.2, 5.8), 'strap'); m.mid(b, (8.1, 22.9, 4.6), (.5, 1, 1), 'metal')
    if v != '_3': m.mid(b, (-6.6, 21.6, 4.4), (2.6, 2.6, 7.4), 'paint', (0, 0, 8)); [m.mid(b, (-6.6, 21.6, 4.4 + 2.2 * s), (2.9, 2.9, .7), 'strap', (0, 0, 8)) for _, s in S]      # a rolled blanket
    w = m.bone('waist', b, (0, 26.5, -7)); loft(m, w, [(0, 25, -7.2, 9.8 * W, 7.6), (0, 27.6, -7.2, 8.8 * W, 6.4), (0, 30.4, -7, 9 * W, 6.2)], 'skin', over=.6, round_=.78)
    for i in range(12):      # the coat climbs up the belly in tufts
        a = TAU * i / 12; x, z = 4.5 * W * math.sin(a), -7.2 - 3.5 * math.cos(a); strip(m, w, (x, 25, z), (4.2 if i % 2 else 3.1) + (1.2 if i in (0, 1, 11) else 0), 2.6, 'coat', (5 * math.cos(a), math.degrees(a), 0), 1, .5, up=True)
    c = m.bone('chest', w, (0, 30, -7)); loft(m, c, [(0, 30, -7, 9.6 * W, 6.4), (0, 33, -7, 11.4 * W, 7), (0, 36, -7, 12.6 * W, 7.2), (0, 38.4, -7, 10.6 * W, 5.6)], 'skin', over=.5, round_=.76)
    for _, s in S: m.mid(c, (2.75 * s * W, 35.2, -10.5), (5.2 * W, 3.8, 1.7), 'skin', (-7, 5 * s, 3 * s)); m.mid(c, (2.7 * s * W, 33.5, -10.3), (4.6 * W, 1, 1.3), 'skin', (10, 5 * s, 6 * s)); [m.mid(x, (1.35 * s, y, -10.15 + .05 * k), (2.3, 1.7, .8), 'skin') for k, (x, y) in enumerate(((c, 31.6), (w, 29.7), (w, 27.9)))]; m.mid(c, (2.6 * s, 38.5, -8.4), (3.8, .7, 1), 'skin', (0, 0, -8 * s))
    m.limb(c, (-4.4 * W, 30.2, -10.9), (4.2 * W, 38.6, -10.9), (1.5, .8), (1.5, .8), 'strap', 4); m.limb(c, (-4.4 * W, 30.4, -3.4), (4.2 * W, 38.6, -3.4), (1.5, .8), (1.5, .8), 'strap', 3); m.mid(c, (4.3 * W, 39, -7.2), (1.5, .8, 8), 'strap', (0, 0, -18)); m.mid(c, (-1.3, 33.2, -11.5), (2, 2, .6), 'metal', (0, 0, 45)); m.mid(c, (-1.3, 33.2, -11.9), (.9, .9, .4), 'gem', (0, 0, 45))
    if v == '': [m.mid(c, (3.1 + 1.1 * i, 35.3 - .2 * i, -11.4), (.6, 3 - .5 * i, .3), 'paint', (0, 0, -8)) for i in range(3)]
    q_ = m.bone('quiver', c, (2, 35, -3)); m.mid(q_, (2.6, 34, -1.4), (3.6, 11, 3.4), 'strap', (0, 0, 28)); m.mid(q_, (4.9, 38.4, -1.4), (4.1, 1.2, 3.9), 'metal', (0, 0, 28)); m.mid(q_, (.2, 29.6, -1.4), (3.9, 1, 3.7), 'metal', (0, 0, 28))
    for i, (x, z) in enumerate(((-.8, -.7), (.8, -.6), (0, .8), (-.9, .7), (1, .7))): p = np.array((5.2 + x * .9, 39 - x * .5, -1.4 + z)); d = np.array((.47, .88, 0)); m.limb(q_, p - d, p + d * 4, .5, .5, 'wood', 1); [m.mid(q_, p + d * 3, (1.5, 2.3, .3), 'feather', (0, 90 * k + 24 * i, 28)) for k in (0, 1)]
    if v == '_2':      # a short cloak of night blue, pinned at the shoulder
        ck = m.bone('cloak', c, (0, 38.6, -4)); [m.box(ck, (-6.6 + 2.3 * i, 27.6 - .9 * ((i * 2) % 3), -3.2), (2.5, 11.6 + .9 * ((i * 2) % 3), .9), 'paint', (7, -7 * (i - 2.5), 0), (-5.5 + 2.3 * i, 39, -3.2)) for i in range(6)]; [m.mid(ck, (5.4 * s, 38.6, -6.4), (3.6, 1.6, 7), 'paint', (0, 0, -14 * s)) for _, s in S]; m.mid(ck, (4.6, 38.6, -10.2), (1.7, 1.7, .7), 'metal', (0, 0, 45))
    n = m.bone('neck', c, (0, 38.6, -7)); m.limb(n, (0, 38, -6.8), (0, 41.4, -7.2), 4.6, 4, 'skin', 1); h = m.bone('head', n, (0, 41, -7.2)); loft(m, h, [(0, 41, -7.9, 4.4, 5), (0, 42.6, -7.6, 6, 6.4), (0, 45, -7.4, 6.8, 7), (0, 47.6, -7.2, 6.4, 6.6)], 'skin', over=.5, round_=.82)
    j = m.bone('jaw', h, (0, 42, -7.6)); m.mid(j, (0, 40.9, -9.6), (3.8, 1.3, 2.8), 'skin', (5, 0, 0)); m.mid(h, (0, 41.9, -10.85), (2.5, .5, .5), 'maw'); m.mid(h, (0, 42.35, -11), (2.7, .4, .5), 'skin')
    m.mid(h, (0, 44.1, -11.4), (1.3, 2.4, 1.3), 'skin', (-12, 0, 0)); m.mid(h, (0, 43.3, -11.7), (1.8, .9, 1.1), 'skin'); lids(m, h, 1.75, 44.9, -11, (1.7, 1.2, .5), 'lid', rest=.26, tilt=-5)
    for q, s in S:
        m.mid(h, (1.75 * s, 44.8, -10.95), (1.6, 1.1, .5), 'white'); m.mid(h, (1.6 * s, 44.8, -11.1), (.85, 1.1, .4), 'eye'); m.mid(h, (1.6 * s - .2, 45.05, -11.25), (.3, .3, .2), 'shine'); m.mid(h, (1.9 * s, 46, -11.05), (2.3, .7 if v != '_3' else .5, .8), 'hair', (0, 0, (-9 if v != '_2' else 7) * s)); m.mid(h, (2.5 * s, 43.1, -10.6), (1.4, 1, .9), 'skin', (0, 0, 20 * s))
        e = m.bone('ear' + q, h, (3.3 * s, 44.8, -7.6)); m.limb(e, (3.2 * s, 44.6, -7.6), (5 * s, 45.9, -7), (1.1, 1.8), (.8, 1.4), 'skin', 1); m.limb(e, (4.8 * s, 45.7, -7), (6 * s, 47, -6.6), (.7, 1.1), (.5, .6), 'skin', 1)
    for i in range(7): a = (i - 3) / 3; m.mid(h, (3 * a, 48.3 - .5 * a * a, -7.4), (1.5, 1.5, 7.4), 'hair', (-4, 4 * (-1) ** i, -14 * a)); strip(m, h, (2.9 * a, 48.2 - .5 * a * a, -10.6), 2.2 + .5 * (i % 2), 1.5, 'hair', (8, 0, -16 * a), .9)
    back = m.bone('locks', h, (0, 46, -4))
    for i in range(9): a = (i - 4) / 4; t = a * 1.9; x, z = 3.6 * math.sin(t), -7 + 3.5 * math.cos(t); strip(m, back, (x, 48, z), K['hair'] + r.uniform(-1, 1.6) - 2.4 * abs(a), 2.5, 'hair', (-9 if K['hair'] > 6 else -4, math.degrees(t), 0), 1.2, .6); i % 2 and strip(m, back, (x * 1.1, 47, z + .5 * math.cos(t)), K['hair'] * .7, 2, 'hair', (-15, math.degrees(t), 0), 1, .5)
    if K['beard']:
        bd = m.bone('beard', j, (0, 41.2, -10))
        for i in range(7): a = (i - 3) / 3; strip(m, bd, (2.7 * a, 42 + 1.1 * abs(a), -10.6 + 2.2 * a * a), K['beard'] * (1 - .42 * abs(a)) + r.uniform(-.3, .5), 1.7, 'hair', (-4, -26 * a, 0), 1.1, .5)
        [m.mid(h, (1.1 * s, 42.75, -11.3), (1.9, .7, .8), 'hair', (0, 0, -16 * s)) for _, s in S]; v == '_2' and m.mid(bd, (0, 35.4, -11), (1.5, .8, 1.5), 'metal')
    if v == '': [m.limb(back, (3.6 * s, 45, -8.6), (4.3 * s, 36.6, -9.6), 1.2, .9, 'hair', 4) for _, s in S]; [m.mid(back, (4.3 * s, 36.8, -9.6), (1.4, .8, 1.4), 'metal') for _, s in S]
    for q, s in S:
        X = 7 * W; a = m.bone('arm' + q, c, (X * s, 37, -7)); m.mid(a, ((X + .7) * s, 36.6, -7), (4.3 * W, 4, 4.6 * W), 'skin', (0, 0, -14 * s)); m.mid(a, ((X + .7) * s, 36.4, -7), (3.6 * W, 5, 3.8 * W), 'skin', (0, 0, -6 * s)); m.limb(a, (8 * s, 35.6, -7), (8.8 * s, 29, -6.6), 3.9 * W, 2.9, 'skin', 3); f = m.bone('fore' + q, a, (8.8 * s, 28.8, -6.6)); m.limb(f, (8.8 * s, 29.2, -6.6), (8.8 * s, 21.4, -7.6), 3.3 * W, 2.3, 'skin', 3); m.mid(f, (8.8 * s, 24.2, -7.2), (3.3, 4, 3.3), 'strap', (-7, 0, 0)); [m.mid(f, (8.8 * s, y, -7.2), (3.6, .5, 3.6), 'metal', (-7, 0, 0)) for y in (22.7, 25.7)]
        if v != '_3': m.mid(a, (8.4 * s, 32.6, -6.8), (4.1, 1, 4.1), 'metal' if v == '' else 'strap', (0, 0, -5 * s))
        hd = m.bone('hand' + q, f, (8.8 * s, 21, -7.8)); m.mid(hd, (8.8 * s, 20.2, -7.2), (1.5, 2.6, 2.4), 'skin')
        if s > 0: [m.mid(hd, (8.8, 21 - .72 * i, -9.9), (2.5, .62, 1.2), 'skin', (0, 0, 2 * i)) for i in range(4)]; [m.mid(hd, (8.8 + .98 * k, 20 - .0 * k, -8.8), (.6, 2.7, 1.8), 'skin') for k in (-1, 1)]; m.mid(hd, (7.9, 21.3, -9.4), (.8, .8, 2), 'skin', (16, 10, 0))      # four fingers round the grip
        else: [(m.limb(hd, (-8.8 + .0 * i, 19.4, -8.2 + .62 * i), (-8.9, 18, -8.4 + .62 * i), .72, .6, 'skin', 1), m.limb(hd, (-8.9, 18.1, -8.4 + .62 * i), (-8.3, 17, -8.5 + .62 * i), .6, .5, 'skin', 1)) for i in range(4)]; m.limb(hd, (-8.1, 20.4, -8.2), (-7.7, 18.5, -8.9), .8, .6, 'skin', 1)
    bow = m.bone('bow', 'hand_l', (8.8, 19.6, -8.4)); pts = [(-19, 5), (-17, 3), (-10, 0), (0, -1.6), (10, 0), (17, 3), (19, 5)]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]): m.limb(bow, (8.8, 19.6 + y0, -9 + z0), (8.8, 19.6 + y1, -9 + z1), 1.2 if abs(y0) > 9 or abs(y1) > 11 else 1.7, 1.2, 'wood', 1, over=.5)
    m.mid(bow, (8.8, 19.6, -10.6), (1.5, 3.4, 1.5), 'strap'); [m.mid(bow, (8.8, 19.6 + 17 * s, -6), (1.5, .9, 1.5), 'metal', (38 * s, 0, 0)) for s in (-1, 1)]
    for q, s in (('_up', 1), ('_dn', -1)): z = m.bone('string' + q, bow, (8.8, 19.6 + 18.6 * s, -4.2)); m.mid(z, (8.8, 19.6 + 9.3 * s, -4.2), (.32, 18.7, .32), 'string')
    ar = m.bone('arrow', 'hand_r', (-8.7, 19.6, -8)); m.mid(ar, (-8.7, 19.6, -15), (.6, .6, 20), 'wood'); m.mid(ar, (-8.7, 19.6, -25.6), (1.3, 1.3, 1.4), 'metal', (0, 0, 45)); m.mid(ar, (-8.7, 19.6, -26.6), (.7, .7, 1.2), 'metal', (0, 0, 45)); [m.mid(ar, (-8.7, 19.6, -6.4), (2, .3, 3.2), 'feather', (0, 0, 60 * k)) for k in range(3)]
    def foot(m_, bo, p):
        m_.mid(bo, (p[0], 1.5, p[1] - .4), (3.6, 3, 4.2), 'hoof'); m_.mid(bo, (p[0], 3.4, p[1]), (3, 1.4, 3), 'coat'); [strip(m_, bo, (p[0] + 1.3 * math.sin(a), 5.2, p[1] + .1 + 1.3 * math.cos(a)), 4 + .4 * (i % 2), 2, 'hair', (-10, math.degrees(a), 0), .9) for i, a in enumerate(np.arange(7) * TAU / 7)]
    for q, s, z in (('_fr', -1, -6.4), ('_fl', 1, -6.4)): leg(m, b, q, (3.7 * s, 19.6, z), (3.7 * s, 11, z + .4), (3.7 * s, 3.8, z), ((4, 5.4), 2.7, 2.2), 'coat', foot); m.mid('shin' + q, (3.7 * s, 11, z + .1), (3.1, 3, 3.1), 'coat')
    for q, s, z in (('_br', -1, 12), ('_bl', 1, 12)): leg(m, b, q, (3.9 * s, 21, z), (3.9 * s, 12, z + 2.8), (3.9 * s, 3.8, z + 1.2), ((4.8, 7), 3, 2.2), 'coat', foot); m.mid('shin' + q, (3.9 * s, 12.2, z + 3), (3, 3.2, 3.5), 'coat', (18, 0, 0))
    t = tail(m, b, (0, 26.4, 15.6), (0, -4, 1.8), 3, 2, 1.6, 'hair')
    for i, x in enumerate(t):
        for k in range(6): a = TAU * k / 6 + .5 * i; strip(m, x, (.9 * math.sin(a), 26.6 - 4 * i, 15.7 + 1.8 * i + .9 * math.cos(a)), 7.6 + 1.5 * i + r.uniform(-.6, 1), 2.1, 'hair', (-6, math.degrees(a), 0), 1.1, .55)
    away = {'arrow': {'scale': {0.: (0, 0, 0)}}}; hold = {'arm_l': (-14, 0, -6), 'fore_l': (-16, 0, 0), 'bow': (26, 0, 0), 'arm_r': (4, 0, 6), 'fore_r': (-12, 0, 0)}
    A = {'idle': anim(6, {**away, 'head': rot({0: (0, 0, 0), 1: (-24, 0, 0, 'easeInOutSine'), 3.2: (-26, 14, 0), 4.4: (-24, -10, 0), 5.4: (0, 0, 0, 'easeInOutSine'), 6: (0, 0, 0)}), 'chest': rot(swing(1.6, 0, 0, L=6, cycles=2)), 'tail0': rot(swing(0, 9, 3, L=6, cycles=2)), 'tail1': rot(swing(0, 8, 4, 1, L=6, cycles=2)), 'thigh_br': rot({0: (0, 0, 0), 3: (0, 0, 0), 3.5: (-10, 0, 0), 5: (-10, 0, 0), 5.5: (0, 0, 0), 6: (0, 0, 0)}), 'shin_br': rot({0: (0, 0, 0), 3: (0, 0, 0), 3.5: (18, 0, 0), 5: (18, 0, 0), 5.5: (0, 0, 0), 6: (0, 0, 0)})}, base=hold),
         'walk': anim(1.1, {**away, **gait(1.1, WALK4, 22, 34, 22), 'body': {'position': wave(8, 1.1, lambda p: (0, .5 * math.sin(2 * p), 0))}, 'waist': rot(swing(2, 3, 0, L=1.1)), 'arm_r': rot(swing(14, 0, 0, L=1.1)), 'tail0': rot(swing(0, 9, 0, L=1.1))}, base=hold),
         'run': anim(.56, {**away, **gait(.56, RUN4, 42, 62, 30), 'body': {'position': wave(8, .56, lambda p: (0, 1.8 * math.sin(p), 0)), 'rotation': swing(6, 0, 0, 1, L=.56)}, 'waist': rot(swing(-6, 0, 0, 1, L=.56, mid=(8, 0, 0))), 'arm_r': rot(swing(30, 0, 0, L=.56)), 'tail0': rot(swing(8, 0, 0, L=.56, mid=(38, 0, 0)))}, base=hold)}
    z = lambda *k: {t: v for t, v in k}
    A['shoot'] = anim(2.0, {'arrow': {'scale': z((0, (0, 0, 0)), (.34, (0, 0, 0)), (.36, (1, 1, 1)), (1.4, (1, 1, 1)), (1.42, (0, 0, 0)), (2, (0, 0, 0))), 'rotation': z((0, (0, 0, 0)), (.36, (0, 0, 0)), (.7, (0, 0, 0)), (2, (0, 0, 0)))},
                            'arm_r': rot(z((0, (4, 0, 6)), (.34, (-150, 20, 10, 'easeOutCubic')), (.7, (-82, -30, 0, 'easeInOutSine')), (1.3, (-74, 24, 0, 'easeOutCubic')), (1.42, (-60, 40, 0, 'easeOutCubic')), (2, (4, 0, 6, 'easeInOutSine')))), 'fore_r': rot(z((0, (-12, 0, 0)), (.34, (-70, 0, 0)), (.7, (-10, 0, 0)), (1.3, (-96, 0, 0, 'easeOutCubic')), (1.42, (-60, 0, 0)), (2, (-12, 0, 0)))), 'hand_r': rot(z((0, (0, 0, 0)), (.34, (0, 0, 0)), (.7, (92, 0, 0)), (1.3, (170, 0, 0, 'easeOutCubic')), (1.42, (120, 0, 0)), (2, (0, 0, 0)))),
                            'arm_l': rot(z((0, (-14, 0, -6)), (.6, (-86, 6, 0, 'easeInOutSine')), (1.5, (-86, 6, 0)), (2, (-14, 0, -6, 'easeInOutSine')))), 'fore_l': rot(z((0, (-16, 0, 0)), (.6, (-3, 0, 0)), (1.5, (-3, 0, 0)), (2, (-16, 0, 0)))), 'bow': rot(z((0, (26, 0, 0)), (.6, (88, 0, 0, 'easeInOutSine')), (1.5, (88, 0, 0)), (2, (26, 0, 0)))), 'chest': rot(z((0, (0, 0, 0)), (1.3, (0, 14, 0, 'easeInOutSine')), (1.42, (0, 6, 0)), (2, (0, 0, 0)))), 'head': rot(z((0, (0, 0, 0)), (.8, (0, 0, 0)), (1.3, (0, -14, 0)), (2, (0, 0, 0))))}, loop=False)
    A['stamp'] = anim(1.4, {**away, 'thigh_fr': rot(z((0, (0, 0, 0)), (.35, (-40, 0, 0, 'easeOutCubic')), (.5, (0, 0, 0, 'easeInExpo')), (.85, (-40, 0, 0, 'easeOutCubic')), (1, (0, 0, 0, 'easeInExpo')), (1.4, (0, 0, 0)))), 'shin_fr': rot(z((0, (0, 0, 0)), (.35, (70, 0, 0)), (.5, (0, 0, 0)), (.85, (70, 0, 0)), (1, (0, 0, 0)), (1.4, (0, 0, 0)))), 'chest': rot(z((0, (0, 0, 0)), (.35, (-5, 0, 0)), (.5, (5, 0, 0)), (1.4, (0, 0, 0))))}, loop=False, base=hold)
    A['speak'] = anim(2.4, {**away, 'arm_r': rot(z((0, (4, 0, 6)), (.6, (-66, 0, 10, 'easeInOutSine')), (1.7, (-74, 0, 22)), (2.4, (4, 0, 6, 'easeInOutSine')))), 'fore_r': rot(z((0, (-12, 0, 0)), (.6, (-40, 0, 0)), (1.7, (-20, 0, 0)), (2.4, (-12, 0, 0)))), 'head': rot(z((0, (0, 0, 0)), (.7, (8, 0, 0)), (1.6, (-14, 10, 0)), (2.4, (0, 0, 0))))}, loop=False, base={k: v for k, v in hold.items() if k.endswith('_l') or k == 'bow'})
    A['speak']['bones']['jaw'] = rot(wave(24, 2.4, lambda p: (max(0, 9 * math.sin(5 * p) + 3 * math.sin(11 * p)) * math.sin(p / 2) ** .5, 0, 0)))
    for n, k in (('idle', 1.5), ('walk', 4), ('run', 8)): L = A[n]['length']; A[n]['bones']['locks'] = rot(swing(k, 0, k * .6, L=L, cycles=2, mid=(4 * (k - 1.5), 0, 0)))
    draw_bow(m, A['shoot']); A['blink'] = blink(m); return m, A, (4, 5, 1.6)

MODELS = {'thestral': thestral, 'unicorn': unicorn, 'centaur': centaur, **{'centaur' + v: (lambda v=v: centaur(v)) for v in ('_2', '_3')}}
SHOTS = {'thestral': [('idle', 1.1, 35, 6), ('idle', 0, 90, 4), ('walk', .3, 60, 8), ('fly', .25, 35, 18), ('fly', .8, 150, 25), ('rear', .8, 50, 4)], 'unicorn': [('idle', 0, 35, 6), ('idle', 2.6, 80, 4), ('run', .1, 70, 6), ('listen', 1.4, 30, 6), ('bow', 1.5, 45, 6)], 'centaur': [('idle', 0, 30, 6), ('idle', 2, 90, 4), ('walk', .3, 200, 8), ('shoot', 1.25, 40, 6), ('shoot', .36, 60, 6), ('stamp', .35, 30, 6)]}
SHOTS |= {'centaur_2': SHOTS['centaur'][:2], 'centaur_3': SHOTS['centaur'][:2]}
