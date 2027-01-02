"""Voxel kit of the castle generator: a numpy world, shape helpers, state fixing and the template writer. Deterministic.

World axes are the game's own coordinates. 0 = cell never written (the natural world stays), 1 = air written on purpose.
"""
import json, re, struct, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
MODULE, ROOT = HERE.parent, HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import nbt as N

X0, Y0, Z0, NX, NY, NZ = -128, 16, -128, 256, 208, 256
A = np.zeros((NX, NY, NZ), np.uint16)
STATES, IDS = ['void', 'air'], {'void': 0, 'air': 1}
BE, MARK = {}, {}                                    # block entity data by position; markers by name
GX, GZ = np.meshgrid(np.arange(X0, X0 + NX), np.arange(Z0, Z0 + NZ), indexing='ij')

def S(state):
    """'oak_stairs[facing=north]' -> number."""
    if isinstance(state, (int, np.integer)): return int(state)
    if state not in IDS:
        n, _, p = state.partition('['); p = ','.join(sorted(q for q in p.rstrip(']').split(',') if q))
        k = f'{n}[{p}]' if p else n
        if k not in IDS: IDS[k] = len(STATES); STATES.append(k)
        IDS[state] = IDS[k]
    return IDS[state]
def split(state):
    n, _, p = state.partition('['); return n, dict(q.split('=') for q in p.rstrip(']').split(',') if q)
def join(n, p): return n + '[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']' if p else n

def noise(seed, *c):
    h = np.asarray((int(seed) * 7919 + 13) & 0xffffffff, np.uint32).reshape(1)
    for i, v in enumerate(c):
        h = (h ^ (np.asarray(v).astype(np.int64) & 0xffffffff).astype(np.uint32)) * np.uint32([2654435761, 2246822519, 3266489917][i % 3]); h = h ^ (h >> np.uint32(15))
    r = (h & np.uint32(0xffff)) / 65536.0; return r if any(np.ndim(v) for v in c) else r[0]
def smooth(seed, x, z, s):
    """Value noise 0..1 with cells of s blocks."""
    x, z = np.asarray(x) / s, np.asarray(z) / s; xi, zi = np.floor(x).astype(int), np.floor(z).astype(int); u, v = x - xi, z - zi
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); f = lambda a, b: noise(seed, xi + a, zi + b)
    return (f(0, 0) * (1 - u) + f(1, 0) * u) * (1 - v) + (f(0, 1) * (1 - u) + f(1, 1) * u) * v

# ---------- writing
def put(x, y, z, b, be=None):
    x, y, z = int(x), int(y), int(z)
    if not (X0 <= x < X0 + NX and Y0 <= y < Y0 + NY and Z0 <= z < Z0 + NZ): raise IndexError((x, y, z))
    A[x - X0, y - Y0, z - Z0] = S(b)
    if be: BE[x, y, z] = be
    else: BE.pop((x, y, z), None)
def get(x, y, z): return STATES[A[int(x) - X0, int(y) - Y0, int(z) - Z0]]
def empty(x, y, z): return A[int(x) - X0, int(y) - Y0, int(z) - Z0] < 2
def box(x0, y0, z0, x1, y1, z1, b='air'):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    A[x0 - X0:x1 + 1 - X0, y0 - Y0:y1 + 1 - Y0, z0 - Z0:z1 + 1 - Z0] = S(b)
def fillm(mask, y0, y1, b):
    """mask over (x, z); b may be a state or an array of numbers."""
    b = S(b) if not isinstance(b, np.ndarray) else b[mask]
    for y in range(y0, y1 + 1): A[:, y - Y0, :][mask] = b
def rect(x0, z0, x1, z1): return (GX >= x0) & (GX <= x1) & (GZ >= z0) & (GZ <= z1)
def dist(cx, cz): return np.hypot(GX - cx, GZ - cz)
def disc(cx, cz, r): return dist(cx, cz) <= r + 0.35
def ring(cx, cz, r0, r1): d = dist(cx, cz); return (d <= r1 + 0.35) & (d > r0 + 0.35)
def octo(cx, cz, r):
    ax, az = abs(GX - cx), abs(GZ - cz); return (np.maximum(ax, az) <= r) & (ax + az <= r * 1.42)
def erode(m):
    e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]; return e
def dilate(m): return ~erode(~m)
def mark(name, *pts): MARK[name] = [list(map(int, p)) for p in pts]

DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
LEFT = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
RIGHT = {v: k for k, v in LEFT.items()}
def stairs(kind, facing, half='bottom'): return f'{kind}_stairs[facing={facing},half={half},shape=straight,waterlogged=false]'
def slab(kind, t='bottom'): return f'{kind}_slab[type={t},waterlogged=false]'
def axis(kind, a='y'): return f'{kind}[axis={a}]'
def lantern(kind='lantern', hang=True): return f'{kind}[hanging={str(hang).lower()},waterlogged=false]'
def leaves(kind): return f'{kind}_leaves[distance=1,persistent=true,waterlogged=false]'
def door(x, y, z, facing, kind='dark_oak', hinge='left', open_=False):
    for h, d in (('lower', 0), ('upper', 1)): put(x, y + d, z, f'{kind}_door[facing={facing},half={h},hinge={hinge},open={str(open_).lower()},powered=false]')
def trap(kind, facing, half='bottom', open_=False): return f'{kind}_trapdoor[facing={facing},half={half},open={str(open_).lower()},powered=false,waterlogged=false]'
def sign(x, y, z, facing, *lines, kind='dark_oak'):
    put(x, y, z, f'{kind}_wall_sign[facing={facing},waterlogged=false]', {'id': 'minecraft:sign', 'is_waxed': N.Byte(1), 'front_text': {'color': 'yellow', 'has_glowing_text': N.Byte(1), 'messages': (list(lines) + [''] * 4)[:4]}})
def chest(x, y, z, facing, loot):
    put(x, y, z, f'chest[facing={facing},type=single,waterlogged=false]', {'id': 'minecraft:chest', 'LootTable': 'hogwarts_saga:castle/' + loot})
def lectern(x, y, z, facing, title, *pages):
    be = {'id': 'minecraft:lectern', 'Page': 0, 'Book': {'id': 'minecraft:written_book', 'count': 1, 'components': {'minecraft:written_book_content': {'title': {'raw': title}, 'author': 'Hogwarts Library', 'pages': [{'raw': p} for p in pages], 'resolved': N.Byte(1)}}}}
    put(x, y, z, f'lectern[facing={facing},has_book=true,powered=false]', be)
def flag(x, y, z, facing, base, *pat):
    """Wall banner with patterns, (pattern, colour) pairs."""
    put(x, y, z, f'{base}_wall_banner[facing={facing}]', {'id': 'minecraft:banner', 'patterns': [{'pattern': 'minecraft:' + p, 'color': c} for p, c in pat]})

# ---------- finishing: walls, fences, panes and stairs get the shape the game would give them
def finish():
    props = [split(s) for s in STATES]; kinds = []
    for n, p in props:
        b = n.split(':')[-1]
        kinds.append('stair' if b.endswith('_stairs') else 'wall' if b.endswith('_wall') and 'sign' not in b else 'fence' if b.endswith('_fence') else 'pane' if b.endswith('_pane') or b.endswith('_bars') else
                     'full' if is_full(b) else '')
    kind = np.array(kinds)
    at = lambda x, y, z: A[x, y, z] if 0 <= x < NX and 0 <= y < NY and 0 <= z < NZ else 0
    for want in ('stair', 'fence', 'pane', 'wall'):
        ids = np.flatnonzero(kind == want)
        if not len(ids): continue
        new = {}
        for x, y, z in np.argwhere(np.isin(A, ids)):
            n, p = props[A[x, y, z]]; p = dict(p)
            if want == 'stair':
                f, half = p['facing'], p['half']; shape = 'straight'
                def st(d):
                    dx, dz = DIRS[d]; s = at(x + dx, y, z + dz); return props[s][1] if kinds_at(kinds, s) == 'stair' and props[s][1]['half'] == half else None
                can = lambda d: (lambda q: q is None or q['facing'] != f)(st(d))
                q = st(f)
                if q and q['facing'] in (LEFT[f], RIGHT[f]) and can(OPP[q['facing']]): shape = 'outer_left' if q['facing'] == LEFT[f] else 'outer_right'
                else:
                    q = st(OPP[f])
                    if q and q['facing'] in (LEFT[f], RIGHT[f]) and can(q['facing']): shape = 'inner_left' if q['facing'] == LEFT[f] else 'inner_right'
                p['shape'] = shape
            else:
                c = {}
                for d, (dx, dz) in DIRS.items():
                    s = at(x + dx, y, z + dz); k = kinds_at(kinds, s); b = props[s][0]
                    ok = k == 'full' or (want == 'fence' and k == 'fence') or (want == 'pane' and k in ('pane', 'wall')) or (want == 'wall' and k in ('wall', 'pane'))
                    if k == 'stair' and props[s][1]['facing'] == OPP[d]: ok = True
                    if b.endswith('_leaves'): ok = False
                    c[d] = ok
                p['waterlogged'] = 'false'
                if want == 'wall':
                    up = at(x, y + 1, z); above = kinds_at(kinds, up); tall = above in ('full', 'wall')
                    straight = (c['north'] and c['south'] and not c['east'] and not c['west']) or (c['east'] and c['west'] and not c['north'] and not c['south'])
                    for d in c: p[d] = ('tall' if tall else 'low') if c[d] else 'none'
                    p['up'] = str(not straight or above == 'wall' or props[up][0].split(':')[-1] in ('lantern', 'torch', 'lightning_rod') or 'lantern' in props[up][0]).lower()
                else:
                    for d in c: p[d] = str(c[d]).lower()
            new[x, y, z] = join(n, p)
        for (x, y, z), s in new.items(): A[x, y, z] = S(s)
        while len(kinds) < len(STATES): props.append(split(STATES[len(kinds)])); kinds.append(want)
def kinds_at(kinds, s): return kinds[s] if s < len(kinds) else ''

THIN = re.compile(r'^(void|air|water|lava)$|_(stairs|slab|wall|fence|fence_gate|pane|bars|door|trapdoor|sign|banner|carpet|chain|lantern|torch|button|pressure_plate|sapling|tulip|cluster|bud|candle|bed|rod|shelf|head|skull|fungus|roots|vines|vine|plant|petals|grass|coral|coral_fan|dripleaf|rail|statue|candles|cauldron|fern|bush)$|'
                  r'^(lantern|torch|ladder|chest|barrier|lectern|vine|iron_bars|iron_chain|candle|cobweb|flower_pot|azalea|flowering_azalea|bell|brewing_stand|cauldron|anvil|grindstone|enchanting_table|end_rod|light|snow|lily_pad|poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|blue_orchid|lily_of_the_valley|fern|bush|campfire|soul_campfire|lever|'
                  r'decorated_pot|stonecutter|conduit|seagrass|kelp|sea_pickle|scaffolding|cake|hopper|spore_blossom|rose_bush|lilac|peony|sunflower|leaf_litter|wildflowers|dirt_path|farmland|pointed_dripstone|hanging_roots|heavy_core|chorus_flower|wheat|carrots|potatoes|beetroots|composter|sulfur_spike)$|^potted_')
_pj = HERE / 'props.json'; PROPS = json.loads(_pj.read_text('utf-8')) if _pj.exists() else {}      # furniture, written by props.py
OWN_THIN = set(PROPS) - {'night_ceiling'} | {'pensieve', 'floating_candle', 'portrait', 'school_trunk', 'house_door', 'cauldron'}
def is_full(b): return not THIN.search(b) and b not in OWN_THIN and not b.startswith('house_banner')

# ---------- output
def slim():
    """What nobody can see costs nothing: buried cells become plain stone (or stay natural below the ground), and air above the flat land is not written."""
    names = [split(s)[0].split(':')[-1] for s in STATES]
    full = np.array([is_full(b) and not re.search('glass|leaves|ice$|grate|enchanted_ceiling|froglight|lantern|shroomlight|lava|barrier|mangrove_roots', b) for b in names]); f = full[A]
    ys = np.arange(NY) + Y0; f[:, ys < 63] |= (A == 0)[:, ys < 63]
    b = f.copy()
    for ax in range(3):
        for sh in (1, -1): b &= np.roll(f, sh, ax)
    for i in (0, -1): b[i] = b[:, i] = b[:, :, i] = False
    b &= A > 1
    for q in BE: b[q[0] - X0, q[1] - Y0, q[2] - Z0] = False
    A[b] = S('stone'); low = b.copy(); low[:, ys > 58] = False; A[low] = 0
    m = A == 1; m[:, ys < 64] = False; A[m] = 0; print(int(b.sum()), 'buried cells made plain')
ENTS = []                                            # (x, y, z, nbt) with exact positions, for armour stands and the like
def entity(x, y, z, nbt): ENTS.append((float(x), float(y), float(z), nbt))

def export(name):
    """Chunk columns of at most 48 high, as DESIGN.md 5.6 asks, plus the map list with the markers."""
    out = MODULE / 'data/hogwarts_saga/structure' / name; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*.nbt'): f.unlink()
    lst, total = [], 0
    head = b'\x03\x00\x05state'
    for cy in range(0, NY, 48):
        for cx in range(0, NX, 16):
            for cz in range(0, NZ, 16):
                sub = A[cx:cx + 16, cy:cy + 48, cz:cz + 16]
                if not sub.any(): continue
                ys = np.flatnonzero(sub.any((0, 2))); lo, hi = ys[0], ys[-1]; sub = sub[:, lo:hi + 1]
                pos = np.argwhere(sub.transpose(1, 2, 0) > 0)[:, [2, 0, 1]]                      # y, z, x order
                ids = sub[pos[:, 0], pos[:, 1], pos[:, 2]]; uni, inv = np.unique(ids, return_inverse=True)
                rec = np.zeros(len(pos), np.dtype([('a', 'S10'), ('p', '>i4', 3), ('b', 'S8'), ('s', '>i4'), ('e', 'u1')]))
                a = b'\x09\x00\x03pos\x03\x00\x00\x00\x03'
                buf = np.zeros((len(pos), 11 + 12 + 8 + 4 + 1), np.uint8)
                buf[:, :11] = np.frombuffer(a, np.uint8); buf[:, 11:23] = np.ascontiguousarray(pos).astype('>i4', order='C').view(np.uint8).reshape(-1, 12)
                buf[:, 23:31] = np.frombuffer(head, np.uint8); buf[:, 31:35] = np.ascontiguousarray(inv).astype('>i4').view(np.uint8).reshape(-1, 4)
                rows = buf.tobytes(); w = buf.shape[1]; o = (cx + X0, cy + int(lo) + Y0, cz + Z0); extra = {}
                for (bx, by, bz), v in BE.items():
                    if o[0] <= bx < o[0] + 16 and o[1] <= by < o[1] + sub.shape[1] and o[2] <= bz < o[2] + 16: extra[bx - o[0], by - o[1], bz - o[2]] = v
                if extra:
                    parts = []
                    for i, p in enumerate(map(tuple, pos.tolist())):
                        r = rows[i * w:(i + 1) * w]
                        if p in extra: r = r[:-1] + b'\x0a\x00\x03nbt' + N._pay(extra[p]) + b'\0'
                        parts.append(r)
                    rows = b''.join(parts)
                ents = [{'pos': [float(e[0] - o[0]), float(e[1] - o[1]), float(e[2] - o[2])], 'blockPos': [int(e[0] // 1) - o[0], int(e[1] // 1) - o[1], int(e[2] // 1) - o[2]], 'nbt': e[3]} for e in ENTS if o[0] <= e[0] < o[0] + 16 and o[1] <= e[1] < o[1] + sub.shape[1] and o[2] <= e[2] < o[2] + 16]
                pal = []
                for u in uni:
                    n, p = split(STATES[u]); n = n if ':' in n else 'minecraft:' + n; pal.append({'id': n, **({'properties': p} if p else {})})
                field = lambda k, v: bytes([N._tag(v)]) + N._str(k) + N._pay(v)
                body = b'\x0a\0\0' + field('DataVersion', N.DATA_VERSION) + field('size', [16, int(sub.shape[1]), 16]) + field('palette', pal) + b'\x09' + N._str('blocks') + b'\x0a' + struct.pack('>i', len(pos)) + rows + field('entities', ents) + b'\0'
                t = f'c_{cx // 16:02d}_{cy // 48}_{cz // 16:02d}'; p = out / (t + '.nbt')
                import gzip
                with open(p, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0, compresslevel=9) as g: g.write(body)
                total += p.stat().st_size; lst.append({'template': f'hogwarts_saga:{name}/{t}', 'x': o[0], 'y': o[1], 'z': o[2]})
    # the front first: gate, courtyard, hall, then the rest, outwards
    lst.sort(key=lambda t: (t['y'] // 48, 0 if t['z'] > 16 and abs(t['x']) < 64 else 1, abs(t['x'] - 20) + abs(t['z'] - 30)))
    js = {'templates': lst, 'markers': {k: (v[0] if len(v) == 1 else v) for k, v in sorted(MARK.items())}}
    p = MODULE / f'data/hogwarts_saga/saga_map/{name}.json'; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('{\n "templates": [\n  ' + ',\n  '.join(json.dumps(t) for t in lst) + '\n ],\n "markers": {\n  ' + ',\n  '.join(json.dumps(k) + ': ' + json.dumps(v) for k, v in js['markers'].items()) + '\n }\n}\n', 'utf-8')
    print(f'{len(lst)} templates, {total / 1e6:.2f} MB, {int((A > 0).sum())} cells, {len(MARK)} markers')
def snapshot(path): np.savez_compressed(path, A=A, states=np.array(STATES), marks=json.dumps(MARK))
