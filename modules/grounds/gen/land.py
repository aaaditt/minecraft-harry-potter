"""Land: height map, lake, paths, hills, plants. Distances are in blocks, the flat world has its grass at y 63."""
import math
import numpy as np
from kit import *

CASTLE = (-120, -120, 120, 120)
FOREST = (-380, -200, -150, 200)            # another module; we only touch the Hagrid rectangle inside it
HAGRID = (-170, 35, -125, 85)
WILLOW = (-150, -140, -123, -88)            # the forest module lays out the clearing of the willow, also east of its border
WATER = 62                                  # top water block

# name, width, surface, points
PATHS = [
    ('main', 5, 'road', [(0, 206), (0, 214), (-1, 226), (2, 245), (12, 262), (16, 280), (16, 297)]),
    ('under', 3, 'dirt', [(0, 122), (1, 132), (10, 146), (14, 164), (13, 184), (9, 200), (1, 211)]),   # the old way below the viaduct
    ('shore', 4, 'gravel', [(0, 126), (30, 125), (62, 124), (100, 126), (126, 128), (150, 136), (170, 140)]),
    ('tomb', 3, 'gravel', [(108, 126), (110, 136), (110, 145)]),
    ('hagrid', 4, 'dirt', [(0, 129), (-40, 130), (-90, 128), (-118, 125), (-123, 114), (-123, 80), (-126, 66), (-138, 61), (-145, 60)]),
    ('willow', 3, 'dirt', [(-125, 66), (-124, 40), (-125, 0), (-125, -50), (-125, -74), (-127, -86), (-130, -94), (-135, -100)]),
    ('forest', 3, 'dirt', [(-140, 60), (-143, 48), (-150, 41), (-169, 40)]),
    ('north', 3, 'dirt', [(-135, -100), (-128, -122), (-90, -134), (-40, -128), (10, -138), (60, -130), (110, -134), (136, -118), (140, -70), (150, -20), (178, 0)]),
    ('pitch', 4, 'gravel', [(126, 128), (133, 105), (138, 70), (150, 35), (168, 8), (190, 0)]),
    ('grave', 3, 'grave', [(-40, 130), (-70, 160), (-110, 200), (-148, 222), (-190, 238), (-226, 254), (-236, 258)]),
    ('gravewest', 3, 'grave', [(-52, 300), (-90, 304), (-130, 290), (-170, 262), (-200, 243)]),
    ('dragon', 4, 'gravel', [(170, 134), (184, 122), (210, 112), (250, 114), (284, 128), (296, 160), (296, 186), (303, 200)]),
    ('pitchdragon', 3, 'dirt', [(240, 66), (244, 90), (250, 114)]),
    ('station', 4, 'road', [(56, 300), (57, 310), (66, 314), (80, 314), (92, 314)]),
    ('east', 4, 'road', [(2, 238), (30, 250), (58, 262), (76, 284), (84, 304), (88, 314)]),
    ('jetty', 3, 'gravel', [(76, 284), (92, 268), (104, 254), (108, 243)]),
    ('shack', 3, 'grave', [(92, 268), (112, 262), (128, 268), (142, 270)]),
    ('farshore', 3, 'dirt', [(150, 280), (178, 276), (206, 258), (216, 236), (217, 205), (212, 184), (206, 174)]),
    ('fardragon', 3, 'dirt', [(206, 258), (240, 252), (276, 246), (298, 226), (303, 204)]),
]
# flat at y 63: x, z, radius
CIRCLES = [(0, 125, 7), (170, 140, 20), (230, 0, 0), (330, 200, 41), (-250, 260, 23), (150, 270, 9), (205, 172, 4), (110, 149, 6), (-135, -100, 12), (0, 160, 5), (-110, 130, 4), (290, 211, 8)]
RECTS = [(-64, 274, 76, 326), (48, 308, 152, 344), (180, -68, 280, 68), HAGRID, (-149, 88, -124, 112), (36, 121, 58, 134), (-6, 121, 6, 212), (100, 238, 116, 246), (-276, 236, -226, 286), (46, 328, 384, 345)]

BOATHOUSE_DX = -14
LAKE = [(35, 147), (40, 137), (52, 135), (66, 135), (80, 134), (93, 139), (100, 147), (99, 156), (93, 163), (96, 169), (106, 172), (125, 171), (140, 168), (152, 164), (168, 165), (182, 159), (189, 150),
        (193, 138), (201, 128), (216, 124), (240, 128), (268, 138), (284, 158), (289, 188), (281, 214), (262, 231), (242, 237), (232, 222), (229, 198), (223, 178), (212, 166), (199, 166), (197, 177),
        (204, 192), (208, 214), (200, 234), (180, 243), (150, 240), (134, 246), (118, 240), (98, 238), (72, 224), (58, 202), (49, 180), (39, 162)]
CROSSING = [(108, 230), (124, 224), (143, 216), (160, 206), (168, 194), (162, 184), (147, 180), (130, 178), (113, 177), (99, 173), (90, 166), (86, 158), (84, 150), (77, 143), (68, 139), (57, 138), (48, 138)]
STREET = (range(-52, 60), range(297, 304))
CLIFF = [(102, 161), (112, 165), (128, 164), (141, 160)]
STACK = (108, 165)                          # the one high rock; gen/sight.py found the place: it hides eight of nine towers as the boat passes below it


def grid():
    return np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)


def spline(pts, step=0.5):
    p = np.array([pts[0], *pts, pts[-1]], float); out = []
    for i in range(1, len(p) - 2):
        n = max(2, int(np.hypot(*(p[i + 1] - p[i])) / step)); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*out, p[-1:]])


def rect_d(X, Z, r):
    dx, dz = np.maximum(np.maximum(r[0] - X, X - r[2]), 0), np.maximum(np.maximum(r[1] - Z, Z - r[3]), 0)
    return np.hypot(dx, dz)


def poly_d(X, Z, pts):
    """Signed distance to a polygon, positive inside."""
    d = np.full(X.shape, 1e9); ins = np.zeros(X.shape, bool); n = len(pts)
    for i in range(n):
        (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]
        ex, ez = bx - ax, bz - az; wx, wz = X - ax, Z - az
        t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.minimum(d, np.hypot(wx - ex * t, wz - ez * t))
        c = (az > Z) != (bz > Z)
        with np.errstate(divide='ignore', invalid='ignore'): ins ^= c & (X < (bx - ax) * (Z - az) / (bz - az if bz != az else 1e-9) + ax)
    return np.where(ins, d, -d)


def line_d(X, Z, pts):
    d = np.full(X.shape, 1e9); T = np.zeros(X.shape)
    for i in range(len(pts) - 1):
        (ax, az), (bx, bz) = pts[i], pts[i + 1]; ex, ez = bx - ax, bz - az
        t = np.clip(((X - ax) * ex + (Z - az) * ez) / (ex * ex + ez * ez), 0, 1); q = np.hypot(X - ax - ex * t, Z - az - ez * t)
        T = np.where(q < d, (i + t) / (len(pts) - 1), T); d = np.minimum(d, q)
    return d, T


class Land:
    def __init__(self, w):
        self.w = w; self.low = set(); X, Z = self.X, self.Z = grid()
        # paths
        pd, self.kind = np.full(X.shape, 999.0), np.zeros(X.shape, np.int8); self.lines = {}
        kinds = {'road': 1, 'gravel': 2, 'dirt': 3, 'grave': 4}
        for name, width, kind, pts in PATHS:
            s = self.lines[name] = spline(pts)
            for x, z in s:
                i0, i1, k0, k1 = int(z) - 30 - Z0, int(z) + 31 - Z0, int(x) - 30 - X0, int(x) + 31 - X0
                q = np.hypot(X[i0:i1, k0:k1] - x, Z[i0:i1, k0:k1] - z) - width / 2
                v = pd[i0:i1, k0:k1]; m = q < v; v[m] = q[m]; self.kind[i0:i1, k0:k1][m] = kinds[kind]
        self.pd = pd
        # distance to everything that must stay flat
        fd = np.full(X.shape, 999.0)
        for x, z, r in CIRCLES:
            if r: fd = np.minimum(fd, np.maximum(np.hypot(X - x, Z - z) - r, 0))
        for r in RECTS: fd = np.minimum(fd, rect_d(X, Z, r))
        self.flat = fd == 0
        self.castle = (X >= CASTLE[0]) & (X <= CASTLE[2]) & (Z >= CASTLE[1]) & (Z <= CASTLE[3])
        inh = (X >= HAGRID[0]) & (X <= HAGRID[2]) & (Z >= HAGRID[1]) & (Z <= HAGRID[3])
        self.foreign = self.castle | ((X >= FOREST[0]) & (X < FOREST[2]) & (Z >= FOREST[1]) & (Z <= FOREST[3]) & ~inh) | (rect_d(X, Z, WILLOW) <= 0)
        bd = np.minimum(np.minimum(rect_d(X, Z, CASTLE), rect_d(X, Z, FOREST)), rect_d(X, Z, WILLOW))
        zone = np.minimum(fd, bd)
        # rolling ground
        lf, mf, big = noise(11, 74), noise(12, 27, octaves=2), noise(13, 95, octaves=2)
        wz = smooth(zone / 26); wp = smooth((pd - 1) / 16)
        wild = smooth((-Z - 90) / 60) + smooth((X - 285) / 50) * smooth((130 - Z) / 40) + smooth((Z - 345) / 30) + smooth((-X - 60) / 60) * smooth((Z - 140) / 40)
        wild = np.clip(wild, 0, 1)
        h = 63 + wz * (1.0 + 2.2 * lf) + wz * wp * (1.0 + 3.2 * mf + wild * (5.5 + 11 * big))
        h = np.maximum(h, 63)
        # lake
        sd = poly_d(X, Z, LAKE) + noise(21, 9) * 1.6 * smooth((zone + 1) / 6) + noise(22, 24) * 1.2 * smooth(zone / 12)
        sd = np.where(fd <= 0, np.minimum(sd, -0.5), sd); sd = np.where(self.castle, -9, sd)
        for x, z in CROSSING: sd = np.maximum(sd, 5 - np.hypot(X - x, Z - z)) if (x, z) != CROSSING[-1] else sd
        self.sd = sd
        h = np.where(sd > -14, 63 + (h - 63) * smooth((-sd - 1) / 13), h)
        # the cliff that hides the castle until the headland, and two low headlands
        c, t = line_d(X, Z, CLIFF)
        hc = (5.6 + 1.3 * np.sin(t * 9) + 1.2 * noise(31, 6)) * np.clip((5.2 + noise(32, 5) * 1.8 - c) / 2.2, 0, 1)
        sq = np.hypot((X - STACK[0]) * 1.15 + (Z - STACK[1]) * .25, Z - STACK[1]) + noise(33, 4) * .9; hc = np.maximum(hc, (14.6 - .55 * (X - STACK[0]) * .6) * np.clip((5.6 - sq) / 1.5, 0, 1))
        st = np.array([3.0, 4, 3][0]); hc = np.where(hc > 2, np.floor(hc / 2.6) * 2.6 + .35 * (hc % 2.6), hc)             # two or three ledges, each leaning a little
        keep = np.clip((pd - 1) / 3, 0, 1) * np.clip((np.hypot(X - 110, Z - 149) - 6) / 3, 0, 1) * np.clip((np.hypot(X - 170, Z - 140) - 21) / 3, 0, 1)
        self.crag = hc * keep > 2.5; self.skirt = (hc * keep > .4) & ~self.crag
        h = np.maximum(h, 63 + hc * keep); sd = np.where(hc * keep > 1, -2, sd); self.sd = sd
        self.c_dist = c
        for x, z, r, k in ((60, 212, 9, 6), (292, 168, 8, 8), (262, 240, 10, 7), (188, 252, 9, 5), (-34, 222, 12, 11)):
            q = np.hypot(X - x, Z - z) + noise(33, 7) * 2; b = k * np.clip((r - q) / 5, 0, 1) * (pd > 3) * (sd < 0) * np.clip(fd / 4, 0, 1); h = np.maximum(h, 63 + b)
        # hills outside the playable area: a shell, rising 40 to 90
        do = rect_d(X, Z, (-380, -200, 380, 400))
        raw = do; wob = (rect_d(X, Z, (-340, -160, 340, 360)) - 34 + 22 * noise(44, 50)) * smooth(np.minimum(zone, pd - 2) / 14) * ~self.foreign
        do = np.maximum(do, wob); self.out = do
        r = 1 - np.abs(noise(41, 60, octaves=3)); peak = 48 + 40 * (.5 + .5 * noise(42, 130)) * r
        hill = peak * smooth(do / 50) ** .8 + 5 * noise(43, 13, octaves=2) * smooth(do / 12)
        cut = np.clip((np.abs(Z - 336.5) - 4) / 5, 0, 1); hill = np.where((X > 330) & (X < 384), hill * cut, hill)   # railway line
        h = np.where(do > 0, np.minimum(h, 69) + np.maximum(0, hill), h)
        self.gone = raw > 48
        # break the contour lines: ragged steps read as ground, straight ones as terraces
        calm = np.minimum.reduce([np.hypot(X - x, Z - z) for x, z in ((-148, 236), (-34, 222), (-20, -160), (-52, 196), (141, 52), (70, -131), (-90, 180))])   # small ruins and doors in hills stand here
        h = np.where(h > 63.4, np.maximum(63.4, h + (noise(54, 5) * .75 + noise(55, 2.5) * .45) * smooth((pd - 2.5) / 4) * smooth((zone - 1) / 6) * smooth((calm - 8) / 6) * (sd < -3) * (do <= 0) * ~self.crag), h)
        self.h = np.where(sd > 0, 63, np.rint(h)).astype(int); self.h[self.castle | self.foreign] = 63
        # four kinds of shore in stretches of 15 to 40 blocks: 0 shingle, 1 rock shelf, 2 peat bank, 3 reeds standing in the water
        per = spline([*LAKE, LAKE[0]], 1.0); r_ = np.random.RandomState(77); at, seeds = 0, []; order = (0, 1, 2, 3, 1, 0, 3, 2)
        while at < len(per): n = r_.randint(17, 38); seeds.append((*per[min(len(per) - 1, at + n // 2)], order[len(seeds) % 8])); at += n
        self.shore = np.zeros(X.shape, int); near = np.full(X.shape, 1e9)
        for x, z, k in seeds: q = np.hypot(X - x + noise(24, 8) * 4, Z - z); m = q < near; near[m] = q[m]; self.shore[m] = k
        self.shore[line_d(X, Z, CLIFF)[0] < 9] = 1; self.shore[np.hypot(X - 170, Z - 158) < 16] = 0; self.shore[np.hypot(X - 205, Z - 170) < 8] = 0
        k = self.shore; s_ = np.maximum(sd, 0); far = smooth((np.hypot(X - 175, Z - 185) - 18) / 40)
        edge = np.choose(k, [np.minimum(s_ * .45, 3), 1 + 1.2 * (s_ > 3), 2.2 + 0 * s_, 1 + 0 * s_]); drop = (20 - 10 * far) * (1 - np.exp(-np.maximum(s_ - np.choose(k, [5, 3, 1, 5]), 0) / 4.2))
        deep = np.maximum(edge, drop) + (noise(23, 14) * 1.8 + noise(25, 4) * 1.5 + noise(26, 2.2) * .8) * smooth((s_ - 5) / 6)
        hole = 21.5 * np.clip((9.5 - np.hypot(X - 200, Z - 150)) / 4, 0, 1); deep = np.where(sd > 0, np.maximum(deep, hole), 0)
        self.bed = np.where(sd > 0, 62 - np.clip(np.rint(deep), 1, 20), 0).astype(int)

    def build(self):
        w, h, a = self.w, self.h, self.w.a
        g = lambda s: w.id(s)
        ok = ~(self.foreign | self.gone); water = (self.sd > 0) & ok
        pad = np.pad(h, 1, mode='edge')
        nb = np.minimum.reduce([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]])
        slope = h - nb
        # only what can be seen: the top block and exposed sides. What lies under it stays hollow; the map has to stay small
        lo = np.maximum(64, np.minimum(nb + 1, h)); land = ok & ~water
        lo = np.where(h > 63, lo, 999)
        low = nb.copy()
        for _ in range(2): q = np.pad(low, 1, mode='edge'); low = np.minimum.reduce([low, q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]])
        steep = ((self.out > 0) & (h - low >= 3)) | (slope >= 2) | self.crag | self.skirt | ((self.out > 0) & (h > 104 + noise(51, 20) * 9))
        p1, p2 = noise(52, 11, octaves=2), noise(53, 6)
        north = pad[:-2, 1:-1] < h
        rockid = np.where(p1 > .3, g('andesite'), np.where(p1 < -.35, g('tuff'), g('stone')))
        snowy = smooth((Zr := (150 - np.hypot((self.X - 6) * .8, self.Z - 306)) / 60)) + p2 * .25 > .5; self.snowy = snowy & land & (self.out < 30)
        for y in range(64, 160):
            m = land & (y >= lo) & (y <= h)
            if not m.any(): continue
            band = np.where((y + (p1 * 6).astype(int)) % 9 < 2, g('tuff'), rockid)
            surf = np.where(steep, np.where(self.skirt, np.where(p2 > .15, g('mossy_cobblestone'), g('tuff')), np.where((slope <= 1) & (self.out == 0), g('moss_block'), band)), np.where(self.snowy, g('grass_block[snowy=true]'), g('grass_block')))
            gully = noise(56, 9) < -.25; surf = np.where((self.out > 0) & gully & (h > 76) & (h < 116), g('gravel'), surf); surf = np.where((self.out > 0) & ~gully & (h < 84) & (p2 > .15) & ~steep, g('podzol'), surf)
            surf = np.where((self.out > 0) & (h > 104 + p2 * 8) & (gully | north), g('snow_block'), surf)
            under = np.where(steep | (h - y > 2), band, g('dirt'))
            a[y - Y0] = np.where(m, np.where(y == h, surf, under), a[y - Y0])
        flat = land & (h == 63)
        foot = (self.c_dist < 10) & land & (h == 63) & (self.sd > -5); a[63 - Y0][foot] = np.where(p2 > .2, g('moss_block'), np.where(p1 > 0, g('cobbled_deepslate'), g('tuff')))[foot]
        zc, xc = np.nonzero(self.crag)
        for i, k in zip(zc.tolist(), xc.tolist()):
            t, x, z = int(h[i, k]), k + X0, i + Z0
            for y in range(64, t + 1):
                if w.a[y - Y0, i, k]: w.set(x, y, z, 'cobbled_deepslate' if y < 65 + p2[i, k] else 'deepslate' if (y + int(p1[i, k] * 5) + x // 3) % 7 == 0 else 'tuff' if (y + x // 4) % 5 < 2 else 'andesite' if p2[i, k] > .2 else 'stone')
            for dx, dz in DIRS.values():
                n = int(h[i + dz, k + dx])
                if t - n >= 2 and w.fine[i, k] > -.1 and not w.a[t - Y0, i + dz, k + dx] and ok[i + dz, k + dx]:                 # slabs jut out over the ledge below
                    w.set(x + dx, t, z + dz, 'tuff_slab[type=top]' if w.patch[i, k] > 0 else 'andesite_slab[type=top]'); w.set(x + dx, t - 1, z + dz, 'tuff_wall') if t - n > 4 and w.fine[i, k] > .5 else None
                if n <= 64 and w.fine[i + dz, k + dx] > .05 and land[i + dz, k + dx] and not w.a[n + 1 - Y0, i + dz, k + dx]: w.set(x + dx, n + 1, z + dz, ('cobblestone_slab', 'andesite_slab', 'cobbled_deepslate_slab', 'tuff')[(x + z * 3) % 4])
            if t < 72 and w.fine[i, k] > .2 and not w.a[t + 1 - Y0, i, k]: put(w, x, t + 1, z, 'moor_plants', 'north', (x + z) % 2)
        # lake
        for y in range(40, 64):
            m = water & (self.bed <= y - 1)
            a[y - Y0][m] = g('water') if y <= WATER else g('air')
        dp = 62 - self.bed; p3 = noise(57, 3.2)
        bedmat = np.where(dp <= 3, np.where(p2 > .35, g('sand'), np.where(p3 > .1, g('gravel'), g('andesite'))), np.where(dp <= 5, np.where(p3 > .15, g('gravel'), g('mud')), np.where(p3 > .5, g('cobbled_deepslate'), np.where(p3 < -.55, g('tuff'), np.where(p2 > .45, g('gravel'), g('mud'))))))
        bedmat = np.where((dp > 3) & (noise(58, 2.4) > .82), g('clay'), bedmat); bedmat = np.where((self.shore == 1) & (dp <= 6), np.where(p3 > 0, g('cobbled_deepslate'), g('tuff')), bedmat); bedmat = np.where((self.shore >= 2) & (dp <= 4), np.where(p3 > .4, g('packed_mud'), g('mud')), bedmat)
        for y in range(40, 64):
            m = water & ((self.bed == y) | (self.bed == y + 1)); a[y - Y0][m] = bedmat[m]
        self.land, self.water, self.steep = land, water, steep; self.banks(p2, p3)
        # paths
        rough = w.fine * .7
        on = land & (self.pd + rough * .8 < 0) & (self.pd < 900); self.on = land & (self.pd < 1.5)
        f = w.fine; q = w.patch
        mid = self.pd < -1.15                                                # one material for every path, a second one only for ruts and edges
        mats = {1: np.where(f > .42, g('gravel'), np.where(q < -.45, g('mossy_cobblestone'), g('cobblestone'))),
                2: np.where(f < -.5, g('coarse_dirt'), g('gravel')),
                3: np.where(mid & (f > -.1), g('packed_mud'), np.where(f > .5, g('rooted_dirt'), g('coarse_dirt'))),
                4: np.where(f > .25, g('grass_block'), np.where(q > .3, g('moss_block'), np.where(f < -.55, g('mud'), g('coarse_dirt'))))}
        edge = land & ~on & (self.pd < 1.4) & (self.pd < 900) & ~self.flat & (h == 63); e2 = noise(59, 2.3)
        a[63 - Y0][edge & (e2 > .25)] = g('coarse_dirt'); a[63 - Y0][edge & (e2 < -.45)] = g('moss_block')
        zi, xi = np.nonzero(on)
        for z, x in zip(zi, xi): a[h[z, x] - Y0, z, x] = mats[int(self.kind[z, x])][z, x]
        # turf: every step of the ground gets a half step in front of it, the lawn a few low swells
        pad = np.pad(h, 1, mode='edge'); hi = np.maximum.reduce([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]); e3 = noise(65, 2.6)
        self.turf = land & ~self.on & ~self.crag & (self.sd < -3.5) & (((hi == h + 1) & ((e3 > -.9) | (self.out > 0))) | ((noise(66, 15) > .42) & (e3 > -.35) & ~self.flat)) & (self.pd > 2)
        self.land, self.water, self.steep = land, water, steep

    def banks(self, p2, p3):
        """The strip between grass and water."""
        w, r, sd = self.w, self.w.rng, self.sd; rocks = ('cobbled_deepslate', 'tuff', 'deepslate', 'blackstone', 'andesite')
        boats = [(x, z) for x, z in spline(CROSSING, 2)]; clear = lambda x, z: all((x - u) ** 2 + (z - v) ** 2 > 17 for u, v in boats)
        safe = lambda x, z: not (34 <= x <= 62 and z <= 148) and not (98 <= x <= 118 and 224 <= z <= 250)
        zs, xs = np.nonzero((self.land | self.water) & (np.abs(sd) < 7) & (self.h == 63))
        for i, k in zip(zs.tolist(), xs.tolist()):
            x, z, d, t = k + X0, i + Z0, float(sd[i, k]), int(self.shore[i, k]); q = r.rand(); a, b = float(p2[i, k]), float(p3[i, k])
            if not safe(x, z) or self.pd[i, k] < 1 and d < 0: continue
            if self.flat[i, k] and d < -2.2: continue
            if -2.5 < d <= 0: w.fill((x, 59, z), (x, 62, z), 'mud' if t >= 2 else 'cobbled_deepslate' if t == 1 else 'gravel')      # never a cut through lawn and earth
            if t == 0:                                                      # shingle, running flat into the water
                if d > 0: (w.set(x, 63, z, 'air') if 0 else None); continue
                if d > -1.7: w.set(x, 62, z, 'gravel' if b > -.2 else 'andesite'); w.set(x, 63, z, 'air'); self.low.add((x, z))
                elif d > -3.1: w.set(x, 63, z, ('andesite_slab', 'cobblestone_slab', 'stone_slab', 'gravel', 'gravel')[int(q * 5)])
                elif d > -5.4 - a * 1.5: w.set(x, 63, z, 'gravel' if b > -.35 else 'coarse_dirt')
                if -5 < d < -3.1 and q < .12: w.set(x, 64, z, 'stone_button[face=floor]')
                elif -5 < d < -3.1 and q > .965: put(w, x, 64, z, 'driftwood', ('north', 'east', 'south', 'west')[int(q * 997) % 4], int(q * 9973) % 3)
            elif t == 1:                                                    # rock, broken into the lake
                if d > 0:
                    if d < 5.5 and a + b * .35 > .05 + d * .13 and clear(x, z):                     # whole slabs of rock, not single posts
                        top = 62 + (a + b * .35 > .5 + d * .16); q = .05 if b > .5 else .2 if b < -.3 else q; w.fill((x, self.bed[i, k], z), (x, top, z), rocks[int(q * 991) % 4])
                        if top == 63 and q > .1: w.set(x, 63, z, 'cobbled_deepslate_slab')
                elif d > -3.4:
                    w.set(x, 63, z, rocks[int(q * 991) % 5])
                    w.fill((x, 60, z), (x, 62, z), rocks[int((a + 1) * 9) % 4])
                    if d < -.8 and a > .18: w.set(x, 64, z, ('cobbled_deepslate_slab', 'tuff', 'andesite_slab', 'cobbled_deepslate')[2 * (b > .3) if b < .75 else 1])
                elif d > -5 and b > 0: w.set(x, 63, z, 'moss_block' if q < .5 else 'andesite')
            elif t == 2:                                                    # peat: black, undercut, moss hanging over
                if d > 0:
                    if d < 1.5 and q < .55 and clear(x, z): w.set(x, 63, z, 'moss_block' if q < .3 else 'grass_block'); w.set(x, 62, z, 'mangrove_roots[waterlogged=true]') if q < .38 else None; self.low.add((x, z))
                elif d > -2.4: w.set(x, 62, z, 'mud' if q < .6 else 'packed_mud'); w.set(x, 63, z, 'moss_block' if b > .1 else 'rooted_dirt' if q < .2 else 'grass_block')
                if -3 < d < -1 and q > .93: put(w, x, 64, z, 'withered_grass', 'north', int(q * 991) % 4)
            else:                                                          # reeds in the shallows
                if 0 < d < 6.5 and w.get(x, 62, z) == 'water' and q < .62 - abs(d - 3) * .09 and clear(x, z): put(w, x, 63, z, 'lake_reed', ('north', 'east', 'south', 'west')[int(q * 997) % 4], min(2, int(d / 2.1)) * 2 + int(q * 9973) % 2)
                elif -2.6 < d <= 0: w.set(x, 63, z, 'mud' if b > .15 else 'coarse_dirt' if q < .3 else 'moss_block'); (put(w, x, 64, z, 'lake_reed', 'east', int(q * 991) % 2) if q > .72 else None)
        # stranded logs, half sunk boulders
        for _ in range(900):
            x, z = r.randint(35, 292), r.randint(124, 247); i, k = z - Z0, x - X0; d = sd[i, k]
            if not safe(x, z) or not clear(x, z) or not .5 < d < 6 or r.rand() > .12: continue
            for dy, q in ((-1, 2.1), (0, 1.5), (1, .8)):
                for dx in (-2, -1, 0, 1, 2):
                    for dz in (-2, -1, 0, 1, 2):
                        if dx * dx + dz * dz < q * q - r.rand() and self.water[i + dz, k + dx]: w.fill((x + dx, self.bed[i + dz, k + dx], z + dz), (x + dx, 62 + dy, z + dz), rocks[r.randint(0, 5)])

    # ---- things that stand on the land, after the places are built

    def free(self, x, z, r=1):
        """No building, path or water within r."""
        i, k = z - Z0, x - X0
        if not (r < i < NZ - r - 1 and r < k < NX - r - 1): return False
        s = (slice(i - r, i + r + 1), slice(k - r, k + r + 1))
        if self.on[s].any() or not self.land[s].all() : return False
        hh = self.h[i, k]
        for dz, dx in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)):                  # untouched ground only: no paving, no farmland
            if self.w.a[self.h[i + dz, k + dx] - Y0, i + dz, k + dx] not in self.soil: return False
        return not (self.w.a[hh + 2 - Y0:hh + 7 - Y0][(slice(None),) + s] != 0).any()

    def plant(self):
        w, r = self.w, self.w.rng; X, Z = self.X, self.Z
        place = noise(61, 48, octaves=2); self.soil = {0} | {w.id(q) for q in ('grass_block', 'grass_block[snowy=true]', 'moss_block', 'podzol', 'coarse_dirt', 'stone', 'andesite', 'tuff', 'sand', 'gravel', 'dirt', 'snow_block')}
        zs, xs = np.nonzero(self.turf)
        for i, k in zip(zs.tolist(), xs.tolist()):
            hh = self.h[i, k]
            if w.a[hh - Y0, i, k] in self.soil and not w.a[hh + 1 - Y0, i, k] and not w.a[hh + 2 - Y0, i, k] and w.names[w.a[hh - Y0, i, k]].split('[')[0] in ('', 'grass_block'): put(w, k + X0, hh + 1, i + Z0, 'turf_slab', 'north', int(self.snowy[i, k]))
        # trees: density by region
        n = 0
        for _ in range(26000):
            x, z = r.randint(-405, 406), r.randint(-226, 426); i, k = z - Z0, x - X0
            d = place[i, k]; out = self.out[i, k]; fdist = abs(x + 150) if -205 < z < 205 else 99
            north = z < -128; p = .07 + .4 * max(0, d - .1)
            if north: p = .2 + .8 * max(0, d)
            if self.snowy[i, k]: p = .16 + .3 * max(0, d)
            if fdist < 34 and x > -150: p = max(p, .22 * (1 - fdist / 34))
            if -318 < x < -200 and 225 < z < 295: p = .012
            if out > 0: p = .2 if self.h[i, k] < 112 and out < 34 else 0
            if z > 340 and out == 0: p = max(p, .16)
            if r.rand() > p * .62 or self.steep[i, k] and out == 0: continue
            if self.sd[i, k] > -3.5: continue
            if (170 < x < 290 and -78 < z < 78) or np.hypot(x - 330, z - 200) < 44 or (45 < x and 325 < z < 348) or (44 < x < 130 and 304 < z < 326) or (-52 < x < 60 and 290 < z < 309): continue
            if not self.free(x, z, 3 if out == 0 else 2) or self.pd[i, k] < 3.2: continue
            if out > 0:
                y = self.h[i, k] + 1; hh = 5 + r.randint(0, 4)                 # small cones: few blocks, read as forest from afar
                for t in range(1, hh):
                    q = 1 if t < hh - 2 and t % 2 else 0
                    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        if (q or (dx, dz) == (0, 0)) and w.get(x + dx, y + t, z + dz) == '': w.set(x + dx, y + t, z + dz, 'spruce_leaves[persistent=true,distance=7]')
                w.set(x, y, z, 'spruce_log'); n += 1; continue
            if self.snowy[i, k]: kd = 'snowspruce' if r.rand() < .85 else 'dead'
            elif fdist < 34: kd = r.choice(['dark', 'dark', 'spruce', 'pine'])
            elif -300 < x < -180 and z > 200: kd = r.choice(['dead', 'dead', 'dead', 'spruce'])
            elif self.sd[i, k] > -9: kd = r.choice(['willow', 'willow', 'birch', 'oak'])
            elif north or z > 340: kd = ('pine', 'pine', 'spruce', 'birch')[int((place[(i + 90) % NZ, k] + 1) * 2.4) % 4] if r.rand() < .8 else 'oak'
            else: kd = ('oak', 'birch', 'pine', 'oak')[int((place[(i + 130) % NZ, k] + 1) * 2.4) % 4] if r.rand() < .82 else r.choice(['oak', 'spruce', 'autumn'])
            tree(w, x, z, kd, float(r.choice([.9, 1.0, 1.0, 1.25, 1.5]))); n += 1
        self.trees = n
        # boulders
        for _ in range(900):
            x, z = r.randint(-378, 379), r.randint(-198, 398); i, k = z - Z0, x - X0
            if self.flat[i, k] or self.pd[i, k] < 4 or not self.free(x, z, 3): continue
            if -14 < self.sd[i, k] < -3 or r.rand() < .13: boulder(w, x, z, r.randint(1, 3))
        # low plants, in drifts
        mead, flower = noise(62, 17, octaves=2), noise(63, 23)
        zs, xs = np.nonzero(self.land & (self.out == 0) & ~self.steep)
        pick = r.rand(len(zs)); kindr = r.rand(len(zs))
        soil = {w.id(s) for s in ('grass_block', 'moss_block', 'podzol', 'grass_block[snowy=true]')}
        for i, k, p, q in zip(zs.tolist(), xs.tolist(), pick.tolist(), kindr.tolist()):
            h = self.h[i, k]
            if self.snowy[i, k] or p > .05 + .20 * max(0, mead[i, k]) or w.a[h - Y0, i, k] not in soil and not (h == 63 and w.a[h - Y0, i, k] == 0) or w.a[h + 1 - Y0, i, k] or w.a[h + 2 - Y0, i, k]: continue
            x, z = k + X0, i + Z0; near = -5 < self.sd[i, k]
            if 180 < x < 282 and -66 < z < 66 and np.hypot((x - 230) / 47, z / 66) < 1: continue
            village = (-70 < x < 80 and 250 < z < 345) or (-150 < x < -115 and 30 < z < 90)
            if x < -180 and z > 200: s = 'P:withered_grass' if q < .6 else 'dead_bush' if q < .7 else 'short_grass'
            elif near and q < .5: s = 'tall'
            elif flower[i, k] > .3 and not village: s = 'P:moor_plants' if q < .7 else 'fern'
            elif flower[i, k] > .42 and village: s = ('poppy', 'oxeye_daisy', 'cornflower', 'dandelion', 'allium', 'azure_bluet')[int((flower[i, k] * 40 + (q > .8)) % 6)] if q < .7 else 'short_grass'
            else: s = 'short_grass' if q < .72 else 'fern' if q < .88 else 'bush' if q < .93 else 'tall'
            if s == 'tall': w.set(x, h + 1, z, 'tall_grass[half=lower]'); w.set(x, h + 2, z, 'tall_grass[half=upper]')
            elif s[:2] == 'P:': put(w, x, h + 1, z, s[2:], ('north', 'east', 'south', 'west')[int(q * 997) % 4], int(q * 9973) % 4 if 'withered' in s else 2 if q < .1 else int(q * 9973) % 2)
            else: w.set(x, h + 1, z, s)
        # shore and water plants
        zs, xs = np.nonzero(self.water)
        pick = r.rand(len(zs)); reed = noise(64, 9)
        keepout = [(x, z) for x, z in spline(CROSSING, 4)] + [(200, 150), (205, 154)]
        for i, k, p in zip(zs.tolist(), xs.tolist(), pick.tolist()):
            b, x, z = self.bed[i, k], k + X0, i + Z0; d = 62 - b
            if w.a[b - Y0, i, k] == 0 or w.get(x, 62, z) != 'water' or w.get(x, b + 1, z) != 'water': continue
            boat = min((x - u) ** 2 + (z - v) ** 2 for u, v in keepout) < 16
            if d == 1 and reed[i, k] > .15 and p < .5 and not boat and w.get(x, 63, z) == 'air':
                if p < .16: w.set(x, 63, z, 'lily_pad')
            elif d <= 3 and p < .05 and not boat and w.get(x, 63, z) == 'air': w.set(x, 63, z, 'lily_pad')
            elif d >= 6 and reed[i, k] > .2 and p < .10 and not boat:
                t = 2 + int(p * 1000) % max(2, d - 4)
                for q in range(t): w.set(x, b + 1 + q, z, 'kelp_plant' if q < t - 1 else 'kelp[age=20]')
            elif d >= 2 and p > .86: w.set(x, b + 1, z, 'seagrass')
        # what lies on the lake floor for those who dive
        def floor(x, z): return int(self.bed[z - Z0, x - X0]) + 1
        def sink(x, z, name, face='north', look=0): put(w, x, floor(x, z), z, name, face, look)
        sink(146, 196, 'rowing_boat', 'west')
        for q in range(7): t = 2 * math.pi * q / 7; sink(int(round(184 + 5 * math.cos(t))), int(round(206 + 5 * math.sin(t))), 'lake_ruin', ('west', 'north', 'east', 'south')[int(((t + .78) % 6.283) / 1.571) % 4], 0)
        for x, z, q in ((126, 200, 1), (130, 203, 1), (133, 200, 2), (128, 206, 2), (122, 204, 1)): sink(x, z, 'lake_ruin', 'east', q)
        for _ in range(420):
            x, z = int(r.normal(160, 13)), int(r.normal(224, 7)); i, k = z - Z0, x - X0
            if self.water[i, k] and self.bed[i, k] < 59 and w.name(x, self.bed[i, k] + 1, z) == 'water': sink(x, z, 'lake_weed', 'north', r.randint(0, 3))
        w.mark('grounds.dive', (146, floor(146, 199), 199), (184, floor(184, 206), 206), (128, floor(128, 202), 202), (160, floor(160, 224), 224))

    def snow(self):
        """Snow layers on everything that lies open in the snowy part."""
        w = self.w; zs, xs = np.nonzero(self.snowy); thin = noise(67, 8, octaves=2)
        for i, k in zip(zs.tolist(), xs.tolist()):
            c = w.a[:, i, k]; nz = np.nonzero(c[64 - Y0:])[0]; x, z = k + X0, i + Z0
            ys = [y + 64 for y in nz.tolist() if w.names[c[y + 64 - Y0]] != 'air']
            y = ys[-1] if ys else 63
            n = w.names[c[y - Y0]].split('[')[0]
            e = abs(z - 300 - bend(x)) if -56 < x < 64 and abs(z - 300) < 14 else 99
            if e < 99 and y <= 63:                                               # the street: swept in the middle, heaped along walls and in corners
                near_ = sum(w.solid(x + dx, 64, z + dz) for dx, dz in DIRS.values()); far_ = any(w.solid(x + 2 * dx, 64, z + 2 * dz) for dx, dz in DIRS.values())
                if e > 2 and (near_ or far_ and w.fine[i, k] > .25) and not w.a[65 - Y0, i, k]: w.set(x, 64, z, f'snow[layers={min(4, near_ + (near_ > 1) + (w.fine[i, k] > .35)) if near_ else 1}]')
                elif e > 3 and w.get(x, 63, z).startswith('grass_block') and not w.a[64 - Y0, i, k]: w.set(x, 63, z, 'grass_block'); w.set(x, 64, z, 'short_grass') if w.fine[i, k] < -.3 else None
                continue
            h = self.h[i, k]
            if y > h + 1 and w.a[h - Y0, i, k] in (0, w.ids.get('grass_block', -1), w.ids.get('grass_block[snowy=true]', -1)) and w.a[h + 1 - Y0, i, k] == 0 and self.pd[i, k] > 0: w.set(x, h + 1, z, 'snow[layers=1]')     # drifted in under eaves
            if self.pd[i, k] < 0 or n in SOFT or n == 'barrier' or n.startswith('hogwarts_saga:') or n.endswith(THIN) or n.endswith(('_stairs', '_fence', '_wall', '_pane', '_fence_gate', '_bars', 'campfire', '_trapdoor', 'dirt_path')) or n in ('snow', 'ice', 'packed_ice', 'chest', 'barrel', 'water', 'iron_bars', 'bell', 'snow_block'): continue
            if n.endswith('_slab') and 'type=bottom' in w.names[c[y - Y0]] or n.endswith('_slab') and '[' not in w.names[c[y - Y0]]: continue
            if w.a[y + 1 - Y0, i, k] and w.get(x, y + 1, z) != 'air': continue
            if y == h and n in ('', 'grass_block') and y < 74:                      # thin snow over grass: bare patches, tufts and soft drifts instead of one white sheet
                t = thin[i, k] + w.fine[i, k] * .12
                if t < -.42: w.set(x, y, z, 'grass_block'); w.set(x, y + 1, z, 'short_grass' if w.fine[i, k] > .1 else 'fern') if abs(w.fine[i, k]) > .1 else None; continue
                w.set(x, y + 1, z, f'snow[layers={1 + int(max(0, (t - .1) * 4.2))}]' if t < .8 else 'snow[layers=4]'); continue
            w.set(x, y + 1, z, 'snow[layers=1]')
