"""Voxel world, local frames and shared building parts for the grounds generator. Needs numpy.

Cell value 0 means "leave the flat world alone". Coordinates are world coordinates.
"""
import json, math, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

X0, Y0, Z0 = -448, 0, -272          # chunk aligned
NX, NY, NZ = 896, 160, 736
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def noise(seed, scale, shape=(NZ, NX), octaves=1):
    """Smooth value noise in -1..1 on the map grid; the same for every run."""
    out, amp, tot = np.zeros(shape), 1.0, 0.0
    for o in range(octaves):
        s = max(2.0, scale / 2 ** o)
        r = np.random.RandomState(seed * 101 + o)
        gz, gx = int(shape[0] / s) + 3, int(shape[1] / s) + 3
        g = r.rand(gz, gx) * 2 - 1
        z, x = np.arange(shape[0]) / s, np.arange(shape[1]) / s
        iz, ix = z.astype(int), x.astype(int)
        fz, fx = z - iz, x - ix
        fz, fx = (fz * fz * (3 - 2 * fz))[:, None], (fx * fx * (3 - 2 * fx))[None, :]
        a, b = g[np.ix_(iz, ix)], g[np.ix_(iz, ix + 1)]
        c, d = g[np.ix_(iz + 1, ix)], g[np.ix_(iz + 1, ix + 1)]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz)
        tot += amp; amp *= 0.5
    return out / tot


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class World:
    def __init__(self):
        self.a = np.zeros((NY, NZ, NX), np.uint16)
        self.names, self.ids = [''], {'': 0}
        self.nbt, self.ents, self.markers, self.lamps = {}, [], {}, []
        self.rng = np.random.RandomState(7)
        self.patch = noise(901, 5.0)              # for snow and moss patches
        self.fine = noise(902, 2.6)

    def id(self, s):
        i = self.ids.get(s)
        if i is None:
            if '[' in s:                          # one spelling per state
                n, p = s[:-1].split('[')
                c = n + '[' + ','.join(sorted(p.split(','))) + ']'
                if c != s:
                    i = self.ids[s] = self.id(c)
                    return i
            i = self.ids[s] = len(self.names); self.names.append(s)
        return i

    def set(self, x, y, z, s, nbt=None):
        i, j, k = y - Y0, z - Z0, x - X0
        if not (0 <= i < NY and 0 <= j < NZ and 0 <= k < NX): raise IndexError((x, y, z, s))
        self.a[i, j, k] = self.id(s)
        if nbt: self.nbt[x, y, z] = nbt
        else: self.nbt.pop((x, y, z), None)

    def get(self, x, y, z): return self.names[self.a[y - Y0, z - Z0, x - X0]]
    def name(self, x, y, z): return self.get(x, y, z).split('[')[0]

    def fill(self, a, b, s):
        (x0, x1), (y0, y1), (z0, z1) = (sorted(p) for p in zip(a, b))
        self.a[y0 - Y0:y1 - Y0 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1] = self.id(s)
        if self.nbt:
            for p in [p for p in self.nbt if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1]: del self.nbt[p]

    def air(self, a, b): self.fill(a, b, 'air')
    def mark(self, name, *pts): self.markers[name] = [list(map(int, p)) for p in pts]
    def solid(self, x, y, z):
        n = self.name(x, y, z)
        return (y <= 63) if n == '' else n not in SOFT and not n.endswith(THIN) and (not n.startswith('hogwarts_saga:') or n == BOARD) and n != 'barrier'

    def top(self, x, z):
        """Highest solid block of a column."""
        c = self.a[:, z - Z0, x - X0]
        for y in range(NY - 1, 63, -1):
            if c[y - Y0] and self.solid(x, y, z): return y
        y = 63
        while y > 20 and not self.solid(x, y, z): y -= 1
        return y

    def frame(self, x, z, facing, y=64): return Frame(self, x, y, z, facing)


_p = json.loads((HERE / 'props.json').read_text('utf-8')) if (HERE / 'props.json').exists() else {'props': {}, 'big': {}}
PROPS, BIG = _p['props'], _p['big']
_c = ROOT / 'modules/castle/gen/props.json'
CASTLE_PROPS = json.loads(_c.read_text('utf-8')) if _c.exists() else {}
TURN = {'north': lambda x, z: (x, z), 'east': lambda x, z: (-z, x), 'south': lambda x, z: (-x, -z), 'west': lambda x, z: (z, -x)}


def own(s):
    """(row, properties) of one of our props or the castle's, else None."""
    if not s.startswith('hogwarts_saga:'): return None
    n, _, p = s[14:].partition('['); row = PROPS.get(n) or CASTLE_PROPS.get(n)
    return row and (row, dict(q.split('=') for q in p[:-1].split(',')) if p else {})


def put(w, x, y, z, name, facing='north', look=0, lit=True, force=False):
    """Places a prop so that its front looks to `facing`. Large ones bring all their blocks; what stands in the way stays and is printed, unless force."""
    if name not in PROPS and name not in CASTLE_PROPS: raise KeyError(name)
    row = PROPS.get(name) or CASTLE_PROPS[name]
    wet = row.get('kind') == 'wet'
    def st(k, x=x, y=y, z=z): return f'hogwarts_saga:{name}[facing={facing}' + (f',lit={str(lit).lower()}' if row.get('lit') else '') + (f',variant={k}' if row.get('n', 1) > 1 else '') + (f",waterlogged={str(w.name(x, y, z) in ('water', 'kelp', 'kelp_plant', 'seagrass')).lower()}" if wet else '') + ']'
    if name not in BIG: w.set(x, y, z, st(look)); return
    for dx, dy, dz, k in BIG[name][look]:
        a, b = TURN[facing](dx, dz); q = (x + a, y + dy, z + b); old = w.get(*q).split('[')[0]
        if old and old not in SOFT and old not in ('snow', 'barrier') and not force: CLASH.append((name, q, old)); continue
        w.set(*q, st(k, *q))
    for c in BIG.get(name + ':solid', [[]])[min(look, len(BIG.get(name + ':solid', [[]])) - 1)]:
        a, b = TURN[facing](c[0], c[2]); q = (x + a, y + c[1], z + b)
        if w.get(*q) in ('', 'air') and (q[1] > 63 or w.get(*q)): w.set(*q, 'barrier')


CLASH = []
BOARD = 'hogwarts_saga:weathered_boards'


class Shift:
    """The same world, moved along x: builds a place written for other coordinates."""
    def __init__(self, w, dx): self.w, self.dx, self.patch, self.fine, self.rng = w, dx, w.patch, w.fine, w.rng
    def set(self, x, y, z, s, nbt=None): self.w.set(x + self.dx, y, z, s, nbt)
    def get(self, x, y, z): return self.w.get(x + self.dx, y, z)
    def name(self, x, y, z): return self.w.name(x + self.dx, y, z)
    def solid(self, x, y, z): return self.w.solid(x + self.dx, y, z)
    def top(self, x, z): return self.w.top(x + self.dx, z)
    def fill(self, a, b, s): self.w.fill((a[0] + self.dx, *a[1:]), (b[0] + self.dx, *b[1:]), s)
    def air(self, a, b): self.fill(a, b, 'air')
    def mark(self, name, *pts): self.w.mark(name, *((x + self.dx, y, z) for x, y, z in pts))
    def frame(self, x, z, facing, y=64): return Frame(self, x, y, z, facing)


SOFT = {'air', 'water', 'light', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'lantern', 'soul_lantern', 'torch', 'wall_torch', 'lily_pad', 'kelp', 'kelp_plant',
        'seagrass', 'tall_seagrass', 'sugar_cane', 'vine', 'cobweb', 'ladder', 'rail', 'iron_chain', 'fire', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet',
        'allium', 'lily_of_the_valley', 'bush', 'firefly_bush', 'leaf_litter', 'wildflowers', 'dead_bush', 'brown_mushroom', 'red_mushroom', 'hanging_roots', 'glow_lichen',
        'pale_hanging_moss', 'redstone_wire', 'tripwire_hook', 'end_rod', 'lightning_rod', 'cave_vines', 'spore_blossom', 'wither_rose', 'closed_eyeblossom', 'open_eyeblossom', 'blue_orchid'}
THIN = ('_button', '_carpet', '_sign', '_banner', '_torch', '_door', '_trapdoor', '_pressure_plate', '_candle', 'candle', '_tulip', '_head', '_skull', '_rod', '_lantern', '_sapling')


class Frame:
    """Local coordinates: u along the front, y up, v into the building. @F out of the front, @B back, @L towards -u, @R towards +u; @U and @V are axes."""
    def __init__(self, w, x, y, z, facing):
        self.w, self.x, self.y, self.z, self.facing = w, x, y, z, facing
        ns = facing in ('north', 'south')
        self.du = (1, 0) if ns else (0, 1)
        ox, oz = DIRS[facing]; self.dv = (-ox, -oz)
        self.sub = {'@F': facing, '@B': OPP[facing], '@L': 'west' if ns else 'north', '@R': 'east' if ns else 'south', '@U': 'x' if ns else 'z', '@V': 'z' if ns else 'x'}
        self.rot = {'south': 0, 'west': 4, 'north': 8, 'east': 12}[facing]

    def pos(self, u, y, v): return self.x + u * self.du[0] + v * self.dv[0], self.y + y, self.z + u * self.du[1] + v * self.dv[1]
    def tr(self, s):
        if '@' in s:
            for k, r in self.sub.items(): s = s.replace(k, r)
        return s
    def set(self, u, y, v, s, nbt=None): self.w.set(*self.pos(u, y, v), self.tr(s), nbt)
    def get(self, u, y, v): return self.w.get(*self.pos(u, y, v))
    def put(self, u, y, v, name, look=0, face='@F', **k): put(self.w, *self.pos(u, y, v), name, self.sub[face], look, **k)
    def fill(self, u0, y0, v0, u1, y1, v1, s): self.w.fill(self.pos(u0, y0, v0), self.pos(u1, y1, v1), self.tr(s))
    def box(self, u0, y0, v0, u1, y1, v1, s):
        for a in ((u0, v0, u0, v1), (u1, v0, u1, v1), (u0, v0, u1, v0), (u0, v1, u1, v1)): self.fill(a[0], y0, a[1], a[2], y1, a[3], s)
    def mark(self, name, *pts): self.w.mark(name, *(self.pos(*p) for p in pts))
    def sign(self, u, y, v, lines, kind='dark_oak_wall_sign', facing='@F', glow=False):
        self.set(u, y, v, f'{kind}[facing={facing}]', sign_nbt(lines, glow))


def sign_nbt(lines, glow=False, color='black'):
    from nbt import Byte
    m = (list(lines) + [''] * 4)[:4]
    side = {'messages': m, 'color': color, 'has_glowing_text': Byte(glow)}
    return {'id': 'minecraft:sign', 'is_waxed': Byte(1), 'front_text': side, 'back_text': dict(side)}


def chest_nbt(table='chests/grounds_cupboard', kind='chest'):
    n = {'id': 'minecraft:' + kind}
    if table: n['LootTable'] = 'hogwarts_saga:' + table
    return n


# ---------- parts

def bend(x):
    """The village street is no ruler: its middle line lies at z 300 + bend(x)."""
    return int(round(2.3 * math.sin((x - 2) / 18.5))) if -56 < x < 66 else 0


def rock(w, x, y, z):
    """Cliff stone by rule: tuff low, andesite in clusters, stone else."""
    p = w.patch[z - Z0, x - X0] + 0.25 * math.sin(y * 0.9 + x * 0.21)
    return 'andesite' if p > 0.42 else 'tuff' if p < -0.45 else 'mossy_cobblestone' if y < 66 and p > 0.3 else 'stone'


def lamp(w, x, z, y=None, kind='road', arm=None, register=True):
    """Modelled lamp. kind: village, road (crook towards arm), stone (low, by the lake), grave. Registers lamp.<n> at the cell that gives the light."""
    if y is None: y = w.top(x, z) + 1
    d = next((k for k, v in DIRS.items() if v == tuple(arm or (0, -1))), 'north'); name, cell = {'village': ('street_lamp', (0, 3)), 'road': ('road_lamp', (1, 1)), 'path': ('road_lamp', (1, 1)), 'stone': ('stone_lamp', (0, 0)), 'grave': ('grave_lamp', (0, 0))}[kind]
    put(w, x, y, z, name, d); a = DIRS[d]; p = next(((x + TURN[d](c[0], c[2])[0], y + c[1], z + TURN[d](c[0], c[2])[1]) for c in BIG.get(name, [[]])[0] if PROPS[name]['glow'][c[3]]), (x, y, z)) if name in BIG else (x, y, z)
    if register: w.lamps.append(p)
    return p


def blob(w, cx, cy, cz, rx, ry, rz, s, keep=True, rough=0.18):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for z in range(int(cz - rz), int(cz + rz) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                d = ((x - cx) / (rx + .3)) ** 2 + ((y - cy) / (ry + .3)) ** 2 + ((z - cz) / (rz + .3)) ** 2
                if d <= 1 - rough * w.rng.rand() * 2 * (d > .5):
                    if keep and w.name(x, y, z) not in ('', 'air') or (keep and y < 64): continue
                    w.set(x, y, z, s)


def tree(w, x, z, kind='oak', size=1.0, y=None):
    """Grown, not stamped: every tree differs. Leaves are persistent."""
    r = w.rng
    if y is None: y = w.top(x, z) + 1
    P = '[persistent=true,distance=7]'
    if kind == 'pine':                                                   # Scots pine: bare reddish trunk, a bend, a dark ragged crown in two or three plates
        h = int((10 + r.randint(0, 5)) * size); lx, lz = r.randint(-1, 2), r.randint(-1, 2); leaf = 'spruce_leaves' + P; at = lambda i: (x + lx * (i > h * .45), z + lz * (i > h * .7))
        for i in range(h): w.set(at(i)[0], y + i, at(i)[1], 'spruce_log' if i < h * .4 else 'stripped_spruce_log')
        for i in (h, h + 1): w.set(at(h - 1)[0], y + i, at(h - 1)[1], 'stripped_spruce_log')            # up into the top plate, which would float without it
        for k_ in range(3 + r.randint(0, 2)):
            a = r.rand() * 6.28; yy = h - 1 - k_ * 2 + (k_ == 0) * 2; L = 0 if k_ == 0 else 1.5 + r.rand() * 1.8; cx, cz = at(min(yy, h - 1))
            for t in range(1, int(L) + 1): w.set(int(round(cx + t * math.cos(a))), y + yy, int(round(cz + t * math.sin(a))), 'stripped_spruce_log[axis=x]' if abs(math.cos(a)) > .7 else 'stripped_spruce_log[axis=z]')
            blob(w, cx + L * math.cos(a), y + yy + 1, cz + L * math.sin(a), 2.3 - .2 * k_, .9 + .4 * (k_ == 0), 2.3 - .2 * k_, leaf, rough=.4)
        return h
    if kind in ('spruce', 'snowspruce'):
        h = int((9 + r.randint(0, 6)) * size)
        leaf = 'spruce_leaves' + P
        for i in range(h): w.set(x, y + i, z, 'spruce_log')
        base = 2 + r.randint(0, 2) if kind != 'pine' else int(h * .5)
        rad = 0.0
        for i in range(h + 1, base - 1, -1):
            k = (h + 1 - i)
            rad = min(3.4 * size, .6 + k * (.33 if kind != 'pine' else .5)) * (1.0 if k % 2 else .62)
            R = int(rad + 1)
            for dz in range(-R, R + 1):
                for dx in range(-R, R + 1):
                    if dx * dx + dz * dz <= rad * rad + .4 and (dx or dz or i >= h) and w.name(x + dx, y + i, z + dz) in ('', 'air') and y + i > 63: w.set(x + dx, y + i, z + dz, leaf)
        w.set(x, y + h + 1, z, leaf)
        return h
    if kind == 'yew':
        h = int(4 + r.randint(0, 2))
        for i in range(h): w.set(x, y + i, z, 'dark_oak_log')
        for i in range(3):
            a = r.rand() * 6.28
            blob(w, x + 1.6 * math.cos(a), y + h - 1 + i, z + 1.6 * math.sin(a), 2.6, 1.9, 2.6, 'dark_oak_leaves' + P)
        return h
    if kind == 'dead':                                                   # tapers: wood, then fence, then twigs of our own
        h = int(6 * size) + r.randint(0, 3); lx, lz = r.randint(-1, 2), r.randint(-1, 2); at = lambda i: (x + lx * (i * 2 // h), z + lz * (i * 3 // h > 1)); free_ = lambda *c: w.name(*c) in ('', 'air') and c[1] > 63
        for i in range(h):
            w.set(at(i)[0], y + i, at(i)[1], 'pale_oak_wood' if i < h * .55 else 'dark_oak_fence')
            if i and at(i) != at(i - 1): w.set(at(i)[0], y + i - 1, at(i)[1], 'dark_oak_fence')
        cx, cz = at(h - 1); put(w, cx, y + h, cz, 'bare_twigs', 'north', r.randint(0, 2) * 2 + 1) if free_(cx, y + h, cz) else None
        for i in range(5 + r.randint(0, 3)):
            yy = h // 3 + r.randint(0, max(1, h - h // 3)); d = ('north', 'east', 'south', 'west')[r.randint(0, 4)]; dx, dz = DIRS[d]; cx, cz = at(yy); n = 1 + (r.rand() < .55)
            for t in range(1, n + 1):
                if free_(cx + dx * t, y + yy + t - 1, cz + dz * t): w.set(cx + dx * t, y + yy + t - 1, cz + dz * t, 'dark_oak_fence')
                if t > 1 and free_(cx + dx * (t - 1), y + yy + t - 1, cz + dz * (t - 1)): w.set(cx + dx * (t - 1), y + yy + t - 1, cz + dz * (t - 1), 'dark_oak_fence')
            q = (cx + dx * n, y + yy + n, cz + dz * n)
            if free_(*q): put(w, *q, 'bare_twigs', d, r.randint(0, 2) * 2 + 1)
        return h
    log, leaf = {'oak': ('oak_log', 'oak_leaves'), 'birch': ('birch_log', 'birch_leaves'), 'dark': ('dark_oak_log', 'dark_oak_leaves'), 'autumn': ('oak_log', 'azalea_leaves'), 'willow': ('spruce_log', 'oak_leaves')}[kind]
    wood = log.replace('_log', '_wood')
    if kind == 'birch':
        h = int(8 * size) + r.randint(0, 3)
        for i in range(h): w.set(x, y + i, z, log)
        for k, (dy, q) in enumerate(((0, 1.5), (-2, 2.4), (-4, 2.1))): blob(w, x + r.randint(-1, 2) * (k > 0), y + h + dy, z + r.randint(-1, 2) * (k > 0), q, 1.4, q, leaf + P)
        return h
    h = int((5 if kind != 'dark' else 7) * size) + r.randint(0, 3)
    lx, lz = r.randint(-1, 2), r.randint(-1, 2)                      # lean
    for i in range(h):
        k = i * 2 // h
        w.set(x + lx * k, y + i, z + lz * k, log)
        if kind == 'dark' and i < h - 2: w.set(x + lx * k + 1, y + i, z + lz * k, log)
    for dx, dz in DIRS.values():
        if r.rand() < .6 and w.name(x + dx, y, z + dz) in ('', 'air') and w.solid(x + dx, y - 1, z + dz): w.set(x + dx, y, z + dz, wood)
    x, z = x + lx, z + lz
    n = 4 + int(2 * size)
    for i in range(n):
        a = i * 6.28 / n + r.rand(); L = (1.6 + r.rand() * 1.8) * size; yy = y + h - 1 + r.randint(-1, 2)
        for t in range(1, int(L) + 1): w.set(int(round(x + t * math.cos(a))), yy, int(round(z + t * math.sin(a))), wood)
        q = (1.9 + r.rand() * .8) * size ** .5
        bx, bz = x + L * math.cos(a), z + L * math.sin(a)
        blob(w, bx, yy + 1 + (i % 3) * .9, bz, q, q * (.95 if kind in ('oak', 'dark', 'autumn') else .7), q, leaf + P, rough=.35)
        if kind == 'willow':
            for _ in range(9):
                b = r.rand() * 6.28; px, pz = int(round(bx + q * math.cos(b))), int(round(bz + q * math.sin(b)))
                for t in range(r.randint(2, h + 1)):
                    if w.name(px, yy - t, pz) in ('', 'air') and yy - t > w.top(px, pz) + 1: w.set(px, yy - t, pz, leaf + P)
    blob(w, x, y + h + 1.6, z, 2.6 * size ** .5, 2.5, 2.6 * size ** .5, leaf + P, rough=.35)
    return h


def limb(w, a, b, s, taper=None):
    """A branch from a to b, every block touching the next by a face. s is the block near the trunk, taper the one for the outer half. Returns the cells."""
    n = int(max(abs(q - p) for p, q in zip(a, b)) * 3) + 1; out = []
    for i in range(n + 1):
        p = tuple(int(round(u + (v - u) * i / n)) for u, v in zip(a, b))
        if out and p == out[-1]: continue
        while out and sum(abs(u - v) for u, v in zip(p, out[-1])) > 1:
            q = list(out[-1]); k = max((0, 2, 1), key=lambda t: abs(p[t] - q[t])); q[k] += 1 if p[k] > q[k] else -1; out.append(tuple(q))
        if not out or p != out[-1]: out.append(p)
    for i, p in enumerate(out):
        if w.get(*p) in ('', 'air'): w.set(*p, s if not taper or i < len(out) * .5 else taper)
    return out


def line_room(f, u0, v0, u1, v1, y0, y1, low, high=None, rail=2):
    """Panelling or paper on the walls of a room: looks of wall_lining, `low` below the rail, `high` above it. Only where the cell is empty and a full wall stands behind."""
    for u in range(u0, u1 + 1):
        for v in range(v0, v1 + 1):
            for d, du, dv in (('@B', 0, -1), ('@F', 0, 1), ('@R', -1, 0), ('@L', 1, 0)):
                if (v != v0 if d == '@B' else v != v1 if d == '@F' else u != u0 if d == '@R' else u != u1): continue
                for y in range(y0, y1 + 1):
                    k = low if y - y0 < rail else high
                    if k is None or f.get(u, y, v) != 'air' or not f.w.solid(*f.pos(u + du, y, v + dv)) or 'glass' in f.get(u + du, y, v + dv) or f.get(u + du, y, v + dv).startswith('hogwarts_saga'): continue
                    f.put(u, y, v, 'wall_lining', k, d)


def boulder(w, x, z, r=2, moss=True):
    y = w.top(x, z) + 1
    for dy in range(0, r + 1):
        q = r + .4 - dy * .8
        for dz in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dz * dz <= q * q - w.rng.rand() * 1.2 and w.name(x + dx, y + dy, z + dz) in ('', 'air') + tuple(SOFT):
                    w.set(x + dx, y + dy, z + dz, 'mossy_cobblestone' if moss and w.rng.rand() < .3 else 'andesite' if w.rng.rand() < .4 else 'stone')


# ---------- houses

TIMBER = {
    'oak': dict(base='stone_bricks', base2='cobblestone', post='stripped_dark_oak_log', beam='dark_oak_log', fill='white_terracotta', floor='spruce_planks', roof='dark_oak', wood='dark_oak'),
    'brown': dict(base='cobblestone', base2='mossy_cobblestone', post='stripped_spruce_log', beam='spruce_log', fill='mushroom_stem', floor='spruce_planks', roof='spruce', wood='spruce'),
    'grey': dict(base='andesite', base2='cobblestone', post='dark_oak_log', beam='dark_oak_log', fill='light_gray_terracotta', floor='dark_oak_planks', roof='deepslate_tile', wood='dark_oak'),
    'cream': dict(base='tuff_bricks', base2='polished_tuff', post='stripped_oak_log', beam='stripped_spruce_log', fill='smooth_sandstone', floor='oak_planks', roof='cobbled_deepslate', wood='spruce'),
    'honey': dict(base='cherry_planks', base2='pink_terracotta', post='stripped_cherry_log', beam='stripped_cherry_log', fill='white_concrete', floor='cherry_planks', roof='dark_prismarine', wood='cherry'),
    'tea': dict(base='calcite', base2='diorite', post='stripped_oak_log', beam='stripped_dark_oak_log', fill='purple_terracotta', floor='oak_planks', roof='dark_prismarine', wood='oak'),
    'zonko': dict(base='orange_terracotta', base2='orange_concrete', post='stripped_dark_oak_log', beam='purple_concrete', fill='orange_concrete', floor='mangrove_planks', roof='purpur', wood='mangrove'),
    'shabby': dict(base='cobblestone', base2='mossy_cobblestone', post='stripped_dark_oak_wood', beam='dark_oak_wood', fill='mud_bricks', floor='dark_oak_planks', roof='mud_brick', wood='dark_oak'),
}
FULL = {'dark_oak': 'dark_oak_planks', 'spruce': 'spruce_planks', 'deepslate_tile': 'deepslate_tiles', 'cobbled_deepslate': 'cobbled_deepslate', 'dark_prismarine': 'dark_prismarine', 'purpur': 'purpur_block',
        'mud_brick': 'mud_bricks', 'pale_oak': 'pale_oak_planks', 'blackstone': 'blackstone', 'oak': 'oak_planks'}


def roof(f, u0, u1, v0, v1, y, mat, ridge='v', pitch=2, over=1, snow=0.0, gable=None, cap=True):
    """Gable roof above the rectangle, eaves one block out. ridge 'v' shows its gable to the street."""
    a0, a1, b0, b1 = (u0, u1, v0, v1) if ridge == 'v' else (v0, v1, u0, u1)
    lo, hi = ('@R', '@L') if ridge == 'v' else ('@B', '@F')          # stairs climb towards the ridge
    put = (lambda a, yy, b, s: f.set(a, yy, b, s)) if ridge == 'v' else (lambda a, yy, b, s: f.set(b, yy, a, s))
    pos = (lambda a, yy, b: f.pos(a, yy, b)) if ridge == 'v' else (lambda a, yy, b: f.pos(b, yy, a))
    W = a1 - a0 + 1 + 2 * over
    top = 0; closed = (f.x * 7 + f.z * 13) % 10 < 7; f.roofmat = mat
    for a in range(a0 - over, a1 + over + 1):
        i = min(a - (a0 - over), a1 + over - a)
        mid = W % 2 == 1 and i == W // 2
        for b in range(b0 - over, b1 + over + 1):
            X, _, Z = pos(a, 0, b)
            pt_ = f.w.patch[(Z * 2 - Z0) % NZ, (X * 2 + i * 7 - X0) % NX]; ht = i / max(1, W // 2); cold = (ridge == 'u' and (a < (a0 + a1) / 2) == (f.facing == 'north'))          # thick on the ridge, in the lower third and on the north side; warm houses lose it in between
            sn = snow > 0 and pt_ > ((-.75 if ht > .78 or ht < .34 else -.3 if cold else .12) if closed else (-.1 if ht > .85 or ht < .2 else .3 if cold else .62))
            st, fb = ('smooth_quartz', 'snow_block') if sn else (mat, FULL[mat])
            d = lo if a - (a0 - over) < a1 + over - a else hi
            if pitch == 2:
                yy = y + 2 * i
                if i: put(a, yy, b, fb)
                else: put(a, yy, b, f'{st}_slab[type=top]')
                if not mid: put(a, yy + 1, b, f'{st}_stairs[facing={d}]')
                elif cap: put(a, yy + 1, b, fb if b in (b0 - over, b1 + over) else f'{st}_slab[type=bottom]')
                top = max(top, yy + 1)
            else:
                yy = y + i
                put(a, yy, b, f'{st}_stairs[facing={d}]' if not mid else f'{st}_slab[type=bottom]')
                if i and pitch == 1 and 0: put(a, yy - 1, b, fb)
                top = max(top, yy)
    if gable:
        for a in range(a0, a1 + 1):
            i = min(a - (a0 - over), a1 + over - a)
            for b in (b0, b1):
                for yy in range(y, y + (2 * i if pitch == 2 else i)): put(a, yy, b, gable)
    return top


def window(f, u, y, v, w=2, h=2, wood='spruce', face='@F', lit=True, sill=True):
    out = -1 if face == '@F' else 1
    for i in range(w):
        for j in range(h): f.set(u + i, y + j, v, 'glass_pane')
        if sill: f.set(u + i, y - 1, v + out, f'{wood}_trapdoor[facing={face},half=top,open=false]')


def door(f, u, y, v, wood='spruce', hinge='left', double=False, face='@B'):
    for k in range(2 if double else 1):
        h = ('left', 'right')[k] if double else hinge
        for j, half in enumerate(('lower', 'upper')): f.set(u + k, y + j, v, f'{wood}_door[facing={face},half={half},hinge={h}]')


def house(f, w, d, style='oak', h1=5, h2=4, floors=2, ridge='v', pitch=2, jetty=1, snow=.25, chimney=None, door_at=None, dbl=False, windows=True, back_door=False):
    """Timber house: ground floor feet at y 0. Returns the y of the roof base. Inside height is h1 - 1."""
    s = TIMBER[style]; w1, d1 = w - 1, d - 1
    f.fill(0, -1, 0, w1, -1, d1, s['floor']); f.box(0, -1, 0, w1, -1, d1, s['base'])
    f.fill(0, 0, 0, w1, h1 - 1, d1, 'air')
    f.box(0, 0, 0, w1, h1 - 1, d1, s['base'])
    for y in range(h1):                                                   # a little second stone, low down
        for u in range(w):
            for v in (0, d1):
                X, _, Z = f.pos(u, 0, v)
                if f.w.patch[Z - Z0, X - X0] > .35 - .1 * y and y < 2: f.set(u, y, v, s['base2'])
    for u, v in ((0, 0), (w1, 0), (0, d1), (w1, d1)): f.fill(u, 0, v, u, h1 - 1, v, s['post'] + '[axis=y]' if 'log' in s['post'] or 'wood' in s['post'] else s['post'])
    y, v0 = h1, 0
    axis = lambda b, a: f'{b}[axis={a}]' if 'log' in b or 'wood' in b else b
    for fl in range(1, floors):
        v0 -= jetty if fl == 1 else 0
        f.fill(0, y, v0, w1, y, d1, s['floor'])
        for v in (v0, d1): f.fill(0, y, v, w1, y, v, axis(s['beam'], '@U'))
        for u in (0, w1): f.fill(u, y, v0, u, y, d1, axis(s['beam'], '@V'))
        if fl == 1 and jetty:
            for u in range(1, w1, 3): f.set(u, y - 1, v0, f"{s['wood']}_stairs[facing=@B,half=top]")
        f.fill(0, y + 1, v0, w1, y + h2, d1, 'air')
        f.box(0, y + 1, v0, w1, y + h2, d1, s['fill'])
        for v in (v0, d1):
            for u in sorted({0, w1, *range(0, w, 4)}): f.fill(u, y + 1, v, u, y + h2, v, axis(s['post'], 'y'))
            f.fill(0, y + h2, v, w1, y + h2, v, axis(s['beam'], '@U'))
        for u in (0, w1):
            for v in range(v0, d1 + 1, 4): f.fill(u, y + 1, v, u, y + h2, v, axis(s['post'], 'y'))
            f.fill(u, y + h2, v0, u, y + h2, d1, axis(s['beam'], '@V'))
        if windows:
            for u in range(0, w - 4, 4):
                if u + 3 < w1 + 1: window(f, u + 1, y + 2, v0, 3 if u + 4 <= w1 else 2, 2, s['wood'])
                window(f, u + 1, y + 2, d1, min(3, w1 - u - 1), 2, s['wood'], '@B')
        y += h2 + 1
    for v in range(4, d1 - 1, 4):                                          # posts on the long sides, a brace between them: no bare walls towards the lanes
        for u in (0, w1): f.fill(u, 0, v, u, h1 - 1, v, axis(s['post'], 'y'))
    if floors > 1 and windows:                                            # one window for every second bay upstairs
        for u, side in ((0, '@R'), (w1, '@L')):
            for v in range(2, d1 - 1, 8): f.fill(u, h1 + 2, v, u, h1 + 3, v, 'glass_pane'); o = -1 if u == 0 else 1; f.set(u + o, h1 + 1, v, f"{s['wood']}_trapdoor[facing={side},half=top,open=false]") if f.get(u + o, h1 + 1, v) in ('', 'air') else None
    if floors > 1:                                                        # warm light upstairs, seen through the panes
        for u in sorted({2, w1 - 2}): f.set(u, y - 2, v0 + 2, 'lantern[hanging=true]')
        f.set(w1 // 2, y - 2, d1 - 2, 'lantern[hanging=true]')
    f.fill(0, y, v0, w1, y, d1, s['floor'])
    top = roof(f, 0, w1, v0, d1, y, s['roof'], ridge, pitch, 1, snow, s['fill'])
    if ridge == 'v' and w >= 7:                                           # attic window in the gable
        m = w // 2
        for v in (v0, d1): f.fill(m, y + 3, v, m, y + 4, v, 'glass_pane')
        if w >= 9: f.set(m, y + 1, v0, axis(s['beam'], 'y'))
        for v in (v0, d1):                                                # timber in the gable: a tie beam over the attic window, posts below it, a king post above
            for k in range(1, 12):
                for u in range(w):
                    if f.get(u, y + k, v).split('[')[0] not in (s['fill'], 'minecraft:' + s['fill']): continue
                    if k == 5: f.set(u, y + k, v, axis(s['beam'], '@U'))
                    elif (u - m) % 3 == 0 and u != m or u == m and k > 5: f.set(u, y + k, v, axis(s['post'], 'y'))
    if ridge == 'u' and w >= 9: dormer(f, w // 2 - 1, y, v0, s)
    if door_at is not None:
        door(f, door_at, 0, 0, s['wood'] if s['wood'] != 'dark_oak' else 'dark_oak', double=dbl)
    if back_door: door(f, w1 - 2, 0, d1, s['wood'], face='@F')
    if chimney: chimney_stack(f, chimney[0], chimney[1], y - 2, top + 2)
    return y, top


def dormer(f, u, y, v0, s):
    f.fill(u, y + 1, v0 - 1, u + 2, y + 3, v0 + 1, s['fill']); f.set(u + 1, y + 2, v0 - 1, 'glass_pane'); f.set(u + 1, y + 2, v0, 'air')
    for k, (uu, d) in enumerate(((u - 1, '@R'), (u + 3, '@L'))):
        for v in range(v0 - 2, v0 + 2): f.set(uu, y + 3, v, f"{s['roof']}_stairs[facing={d}]")
    for v in range(v0 - 2, v0 + 3):
        f.set(u, y + 4, v, f"{s['roof']}_stairs[facing=@R]"); f.set(u + 2, y + 4, v, f"{s['roof']}_stairs[facing=@L]"); f.set(u + 1, y + 4, v, FULL[s['roof']]); f.set(u + 1, y + 5, v, f"{s['roof']}_slab")


def chimney_stack(f, u, v, y0, y1, smoke=True):
    """Three kinds: slim brick, square field stone two wide, broad brick with a shoulder. The top third leans by one."""
    X, _, Z = f.pos(u, 0, v); kd = (X * 5 + Z * 3) % 3; k = 0; mats = (('bricks', 'bricks', 'granite'), ('cobblestone', 'andesite', 'mossy_cobblestone'), ('stone_bricks', 'cracked_stone_bricks', 'bricks'))[kd]; st = ('brick', 'cobblestone', 'stone_brick')[kd]; wide = kd > 0
    for y in range(y0, y1 + 1):
        if y == y1 - 2: k = 1                                             # crooked by one
        for q in range(2 if wide and y < y1 - 2 else 1): f.set(u + k - (q if u > 1 else -q), y, v, mats[(y * 7 + u + q * 2) % 5 % 3])
        if y == y1 - 2: f.set(u, y, v, f'{st}_stairs[facing=@R]'); f.set(u - 1, y, v, f'{st}_stairs[facing=@R]') if wide and u > 1 else None
    f.set(u + k, y1 + 1, v, f'{st}_slab[type=bottom]')
    if smoke: f.set(u + k, y1 + 1, v, mats[0]); f.put(u + k, y1 + 2, v, 'chimney_pot', (X + Z) % PROPS['chimney_pot']['n'])


def shelf(f, u, v, y0, y1, facing, items=('bookshelf',)):
    for y in range(y0, y1 + 1): f.set(u, y, v, items[(u * 3 + v * 5 + y) % len(items)].replace('@X', facing))


def table(f, u, v, wood='spruce', chairs=('@L', '@R')):
    f.set(u, 0, v, f'{wood}_fence'); f.set(u, 1, v, f'{wood}_pressure_plate')
    for c in chairs:
        du, dv = {'@L': (-1, 0), '@R': (1, 0), '@F': (0, -1), '@B': (0, 1)}[c]
        f.set(u + du, 0, v + dv, f'{wood}_stairs[facing={c}]')


def paste_fh(w, name, x, z, y, facing, scr):
    """Four Houses shop (MIT), turned so that its door looks to `facing`. Entities keep their data and turn with it."""
    from nbt import Float
    t = load_typed(scr / f'data/four_houses/structure/village/{name}.nbt')
    turns = ['west', 'north', 'east', 'south'].index(facing)
    sx, sy, sz = t['size']
    def rp(px, pz, s=0):                                                    # s: 1 for block cells, 0 for exact positions
        a, b, A, B = px, pz, sx, sz
        for _ in range(turns): a, b, A, B = B - s - b, a, B, A
        return a, b
    def rst(e):
        p = dict(e.get('properties', {}))
        for _ in range(turns):
            if 'facing' in p and p['facing'] in CW: p['facing'] = CW[p['facing']]
            if p.get('axis') in ('x', 'z'): p['axis'] = 'z' if p['axis'] == 'x' else 'x'
            if 'rotation' in p: p['rotation'] = str((int(p['rotation']) + 4) % 16)
            if 'north' in p: p['north'], p['east'], p['south'], p['west'] = p['west'], p['north'], p['east'], p['south']
        return e['id'].replace('minecraft:', '') + ('[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']' if p else '')
    pal, npcs = [rst(e) for e in t['palette']], {}
    for b in t['blocks']:
        px, py, pz = b['pos']; a, c = rp(px, pz, 1); s = pal[b['state']]; nbt = b.get('nbt')
        if s.startswith('jigsaw'):
            s, nbt = 'stone_brick_stairs[facing=' + OPP[facing] + ']' if name != 'gringotts' else 'smooth_quartz', None
        if nbt: nbt = {k: v for k, v in nbt.items() if k != 'components' and v != []}
        w.set(x + a, y + py, z + c, s, nbt)
    for e in t['entities']:
        n = dict(e['nbt']); n.pop('UUID', None); n.pop('Pos', None)
        a, c = rp(e['pos'][0], e['pos'][2]); r = n.get('Rotation', [0.0, 0.0])
        n['Rotation'] = [Float((r[0] + 90 * turns + 180) % 360 - 180), Float(r[1])]
        w.ents.append((x + a, y + e['pos'][1], z + c, n))
        if n['id'] == 'four_houses:wizard' or 'goblin' in n['id'] or n.get('CustomName'): npcs.setdefault(str(n.get('CustomName') or n.get('npc_name') or n['id']), (int(math.floor(x + a)), int(y + e['pos'][1]), int(math.floor(z + c))))
    return npcs


def load_typed(path):
    """Like nbt.load, but keeps byte, short, long and float apart, so that entities can be written back unchanged."""
    import gzip, struct
    from nbt import Byte, Short, Long, Float, IntArray
    b, at = gzip.open(path).read(), 0
    kinds = {1: ('b', Byte), 2: ('h', Short), 3: ('i', int), 4: ('q', Long), 5: ('f', Float), 6: ('d', float)}
    def num(f):
        nonlocal at
        r = struct.unpack_from('>' + f, b, at)[0]; at += struct.calcsize('>' + f); return r
    def text():
        nonlocal at
        n = num('H'); s = b[at:at + n].decode('utf-8', 'replace'); at += n; return s
    def val(t):
        if t in kinds: return kinds[t][1](num(kinds[t][0]))
        if t == 11: return IntArray(num('i') for _ in range(num('i')))
        if t == 8: return text()
        if t == 9:
            k = num('b'); return [val(k) for _ in range(num('i'))]
        if t != 10: raise ValueError(f'NBT type {t}')
        d = {}
        while (k := num('b')): n = text(); d[n] = val(k)
        return d
    t = num('b'); text(); return val(t)


# ---------- finishing: connections that the game would compute from neighbours

def finish(w):
    a, src, names = w.a, w.a.copy(), list(w.names)
    base = [n.split('[')[0] for n in names]
    base = [n if not n.startswith('hogwarts_saga:') or n.endswith('grave_railing') else 'saga' for n in base]; fence = [n.endswith('_fence') for n in base]; pane = [n.endswith('_pane') or n in ('iron_bars', 'hogwarts_saga:grave_railing') for n in base]; wall = [n.endswith('_wall') for n in base]; gate = [n.endswith('_fence_gate') for n in base]
    stair = [n.endswith('_stairs') for n in base]
    want = np.array([f or p or q or s for f, p, q, s in zip(fence, pane, wall, stair)])
    full = [bool(n) and (not n.startswith('hogwarts_saga:') or n == BOARD) and n != 'barrier' and n not in SOFT and not n.endswith(THIN) and not n.endswith(('_fence', '_wall', '_pane', '_stairs', '_slab', '_fence_gate', '_leaves', '_bed', '_shelf', '_bush', '_campfire')) and n not in
            ('iron_bars', 'campfire', 'snow', 'chest', 'cauldron', 'water_cauldron', 'flower_pot', 'lectern', 'anvil', 'bell', 'brewing_stand', 'farmland', 'dirt_path', 'jack_o_lantern', 'carved_pumpkin', 'pumpkin', 'melon', 'player_head', 'enchanting_table', 'decorated_pot', 'grindstone', 'stonecutter', 'hopper', 'composter', 'scaffolding', 'pointed_dripstone') and not n.startswith('potted_') for n in base]
    props = [dict(p.split('=') for p in n[:-1].split('[')[1].split(',')) if '[' in n else {} for n in names]
    ys, zs, xs = np.nonzero(want[src])
    for y, z, x in zip(ys.tolist(), zs.tolist(), xs.tolist()):
        i = int(src[y, z, x])
        if stair[i]:
            p = props[i]; fc, half = p.get('facing', 'north'), p.get('half', 'bottom')
            if 'shape' in p: continue
            def nb(d):
                dx, dz = DIRS[d]; k = int(src[y, z + dz, x + dx]); q = props[k]
                return q.get('facing', 'north') if stair[k] and q.get('half', 'bottom') == half else None
            def can(d): return nb(d) != fc
            shape, ax = 'straight', fc in ('east', 'west'); ccw = {v: k for k, v in CW.items()}
            b = nb(fc)
            if b and (b in ('east', 'west')) != ax and can(OPP[b]): shape = 'outer_left' if b == ccw[fc] else 'outer_right'
            else:
                b = nb(OPP[fc])
                if b and (b in ('east', 'west')) != ax and can(b): shape = 'inner_left' if b == ccw[fc] else 'inner_right'
            if shape != 'straight': a[y, z, x] = w.id(f'{base[i]}[' + ','.join(f'{k}={v}' for k, v in {**p, 'shape': shape}.items()) + ']')
            continue
        con = {}
        for d, (dx, dz) in DIRS.items():
            k = int(src[y, z + dz, x + dx])
            same = (fence[i] and fence[k] and ('nether' in base[i]) == ('nether' in base[k])) or ((pane[i] or wall[i]) and (pane[k] or wall[k]))
            g = gate[k] and not pane[i] and (props[k].get('facing', 'north') in ('north', 'south')) == (dx != 0)
            con[d] = same or g or full[k] or (k == 0 and y + Y0 <= 63)
        if wall[i]:
            above = int(src[y + 1, z, x]); ab = above and base[above] not in ('air',) and base[above] != 'snow'
            line = (con['north'] and con['south'] and not con['east'] and not con['west']) or (con['east'] and con['west'] and not con['north'] and not con['south'])
            s = ','.join(f'{d}={"low" if v else "none"}' for d, v in con.items()) + f',up={"false" if line and not ab else "true"}'
        else: s = ','.join(f'{d}={"true" if v else "false"}' for d, v in con.items())
        a[y, z, x] = w.id(f'{base[i]}[{s}]')


def mend(w, foreign):
    """Last repairs, so that nothing falls, flows or hangs in the air once the game runs. Returns what could not be mended."""
    w.a[:, foreign] = 0
    for p in [p for p in w.nbt if foreign[p[2] - Z0, p[0] - X0]]: del w.nbt[p]
    base = [n.split('[')[0] for n in w.names]
    find = lambda f: [(int(x) + X0, int(y) + Y0, int(z) + Z0) for y, z, x in np.argwhere(np.array([f(b, n) for b, n in zip(base, w.names)])[w.a])]
    void = lambda x, y, z: w.name(x, y, z) in ('air', 'light', 'cobweb', 'snow') or w.name(x, y, z) == '' and y > 63
    wet = ('water', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass'); bad = []
    for x, y, z in find(lambda b, n: b in ('sand', 'gravel') or b.endswith('_concrete_powder')):
        if w.name(x, y - 1, z) in wet: w.set(x, y, z, {'sand': 'sandstone', 'gravel': 'andesite'}.get(w.name(x, y, z), 'white_concrete'))
        elif void(x, y - 1, z): w.set(x, y - 1, z, 'stone')
    for x, y, z in find(lambda b, n: b == 'water'):
        if void(x, y - 1, z) or any(void(x + dx, y, z + dz) for dx, dz in DIRS.values()): w.set(x, y, z, 'clay')
    for x, y, z in find(lambda b, n: b.endswith('lantern') and 'hanging=true' in n):
        n = next((k for k in range(1, 12) if not void(x, y + k, z)), None)
        if n is None: bad.append((x, y, z)); continue
        for k in range(1, n): w.set(x, y + k, z, 'iron_chain')
    return bad
