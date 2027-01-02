"""Lord Voldemort. His head is a signed distance field, covered with some 300 flat plates that lie on its surface, each turned the way the skin is turned there: so light runs
over skin and not over cubes. Everything on the skin (slits, mouth, veins, wrinkles) is painted by its place in space, so it runs on from plate to plate. Everything that hangs is a chain of cloth bones, moved by client/Cloth.java (cloth() below is the same sum, for the pictures).

  python voldemort.py                    models, textures, animations
  python voldemort.py <folder>           the same, and plain contact sheets
Pictures with the aura: voldemort_preview.py.

Two models: `voldemort` (calm; also what a boggart shows) and `voldemort_torn` (robe torn open, ribs, wings of smoke). Two more paintings: `voldemort_cracked` (of the torn one:
green light under broken skin) and `voldemort_man` (of the calm one: no light left in him)."""
import math, shutil, sys
from sculpt import *
import sculpt
from robes import key, Z
from forms import V, spark, still, glow

VOID = '020203 06070a 0b0c11 12141b 1b1e27 282c38 393e4c 4e5567'
SKIN = '17090d 2c1a20 443039 5d4850 776368 917f81 a99a99 bcb0ac ccc3bd d9d2ca e4ded5 eeeae1'   # a corpse, waxed
VEIN = '100a12 1f1822 342c39 4b4452 635d6b 7a7582 8f8b96 a29fa7 b3b0b5 c1bfc1 cecccb dad8d5'
def finer(ramp, n=30): h = hexes(ramp); t = np.linspace(0, len(h) - 1, n); return ' '.join('%02x%02x%02x' % tuple(int(round(np.interp(q, np.arange(len(h)), h[:, k]))) for k in range(3)) for q in t)
FINE, FINEV = finer(SKIN), finer(VEIN)
HUNG = '08070a 110f15 1c1921 2a2630 3a3541'
DX = np.array([0, 0, -1.7])                                         # the head hangs in front of the shoulders

# ---------- the head
def ell(P, c, r): q = (P - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=1); g = np.linalg.norm(q / np.array(r), axis=1); return k * (k - 1) / np.maximum(g, 1e-6)
def cap(P, a, b, r): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - r
def join(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def cut(a, b, k): return -join(-a, b, k)
def lips(x): return 36.82 + .05 * np.minimum(np.abs(x), 1.6) ** 1.6                                    # closed, thin, and almost level
def skull(P):
    P = P - DX; M = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
    d = ell(P, (0, 40.9, .15), (2.30, 2.75, 2.95)); d = join(d, ell(P, (0, 40.3, -1.25), (2.0, 2.3, 1.85)), .9); d = join(d, ell(P, (0, 38.1, -1.15), (1.78, 2.9, 1.95)), .9); d = join(d, ell(P, (0, 35.95, -1.75), (.98, .95, 1.2)), .9)
    d = join(d, cap(M, (1.0, 36.0, -1.4), (1.72, 38.0, .3), .36), .9)                                     # the edge of the jaw, under skin
    d = join(d, cap(M, (1.10, 38.55, -2.35), (1.72, 38.95, -.9), .26), 1.1)                                # cheek bone, under skin
    d = join(d, cap(M, (.45, 40.05, -2.72), (1.55, 40.50, -2.05), .30), .7)                               # brow
    d = join(d, cap(P, (0, 39.6, -2.85), (0, 38.35, -3.10), .20), .75)                                    # a nose pressed flat
    d = cut(d, ell(M, (2.30, 37.35, -1.5), (.60, 1.1, 1.1)), 1.0)                                         # cheeks fall in
    d = cut(d, ell(M, (1.02, 39.42, -3.55), (.74, .42, .95)), .45)                                        # the eyes lie deep
    return cut(d, ell(M, (2.75, 40.5, -1.5), (.50, .9, 1.0)), .9)                                         # temples
def normal(P, e=.18):
    g = np.stack([skull(P + np.eye(3)[i] * e) - skull(P - np.eye(3)[i] * e) for i in range(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
def hollow(P, n):
    """1 in the open, towards 0 in sockets, slits and under bones."""
    o = np.zeros(len(P)); w = 0
    for h, k in ((.3, 1.), (.6, .8), (1.1, .6), (1.8, .4)): o += k * np.clip(skull(P + n * h) / h, 0, 1); w += k
    return o / w
def veins(P, s=1.0, seed=31):
    q = np.stack([P[:, 0] * 1.0 + .8 * noise(P, 1.1, seed + 5), P[:, 1] * .75, P[:, 2] + .8 * noise(P, 1.3, seed + 6)], 1); a = np.abs(noise(q, 1.9 * s, seed) - .5); b = np.abs(noise(q, 1.1 * s, seed + 1) - .5); return np.maximum(np.clip(1 - a / .035, 0, 1), .6 * np.clip(1 - b / .03, 0, 1))
def line(P, size, seed, bend=1.6):
    """Distance in pixels to a wandering line. A noise alone gives blots wherever it is flat: there is no line there."""
    def f(P): return noise(P + np.stack([noise(P, 1.3, 71), noise(P, 1.3, 72), noise(P, 1.3, 73)], 1) * bend, size, seed) - .5
    v = f(P); g = np.stack([(f(P + d) - f(P - d)) / .3 for d in np.eye(3) * .15], 1); up = P[:, 1] > 34.6; n = np.where(up[:, None], normal(P), 0); g = np.linalg.norm(g - n * (g * n).sum(1, keepdims=True), axis=1)   # only along the skin: a sheet that touches it from below would be a blot
    return np.where(g < .20, 9, np.abs(v) / (g + .02))
def rift(P):
    """How far from a crack: only where a second noise lets them be, finer ones branching from them."""
    let = noise(P + V(11.1, 0, 2), 3.2, 79); nose = (np.abs(P[:, 0]) < .55) & (P[:, 1] > 37) & (P[:, 1] < 40) & (P[:, 2] < -3); return np.where(nose, 9, np.minimum(np.where(let > .42, line(P, 2.7, 88), 9), np.where(let > .52, line(P, 1.35, 89) * 1.6, 9)))
def bump(x, y, a, b): return np.exp(-((x / a) ** 2 + (y / b) ** 2))
def features(P):
    """The place on the face (|x|, y, z) and how much of each mark is there."""
    Q = P - DX; x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]; front = z < -1.0
    slit = front * (np.hypot((x - .23 - (y - 38.45) * .30) / .062, (y - 38.42) / .36) < 1); d = np.abs(y - lips(x)); mouth = front & (d < .062) & (x < 1.22)
    return x, y, z, front, slit, mouth, d
def face(c):
    P = c.P; n = normal(P); o = hollow(P, n); x, y, z, front, slit, mouth, d = features(P)
    v = .16 + .30 * (o - .8) + .13 * n[:, 1] + .05 * np.abs(n[:, 2]) + .035 * (fbm(P, 1.8, 2) - .5)
    v += .07 * bump(x - .55, y - 41.4, .8, .7) * front + .05 * bump(x, y - 39.1, .13, .6) * front + .05 * bump(x - 1.35, y - 38.75, .4, .25) * front         # wax: where the skin is tightest it shines
    v -= .30 * bump(x - 1.02, y - 39.42, .66, .42) * front + .10 * bump(x - 1.0, y - 38.95, .55, .22) * front                                              # deep, bruised eyes
    v -= .15 * bump(x - 1.62, y - 37.4, .42, .85) * (z < 0) + .10 * bump(x - .52, y - 38.4, .12, .45) * front                                              # cheeks; beside the nose
    v -= .09 * (np.abs(x - .62 - (38.2 - y) * .33) < .06) * (np.abs(y - 37.55) < .6) * front + .10 * bump(x, d, 1.0, .16) * front + .07 * bump(x, y - 36.1, .6, .16) * front   # a fold down to the mouth, no lips
    v -= .26 * np.exp(-((y - 39.72 - .34 * (x - 1.02)) / .10) ** 2) * (np.abs(x - .98) < .72) * front + .10 * bump(x - .22, y - 39.95, .12, .3) * front         # the brow comes down to the nose: he is never not angry
    at = np.clip((x - .9) / .5, 0, 1) * (y > 39.9) + np.clip((y - 42.0) / .8, 0, 1) + .9 * (y < 38.9) * np.clip((x - 1.2) / .3, 0, 1); vein = (np.minimum(line(P, 2.3, 31, 1.2), 1.4 * line(P, 1.5, 32, 1.2)) < .075) & (noise(P, 1.7, 33) > .40) & (at > .5)
    v = np.where(vein, v - .10, v); v = np.where(mouth, -.36, v); v = np.where(slit, -.47, v); return v, np.ones(len(P)), vein & ~mouth & ~slit
O = np.array([0, 39.3, -2.4])                                        # the plates are found by looking out from here
def reach(D):
    """Where a line from O leaves the head."""
    a, b = np.zeros(len(D)), np.full(len(D), 8.)
    for _ in range(22): m = (a + b) / 2; q = skull(O + D * m[:, None]) < 0; a, b = np.where(q, m, a), np.where(q, b, m)
    return O + D * a[:, None]
def brentz(x, y):
    """The skin in front of him at (x, y)."""
    z = np.linspace(-6.5, -2, 900); P = np.stack([np.full(900, x), np.full(900, y), z], 1); return float(z[np.argmax(skull(P) < 0)])
def way(az, el): a, e = np.radians(az), np.radians(el); return np.stack([np.sin(a) * np.cos(e), np.sin(e) * np.ones_like(a), -np.cos(a) * np.cos(e)], -1)
def turned(X, Y, Z):
    """json rotation of a cube whose sides look along X, Y, Z (model space)."""
    F = np.diag([-1., 1, 1]); R = F @ np.stack([X, Y, Z], 1) @ F; return (-math.degrees(math.atan2(R[2, 1], R[2, 2])), -math.degrees(math.asin(np.clip(-R[2, 0], -1, 1))), math.degrees(math.atan2(R[1, 0], R[0, 0])))

def cover(m, head, jaw):
    """The skin. A row of plates ends exactly at the mouth, and below it, in front, they belong to the jaw."""
    az = np.linspace(-180, 180, 73); lo, hi = np.full(73, -70.), np.full(73, 10.)
    for _ in range(18): e = (lo + hi) / 2; p = reach(way(az, e)); low = p[:, 1] < lips(p[:, 0]); lo, hi = np.where(low, e, lo), np.where(low, hi, e)   # the height of the look that meets the line of the mouth
    lip = lo
    at = lambda a: np.interp((a + 180) % 360 - 180, az, lip); up, down = np.linspace(0, 1, 13) ** .93, np.linspace(0, 1, 6); done = 0
    for part, rows in (('up', up), ('down', down)):
        for r0, r1 in zip(rows[:-1], rows[1:]):
            f = (lambda a, r: at(a) + (88 - at(a)) * r) if part == 'up' else (lambda a, r: at(a) + (-86 - at(a)) * r); mid = f(0, (r0 + r1) / 2) if part == 'up' else -50 - 36 * r0; k = max(6, int(round(26 * math.cos(math.radians(mid)) ** .8))) if part == 'up' else max(8, 22 - int(12 * r0))
            for i in range(k):
                a0, a1 = -180 + 360 * i / k + 180 / k, -180 + 360 * (i + 1) / k + 180 / k; am = (a0 + a1) / 2; A = np.array([a0, a1, a0, a1, am]); R = np.array([r0, r0, r1, r1, (r0 + r1) / 2]); C = reach(way(A, f(A, R))); c = C[:4].mean(0) * .5 + C[4] * .5; n = normal(C[4:5], .25)[0]
                y = (C[2] + C[3] - C[0] - C[1]) * (1 if part == 'up' else -1); y -= n * (y @ n); y /= np.linalg.norm(y); Z = -n; X = np.cross(y, Z); D = C[:4] - c; w = 2 * np.abs(D @ X).max() * 1.01 + .02; h = 2 * np.abs(D @ y).max() + .05
                b = jaw if part == 'down' and abs((am + 180) % 360 - 180) < 96 else head; m.box(b, c - [w / 2, h / 2, 0], (w, h, 0), 'face', turned(X, y, Z)); q = m.bones[b]['cubes'][-1]
                for g in q['uv'].values(): g['uv_size'] = [t * (12 if abs((am + 180) % 360 - 180) < 80 and mid < 62 else 7) for t in g['uv_size']]
                done += 1
    return done

# ---------- cloth
class Sculpt2(Sculpt):
    def fine(self, bone, o, s, mat, dens=2, **k):
        """A box with more than one texel to the pixel."""
        c = self.box(bone, o, s, mat, **k)
        for f in c['uv'].values(): f['uv_size'] = [max(q * dens, .001) if q else q for q in f['uv_size']]
        return c
    def fmid(self, bone, c, s, mat, dens=2, rot=None, **k): return self.fine(bone, [a - b / 2 for a, b in zip(c, s)], s, mat, dens, rot=rot, **k)
    def flimb(self, bone, a, b, wa, wb, mat, n=3, dens=2, over=.6, **k):
        i = len(self.jobs); self.limb(bone, a, b, wa, wb, mat, n, over=over, **k)
        for job in self.jobs[i:]:
            for f in job[1]['uv'].values(): f['uv_size'] = [q * dens for q in f['uv_size']]
def weave(seed, deep=.13):
    def f(c): return -.06 + deep * np.where(np.abs(c.P[:, 0]).min() > 7, .5 * np.sin(c.u * c.w * .9 + seed), np.sin(c.P[:, 0] * 2.0 + c.P[:, 2] * 1.7 + 4 * noise(c.P, (3, 16, 3), seed))) + .20 * (fbm(c.P, (1.2, 7, 1.2), seed + 3) - .5) + .16 * (noise(c.P, (.7, 9, .7), seed + 5) > .78) + .20 * (np.minimum(c.u, 1 - c.u) * c.w < 1) * (noise(c.P, (1.5, 5, 1.5), seed + 11) > .42) * np.clip((c.P[:, 1] - 8) / 14, .25, 1) * (np.abs(c.P[:, 0]).min() < 7) + .10 * (c.n[1] > .35)
    return f
def ragged(seed, start, rot=.35, deep=.13):
    """Torn into strands from `start` down, eaten by holes, and at the very end only grains are left: it turns to smoke."""
    g = weave(seed, deep)
    def f(c):
        x = c.u * c.w / 2; one = np.stack([x, x * 0 + seed * 3.1, x * 0 + c.P[:, 0].mean() + 7 * c.P[:, 2].mean()], 1); n = .65 * noise(one, 1.5, seed) + .35 * noise(one, .7, seed + 1); edge = start + (1 - start) * (.12 + 1.15 * n); k = np.clip((c.v - start) / (1 - start + 1e-6), 0, 1)
        q = np.stack([x, c.v * c.h / 2, x * 0 + c.P[:, 0].mean()], 1); hole = noise(q, (1.1, 3.4, 1), seed + 9) > 1.02 - rot * (.35 + c.v); grain = _grain(c, seed) < .75 * k ** 2.2; side = (np.minimum(c.u, 1 - c.u) * c.w / 2 < .9 * noise(q, (9, 1.3, 9), seed + 4) * (.25 + c.v))
        return g(c) - .05 * k, np.where((c.v > edge) | hole | grain | side, 0, 1)
    return f
def _grain(c, seed): r = np.random.default_rng(seed * 1000 + int(abs(c.P[:, 0].mean()) * 97) + c.w * 13 + c.h); return r.uniform(0, 1, len(c.u))
SUFFIX = ('', 'b', 'c', 'd')
def strip(m, parent, name, at, turn, lean, lens, wide, mats, thick=0, dens=2, bend=0, roll=0):
    """A band of cloth hanging from `at`: one bone for each piece. A negative x rotation swings it away from the body."""
    x, y, z = at; b = parent
    for j, (l, w, mt) in enumerate(zip(lens, wide, mats)):
        b = m.bone(name + SUFFIX[j], b, (x, y, z), (-lean, turn[1], turn[2]) if j == 0 else (bend, 0, roll)); t = thick if j < len(lens) - 1 else 0; m.fine(b, (x - w / 2, y - l, z - t / 2), (w, l + (.35 if j else .5), t), mt, dens, faces='nsewd' if t else 'n'); y -= l
def around(i, n, rx, rz, off=0): a = off + 360 * i / n; q = math.radians(a); return a, -rx * math.sin(q), -rz * math.cos(q)
# prefix, strips, pieces, how far they swing, how much `flare` lifts them. The same table is in client/Cloth.java.
CLOTH = (('robe', 12, 3, 4.5, .62), ('under', 8, 3, 3.5, .35), ('mantle', 11, 2, 3., .7), ('cape', 5, 4, 5.5, .75), ('slv_r', 5, 2, 7., .5), ('slv_l', 5, 2, 7., .5), ('wing_r', 8, 4, 6., .12), ('wing_l', 8, 4, 6., .12))
def cloth(model, t, amount=1., flare=0., speed=0.):
    """Degrees to add at tick t. flare lifts the cloth, speed (blocks a tick, ahead) lets it stream behind him."""
    out = {}
    for g, (p, n, segs, amp, lift) in enumerate(CLOTH):
        for i in range(n):
            back = -math.cos(2 * math.pi * i / n) if p in ('robe', 'under', 'mantle') else 1 if p == 'cape' else .4
            for j in range(segs):
                name = p + str(i) + SUFFIX[j]
                if name not in model.bones: continue
                a = amp * amount * (.45 + .55 * j); s = math.sin(t * .055 + i * 1.7 + g - j * .9) + .5 * math.sin(t * .13 + i * 2.9 - j * 1.3); c = math.sin(t * .043 + i * 2.3 + g - j * .8)
                out[name] = (a * s - lift * flare * (1 if j == 0 else .45) - speed * (110 if j == 0 else 60) * back * (1 if back > 0 else .35), 0, a * .7 * c)
    return out

# ---------- the body
def build(torn, man=False):
    """man: what is left at the end. No collar, no mantle, sloping shoulders, a plain narrow robe."""
    M = {'face': Mat(FINE, face, light=0, ao=0, extra=(FINEV,), grain=0), 'skin': Mat(SKIN, lambda c: (.15 + .10 * (fbm(c.P, (1.1, 2.4, 1.1), 2) - .5), np.ones(len(c.u)), veins(c.P, 1.2, 60) > .5), light=1.3, ao=.60, extra=(VEIN,), grain=.4), 'nail': Mat('0a0708 1b1315 32262a 4d4044', lambda c: -.1),
         'rib': Mat(SKIN, lambda c: -.10 + .2 * (fbm(c.P, (1.2, 1, 1.2), 8) - .5) - .2 * veins(c.P, 1.0, 62), light=1.6, ao=1.1), 'gut': Mat('050304 0c0709 170e11 24171b 33242a', lambda c: .25 * (fbm(c.P, (1, 2.5, 1), 9) - .5)),
         'cloth': Mat(VOID, weave(3)), 'cloth2': Mat(VOID, weave(13, .17)), 'hang': Mat(VOID, ragged(4, .55, .20)), 'mid': Mat(VOID, ragged(14, 1.0, .16)), 'web': Mat(VOID, ragged(15, .96, .36, .2)), 'hem': Mat(VOID, ragged(5, .05, .38)), 'shard': Mat(VOID, ragged(6, .25, .12, .18)), 'thin': Mat(HUNG, ragged(7, .0, .42)), 'wing': Mat(VOID, ragged(8, .60, .34, .2)), 'wing2': Mat(VOID, ragged(9, .0, .54, .2)),
         'eye': Mat('0c0002 3a0206 8a060c d8100e ff2616 ff5230', eye, light=0, ao=0, glow=1), 'gaze': Mat('ff1408', lambda c: (0, 0), light=0, ao=0), 'step': Mat('f3ebd2 fffdf4', lambda c: .2, glow=1., ao=0), 'green': Mat('12a040 30e068 b0ffc8', lambda c: .3 - .3 * np.abs(c.v - .5), glow=1., ao=0), 'ward': Mat('2f7fe0 5aa0f0 a8d4ff', lambda c: .3 - .3 * np.abs(c.v - .5), glow=1., ao=0), 'kill': Mat('30e068 8affae f0fff4', lambda c: .2, glow=1., ao=0),
         'maw': Mat('020102 0a0304 160608', lambda c: -.1, ao=0), 'tooth': Mat('3a322c 6b6154 9a8f7d c2b8a4', lambda c: .1 - .3 * c.v, ao=0), 'lid': Mat(FINE, lambda c: -.02 - .22 * c.v, light=0, ao=0),
         'ear': Mat(FINE, lambda c: .16 - .24 * bump(c.u - .5, c.v - .45, .26, .26) * (c.f in 'we'), light=.8, ao=.3, grain=0),
         'wand': Mat('1a1512 3a312a 6a5d4e 978974 beb29b ddd3bf', lambda c: .22 * np.sin(c.P[:, 2] * 2.4 + c.x) + .1, light=1.2)}
    n_ = 'voldemort_torn' if torn else 'voldemort_man' if man else 'voldemort'; m = Sculpt2(n_, (512, 256), M); m.bone('root', None, (0, 0, 0)); m.bone('flare', None, (0, 0, 0)); hips = m.bone('hips', 'root', (0, 19, 0))
    m.fine(hips, (-2.2, 9, -1.4), (4.4, 10.5, 2.8), 'cloth'); m.fine(hips, (-2.5, 17.4, -1.7), (5, 3.2, 3.4), 'cloth2')
    for s, q in ((-1, '_r'), (1, '_l')):                              # bare feet that hang: toes down, nothing carries him
        f = m.bone('foot' + q, hips, (1.1 * s, 7, 0)); x = 1.1 * s; m.flimb(f, (x, 9, 0), (x, 4.2, .3), (1.25, 1.3), (.95, 1.0), 'skin', 2, 3); m.flimb(f, (x, 4.4, .4), (x + .15 * s, 1.9, -1.5), (1.2, 1.1), (1.5, .75), 'skin', 2, 3)
        for k in range(4): a = (x + (k - 1.5) * .37 + .15 * s, 2.0 - .1 * abs(k - 1), -1.5); m.flimb(f, a, (a[0], a[1] - 1.25 + .15 * k, -2.1), .33, .26, 'skin', 1, 3); m.fmid(f, (a[0], a[1] - 1.25 + .15 * k, -2.25), (.24, .4, .16), 'nail', 3)
    ch = m.bone('chest', hips, (0, 20, 0))
    if torn:
        m.fine(ch, (-2.0, 19.6, -1.0), (4.0, 11, 2.4), 'gut'); m.fmid(ch, (0, 26.6, -1.55), (.75, 7.4, .5), 'rib', 3); m.flimb(ch, (0, 19.5, 1.2), (0, 31, 1.5), .9, .9, 'rib', 6, 3)
        for k in range(6):
            y = 30.0 - k * 1.42; w = (2.3, 2.75, 2.95, 2.9, 2.65, 2.2)[k]
            for s in (-1, 1): m.fmid(ch, (s * (.3 + w / 2) * .98, y - .15 * k, -1.62), (w, .55, .5), 'rib', 3, (0, 12 * s, (9 + 2.2 * k) * -s)); m.fmid(ch, (s * w * 1.04, y - .75 - .22 * k, -.2), (.5, .55, 2.6), 'rib', 3, (9, 0, 0))
        for s in (-1, 1): m.flimb(ch, (.3 * s, 30.6, -1.7), (3.9 * s, 31.6, -.6), .55, .6, 'rib', 3, 3); m.fine(ch, (1.9 if s > 0 else -4.1, 19.4, -1.5), (2.2, 12.6, 3.9), 'cloth2', rot=(0, 0, 3 * s)); m.fmid(ch, (2.35 * s, 25, -2.1), (1.7, 11.5, 0), 'shard', 2, (0, -18 * s, -5 * s))
        m.fine(ch, (-3.6, 19.4, 1.4), (7.2, 12.4, 1.3), 'cloth')
    else:
        m.fine(ch, (-2.5, 19.4, -1.7), (5.0, 6, 3.6), 'cloth', rot=(2, 0, 0)); m.fine(ch, (-2.7, 24.6, -1.9), (5.4, 7.0, 4.0), 'cloth2', rot=(-2, 0, 0)); m.fmid(ch, (0, 30.4, -2.02), (1.3, 3.2, .4), 'rib', 3, (6, 0, 0))
        for s in (-1, 1): m.fmid(ch, (.95 * s, 26.6, -2.25), (1.5, 11, .5), 'cloth', 2, (0, 8 * s, -4.5 * s)); m.flimb(ch, (.4 * s, 30.7, -1.8), (2.2 * s, 30.9, -1.2), .5, .5, 'rib', 2, 3)
    for s in (-1, 1): m.fmid(ch, (3.2 * s, 30.9 - .8 * man, .2), (2.9, 1.8, 3.4), 'cloth2', 2, (0, 0, (-32 - 10 * man) * s)); m.fmid(ch, (4.5 * s, 29.7 - 1.1 * man, .2), (1.7, 2.3, 2.7), 'cloth', 2, (0, 0, (-48 - 14 * man) * s))
    m.fmid(ch, (0, 31.3, 1.7), (5.4, 2.6, 2.4), 'cloth2', 2, (24, 0, 0))                                    # the hunch
    # a torn collar that stands behind the head like a black crown: from far away the skull is seen against it
    for i, (a, l, w, le) in enumerate(((-116, 5.0, 2.3, 34), (-86, 8.4, 2.8, 34), (-54, 11.4, 3.2, 24), (-19, 10.2, 3.1, 8), (15, 12.0, 3.2, 8), (50, 9.6, 3.1, 24), (84, 9.4, 2.7, 34), (116, 4.6, 2.3, 34)) if not man else ()):
        r = math.radians(a); x, z = 2.9 * math.sin(r), 1.1 + 2.0 * math.cos(r); b = m.bone(f'collar{i}', ch, (x, 30.8, z), (0, 180 + a, 180)); m.fine(b, (x - w / 2, 30.8 - l, z), (w, l + .8, 0), 'shard', 2, rot=(-le * .6, 0, 0), pivot=(x, 30.8, z)); m.fine(b, (x - w / 2 + .2, 30.8 - l * .45, z - .3), (w - .4, l * .45 + .6, .6), 'cloth', 2, rot=(-le * .6, 0, 0), pivot=(x, 30.8, z), faces='nsew')
    neck = m.bone('neck', ch, (0, 31.2, .7)); m.flimb(neck, (0, 30.6, .9), (0, 37.4, -.3), (1.75, 1.8), (1.5, 1.6), 'skin', 5, 3)
    for s in (-1, 1): m.flimb(neck, (.55 * s, 30.9, -.5), (1.0 * s, 36.7, -.9), .42, .5, 'skin', 4, 3)                # cords
    for k in range(4): m.fmid(neck, (0, 31.6 + k * 1.25, 1.75 - k * .44), (.6, .6, .7), 'skin', 3, (22, 0, 0))         # vertebrae
    head = m.bone('head', neck, (0, 36.6, -1.2)); jaw = m.bone('jaw', head, (0, 37.2, -1.6)); k = cover(m, head, jaw); print(n_, 'head:', k, 'plates')
    x0, y0, z0 = DX; m.fine(head, (-.95, 36.4, z0 - 1.9), (1.9, 1.1, 1.3), 'maw', 2, faces='nd'); m.fine(head, (-1.2, 35.5, z0 - .35), (2.4, 2.4, 0), 'maw', 2); m.fine(jaw, (-.8, 35.8, z0 - 1.8), (1.6, .8, 1.2), 'maw', 2, faces='nu')
    for i in range(7): x = (i - 3) * .42; m.fmid(head, (x * .66, 36.92 + .03 * abs(i - 3), z0 - 2.36 + .30 * x * x), (.20, .60 if i % 3 else .78, .12), 'tooth', 4, (0, 0, (i * 5 % 3 - 1) * 5))
    for i in range(6): x = (i - 2.5) * .42; m.fmid(jaw, (x * .64, 36.52 + .03 * abs(i - 2.5), z0 - 2.26 + .30 * x * x), (.18, .56 if i % 2 else .42, .12), 'tooth', 4)
    for s, q in ((-1, '_r'), (1, '_l')):
        ex = 1.02 * s; ez = min(brentz(ex + k * s, 39.40 + .19 * k) for k in (-.42, -.2, 0, .25)) - .03; m.fmid(head, (ex, 39.40, ez), (1.02, .34, 0), 'eye', 20, (0, 0, -11 * s), faces='n')
        l = m.bone('lid' + q, head, (ex, 39.62, ez - .05), (0, 0, 0)); m.fmid(l, (ex, 39.56, ez - .05), (1.16, .15, 0), 'lid', 8, (0, 0, -15 * s), faces='n')
        # ears: small, close to the head, almost without a lobe
        for (y, z, h, d, a) in ((39.35, .55, 1.35, .62, 12), (38.65, .35, .8, .42, 4)): m.fmid(head, (2.14 * s if y > 39 else 1.92 * s, y, z0 + z - .1), (.22, h, d), 'ear', 8, (a, 14 * s, -6 * s))
    g = m.bone('gaze', head, (0, 39.36, z0 - 3.0)); m.fine(g, (-3.6, 37.76, z0 - 3.0), (7.2, 3.2, 0), 'gaze', 4)
    # skirts: heavy bands outside, thin ones inside, both longer than he is
    for i in range(12):
        a, x, z = around(i, 12, 2.7, 1.9); front = i in (0,) or torn and i in (1, 11); b = -math.cos(math.radians(a)); l3 = 6.4 + 1.6 * max(0, b) + (i * 5 % 3) * .7
        if front and torn: continue
        strip(m, hips, f'robe{i}', (x, 19.6, z), (0, a, 0), *((7 + 3 * max(0, b), (6.6, 6.0, l3), (2.1, 2.6, 3.2), ('cloth' if i % 2 else 'cloth2', 'mid', 'hem')) if not man else (2, (6.6, 6.2, 5.6 + .3 * (i % 3)), (1.75, 1.9, 2.1), ('cloth' if i % 2 else 'cloth2', 'mid', 'hang'))), .7, bend=-2 - 5 * max(0, b) if not man else 0)
    for i in range(8): a, x, z = around(i, 8, 1.9, 1.3, 22); strip(m, hips, f'under{i}', (x, 18.4, z), (0, a, 0), 4, (6, 6, 5.4), (2.0, 2.4, 2.6), ('cloth', 'mid', 'thin'), .4)
    for i in range(11): a, x, z = around(i, 11, 3.6, 2.1, 0); strip(m, ch, f'mantle{i}', (x, 32.5 - .55 * abs(x), z + .3), (0, a, 0), 17 if abs(x) > 2 else 9, ((2.2, 2.4) if i in (1, 10) else (3.2 + (i * 7 % 4) * .8, 3.4 + (i * 5 % 4) * .9)), (2.4, 2.6), ('cloth2', 'shard'), .6) if not (i == 0 or man) else None
    for i in range(0 if man else 5): x = (i - 2) * 1.75; strip(m, ch, f'cape{i}', (x, 31.4 - .2 * abs(i - 2), 2.9), (0, 180 + (i - 2) * -14, 0), 5, (8, 8, 8, 8.6 + (i % 2) * 1.6), (2.5, 2.9, 3.2, 3.5), ('cloth', 'cloth2', 'mid', 'hem'), .5, bend=-3)
    for q, s in (('_r', -1), ('_l', 1)):
        X = 4.5 * s; a = m.bone('arm' + q, ch, (4.2 * s, 30.4, .2)); m.flimb(a, (X, 31, .2), (X, 21.6, .2), (2.0, 2.3), (1.6, 1.8), 'cloth', 3, 2); f = m.bone('fore' + q, a, (X, 21.8, .2)); m.flimb(f, (X, 22.4, .2), (X, 15.6, .2), (1.8, 2.0), (2.4, 2.8), 'cloth2', 3, 2); m.flimb(f, (X, 16.6, .2), (X, 12.6, .2), (1.0, 1.0), (.75, .85), 'skin', 2, 3)
        sl = m.bone('sleeve' + q, f, (X, 16.4, .2))
        for i in range(5): t, x, z = around(i, 5, 1.25, 1.45, 36); strip(m, sl, f'slv{q}{i}', (X + x, 16.6, .2 + z), (0, t, 0), 10, (3.6 + (z > 0) * 1.2, 4.4 + (z > 0) * 3.4), (1.9, 2.2), ('mid', 'hem'), .45)
        h = m.bone('hand' + q, f, (X, 12.8, .2)); m.flimb(h, (X, 13.0, .2), (X, 10.4, .1), (.7, 1.1), (.65, 1.9), 'skin', 2, 3)
        for k in range(4):                                             # fingers a hand and a half long
            z = -.72 + k * .52; l = (2.5, 2.85, 2.7, 2.2)[k]; F = m.bone(f'finger{k}{q}', h, (X, 10.5, z), ((k - 1.5) * 5, 0, 0)); m.flimb(F, (X, 10.7, z), (X, 10.5 - l, z), .46, .38, 'skin', 2, 3, over=.3); m.fmid(F, (X, 10.5 - l, z), (.52, .5, .48), 'skin', 3)
            G = m.bone(f'finger{k}b{q}', F, (X, 10.5 - l, z)); m.flimb(G, (X, 10.6 - l, z), (X, 10.5 - l * 1.95, z), .38, .28, 'skin', 2, 3, over=.3); m.fmid(G, (X, 10.5 - l * 2.12, z), (.24, 1.0, .26), 'nail', 3)
        T = m.bone('thumb' + q, h, (X, 12.0, -.8), (-34, 0, 0)); m.flimb(T, (X, 12.0, -.8), (X, 9.2, -.8), .5, .34, 'skin', 2, 3); m.fmid(T, (X, 8.8, -.8), (.24, .8, .26), 'nail', 3)
    # the wand: pale, knotted, with a bone hook at its end
    w = m.bone('wand', 'hand_r', (-3.7, 9.5, -.4)); x, y, z = -3.7, 9.3, -.4
    for k in range(8): t = k / 7; q = .62 - .36 * t; m.fmid(w, (x + .06 * math.sin(k * 2), y + .06 * math.cos(k * 3), z + 1.5 - k * 1.45), (q, q, 1.6), 'wand', 3, (0, 0, 23 * k))
    for k in (0, 1.6, 4.4): m.fmid(w, (x, y, z + .7 - k), (.92 - .06 * k, .92 - .06 * k, .5), 'wand', 3, (0, 0, 45))
    m.flimb(w, (x, y, z + 2.1), (x, y - 1.2, z + 2.9), .5, .22, 'wand', 2, 3); m.bone('tip', 'wand', (x, y, z - 9.4)); spark(m, 'wand', (x, y, z - 9.7), (('step', 'step', 'green'), ('ward', 'ward', 'ward'), ('kill', 'kill', 'green')), .8)
    if torn:
        for s, q in ((-1, '_r'), (1, '_l')):
            up, roll, ln = 146, -17, (9.5, 9.5, 9, 8); at = (1.6 * s, 30.4, 2.7); strip(m, ch, f'wing{q}0', at, (0, 26 * s, up * s), -8, ln, (1.7, 2.0, 2.0, 2.2), ('cloth', 'web', 'web', 'wing2'), .6, roll=roll * s)
            for i in range(1, 8):                                      # each hangs from its place on the arm
                d = (4, 9, 13.5, 18.5, 22.5, 27.5, 32)[i - 1]; j = min(3, int(np.searchsorted(np.cumsum(ln), d, 'right'))); L = ((7.5, 5.6, 12, 7, 10.5, 4.6, 7.5) if s < 0 else (5.4, 10.5, 7.4, 12.5, 5.8, 9, 4.2))[i - 1]; w = (3.0, 3.8, 4.2, 4.2, 3.8, 3.2, 2.6)[i - 1]; strip(m, f'wing{q}0' + SUFFIX[j], f'wing{q}{i}', (at[0], at[1] - d, at[2] + .06 * i), (0, 0, (-(up + roll * j) + 6 + 5 * i) * s), 0, (L, L, L * 1.1), (w, w * 1.1, w * 1.1), ('web', 'web', 'wing2'), 0, roll=(4 - 2 * i) * s)
    m.bake((9, 7, 1.6) if torn else (6, 5, 1.6), reach=6); halo(m); return m
def eye(c):
    """An almond, hardly open: dark blood, a red ring, and a slit from lid to lid."""
    x, y = (c.u - .5) * 2, (c.v - .5) * 2; r = np.hypot(x / .62, y / 1.5); v = np.where(r < 1, .40 - .40 * r ** 2, -.30); return np.where(np.abs(x) < .105, -.5, v), np.where(np.abs(y) < 1.02 * (1 - np.abs(x) ** 2.4) ** .8 + .08, 1, 0)

def halo(m):
    """The faint red in the air before his eyes: only in the glow layer, which blends. The mask of the eyes themselves stays full."""
    c = m.bones['gaze']['cubes'][0]['uv']; f = next(iter(c.values())); (x0, y0), (w, h) = f['uv'], f['uv_size']; x0, y0, w, h = int(x0), int(y0), math.ceil(w), math.ceil(h); g = np.asarray(m.glow).copy(); X, Y = np.meshgrid((np.arange(w) + .5) / w * 7.2 - 3.6, (np.arange(h) + .5) / h * 3.2 - 1.6); a = np.zeros((h, w))
    for s in (-1, 1): a = np.maximum(a, np.clip(1 - np.hypot((X - 1.02 * s) / 1.0, Y / .55), 0, 1) ** 1.7 * .34 + np.exp(-(Y / .1) ** 2) * np.clip(1 - np.abs(X - 1.02 * s) / 2.3, 0, 1) ** 2 * .20)
    g[y0:y0 + h, x0:x0 + w, :3] = (255, 30, 14); g[y0:y0 + h, x0:x0 + w, 3] = (np.floor(a * 24) / 24 * 255).astype(np.uint8); m.glow = Image.fromarray(g); m.glow.save(sculpt.A / f'textures/entity/{m.name}_glowmask.png', optimize=True)
def repaint(m, name, f):
    """Another painting of the same model."""
    im, gl = f(np.asarray(m.img).astype(float), np.asarray(m.glow).copy()); d = sculpt.A / 'textures/entity'; m2 = type('Skin', (), {})(); m2.img, m2.glow = Image.fromarray(im.clip(0, 255).astype(np.uint8)), Image.fromarray(gl); m2.img.save(d / f'{name}.png', optimize=True); m2.glow.save(d / f'{name}_glowmask.png', optimize=True); return m2

# ---------- how he moves
F4 = range(4)
REST = {'chest': (9, 0, 0), 'neck': (16, 0, 0), 'head': (-23, 0, 0), 'arm_r': (-20, 0, 7), 'fore_r': (-40, 0, 0), 'wand': (46, 0, 0), 'arm_l': (-5, 0, -8), 'fore_l': (-30, 0, 0), 'hand_l': (22, 0, 0),
        **{f'finger{k}_r': (0, 0, -30) for k in F4}, **{f'finger{k}b_r': (0, 0, -128) for k in F4}, 'thumb_r': (0, 0, -40), **{f'finger{k}_l': (0, 0, 14 + 4 * k) for k in F4}, **{f'finger{k}b_l': (0, 0, 26 + 3 * k) for k in F4}, 'thumb_l': (0, 0, 16)}
UP = 1.8                                                            # he hangs this far above the ground
def anims():
    a = Anim(REST); fl = lambda *k: {'flare': dict(pos=[(t, (v, 0, 0), *e) for t, v, *e in k])}; hover = lambda L, h=.8: {'root': dict(pos=[(0, (0, UP, 0)), (L / 2, (0, UP + h, 0)), (L, (0, UP, 0))])}
    hang = lambda L, amp: {f'{p}{i}{q}': dict(rot=wave(L, amp * (1 + .5 * (q == 'c')), i * .37 - .15 * (q == 'c'))) for p, n in (('robe', 12), ('cape', 5)) for i in range(n) for q in ('b', 'c')}
    claw = lambda *k: {f'finger{i}{b}_l': key(*[(t + .03 * i * (0 < t < k[-1][0]), (0, 0, v * (1 if b == '' else 1.5)), *e) for t, v, *e in k]) for i in F4 for b in ('', 'b')}
    # idle: almost nothing moves; only the head turns, slowly, and the fingers of the free hand
    a.loop('idle', 8, {**hang(8, 2), **hover(8), **fl((0, 0), (8, 0)), **claw((0, 0), (2.2, 14), (2.7, -8), (5, 6), (8, 0)), 'chest': key((0, Z), (4, (-1.5, 0, 0)), (8, Z)), 'neck': key((0, (0, -3, 0)), (3.4, (2, 3, 3)), (8, (0, -3, 0))), 'head': key((0, (0, 0, -4)), (2.6, (0, 0, -4)), (4.2, (1, 0, 11)), (6.4, (1, 0, 11)), (8, (0, 0, -4))), 'arm_l': key((0, Z), (4, (-3, 0, -2)), (8, Z)), 'arm_r': key((0, Z), (4, (-2, 0, 1)), (8, Z))})
    a.loop('walk', 2, {**hang(2, 3), **hover(2, .5), **fl((0, 6), (2, 6)), 'chest': key((0, (9, 0, 0)), (1, (11, 0, 0)), (2, (9, 0, 0))), 'neck': key((0, (4, 0, 0)), (2, (4, 0, 0))), 'head': key((0, (-11, 0, 3)), (1, (-13, 0, -3)), (2, (-11, 0, 3))), 'arm_l': key((0, (22, 0, -8)), (1, (26, 0, -10)), (2, (22, 0, -8))), 'fore_l': key((0, (12, 0, 0)), (2, (12, 0, 0))), 'arm_r': key((0, (4, 0, 5)), (1, (7, 0, 5)), (2, (4, 0, 5))), 'foot_r': key((0, (18, 0, 0)), (2, (18, 0, 0))), 'foot_l': key((0, (24, 0, 0)), (2, (24, 0, 0)))})
    # a cast: slow, slow, then the line is simply there. w = when the arm stops rising, h = when it strikes
    def cast(n, L, w, h, up, elbow, wand, free, side=0, twist=-24, jaw=6, light='step'):
        g = h - .1; both = light == 'ward'
        a.once(n, L, {**fl((0, 0), (w, 14), (h, 34, 'easeOutCubic'), (L, 0)), **claw((0, 0), (w, 30), (h, -14, 'easeInExpo'), (L, 0)), **glow(light, w, h), 'root': dict(pos=[(0, (0, UP, 0)), (w, (0, UP + 1.6, 1), 'easeInOutSine'), (h, (0, UP + .2, -2.5), 'easeInExpo'), (L, (0, UP, 0))]), 'arm_r': key((0, Z), (w, up, 'easeInOutSine'), (g, up), (h, (-46, side * -.3, -8), 'easeInExpo'), (min(h + .28, L - .1), (-44, side * -.3, -8)), (L, Z)), 'fore_r': key((0, Z), (w, (elbow, 0, 0), 'easeInOutSine'), (g, (elbow, 0, 0)), (h, (36, 0, 0), 'easeInExpo'), (min(h + .28, L - .1), (34, 0, 0)), (L, Z)), 'wand': key((0, Z), (w, (wand, 0, 0)), (g, (wand, 0, 0)), (h, (26, 0, 0), 'easeInExpo'), (min(h + .28, L - .1), (26, 0, 0)), (L, Z)),
                   'arm_l': key((0, Z), (w, free, 'easeInOutSine'), (h, (26, 0, -34) if not both else (-60, 0, 0), 'easeInExpo'), (L, Z)), 'fore_l': key((0, Z), (w, (24 if both else 0, 0, 0)), (L, Z)), 'chest': key((0, Z), (w, (-10, twist, 0)), (h, (12, -twist * .8, 0), 'easeInExpo'), (L, Z)), 'neck': key((0, Z), (w, (-6, 0, 0)), (h, (10, 0, 0), 'easeInExpo'), (L, Z)), 'head': key((0, Z), (w, (12, -twist * .8, 9)), (h, (-16, twist * .6, 0), 'easeInExpo'), (L, Z)), 'jaw': key((0, Z), (w, Z), (h, (jaw, 0, 0), 'easeInExpo'), (L, Z))})
    # each can be told by its outline: three curses = drawn wide to the side; the heavy one = both hands straight up; the quick one = a jab from the hip
    cast('cast', 1.3, .7, .85, (26, 0, 96), 22, 22, (-16, 0, -30), 0, -20); cast('cast2', 1.3, .7, .85, (40, 0, 66), 16, 30, (-50, 0, -20), 26, -34); cast('heavy', 1.9, 1.1, 1.3, (-148, 0, -18), 32, -34, (-160, 0, 20), 0, 0, 20, 'ward'); cast('quick', .8, .3, .42, (52, 0, 16), -46, 42, (-10, 0, -14), 10, -18)
    a.once('pain', .7, {**fl((0, 0), (.12, 20), (.7, 0)), 'chest': key((0, Z), (.12, (-16, 14, 0), 'easeOutCubic'), (.7, Z)), 'neck': key((0, Z), (.12, (-12, 0, 0), 'easeOutCubic'), (.7, Z)), 'head': key((0, Z), (.12, (-10, -22, 16), 'easeOutCubic'), (.7, Z)), 'jaw': key((0, Z), (.12, (16, 0, 0), 'easeOutCubic'), (.7, Z)), 'arm_l': key((0, Z), (.12, (-34, 0, -40), 'easeOutCubic'), (.7, Z))})
    a.loop('stagger', 1, {**hover(1, -.6), **fl((0, 8), (1, 8)), 'chest': key((0, (22, 0, 6)), (.5, (27, 0, -4)), (1, (22, 0, 6))), 'neck': key((0, (10, 0, 0)), (1, (10, 0, 0))), 'head': key((0, (18, 0, -10)), (.5, (26, 0, 10)), (1, (18, 0, -10))), 'jaw': key((0, (12, 0, 0)), (.5, (8, 0, 0)), (1, (12, 0, 0))), 'arm_r': key((0, (4, 0, 16)), (.5, (-2, 0, 22)), (1, (4, 0, 16))), 'arm_l': key((0, (-62, 0, 26)), (1, (-62, 0, 26))), 'fore_l': key((0, (-62, 0, 0)), (1, (-62, 0, 0)))})
    a.loop('shield', 2, {**hover(2), **fl((0, 8), (2, 8)), **claw((0, -20), (1, -26), (2, -20)), 'arm_l': key((0, (-82, -14, 0)), (1, (-86, -10, 0)), (2, (-82, -14, 0))), 'fore_l': key((0, (20, 0, 0)), (2, (20, 0, 0))), 'hand_l': key((0, (-62, 0, 0)), (2, (-62, 0, 0))), 'chest': key((0, (2, -16, 0)), (2, (2, -16, 0))), 'head': key((0, (0, 14, 8)), (2, (0, 14, 8)))})
    # avada: the arms open like something that has all night; at 25 ticks he is still; at 27 it is over
    a.once('avada', 2.4, {**fl((0, 0), (1.25, 40), (1.38, 70, 'easeOutCubic'), (2.4, 0)), **claw((0, 0), (1.2, -22), (1.38, 40, 'easeInExpo'), (2.4, 0)), **glow('kill', 1.1, 1.38), **{f'wing_{q}0': key((0, Z), (1.1, (14, -22 * s, -16 * s), 'easeInOutSine'), (1.27, (14, -22 * s, -16 * s)), (1.4, (4, 4 * s, -4 * s), 'easeInExpo'), (2.4, Z)) for q, s in (('r', -1), ('l', 1))}, 'wand': key((0, Z), (1.0, (-38, 0, 0)), (1.27, (-38, 0, 0)), (1.38, (26, 0, 0), 'easeInExpo'), (1.8, (26, 0, 0)), (2.4, Z)), 'root': dict(pos=[(0, (0, UP, 0)), (1.1, (0, 9, 0), 'easeInOutSine'), (1.27, (0, 9, 0)), (1.38, (0, 6, -4), 'easeInExpo'), (1.8, (0, 6, -4)), (2.4, (0, UP, 0))]),
            'arm_r': key((0, Z), (.5, (-20, 0, 80), 'easeInOutSine'), (1.0, (14, 0, 140), 'easeInOutSine'), (1.27, (14, 0, 141)), (1.38, (-46, 0, -8), 'easeInExpo'), (1.8, (-44, 0, -8)), (2.4, Z)), 'fore_r': key((0, Z), (1.0, (32, 0, 0)), (1.27, (32, 0, 0)), (1.38, (36, 0, 0), 'easeInExpo'), (1.8, (36, 0, 0)), (2.4, Z)), 'arm_l': key((0, Z), (.8, (8, 0, -40), 'easeInOutSine'), (1.0, (10, 0, -46)), (1.27, (10, 0, -46)), (1.4, (24, 0, -44), 'easeInExpo'), (2.4, Z)), 'chest': key((0, Z), (1.0, (-14, 0, 0), 'easeInOutSine'), (1.27, (-14, 0, 0)), (1.38, (14, 14, 0), 'easeInExpo'), (1.8, (13, 13, 0)), (2.4, Z)),
            'neck': key((0, Z), (1.12, (-10, 0, 0)), (1.38, (14, 0, 0), 'easeInExpo'), (2.4, Z)), 'head': key((0, Z), (1.0, (16, 0, 6)), (1.27, (16, 0, 6)), (1.38, (-20, -12, 0), 'easeInExpo'), (2.4, Z)), 'jaw': key((0, Z), (1.0, Z), (1.38, (30, 0, 0), 'easeInExpo'), (1.8, (26, 0, 0)), (2.4, Z))})
    point = lambda L: {'wand': key((0, (26, 0, 0)), (L, (26, 0, 0))), 'fore_r': key((0, (36, 0, 0)), (L, (36, 0, 0)))}
    a.loop('hold', 1, {**point(1), **hover(1), **fl((0, 14), (1, 14)), **claw((0, 20), (.5, 34), (1, 20)), 'arm_r': key((0, (-54, 0, -6)), (.25, (-56, 1, -5)), (.5, (-53, -1, -6)), (.75, (-56, 0, -7)), (1, (-54, 0, -6))), 'chest': key((0, (4, 12, 0)), (1, (4, 12, 0))), 'head': key((0, (-4, -10, 12)), (.5, (-2, -10, 16)), (1, (-4, -10, 12))), 'jaw': key((0, (5, 0, 0)), (1, (5, 0, 0))), 'arm_l': key((0, (8, 0, -22)), (.5, (4, 0, -26)), (1, (8, 0, -22)))})
    a.loop('beam', .8, {**point(.8), **hover(.8), **fl((0, 46), (.4, 52), (.8, 46)), 'arm_r': key((0, (-54, 0, -12)), (.2, (-57, 2, -11)), (.4, (-53, -2, -13)), (.6, (-56, 1, -12)), (.8, (-54, 0, -12))), 'arm_l': key((0, (-60, 0, 26)), (.4, (-56, 0, 30)), (.8, (-60, 0, 26))), 'fore_l': key((0, (22, 0, 0)), (.8, (22, 0, 0))), 'chest': key((0, (12, 0, 0)), (.4, (15, 0, 0)), (.8, (12, 0, 0))), 'head': key((0, (-14, 0, 0)), (.4, (-10, 0, 4)), (.8, (-14, 0, 0))), 'jaw': key((0, (22, 0, 0)), (.4, (26, 0, 0)), (.8, (22, 0, 0)))})
    a.once('conjure', 2.6, {**fl((0, 0), (1, 44), (1.7, 44), (1.9, 70, 'easeOutCubic'), (2.6, 0)), **claw((0, 0), (1, -24), (1.7, 10), (1.9, 40, 'easeInExpo'), (2.6, 0)), 'root': dict(pos=[(0, (0, UP, 0)), (1, (0, 10, 0), 'easeInOutSine'), (1.75, (0, 10, 0)), (1.9, (0, 5, 0), 'easeInExpo'), (2.6, (0, UP, 0))]), 'arm_r': key((0, Z), (.5, (-100, 0, 20), 'easeInOutSine'), (.9, (-130, 0, -20)), (1.3, (-112, 0, 30)), (1.7, (-130, 0, -20)), (1.9, (-46, 0, 0), 'easeInExpo'), (2.6, Z)), 'arm_l': key((0, Z), (.8, (-112, 0, -44), 'easeInOutSine'), (1.7, (-124, 0, -34)), (1.9, (-34, 0, -50), 'easeInExpo'), (2.6, Z)), 'chest': key((0, Z), (1, (-18, 0, 0), 'easeInOutSine'), (1.7, (-18, 0, 0)), (1.9, (12, 0, 0), 'easeInExpo'), (2.6, Z)), 'neck': key((0, Z), (1, (-12, 0, 0)), (1.9, (6, 0, 0)), (2.6, Z)), 'head': key((0, Z), (1, (-6, 0, 8)), (1.7, (-6, 0, -8)), (1.9, Z), (2.6, Z)), 'jaw': key((0, Z), (1.7, Z), (1.9, (24, 0, 0), 'easeInExpo'), (2.6, Z))})
    # the laugh makes hardly a movement: the mouth opens, and opens
    a.loop('laugh', 1.6, {**hover(1.6), **fl((0, 10), (1.6, 10)), **claw((0, -18), (.8, -8), (1.6, -18)), 'chest': key((0, (-10, 0, 0)), (.15, (-8, 0, 0)), (.3, (-11, 0, 0)), (.45, (-8, 0, 0)), (.6, (-11, 0, 0)), (1.6, (-10, 0, 0))), 'neck': key((0, (-8, 0, 0)), (1.6, (-8, 0, 0))), 'head': key((0, (4, 0, 14)), (.8, (0, 0, 19)), (1.6, (4, 0, 14))), 'jaw': key((0, (22, 0, 0)), (.15, (31, 0, 0)), (.3, (23, 0, 0)), (.45, (31, 0, 0)), (.6, (22, 0, 0)), (.9, (33, 0, 0)), (1.6, (22, 0, 0))), 'arm_l': key((0, (-10, 0, -40)), (1.6, (-10, 0, -40))), 'arm_r': key((0, (6, 0, 34)), (1.6, (6, 0, 34)))})
    # the smoke lets go of him: folded together like something hatching, then he unfolds, head last
    a.once('arrive', 3.2, {**fl((0, 8), (1.0, 14), (1.9, 46), (3.2, 0)), **claw((0, 60), (1.4, 50), (2.2, -20), (3.2, 0)), 'root': dict(pos=[(0, (0, UP, 0)), (3.2, (0, UP, 0))]), 'chest': key((0, (52, 0, 0)), (.9, (50, 0, 0)), (2.0, (-4, 0, 0), 'easeInOutSine'), (3.2, Z)), 'neck': key((0, (34, 0, 0)), (1.4, (32, 0, 0)), (2.3, Z), (3.2, Z)), 'head': key((0, (30, 0, 26)), (1.7, (28, 0, 26)), (2.5, (0, 0, 20), 'easeInOutSine'), (2.9, (0, 0, 20)), (3.2, (0, 0, -4))), 'arm_r': key((0, (-34, 0, -16)), (.9, (-34, 0, -16)), (2.1, (8, 0, 18), 'easeInOutSine'), (3.2, Z)), 'arm_l': key((0, (-50, 0, 18)), (.9, (-50, 0, 18)), (2.1, (0, 0, -30), 'easeInOutSine'), (3.2, Z)), 'fore_l': key((0, (-60, 0, 0)), (.9, (-60, 0, 0)), (2.1, (10, 0, 0)), (3.2, Z)), 'fore_r': key((0, (-40, 0, 0)), (.9, (-40, 0, 0)), (2.1, (10, 0, 0)), (3.2, Z))})
    # a new phase: he bends as if something moved in him, and then it comes out of his back
    a.once('change', 2.6, {**fl((0, 0), (1.1, 6), (1.3, 90, 'easeOutCubic'), (1.9, 70), (2.6, 0)), **claw((0, 0), (1.0, 60), (1.25, -30, 'easeInExpo'), (2.6, 0)), 'root': dict(pos=[(0, (0, UP, 0)), (1.05, (0, UP - 1, 0)), (1.3, (0, 12, 0), 'easeInExpo'), (1.9, (0, 11, 0)), (2.6, (0, UP, 0))]), 'chest': key((0, Z), (1.05, (40, 0, 0), 'easeInOutSine'), (1.25, (-30, 0, 0), 'easeInExpo'), (1.9, (-26, 0, 0)), (2.6, Z)), 'neck': key((0, Z), (1.05, (24, 0, 0)), (1.25, (-26, 0, 0), 'easeInExpo'), (1.9, (-20, 0, 0)), (2.6, Z)), 'head': key((0, Z), (.4, (10, 0, 18)), (.7, (16, 0, -20)), (1.05, (24, 0, 8)), (1.25, (-8, 0, 0), 'easeInExpo'), (1.9, (0, 0, 10)), (2.6, Z)), 'jaw': key((0, Z), (1.05, Z), (1.25, (34, 0, 0), 'easeInExpo'), (1.9, (30, 0, 0)), (2.6, Z)), 'arm_r': key((0, Z), (1.05, (-20, 0, -16)), (1.25, (-10, 0, 76), 'easeInExpo'), (1.9, (-10, 0, 70)), (2.6, Z)), 'arm_l': key((0, Z), (1.05, (-50, 0, 20)), (1.25, (-20, 0, -78), 'easeInExpo'), (1.9, (-20, 0, -72)), (2.6, Z)), 'fore_l': key((0, Z), (1.05, (-50, 0, 0)), (1.25, (16, 0, 0)), (2.6, Z))})
    # the last phase: nothing lifts him, nothing moves his robe. A thin man on his feet
    low = {'root': dict(pos=[(0, (0, -.7, 0)), (2, (0, -.7, 0))])}; flat = {'foot_r': key((0, (-16, 0, 0)), (2, (-16, 0, 0))), 'foot_l': key((0, (-16, 0, 0)), (2, (-16, 0, 0)))}
    a.loop('still', 2, {**low, **flat, 'chest': key((0, Z), (2, Z)), 'neck': key((0, (-6, 0, 0)), (2, (-6, 0, 0))), 'head': key((0, (4, 0, 0)), (2, (4, 0, 0)))})
    a.loop('stride', 1.6, {**{b: dict(pos=[(0, (0, -.7, 0)), (1.6, (0, -.7, 0))]) for b in ('root',)}, 'foot_r': key((0, (2, 0, 0)), (.8, (-32, 0, 0)), (1.6, (2, 0, 0))), 'foot_l': key((0, (-32, 0, 0)), (.8, (2, 0, 0)), (1.6, (-32, 0, 0))), 'hips': dict(pos=[(0, (0, -.6, 0)), (.4, Z), (.8, (0, -.6, 0)), (1.2, Z), (1.6, (0, -.6, 0))], rot=[(0, (0, 5, 0)), (.8, (0, -5, 0)), (1.6, (0, 5, 0))]), 'arm_l': key((0, (12, 0, 2)), (.8, (-10, 0, 2)), (1.6, (12, 0, 2))), 'arm_r': key((0, (10, 0, 0)), (1.6, (10, 0, 0)))})
    a.once('flick', .9, {'root': dict(pos=[(0, (0, -.7, 0)), (.9, (0, -.7, 0))]), 'arm_r': key((0, Z), (.55, (-6, 0, 10), 'easeInOutSine'), (.65, (-46, 0, 0), 'easeInExpo'), (.9, Z)), 'fore_r': key((0, Z), (.65, (34, 0, 0), 'easeInExpo'), (.9, Z)), 'wand': key((0, Z), (.65, (26, 0, 0), 'easeInExpo'), (.9, Z)), 'head': key((0, Z), (.65, (-4, 0, 0)), (.9, Z))})
    # he looks at the hand that no longer holds the wand, and falls, like anybody
    a.hold('death', 4.6, {'root': dict(pos=[(0, (0, -.7, 0)), (4.6, (0, -.7, 0))]), 'arm_r': key((0, (-10, 0, 0)), (1.2, (-26, 10, 0)), (2.1, (-24, 10, 0)), (2.6, (14, 0, 4), 'easeInQuad'), (3.4, (22, 0, 62), 'easeInQuad'), (4.6, (22, 0, 62))), 'fore_r': key((0, (-10, 0, 0)), (1.2, (-40, 0, 0)), (2.1, (-40, 0, 0)), (2.8, (10, 0, 0)), (4.6, (30, 0, 0))), **{f'finger{k}{b}_r': key((0, (0, 0, 40)), (1.4 + .1 * k, (0, 0, 66)), (4.6, (0, 0, 44))) for k in F4 for b in ('', 'b')}, 'neck': key((0, Z), (2.2, Z), (3.4, (-14, 0, 0)), (4.6, (-14, 0, 0))), 'chest': key((0, Z), (2.4, Z), (3.4, (-9, 0, 0)), (4.6, (-9, 0, 0))),
           'head': key((0, Z), (1.2, (26, 14, 0)), (2.1, (28, 14, 0)), (2.8, (-6, 0, 6)), (3.4, (4, 0, 34), 'easeInQuad'), (4.6, (4, 0, 34))), 'jaw': key((0, Z), (2.2, Z), (2.8, (12, 0, 0)), (4.6, (14, 0, 0))), 'hips': dict(rot=[(0, Z), (2.2, Z), (2.75, (-8, 0, 4)), (3.4, (-86, 0, 8), 'easeInQuad'), (3.55, (-82, 0, 8)), (3.7, (-86, 0, 8)), (4.6, (-86, 0, 8))], pos=[(0, Z), (2.4, Z), (2.8, (0, -3, 2)), (3.4, (0, -15.6, 6), 'easeInQuad'), (4.6, (0, -15.6, 6))]), 'arm_l': key((0, Z), (2.6, (4, 0, 0)), (3.4, (4, 0, -44), 'easeInQuad'), (4.6, (4, 0, -44)))})
    a.a['conjure']['bones'].update({n: {'scale': dict((t, v, *e) if 0 else (t, (*v, *e)) for t, v, *e in q['scale'])} for n, q in glow('step', 1.7, 1.9).items()}); still(a, ('step', 'ward', 'kill')); a.save('voldemort'); shutil.copyfile(sculpt.A / 'geckolib/animations/entity/voldemort.animation.json', sculpt.A / 'geckolib/animations/entity/voldemort_man.animation.json'); shutil.copyfile(sculpt.A / 'geckolib/animations/entity/voldemort.animation.json', sculpt.A / 'geckolib/animations/entity/voldemort_torn.animation.json'); return a

def cracked(m):
    """Green light under broken skin, on every piece of him that is skin; found by colour, laid out by the place on the body (so lines run on over edges)."""
    P = m.places; sk = np.asarray(m.mask)
    def f(im, gl):
        q = sk == 1; e = np.full(sk.shape, 9.); e[q] = rift(P[q]); body = q & (P[..., 1] < 32) & ((P[..., 1] > 17) | (np.abs(P[..., 0]) > 3)); e[body] = np.minimum(e[body], np.minimum(line(P[body], 2.0, 87), 1.4 * line(P[body], 1.1, 88) + .05)) * .62; e[q & ~body] *= .8; near = np.clip(1 - e / .4, 0, 1)[..., None]; im[..., :3] = np.where(q[..., None], im[..., :3] * (1 - .8 * near) + np.array([10, 90, 34]) * .5 * near, im[..., :3]); on = q & (e < .12); im[on] = (120, 235, 150, 255); gl[on] = (96, 240, 132, 255)
        soft = q & (e >= .12) & (e < .34); gl[soft] = (30, 170, 74, 60); return im, gl
    return repaint(m, 'voldemort_cracked', f)
def man(m):
    """What is left when it has let go of him: an old man. Thin warm skin, wrinkles, spots, tired eyes that are only eyes."""
    P, sk = m.places, np.asarray(m.mask)
    def f(im, gl):
        q = sk == 1; p = P[q]; x, y, z, front, slit, mouth, d = features(p); top = y > 34.6; g = (im[q][:, :3] @ [.30, .59, .11]) / 255 + front * .20 * np.exp(-((y - 39.72 - .34 * (x - 1.02)) / .13) ** 2) * (np.abs(x - .98) < .8); Q = np.stack([x, y, z], 1); low = noise(Q, (2.2, 9, 2.2), 91)
        w = np.zeros(len(p))
        for k in range(4): w = np.maximum(w, front * (x < 1.7) * np.clip(1 - np.abs(y - 41.05 - .42 * k - .10 * np.sin(x * 2.6 + k * 2) - .1 * low) / .07, 0, 1) * (.95 - .15 * k))   # the brow
        for k in range(3): w = np.maximum(w, front * np.clip(1 - np.abs((y - 39.35) - (k - 1) * .75 * (x - 1.45)) / .06, 0, 1) * (x > 1.55) * (x < 2.1) * .8)                      # beside the eyes
        for k in range(2): w = np.maximum(w, front * np.clip(1 - np.abs(np.hypot((x - 1.02) / 1.25, y - 39.55) - .52 - .20 * k) / .055, 0, 1) * (y < 39.25) * (.9 - .3 * k))           # bags under them
        w = np.maximum(w, front * np.clip(1 - np.abs(x - .60 - (38.3 - y) * .36) / .07, 0, 1) * (np.abs(y - 37.5) < .8)); w = np.maximum(w, front * np.clip(1 - np.abs(x - 1.25 - (36.7 - y) * .1) / .06, 0, 1) * (np.abs(y - 36.35) < .45) * .8)
        w = np.maximum(w, front * (np.abs(y - 36.82) < .34) * (d > .06) * (x < 1.0) * np.clip(1 - np.abs(((x * 4.2) % 1) - .5) / .16, 0, 1) * .45); w = np.maximum(w, front * (x < .25) * (x > .1) * (np.abs(y - 40.0) < .35) * .7)
        w = np.where(top, w, np.clip(1 - np.abs(noise(p, (3, .9, 3), 93) - .5) / .05, 0, 1) * .5); spot = (noise(p, .55, 95) > .80) & (noise(p, 2.4, 96) > .48) & (~front | (y > 40.6) | ~top)
        c = np.array([198, 181, 169]) * (.34 + .80 * g)[:, None]; c += np.array([9, -4, -4]) * (bump(x - 1.3, y - 38.5, .5, .4) + bump(x, y - 38.5, .4, .4))[:, None] * front[:, None]; c *= (1 - .36 * w)[:, None]; c = np.where(spot[:, None], c * [.80, .70, .62], c); c = np.where((slit | mouth)[:, None], c * [.62, .48, .46], c); im[q, :3] = c
        e = sk == 2; p = P[e]; s = np.sign(p[:, 0]); X, Y = p[:, 0] - 1.02 * s, p[:, 1] - 39.40; a = np.radians(-11 * s); u = X * np.cos(a) + Y * np.sin(a); r = np.hypot(u, Y * .9); ring = r < .19; k = np.tile([188., 172., 160.], (len(p), 1)); k[np.abs(u) > .33] = (158, 112, 102); k[ring] = (112, 74, 62); k[r < .085] = (20, 14, 14); im[e, :3] = k
        return im, _dim(gl)
    return repaint(m, 'voldemort_man', f)
def _dim(g): g = g.copy(); g[..., 3] = 0; return g
def moved(m, a, t, flare=None, speed=0., amount=1.):
    k = sample(a['bones'].get('flare', {}).get('position', {0: (0, 0, 0)}), t)[0] if flare is None else flare; return cloth(m, t * 20, amount * (1 + k / 40), k, speed)
from geo import sample
if __name__ == '__main__':
    A_ = anims(); calm = build(False); torn_ = build(True); crack = cracked(torn_); old = build(False, True); last = man(old)
    if len(sys.argv) > 1:
        d = sys.argv[1]; k = dict(size=(420, 560)); I = A_.a['idle']
        def shot(m, n, t, skin=None, **o): a = A_.a[n]; keep = m.img, m.glow; m.img, m.glow = (skin.img, skin.glow) if skin else keep; r = view(m, a, t, extra=moved(m, a, t), **{**k, **o}); m.img, m.glow = keep; return r
        body = dict(at=(0, 1.35, 0), dist=5.4)
        sheet(f'{d}/v_body.png', [('front', shot(calm, 'idle', 0, yaw=0, **body)), ('3/4', shot(calm, 'idle', 4, yaw=35, **body)), ('side', shot(calm, 'idle', 0, yaw=90, **body)), ('back', shot(calm, 'idle', 0, yaw=200, **body)), ('torn', shot(torn_, 'idle', 0, yaw=0, at=(0, 1.8, 0), dist=8)), ('torn 3/4', shot(torn_, 'cast', .7, yaw=35, at=(0, 1.8, 0), dist=8)), ('cracked', shot(torn_, 'avada', 1.2, crack, yaw=20, at=(0, 1.8, 0), dist=8)), ('man', shot(old, 'still', 0, last, yaw=20, **body)), *[(f'{n} {t}', shot(torn_ if b else calm, n, t, yaw=0, at=(0, 1.8, 0), dist=7.5)) for n, t, b in (('cast', .75, 0), ('cast2', .75, 0), ('heavy', 1.2, 0), ('quick', .32, 0), ('avada', 1.2, 1), ('avada', 1.4, 1), ('conjure', 1.7, 1), ('cast', .86, 0))]], 4)
        f = dict(size=(560, 560), fov=30, light=1.2); hd = lambda **o: {**f, 'at': (0, 2.42, .5), 'dist': 1.35, 'pitch': 0, **o}
        sheet(f'{d}/v_head.png', [('front', shot(calm, 'still', 0, yaw=0, **hd())), ('3/4', shot(calm, 'idle', 0, yaw=32, **hd())), ('side', shot(calm, 'idle', 0, yaw=90, **hd())), ('laugh', shot(calm, 'laugh', .15, yaw=15, **hd())), ('cracked', shot(torn_, 'idle', 0, crack, yaw=15, **hd())), ('man', shot(old, 'still', 0, last, yaw=15, **{**f, 'at': (0, 2.3, .4), 'dist': 1.5, 'pitch': 0})), ('close', shot(calm, 'idle', 0, yaw=5, **{**f, 'at': (0, 2.42, .6), 'dist': .8, 'pitch': 0})), ('back of man', shot(old, 'still', 0, last, yaw=60, **{**f, 'at': (0, 2.3, .4), 'dist': 1.5, 'pitch': 0})), ('hand', shot(calm, 'idle', 2, yaw=20, **{**f, 'at': (.35, 1.0, .5), 'dist': 1.8}))], 3)
