#!/usr/bin/env python3
"""Forbidden Forest: grows the whole module map and writes templates, markers and the map list.

  python modules/forest/gen/build_forest.py            build and check
  python modules/forest/gen/build_forest.py --shots D  also render review pictures into folder D (needs numba, Pillow, the game jar)
  python modules/forest/gen/build_forest.py --dry      no files written
"""
import argparse, json, math, random, time
from collections import deque
import numpy as np
from world import *
from layout import Layout, PATHS, PLACES, GX, GZ, owned
from trees import *
import places as P
S = 'hogwarts_saga:'
SIDES = 'north south east west'.split()

def terrain(w, L):
    rng = random.Random(7); w.h[:] = L.h; w.path = L.path; soil = value_noise(23, 3.2); grain = value_noise(21, 7); damp = value_noise(22, 24)
    dirt, air = w.idx('dirt'), w.idx('air'); grass = w.idx('grass_block', snowy='false'); podzol = w.idx('podzol', snowy='false'); coarse, moss, pale, rooted, mud = (w.idx(n) for n in ('coarse_dirt', 'moss_block', 'pale_moss_block', 'rooted_dirt', 'mud'))
    gravel, soul = w.idx('gravel'), w.idx('soul_soil')
    for i, k in np.argwhere(L.own):
        h = int(L.h[i, k]); c = w.a[i, :, k]; g, m, ring = grain[i, k], damp[i, k], L.ring[i, k]; r = rng.random()
        for y in range(GROUND, h): c[y - Y0] = dirt
        for y in range(h + 1, GROUND + 1): c[y - Y0] = air
        # one common and one second soil in each ring, in patches of several blocks whose borders run into each other
        v = m + .35 * g + (r - .5) * .16; common, second = ((grass, podzol), (podzol, moss), (coarse, pale))[ring]; t = second if v > (.3 if ring == 0 else .12) else common
        d = L.path[i, k]; e = d + soil[i, k] * .5 + (r - .5) * .3
        if d <= .2: t = soul if e < -.35 else coarse            # trodden dark in the middle, soft at the side
        elif e < 1.1: t = coarse if ring == 0 and e < .6 else moss if ring < 2 else pale
        if L.brook[i, k] < 4.5 and d > 0 and soil[i, k] > .1: t = gravel
        if t != grass or h != GROUND: c[h - Y0] = t
    # water of the brook and the pond
    wat = w.idx('water', level=0)
    for i, k in np.argwhere(L.water):
        h = int(L.h[i, k])
        for y in range(h + 1, 63): w.a[i, y - Y0, k] = wat
        w.a[i, h - Y0, k] = rng.choice([gravel, mud, coarse, w.idx('mossy_cobblestone')])
        if L.path[i, k] <= .6:                             # a bridge of split logs wherever a path crosses
            w.a[i, GROUND - Y0, k] = w.idx('stripped_dark_oak_wood', axis='z' if L.ring[i, k] == 1 else 'x'); w.h[i, k] = GROUND
    for i, k in np.argwhere((L.path <= .6) & (w.h < GROUND) & L.own & (np.hypot(GX + 354, GZ + 66) > 18)): w.a[i, GROUND - Y0, k] = w.idx('stripped_dark_oak_wood', axis='z'); w.h[i, k] = GROUND

def limits(w, L):
    w.limit[:] = np.where(L.path <= .8, 68, w.h); w.limit[~L.own] = 400
    for n, (x, z, r, sky) in PLACES.items():
        if sky: w.keep(x, z, r - 2 if n not in ('clearing',) else 12, 400)
    w.keep(-150, -120, 35, 400)
    w.limit = w.limit.astype(np.int16)

def forest(w, L):
    rng = random.Random(1692); mk = lambda *a, **k: Wood(w, *a, **k)
    edge = [mk('oak_wood', 'oak_leaves', 'dark_oak_leaves', .15), mk('dark_oak_wood', 'dark_oak_leaves', 'oak_leaves', .3), mk('oak_wood', 'oak_leaves', hang='vine', hangs=.03)]
    mid = [mk('dark_oak_wood', 'dark_oak_leaves', 'spruce_leaves', .12, hang='pale_hanging_moss', hangs=.012), mk('dark_oak_wood', 'dark_oak_leaves', hang=S + 'lantern_moss', hangs=.006), mk('spruce_wood', 'spruce_leaves', 'dark_oak_leaves', .3)]
    deep = [mk('pale_oak_wood', 'pale_oak_leaves', hang='pale_hanging_moss', hangs=.09), mk('dark_oak_wood', 'pale_oak_leaves', 'dark_oak_leaves', .15, hang='pale_hanging_moss', hangs=.07)]
    fir, bones, grey = mk('spruce_wood', 'spruce_leaves'), mk('dark_oak_wood', hang='pale_hanging_moss'), mk('pale_oak_wood', hang='pale_hanging_moss')
    taken = []; grid = {}
    def free(x, z, d):
        for i in range(int((x - d) // 16), int((x + d) // 16) + 1):
            for k in range(int((z - d) // 16), int((z + d) // 16) + 1):
                for a, b, e in grid.get((i, k), ()):
                    if (a - x) ** 2 + (b - z) ** 2 < min(d, max(e, d * .6)) ** 2: return False
        return True
    def add(x, z, d): grid.setdefault((x // 16, z // 16), []).append((x, z, d)); taken.append((x, z))
    lawn = np.hypot(GX + 150, GZ + 120) - np.where((GX < -158) & (GZ < -100), 54, 43)               # nothing tall behind the willow: seen from the castle it stands against the sky
    room = np.minimum(np.minimum(L.path, lawn), np.minimum(L.place, L.brook - 2)); inner = np.minimum.reduce([GX + 380, 200 - np.abs(GZ), np.where((GX > -170) & (GZ > 25) & (GZ < 95), -2, L.rim)])
    pts = [(int(x), int(z)) for x, z in zip(GX[L.own & (room > 1) & (inner > 2)], GZ[L.own & (room > 1) & (inner > 2)])]; rng.shuffle(pts); count = {}
    def scatter(kind, n, need, gap, where, make):
        k = 0
        for x, z in pts:
            if k >= n: break
            i, j = x - X0, z - Z0
            if room[i, j] < need or inner[i, j] < min(need + 1, 8) or not where(L.ring[i, j], i, j) or not free(x, z, gap): continue
            make(x, z, L.ring[i, j]); add(x, z, gap); k += 1
        count[kind] = k
    pale = lambda: rng.choice(deep)
    scatter('giant', 60, 6.5, 27, lambda r, i, j: r > 0, lambda x, z, r: tree(w, rng, pale() if r == 2 else rng.choice(mid[:2]), x, z, rng.randint(34, 41), rng.uniform(3, 4.1), 20, 5.2, 9, lean=.09, twist=.75, L=13, depth=2, nroots=9, rl=rng.uniform(8, 11), rup=rng.uniform(6, 9)))
    scatter('canopy', 420, 3.2, 10.5, lambda r, i, j: r == 1, lambda x, z, r: tree(w, rng, rng.choice(mid), x, z, rng.randint(23, 29), rng.uniform(1.9, 2.5), 17, 4.3, 5, lean=.13, twist=.8, L=8, depth=1, nroots=6, rl=4.5, rup=3.5))
    scatter('grey', 420, 3.2, 11.5, lambda r, i, j: r == 2, lambda x, z, r: tree(w, rng, pale(), x, z, rng.randint(21, 29), rng.uniform(1.9, 2.6), 15, 4.2, 5, lean=.2, twist=1.05, L=8, depth=1, nroots=6, rl=5, rup=4.5, gnarl=.65) if rng.random() < .8 else dead(w, rng, rng.choice([bones, grey]), x, z, rng.randint(12, 20), 1.8))
    scatter('edge', 130, 3, 11, lambda r, i, j: r == 0, lambda x, z, r: tree(w, rng, rng.choice(edge), x, z, rng.randint(16, 23), rng.uniform(1.6, 2.2), 9, 4, 6, lean=.12, twist=.6, L=7, depth=1, nroots=5, rl=3.5, rup=2.5))
    scatter('fir', 90, 2.5, 6.5, lambda r, i, j: r < 2, lambda x, z, r: conifer(w, rng, fir, x, z, rng.randint(13, 24), 1.1, rng.randint(4, 7), rng.uniform(3.4, 4.6)))
    scatter('small', 150, 2, 5.2, lambda r, i, j: True, lambda x, z, r: tree(w, rng, rng.choice(edge if r == 0 else mid if r == 1 else deep), x, z, rng.randint(7, 11), 1, 4, 2.5, 4, twist=.8, L=4, nroots=3, rl=2, rup=1.2) if rng.random() < .6 else dead(w, rng, bones if r < 2 else grey, x, z, rng.randint(6, 10), 1, 4, 4))
    # root arches: a hollow way runs under them
    arches = []
    for name, ts in (('main', (.3, .62)), ('hollow', (.45, .72)), ('centaur', (.45,)), ('north', (.25, .55, .8)), ('car', (.35,)), ('pool', (.5,)), ('oak', (.6,)), ('ring', (.5,)), ('glade', (.5,)), ('hermit', (.55,)), ('nest', (.4,)), ('willow', (.3,))):
        l = L.lines[name]
        for t in ts:
            k = int(t * len(l)); (x0, z0), (x1, z1) = l[k], l[min(len(l) - 1, k + 3)]; n = math.hypot(x1 - x0, z1 - z0) or 1; nx, nz = -(z1 - z0) / n, (x1 - x0) / n
            if L.ring[int(x0) - X0, int(z0) - Z0] == 2: b = grey
            else: b = bones
            R = rng.uniform(5, 6.5); up = rng.uniform(6.8, 8.2); prev = None; sk = rng.uniform(-3, 3)
            for s in range(17):
                a = s / 16 * math.pi; u = R * math.cos(a); x, z = x0 + .5 + nx * u + sk * (x1 - x0) / n * math.sin(a) * .5, z0 + .5 + nz * u + sk * (z1 - z0) / n * math.sin(a) * .5
                y = 62.5 + up * math.sin(a); r = 1.9 - .7 * math.sin(a); stroke(w, b, prev or (x, y, z), (x, y, z), r, r); prev = (x, y, z)
            for _ in range(26):
                x, z = int(x0 + rng.uniform(-6, 6)), int(z0 + rng.uniform(-6, 6))
                for y in range(72, 65, -1):
                    if w.full(x, y, z) and w.empty(x, y - 1, z): hang(w, rng, 'pale_hanging_moss' if rng.random() < .7 else S + 'lantern_moss', x, y - 1, z, rng.randint(1, 2)); break
            arches.append((x0, z0))
    return count, arches

def flora(w, L):
    """Undergrowth. Beside the paths and in the places mostly solid plants of our own, further off the common ones."""
    rng = random.Random(99); patch = value_noise(31, 9); leaf = value_noise(33, 11); by = {n: w.idx(n) for n in ('fern', 'short_grass', 'bush', 'dead_bush', 'pale_moss_carpet', 'moss_carpet', 'cobweb', 'brown_mushroom', 'firefly_bush', 'short_dry_grass', S + 'gloom_fern', S + 'bracken')}
    sweet = w.idx('sweet_berry_bush', age=2); half = lambda n: (w.idx(n, half='lower'), w.idx(n, half='upper')); lf, tg = half('large_fern'), half('tall_grass'); count = {}
    free = lambda x, y, z: w.empty(x, y, z) and w.full(x, y - 1, z) and 'wood' not in w.name(x, y - 1, z)
    lawn = np.hypot(GX + 150, GZ + 120)
    # gloom ferns: small loose groups at the foot of trees and near water, never on the willow's lawn
    foot = [(int(i), int(k)) for i, k in np.argwhere(L.own & (L.ring > 0) & (L.path > 1.6) & (L.place > 1) & (lawn > 44) & ~L.water) if free(i + X0, w.h[i, k] + 1, k + Z0) and (L.brook[i, k] < 5 or any('wood' in w.name(i + X0 + a, w.h[i, k] + 1, k + Z0 + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))]
    rng.shuffle(foot); spots = []
    for i, k in foot:
        if len(spots) >= 300: break
        if any(abs(a - i) + abs(b - k) < 9 for a, b in spots): continue
        spots.append((i, k))
        for _ in range(rng.choice((2, 3, 3, 4, 5))):
            x, z = i + X0 + round(rng.gauss(0, 1.3)), k + Z0 + round(rng.gauss(0, 1.3)); y = w.ground(x, z) + 1
            if L.own[x - X0, z - Z0] and L.path[x - X0, z - Z0] > 1.2 and free(x, y, z): w.put(x, y, z, by[S + 'gloom_fern'])
    for i, k in np.argwhere(L.own & (L.path > .25) & (L.place > -1) & ~L.water):
        x, z = int(i + X0), int(k + Z0); y = w.ground(x, z) + 1
        if not free(x, y, z): continue
        r, p, ring, d = rng.random(), patch[i, k], L.ring[i, k], L.path[i, k]
        if d < 3.2:                                         # the soft rim of a path
            if d < 1.6 and r < .3: w.set(x, y, z, 'leaf_litter', facing=rng.choice(SIDES), segment_amount=rng.randint(2, 4)) if r < .19 else w.put(x, y, z, by['moss_carpet' if ring < 2 else 'pale_moss_carpet'])
            elif r > .955: P.prop(w, x, y, z, 'root_tangle', rng.randrange(6), rng.choice(SIDES))
            elif r > .92 and d > 1.4: w.put(x, y, z, by[S + 'bracken'])
            elif r > .9: w.put(x, y, z, by['fern'])
            continue
        if any(w.ground(x + a, z + b) > y - 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and r < .16: P.prop(w, x, y, z, 'root_tangle', rng.randrange(6), rng.choice(SIDES)) if r < .05 else w.put(x, y, z, by['moss_carpet' if ring < 2 else 'pale_moss_carpet']); continue      # steps in the ground
        if leaf[i, k] > .2 and rng.random() < .3: w.set(x, y, z, 'leaf_litter', facing=rng.choice(SIDES), segment_amount=rng.randint(1, 4)); continue
        if L.brook[i, k] < 5 and r < .1: w.put(x, y, z, by['firefly_bush']); continue
        if lawn[i, k] < 41 and ring == 0:
            if r < .1: w.put(x, y, z, by['short_grass'])
            continue
        if r > (.26 if p > .1 else .1): continue
        q = rng.random(); up = w.empty(x, y + 1, z)
        if ring == 0: t = 'short_grass' if q < .38 else 'fern' if q < .52 else S + 'bracken' if q < .72 else 'bush' if q < .8 else lf if q < .86 else tg if q < .93 else sweet
        elif ring == 1: t = S + 'bracken' if q < .24 else 'fern' if q < .42 else lf if q < .56 else 'moss_carpet' if q < .8 else 'brown_mushroom' if q < .84 else 'bush' if q < .95 else sweet
        else: t = 'pale_moss_carpet' if q < .45 else 'dead_bush' if q < .55 else S + 'bracken' if q < .68 else 'fern' if q < .76 else 'short_dry_grass' if q < .88 else 'cobweb'
        if isinstance(t, tuple):
            if up: w.put(x, y, z, t[0]); w.put(x, y + 1, z, t[1])
        elif isinstance(t, int): w.put(x, y, z, t)
        else: w.put(x, y, z, by[t])
    # shelf fungus on the trunks beside the paths
    n = 0; near = [(int(i), int(k)) for i, k in np.argwhere(L.own & (L.path > .8) & (L.path < 9))]; rng.shuffle(near)
    for i, k in near:
        if n >= 230: break
        x, z = i + X0, k + Z0; y = w.ground(x, z) + rng.randint(2, 5)
        if not w.empty(x, y, z): continue
        for f, (a, b) in (('north', (0, 1)), ('south', (0, -1)), ('west', (1, 0)), ('east', (-1, 0))):
            if 'wood' in w.name(x + a, y, z + b) and 'wood' in w.name(x + a, y + 1, z + b): P.prop(w, x, y, z, 'shelf_fungus', rng.randrange(6), f); n += 1; break
    # the forest creeps into the lawn: saplings and stumps before the first trees
    st = Wood(w, 'oak_wood'); lim = w.limit.copy(); w.limit[:] = 63; edge = [(int(i), int(k)) for i, k in np.argwhere(L.own & (GX > -170) & (GX < -152) & (L.path > 2) & (L.place > 0) & (lawn > 30))]; rng.shuffle(edge)
    for m, (i, k) in enumerate(edge[:46]):
        x, z = i + X0, k + Z0; y = w.ground(x, z) + 1
        if not free(x, y, z): continue
        if m % 5 == 0: stroke(w, st, (x + .5, y - .5, z + .5), (x + .5, y + rng.random(), z + .5), 1.5, 1.2)
        elif m % 5 < 3: w.put(x, y, z, by[S + 'bracken'])
        else:
            for h in range(rng.randint(1, 2)): w.set(x, y + h, z, 'oak_fence', north='false', south='false', east='false', west='false', waterlogged='false')
            for a, b, c in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
                if rng.random() < .8: w.plant(x + a, y + h + 1 + b, z + c, w.idx('oak_leaves', distance=7, persistent='true', waterlogged='false'))
    w.limit[:] = lim; names = [n for n, _ in w.pal]; tot = np.bincount(w.a.ravel(), minlength=len(names))
    for n_, c in zip(names, tot): count[n_] = count.get(n_, 0) + int(c)
    print('undergrowth', {n[14:]: c for n, c in count.items() if n.startswith(S)})
    # webs grow towards the hollow
    for _ in range(5200):
        x, z = rng.randint(-376, -300), rng.randint(-120, -10); dd = math.hypot(x + 342, z + 62)
        if rng.random() < dd / 62 or L.path[x - X0, z - Z0] < 1.2 or L.place[x - X0, z - Z0] < 0: continue
        y = rng.randint(64, 84)
        if w.empty(x, y, z) and (w.full(x + 1, y, z) or w.full(x - 1, y, z) or w.full(x, y, z + 1) or w.full(x, y, z - 1) or w.full(x, y + 1, z)):
            for a, b, c in ((0, 0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)):
                if w.empty(x + a, y + b, z + c) and rng.random() < .7: w.plant(x + a, y + b, z + c, by['cobweb'])

def lights(w, L):
    """The pale mushrooms: every 7 blocks beside each safe path, changing sides; unlit ways get one here and there."""
    rng = random.Random(5); lamps = []
    for name, l in L.lines.items():
        lit = PATHS[name][2]; gap = 14 if lit else 46; side = 1; k = gap // 2
        while k < len(l) - 3:
            (x0, z0), (x1, z1) = l[k], l[k + 2]; n = math.hypot(x1 - x0, z1 - z0) or 1; done = False
            for off in (2.4, 1.9, 3.0, 1.4, 3.6):
                for s in (side, -side):
                    x, z = math.floor(x0 - (z1 - z0) / n * off * s), math.floor(z0 + (x1 - x0) / n * off * s); i, j = x - X0, z - Z0
                    if not (0 <= i < NX and 0 <= j < NZ) or not L.own[i, j] or math.hypot(x + 260, z) < 11.5 or L.path[i, j] <= -.7 or abs(w.ground(x, z) - 63) > 1: continue
                    if any(abs(a - x) + abs(b - z) < (6 if lit else 20) for a, _, b in lamps): done = True; break
                    y = w.ground(x, z) + 1
                    if not w.empty(x, y, z) and not w.full(x, y, z): w.put(x, y, z, 0 if y > 63 else 1)
                    if P.shroom(w, x, z): lamps.append((x, y, z)); done = True; break
                if done: break
            side = -side; k += gap
    for _ in range(3):                                     # whatever is still dim on a safe way gets a mushroom of its own
        block, dim = w.light()[0], 0
        for name, l in L.lines.items():
            if not PATHS[name][2]: continue
            for px, pz in l[::2]:
                x, z = math.floor(px), math.floor(pz)
                if not owned(x, z) or block[x - X0, w.ground(x, z) + 1 - Y0, z - Z0] >= 6 or any(abs(a - x) + abs(b - z) < 5 for a, _, b in lamps): continue
                for a, b in sorted(((a, b) for a in range(-4, 5) for b in range(-4, 5)), key=lambda q: q[0] ** 2 + q[1] ** 2):
                    X, Z = x + a, z + b
                    if L.own[X - X0, Z - Z0] and .4 < L.path[X - X0, Z - Z0] < 3 and abs(w.ground(X, Z) - 63) <= 1 and P.shroom(w, X, Z): lamps.append((X, w.ground(X, Z) + 1, Z)); dim += 1; break
        if not dim: break
    return lamps

def backlight(w, L):
    """Faint cold light some way behind the first trunks on both sides of every path, so that they stand out as black shapes."""
    rng = random.Random(8); done = []
    for name, l in L.lines.items():
        for k in range(10, len(l) - 4, 14):
            (x0, z0), (x1, z1) = l[k], l[k + 2]; n = math.hypot(x1 - x0, z1 - z0) or 1
            for s in (-1, 1):
                off = rng.uniform(8, 14) * s; x, z = math.floor(x0 - (z1 - z0) / n * off), math.floor(z0 + (x1 - x0) / n * off); i, j = x - X0, z - Z0
                if not (0 <= i < NX and 0 <= j < NZ) or not L.own[i, j] or L.path[i, j] < 5 or L.place[i, j] < 3 or any(abs(a - x) + abs(b - z) < 12 for a, b in done): continue
                y = w.ground(x, z) + 3
                if w.empty(x, y, z): w.set(x, y, z, 'light', level=9, waterlogged='false'); done.append((x, z))
    print('lights behind the trunks', len(done))

def hush(w, L):
    """A very faint light between the trunks of the two inner rings, so that the night stays readable with shaders, which ignore the biome's own light."""
    rng = random.Random(9); n = 0
    for x in range(X0 + 4, X0 + NX - 4, 8):
        for z in range(Z0 + 4, Z0 + NZ - 4, 8):
            a, b = x + rng.randint(-2, 2), z + rng.randint(-2, 2); i, k = a - X0, b - Z0
            if not (0 <= i < NX and 0 <= k < NZ) or not L.own[i, k] or L.ring[i, k] < 1: continue
            y = w.ground(a, b) + 3
            if w.empty(a, y, b): w.set(a, y, b, 'light', level=12 if L.ring[i, k] > 1 else 10, waterlogged='false'); n += 1
    print('faint lights between the trunks', n)

def silver(w, L):
    """A drift of moon blooms at the end of the long view west along the brook: one pale light between black trunks."""
    rng = random.Random(77); n = 0
    for _ in range(90):
        x, z = round(-324 + rng.gauss(0, 3.2)), round(21 + rng.gauss(0, 1.8)); y = w.ground(x, z) + 1
        if w.empty(x, y, z) and w.full(x, y - 1, z) and not L.water[x - X0, z - Z0]: w.put(x, y, z, w.idx(S + 'moon_bloom')); n += 1
    print('silver drift', n)

def reach(w, start, solid):
    """Feet cells a walking player gets to: step up 1, fall up to 3, two high; water may be waded through."""
    def stand(x, y, z): return World.inside(x, y + 1, z) and solid[x - X0, y - 1 - Y0, z - Z0] and not solid[x - X0, y - Y0, z - Z0] and not solid[x - X0, y + 1 - Y0, z - Z0]
    seen = {start: None}; q = deque([start])
    while q:
        x, y, z = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Z = x + a, z + b
            if not (X0 < X < X0 + NX - 1 and Z0 < Z < Z0 + NZ - 1): continue
            for Y in (y, y + 1, y - 1, y - 2, y - 3):
                if stand(X, Y, Z):
                    if Y == y + 1 and solid[x - X0, y + 2 - Y0, z - Z0]: continue
                    if Y < y and any(solid[X - X0, t - Y0, Z - Z0] for t in range(Y, y + 2)): continue
                    if (X, Y, Z) not in seen: seen[X, Y, Z] = (x, y, z); q.append((X, Y, Z))
                    break
    return seen

def clear_paths(w, L):
    """Whatever grew or was built into a path goes, up to three high."""
    n = 0
    for l in L.lines.values():
        for px, pz in l:
            for a in (0, 1):
                for b in (0, 1):
                    x, z = math.floor(px - .5 + a), math.floor(pz - .5 + b)
                    if not L.own[x - X0, z - Z0]: continue
                    g = w.ground(x, z)
                    for y in range(g + 1, g + 4):
                        if w.full(x, y, z): w.put(x, y, z, 1 if y <= 63 else 0); n += 1
                    y = g + 4                                       # a lone pillar whose foot went goes as a whole; a shaft of moonlight is none
                    while y < g + 16 and not w.empty(x, y, z) and not w.name(x, y, z).endswith('moonbeam') and not any(w.full(x + i, y, z + k) for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))): w.put(x, y, z, 0); n += 1; y += 1
    print('cleared', n, 'cells on paths')

def markers(w, L, seen):
    def along(names, n, cut=(0, 1), y=None):
        l = [p for nm in names for p in L.lines[nm]]; l = l[int(cut[0] * len(l)):max(1, int(cut[1] * len(l)))]
        out = []
        for k in range(n): x, z = l[round(k * (len(l) - 1) / (n - 1))]; x, z = math.floor(x), math.floor(z); out.append((x, w.ground(x, z) + 1 if y is None else y, z))
        return out
    w.mark('story.forest_tracks', *along(['main'], 8, (.08, 1))); w.mark('story.clearing_landing', (-260, 64, 0)); w.mark('story.crane_kneel', (-258, 64, 2))
    w.mark('story.doe_path', *along(['doe'], 12)); w.mark('story.stone_walk', *along(['walk'], 13, (.36, .86))); w.mark('exam.tracks', *along(['edge'], 10, (.04, .62)))
    spots = []
    for x, z in ((-176, 28), (-172, 4), (-186, -16), (-170, -40), (-184, -60), (-181, 22), (-177, -82), (-188, 8)):
        q = min(((a, b) for a in range(x - 6, x + 7) for b in range(z - 6, z + 7) if (a, w.ground(a, b) + 1, b) in seen and 1.5 < L.path[a - X0, b - Z0] < 9), key=lambda q: abs(q[0] - x) + abs(q[1] - z)); spots.append((q[0], w.ground(*q) + 1, q[1]))
    for x, y, z in spots: w.set(x, y, z, 'air'); w.set(x, y - 1, z, 'moss_block')
    w.mark('exam.forest_gathering', *spots)
    gates = [(-172, 100, 20), (-196, 112, -8), (-226, 116, -30), (-262, 118, -48), (-300, 116, -40), (-330, 114, -10), (-326, 116, 28), (-292, 112, 52), (-252, 112, 44), (-212, 106, 40)]
    w.mark('exam.sky_gates', *gates); return gates

def check(w, L, lamps, closed):
    """Everything a player relies on; raises on a real fault."""
    bad = []; o, solid, _ = w.masks(); block, sky = w.light(); m = w.markers
    for q in w.markers['forest.willow_gate']: solid[q[0] - X0, q[1] - Y0, q[2] - Z0] = False
    un = np.array(['unseen' in n for n, _ in w.pal])[w.a]; solid[un] = False; solid[:, :-1] |= un[:, 1:]      # thin planks just above the water
    lay = lambda q: (q[0] - X0, q[1] - Y0, q[2] - Z0)
    seen = reach(w, (-172, 64, 40), solid); print('walkable cells from the entrance:', len(seen))
    skip = {'exam.sky_gates', 'forest.willow_gate', 'story.willow_trunk', 'story.willow_knot', 'story.still_pool', 'forest.star_stones', 'forest.star_clues', 'forest.hermit_lectern', 'secret.hollow_oak', 'forest.oak_gap', 'forest.pool_bridge', 'secret.still_pool'}
    for n, v in m.items():
        pts = v if isinstance(v[0], list) else [v]
        if n in skip or n.startswith('lamp.'): continue
        for q in pts:
            if tuple(q) not in seen: bad.append(f'{n} {q}: not reachable (feet {w.name(*q)}, below {w.name(q[0], q[1] - 1, q[2])})')
    bridge = [tuple(q) for q in m['forest.pool_bridge']]
    if bridge[-1] not in seen: bad.append(f'the unseen bridge does not start on the shore {bridge[-1]}')
    if tuple(m['secret.still_pool']) not in reach(w, bridge[-1], solid): bad.append('the unseen bridge does not reach the islet')
    for n, q in (('FOREST', (-260, 64, 0)), ('WILLOW', (-135, 64, -100))):
        if q not in seen: bad.append(f'anchor {n} not reachable')
        if any(solid[lay((q[0], q[1] + k, q[2]))] for k in range(4)): bad.append(f'anchor {n}: no 3 air above')
        l = int(block[lay(q)]); print(f'anchor {n}: block light {l}')
        if l < 8: bad.append(f'anchor {n}: light {l}')
    a = w.a[-264 - X0:-255 - X0, 64 - Y0:111 - Y0, -4 - Z0:5 - Z0]
    soft = np.array([False] + [solid_name(n) for n, _ in w.pal[1:]])
    if soft[a].any(): bad.append('landing 9x9 is not clear')
    for name, l in L.lines.items():
        v = [int(block[lay((math.floor(x), w.ground(x, z) + 1, math.floor(z)))]) for x, z in l if owned(math.floor(x), math.floor(z))]; cells = [(math.floor(x), w.ground(x, z) + 1, math.floor(z)) for x, z in l if owned(math.floor(x), math.floor(z))]
        miss = [c for c in cells if c not in seen]
        print(f'path {name:9} light min {min(v):2} mean {np.mean(v):4.1f} dark share {np.mean(np.array(v) < 4):.2f}, blocked {len(miss)}' + (f' first {miss[:2]}' if miss else ''))
        if PATHS[name][2] and (min(v) < 5 or miss): bad.append(f'path {name}: min light {min(v)}, {len(miss)} blocked')
        elif miss: bad.append(f'path {name}: {len(miss)} blocked at {miss[:3]}')
    mid = (L.ring == 1) & L.own & (L.place > 0); lv = np.array(['leaves' in n or 'wood' in n for n, _ in w.pal]); roof = lv[w.a[:, 74 - Y0:]].any(1); print(f'canopy closed over {roof[mid].mean():.0%} of the middle ring, {roof[(L.ring == 2) & L.own & (L.place > 0)].mean():.0%} deep, {roof[(L.ring == 0) & L.own & (L.place > 0)].mean():.0%} edge')
    off = (L.path > 6) & (L.place > 4) & L.own; g = np.array([block[i, w.h[i, k] + 1 - Y0, k] for i, k in np.argwhere(off)]); print(f'off the paths {np.mean(g < 4):.0%} of the ground is darker than 4')
    return bad, seen
def solid_name(n):
    from world import solid
    return n != 'minecraft:air' and solid(n)

def main():
    a = argparse.ArgumentParser(); a.add_argument('--shots'); a.add_argument('--dry', action='store_true'); a.add_argument('--only', nargs='*'); a.add_argument('--keep'); a = a.parse_args(); t0 = time.time()
    w, L = World(), Layout(); terrain(w, L); limits(w, L)
    rng = lambda n: random.Random(n)
    P.pool(w, rng(1)); count, arches = forest(w, L); print('trees', count, 'arches', len(arches))
    w.limit[L.own] = np.minimum(w.limit[L.own], np.where(L.path[L.own] <= .8, 68, 400)); base = w.limit.copy()
    for n, (x, z, r, sky) in PLACES.items():               # the places may build inside their own ground
        i, k = np.ogrid[:NX, :NZ]; m = ((i + X0 - x) ** 2 + (k + Z0 - z) ** 2 < (r + 9) ** 2) & L.own; w.limit[m] = np.where(L.path[m] <= .8, 68, w.h[m])
    for i, f in enumerate((P.clearing, P.centaur, P.glade, P.thestral, P.car, P.bow, P.hollow, P.aragog, P.nest, P.oak, P.ring, P.abbey, P.tower, P.gate, P.willow)): f(w, rng(100 + i))
    P.hermit(w, rng(200), L.lines['hermit']); P.gateway(w, rng(201), L.lines['main']); print('hollowed out', w.hollow()); flora(w, L); silver(w, L); clear_paths(w, L); lamps = lights(w, L); backlight(w, L); hush(w, L); gates = markers(w, L, reach(w, (-172, 64, 40), w.masks()[1]))
    if lamps: w.mark('lamp.forest', *lamps)
    print(f'grown in {time.time() - t0:.0f} s, {(w.a > 0).sum()} cells, {len(w.pal)} states, {len(lamps)} path lights')
    bad, seen = check(w, L, lamps, None)
    if not a.dry:
        lst, total, cells = w.save('forest', owned)
        boxes = []
        for x in range(-384, -112, 32):
            for z in range(-208, 208, 32):
                if not owned(np.arange(x, x + 32)[:, None], np.arange(z, z + 32)[None]).any(): continue
                b = 'forest_edge' if x >= -192 else 'forest_middle' if x >= -288 else 'forest_deep'; boxes.append({'biome': S + b, 'from': [x, 48, z], 'to': [x + 31, 143, z + 31]})
        o = {'templates': lst, 'markers': dict(sorted(w.markers.items())), 'biomes': boxes}; f = MODULE / 'data/hogwarts_saga/saga_map/forest.json'; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('{\n' + ',\n'.join(f' "{k}": ' + ('[\n  ' + ',\n  '.join(json.dumps(e) for e in v) + '\n ]' if isinstance(v, list) else '{\n  ' + ',\n  '.join(f'"{q}": {json.dumps(e)}' for q, e in v.items()) + '\n }') for k, v in o.items()) + '\n}\n', 'utf-8', newline='\n')
        print(f'{len(lst)} templates, {cells} blocks, {total / 1e6:.2f} MB')
    if a.keep:
        import pickle
        with open(a.keep, 'wb') as f: pickle.dump(w, f)
    if a.shots: import shots; shots.take(w, a.shots, a.only)
    for b in bad: print('FAULT', b)
    raise SystemExit(1 if bad else 0)
if __name__ == '__main__': main()
