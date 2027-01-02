"""The chained dragon of the first task: hind legs and wing knuckles on the ground, a torn wing, a throat that glows before the fire comes."""
import math, sys
from forms import *
from beasts import rows

HIDE = '120d0c 1e1512 33221a 4d3222 6b452b 8c5a2e a8733c'; ASH = '4a4440 6a625c 8b827a aba299 c9c1b6'; PALE = '4f3520 7c5834 a97f4e c9a26c e2c692 f2dfb4'; SKIN = '1c0d0c 331512 52211a 783424 a04f30 c47a48'
def marks(P):
    """Old wounds, pale along the middle and dark beside it."""
    v = np.zeros(len(P))
    for a, b, w in (((-12, 54, -24), (-17, 40, -12), .9), ((-9, 55, -20), (-16, 43, -7), .8), ((8, 54, 4), (15, 42, 14), 1), ((11, 40, 24), (4, 50, 32), .8), ((6, 60, -44), (9, 52, -34), .7)): a, b = V(*a), V(*b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); r = np.linalg.norm(P - a - t[:, None] * d, axis=1) + 1.4 * (noise(P, 2, 9) - .5); v = np.where(r < w, .34, np.where(r < 2.2 * w, -.10, v))
    return v
def hide(y0=None):
    def f(c):
        """Nearly black on the back, brown on the sides; the rim of every scale is ash."""
        gap, one = rows(np.where(np.abs(c.n[0]) > .7, c.P[:, 1], c.P[:, 0]), c.P[:, 2], 3.4, 4.2); dark = .20 * np.clip(c.n[1] + .2, 0, 1); rim = (gap > .30) & (gap < .55) & (one > .55); v = -.18 * gap + .14 * (one - .5) + .18 * (fbm(c.P, (12, 12, 16), 8) - .5) - dark + marks(c.P); return v - .02, 1, rim * 1
    return f
def membrane(c):
    """Skin between the fingers: veins that branch, thin and lighter towards the edge, holes with burnt rims. Painted by its place in the spread wing."""
    along = c.u if c.w > c.h else c.v; away = c.v if c.w > c.h else c.u; q = np.stack([c.P[:, 0], c.P[:, 0] * 0, c.P[:, 2]], 1); g = np.abs(noise(q * (1, 1, .55), 9, 31) - .5); h = np.abs(noise(q, 4.5, 32) - .5); vein = np.where(g < .022, .22, np.where((h < .025) & (away > .2), .12, 0)); scallop = away > 1.02 - .30 * np.sin(along * math.pi * 3) ** 2 * (.3 + .7 * along)
    t = noise(q, 6.5, 21); hole = (t > (.74 if c.torn else .845)) & (away > .12); burnt = (t > (.69 if c.torn else .80)) & ~hole; edge = away > .80 - .30 * np.sin(along * math.pi * 3) ** 2 * (.3 + .7 * along); return .20 * (fbm(q, 11, 6) - .5) - vein + .22 * away - .24 + .16 * edge - .40 * burnt, np.where(scallop | hole, 0, 1)
def rag(c, full): q = np.stack([c.u * c.w, c.v * c.h, c.u * 0 + c.P[:, 0].mean()], 1); return np.where(np.hypot(c.u - .5, c.v - .5) * 2 + .7 * (noise(q, 3, 41) - .5) > full * 1.9, 0, 1)
PUFFS = [(f'hot{i}', 'hot', 7) for i in range(7)] + [(f'tongue{i}', 'tongue', 9) for i in range(14)] + [(f'smoke{i}', 'smoke', 9) for i in range(7)]
def build():
    T = lambda torn: (lambda c: (setattr(c, 'torn', torn), membrane(c))[1])
    M = {'hide': Mat(HIDE, hide(), extra=(ASH,), light=1.1, grain=.5, ao=.7), 'plate': Mat(HIDE, lambda c: .24 * (.5 - c.v) - .12 + .16 * (fbm(c.P, 3, 4) - .5) + .34 * (c.v > .86), grain=.5), 'belly': Mat(PALE, lambda c: .16 * (.5 - c.v) + .16 * (fbm(c.P, 5, 4) - .5) - .24 * (c.v > .87), light=.8, grain=.5), 'skull': Mat(HIDE, lambda c: (.26 * (cells(c.P, (3.4, 3, 4), 4)[2] - .5) - .26 * (cells(c.P, (3.4, 3, 4), 4)[1] < .09) + .05 - .12 * np.clip(c.n[1], 0, 1), 1, ((cells(c.P, (3.4, 3, 4), 4)[2] > .84) & (c.n[1] > -.2)) * 1), extra=(ASH,), grain=.5),
         'skin': Mat(SKIN, T(False), grain=.6), 'skint': Mat(SKIN, T(True), grain=.6), 'horn': Mat('17110f 2c231d 4a3d32 6f5f4d 988770 c2b296', lambda c: .16 * np.sin(c.v * c.h * 1.4) + .22 * (fbm(c.P, 2.4, 3) - .5) - .03), 'claw': Mat('0d0a09 1c1613 352b24 594b3e', lambda c: .2 * (.5 - c.v)), 'fang': Mat('8f8462 b8ad86 d8d2a8 f3efda', lambda c: .12 - .2 * c.v),
         'gum': Mat('2b0f0c 4d1a14 7a2c20 a4483a c8705c', lambda c: .2 * (fbm(c.P, 3, 2) - .5)), 'eye': Mat('1a0602 a83206 f07a1e ffb84a ffe9a0', lambda c: np.where(np.abs(c.u - .5) < .10 * (1 - (2 * c.v - 1) ** 2) + .01, -.8, .5 - .5 * (np.hypot(c.u - .5, c.v - .5) * 2) ** 2), glow=1, ao=0), 'socket': Mat('080504 120b08', lambda c: 0),
         'ember': Mat('8a2208 d0480e f07a1e ffb048 ffe08a fff6cc', lambda c: .5 * (fbm(c.P, (4, 5, 4), 3) - .5) + .2, glow=1, ao=0), 'iron': Mat('121417 1e2125 31353b 4a4f57 6a7079 8f959d', lambda c: .3 * (fbm(c.P, 4, 6) - .5) + .08 - .2 * (noise(c.P, 2, 9) > .74))}
    m = Sculpt('dragon', (1024, 512), M); m.bone('root', None, (0, 0, 0)); body = m.bone('body', 'root', (0, 38, 14)); rg = np.random.default_rng(9)
    def oval(z, w, h, y, n=12): return [V(w * math.sin(a), y + h * math.cos(a), z) for a in np.radians(np.arange(n) * 360 / n + 180 / n)]
    def bulk(b, secs, n=12, th=3, spine=0, plates=True):
        """A round body through cross sections (z, half width, half height, y), with belly plates, heavier scales along the back and a comb of spines."""
        loft(m, b, [oval(*s, n) for s in secs], 'hide', th, closed=True, over=2)
        for (z0, w0, h0, y0), (z1, w1, h1, y1) in zip(secs, secs[1:]):
            L = z1 - z0; k = max(1, round(abs(L) / 6))
            for i in range(k):
                t = (i + .5) / k; z, w, h, y = (p + (q - p) * t for p, q in zip((z0, w0, h0, y0), (z1, w1, h1, y1))); s = abs(L) / k
                for a in (-.62, 0, .62): o = V(math.sin(a) * h, -math.cos(a) * w, 0); put(m, b, (math.sin(a) * w * 1.01, y - math.cos(a) * h * 1.01, z), (w * .68, s + 2.2, 1.8), 'belly', frame((0, .12, 1), o))
                if plates:
                    for a in ((-.92, -.3, .3, .92) if i % 2 else (-.6, .6)): a += rg.uniform(-.05, .05); o = unit((math.sin(a) * h, math.cos(a) * w, 0)); put(m, b, (math.sin(a) * w * 1.02, y + math.cos(a) * h * 1.02, z), (w * .40, s * rg.uniform(.95, 1.25), 2), 'plate', frame((o[0] * .2, o[1] * .2, 1), o, rg.uniform(-4, 4)))
                if spine: q = spine * rg.uniform(.75, 1.1); tube(m, b, [(0, y + h * .95, z - 1.5), (0, y + h + q * .55, z + 1), (0, y + h + q, z + 4.6)], [3.6, 2.4, .5], 'horn', up=(1, 0, 0), sides=4, flat=.5)
    bulk(body, [(31, 9.5, 10, 38), (22, 13, 12.5, 38.6), (11, 16, 14.4, 39.6), (-2, 18.5, 16, 41)], spine=8); chest = m.bone('chest', body, (0, 41, 0)); bulk(chest, [(3, 18.6, 16, 41), (-9, 20.4, 17.2, 42), (-20, 18.6, 16.4, 43.4), (-28, 12.6, 12.6, 45), (-32, 9.4, 9.6, 46)], spine=10)
    m.mid(chest, (0, 28.6, -16), (9, 6, 22), 'belly', (-12, 0, 0))    # the keel where the wings pull
    for s in (-1, 1): tube(m, chest, [(8 * s, 52, -4), (17 * s, 53, -11), (22 * s, 47, -17), (17 * s, 36, -22)], [15, 19, 17, 9], 'hide', up=(0, 0, 1), sides=8); [put(m, chest, ((15 + 3.4 * i) * s, 60.5 - 2.4 * i, -12 - 2 * i), (6, 11, 2), 'plate', frame((0, .1, 1), (.5 * s * (i + 1) * .6, 1, 0))) for i in range(3)]
    p, y, z = chest, 46, -29
    for i in range(5):
        r = 9.8 - i * .78; n = m.bone(f'neck{i}', p, (0, y, z)); bulk(n, [(z + 2.5, r, r * 1.02, y), (z - 5.5, r * .97, r, y), (z - 13.5, r * .92, r * .95, y)], 8, 2.4, spine=8.5 - i); m.mid(m.bone(f'ember{i}', n, (0, y, z - 6)), (0, y - r * 1.10, z - 6), (r * .9, 1.4, 9), 'ember') if i > 0 else None
        if i > 0: [m.mid(f'ember{i}', (s * r * .78, y - r * .72, z - 6), (1.2, r * .5, 8), 'ember', (0, 0, 34 * s)) for s in (-1, 1)]
        if i == 1:
            shell(m, n, (0, y, z - 6), [(r * 1.28, -3), (r * 1.28, 3)], 'iron', 10, 2.2, axis=(0, 0, 1), up=(0, 1, 0)); ring(m, n, (0, y, z - 9), r * 1.26, (2.2, 1.4), 'iron', 10, axis=(0, 0, 1), up=(0, 1, 0)); ring(m, n, (0, y, z - 3), r * 1.26, (2.2, 1.4), 'iron', 10, axis=(0, 0, 1), up=(0, 1, 0)); [bar(m, n, (0, y, z - 6) + V(math.cos(a), math.sin(a), 0) * r * 1.2, (0, y, z - 6) + V(math.cos(a), math.sin(a), 0) * r * 1.55, 1.8, 'iron', roll=45) for a in np.radians(np.arange(5) * 72 + 54)]
            q = m.bone('chain0', n, (0, y - r * 1.4, z - 6)); ring(m, q, (0, y - r * 1.4 - 2.2, z - 6), 2.6, 1.2, 'iron', 8, axis=(1, 0, 0), up=(0, 1, 0)); m.bone('chain1', q, (0, y - r * 1.4 - 4.6, z - 6))
        p, z = n, z - 12.5
    h = m.bone('head', p, (0, y, z)); Y, Z = y, z; hf = lambda z, w, hh, yy: [V(x * w, Y + yy + v * hh, Z + z) for x, v in ((-.84, 0), (-1, .3), (-.84, .72), (-.36, 1), (.36, 1), (.84, .72), (1, .3), (.84, 0))]
    loft(m, h, [hf(3, 7.6, 11.6, -4), hf(-4, 8.6, 12.6, -4), hf(-10, 8.4, 12.6, -4), hf(-16, 6.9, 10.4, -3.8), hf(-23, 5.6, 8, -3.6), hf(-30, 5.3, 6.8, -3.4), hf(-35.4, 3.6, 4.6, -3)], 'skull', 2, over=1, skip={(2, 1), (2, 5)}); tube(m, h, [(0, Y + 1, Z + 2), (0, Y, Z - 14)], [13, 12], 'socket', up=(0, 1, 0), sides=6, flat=.7); m.mid(h, (0, Y - 3.6, Z - 17), (9.4, 1.4, 34), 'gum'); put(m, h, (0, Y - 1.4, Z - 35.8), (5.4, 3.8, 1.8), 'skull', frame((0, 1, .25)))
    for k, (hh, zz, l) in enumerate(((5.2, -31, 9), (6.2, -25, 5), (8, -19, 4))): d = unit((0, 1, -.15 + .45 * k)); c = V(0, Y + hh - 2, Z + zz); tube(m, h, curve([c - d * 1.5, c + d * l * .5, c + d * l + (0, 0, l * .30)], 3), [4.6 - .7 * k, 3.4 - .6 * k, 1.9, .5], 'horn', up=(0, 0, 1), sides=6 if k == 0 else 4)      # a horn grown out of the nose
    for s in (-1, 1):
        o = unit((s * .82, .18, -.54)); c = V(7.3 * s, Y + 3.2, Z - 13); F = frame((0, 1, 0), o); put(m, h, c - o * .8, (5.6, 4.8, 1.8), 'socket', F); put(m, h, c + o * .2, (3.6, 3.1, 1.3), {'s': 'eye', '*': 'eye'}, F, dens=3); bar(m, h, c + o * .5 + V(-2.8 * s, 1.3, -3.4), c + o * .4 + V(1.2 * s, 3.4, 3), (3.4, 2), 'skull', up=(0, 1, 0), over=.8); bar(m, h, c + V(1 * s, 3.3, 2), c + V(2.4 * s, 4, 9), (3.2, 2.2), 'plate', up=(0, 1, 0), over=.6); bar(m, h, c + o * .3 + V(-2.4 * s, -2.5, -2.4), c + o * .2 + V(2 * s, -2.3, 3.4), (1.7, 1.6), 'skull', up=(0, 1, 0), over=.5)
        put(m, h, (2.9 * s, Y + 1.6, Z - 35.3), (2.2, 1.6, 1.4), 'socket', frame((.3 * s, 1, .4))); bar(m, h, (1.6 * s, Y + 3.2, Z - 35), (4.2 * s, Y + 1.8, Z - 32.6), (1.5, 1.4), 'skull', up=(0, 1, 0))
        for i, (x, yy, zz, l, up, out) in enumerate(((5, 6.6, 0, 24, .42, .22), (7.6, 2.6, 2, 15, .10, .5), (7.8, -2, 2, 10, -.18, .6), (6.4, 5.6, -5, 9, .5, .5))): d = unit((s * out, up, 1)); c = V(x * s, Y + yy, Z + zz); tube(m, h, curve([c - d * 2, c + d * l * .5 + V(0, -.05 * l, 0), c + d * l + V(-s * .10 * l, .14 * l, 0)], 5), [l * .17 + 1.4, l * .15 + 1.1, l * .12 + .9, l * .09 + .6, l * .05 + .5, .5], 'horn', up=(0, 1, 0), sides=6 if l > 12 else 4)
        [bar(m, h, (x * s, Y - 3.4, Z + zz), ((x - .3) * s, Y - 3.8 - l, Z + zz + .9), 1.5 if l > 4 else 1.2, 'fang', roll=45) for x, zz, l in ((2.2, -34.6, 3.4), (4.2, -32, 5.6), (4.6, -28, 2.8), (4.8, -24, 4), (5.2, -20, 2.6), (5.8, -16, 3.4), (6.4, -12, 2.4))]
    j = m.bone('jaw', h, (0, Y - 3.4, Z - 2)); lo = lambda z, w, hh: [V(x * w, Y - 4.2 - v * hh, Z + z) for x, v in ((-.98, 0), (-.9, .6), (-.42, 1), (.42, 1), (.9, .6), (.98, 0))]
    loft(m, j, [lo(1, 7.6, 5.4), lo(-8, 7.2, 5.4), lo(-16, 5.8, 4.4), lo(-26, 4.6, 3.6), lo(-33, 3.2, 2.6)], lambda r, i: 'belly' if i in (1, 2, 3) else 'skull', 1.6, over=1); m.mid(j, (0, Y - 5, Z - 8), (12, 1.4, 16), 'gum'); m.mid(j, (0, Y - 5, Z - 24), (8, 1.4, 17), 'gum'); put(m, j, (0, Y - 5, Z - 33.2), (5, 2.6, 1.6), 'skull', frame((0, 1, -.3)))
    for s in (-1, 1): [bar(m, j, (x * s, Y - 4.6, Z + zz), ((x - .1) * s, Y - 4.6 + l, Z + zz + .8), 1.5 if l > 4 else 1.2, 'fang', roll=45) for x, zz, l in ((2.4, -32, 5.4), (3.6, -28.6, 2.6), (4, -25, 3.8), (4.4, -21, 2.4), (5, -17, 3.2))]; [tube(m, j, [(x * s, Y - 8, Z + zz), ((x + 1) * s, Y - 10.6, Z + zz + 2), ((x + 1.4) * s, Y - 12, Z + zz + 5)], [2.2, 1.5, .4], 'horn', sides=4) for x, zz in ((1.6, -28), (3.4, -20), (5, -12))]
    t = m.bone('tongue', j, (0, Y - 4, Z - 8)); tube(m, t, [(0, Y - 4.2, Z - 6), (0, Y - 3.8, Z - 16), (0, Y - 4.0, Z - 25)], [4, 3.2, 1.6], 'gum', up=(0, 1, 0), sides=4, flat=.4); m.bone('mouth', h, (0, Y - 3, Z - 34)); g = m.bone('glow', h, (0, Y - 3, Z - 10)); tube(m, g, [(0, Y - 3.6, Z - 3), (0, Y - 3.4, Z - 17)], [8, 5], 'ember', up=(0, 1, 0), flat=.5)
    # the fire: lumps that fly out of the mouth one after the other. Near-white in the middle, orange tongues round it, smoke at the rim
    M['hot'] = Mat('ff9a20 ffc850 ffe890 fff8d8 ffffff', lambda c: (.3 + .3 * (fbm(c.P, 3, 5) - .5), rag(c, .62)), glow=1, ao=0, light=0, grain=.4); M['tongue'] = Mat('7a1606 b8300a e65a12 ff8a20 ffb840 ffdc70', lambda c: (.05 + .9 * (fbm(c.P, (3, 3, 5), 7) - .5), rag(c, .54)), glow=1, ao=0, light=0, grain=.4); M['smoke'] = Mat('0c0a0a 1a1615 2b2523 3f3733 564b44', lambda c: (.3 * (fbm(c.P, 4, 8) - .5) + .1 * c.n[1], rag(c, .5)), ao=0, grain=.4)
    jet = m.bone('jet', h, (0, Y - 3, Z - 34))
    for k, (n, mat, size) in enumerate(PUFFS):
        b = m.bone(n, jet, (0, Y - 3, Z - 34)); [put(m, b, (0, Y - 3, Z - 34), (size, size, size * 1.5), mat, frame(V(math.sin(k * 2.4 + 2 * i), math.cos(k * 1.7 + 3 * i), .6 * i - .3), (.3 * i, .2, 1), 40 * i + 25 * k)) for i in range(2)]
    p, y, z = body, 38, 29
    for i in range(7):
        r = 10.4 * (1 - i / 8.2); r2 = 10.4 * (1 - (i + 1) / 8.2); t = m.bone(f'tail{i}', p, (0, y, z)); bulk(t, [(z - 1.5, r, r, y), (z + 7, (r + r2) / 2, (r + r2) / 2, y), (z + 15, r2, r2, y)], 8, 2.2, spine=8 - i if i < 6 else 0); p, z = t, z + 14
    for a, l, e in ((38, 15, 4), (-44, 12, 1), (4, 18, 6), (78, 9, -2), (-82, 11, 2)): d = unit((math.sin(math.radians(a)), .1 * e, math.cos(math.radians(a)))); c = V(0, 38, z - 4); tube(m, p, curve([c, c + d * l * .5, c + d * l + (0, 1.5, 2)], 3), [3.6, 2.8, 1.7, .5], 'horn', up=(0, 1, 0), sides=4)
    for q, s in (('_r', -1), ('_l', 1)):
        t = m.bone('thigh' + q, body, (13 * s, 38, 20)); tube(m, t, [(11 * s, 43, 22), (16 * s, 36, 18), (17.4 * s, 29, 12), (17 * s, 23.4, 8.6)], [20, 19, 14, 9], 'hide', up=(1, 0, 0), sides=8, flat=.72); [put(m, t, ((18.2 + .6 * i) * s, 40 - 5.6 * i, 21 - 4.4 * i), (9 - i, 7, 2), 'plate', frame((.1 * s, 1, .6), (s, .2, -.1))) for i in range(3)]
        k = m.bone('shin' + q, t, (17 * s, 24, 9)); tube(m, k, [(17 * s, 26, 8), (17.3 * s, 19, 12.4), (17.5 * s, 9, 20)], [10, 8.4, 6], 'hide', up=(1, 0, 0), sides=6); tube(m, k, [(17 * s, 26, 5.2), (17 * s, 24, 2)], [4.6, .8], 'horn', sides=4)
        f = m.bone('foot' + q, k, (17.5 * s, 9, 20)); tube(m, f, [(17.5 * s, 11, 21), (17.5 * s, 6, 17), (17.5 * s, 3.2, 12)], [7, 7.4, 8], 'hide', up=(1, 0, 0), sides=6); tube(m, f, [(17.5 * s, 6, 20), (17.5 * s, 3, 25), (17.5 * s, .8, 27)], [3.4, 2.4, .5], 'claw', sides=4)
        for i in (-1, 0, 1): d = unit((.30 * i * s, 0, -1)); c = V((17.5 + 2.8 * i) * s, 2.6, 11.5); tube(m, f, [c, c + d * 5 + (0, 1, 0), c + d * 9], [4.8, 4.2, 3.4], 'hide', up=(0, 1, 0), sides=6, flat=.85); tube(m, f, curve([c + d * 8.4, c + d * 12 + (0, .4, 0), c + d * 15 + (0, -2, 0)], 3), [3, 2.4, 1.5, .4], 'claw', up=(0, 1, 0), sides=4)
        # wing, spread: upper arm, forearm, wrist with a thumb and three fingers
        w = m.bone('wing' + q, chest, (16 * s, 54, -14)); tube(m, w, curve([(15 * s, 54, -13), (34 * s, 57, -13), (53 * s, 56, -8)], 4), [14, 12, 9.4, 8, 8], 'hide', up=(0, 1, 0), sides=8); torn = 'skint' if s > 0 else 'skin'; m.box(w, (min(16 * s, 54 * s), 54, -10), (38, 0, 46), torn); tube(m, w, [(52 * s, 57, -8), (56 * s, 60, -12), (58 * s, 61, -18)], [6, 4, .8], 'horn', sides=4)
        e = m.bone('fore' + q, w, (52 * s, 56, -8)); tube(m, e, curve([(51 * s, 56, -8), (72 * s, 57.5, -16), (98 * s, 56, -18)], 4), [8.4, 8, 6.4, 5.6, 6], 'hide', up=(0, 1, 0), sides=8); m.box(e, (min(50 * s, 98 * s), 55.6, -14), (48, 0, 60), 'skin')
        for i, (ang, L, W) in enumerate(((6, 74, 34), (-30, 70, 36), (-62, 60, 34))):
            c = m.bone(f'finger{i}' + q, e, (98 * s, 56 - .3 * i, -18)); ra = math.radians(ang); mid = lambda t, off=0: V(98 * s + s * (math.cos(ra) * L * t) + s * math.sin(ra) * off, 56 - .3 * i, -18 - math.sin(ra) * L * t + math.cos(ra) * off); yaw = ang * s
            P = [mid(0), mid(.33) + (0, 1, 0), mid(.66) + (0, .8, 0), mid(1.02)]; tube(m, c, P, [4.6, 3.4, 2.4, .9], 'hide', up=(0, 1, 0), sides=6); put(m, c, mid(.34) + (0, 1, 0), (4, 4, 4), 'plate', frame(P[1] - P[0], (0, 1, 0), 45)); m.mid(c, tuple(mid(.5, W / 2)), (L, 0, W), torn if i == 1 else 'skin', (0, yaw, 0)); tube(m, c, [mid(.98), mid(1.07) + V(0, -.6, 2)], [2, .5], 'claw', up=(0, 1, 0), sides=4)
        c = V(98 * s, 55, -20); tube(m, e, [c, c + (2 * s, -1, -6), c + (2 * s, -2.6, -10)], [6, 5, 4], 'hide', up=(0, 1, 0), sides=6); tube(m, e, [c + (2 * s, -2.4, -9), c + (1 * s, -4, -14), c + (0, -7, -17)], [3.6, 2.6, .5], 'claw', up=(0, 1, 0), sides=4)
    return m
# standing on the knuckles: the wing folds up beside the body
FOLD = {}
for q, s in (('_r', -1), ('_l', 1)): FOLD.update({'wing' + q: (-6, 34 * s, -18 * s), 'fore' + q: (0, -38 * s, 88 * s), 'finger0' + q: (0, -96 * s, 0), 'finger1' + q: (0, -62 * s, 0), 'finger2' + q: (0, -32 * s, 0)})
OLD = {'neck0': -30, 'neck1': -22, 'neck2': -4, 'neck3': 18, 'neck4': 22, 'head': 20}      # the neck for which fire, stamp and eat were made
NECK = {'neck0': (-26, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (18, 0, 0), 'neck3': (26, 0, 0), 'neck4': (8, 0, 0), 'head': (-8, 0, 0), 'chain0': (40, 0, 0), 'chain1': (10, 0, 0), 'tail0': (8, 0, 0), 'tail1': (10, 6, 0), 'tail2': (4, 10, 0), 'tail3': (-4, 12, 0), 'tail4': (-6, 12, 0), 'tail5': (-6, 12, 0), 'tail6': (-6, 10, 0)}
def anims():
    a = Anim(rest={**FOLD, **NECK}); H = {f'ember{i}': dict(scale=(.01, .01, .01)) for i in range(1, 5)}; H['glow'] = dict(scale=(.01, .01, .01)); names = lambda **k: k
    def cold(t): return {b: {'scale': {0: (.01,) * 3, t: (.01,) * 3}} for b in H}
    # idle: slow breath, the neck searches, the tail sweeps
    a.loop('idle', 6, {'chest': dict(rot=[(0, (0, 0, 0)), (3, (-2, 0, 0)), (6, (0, 0, 0))]), 'neck0': dict(rot=[(0, (0, -5, 0)), (3, (3, 5, 0)), (6, (0, -5, 0))]), 'neck2': dict(rot=[(0, (0, -8, 0)), (3, (-3, 8, 0)), (6, (0, -8, 0))]), 'head': dict(rot=[(0, (0, -6, 0)), (1.5, (4, 4, 0)), (3, (0, 9, 0)), (6, (0, -6, 0))]), 'jaw': dict(rot=[(0, (2, 0, 0)), (3, (9, 0, 0)), (6, (2, 0, 0))]), **{f'tail{i}': dict(rot=[(0, (0, -4 + i, 0)), (1.5 + .2 * i, (0, 5, 0)), (4.5 + .2 * i, (0, -6, 0)), (6, (0, -4 + i, 0))]) for i in range(7)}, 'wing_r': dict(rot=[(0, (0, 0, 0)), (3, (0, 0, -3)), (6, (0, 0, 0))]), 'wing_l': dict(rot=[(0, (0, 0, 0)), (3, (0, 0, 3)), (6, (0, 0, 0))]), 'chain0': dict(rot=[(0, (-4, 0, 3)), (3, (5, 0, -3)), (6, (-4, 0, 3))])}, cold(6))
    step = lambda s, o: [(0, (18 * s, 0, 0)), (.6, (-18 * s, 0, 0)), (1.2, (18 * s, 0, 0))]
    a.loop('walk', 1.2, {'body': dict(rot=[(0, (0, 3, 2)), (.6, (0, -3, -2)), (1.2, (0, 3, 2))], pos=[(0, (0, 0, 0)), (.3, (0, 1.6, 0)), (.6, (0, 0, 0)), (.9, (0, 1.6, 0)), (1.2, (0, 0, 0))]), 'thigh_r': dict(rot=step(1, 0)), 'thigh_l': dict(rot=step(-1, 0)), 'shin_r': dict(rot=[(0, (0, 0, 0)), (.9, (26, 0, 0)), (1.2, (0, 0, 0))]), 'shin_l': dict(rot=[(0, (0, 0, 0)), (.3, (26, 0, 0)), (.6, (0, 0, 0)), (1.2, (0, 0, 0))]), 'wing_r': dict(rot=[(0, (-14, 0, 0)), (.3, (0, 0, 8)), (.6, (14, 0, 0)), (1.2, (-14, 0, 0))]), 'wing_l': dict(rot=[(0, (14, 0, 0)), (.6, (-14, 0, 0)), (.9, (0, 0, -8)), (1.2, (14, 0, 0))]), 'neck1': dict(rot=[(0, (0, -4, 0)), (.6, (0, 4, 0)), (1.2, (0, -4, 0))]), **{f'tail{i}': dict(rot=[(0, (0, 7, 0)), (.6, (0, -7, 0)), (1.2, (0, 7, 0))]) for i in range(7)}}, cold(1.2))
    # fire: 24 ticks of drawing breath while the throat fills from below, then 40 ticks of flame
    hot = lambda i: {'scale': {0: (.01,) * 3, .15 + .22 * i: (.01,) * 3, .4 + .22 * i: (1, 1, 1, 'easeOutCubic'), 3.1: (1, 1, 1), 3.5: (.01,) * 3, 4: (.01,) * 3}}
    a.once('fire', 4, {'chest': dict(rot=[(0, (0, 0, 0)), (1.1, (-9, 0, 0), 'easeOutCubic'), (1.3, (5, 0, 0), 'easeInExpo'), (3.1, (3, 0, 0)), (4, (0, 0, 0))]), 'neck0': dict(rot=[(0, (0, 0, 0)), (1.1, (-20, 0, 0), 'easeOutCubic'), (1.3, (26, 0, 0), 'easeInExpo'), (3.1, (24, 0, 0)), (4, (0, 0, 0))]), 'neck1': dict(rot=[(0, (0, 0, 0)), (1.1, (-18, 0, 0), 'easeOutCubic'), (1.3, (20, 0, 0), 'easeInExpo'), (3.1, (18, 0, 0)), (4, (0, 0, 0))]), 'neck3': dict(rot=[(0, (0, 0, 0)), (1.1, (18, 0, 0), 'easeOutCubic'), (1.3, (-12, 0, 0), 'easeInExpo'), (3.1, (-12, 0, 0)), (4, (0, 0, 0))]), 'head': dict(rot=[(0, (0, 0, 0)), (1.1, (18, 0, 0), 'easeOutCubic'), (1.3, (-14, 0, 0), 'easeInExpo'), (1.8, (-14, 5, 0)), (2.4, (-14, -5, 0)), (3.1, (-14, 2, 0)), (4, (0, 0, 0))]), 'jaw': dict(rot=[(0, (2, 0, 0)), (1.0, (6, 0, 0)), (1.25, (40, 0, 0), 'easeInExpo'), (3.1, (38, 0, 0)), (3.5, (4, 0, 0)), (4, (2, 0, 0))]), 'wing_r': dict(rot=[(0, (0, 0, 0)), (1.1, (0, 0, 12), 'easeOutCubic'), (3.1, (0, 0, 8)), (4, (0, 0, 0))]), 'wing_l': dict(rot=[(0, (0, 0, 0)), (1.1, (0, 0, -12), 'easeOutCubic'), (3.1, (0, 0, -8)), (4, (0, 0, 0))])}, {**{f'ember{i}': hot(i) for i in range(1, 5)}, 'glow': hot(4)})
    # tail: coil 16 ticks, whip round
    a.once('tail', 2.2, {'body': dict(rot=[(0, (0, 0, 0)), (.75, (0, -26, 0), 'easeOutCubic'), (1.0, (0, 34, 0), 'easeInQuad'), (1.4, (0, 24, 0)), (2.2, (0, 0, 0))]), **{f'tail{i}': dict(rot=[(0, (0, 0, 0)), (.75, (-3, -16, 0), 'easeOutCubic'), (1.02 + .02 * i, (-2, 20, 0), 'easeInQuad'), (1.5, (0, 12, 0)), (2.2, (0, 0, 0))]) for i in range(7)}, 'neck1': dict(rot=[(0, (0, 0, 0)), (.75, (-8, 24, 0), 'easeOutCubic'), (1.4, (0, -20, 0)), (2.2, (0, 0, 0))])}, cold(2.2))
    # gust: wings open wide (20 ticks), then beat three times
    sp = lambda s, z: (6, -30 * s, z * s)
    W = {}
    for q, s in (('_r', -1), ('_l', 1)):
        W['wing' + q] = dict(rot=[(0, (0, 0, 0)), (.9, (6, -34 * s, -16 * s), 'easeOutCubic'), *[(1.05 + .5 * k + u, (6, -34 * s, z * s), e) for k in range(3) for u, z, e in ((0, 40, 'easeInQuad'), (.3, -14, 'easeInOutSine'))], (3.2, (0, 0, 0))]); W['fore' + q] = dict(rot=[(0, (0, 0, 0)), (.9, (0, 38 * s, -104 * s), 'easeOutCubic'), *[(1.05 + .5 * k + u, (0, 38 * s, z * s), e) for k in range(3) for u, z, e in ((0, -78, 'easeInQuad'), (.3, -102, 'easeInOutSine'))], (3.2, (0, 0, 0))])
        for i, f in enumerate((96, 62, 32)): W[f'finger{i}' + q] = dict(rot=[(0, (0, 0, 0)), (.9, (0, f * s, 0), 'easeOutCubic'), (2.6, (0, f * s, 0)), (3.2, (0, 0, 0))])
    a.once('gust', 3.2, {**W, 'body': dict(rot=[(0, (0, 0, 0)), (.9, (-16, 0, 0), 'easeOutCubic'), (2.5, (-14, 0, 0)), (3.2, (0, 0, 0))]), 'neck1': dict(rot=[(0, (0, 0, 0)), (.9, (10, 0, 0)), (2.5, (12, 0, 0)), (3.2, (0, 0, 0))])}, cold(3.2))
    a.once('stamp', 1.8, {'body': dict(rot=[(0, (0, 0, 0)), (.75, (-24, 0, 0), 'easeOutCubic'), (.9, (7, 0, 0), 'easeInExpo'), (1.2, (4, 0, 0)), (1.8, (0, 0, 0))], pos=[(0, (0, 0, 0)), (.75, (0, 5, 4), 'easeOutCubic'), (.9, (0, -3, 0), 'easeInExpo'), (1.8, (0, 0, 0))]), 'neck0': dict(rot=[(0, (0, 0, 0)), (.75, (-14, 0, 0), 'easeOutCubic'), (.9, (16, 0, 0), 'easeInExpo'), (1.8, (0, 0, 0))]), 'wing_r': dict(rot=[(0, (0, 0, 0)), (.75, (-20, 0, 26), 'easeOutCubic'), (.9, (0, 0, -6), 'easeInExpo'), (1.8, (0, 0, 0))]), 'wing_l': dict(rot=[(0, (0, 0, 0)), (.75, (-20, 0, -26), 'easeOutCubic'), (.9, (0, 0, 6), 'easeInExpo'), (1.8, (0, 0, 0))]), 'jaw': dict(rot=[(0, (2, 0, 0)), (.75, (18, 0, 0)), (1.8, (2, 0, 0))])}, cold(1.8))
    a.once('roar', 3, {'neck0': dict(rot=[(0, (0, 0, 0)), (.7, (-16, 0, 0), 'easeOutCubic'), (2.2, (-14, 0, 0)), (3, (0, 0, 0))]), 'neck2': dict(rot=[(0, (0, 0, 0)), (.7, (-10, 0, 0), 'easeOutCubic'), (1.2, (-8, 10, 0)), (1.8, (-8, -10, 0)), (3, (0, 0, 0))]), 'head': dict(rot=[(0, (0, 0, 0)), (.7, (-20, 0, 0), 'easeOutCubic'), (1, (-24, 6, 4)), (1.3, (-24, -6, -4)), (1.6, (-24, 6, 4)), (2.2, (-20, 0, 0)), (3, (0, 0, 0))]), 'jaw': dict(rot=[(0, (2, 0, 0)), (.7, (44, 0, 0), 'easeOutBack'), (2.2, (42, 0, 0)), (3, (2, 0, 0))]), 'wing_r': dict(rot=[(0, (0, 0, 0)), (.8, (0, 0, 24), 'easeOutCubic'), (2.2, (0, 0, 20)), (3, (0, 0, 0))]), 'wing_l': dict(rot=[(0, (0, 0, 0)), (.8, (0, 0, -24), 'easeOutCubic'), (2.2, (0, 0, -20)), (3, (0, 0, 0))])}, cold(3))
    a.loop('eat', 1.2, {'neck0': dict(rot=[(0, (50, 0, 0)), (.6, (46, 0, 0)), (1.2, (50, 0, 0))]), 'neck1': dict(rot=[(0, (34, 0, 0)), (1.2, (34, 0, 0))]), 'neck3': dict(rot=[(0, (-6, 0, 0)), (1.2, (-6, 0, 0))]), 'head': dict(rot=[(0, (-30, 0, 8)), (.6, (-36, 0, -8)), (1.2, (-30, 0, 8))]), 'jaw': dict(rot=[(0, (24, 0, 0)), (.3, (2, 0, 0)), (.6, (24, 0, 0)), (.9, (2, 0, 0)), (1.2, (24, 0, 0))])}, cold(1.2))
    a.once('pain', .8, {'neck0': dict(rot=[(0, (0, 0, 0)), (.15, (-12, 10, 0), 'easeOutCubic'), (.8, (0, 0, 0))]), 'head': dict(rot=[(0, (0, 0, 0)), (.15, (-14, 14, 14), 'easeOutCubic'), (.4, (8, -10, -8)), (.8, (0, 0, 0))]), 'jaw': dict(rot=[(0, (2, 0, 0)), (.15, (30, 0, 0), 'easeOutCubic'), (.8, (2, 0, 0))])})
    # from the S of its rest to the long neck of these three, and back
    for n in ('fire', 'stamp', 'eat'):
        q = a.a[n]; L = q['length']; ts = sorted({t for b in OLD for t in q['bones'].get(b, {}).get('rotation', {})})
        for b, o in OLD.items():
            d = o - NECK[b][0]; r = q['bones'].setdefault(b, {}).setdefault('rotation', {})
            if not r: r.update({t: (NECK[b][0], 0, 0) for t in ts})
            for t in list(r): w = 1 if n == 'eat' or 0 < t < L - 1e-6 else 0; v = r[t]; r[t] = (v[0] + d * w, *v[1:])
    # wings open and turned to the front, so that from below one sees all of them
    def open_(x, z, up, hold, L):
        W = {}
        for q, s in (('_r', -1), ('_l', 1)):
            W['wing' + q] = dict(rot=[(0, (0, 0, 0)), (up, (x + 6, (-34 + 14) * s, z * s), 'easeOutCubic'), ((up + hold) / 2, (x + 3, (-34 + 14) * s, (z + 5) * s), 'easeInOutSine'), (hold, (x + 6, (-34 + 14) * s, z * s), 'easeInOutSine'), (L, (0, 0, 0), 'easeInOutSine')]); W['fore' + q] = dict(rot=[(0, (0, 0, 0)), (up, (0, 46 * s, -100 * s), 'easeOutCubic'), (hold, (0, 46 * s, -96 * s)), (L, (0, 0, 0), 'easeInOutSine')])
            for i, f in enumerate((96, 62, 32)): W[f'finger{i}' + q] = dict(rot=[(0, (0, 0, 0)), (up, (0, (f - 8 * i) * s, 0), 'easeOutCubic'), (hold, (0, (f - 8 * i) * s, 0)), (L, (0, 0, 0), 'easeInOutSine')])
        return W
    def put_in(n, W): t = Anim(rest={**FOLD, **NECK}); t.once('x', a.a[n]['length'], W); a.a[n]['bones'].update(t.a['x']['bones'])
    put_in('roar', open_(-44, -22, .8, 2.2, 3)); put_in('fire', open_(-38, -16, 1.1, 3.1, 4))
    for q in ('_r', '_l'):
        r = a.a['gust']['bones']['wing' + q]['rotation']
        for t in r: r[t] = r[t] if t in (0, 3.2) else (r[t][0] - 42, *r[t][1:])
    jets(a); a.save('dragon'); return a
JET = (5, 0, 0)
def jets(a):
    """Every lump leaves the mouth, grows, turns and goes out, again and again while the mouth is open (1.3 to 3.1 s)."""
    o = (0, 0, 0); r = np.random.default_rng(12)
    for q in a.a.values():
        for n, *_ in PUFFS: q['bones'][n] = {'scale': {0: o}}
    B = a.a['fire']['bones']; B['jet'] = {'rotation': {0: JET}}
    for k, (n, mat, size) in enumerate(PUFFS):
        life = dict(hot=.42, tongue=.62, smoke=.9)[mat]; far = dict(hot=150, tongue=235, smoke=250)[mat]; wide = dict(hot=.05, tongue=.30, smoke=.40)[mat]; big = dict(hot=2.4, tongue=4.6, smoke=3.9)[mat]; same = [x for x in PUFFS if x[1] == mat]; i = same.index((n, mat, size)); t = 1.27 + life * i / len(same) + (.18 if mat == 'smoke' else 0); P, S, R = {0: o}, {0: o}, {0: o}
        while t + life < 3.3:
            a_ = r.uniform(0, 2 * math.pi); w = wide * math.sqrt(r.uniform(.15, 1)) if mat != 'smoke' else wide; x, y = math.cos(a_) * w * far, math.sin(a_) * w * far * .5 + (26 if mat == 'smoke' else 0); e = round(t, 3); f = lambda q: round(t + life * q, 3)
            P[e] = (0, 0, 0); P[f(.5)] = (x * .5, y * .4, -far * .58); P[f(.97)] = (x, y, -far); S[round(e - .012, 3)] = o; S[e] = (.35,) * 3; S[f(.25)] = (big * .42,) * 3; S[f(.7)] = (big,) * 3; S[f(.97)] = o; R[e] = (0, 0, r.uniform(0, 360)); R[f(.97)] = (r.uniform(-60, 60), 0, R[e][2] + r.uniform(-160, 160)); t += life
        B[n] = {'position': dict(sorted(P.items())), 'scale': dict(sorted(S.items())), 'rotation': dict(sorted(R.items()))}
if __name__ == '__main__':
    d = sys.argv[1]; m = build().bake((22, 10, 3)); A = anims(); P = {**FOLD, **NECK}
    sheet(f'{d}/dragon.png', [('stand', view(m, yaw=40, pitch=10, extra=P)), ('front', view(m, yaw=0, pitch=6, extra=P)), ('side', view(m, yaw=90, pitch=6, extra=P)), ('spread', view(m, yaw=25, pitch=25, extra=NECK)), ('head', view(m, yaw=35, pitch=0, extra={**P, 'jaw': (28, 0, 0)}, at=(0, 5.5, 5), dist=7)), ('back', view(m, yaw=150, pitch=25, extra=P)), *[(f'{n} {t}', view(m, A.a[n], t, yaw=50, pitch=12)) for n, t in (('idle', 0), ('fire', 1.1), ('fire', 1.6), ('tail', .75), ('tail', 1.1), ('gust', .9), ('gust', 1.05), ('stamp', .75), ('eat', .3))], ('tex', m.img.convert('RGB').resize((520, 520), 0))], 4)
