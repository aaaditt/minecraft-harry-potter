"""Basilisk, Nagini and the snake of fire (heads with a body of loose links that the client lays along their path), and the dragon."""
import math, sys
from forms import *

def round_(c): return np.degrees(np.arctan2(c.P[:, 0], c.P[:, 1])), np.hypot(c.P[:, 0], c.P[:, 1])      # where on a body that lies along z: 0 is the back, 180 the belly
def rows(x, z, sx, sz):
    """Overlapping scales: how deep in the gap (0..1) and a number for each scale. Every other row is moved by half a scale."""
    r = np.floor(z / sz); q = (x / sx + .5 * (r % 2)); u = np.abs(q % 1 - .5) * 2; p = (z / sz) % 1; return np.clip(.9 * u ** 3 + (p > .74) * .8 - .5 * (p < .28) * (u < .6), -1, 1), np.modf(np.abs(np.sin((np.floor(q) + 1) * 12.99 + r * 78.2) * 43758.5))[0]
def body(m, i, r, L, z, mat, collar=1.07, flat=.92, dens=1):
    """One link, eight-sided: crossed slabs, and in front a wider collar that covers the end of the link before, so that a tight turn shows no gap."""
    b = m.bone(f'seg{i}', 'root', (0, 0, z)); tube(m, b, [(0, 0, z - L * .5 - r * .16), (0, 0, z + L * .5 + r * .16)], [r * 2] * 2, mat, up=(0, 1, 0), over=0, flat=flat, dens=dens); w = r * 2 * collar; h = L * .46
    tube(m, b, [(0, 0, z - L * .5 - r * .10), (0, 0, z - L * .5 + h)], [w] * 2, mat, up=(0, 1, 0), over=0, flat=flat, dens=dens); return b
def half(z, w, h, y, k=1., low=.30):
    """Half a ring over the mouth: from one corner of the jaws over the head to the other."""
    return [V(x * w, y + v * h, z) for x, v in ((-.86, 0), (-1, low), (-.80, .74), (-.34 * k, 1), (.34 * k, 1), (.80, .74), (1, low), (.86, 0))]

def snake_anims(name, jaw, extra=None, more=None, alive=None, shut=3):
    """The head only; the body follows in code. more: {'fang' or a bone: {animation: channels}}; alive: {bone: {length: channels}}, for every animation of that length."""
    z = (0, 0, 0); J = lambda *k: {'rotation': {t: (a, 0, 0, *e) for t, a, *e in k}}
    A = {'idle': {'loop': True, 'length': 4, 'bones': {'skull': {'rotation': {0: z, 1: (2, 3, 0, 'easeInOutSine'), 3: (-2, -3, 0, 'easeInOutSine'), 4: (0, 0, 0, 'easeInOutSine')}}, 'jaw': J((0, shut), (2, shut + 3.5, 'easeInOutSine'), (4, shut, 'easeInOutSine')), 'tongue': {'position': {0: (0, 0, 6), 1: (0, 0, 6), 1.15: (0, 0, -3), 1.6: (0, 0, -3), 1.75: (0, 0, 6), 4: (0, 0, 6)}, 'rotation': {0: z, 1.2: (8, 0, 0), 1.3: (-8, 0, 0), 1.4: (8, 0, 0), 1.5: (-8, 0, 0), 1.7: z, 4: z}}}},
         'open': {'hold': True, 'length': .8, 'bones': {'skull': {'rotation': {0: z, .7: (-16, 0, 0, 'easeOutCubic'), .8: (-16, 0, 0)}}, 'jaw': J((0, 3), (.7, jaw, 'easeOutBack'), (.8, jaw)), 'tongue': {'position': {0: (0, 0, 6), .5: (0, 0, -2, 'easeOutCubic'), .8: (0, 0, -2)}}}},
         'bite': {'length': .9, 'bones': {'skull': {'rotation': {0: (-16, 0, 0), .15: (-24, 0, 0, 'easeOutCubic'), .3: (6, 0, 0, 'easeInQuad'), .9: (0, 0, 0, 'easeInOutSine')}}, 'jaw': J((0, jaw), (.15, jaw * 1.1, 'easeOutCubic'), (.28, -2, 'easeInQuad'), (.6, 4, 'easeInOutSine'), (.9, 3))}},
         'stunned': {'loop': True, 'length': 1.6, 'bones': {'skull': {'rotation': {0: (10, 0, -8), .4: (14, 12, 0, 'easeInOutSine'), .8: (10, 0, 8, 'easeInOutSine'), 1.2: (14, -12, 0, 'easeInOutSine'), 1.6: (10, 0, -8, 'easeInOutSine')}}, 'jaw': J((0, 16), (.8, 22, 'easeInOutSine'), (1.6, 16, 'easeInOutSine')), 'tongue': {'position': {0: (0, 0, -2), 1.6: (0, 0, -2)}, 'rotation': {0: (20, 0, 0), .8: (26, 0, 0), 1.6: (20, 0, 0)}}}},
         'pain': {'length': .7, 'bones': {'skull': {'rotation': {0: z, .12: (-22, 10, 14, 'easeOutCubic'), .35: (10, -8, -8, 'easeInOutSine'), .7: (0, 0, 0, 'easeInOutSine')}}, 'jaw': J((0, 3), (.12, jaw, 'easeOutCubic'), (.7, 3, 'easeInOutSine'))}},
         'death': {'hold': True, 'length': 3, 'bones': {'skull': {'rotation': {0: z, .3: (-50, 0, 20, 'easeOutCubic'), .9: (-40, 20, -20, 'easeInOutSine'), 1.6: (24, 0, 34, 'easeInQuad'), 1.8: (18, 0, 30, 'easeOutQuad'), 3: (18, 0, 30)}}, 'jaw': J((0, 3), (.3, jaw * 1.15, 'easeOutCubic'), (1.6, 10, 'easeInQuad'), (3, 14, 'easeInOutSine')), 'tongue': {'position': {0: (0, 0, 6), 1.6: (0, 0, -4), 3: (0, 0, -4)}, 'rotation': {0: z, 1.6: (30, 20, 0), 3: (30, 20, 0)}}}}}
    A.update(extra or {})
    for b, by in (more or {}).items():
        for n, a in A.items():
            for q in ('fang_r', 'fang_l') if b == 'fang' else (b,): a['bones'][q] = by.get(n, {'scale': {0: (0, 0, 0)}} if b != 'fang' else by['idle'])
    for b, by in (alive or {}).items():
        for a in A.values():
            if a['length'] in by: a['bones'][b] = by[a['length']]
    save_anims(name, A); snake_anims.last = A

def basilisk():
    G = '080f10 0e191a 152523 1b3228 24402d 345234 4a6a3e 688652 94a873'; MOSS = '141c0c 2a3714 47581f 6c7d33 94a04f'; PALE = '4b4a3c 716c52 98906b bab187 d6cfa6 ebe7cc'
    def slash(P):
        v = np.zeros(len(P))
        for z, x0, x1, l in ((70, -6, 9, 1), (74, -5, 9, 1), (150, 4, -8, 1), (206, -9, 6, 1), (210, -8, 6, 1), (300, 3, -7, 1)): t = np.clip((P[:, 0] - x0) / (x1 - x0), 0, 1); d = np.abs(P[:, 2] - z - 9 * t - 1.2 * np.sin(P[:, 0])); v = np.where((d < .8) & (t > 0) & (t < 1) & (P[:, 1] > 0), .30, np.where((d < 2) & (t > 0) & (t < 1) & (P[:, 1] > 0), -.10, v))
        return v
    def hide(c):
        a, r = round_(c); gap, one = rows(a / 19, c.P[:, 2], 1, 4.6); under = np.abs(a) > 128; big = np.abs(a) < 58; cold = -.10 * (fbm(c.P, (14, 14, 26), 8) > .55); moss = (np.abs(a) < 75) & (fbm(c.P, (7, 7, 11), 31) > .63)
        v = np.where(under, .06 + .14 * (fbm(c.P, 6, 4) - .5) - .24 * ((c.P[:, 2] / 5.3) % 1 > .84), -.20 * gap + .15 * (one - .5) + cold - .07 * big + .10 * (np.abs(a) > 95) + slash(c.P)); return v, 1, np.where(under, 2, np.where(moss & (slash(c.P) == 0), 1, 0))
    def plate(c): return -.06 + .22 * (.5 - c.v) + .16 * (fbm(c.P, (3, 3, 4), 9) - .5) + .14 * (np.minimum(c.u, 1 - c.u) * c.w < 1) - .06
    def skull(c): d, e, k = cells(c.P, (4.2, 3.6, 5), 4); return .20 * (k - .5) - .24 * (e < .09) + .12 * (fbm(c.P, 8, 5) - .5) + .30 * (np.abs(c.P[:, 0] * .8 + c.P[:, 2] * .35 + 15) < .55) * (c.P[:, 1] > 6)
    def eye(c):
        """An iris like molten gold round one upright slit; darker at its rim."""
        x, y = (c.u - .5) * c.w, (c.v - .5) * c.h; q = np.hypot(x / c.w, y / c.h) * 2; r = np.arctan2(y, x); v = .58 - .55 * q ** 2 + .07 * np.sin(r * 17) ; return np.where(np.abs(x) < c.w * .085 * (1 - (2 * y / c.h) ** 2) + .01, -.7, np.where((x < -c.w * .12) & (x > -c.w * .3) & (y < -c.h * .16) & (y > -c.h * .32), .6, v))
    M = {'hide': Mat(G, hide, extra=(MOSS, PALE), grain=.5, ao=.5), 'plate': Mat(G, plate, light=1.3, grain=.5), 'under': Mat(PALE, lambda c: .16 * (.5 - c.v) + .14 * (fbm(c.P, 5, 4) - .5) - .22 * (c.v > .88), grain=.5), 'crest': Mat('1c0f10 35191a 5a2b24 86502f b58349', lambda c: .25 * np.sin(c.P[:, 2] * 1.5) * .5 + .2 * (.6 - c.v)), 'skull': Mat(G, skull, light=1.15, grain=.5), 'lip': Mat(PALE, lambda c: .1 * (noise(c.P, 2, 3) - .5) - .22),
         'skin': Mat('1c0f10 33191b 552a27 7c4333 9f6a48', lambda c: (.22 * (c.v - .5) + .15 * np.sin(c.x * 1.3), np.where((c.v > .45 + .55 * noise(np.stack([c.x, c.x * 0, c.P[:, 2] * 0 + 3], 1), 2.2, 5)) | (noise(c.P, (1.5, 2.5, 1.5), 9) > .86), 0, 1))), 'horn': Mat('241b14 46382a 6f5d44 9a8764 c3b289 e3d8b6', lambda c: .16 * np.sin(c.v * c.h * 1.5) + .25 * (fbm(c.P, 2, 3) - .5) - .05), 'fang': Mat('8f8462 b8ad86 d8d2a8 f3efda fffdf2', lambda c: .12 - .2 * c.v), 'gum': Mat('240b10 45161e 6e2730 9a4046 c26a66', lambda c: .2 * (fbm(c.P, 3, 2) - .5) + .1), 'tongue': Mat('1a0b14 33142a 57203f', lambda c: .2 * c.v),
         'eye': Mat('140a02 7a4306 c88410 f0b81c fbdc48 fff6a8', eye, glow=1, ao=0, grain=.3), 'iris': Mat('5a2c04 a8660c d89a14', lambda c: .1, glow=.7, ao=0), 'hot': Mat('7a3a04 f0b81c fff0a0 ffffff', lambda c: eye(c) + .22, glow=1, ao=0, grain=0), 'glare': Mat('e8a010 ffe870', lambda c: .3, glow=1, ao=0), 'scar': Mat('3a3332 5f5552 8b7f78 b5aaa0 d8cfc4', lambda c: .3 * (noise(c.P, 1.4, 3) - .5) - .3 * (np.abs(c.v - .55) < .05), ao=.5), 'socket': Mat('040605 0a100d 101a15', lambda c: 0)}
    m = Sculpt('basilisk', (1024, 512), M); m.bone('root', None, (0, 0, 0)); m.bone('head', 'root', (0, 0, 0)); k = m.bone('skull', 'head', (0, 2, 10)); rg = np.random.default_rng(3)
    S = [half(14, 9.6, 11, -.6), half(6, 11.6, 13, -.4), half(-3, 12.2, 14, -.2), half(-11, 11, 13, 0), half(-18, 9.2, 10.6, 0, .9), half(-25, 7.6, 8.4, .1, .9), half(-31, 6.5, 6.8, .2), half(-36, 5.0, 5.2, .4), half(-38.6, 3.2, 3.2, .6)]
    loft(m, k, S, 'skull', 2.4, over=1.1, skip={(3, 1), (3, 5)}); tube(m, k, [(0, 5, 12), (0, 5, -14)], [16, 15], 'socket', up=(0, 1, 0), flat=.7); tube(m, k, [(0, 2.6, -14), (0, 2.0, -34)], [11, 5.4], 'socket', up=(0, 1, 0), sides=6, flat=.6); put(m, k, (0, 2, -39), (5, 2.6, 1.6), 'skull', frame((0, 1, .3))); m.mid(k, (0, .3, -12), (15, 1.2, 40), 'gum')
    for s in (-1, 1):
        o = unit((s * .80, .12, -.60)); c = V(9.0 * s, 7.6, -14.4); F = frame((0, 1, 0), o); put(m, k, c - o * .6, (7.6, 7.2, 2.4), 'socket', F); put(m, k, c + o * .5, (5.2, 5.2, 1.4), 'iris', F); put(m, k, c + o * 1.1, (4.4, 4.6, 1.4), {'s': 'eye', '*': 'iris'}, F, dens=3)      # a bulging eye, turned to the front
        bar(m, k, c + o * .6 + V(-4.0 * s, 1.7, -3.6), c + o * .4 + V(1.0 * s, 4.1, 2.2), (4.6, 2.2), 'skull', up=(0, 1, 0), over=.8); bar(m, k, c + o * .2 + V(.9 * s, 4.0, 1.6), c + V(2.4 * s, 4.2, 8.4), (4, 2.2), 'skull', up=(0, 1, 0), over=.5); bar(m, k, c + o * 1.3 + V(-3.2 * s, 1.4, -2.6), c + o * 1.2 + V(1.6 * s, 2.9, 1.7), (1.5, 1.9), 'plate', up=(0, 1, 0), over=.6); bar(m, k, c + o * .9 + V(-3.4 * s, -3.4, -2.2), c + o * .6 + V(2.6 * s, -3.0, 3), (2, 1.8), 'plate', up=(0, 1, 0), over=.6)       # heavy lids
        put(m, k, (2.7 * s, 4.2, -38.4), (1.7, 1.1, .8), 'socket', frame((.3 * s, 1, .4)))
        for i in range(6): put(m, k, (S[3 + min(i // 1, 4)][6 if s > 0 else 1][0] * .97, 1.6, -9 - 4.4 * i), (2.0, 2.7, 4.5), 'lip', frame((.15 * s, 1, 0)))                         # scales along the lip
        for i, (x, y, z, l, up, out) in enumerate(((6.5, 13.5, -1, 19, .55, .18), (10.5, 11.5, 3, 24, .42, .55), (12, 7, 6, 17, .12, .75), (11.6, 2.6, 7, 12, -.15, .8), (3.4, 14.5, -6, 10, .8, .1))):       # a crown of horns, no two alike
            l *= 1 + .12 * s * (-1) ** i; d = unit((s * out, up, 1)); p = V(x * s, y, z); P = curve([p - d * 2, p + d * l * .45 + V(0, .10 * l, 0), p + d * l + V(-s * .12 * l, .02 * l, 0)], 4); tube(m, k, P, [4.6 * l / 20 + 1, 3.6 * l / 20 + .8, 2.6 * l / 20 + .5, 1.6 * l / 20 + .4, .7], 'horn', up=(0, 1, 0), sides=6 if l > 15 else 4)
            if i < 3: nx = ((10.5, 11.5, 3), (12, 7, 6), (11.6, 2.6, 7))[i]; q = V(nx[0] * s, nx[1], nx[2]); d2 = unit((s * (.55, .75, .8)[i], (.42, .12, -.15)[i], 1)); [put(m, k, (p + d * t + q + d2 * t) / 2, (np.linalg.norm(p + d * t - q - d2 * t) + .6, 5.4, 0), 'skin', frame(-(d + d2), np.cross(d + d2, p - q))) for t in (3, 7.4)]      # torn skin between them
        f = m.bone('fang' + ('_r' if s < 0 else '_l'), k, (5.0 * s, 1, -32)); tube(m, f, curve([(5.0 * s, 1.4, -32), (5.2 * s, -4, -33), (5.0 * s, -10.5, -30.4)], 4), [3, 2.7, 2.1, 1.3, .4], 'fang', up=(0, 0, 1), sides=6); put(m, k, (4.9 * s, .6, -31.8), (3.6, 1.8, 4), 'gum', frame((0, 1, 0)))
        [bar(m, k, (x * s, .4, z), ((x - .3) * s, -l, z + .7), 1.3, 'fang', roll=45) for x, z, l in ((6.9, -26, 3), (7.6, -22, 2.4), (8.4, -18, 3.2), (8.9, -14, 2.2), (9.2, -10, 2.6), (2.2, -37, 2.6))]
    scar = m.bone('scars', k, (0, 7, -12))                            # the lids, shut for good
    for s in (-1, 1): o = unit((s * .80, .12, -.60)); c = V(9.0 * s, 7.6, -14.4) + o * 1.9; F = frame((0, 1, 0), o); put(m, scar, c + V(0, 1.5, 0) - o * .3, (6.4, 3.6, 1.8), 'plate', frame(V(0, 1, 0) - o * .3, o)); put(m, scar, c + V(0, -1.7, 0) - o * .3, (6.2, 3.2, 1.6), 'scar', frame(V(0, 1, 0) + o * .3, o)); [bar(m, scar, c + F[0] * x + V(0, 3.6, 0) + o * .35, c + F[0] * (x + 1.4) + V(0, -4.4, 0) + o * .3, (.6, .7), 'gum', up=o) for x in (-2.2, -.5, 1.2)]
    gaze = m.bone('glare', k, (0, 7.6, -14))                           # only while it looks at somebody
    for s in (-1, 1):
        o = unit((s * .80, .12, -.60)); c = V(9.0 * s, 7.6, -14.4) + o * 1.75; F = frame((0, 1, 0), o); put(m, gaze, c, (4.9, 5.1, .9), {'s': 'hot', '*': 'glare'}, F, dens=3); ring(m, gaze, c - o * .2, 3.1, (.5, .5), 'glare', 10, axis=o, up=(0, 1, 0))      # wide open, and white-hot
    for i, (h, z) in enumerate(((5, -17), (7, -12), (10, -7), (12, -1), (11, 5), (9, 10))): tube(m, k, [(0, 9.5 + i * .6, z - 1), (0, 11 + h * .6, z + 2.4), (0, 10.6 + h, z + 6)], [3.2, 2.2, .5], 'crest', up=(1, 0, 0), sides=4, flat=.5)
    j = m.bone('jaw', k, (0, 0, 6)); low = lambda z, w, h: [V(x * w, -.4 - v * h, z) for x, v in ((-.98, 0), (-.90, .62), (-.42, 1), (.42, 1), (.90, .62), (.98, 0))]
    loft(m, j, [low(12, 9.4, 6.6), low(3, 10.6, 7), low(-8, 9.6, 6.4), low(-20, 7.4, 5.2), low(-30, 5.8, 4), low(-36.4, 3.6, 2.6)], lambda r, i: 'under' if i in (1, 2, 3) else 'skull', 1.8, over=1); m.mid(j, (0, -1.4, -4), (17.4, 1.2, 20), 'gum'); m.mid(j, (0, -1.3, -23), (11.6, 1.2, 22), 'gum'); m.mid(j, (0, -1.4, -35.6), (6, 1.6, 2), 'skull')
    for s in (-1, 1): [bar(m, j, (x * s, -1, z), ((x - .2) * s, l - .6, z + .8), 1.5 if l > 4 else 1.2, 'fang', roll=45) for x, z, l in ((3.4, -34.6, 6.5), (5.2, -30, 3), (6.0, -26, 3.6), (6.8, -22, 2.6), (7.6, -17, 3.2))]; [put(m, j, (S[3 + i][6 if s > 0 else 1][0] * .88, -1.9, -11 - 5.6 * i), (1.7, 2.6, 5.4), 'lip', frame((-.2 * s, 1, 0))) for i in range(4)]
    t = m.bone('tongue', j, (0, -.6, -16)); m.box(t, (-1.3, -1, -34), (2.6, .9, 20), 'tongue'); [tube(m, t, [(.5 * s, -.6, -33), (1.6 * s, -.4, -37), (3 * s, .5, -40)], [1.3, .9, .4], 'tongue', up=(0, 1, 0), sides=4) for s in (-1, 1)]
    n = 26
    for i in range(n):
        t = i / (n - 1); r = 10.8 * (.84 + .30 * math.sin(math.pi * min(1, t * 1.6))) if t < .45 else 11.4 * max(0, 1 - (t - .45) / .55) ** .72 + 1.7; z = 20 + 16 * i; b = body(m, i, r, 16, z, 'hide', 1.05)
        for q in (-1, 1) if t < .9 else (0,):                          # belly plates, each over the next, and bigger scales on the back
            zz = z + 4 * q; [put(m, b, (math.sin(a) * r * .97, -math.cos(a) * r * .90, zz), (r * .78, 9.2, 1.5), 'under', frame((0, .11, 1), (math.sin(a), -math.cos(a), 0))) for a in (-.72, 0, .72)]
            if t < .8:
                for a in (-.95, -.34, .34, .95) if q > 0 else (-.64, .0, .64): a += .05 * rg.uniform(-1, 1); u = V(math.sin(a), math.cos(a) * .92, 0); put(m, b, u * (r * 1.0 + .1), (r * .40, 7.6 * rg.uniform(.85, 1.1), 1.7), 'plate', frame((u[0] * .22, u[1] * .22, 1), u)); m.jobs[-1][1]['origin'][2] += 0; c = m.jobs[-1][1]; c['origin'] = [c['origin'][0], c['origin'][1], round(c['origin'][2] + zz, 3)]; c['pivot'] = [c['pivot'][0], c['pivot'][1], round(c['pivot'][2] + zz, 3)]
        if t < .82 and i % 1 == 0:
            for q in (-1, 1): h = (9 - 8.5 * t) * (1 if (i * 2 + q) % 3 else .62) * rg.uniform(.85, 1.1); tube(m, b, [(0, r * .86, z + 4 * q - 2.5), (0, r * .9 + h * .55, z + 4 * q + .8), (0, r * .9 + h, z + 4 * q + 5)], [3.4 - 1.5 * t, 2.4 - t, .5], 'crest', up=(1, 0, 0), sides=4, flat=.5)
            put(m, b, (0, r * .9 + 2.4 - 1.6 * t, z + 1.5), (11, 5.2 - 3.4 * t, 0), 'skin', frame((0, -1, 0), (1, 0, 0)))
    m.bake((60, 12, 2)); K = lambda *k: {'rotation': {t: (a, 0, 0, *e) for t, a, *e in k}}; put_ = lambda v: {0.: (v, v, v)}
    snake_anims('basilisk', 42, {'blind': {'length': 2.4, 'bones': {'skull': {'rotation': {0: (0, 0, 0), .2: (-40, 0, 0, 'easeOutCubic'), .6: (-34, 34, 10, 'easeInOutSine'), 1: (-34, -34, -10, 'easeInOutSine'), 1.5: (-20, 24, 6, 'easeInOutSine'), 2.4: (0, 0, 0, 'easeInOutSine')}}, 'jaw': {'rotation': {0: (3, 0, 0), .2: (44, 0, 0, 'easeOutCubic'), 1.5: (40, 0, 0), 2.4: (3, 0, 0, 'easeInOutSine')}}}}},
        {'fang': {'idle': K((0, 58), (4, 58)), 'open': K((0, 58), (.5, 58), (.75, -6, 'easeOutBack'), (.8, -6)), 'bite': K((0, -6), (.3, -4), (.9, 58, 'easeInOutSine')), 'stunned': K((0, 30), (1.6, 30)), 'pain': K((0, 58), (.15, 10), (.7, 58)), 'death': K((0, 58), (.3, 0), (3, 30)), 'blind': K((0, 58), (.25, 0), (1.6, 0), (2.4, 58))}, 'glare': {'open': {'scale': {0: (.2, .2, .2), .5: (1, 1, 1, 'easeOutCubic'), .8: (1, 1, 1)}}}}); return m

def nagini():
    B = '14140c 24240f 3a3a1e 5c5a32 737045 8f8a5c b3ab7a'; DARK = '120b12 22141f 3a2236 5a3a5c 765278'; CREAM = '6e6038 8a7a48 b4a46c dccf9c'; PALE = '5c5238 84764e ab9c6e cdbf93 e8deba'
    def hide(c):
        """Olive, with a chain of large purple-brown diamonds edged in cream along the back and smaller ones between them on the flanks; a wet light runs along the spine."""
        a, r = round_(c); z = c.P[:, 2]; u = np.abs(a) / 62; d = np.abs((z / 21 + 1000) % 1 - .5) * 2 + u; w = np.abs(np.abs(a) - 100) / 24; e = np.abs((z / 21 + 1000.5) % 1 - .5) * 2.6 + w; gap, one = rows(a / 21, z, 1, 1.9); under = np.abs(a) > 138; dia = (d < .74) | (e < .62); rim = ~dia & ((d < .98) | (e < .96)); v = -.17 * gap + .12 * (one - .5) + .22 * np.exp(-((a - 14) / 9) ** 2) * (r > 1) + .05 * (fbm(c.P, 7, 5) - .5) - .12 * (d < .34)
        return np.where(under, .12 - .22 * ((z / 2.4) % 1 > .72), v), 1, np.where(under, 3, np.where(dia, 1, np.where(rim, 2, 0)))
    def skull(c):
        x, z = np.abs(c.P[:, 0]), c.P[:, 2]; gap, one = rows(c.P[:, 0] + .3 * c.P[:, 1], z, 1.15, 1.25); arrow = np.abs(x - 1.1 - .30 * (z + 12)) < .55; band = (np.abs(c.P[:, 1] - 2.6 - .10 * (z + 7)) < .65) & (z > -6) & (x > 3); return -.13 * gap + .12 * (one - .5) + .12 * np.exp(-((x - .7) / .8) ** 2), 1, np.where(arrow & (c.n[1] > .3) | band, 1, np.where((np.abs(x - 1.95 - .30 * (z + 12)) < .32) & (c.n[1] > .3), 2, 0))
    def eye(c): x, y = (c.u - .5), (c.v - .5); q = np.hypot(x, y) * 2; return np.where(np.abs(x) < .10 * (1 - (2 * y) ** 2) + .01, -.8, np.where((x < -.14) & (x > -.3) & (y < -.12) & (y > -.3), .7, .48 - .5 * q ** 2))
    M = {'hide': Mat(B, hide, extra=(DARK, CREAM, PALE), grain=.3, ao=.45), 'skull': Mat(B, skull, extra=(DARK, CREAM), light=1.2, grain=.3), 'brow': Mat(B, lambda c: .05 + .2 * (noise(c.P, 1, 4) - .5) + .1 * (c.n[1] > .4)), 'lip': Mat(PALE, lambda c: -.08 - .25 * ((c.P[:, 2] / 1.6) % 1 > .8)), 'white': Mat('3a1804 7c3206 a8520a', lambda c: .1, glow=.5, ao=0), 'eye': Mat('160602 7c3206 c8680c f0a020 ffd050 fff2b0', eye, glow=.9, ao=0, grain=.3), 'fang': Mat('a39a78 d2caa6 f3efda ffffff', lambda c: .2 - .1 * c.v), 'gum': Mat('4a1622 7c2c3c a84a58 cc747c eda8a8', lambda c: .22 * (noise(c.P, 1.6, 2) - .5) + .35 * (noise(c.P, (.8, .8, 2.4), 8) > .78)), 'tongue': Mat('1a0b14 33142a 57203f', lambda c: .2 * c.v), 'dark': Mat('060604 0e0e0a', lambda c: 0), 'under': Mat(PALE, lambda c: -.18 * ((c.P[:, 2] / 2) % 1 > .72))}
    m = Sculpt('nagini', (512, 512), M); m.bone('root', None, (0, 0, 0)); m.bone('head', 'root', (0, 0, 0)); k = m.bone('skull', 'head', (0, .5, 4))
    S = [half(8.5, 2.7, 4.4, -.4), half(5.6, 3.4, 4.9, -.4), half(3.2, 6.0, 5.2, -.5), half(.4, 6.7, 5.4, -.4), half(-3, 5.9, 5.3, -.2), half(-6, 4.7, 5.0, 0), half(-9, 3.7, 4.3, .2), half(-11.8, 2.9, 3.5, .3), half(-13.8, 1.9, 2.4, .6)]
    loft(m, k, S, 'skull', 1.1, over=.5, dens=2, skip={(5, 1), (5, 5)}); tube(m, k, [(0, 2, 7), (0, 2, -11)], [5.6, 4.2], 'dark', up=(0, 1, 0), sides=6, flat=.7); put(m, k, (0, 1.8, -14), (3, 2, .9), 'skull', frame((0, 1, .35)), dens=2); m.mid(k, (0, -.1, -3.4), (7.4, .7, 11), 'gum'); m.mid(k, (0, .2, -10.6), (4.6, .7, 5), 'gum')
    for s in (-1, 1):
        o = unit((s * .80, .22, -.56)); c = V(4.0 * s, 2.95, -7.4); F = frame((0, 1, 0), o); put(m, k, c - o * .3, (3, 2.8, 1), 'dark', F); put(m, k, c + o * .3, (2.3, 2.1, .8), 'white', F); put(m, k, c + o * .55, (1.9, 1.8, .7), {'s': 'eye', '*': 'white'}, F, dens=6)
        bar(m, k, c + V(-1.5 * s, .75, -2.5), c + V(.35 * s, 1.65, 1.2), (1.7, .8), 'skull', up=(0, 1, 0), over=.3, dens=2); bar(m, k, c + V(.25 * s, 1.6, .9), c + V(.9 * s, 1.5, 4.0), (1.5, .8), 'skull', up=(0, 1, 0), over=.2, dens=2); bar(m, k, c + o * .55 + V(-1.0 * s, .55, -1.3), c + o * .5 + V(.5 * s, 1.15, .9), (.6, .7), 'brow', up=(0, 1, 0), over=.3, dens=2); bar(m, k, c + o * .3 + V(-1.3 * s, -1.5, -1.4), c + o * .2 + V(1.1 * s, -1.4, 1.6), (.8, .8), 'brow', up=(0, 1, 0), dens=2)
        put(m, k, (3.15 * s, 2.0, -10.3), (.95, .95, .8), 'dark', frame((0, 1, .2), (s * .8, .1, -.6), 45)); put(m, k, (1.25 * s, 2.3, -14.1), (.7, .55, .5), 'dark', frame((.3 * s, 1, .3)))
        for i in range(8): z = -12.6 + 2.0 * i; w = np.interp(-z, [-4, -.4, 3, 6, 9, 11.8, 13.8], [5.6, 6.1, 5.3, 4.2, 3.35, 2.6, 1.7]); put(m, k, (w * s, .25, z), (.8, 1.1, 2.1), 'lip', frame((.1 * s, 1, 0), (1, 0, 0)), dens=2) if False else put(m, k, (w * s, .3, z), (.9, 1.1, 2.1), 'lip', frame((.1 * s, 1, 0)), dens=2)
        f = m.bone('fang' + ('_r' if s < 0 else '_l'), k, (2.0 * s, .2, -11)); tube(m, f, curve([(2.0 * s, .4, -11), (2.05 * s, -2.2, -11.9), (1.95 * s, -5.2, -10.6)], 4), [1.2, 1.1, .85, .55, .2], 'fang', sides=4, dens=2); put(m, k, (1.95 * s, .1, -10.9), (1.5, 1.0, 1.9), 'gum', frame((0, 1, 0)), dens=2); [bar(m, k, (x * s, 0, z), (x * s, -1, z + .4), .45, 'fang') for x, z in ((2.9, -8), (3.3, -6), (3.7, -4))]
    j = m.bone('jaw', k, (0, -.2, 2)); low = lambda z, w, h: [V(x * w, -.5 - v * h, z) for x, v in ((-.98, 0), (-.86, .6), (-.4, 1), (.4, 1), (.86, .6), (.98, 0))]
    loft(m, j, [low(6, 3, 2.8), low(3, 5.4, 2.8), low(-1, 5.6, 2.6), low(-6, 4.2, 2.1), low(-10.4, 2.9, 1.6), low(-13, 1.8, 1.1)], lambda r, i: 'under' if i in (1, 2, 3) else 'skull', .9, over=.4, dens=2); m.mid(j, (0, -.8, -1.6), (8.4, .6, 8.4), 'gum'); m.mid(j, (0, -.8, -8.6), (5.2, .6, 7.6), 'gum'); [bar(m, j, (x * s, -.6, z), (x * s, .7, z + .3), .5, 'fang') for s in (-1, 1) for x, z in ((1.5, -12), (2.3, -10), (2.9, -8), (3.4, -6))]
    t = m.bone('tongue', j, (0, -.2, -6)); m.box(t, (-.5, -.5, -14.5), (1, .4, 9), 'tongue'); [tube(m, t, [(.2 * s, -.3, -14), (.7 * s, -.2, -16.4), (1.5 * s, .3, -18.2)], [.55, .4, .2], 'tongue', up=(0, 1, 0), sides=4) for s in (-1, 1)]
    for i in range(30): t = i / 29; r = (2.7 + 2.7 * math.sin(math.pi / 2 * min(1, t / .42)) ** 1.2) if t < .5 else 5.4 * max(0, 1 - (t - .5) / .5) ** .85 + .55; body(m, i, r, 4.8, 8 + 4.8 * i, 'hide', 1.07, dens=2)
    K = lambda *k: {'rotation': {t: (a, 0, 0, *e) for t, a, *e in k}}; m.bake((24, 6, 1))
    snake_anims('nagini', 52, {},  {'fang': {'idle': K((0, 72), (4, 72)), 'open': K((0, 72), (.45, 72), (.7, -14, 'easeOutBack'), (.8, -14)), 'bite': K((0, -14), (.3, -8), (.9, 72, 'easeInOutSine')), 'stunned': K((0, 40), (1.6, 40)), 'pain': K((0, 72), (.15, 0), (.7, 72)), 'death': K((0, 72), (.3, -10), (3, 20))}}, shut=-3.5); return m

def firesnake():
    """Coal on the outside, fire in every gap, and near the head almost white. Flames are tongues of their own, each with its own time."""
    R = '4a0904 84180a b8300c e65a12 ff8a20 ffb840 ffdf78 fff3c0 fffdf0'; CRUST = '0c0303 1a0604 300a06 561008 8c200a c8440e'
    heat = lambda c: np.clip(1 - (c.P[:, 2] - 4) / 200, 0, 1)
    def fire(c): h = heat(c); return -.06 + .26 * h + .26 * (fbm(c.P, (4, 7, 4), 3) - .5)
    def crust(c): d, e, k = cells(c.P, (4.4, 4.4, 5.2), 6); h = heat(c); return np.where(e < .05 + .07 * h, .30 + .34 * h, -.30 + .12 * (k - .5) + .16 * h + .14 * (noise(c.P, 1.6, 4) - .5))
    def lick(c): return .36 - .0028 * np.maximum(c.P[:, 2], 0) - .040 * np.maximum(np.hypot(c.P[:, 0], c.P[:, 1]) - 6, 0) + .12 * (noise(c.P, (1.5, 3, 1.5), 7) - .5)
    M = {'core': Mat(R, lambda c: -.06 + .44 * heat(c) ** 1.5 + .12 * (noise(c.P, 3, 3) - .5), glow=1, ao=0, light=0), 'fire': Mat(R, fire, glow=1, ao=0, light=0), 'lick': Mat(R, lick, glow=1, ao=0, light=0, grain=.4), 'crust': Mat(CRUST, crust, glow=.55, ao=.5, grain=.4), 'eye': Mat('fff6c4 ffffff', lambda c: .4, glow=1, ao=0), 'tooth': Mat('ff8a20 ffb840 ffdf78 fff6c4 ffffff', lambda c: .4 - .7 * np.abs(c.v - .5), glow=1, ao=0, light=0), 'dark': Mat('0a0202 180504', lambda c: 0)}
    m = Sculpt('fire_snake', (512, 256), M); m.bone('root', None, (0, 0, 0)); m.bone('head', 'root', (0, 0, 0)); k = m.bone('skull', 'head', (0, 1, 6)); flames = []; rg = np.random.default_rng(5)
    S = [half(8, 6.6, 8.6, -.4), half(3, 8.0, 10, -.3), half(-3, 8.2, 10.6, -.1), half(-9, 7.2, 9.6, 0), half(-15, 5.8, 7.2, .2), half(-20.4, 4.6, 5.6, .4), half(-24, 3, 3.6, .7)]
    loft(m, k, S, lambda r, i: 'crust' if (r * 3 + i) % 4 or i in (2, 3, 4) else 'fire', 1.5, over=.25, wide=.95, skip={(3, 1), (3, 5)}); tube(m, k, [(0, 4, 8), (0, 4.0, -9), (0, 2.5, -23)], [12, 11.2, 3.6], 'core', up=(0, 1, 0), flat=.60); put(m, k, (0, 2.4, -24.4), (4.4, 3, 1.4), 'crust', frame((0, 1, .3)))
    def tongue(bone, n, p, d, l, w, parent=None):
        """A flame: three tapering pieces that lean back."""
        p = V(*p); d = unit(d); b = m.bone(n, bone, p); P = [p - d * 1.2, p + d * l * .4, p + d * l * .74 + V(0, l * .04, l * .16), p + d * l + V(0, l * .06, l * .42)]; tube(m, b, P, [w, w * .78, w * .44, .3], 'lick', up=(0, 0, 1), sides=4, flat=.8, over=.05); flames.append(n)
    for s in (-1, 1):
        o = unit((s * .72, .1, -.68)); c = V(6.4 * s, 5.9, -11.6); F = frame((.42 * s, 1, .1), o); put(m, k, c - o * .5, (6, 4.2, 1.6), 'dark', F); bar(m, k, c + o * .6 - V(2.2 * s, 1.0, 1.9), c + o * .6 + V(1.5 * s, .9, 1.9), (1.05, .8), 'eye', up=o, over=.1)        # a slit, slanting down to the nose
        bar(m, k, c + o * .7 + V(-3.0 * s, .3, -2.9), c + o * .5 + V(1.2 * s, 2.6, 2.0), (3.2, 1.9), 'crust', up=(0, 1, 0), over=.6); bar(m, k, c + o * .3 + V(1.0 * s, 2.6, 1.6), c + V(1.9 * s, 2.2, 6.5), (2.8, 1.8), 'crust', up=(0, 1, 0), over=.4); bar(m, k, c + o * .8 + V(-2.2 * s, -2.6, -1.8), c + o * .4 + V(2.4 * s, -1.4, 3), (1.8, 1.8), 'crust', up=(0, 1, 0), over=.5); put(m, k, (1.7 * s, 4, -23.9), (1.1, .8, .8), 'dark', frame((.3 * s, 1, .4)))
        for i, (x, y, z, l) in enumerate(((3, 9.4, -4, 9), (6.6, 7.6, 0, 11), (7.6, 4, 3, 9), (4.4, 9, 4, 13), (6, 1.4, 5, 7))): tongue(k, f'lickh{i}' + ('_r' if s < 0 else '_l'), (x * s, y, z), (s * (.15 + .09 * i), .8 - .16 * i, .8), l, 3.2)
        tube(m, k, curve([(3.1 * s, .6, -20.4), (3.3 * s, -1.6, -21), (3.1 * s, -3.4, -20)], 3), [1.7, 1.4, .9, .3], 'tooth', sides=4); [bar(m, k, (x * s, .4, z), (x * s, -1.9 + .2 * i, z + .4), .9, 'tooth', roll=45) for i, (x, z) in enumerate(((4.7, -16.4), (5.3, -12.8), (5.8, -9)))]
    tongue(k, 'lickt', (0, 9.6, -7), (0, .8, .7), 10, 3.4); tongue(k, 'lickt2', (0, 10, 1), (0, .75, .7), 14, 4)
    j = m.bone('jaw', k, (0, 0, 4)); low = lambda z, w, h: [V(x * w, -.6 - v * h, z) for x, v in ((-.98, 0), (-.86, .66), (-.4, 1), (.4, 1), (.86, .66), (.98, 0))]
    loft(m, j, [low(6, 6, 4), low(-3, 6.4, 4.2), low(-11, 5, 3.4), low(-17, 3.9, 2.7), low(-21.6, 2.4, 1.8)], lambda r, i: 'fire' if (r + i) % 3 == 0 else 'crust', 1.2, over=.1, wide=.94); m.mid(j, (0, -1.6, -6), (8.6, 1.6, 20), 'core'); [bar(m, j, (x * s, -1, z), (x * s, 1.5, z + .3), .9, 'tooth', roll=45) for s in (-1, 1) for x, z in ((2.4, -20), (3.5, -16.4), (4.2, -12.8))]; m.bone('tongue', j, (0, 0, -10))
    for i in range(16):
        t = i / 15; r = 6.8 * (1 - t) ** .6 + 1.3; z = 14 + 12.5 * i; b = m.bone(f'seg{i}', 'root', (0, 0, z)); tube(m, b, [(0, 0, z - 7.2), (0, 0, z + 7.2)], [r * 1.72] * 2, 'core', up=(0, 1, 0), over=0)
        for q in range(2):                                              # plates of coal with gaps of light between them
            for a in range(7):
                if rg.random() < .07: continue
                u = 2 * math.pi * (a + .5 * q) / 7; o = V(math.sin(u), math.cos(u), 0); c = V(0, 0, z - 3.3 + 6.4 * q) + o * r * .98; put(m, b, c - o * .6, (r * .80 * rg.uniform(.84, 1), 5.5 * rg.uniform(.86, 1.08), 1.5), 'crust', frame((o[0] * .08, o[1] * .08, 1), o, rg.uniform(-5, 5)))
        for a, x in enumerate((-.9, 0, .9) if t < .75 else (0,)): u = x + rg.uniform(-.25, .25); o = V(math.sin(u), math.cos(u), .9); tongue(b, f'lick{i}x{a}', V(math.sin(u) * r * .8, math.cos(u) * r * .8, z - 4 + 4 * a), o, (12.5 - 6 * t) * rg.uniform(.7, 1.15), 3.3 - 1.6 * t)
        e = m.bone(f'spark{i}', b, (0, r, z)); [put(m, e, (rg.uniform(-r, r), r + rg.uniform(0, 4), z + rg.uniform(-5, 5)), (.7, .7, .7), 'lick', frame((1, 1, .4), (0, 0, 1), 40 * q)) for q in range(2)]
    m.bake((40, 10, 2)); alive = {}
    for i, n in enumerate(flames):                                     # every loop has room for whole waves: 4 s idle, 1.6 s stunned
        w = lambda a, p: math.sin(2 * math.pi * (a + p)); f = i * .618; alive[n] = {L: {'scale': {round(L * q / (8 * c), 3): (1, 1 + .26 * w(q / 8, f) + .12 * w(q / 4, f * 1.7), 1 + .12 * w(q / 8, f + .3), 'easeInOutSine') for q in range(8 * c + 1)}, 'rotation': {round(L * q / (8 * c), 3): (9 * w(q / 8, f + .2), 0, 11 * w(q / 8, f * 1.3), 'easeInOutSine') for q in range(8 * c + 1)}} for L, c in ((4, 5), (.8, 1), (.9, 1), (1.6, 2), (.7, 1), (3, 4))}
    for i in range(16): alive[f'spark{i}'] = {L: {'position': {0: (0, 0, 0), **{round(L * (q + p) / c, 3): v for q in range(c) for p, v in ((.96, (3 * math.sin(i), 15, 5)), (.98, (0, -2, 0)))}, L: (0, 0, 0)}, 'scale': {0: (1, 1, 1), **{round(L * (q + p) / c, 3): (v, v, v) for q in range(c) for p, v in ((.5, 1.2), (.96, 0), (.98, 0))}, L: (1, 1, 1)}} for L, c in ((4, 3), (.8, 1), (.9, 1), (1.6, 1), (.7, 1), (3, 2))}
    snake_anims('fire_snake', 40, None, None, alive); return m

def lay(m, step, n, rise=0, amp=1.2, size=1):
    """The body as the client would lay it, for a picture: {bone: (pos, rot)} written straight into a copy of the rest pose."""
    import copy; q = copy.deepcopy(m); q.img, q.glow = m.img, m.glow; pts = [np.array([amp * 16 * math.sin(i * .5), max(0, rise * 16 * (1 - i / 4) ** 2 if i < 4 else 0), i * step]) for i in range(n + 1)]
    for i in range(n):
        a, b = pts[i], pts[i + 1]; d = b - a; c = (a + b) / 2; an = {'rotation': {0: (-math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))) * -1, math.degrees(math.atan2(d[0], d[2])), 0)}, 'position': {0: tuple(c + [0, m.base, step * .3 - m.bones[f'seg{i}']['pivot'][2]])}}; q.extra_anim = getattr(q, 'extra_anim', {'bones': {}}); q.extra_anim['bones'][f'seg{i}'] = an
    q.extra_anim['bones']['scars'] = {'scale': {0: (0, 0, 0)}}; q.extra_anim['bones']['head'] = {'position': {0: (0, rise * 16 + m.base - 3, 0)}}; return q

if __name__ == '__main__':
    d = sys.argv[1]
    for n, f, step, k, base, size in (('basilisk', basilisk, 16, 26, 9, 9), ('nagini', nagini, 4.8, 30, 4.5, 4), ('fire_snake', firesnake, 12.5, 16, 7, 6)):
        m = f(); m.base = base; q = lay(m, step, k, 1.6 if n != 'nagini' else .8, 1.6 if n == 'basilisk' else .6); an = q.extra_anim; hy = (1.6 if n != 'nagini' else .8) + base / 16
        sheet(f'{d}/{n}.png', [('all', view(q, an, yaw=50, pitch=22)), ('front', view(q, an, yaw=20, pitch=8, at=(0, hy, 0), dist=size)), ('side', view(q, an, yaw=75, pitch=10, at=(0, hy - .4, 0), dist=size * 1.5)), ('open', view(q, an, yaw=-25, pitch=-2, at=(0, hy, 0), dist=size * .9, extra={'jaw': (40, 0, 0), 'skull': (-16, 0, 0)})), ('top', view(q, an, yaw=15, pitch=55, dist=size * 2, at=(0, 1, -2))), ('tex', m.img.convert('RGB').resize((520, 520 * m.tex[1] // m.tex[0]), 0).crop((0, 0, 520, 520)))], 3)
