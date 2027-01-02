"""The Death Eaters: three people under the same hood. A thin tall one behind a silver skull, a broad one behind an iron grille, a bent one behind cracked bone.
Hood: pointed arches one behind the other. Mask: plates on a curved face, with real holes where the eyes are. Robe and cloak: chains of cloth. The light at the wand grows while they cast.

  python eaters.py [folder for pictures]"""
import math, sys
from forms import *
from voldemort import Sculpt2, weave, ragged, strip, around, finer
from robes import key, Z

CLOTH = ('06070a 0c0e13 141820 1d222c 29303c 384250 4c5868', '070808 0e0f11 17191b 212426 2e3234 3f4446 555b5c', '080706 100e0d 1a1715 25211e 332d29 463e38 5d534a')
INNER = '040406 090a0e 0f1117 171a22'
METAL = ('1b1d24 3a3e48 646a76 9298a2 bcc1c6 dfe2e2 f7f7f2', '191c20 2f343b 4b525b 6b737d 8c959e aeb7be d6dde0', '2a2119 53443400 87735a b09c7c cfbf9e e6dabd f6eed8'.replace('53443400', '534434'))
STEP, WARD, KILL = 'f3ebd2 fffdf4', '2f7fe0 5aa0f0 a8d4ff', '12c84a 38ff6a c8ffd2'
def hem(seed, base):
    """Cloth that catches a little cold light along its edges."""
    def f(c):
        v = base(c); v, a = v if isinstance(v, tuple) else (v, 1); e = np.minimum(c.u, 1 - c.u) * c.w / 2; return v + .10 * (e < .5) * (noise(c.P, (2, 6, 2), seed + 40) > .35) + .05 * (c.n[1] > .3), a
    return f
def engraved(v, H):
    """What is cut into the metal: painted by its place on the face, so that it runs from plate to plate."""
    def f(c):
        x, y = np.abs(c.P[:, 0]), (c.P[:, 1] - H) ; worn = .20 * (fbm(c.P, (1.6, 2.2, 1.6), 5 + v) - .5) + .10 * c.n[1] - .05 * np.abs(c.n[0]); side = c.P[:, 0]
        if v == 0:                                                    # a skull: teeth, hollow cheeks, a line that curls over the brow
            l = ((np.abs(x % .62 - .31) < .07) & (y < 1.55) & (y > .25) & (x < 1.75)) | (np.abs(y - 1.6) < .08) & (x < 2) | (np.abs(np.hypot(x - 1.35, y - 5.6) - 1.0) < .07) & (y > 5.1) | (np.abs(x - .30 - .10 * (y - 5)) < .06) & (y > 5.4); d = .16 * np.exp(-((x - 1.95) / .5) ** 2 - ((y - 2.5) / .7) ** 2)
        elif v == 1: l = (np.abs(y - 5.3) < .07) | (np.abs(y - 6.5) < .06) | (np.abs(x - 2.2) < .06) & (y > 2.5); d = .10 * (y < 2.6) + .12 * (noise(c.P, (.8, 1.8, .8), 8) > .72)    # iron, beaten and pitted
        else:                                                         # bone: grain, and half of it burnt
            g = np.abs(noise(np.stack([side, y, side * 0], 1), 1.7, 21) - .5); l = (g < .022) & (y > 1.2) | (np.abs(side - .35 - .5 * np.sin(y * 1.3)) < .09); d = .07 * np.sin(y * 7 + 2 * noise(c.P, 1.4, 3)) * .5 + .52 * (side > .35 + .5 * np.sin(y * 1.3)) * (1 - .35 * noise(c.P, 1.1, 14))
        return .10 + worn - .42 * l - d
    return f
BUILD = (dict(k=1.07, s=3.6, d=2.3, girth=2.9, arm=2.3, bend=(2, -2), hood=1.0, tip=3.4), dict(k=.98, s=5.2, d=3.2, girth=4.1, arm=3.3, bend=(3, -2), hood=1.12, tip=1.6), dict(k=.96, s=4.1, d=2.6, girth=3.2, arm=2.5, bend=(24, -20), hood=1.05, tip=4.4))
NAMES = ('death_eater', 'death_eater_1', 'death_eater_2')

def build(v):
    B = BUILD[v]; k, s, dp, g = B['k'], B['s'], B['d'], B['girth']; y = lambda q: q * k; MY = y(25.4); r = np.random.default_rng(4 + v); C = CLOTH[v]
    M = {'robe': Mat(C, hem(3 + v, weave(3 + v, .17)), light=1.15), 'fold': Mat(C, hem(9 + v, weave(9 + v, .2)), light=1.0), 'torn': Mat(C, ragged(5 + v, .30, .30)), 'torn2': Mat(C, ragged(15 + v, .12, .42)), 'inner': Mat(INNER, weave(7)), 'void': Mat('010102 030305', lambda c: 0, ao=0, light=0),
         'mask': Mat(finer(METAL[v], 24), engraved(v, MY - .3), light=1.15, ao=.75), 'trim': Mat(METAL[v], lambda c: .12 * (noise(c.P, (.7, .9, .7), 4) - .5) + .04, light=1.2), 'glint': Mat(('5f8298 a8c8da', 'd8401c ff9a5a', 'b7a23c f4e68a')[v], lambda c: .3, glow=1., ao=0), 'glove': Mat('0b0a0b 151315 221e20 332d2f 48403f', lambda c: .2 * (fbm(c.P, (1, 2, 1), 2) - .5) - .16 * (np.abs(c.v - .5) < .06)),
         'boot': Mat('0a0909 141211 211c19 312a25', lambda c: .2 * (noise(c.P, 1.4, 5) - .5)), 'wand': Mat(('17100b 2b1e14 463121 65492f', '0c0b0c 1a181a 2c292b 454043', '3a2c1c 5f4a30 8b7048 b2966a')[v], lambda c: .25 * np.sin(c.v * 14)), 'silver': Mat('2c3038 535964 868d98 bcc3ca e6eaec', lambda c: .2 * np.sin(c.x * 2)), 'belt': Mat('0b0908 18120e 271e17 3b2e23', lambda c: .1 * np.sin(c.x * 3)),
         'step': Mat(STEP, lambda c: .2, glow=1., ao=0), 'ray': Mat('c02018 ff4a30 ffb090', lambda c: .3 - .3 * np.abs(c.v - .5), glow=1., ao=0), 'ward': Mat(WARD, lambda c: .3 - .3 * np.abs(c.v - .5), glow=1., ao=0)}
    m = Sculpt2(NAMES[v], (256, 256), M); m.bone('root', None, (0, 0, 0)); hips = m.bone('hips', 'root', (0, y(14), 0))
    tube(m, hips, [(0, y(11.5), .1), (0, y(15.4), 0)], [g * 1.9, g * 1.75], 'robe', up=(0, 0, 1), flat=.72); ring(m, hips, (0, y(14.6), 0), g * .93, (.7, 1.3), 'belt', 8); put(m, hips, (.3, y(14.6), -g * .74 - .5), (1.5, 1.7, .5), 'silver', frame((0, 1, 0)), dens=2); bar(m, hips, (.9, y(14.4), -g * .74 - .5), (1.3, y(10.6), -g * .8 - .9), (.9, .3), 'belt')
    for q, d in (('_r', -1), ('_l', 1)): l = m.bone('leg' + q, hips, (1.7 * d, y(13), 0)); tube(m, l, [(1.7 * d, y(13), 0), (1.8 * d, y(7), .1), (1.8 * d, 2, 0)], [3.2, 2.9, 2.5], 'inner', sides=6); put(m, l, (1.8 * d, 1.1, -.9), (2.7, 2.2, 4.8), 'boot', frame((0, 1, 0))); put(m, l, (1.8 * d, .8, -3.3), (2.2, 1.5, 1.4), 'boot', frame((0, 1, -.25)))
    # the robe: an outer ring that is open in front, an inner one that is not
    for i in range(10): a, x, z = around(i, 10, g * .93, g * .72); w = 3.0 * g / 3.2; strip(m, hips, f'robe{i}', (x, y(14.2), z), (0, a, 0), 7 + (i % 2) * 2, (y(4.6), y(4.6), y(5.2) + (i * 7 % 5) * .35), (w, w + .7, w + 1.3), ('robe', 'fold', 'torn'), thick=.55, bend=-1.5)
    for i in range(6): a, x, z = around(i, 6, g * .7, g * .5, 30); strip(m, hips, f'under{i}', (x, y(13), z), (0, a, 0), 4, (y(6), y(6.2)), (3.1, 3.7), ('inner', 'torn'), thick=.4)
    chest = m.bone('chest', hips, (0, y(15), 0), (B['bend'][0], 0, 0)); tube(m, chest, [(0, y(14.6), 0), (0, y(18.4), -.1), (0, y(22.2), .1), (0, y(24.4), .3)], [g * 1.75, g * 1.9, s * 1.75, s * 1.3], 'robe', flat=.68)
    for i, (a, b, w) in enumerate((((-s * .8, 23.4, -dp * .75), (g * .5, 15.6, -g * .74), 2.0), ((s * .8, 23.2, -dp * .7), (-g * .55, 16.2, -g * .7), 1.8), ((-s * .4, 23.6, -dp * .8), (g * .2, 18, -g * .74), 1.4))): bar(m, chest, (a[0], y(a[1]), a[2] - .3), (b[0], y(b[1]), b[2] - .3 + .1 * i), (w, .7), 'fold', up=(0, 0, -1))      # laid over the breast, one side on the other
    for d in (-1, 1):                                                 # narrow shoulders, sloping
        for i, (t, q, h) in enumerate(((.62, 24.0, 2.6), (.98, 23.0, 2.6), (1.2, 21.6, 2.4))): put(m, chest, (s * t * d, y(q), .1), (s * .52 + .9, h, dp * 1.75 - .3 * i), 'robe', frame((math.sin(math.radians(24 + 17 * i)) * d, math.cos(math.radians(24 + 17 * i)), 0), (0, 0, 1)))
    for i in range(7): a, x, z = around(i, 7, s * 1.02, dp * .95, 360 / 14); strip(m, chest, f'mantle{i}', (x, y(24.2), z), (0, a, 0), 24 - 6 * (i in (1, 5)), (y(2.8), y(3.2) + .5 * (i % 3)), (s * .92 + .5, s * 1.05 + .7), ('robe', 'torn'), thick=.55, bend=8)
    n = 6; back = {0: 9.5, 1: 9, 2: 8.2}[v]
    for i in range(n):                                                # the cloak, in two layers that do not move together
        u = (i - (n - 1) / 2) / ((n - 1) / 2); strip(m, chest, f'cape{i}', (u * s * .95, y(23.6), dp * .82 - .7 * u * u + .3 * (i % 2)), (0, 180 + 26 * u, 0), 5 + 2 * (i % 2), (y(5.6), y(6), y(5.8), y(5.4) + (i * 5 % 4) * .5), (s * .5 + .9, s * .55 + 1.2, s * .6 + 1.6, s * .62 + 1.9), ('robe', 'fold', 'fold', 'torn') if i % 2 else ('fold', 'robe', 'torn', 'torn2'), thick=.55, bend=-1)
    # head: darkness, a mask before it, a hood far over both
    hz = -.6 - .1 * v; head = m.bone('head', chest, (0, y(24.4), hz), (B['bend'][1], 0, 0)); tube(m, head, [(0, y(23.6), hz + .4), (0, y(26), hz + .2), (0, y(29.4), hz + .2), (0, y(31.2), hz + .6)], [3.6, 4.6, 4.8, 3.2], 'void', sides=6)
    rows = (0, 1.5, 2.5, 3.55, 4.55, 5.7, 7.0); W = (1.25, 1.95, 2.35, 2.62, 2.62, 2.5, 1.7); D = (2.75, 3.05, 3.0, 2.75, 3.05, 2.95, 2.2); cols = (-1, -.68, -.40, -.10, .10, .40, .68, 1)
    if v == 1: rows = (0, 1.3, 2.6, 3.75, 4.3, 5.5, 6.9)
    def at(u, j): a = u * math.radians(74); return V(W[j] * math.sin(a) / math.sin(math.radians(74)) * 1.04, MY + rows[j] - .3, hz - .1 - D[j] * math.cos(a) * 1.08 + .1)
    for j in range(6):
        for i in range(7):
            u0, u1 = cols[i], cols[i + 1]; eye = j == 3 and i in (2, 4); nose = j == 2 and i == 3 and v == 0; gone = v == 2 and (j, i) in ((5, 6), (4, 6), (0, 5), (1, 6)); grille = v == 1 and j in (0, 1) and i in (2, 3, 4)
            if eye or nose or gone or grille: continue
            p = (at(u0, j) + at(u1, j)) / 2, (at(u0, j + 1) + at(u1, j + 1)) / 2; X = unit(at(u1, j) + at(u1, j + 1) - at(u0, j) - at(u0, j + 1)); Y = p[1] - p[0]; Y = unit(Y - X * (X @ Y)); O = np.cross(X, Y); O = O if O[2] < 0 else -O; w = max(np.linalg.norm(at(u1, q) - at(u0, q)) for q in (j, j + 1)); rot = r.uniform(-4, 4) if v == 2 else 0
            put(m, head, (p[0] + p[1]) / 2 - O * .22 + O * (.14 if v == 2 and r.random() < .25 else 0), (w * 1.05, np.linalg.norm(p[1] - p[0]) * 1.06, .45), 'mask', (np.cross(Y, O), Y, O), dens=3)
    e = MY + (3.75 if v == 1 else 3.75)
    for d in (-1, 1):
        put(m, head, (.74 * d, e, hz - 2.2), (.28, .2, .2), 'glint', frame((0, 1, 0)))        # an eye far behind the hole
        if v == 0: bar(m, head, (.25 * d, e + .75, hz - 3.42), (2.1 * d, e + 1.25, hz - 2.5), (.55, .55), 'trim', up=(0, 1, 0)); bar(m, head, (.7 * d, e - 1.15, hz - 3.25), (2.35 * d, e - .35, hz - 1.9), (.6, .55), 'trim', up=(0, 1, 0)); bar(m, head, (.34 * d, e - .2, hz - 3.4), (.52 * d, e - 1.9, hz - 3.5), (.32, .32), 'trim')
        if v == 1:
            bar(m, head, (.2 * d, e + .55, hz - 3.5), (2.5 * d, e + .8, hz - 1.9), (.5, .8), 'trim', up=(0, 1, 0)); [put(m, head, (x * d, MY + q, z), (.5, .5, .4), 'trim', frame((0, 1, 0), (x * d * .3, 0, -1), 45)) for x, q, z in ((1.5, 5.9, hz - 2.75), (2.35, 4.9, hz - 1.7), (2.1, 1.7, hz - 1.7))]
        if v == 2: bar(m, head, (.25 * d, e + .85 - .3 * d, hz - 3.3), (2.2 * d, e + .75 + .2 * d, hz - 2.2), (.6, .5), 'trim', up=(0, 1, 0)); bar(m, head, (.9 * d, MY + .1, hz - 2.6), (1.05 * d, MY - 1.5 + .5 * (d > 0), hz - 2.5), (.45, .35), 'trim')
    if v == 0: bar(m, head, (0, e + .9, hz - 3.4), (0, e - .5, hz - 3.75), (.5, .5), 'trim', roll=45)
    if v == 1:
        bar(m, head, (0, MY + 6.6, hz - 2.4), (0, e + .2, hz - 3.5), (.55, .55), 'trim', roll=45); bar(m, head, (0, e, hz - 3.5), (0, MY + 2.3, hz - 3.6), (.7, .6), 'trim', roll=45)
        for x in (-1.15, -.6, 0, .6, 1.15): bar(m, head, (x, MY + 2.5, hz - 3.25 + .1 * abs(x)), (x * .85, MY - .3, hz - 2.95 + .12 * abs(x)), .28, 'trim', roll=45)
        bar(m, head, (-1.5, MY + 1.1, hz - 3.1), (1.5, MY + 1.1, hz - 3.1), .26, 'trim')
    if v == 2: put(m, head, (1.7, MY + 5.6, hz - 2.5), (.9, .7, .35), 'mask', frame((.5, 1, .2), (.3, .2, -1)), dens=3)      # a splinter that still hangs on
    # the hood: pointed arches one behind the other, the first far in front of the face
    H = B['hood']; arches = ((-5.2, 3.05, 32.3, 24.6), (-3.6, 3.5, 34.3, 23.6), (-1.8, 3.75, 35.2, 23.2), (.2, 3.6, 34.8, 23.0), (2.0, 2.9, 33.0, 23.4), (3.3, 1.9, 30.8, 24.4))
    def arch(q):
        z, w, top, low = arches[q]; w *= H; f = lambda a, b: a + (b - a); T = y(top - 24.4) + y(24.4); Lo = y(low); h = T - Lo; return [V(d * w * x, Lo + h * u, hz + z + .9 * (1 - u) * (q == 0) + .5 * (u > .9) * (q == 0) * -1) for d, x, u in ((-1, .72, 0), (-1, .98, .26), (-1, .96, .56), (-1, .60, .83), (0, 0, 1), (1, .60, .83), (1, .96, .56), (1, .98, .26), (1, .72, 0))]
    for q in range(len(arches) - 1):
        A, Bq = arch(q), arch(q + 1)
        for i in range(8):
            p = [(A[i] + A[i + 1]) / 2, (Bq[i] + Bq[i + 1]) / 2]; Y = unit(A[i + 1] - A[i] + Bq[i + 1] - Bq[i]); X = p[1] - p[0]; X = unit(X - Y * (X @ Y)); O = np.cross(X, Y); c = (p[0] + p[1]) / 2; O = O if O @ (c - V(0, y(28), hz)) > 0 else -O; L = max(np.linalg.norm(A[i + 1] - A[i]), np.linalg.norm(Bq[i + 1] - Bq[i])); put(m, head, c - O * .3 + O * .12 * ((i + q) % 2), (np.linalg.norm(p[1] - p[0]) + .75, L * 1.10, .62), 'fold' if (i + q) % 2 else 'robe', (np.cross(Y, O), Y, O), dens=2)
    for w_, y0, y1 in ((3.6, 24.2, 28.4), (2.9, 27.6, 31)): bar(m, head, (0, y(y0), hz + 3.1), (0, y(y1), hz + 2.9), (w_ * H, .7), 'robe', dens=2)
    a = arch(0); [bar(m, head, a[i] + (0, 0, .1), a[i + 1] + (0, 0, .1), (.8, .8), 'fold', over=.25) for i in range(8)]                 # a thick hem round the opening
    tip = m.bone('peak', head, (0, y(33.2), hz + 1.6)); P = [V(0, y(33.4), hz + 1.0), V(.3, y(33.0), hz + 3.4), V(.5, y(31.6), hz + 3.6 + B['tip'] * .5), V(.4, y(29.4), hz + 3.7 + B['tip'] * .8)]; tube(m, tip, P, [4.2, 3.0, 1.9, .7], 'robe', up=(0, 1, 0), sides=6, dens=2)
    for q, d in (('_r', -1), ('_l', 1)):
        sx = (s * 1.18 + .3) * d; A = B['arm']; a = m.bone('arm' + q, chest, (sx, y(22.6), 0)); tube(m, a, [(sx, y(23), 0), (sx + .3 * d, y(19.4), .1), (sx + .3 * d, y(15.8), 0)], [A * 1.15, A * 1.02, A * .95], 'robe', sides=6, over=.2); put(m, a, (sx + .3 * d, y(17.2), -A * .4), (A * .8, 2.6, .8), 'fold', frame((0, 1, .12)))
        f = m.bone('fore' + q, a, (sx + .3 * d, y(16), 0)); X = sx + .3 * d; tube(m, f, [(X, y(16.4), 0), (X, y(13.4), 0), (X, y(11.4), .1)], [A * .95, A * 1.15, A * 1.5], 'robe', sides=6, over=.15); tube(m, f, [(X, y(13), 0), (X, y(9.9), 0)], [1.9, 1.7], 'glove', sides=6)
        for i in range(5): t, xx, zz = around(i, 5, A * .68, A * .68, 36 * i % 1); strip(m, f, f'slv{q}{i}', (X + xx, y(11.8), zz), (0, t, 0), 8, (y(1.8), y(2.4) + 1.6 * (i in (2, 3))), (A * .95, A * 1.1), ('robe', 'torn'), thick=.45, bend=-2)
        h = m.bone('hand' + q, f, (X, y(10.1), 0)); put(m, h, (X, y(9.0), -.1), (1.2, 2.5, 2.2), 'glove', frame((0, 1, 0)), dens=2)
        for i in range(4): zq = -1.0 + .62 * i; bar(m, h, (X - .1 * d, y(8.0), zq), (X - .5 * d, y(6.9), zq - .1), .56, 'glove', dens=2); bar(m, h, (X - .5 * d, y(6.95), zq - .1), (X - 1.15 * d, y(6.6) + .2 * i, zq - .2), .5, 'glove', dens=2)
        bar(m, h, (X - .2 * d, y(9.3), -1.0), (X - .9 * d, y(7.9), -1.7), .6, 'glove', dens=2)
    X = -(s * 1.18 + .6); wy = y(7.5); wx = X + .75; w = m.bone('wand', 'hand_r', (wx, wy, -.4)); tube(m, w, [(wx, wy, 1.8), (wx, wy, -1.8), (wx + (.25 if v == 2 else 0), wy + (.2 if v else 0), -5), (wx, wy, -9.4)], [1.05, .85, .62, .34], 'wand', up=(0, 1, 0), sides=6 if v else 4, dens=2); ring(m, w, (wx, wy, -1.5), .5, (.3, .35), 'silver', 6, axis=(0, 0, 1), up=(0, 1, 0)); put(m, w, (wx, wy, 2), (1.2, 1.2, .7), 'silver', frame((0, 1, 0), (0, 0, 1), 45)); m.bone('tip', w, (wx, wy, -9.6)); spark(m, w, (wx, wy, -9.9), (('step', 'step', 'ray'), ('ward', 'ward', 'ward')), .9)
    return m

SETS = ('step', 'ward')
REST = ({'arm_r': (-10, 0, 7), 'fore_r': (-20, 0, 0), 'wand': (38, 0, 0), 'arm_l': (4, 0, -5), 'fore_l': (-12, 0, 0)},
        {'arm_r': (-26, 0, 12), 'fore_r': (-44, 0, 0), 'wand': (50, 0, 0), 'arm_l': (-10, 0, -14), 'fore_l': (-40, 0, 0)},
        {'arm_r': (-44, 0, -4), 'fore_r': (-74, 0, 0), 'wand': (70, 0, 0), 'arm_l': (-36, 0, 6), 'fore_l': (-64, 0, 0)})
def anims(v):
    """Everybody strikes on the same ticks (cast 17, heavy 26, quick 8), but each in his own way."""
    a = Anim(REST[v]); r = REST[v]; to = lambda b, x, y=0, z=0: tuple(p - q for p, q in zip((x, y, z), r.get(b, Z))); ch = ('', 'b', 'c', 'd')
    def hang(L, amp, base=0., n=1):
        t = {}
        for g, (p, c, s, k, lift) in enumerate((('robe', 10, 3, 1, 1), ('under', 6, 2, .7, .5), ('mantle', 7, 2, .7, .5), ('cape', 6, 4, 1.2, 1.1), ('slv_r', 5, 2, 1.2, .4), ('slv_l', 5, 2, 1.2, .4))):
            for i in range(c):
                for j in range(s): t[f'{p}{i}{ch[j]}'] = dict(rot=wave(L / n, amp * k * (.5 + .45 * j), i * .31 + g * .2 - j * .16, (base * lift * (1 if j == 0 else .4), 0, 0)) if n == 1 else [(q * L / n / 4 + z * L / n, (base * lift * (1 if j == 0 else .4) + amp * k * (.5 + .45 * j) * math.sin(2 * math.pi * (q / 4 + i * .31 + g * .2 - j * .16)), 0, 0)) for z in range(n) for q in range(4)] + [(L, (base * lift * (1 if j == 0 else .4) + amp * k * (.5 + .45 * j) * math.sin(2 * math.pi * (i * .31 + g * .2 - j * .16)), 0, 0))])
        t['peak'] = dict(rot=wave(L, amp * .8, .4)); return t
    if v == 0: a.loop('idle', 5, {**hang(5, 3), 'chest': key((0, Z), (2.5, (-2, 2, 0)), (5, Z)), 'head': key((0, (0, -5, -3)), (1.8, (0, -5, -3)), (2.6, (3, 7, 9)), (4.2, (3, 7, 9)), (5, (0, -5, -3))), 'arm_r': key((0, Z), (2.5, (-4, 0, 2)), (5, Z)), 'arm_l': key((0, Z), (2.5, (-3, 0, -2)), (5, Z)), 'wand': key((0, Z), (2.2, (8, 0, 0)), (2.5, (-4, 0, 0)), (5, Z))})
    if v == 1: a.loop('idle', 4, {**hang(4, 2.4), 'hips': key((0, (0, 0, -1.5)), (2, (0, 0, 1.5)), (4, (0, 0, -1.5))), 'chest': key((0, (0, 3, 1)), (2, (-3, -3, -1)), (4, (0, 3, 1))), 'head': key((0, (4, -4, 0)), (2, (6, 5, 0)), (4, (4, -4, 0))), 'arm_r': key((0, Z), (2, (-5, 0, 3)), (4, Z)), 'arm_l': key((0, (-5, 0, -3)), (2, Z), (4, (-5, 0, -3))), 'hand_l': key((0, (-20, 0, 0)), (4, (-20, 0, 0)))})
    if v == 2: a.loop('idle', 3.6, {**hang(3.6, 3.4), 'chest': key((0, Z), (1.2, (4, -4, 0)), (2.4, (-2, 5, 0)), (3.6, Z)), 'head': key((0, (0, -12, 12)), (1.0, (0, -12, 12)), (1.12, (-4, 10, -10)), (2.0, (-4, 10, -10)), (2.1, (4, 2, 14)), (3.4, (4, 2, 14)), (3.6, (0, -12, 12))), 'arm_r': key((0, Z), (1.8, (-6, 0, 3)), (3.6, Z)), 'wand': key((0, Z), (.5, (10, 0, 0)), (.7, (-8, 0, 0)), (.9, (6, 0, 0)), (1.2, Z), (3.6, Z)), 'arm_l': key((0, Z), (1.4, (-8, 0, 6)), (3.6, Z)), 'hand_l': key((0, Z), (1.4, (-30, 0, 0)), (3.6, Z))})
    a.loop('walk', 1.2, {**hang(1.2, 5, -8), 'chest': key((0, (4, 4, 0)), (.6, (4, -4, 0)), (1.2, (4, 4, 0))), 'hips': dict(pos=[(0, Z), (.3, (0, .5, 0)), (.6, Z), (.9, (0, .5, 0)), (1.2, Z)]), 'arm_l': key((0, (12, 0, 0)), (.6, (-10, 0, 0)), (1.2, (12, 0, 0))), 'arm_r': key((0, (-8, 0, 0)), (.6, (2, 0, 0)), (1.2, (-8, 0, 0))), **{'leg' + q: key((0, (24 * s, 0, 0)), (.6, (-24 * s, 0, 0)), (1.2, (24 * s, 0, 0))) for q, s in (('_r', 1), ('_l', -1))}})
    w = ({**{'arm_r': key((0, Z), (4, Z)), 'arm_l': key((0, to('arm_l', -20, 0, 14)), (4, to('arm_l', -20, 0, 14))), 'fore_l': key((0, to('fore_l', -62)), (4, to('fore_l', -62)))}}, {'arm_r': key((0, to('arm_r', -30, 0, -22)), (4, to('arm_r', -30, 0, -22))), 'fore_r': key((0, to('fore_r', -70)), (4, to('fore_r', -70))), 'arm_l': key((0, to('arm_l', -30, 0, 22)), (4, to('arm_l', -30, 0, 22))), 'fore_l': key((0, to('fore_l', -72)), (4, to('fore_l', -72)))}, {'arm_l': key((0, to('arm_l', -40, 0, 22)), (4, to('arm_l', -40, 0, 22)))})[v]
    a.loop('watch', 4, {**hang(4, 2.4), **w, 'chest': key((0, Z), (2, (-2, 0, 0)), (4, Z)), 'head': key((0, (3, -7, 2 * v)), (2, (3, 7, -2 * v)), (4, (3, -7, 2 * v)))})
    # wind: arm, elbow, wand, body, free arm, legs   ->   strike
    P = ({'cast': ((8, 0, 112), -34, 10, (-4, -24, 5), (-34, 0, -24)), 'cast2': ((30, 0, 84), -30, 24, (0, -34, -6), (-60, 0, -14)), 'heavy': ((-172, 0, -10), -8, 8, (-16, -6, 0), (-160, 0, -16)), 'quick': ((22, 0, 24), -84, 70, (6, -24, 0), (-14, 0, -18))},
         {'cast': ((6, 0, 142), -40, 10, (-12, -14, 4), (-60, 0, -26)), 'cast2': ((24, 0, 90), -24, 14, (0, -30, 0), (-60, 0, -30)), 'heavy': ((-174, 0, -12), -6, 6, (-20, 0, 0), (-168, 0, -18)), 'quick': ((26, 0, 26), -80, 66, (8, -20, 0), (-30, 0, -26))},
         {'cast': ((40, 0, 62), -38, 40, (10, -34, 10), (-80, 0, -10)), 'cast2': ((10, 0, 118), -50, 10, (-4, -30, 0), (-60, 0, 0)), 'heavy': ((-160, 0, -14), -12, 8, (-34, 0, 0), (-156, 0, -22)), 'quick': ((30, 0, 20), -90, 74, (14, -22, 0), (-50, 0, 10))})[v]
    for n, L, wd, h, c in (('cast', 1.3, .6, .85, 'step'), ('cast2', 1.3, .6, .85, 'step'), ('heavy', 1.9, 1.0, 1.3, 'ward'), ('quick', .8, .25, .42, 'step')):
        up, el, wa, body, off = P[n]; g = h - .1; e = min(h + .28, L - .1); both = n == 'heavy'
        a.once(n, L, {**hang(L, 4, -9), **glow(c, wd, h), 'arm_r': key((0, Z), (wd, to('arm_r', *up), 'easeOutCubic'), (g, to('arm_r', *(q * 1.04 for q in up))), (h, to('arm_r', -84, 0, 0), 'easeInExpo'), (e, to('arm_r', -80, 0, 0)), (L, Z)), 'fore_r': key((0, Z), (wd, to('fore_r', el), 'easeOutCubic'), (g, to('fore_r', el - 4)), (h, to('fore_r', -4), 'easeInExpo'), (e, to('fore_r', -6)), (L, Z)), 'wand': key((0, Z), (wd, to('wand', wa)), (g, to('wand', wa)), (h, to('wand', 84), 'easeInExpo'), (e, to('wand', 82)), (L, Z)), 'chest': key((0, Z), (wd, body, 'easeOutCubic'), (g, tuple(q * 1.1 for q in body)), (h, (14 - .5 * BUILD[v]['bend'][0], 22 if not both else 4, 0), 'easeInExpo'), (e, (12 - .5 * BUILD[v]['bend'][0], 20 if not both else 4, 0)), (L, Z)),
                      'head': key((0, Z), (wd, (-body[0] * .7, -body[1] * .9, 0), 'easeOutCubic'), (h, (-8, -18 if not both else 0, 0), 'easeInExpo'), (L, Z)), 'arm_l': key((0, Z), (wd, to('arm_l', *off), 'easeOutCubic'), (h, to('arm_l', *((-76, 0, 8) if both else (34, 0, -30))), 'easeInExpo'), (L, Z)), 'fore_l': key((0, Z), (wd, to('fore_l', -10 if both else -30)), (h, to('fore_l', -10)), (L, Z)), 'leg_l': key((0, Z), (wd, (10, 0, 0)), (h, (-26, 0, 0), 'easeInExpo'), (e, (-24, 0, 0)), (L, Z)), 'leg_r': key((0, Z), (wd, (-8, 0, 0)), (h, (22, 0, 0), 'easeInExpo'), (e, (20, 0, 0)), (L, Z)), 'hips': dict(pos=[(0, Z), (wd, (0, 0, 1)), (h, (0, -.8, -2), 'easeInExpo'), (e, (0, -.8, -2)), (L, Z)])})
    a.once('pain', .7, {**hang(.7, 8, -10), 'chest': key((0, Z), (.12, (-16, 14, 0), 'easeOutCubic'), (.7, Z)), 'head': key((0, Z), (.12, (-18, -18, 10), 'easeOutCubic'), (.7, Z)), 'arm_l': key((0, Z), (.12, (-30, 0, -40), 'easeOutCubic'), (.7, Z)), 'arm_r': key((0, Z), (.12, (10, 0, 26), 'easeOutCubic'), (.7, Z))})
    a.loop('stagger', 1, {**hang(1, 4), 'chest': key((0, (24, 0, 5)), (.5, (28, 0, -5)), (1, (24, 0, 5))), 'head': key((0, (14, 0, -8)), (.5, (20, 0, 8)), (1, (14, 0, -8))), 'arm_r': key((0, to('arm_r', -10, 0, 20)), (.5, to('arm_r', -16, 0, 26)), (1, to('arm_r', -10, 0, 20))), 'arm_l': key((0, to('arm_l', -56, 0, 24)), (1, to('arm_l', -56, 0, 24))), 'fore_l': key((0, to('fore_l', -80)), (1, to('fore_l', -80)))})
    a.hold('death', 1.6, {**hang(1.6, 5, -8), 'hips': dict(rot=[(0, Z), (.3, (-14, 0, 6), 'easeOutCubic'), (.9, (-88, 0, 10), 'easeInQuad'), (1.05, (-82, 0, 10)), (1.2, (-88, 0, 10)), (1.6, (-88, 0, 10))], pos=[(0, Z), (.3, Z), (.9, (0, -11 * BUILD[v]['k'], 4), 'easeInQuad'), (1.6, (0, -11 * BUILD[v]['k'], 4))]), 'arm_r': key((0, Z), (.3, to('arm_r', -80, 0, 44)), (.9, to('arm_r', -6, 0, 64)), (1.6, to('arm_r', -6, 0, 64))), 'arm_l': key((0, Z), (.3, to('arm_l', -80, 0, -40)), (.9, to('arm_l', -10, 0, -50)), (1.6, to('arm_l', -10, 0, -50))), 'head': key((0, Z), (.3, (20, 0, 0)), (.9, (-6, 30, 0)), (1.6, (-6, 30, 0)))})
    still(a, SETS); return a
if __name__ == '__main__':
    shots = []
    for v in range(3):
        m = build(v).bake((4, 3, 1.2)); A = anims(v); A.save(NAMES[v]); k = dict(size=(460, 520), at=(0, 1.1, 0), dist=4.4)
        shots += [(f'{v} front', view(m, A.a['idle'], 0, yaw=0, pitch=2, **k)), (f'{v} side', view(m, A.a['idle'], 0, yaw=60, pitch=6, **k)), (f'{v} head', view(m, A.a['idle'], 1.5, yaw=14, pitch=0, size=(460, 520), at=(0, 1.72 if v < 2 else 1.6, .2), dist=1.7)), (f'{v} cast', view(m, A.a['cast'], .68, yaw=0, pitch=2, **k)), (f'{v} back', view(m, A.a['walk'], .3, yaw=150, pitch=8, **k)), *[(f'{v} {n} {t}', view(m, A.a[n], t, yaw=yw, pitch=2, **k)) for n, t, yw in (('cast2', .7, 0), ('heavy', 1.1, 0), ('quick', .3, 0), ('cast', .86, 40), ('watch', 0, 20))]]
    if len(sys.argv) > 1: sheet(f'{sys.argv[1]}/eaters.png', shots, 5)
