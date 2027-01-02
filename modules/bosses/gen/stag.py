"""The silver animal that comes over the lake: a stag of light. It is drawn see-through and shining, so it lives from its outline: long legs, deep chest, a crown of antlers."""
import math, sys
import numpy as np
from forms import *
from sculpt import *
Z = (0, 0, 0)
key = lambda *k: dict(rot=list(k))
SILVER = '2f5aa0 4f80c4 7ba8e0 aacdf2 d6e8fb f4f9ff ffffff'
def build():
    core = lambda P: np.clip(1 - np.minimum(np.hypot((P[:, 1] - 27) / 9, (P[:, 2] + 5) / 11), np.hypot((P[:, 1] - 41) / 7, (P[:, 2] + 19) / 7)), 0, 1)      # brightest in the chest and the head, blue at the ends
    flow = lambda c: .36 * (fbm(c.P, (4, 5, 12), 3) - .5) - .24 + .60 * core(c.P)                                   # strands of light run along the body
    haze = lambda c: (flow(c), np.where(noise(c.P, (2.4, 2.4, 6), 9) > .16 + .75 * np.clip((c.v - .35) / .65, 0, 1), 1, 0))      # it frays where it ends
    M = {'coat': Mat(SILVER, flow, light=.8, ao=.25, grain=.3), 'ribbon': Mat(SILVER, lambda c: (.1 * (fbm(c.P, (2, 2, 8), 9) - .5) - .012 * (c.P[:, 2] - 14), np.where(noise(c.P, (1.1, 1.1, 6), 9) > .012 * (c.P[:, 2] - 18), np.clip(1.05 - (c.P[:, 2] - 14) / 36, .15, 1), 0)), light=.6, ao=0, soft=True, grain=.3), 'pale': Mat('b0cbe8 d6e6f7 f2f8ff ffffff', flow, ao=.4), 'horn': Mat('b0cbe8 e4eefa ffffff', lambda c: .2, ao=0), 'mist': Mat(SILVER, haze, ao=0), 'eye': Mat('3f5f8a 5f7ea6', lambda c: 0, ao=0)}
    m = Sculpt('silver_stag', (256, 128), M); r = m.bone('root', None, Z); b = m.bone('body', r, (0, 24, 2))
    # trunk: chest deep, waist light, front is -z
    oval = lambda y, z, rx, up, dn: [(rx * math.sin(q) * (1 - .18 * max(0, -math.cos(q))), y + (up if math.cos(q) > 0 else dn) * math.cos(q), z) for q in np.radians(np.arange(0, 360, 36) + 18)]
    secs = [oval(27.5, -13.6, 2.4, 3.2, 3.6), oval(26.4, -11, 4.5, 5.4, 6.6), oval(25.8, -6, 5.2, 6.2, 7.2), oval(26.3, 0, 4.9, 5.2, 5.8), oval(26.8, 5, 4.5, 4.9, 4.4), oval(26.8, 9.6, 5.1, 5.3, 5.0), oval(26.8, 13, 3.9, 4.3, 4.6), oval(27.6, 15.4, 1.8, 2.4, 2.4)]
    loft(m, b, secs, 'coat', 1.4, closed=True, over=.45)
    for s in (-1, 1): put(m, b, (4.1 * s, 25, -8.6), (1.6, 9.4, 6), 'coat', frame((.1 * s, 1, -.22), (-.2 * s, 0, -1))); put(m, b, (4.3 * s, 26, 10), (1.6, 9, 6.6), 'coat', frame((.12 * s, 1, .25), (.15 * s, 0, 1)))                                  # shoulder and haunch
    t = m.bone('tail', b, (0, 30, 14)); m.mid(t, (0, 27.6, 15.4), (3.4, 6.4, 2.2), 'mist', (-16, 0, 0))
    n = m.bone('neck', b, (0, 29, -11), (0, 0, 0)); m.limb(n, (0, 27.5, -10.5), (0, 41, -17.5), (6.6, 8.6), (4.4, 5.6), 'coat', 4, over=2); m.mid(n, (0, 28.4, -15.4), (5, 9, 3.4), 'mist', (-24, 0, 0)); m.mid(n, (0, 34, -17.6), (4, 7, 2.6), 'mist', (-26, 0, 0))
    h = m.bone('head', n, (0, 41, -17.5)); m.mid(h, (0, 42.6, -19), (5.2, 5.4, 6), 'coat', (10, 0, 0)); m.mid(h, (0, 41.2, -23.4), (3.6, 3.8, 5.6), 'coat', (14, 0, 0)); m.mid(h, (0, 40.1, -26.4), (3.2, 3, 2.2), 'pale', (14, 0, 0)); [m.mid(h, (2.65 * s, 43, -20.6), (.3, 1.1, 1.5), 'eye', (10, 0, 0)) for s in (-1, 1)]
    for q, s in (('_r', -1), ('_l', 1)):
        e = m.bone('ear' + q, h, (2.2 * s, 44, -16.8)); m.mid(e, (4.6 * s, 44.8, -16.4), (5, 2.2, 1), 'pale', (0, -20 * s, 18 * s))
        a = m.bone('antler' + q, h, (1.4 * s, 45, -18)); p = [(1.4, 45, -18), (4.6, 49, -15.6), (8.6, 54.5, -14), (10.4, 60.5, -15.6), (9.6, 66, -18.6)]
        for i, (u, v) in enumerate(zip(p, p[1:])): w0, w1 = 1.9 - .32 * i, 1.9 - .32 * (i + 1); m.limb(a, (u[0] * s, *u[1:]), (v[0] * s, *v[1:]), w0, w1, 'horn', 2, over=.5)
        for u, v in (((2.2, 46, -17.4), (4, 49.4, -24.6)), ((4.8, 49.4, -15.5), (7.6, 53.6, -22.6)), ((8.6, 54.5, -14), (13.4, 58.6, -18.8)), ((10.4, 60.5, -15.6), (14.4, 65.4, -14.4)), ((10.2, 61.4, -16), (6.4, 66.4, -13)), ((8.4, 54.2, -14), (10.6, 58.4, -8.4))): m.limb(a, (u[0] * s, *u[1:]), (v[0] * s, *v[1:]), 1.15, .6, 'horn', 2, over=.4)
        f = m.bone('leg_f' + q, b, (3.2 * s, 23, -9)); m.limb(f, (3.2 * s, 25, -8.6), (3.2 * s, 12.6, -9.4), (3.8, 5.4), (2.4, 2.8), 'coat', 3, over=1.4); g = m.bone('shin_f' + q, f, (3.2 * s, 12.6, -9.4)); m.limb(g, (3.2 * s, 13.2, -9.4), (3.2 * s, 2, -9), 2.3, 1.7, 'coat', 3, over=.6); m.mid(g, (3.2 * s, 1.2, -9.6), (2.3, 2.6, 3), 'mist')
        f = m.bone('leg_b' + q, b, (3.2 * s, 25, 10)); m.limb(f, (3.2 * s, 27, 9.6), (3.2 * s, 15.2, 13.6), (4.4, 8.4), (2.5, 3.4), 'coat', 3, over=1.6); g = m.bone('shin_b' + q, f, (3.2 * s, 15, 13.6)); m.limb(g, (3.2 * s, 15.6, 13.8), (3.2 * s, 2, 11), (2.4, 2.8), 1.7, 'coat', 3, over=.6); m.mid(g, (3.2 * s, 1.2, 10.4), (2.3, 2.6, 3), 'mist')
    # what trails behind it
    k = m.bone('wake', b, (0, 27, 14))
    for i, (x, y, l, up) in enumerate(((-3.0, 30, 19, 3), (3.0, 30.4, 23, 5), (0, 31.2, 28, 6), (-3.6, 26.4, 24, -1), (3.6, 25.8, 18, -2), (-2.4, 22.8, 15, -4), (2.2, 23.2, 21, -4), (0, 27.4, 32, 1))):
        p = curve([(x * .8, y, 11), (x * 1.3, y + up * .2 + 1.2, 13 + l * .33), (x * 1.1, y + up * .7 - 1.0, 13 + l * .68), (x * 1.9, y + up, 13 + l)], 6)
        for j in range(6): w = 2.5 * (1 - j / 6.4) ** 1.2; bar(m, k, p[j], p[j + 1], (.55 + .1 * (i % 2), max(.35, w)), 'coat' if j < 2 else 'ribbon', (0, 1, 0), over=.25)
    m.bake((6, 6, 2)); return m
def anims():
    a = Anim({'neck': (0, 0, 0)}); legs = ('leg_f_r', 'leg_f_l', 'leg_b_r', 'leg_b_l')
    a.loop('idle', 4, {'neck': key((0, Z), (1.3, (4, 8, 0)), (2.8, (-4, -8, 0)), (4, Z)), 'ear_r': key((0, Z), (2, Z), (2.15, (0, 0, -18)), (2.3, Z), (4, Z)), 'ear_l': key((0, Z), (1, Z), (1.15, (0, 0, 18)), (1.3, Z), (4, Z)), 'tail': key((0, Z), (2, (-10, 0, 0)), (4, Z)), 'wake': dict(rot=[(0, Z), (2, (4, 0, 0)), (4, Z)], scale=[(0, (1, 1, .5)), (2, (1, 1, .62)), (4, (1, 1, .5))]), 'body': dict(pos=[(0, Z), (2, (0, .4, 0)), (4, Z)])})
    # a gallop: gather, reach, fly. + swings a leg back
    L = .7; g = lambda off, f, b: [((L * i / 8), ((f + b) / 2 + (b - f) / 2 * math.sin(2 * math.pi * (i / 8 + off)), 0, 0)) for i in range(9)]; s = lambda off, k, sign: [((L * i / 8), (sign * k * max(0, math.cos(2 * math.pi * (i / 8 + off))) ** 1.0, 0, 0)) for i in range(9)]
    wave_ = lambda amp, ph: [((L * i / 8), (amp * math.sin(2 * math.pi * (i / 8 + ph)), 0, 0)) for i in range(9)]
    t = {'body': dict(rot=wave_(7, .1), pos=[(L * i / 8, (0, 2.6 * math.sin(2 * math.pi * (i / 8 + .3)), 0)) for i in range(9)]), 'neck': dict(rot=wave_(-9, .02)), 'head': dict(rot=wave_(5, .1)), 'tail': dict(rot=[(L * i / 8, (-46 + 10 * math.sin(2 * math.pi * i / 8), 0, 0)) for i in range(9)]), 'wake': dict(rot=wave_(8, .4), scale=[(0, (1, 1, 1.15)), (L / 2, (1, 1.1, 1.5)), (L, (1, 1, 1.15))])}
    for q, o in (('f_r', 0), ('f_l', .12), ('b_r', .55), ('b_l', .65)): fr = q[0] == 'f'; t['leg_' + q] = dict(rot=g(o, -62 if fr else -44, 44 if fr else 52)); t['shin_' + q] = dict(rot=s(o + .5, 72 if fr else 66, 1 if fr else -.6))
    a.loop('walk', L, t); a.save('silver_stag'); return a
if __name__ == '__main__':
    d = sys.argv[1]; m = build(); a = anims(); k = dict(size=(420, 420), bg=(.05, .07, .13), ground=False, light=1.4)
    sheet(f'{d}/stag.png', [('front', view(m, a.a['idle'], 0, yaw=0, **k)), ('side', view(m, a.a['idle'], 0, yaw=90, **k)), ('idle', view(m, a.a['idle'], 1.3, yaw=35, **k))] + [(f'gallop {t}', view(m, a.a['walk'], t, yaw=y, **k)) for t, y in ((0, 90), (.17, 90), (.35, 90), (.52, 90), (.17, 30))], 4)
