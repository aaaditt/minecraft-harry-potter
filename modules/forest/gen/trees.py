"""Twisted trees. Everything grows from a random generator, so the same seed gives the same forest."""
import math
from functools import lru_cache
from world import World, GROUND

@lru_cache(None)
def ball(r10):
    r = r10 / 10; n = int(r + 1)
    return [(x, y, z) for x in range(-n, n + 1) for y in range(-n, n + 1) for z in range(-n, n + 1) if x * x + y * y + z * z <= r * r + .25]

class Wood:
    """Palette of one tree: bark, leaves (one or two kinds with a share) and what hangs below."""
    def __init__(self, w, bark, leaves=None, second=None, share=.2, hang=None, hangs=.08, tip=None):
        ax = lambda b: {a: w.idx(b, axis=a) for a in 'xyz'}
        lf = lambda b: w.idx(b, distance=7, persistent='true', waterlogged='false') if b else 0
        self.bark, self.leaf, self.second, self.share, self.hang, self.hangs, self.tip = ax(bark), lf(leaves), lf(second), share, hang, hangs, tip

def stroke(w, wood, p, q, r0, r1):
    """Tapered line of bark from p to q."""
    d = [b - a for a, b in zip(p, q)]; L = max(1e-6, math.sqrt(sum(c * c for c in d))); n = max(1, int(L * 2))
    ax = 'xyz'[max(range(3), key=lambda i: abs(d[i]))]; i = wood.bark[ax]
    for s in range(n + 1):
        t = s / n; r = r0 + (r1 - r0) * t; c = [a + b * t for a, b in zip(p, d)]
        for o in ball(int(max(0, r - .5) * 10)): w.wood(math.floor(c[0] + o[0]), math.floor(c[1] + o[1]), math.floor(c[2] + o[2]), i)

def clump(w, rng, wood, c, rx, ry):
    """Flat ragged cushion of leaves. World.hollow() later removes what nobody sees."""
    if not wood.leaf: return
    if rx > 2.9:                                          # many small cushions, not one big one: ragged below, bare twigs between them
        n = 4 if rx < 4.6 else 5; a0 = rng.uniform(0, 6.28)
        for k in range(n):
            a = a0 + 6.283 * k / n + rng.uniform(-.3, .3); d = rx * rng.uniform(.42, .72); q = (c[0] + math.cos(a) * d, c[1] + rng.uniform(-ry * .8, ry * .55), c[2] + math.sin(a) * d)
            stroke(w, wood, (c[0], c[1] - .8, c[2]), (c[0] + math.cos(a) * d * 1.75, q[1] + rng.uniform(-.9, .4), c[2] + math.sin(a) * d * 1.75), .5, .5); clump(w, rng, wood, q, rng.uniform(2.1, 2.8) if rx < 4.6 else rng.uniform(2.5, 2.9), ry * rng.uniform(.62, .85))
        return clump(w, rng, wood, (c[0], c[1] + ry * .4, c[2]), 2.7, ry * .75)
    cx, cy, cz = c; ph = rng.uniform(0, 6.28); n = int(rx + 2); cells = set()
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            a = math.atan2(z, x); R = rx * (1 + .18 * math.sin(3 * a + ph) + .1 * math.sin(7 * a + 2 * ph)); d = math.hypot(x, z) / R
            if d >= 1: continue
            top = ry * math.sqrt(1 - d * d); low = -ry * .55 * (1 - d)
            for y in range(math.floor(low), math.floor(top) + 1):
                if d > .84 and rng.random() < .22: continue
                cells.add((x, y, z))
    for x, y, z in sorted(cells):                         # single drops of one to three leaves
        if (x, y - 1, z) not in cells and rng.random() < .1: cells.update((x, y - k, z) for k in range(1, rng.choice((2, 2, 3, 4))))
    X, Y, Z = math.floor(cx), math.floor(cy), math.floor(cz); leaf = wood.second if wood.second and rng.random() < wood.share * 1.3 else wood.leaf
    for x, y, z in sorted(cells):
        w.plant(X + x, Y + y, Z + z, leaf)
    if wood.hang:
        for x, y, z in sorted(cells):
            if (x, y - 1, z) not in cells and rng.random() < wood.hangs: hang(w, rng, wood.hang, X + x, Y + y - 1, Z + z, rng.randint(1, 4))

def hang(w, rng, kind, x, y, z, n):
    if w.get(x, y + 1, z) == 0: return
    if kind in ('pale_hanging_moss', 'hogwarts_saga:lantern_moss'):
        for k in range(n):
            if not w.empty(x, y - k, z): n = k; break
        for k in range(n):
            if not w.plant(x, y - k, z, w.idx(kind, tip='true' if k == n - 1 else 'false')): break
    elif kind == 'vine':                # curtain that needs nothing behind it is not possible, so use roots under leaves
        w.plant(x, y, z, w.idx('hanging_roots', waterlogged='false'))

def branch(w, rng, wood, p, yaw, pitch, L, r, depth, clump_r, gnarl=.5, droop=0.):
    """A limb that wanders, forks and ends in leaves."""
    segs = max(2, int(L / 2.2)); step = L / segs; q = p
    for s in range(segs):
        yaw += rng.uniform(-gnarl, gnarl); pitch += rng.uniform(-gnarl, gnarl) * .6 - droop + (.06 if pitch < .1 else -.02)
        n = (q[0] + math.cos(yaw) * math.cos(pitch) * step, q[1] + math.sin(pitch) * step, q[2] + math.sin(yaw) * math.cos(pitch) * step)
        a, b = r * (1 - .75 * s / segs), r * (1 - .75 * (s + 1) / segs); stroke(w, wood, q, n, max(.5, a), max(.5, b)); q = n
        if depth and s >= segs // 2 and rng.random() < .75:
            branch(w, rng, wood, q, yaw + rng.choice((-1, 1)) * rng.uniform(.5, 1.2), pitch + rng.uniform(-.2, .4), L * rng.uniform(.4, .6), max(.5, r * .5), depth - 1, clump_r * .85, gnarl, droop)
    if clump_r > 0: clump(w, rng, wood, (q[0], q[1] + .5, q[2]), clump_r * rng.uniform(.8, 1.15), clump_r * rng.uniform(.38, .55))
    return q

def roots(w, rng, wood, x, y, z, n, L, r, up, avoid=None):
    """Buttress roots: leave the trunk high, arch out and dive into the ground."""
    a0 = rng.uniform(0, 6.28)
    for i in range(n):
        a = a0 + 6.283 * i / n + rng.uniform(-.25, .25); l = L * rng.uniform(.75, 1.25); q = (x, y + up * rng.uniform(.7, 1.1), z); a1 = a
        if avoid and avoid(a): continue
        for s in range(1, 6):
            t = s / 5; a1 += rng.uniform(-.18, .18); px, pz = q[0] + math.cos(a1) * l / 5, q[2] + math.sin(a1) * l / 5
            gy = w.ground(px, pz) + .4; py = gy + (up * (1 - t) ** 1.8); stroke(w, wood, q, (px, py if s < 5 else gy - .6, pz), max(.5, r * (1.05 - .8 * (s - 1) / 5)), max(.5, r * (1.05 - .8 * t))); q = (px, py, pz)

def tree(w, rng, wood, x, z, H, r, bare, crown, limbs, lean=.12, twist=.35, L=7, depth=1, nroots=5, rl=4, rup=3, gnarl=.45, droop=0.):
    """H height, r trunk radius, bare: height without limbs, crown: size of a leaf cushion, L: limb length."""
    y0 = w.ground(x, z); la, ph = rng.uniform(0, 6.28), rng.uniform(0, 6.28); p = (x + .5, y0 - 1, z + .5); spine = [p]; segs = max(4, int(H / 2.5))
    for s in range(1, segs + 1):
        t = s / segs; tw = twist * r * 1.6 * min(1, t * 2.5)
        spine.append((x + .5 + math.cos(la) * lean * H * t * t + math.cos(ph + t * 7) * tw, y0 + H * t, z + .5 + math.sin(la) * lean * H * t * t + math.sin(ph + t * 7) * tw))
    for s, (a, b) in enumerate(zip(spine, spine[1:])):
        f = lambda t: r * (1 - .62 * t); stroke(w, wood, a, b, f(s / segs), f((s + 1) / segs))
    if nroots: roots(w, rng, wood, x + .5, y0, z + .5, nroots, rl, max(.6, r * .62), rup)
    a = rng.uniform(0, 6.28)
    for i in range(limbs):
        t = bare / H + (1 - bare / H) * (i + .5) / limbs; k = min(segs - 1, int(t * segs)); a += 2.4 + rng.uniform(-.3, .3)
        branch(w, rng, wood, spine[k], a, rng.uniform(.1, .5) + .35 * t, L * (1.15 - .5 * t) * rng.uniform(.85, 1.15), max(.5, r * .5), depth, 0 if limbs > 4 and i == 1 else crown, gnarl, droop)
    if crown: clump(w, rng, wood, spine[-1], crown * 1.1, crown * .6)
    return spine

def conifer(w, rng, wood, x, z, H, r, bare, R):
    y0 = w.ground(x, z); lx, lz = rng.uniform(-.06, .06), rng.uniform(-.06, .06)
    stroke(w, wood, (x + .5, y0 - 1, z + .5), (x + .5 + lx * H, y0 + H, z + .5 + lz * H), r, .5); y = bare; k = 0
    while y < H + 1:
        t = (y - bare) / max(1, H - bare); rad = R * (1 - t) ** .8 * (1. if k % 2 == 0 else .62) + .4; cx, cz = x + .5 + lx * y, z + .5 + lz * y; n = int(rad + 1)
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                d = math.hypot(a, b)
                if d <= rad and not (d > rad - .8 and rng.random() < .3): w.plant(math.floor(cx + a), math.floor(y0 + y - (1 if d > rad * .65 and k % 2 == 0 else 0)), math.floor(cz + b), wood.leaf)
        y += 1; k += 1
    if nr := (4 if r > 1 else 0): roots(w, rng, wood, x + .5, y0, z + .5, nr, 2.6, .8, 2)

def dead(w, rng, wood, x, z, H, r, limbs=6, L=6):
    """Bare and clawing."""
    s = tree(w, rng, wood, x, z, H, r, H * .35, 0, limbs, lean=.2, twist=.8, L=L, depth=1, nroots=5, rl=3.5, rup=2.5, gnarl=.75)
    if wood.hang:
        for _ in range(limbs * 4):
            a, b, c = x + rng.randint(-8, 8), y0 if (y0 := w.ground(x, z) + rng.randint(6, int(H))) else 0, z + rng.randint(-8, 8)
            if w.full(a, b + 1, c) and w.empty(a, b, c): hang(w, rng, wood.hang, a, b, c, rng.randint(1, 4))
    return s
