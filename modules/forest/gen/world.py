"""Voxel canvas for the forest: blocks in a numpy array, saved as chunk-column templates. Needs numpy only."""
import json, math, random, shutil, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
MODULE, ROOT = HERE.parent, HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from nbt import Template  # noqa: E402

X0, Y0, Z0 = -384, 40, -208            # lowest corner of the canvas
NX, NY, NZ = 272, 112, 416
GROUND = 63                            # top grass of the flat world

# light given by blocks (own blocks included); also used by the renderer
EMIT = {'hogwarts_saga:pale_mushroom': 13, 'hogwarts_saga:moon_bloom': 7, 'hogwarts_saga:gloom_fern': 4, 'hogwarts_saga:lantern_moss': 9,
        'hogwarts_saga:star_stone': 9, 'hogwarts_saga:burnt_rune': 4, 'hogwarts_saga:web_lamp': 11, 'hogwarts_saga:willow_knot': 7, 'hogwarts_saga:egg_sac': 3, 'hogwarts_saga:star_line': 0,
        'soul_lantern': 10, 'soul_torch': 10, 'soul_fire': 10, 'lantern': 15, 'glow_lichen': 7, 'firefly_bush': 2, 'verdant_froglight': 15, 'pearlescent_froglight': 15,
        'magma_block': 3, 'crying_obsidian': 10, 'amethyst_cluster': 5, 'sea_lantern': 15}
NON_OPAQUE = ('leaves', 'fern', 'grass', 'moss_carpet', 'cobweb', 'vine', 'hanging', 'lantern', 'mushroom', 'bloom', 'rune', 'torch', 'fire', 'candle', 'bush', 'flower', 'lichen',
              'litter', 'petals', 'water', 'carpet', 'slab', 'stairs', 'wall', 'fence', 'chain', 'azure', 'lily', 'daisy', 'allium', 'tulip', 'poppy', 'skull', 'glass', 'ice', 'unseen',
              'roots', 'lamp', 'knot', 'pane', 'bars', 'cluster', 'campfire', 'lectern', 'trapdoor', 'dripleaf', 'bamboo', 'orchid', 'eyeblossom', 'head', 'barrier', 'air', 'web', 'cauldron', 'egg', 'button', 'door', 'tangle', 'fungus', 'broom', 'cocoon', 'old_bones', 'marble', 'scraps', 'bracken', 'moonbeam', 'star_stone', 'trace', 'star_line', 'vein')
SOLID_NAMES = ('grass_block', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem', 'muddy_mangrove_roots', 'rooted_dirt', 'packed_ice')

def opaque(name):
    n = name.split(':')[-1]
    return n in SOLID_NAMES or not any(k in n for k in NON_OPAQUE)
NO_COLLIDE = ('fern', 'grass', 'cobweb', 'vine', 'pale_hanging_moss', 'pale_mushroom', 'lantern_moss', 'bloom', 'rune', 'torch', 'fire', 'bush', 'flower', 'lichen', 'litter', 'petals', 'water', 'moss_carpet',
              'azure', 'lily_of', 'daisy', 'allium', 'tulip', 'poppy', 'orchid', 'eyeblossom', 'hanging_roots', 'air', 'web_lamp', 'red_mushroom', 'brown_mushroom', 'button', 'carpet', 'small_dripleaf',
              'bracken', 'tangle', 'fungus', 'broom', 'egg_sac', 'old_bones', 'scraps', 'moonbeam', 'trace', 'star_line', 'vein', 'pointed')
def solid(name):
    n = name.split(':')[-1]
    if n in SOLID_NAMES or n == 'moss_block' or n == 'pale_moss_block': return True
    return n != 'light' and not any(k in n for k in NO_COLLIDE)

class World:
    def __init__(self):
        self.a = np.zeros((NX, NY, NZ), np.uint16)
        self.pal, self.index = [('untouched', ())], {}
        self.limit = np.full((NX, NZ), GROUND, np.int16)       # plants and trees may only be set above this height
        self.nbt, self.ents, self.markers = {}, [], {}
        self.h = np.full((NX, NZ), GROUND, np.int16)           # top solid ground
        self.path = np.full((NX, NZ), 99., np.float32)         # distance to the nearest path, <= 0 on it
        self.mixes = [value_noise(400 + i, 4.5) + .35 * value_noise(500 + i, 1.7) for i in range(3)]
        self.idx('air')
    # ---- palette
    def idx(self, name, **p):
        k = (name if ':' in name else 'minecraft:' + name, tuple(sorted((a, str(v).lower()) for a, v in p.items())))
        i = self.index.get(k)
        if i is None: i = self.index[k] = len(self.pal); self.pal.append(k)
        return i
    # ---- blocks
    @staticmethod
    def inside(x, y, z): return X0 <= x < X0 + NX and Y0 <= y < Y0 + NY and Z0 <= z < Z0 + NZ
    def put(self, x, y, z, i):
        if self.inside(x, y, z): self.a[x - X0, y - Y0, z - Z0] = i
    def set(self, x, y, z, name, nbt=None, **p):
        x, y, z = int(x), int(y), int(z)
        self.put(x, y, z, self.idx(name, **p))
        if nbt: self.nbt[x, y, z] = nbt
        else: self.nbt.pop((x, y, z), None)
    def get(self, x, y, z): return int(self.a[x - X0, y - Y0, z - Z0]) if self.inside(x, y, z) else 0
    def name(self, x, y, z): return self.pal[self.get(x, y, z)][0].split(':')[-1]
    def full(self, x, y, z):
        i = self.get(x, y, z)
        return y <= GROUND if i == 0 else solid(self.pal[i][0])
    def empty(self, x, y, z): return not self.get(x, y, z) and y > GROUND or self.get(x, y, z) == 1
    def plant(self, x, y, z, i):
        """Trees and leaves: only into free cells, never into kept space."""
        if self.inside(x, y, z) and y > self.limit[x - X0, z - Z0] and self.a[x - X0, y - Y0, z - Z0] == 0: self.a[x - X0, y - Y0, z - Z0] = i; return True
        return False
    def wood(self, x, y, z, i):
        if self.inside(x, y, z) and y > self.limit[x - X0, z - Z0]: self.a[x - X0, y - Y0, z - Z0] = i
    def fill(self, a, b, name, **p):
        i = self.idx(name, **p)
        for x in range(min(a[0], b[0]), max(a[0], b[0]) + 1):
            for y in range(min(a[1], b[1]), max(a[1], b[1]) + 1):
                for z in range(min(a[2], b[2]), max(a[2], b[2]) + 1): self.put(x, y, z, i)
    def ground(self, x, z): return int(self.h[int(x) - X0, int(z) - Z0]) if X0 <= x < X0 + NX and Z0 <= z < Z0 + NZ else GROUND
    def keep(self, x, z, r, top=255):
        """No tree may enter this disc below `top`."""
        for i in range(int(x - r), int(x + r) + 1):
            for k in range(int(z - r), int(z + r) + 1):
                if (i - x) ** 2 + (k - z) ** 2 <= r * r and self.inside(i, 64, k): self.limit[i - X0, k - Z0] = max(self.limit[i - X0, k - Z0], min(top, 32000))
    def mix(self, x, z, names, k=0):
        """One of `names`, in soft patches instead of single blocks. The first ones are the common ones."""
        v = (self.mixes[k][int(x) - X0, int(z) - Z0] + 1.1) / 2.2; return names[min(len(names) - 1, max(0, int(v * len(names))))]
    def near_path(self, x, z, d): return self.path[int(x) - X0, int(z) - Z0] < d
    def mark(self, name, *pts): self.markers[name] = [list(map(int, p)) for p in pts] if len(pts) > 1 else list(map(int, pts[0]))

    def hollow(self):
        """Removes leaves that are closed in by leaves or wood on all sides. Smaller files, fewer blocks to place, same picture."""
        lf = np.array(['leaves' in n for n, _ in self.pal])[self.a]; o = lf | np.array([False] + [opaque(n) for n, _ in self.pal[1:]])[self.a]; c = slice(1, -1); hid = np.zeros_like(o)
        hid[c, c, c] = lf[c, c, c] & o[2:, c, c] & o[:-2, c, c] & o[c, 2:, c] & o[c, :-2, c] & o[c, c, 2:] & o[c, c, :-2]; self.a[hid] = 0; return int(hid.sum())

    # ---- light, for checks and pictures
    def masks(self):
        names = [n for n, _ in self.pal]
        op = np.array([False] + [opaque(n) for n in names[1:]]); so = np.array([False] + [solid(n) for n in names[1:]])
        em = np.zeros(len(names), np.int16)
        for i, (n, p) in enumerate(self.pal):
            v = EMIT.get(n, EMIT.get(n.replace('minecraft:', ''), 0)); d = dict(p)
            if n.endswith('candle') and d.get('lit') == 'true': v = 3 * int(d.get('candles', 1))
            if n.endswith('star_stone') and d.get('lit') == 'false': v = 4
            if n.endswith('willow_knot') and d.get('lit') == 'false': v = 2
            if n.endswith('campfire') and d.get('lit') == 'false': v = 0
            if n.endswith('moonbeam'): v = 13 if d.get('lit') == 'true' else 0
            if n.endswith('hermit_scraps'): v = 12 if str(d.get('kind')) == '3' else 0
            if n == 'minecraft:light': v = int(d.get('level', 15))
            em[i] = v
        o, s = op[self.a], so[self.a]
        below = np.zeros((NX, NY, NZ), bool); below[:, :GROUND - Y0 + 1, :] = True
        o |= below & (self.a == 0); s |= below & (self.a == 0)
        return o, s, em[self.a]
    @staticmethod
    def spread(l, o):
        l = l.astype(np.int8)
        for _ in range(15):
            m = l.copy()
            m[1:] = np.maximum(m[1:], l[:-1] - 1); m[:-1] = np.maximum(m[:-1], l[1:] - 1)
            m[:, 1:] = np.maximum(m[:, 1:], l[:, :-1] - 1); m[:, :-1] = np.maximum(m[:, :-1], l[:, 1:] - 1)
            m[:, :, 1:] = np.maximum(m[:, :, 1:], l[:, :, :-1] - 1); m[:, :, :-1] = np.maximum(m[:, :, :-1], l[:, :, 1:] - 1)
            m[o & (l <= 0)] = 0
            if (m == l).all(): break
            l = m
        return np.maximum(l, 0)
    def light(self):
        o, _, em = self.masks()
        block = self.spread(em, o)
        dim = np.array([0] + [1 if any(k in n for k in ('leaves', 'water', 'cobweb', 'ice')) else 0 for n, _ in self.pal[1:]], np.int8)[self.a]
        sky = np.zeros((NX, NY, NZ), np.int8); cur = np.full((NX, NZ), 15, np.int8)
        for y in range(NY - 1, -1, -1):
            cur = np.where(o[:, y], 0, np.maximum(cur - dim[:, y], 0)); sky[:, y] = cur
        return block, self.spread(sky, o)

    # ---- output
    def save(self, module, clip):
        """clip(x, z) -> bool array: cells that belong to us."""
        out = MODULE / f'data/hogwarts_saga/structure/{module}'; shutil.rmtree(out, ignore_errors=True)
        xs, zs = np.arange(X0, X0 + NX), np.arange(Z0, Z0 + NZ)
        ok = clip(xs[:, None], zs[None, :]); lst, total, cells = [], 0, 0
        o, _, _ = self.masks(); hid = np.zeros_like(o); c = slice(1, -1)      # cells nobody can see: closed in on all sides, and not needed for the ones that can
        hid[c, c, c] = o[c, c, c] & o[2:, c, c] & o[:-2, c, c] & o[c, 2:, c] & o[c, :-2, c] & o[c, c, 2:] & o[c, c, :-2]
        plain = np.array([n.split(':')[-1] in ('dirt',) or n.endswith('_wood') for n, _ in self.pal]); hid &= plain[self.a]; hid[:, :GROUND - Y0 + 1] = False
        print(f'{hid.sum()} hidden cells left out')
        for cx in range(X0, X0 + NX, 16):
            for cz in range(Z0, Z0 + NZ, 16):
                for y0 in (48, 96):
                    y1 = min(y0 + 48, Y0 + NY)
                    s = self.a[cx - X0:cx - X0 + 16, y0 - Y0:y1 - Y0, cz - Z0:cz - Z0 + 16]
                    q = np.argwhere((s != 0) & ~hid[cx - X0:cx - X0 + 16, y0 - Y0:y1 - Y0, cz - Z0:cz - Z0 + 16] & ok[cx - X0:cx - X0 + 16, None, cz - Z0:cz - Z0 + 16])
                    if not len(q): continue
                    lo, hi = q.min(0), q.max(0); t = Template(*(int(v) for v in hi - lo + 1))
                    ox, oy, oz = cx + int(lo[0]), y0 + int(lo[1]), cz + int(lo[2])
                    for i, j, k in q:
                        n, p = self.pal[s[i, j, k]]; w = (cx + int(i), y0 + int(j), cz + int(k))
                        t.cells[int(i - lo[0]), int(j - lo[1]), int(k - lo[2])] = (n, p, self.nbt.get(w))
                    for e in self.ents:
                        if ox <= e[0] < ox + t.size[0] and oy <= e[1] < oy + t.size[1] and oz <= e[2] < oz + t.size[2]: t.entity(e[0] - ox, e[1] - oy, e[2] - oz, e[3])
                    name = f'{module}/c_{(cx - X0) // 16}_{(y0 - 48) // 48}_{(cz - Z0) // 16}'
                    f = MODULE / f'data/hogwarts_saga/structure/{name}.nbt'; t.save(f); total += f.stat().st_size; cells += len(q)
                    lst.append({'template': f'hogwarts_saga:{name}', 'x': ox, 'y': oy, 'z': oz})
        return lst, total, cells

# ---- noise
def value_noise(seed, scale, shape=(NX, NZ)):
    """Smooth noise in -1..1 on the canvas grid."""
    r = np.random.default_rng(seed); gx, gz = int(shape[0] / scale) + 3, int(shape[1] / scale) + 3
    g = r.uniform(-1, 1, (gx, gz)); x, z = np.arange(shape[0]) / scale, np.arange(shape[1]) / scale
    i, k = x.astype(int), z.astype(int); f = lambda t: t * t * (3 - 2 * t)
    u, v = f(x - i)[:, None], f(z - k)[None, :]; A = lambda a, b: g[np.ix_(i + a, k + b)]
    return (A(0, 0) * (1 - u) + A(1, 0) * u) * (1 - v) + (A(0, 1) * (1 - u) + A(1, 1) * u) * v
def spline(pts, step=0.5):
    """Catmull-Rom through 2D points, sampled about every `step` blocks."""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int(np.linalg.norm(c - b) / step))
        for t in np.arange(n) / n:
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-2])]
def smooth(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
