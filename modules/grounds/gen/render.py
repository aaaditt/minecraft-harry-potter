"""Preview renderer, taken over from the castle module: ray-casts a piece of the map with the real block models and textures (the game's are read from your game jar, never copied). Used by view.py.

Not the game: no particles, no moving parts except their rest position, no entities.
"""
import io, json, os, re, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from kit import ROOT, PROPS, SOFT, THIN
X0 = Y0 = Z0 = 0                     # corner of the piece, set by view.py
MODS = [ROOT / 'modules' / m for m in ('grounds', 'castle', 'forest', 'magic', 'creatures', 'story', 'core', 'vfx', 'mastery', 'bosses')]
def split(s): n, _, p = s.partition('['); return n, dict(q.split('=') for q in p.rstrip(']').split(',') if q)
NOTFULL = re.compile(r'(_fence|_wall|_pane|_stairs|_slab|_fence_gate|_leaves|_bed|_shelf|_bush|campfire)$|^(iron_bars|snow|chest|cauldron|water_cauldron|flower_pot|lectern|anvil|bell|brewing_stand|farmland|dirt_path|barrier|enchanting_table|decorated_pot|grindstone|stonecutter|hopper|composter|scaffolding|cake)$|^potted_|glass')
def is_full(b): return b not in PROPS and b not in CASTLE and b not in SOFT and not b.endswith(THIN) and not NOTFULL.search(b)
CASTLE = json.loads((ROOT / 'modules/castle/gen/props.json').read_text('utf-8')) if (ROOT / 'modules/castle/gen/props.json').exists() else {}
JAR = Path(os.environ.get('SAGA_MC') or Path(os.environ.get('APPDATA', Path.home())) / '.minecraft') / 'versions/26.3/26.3.jar'
zf = zipfile.ZipFile(JAR)
def read(kind, name):
    ns, _, p = name.rpartition(':'); ns = ns or 'minecraft'
    if ns != 'minecraft': return next((f.read_bytes() for f in (m / f'assets/{ns}/{kind}/{p}' for m in MODS) if f.exists()), None)
    try: return zf.read(f'assets/minecraft/{kind}/{p}')
    except KeyError: return None
TEX, TID, RAW = [np.full((32, 32, 4), 255, np.uint8)], {}, {}
TINT = {'grass_block_top': (111, 143, 82), 'short_grass': (111, 143, 82), 'fern': (111, 143, 82), 'large_fern': (111, 143, 82), 'tall_grass': (111, 143, 82), 'water_still': (61, 107, 138), 'vine': (100, 128, 63), 'lily_pad': (32, 128, 48), 'bush': (111, 143, 82),
        'oak_leaves': (100, 128, 63), 'birch_leaves': (128, 167, 85), 'spruce_leaves': (97, 153, 97), 'jungle_leaves': (72, 160, 50), 'dark_oak_leaves': (90, 118, 58)}
def tex(ref):
    if isinstance(ref, dict): ref = ref.get('sprite')
    if ref not in TID:
        b = read('textures', ref + '.png') if ref else None
        if b: im = np.array(Image.open(io.BytesIO(b)).convert('RGBA')); w = im.shape[1]; im = np.array(Image.fromarray(im[:w] if im.shape[0] % w == 0 and 'banner' not in ref else im).resize((32, 32), Image.NEAREST))
        else: im = np.full((32, 32, 4), (200, 60, 200, 255), np.uint8)
        k = ref.split('/')[-1] if ref else ''
        if k in TINT or k.startswith(('large_fern', 'tall_grass')): im = im.copy(); im[..., :3] = im[..., :3] * np.array(TINT.get(k, (111, 143, 82))) // 255
        if k == 'water_still': im[..., 3] = 150
        if b and '_txt_' in ref: RAW[len(TEX)] = np.array(Image.open(io.BytesIO(b)).convert('RGBA'))
        TID[ref] = len(TEX); TEX.append(im)
    return TID[ref]
MODELS = {}
def model(name):
    if name in MODELS: return MODELS[name]
    b = read('models', name + '.json'); js = json.loads(b) if b else {}; t, el = {}, None
    if js.get('parent') and 'builtin' not in js['parent']: pt, el = model(js['parent']); t = dict(pt)
    t.update(js.get('textures', {})); el = js.get('elements', el); MODELS[name] = (t, el); return MODELS[name]
def res(t, r):
    n = 0
    while True:
        if isinstance(r, dict): r = r.get('sprite')
        if not isinstance(r, str) or not r.startswith('#') or n > 9: return r
        r = t.get(r[1:]); n += 1
BAKED = {}
def baked(i, f, e, uv):
    """The part of the texture this face shows, stretched to one tile; faces are drawn from their own corner, so a model may be larger than its block."""
    a, b = e['from'], e['to']
    if uv is None: uv = {'north': (16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]), 'south': (a[0], 16 - b[1], b[0], 16 - a[1]), 'west': (a[2], 16 - b[1], b[2], 16 - a[1]), 'east': (16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]), 'up': (a[0], a[2], b[0], b[2])}.get(f, (a[0], 16 - b[2], b[0], 16 - a[2]))
    k = (i, *[round(float(v), 3) for v in uv])
    if k in BAKED: return BAKED[k]
    q = (np.arange(32) + .5) / 32; u = np.clip((uv[0] + q * (uv[2] - uv[0])) * 2, 0, 31).astype(int); v = np.clip((uv[1] + q * (uv[3] - uv[1])) * 2, 0, 31).astype(int)
    if i in RAW: h, w = RAW[i].shape[:2]; u = np.clip((uv[0] + q * (uv[2] - uv[0])) * w / 16, 0, w - 1).astype(int); v = np.clip((uv[1] + q * (uv[3] - uv[1])) * h / 16, 0, h - 1).astype(int); BAKED[k] = len(TEX); TEX.append(RAW[i][v][:, u]); return BAKED[k]
    BAKED[k] = len(TEX); TEX.append(TEX[i][v][:, u]); return BAKED[k]
TURNED = {}
def turned(i, n):
    if i < 0 or not n % 4: return i
    if (i, n % 4) not in TURNED: TURNED[i, n % 4] = len(TEX); TEX.append(np.rot90(TEX[i], -(n % 4)))
    return TURNED[i, n % 4]
def turn(axis, deg):
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return np.array({'x': [[1, 0, 0], [0, c, -s_], [0, s_, c]], 'y': [[c, 0, s_], [0, 1, 0], [-s_, 0, c]], 'z': [[c, -s_, 0], [s_, c, 0], [0, 0, 1]]}[axis])
def tilt(e, ids, ry):
    """An element with a rotation of its own: (from, to, faces, matrix and shift from block to element space, nearest axis of every face)."""
    r = e['rotation']; o = np.array(r.get('origin', (8, 8, 8)), float) / 16; R = turn(r['axis'], r.get('angle', 0)) if 'axis' in r else turn('z', r.get('z', 0)) @ turn('y', r.get('y', 0)) @ turn('x', r.get('x', 0))
    Q_ = turn('y', -ry); R = Q_ @ R; o2 = Q_ @ (o - .5) + .5; M = R.T; N_ = []
    for f in range(6): v = np.zeros(3); v[f // 2] = 1 if f % 2 else -1; w = R @ v; k = int(np.abs(w).argmax()); N_.append(k * 2 + (w[k] > 0))
    return e['from'], e['to'], ids, M, o - M @ o2, N_
FACES = ['west', 'east', 'down', 'up', 'north', 'south']
def rot(boxf, ry, rx):
    (a, b, f) = boxf; a, b = list(a), list(b); f = list(f)
    for _ in range(rx // 90): # x rotation: up -> north
        a, b = [a[0], a[2], 16 - b[1]], [b[0], b[2], 16 - a[1]]; w, e, d, u, n, s = f; f = [w, e, s, n, d, u]; f = [w, e, n, s, u, d]
    for _ in range(ry // 90): a, b = [16 - b[2], a[1], a[0]], [16 - a[2], b[1], b[0]]; w, e, d, u, n, s = f; f = [s, n, turned(d, 3), turned(u, 1), w, e]
    return a, b, f
def when(c, p):
    if 'OR' in c: return any(when(x, p) for x in c['OR'])
    if 'AND' in c: return all(when(x, p) for x in c['AND'])
    return all(p.get(k, 'false') in str(v).split('|') for k, v in c.items())
BOXY = {'chest': ((1, 0, 1), (15, 14, 15), 'block/spruce_planks'), 'wall_banner': None}
def shape(state):
    """list of (a, b, [6 texture numbers]) ; cross planes flagged by a None box"""
    state = state.replace('four_houses:cauldron', 'water_cauldron[level=3]')
    n, p = split(state); b = n.split(':')[-1]
    if n in ('void', 'air', 'light', 'barrier'): return []
    if b == 'water': t = tex('block/water_still'); return [((0, 0, 0), (16, 14 if p.get('level', '0') == '0' else 10, 16), [t] * 6)]
    if b in ('chest', 'trapped_chest'): t = tex('block/barrel_side'); return [((1, 0, 1), (15, 14, 15), [t] * 6)]
    if b.endswith('_bed') and n.split(':')[0] != 'hogwarts_saga': t = tex(f'block/{b[:-4]}_wool'); w = tex('block/white_wool') if p.get('part') == 'head' else t; return [((0, 3, 0), (16, 9, 16), [t, t, t, w, t, t])]
    m = re.match(r'(\w+)_wall_banner$', b)
    if m: t = tex(f'block/{m[1]}_wool'); a = {'south': ((1, -14, 0), (15, 13, 2)), 'north': ((1, -14, 14), (15, 13, 16)), 'east': ((0, -14, 1), (2, 13, 15)), 'west': ((14, -14, 1), (16, 13, 15))}[p.get('facing', 'north')]; return [(tuple(max(0, v) for v in a[0]), a[1], [t] * 6)]
    if b.endswith('_wall_sign'): t = tex('block/dark_oak_planks'); a = {'south': ((0, 4, 0), (16, 12, 2)), 'north': ((0, 4, 14), (16, 12, 16)), 'east': ((0, 4, 0), (2, 12, 16)), 'west': ((14, 4, 0), (16, 12, 16))}[p.get('facing', 'north')]; return [(*a, [t] * 6)]
    if b.endswith('_chain'): t = tex('block/copper_block' if 'copper' in b else 'block/netherite_block'); a = p.get('axis', 'y'); return [(tuple(0 if a == q else 7.2 for q in 'xyz'), tuple(16 if a == q else 8.8 for q in 'xyz'), [t] * 6)]
    if b == 'decorated_pot': t = tex('block/terracotta'); return [((1, 0, 1), (15, 16, 15), [t] * 6), ((5, 16, 5), (11, 16, 11), [t] * 6)]
    js = read('blockstates', n + '.json')
    if not js: return [((0, 0, 0), (16, 16, 16), [0] * 6)]
    js = json.loads(js); vs = []
    if 'variants' in js:
        for k, v in js['variants'].items():
            if all(p.get(q.split('=')[0], None) in (q.split('=')[1], None) for q in k.split(',') if '=' in q): vs = [v]; break
    else: vs = [c['apply'] for c in js['multipart'] if 'when' not in c or when(c['when'], p)]
    out = []
    for v in vs:
        v = v[0] if isinstance(v, list) else v; t, el = model(v['model'])
        for e in el or []:
            fs = e.get('faces', {}); ids = [baked(tex(res(t, fs[f]['texture'])), f, e, fs[f].get('uv')) if f in fs else -1 for f in FACES]
            if e.get('rotation') and not n.startswith('hogwarts_saga') and abs(e['rotation'].get('angle', 0) or 0) == 45:
                g = max(ids); a, c = e['from'], e['to']
                if max(c[0] - a[0], c[2] - a[2]) > 10 and min(c[0] - a[0], c[2] - a[2]) < 1: out.append((None, a[1] / 16, c[1] / 16, g, c[0] - a[0] > 5))
                continue
            out.append(tilt(e, ids, v.get('y', 0)) if e.get('rotation') else rot((e['from'], e['to'], ids), v.get('y', 0), v.get('x', 0)))
    return out
def light_of(state):
    n, p = split(state); b = n.split(':')[-1]
    if b in PROPS: q = PROPS[b]; return 0 if p.get('lit') == 'false' else q['glow'][int(p.get('variant', 0))] if q.get('glow') else q['light']
    if b in CASTLE: return CASTLE[b]['light']
    if b == 'light': return int(p.get('level', 15))
    if b in ('glowstone', 'shroomlight', 'sea_lantern', 'beacon', 'lava', 'conduit', 'jack_o_lantern') or 'froglight' in b: return 15
    if b in ('soul_lantern', 'soul_torch', 'soul_wall_torch', 'soul_campfire', 'crying_obsidian'): return 10
    if 'lantern' in b or b == 'floating_candle': return 15
    if b in ('torch', 'wall_torch', 'end_rod') or 'copper_torch' in b or 'copper_wall_torch' in b: return 14
    if b in ('campfire', 'redstone_lamp') or 'copper_bulb' in b: return 15 if p.get('lit', 'true') == 'true' else 0
    if 'candle' in b: return 3 * int(p.get('candles', 1)) if p.get('lit') == 'true' else 0
    if b == 'amethyst_cluster': return 5
    if b == 'glow_lichen': return 7
    if b == 'pensieve': return 9
    if b in ('cave_vines', 'cave_vines_plant'): return 14 if p.get('berries') == 'true' else 0
    return 0
def spread(level, opaque, n=15):
    L = level.astype(np.int8)
    for _ in range(n):
        M = L.copy()
        for ax in range(3):
            s0, s1 = [slice(None)] * 3, [slice(None)] * 3; s0[ax], s1[ax] = slice(1, None), slice(None, -1); s0, s1 = tuple(s0), tuple(s1)
            np.maximum(M[s0], L[s1] - 1, out=M[s0]); np.maximum(M[s1], L[s0] - 1, out=M[s1])
        M[opaque] = level[opaque]; L = np.maximum(M, 0)
    return L


class Scene:
    def __init__(s, A, states):
        s.A = A.astype(np.int32); st = list(states)
        st += ['stone', 'dirt', 'grass_block[snowy=false]']; k = len(st)
        V = s.A == 0
        ys = np.arange(s.A.shape[1]) + Y0
        for a, b, i in ((0, 59, k - 3), (60, 62, k - 2), (63, 63, k - 1)): m = (ys >= a) & (ys <= b); s.A[:, m, :] = np.where(V[:, m, :], i, s.A[:, m, :])
        used = set(np.unique(s.A).tolist()); sh = [shape(x) if i in used else [] for i, x in enumerate(st)]; full = np.array([is_full(split(x)[0].split(':')[-1]) and len(h) > 0 for x, h in zip(st, sh)])
        # models larger than their block: the cells they reach into get the same boxes, moved, on top of what is there
        more = {}
        for i, h in enumerate(sh):
            if not h or not st[i].startswith('hogwarts_saga'): continue
            lo_, hi_ = np.full(3, 0), np.full(3, 0)
            for q in h:
                if q[0] is None: continue
                a, b = np.array(q[0], float) / 16, np.array(q[1], float) / 16
                if len(q) > 3: c = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); c = (c - q[4]) @ q[3]; a, b = c.min(0), c.max(0)
                lo_ = np.minimum(lo_, np.floor(a + .01)); hi_ = np.maximum(hi_, np.ceil(b - .01) - 1)
            offs = [(x, y, z) for x in range(int(lo_[0]), int(hi_[0]) + 1) for y in range(int(lo_[1]), int(hi_[1]) + 1) for z in range(int(lo_[2]), int(hi_[2]) + 1) if (x, y, z) != (0, 0, 0)]
            if offs:
                for c in np.argwhere(s.A == i).tolist():
                    for o in offs:
                        t = (c[0] + o[0], c[1] + o[1], c[2] + o[2])
                        if all(0 <= t[k_] < s.A.shape[k_] for k_ in range(3)) and not full[s.A[t]]: more.setdefault(t, []).append((i, o))
        combo = {}
        for t, g in more.items():
            k_ = (int(s.A[t]), tuple(sorted(g)))
            if k_ not in combo:
                h = list(sh[k_[0]])
                for i, o in k_[1]:
                    o = np.array(o, float)
                    for q in sh[i]:
                        if q[0] is not None: h.append((*[tuple(np.array(v, float) - o * 16) for v in q[:2]], q[2], *((q[3], q[4] + q[3] @ o - o, q[5]) if len(q) > 3 else ())))
                combo[k_] = len(st); st.append(st[k_[0]]); sh.append(h)
            s.A[t] = combo[k_]
        s.st = st; full = np.concatenate([full, np.zeros(len(st) - len(full), bool)])
        see = np.array([bool(re.search(r'glass|leaves|ice$|enchanted_ceiling|spawner|grate', x)) for x in st]); s.opaque = (full & ~see)
        nb = max([sum(1 for q in h if q[0] is not None) for h in sh] + [1]); s.box = np.full((len(st), nb, 6), 99.0, np.float32); s.bt = np.full((len(st), nb, 6), -1, np.int32); s.cross = np.full((len(st), 3), -1, np.float32); s.M = np.zeros((len(st), nb, 3, 3), np.float32); s.M[:] = np.eye(3); s.Mc = np.zeros((len(st), nb, 3), np.float32); s.Nf = np.tile(np.arange(6, dtype=np.int8), (len(st), nb, 1)); s.tilted = np.zeros((len(st), nb), bool)
        for i, h in enumerate(sh):
            j = 0
            for q in h:
                if q[0] is None: s.cross[i] = (q[3], q[1], q[2]); continue
                s.box[i, j] = [*[v / 16 for v in q[0]], *[v / 16 for v in q[1]]]; s.bt[i, j] = q[2]
                if len(q) > 3: s.M[i, j], s.Mc[i, j], s.Nf[i, j], s.tilted[i, j] = q[3], q[4], q[5], True
                j += 1
        s.nb = np.array([sum(1 for q in h if q[0] is not None) for h in sh]); s.solid = np.array([len(h) > 0 for h in sh])
        s.T = np.stack(TEX).astype(np.float32) / 255; lv = np.array([light_of(x) for x in st], np.int8); s.lv = lv
        op = s.opaque[s.A]; s.L = spread(lv[s.A], op)
        sky = np.where(np.cumprod(~s.solid[s.A][:, ::-1], 1)[:, ::-1], 15, 0).astype(np.int8); s.K = spread(sky, op)
        occ = op.astype(np.float32); s.O = (occ + np.roll(occ, 1, 0) + np.roll(occ, 1, 1) + np.roll(occ, 1, 2) + np.roll(occ, (1, 1), (0, 1)) + np.roll(occ, (1, 1), (0, 2)) + np.roll(occ, (1, 1), (1, 2)) + np.roll(occ, (1, 1, 1), (0, 1, 2))) / 8
        s.fields()
    def fields(s):
        e = s.solid[s.A]; D = np.where(e, 0, 1).astype(np.uint8); grow = e
        for k in range(2, 12):
            g = grow
            for ax in range(3): g = g | np.roll(g, 1, ax) | np.roll(g, -1, ax)
            D[(~g)] = k; grow = g
        s.D = D
    def java(s):
        """Starts Trace.java (many times faster); without a JDK the numpy version below does the same work."""
        import subprocess, tempfile
        f = ROOT / 'build/local.json'; home = os.environ.get('SAGA_JDK') or (json.loads(f.read_text('utf-8')).get('jdk') if f.exists() else None) or os.environ.get('JAVA_HOME')
        if not home: return None
        s.dir = Path(tempfile.mkdtemp(prefix='trace')); ns, nb = s.nb.shape[0], s.nb; k = np.arange(s.box.shape[1])[None] < nb[:, None]
        with open(s.dir / 'scene', 'wb') as g:
            for v in (np.array([*s.A.shape, ns, int(k.sum()), len(s.T)], '<i4'), s.A.astype('<u2'), s.D, np.r_[0, np.cumsum(nb)].astype('<i4'), s.box[k].astype('<f4'), s.bt[k].astype('<i4'), s.M[k].astype('<f4'), s.Mc[k].astype('<f4'), s.cross.astype('<f4'), s.Nf[k].astype(np.int8), s.tilted[k].astype(np.int8), (s.T * 255).round().astype(np.uint8)): g.write(np.ascontiguousarray(v).tobytes())
        s.p = subprocess.Popen([str(Path(home) / 'bin/java'), '-Xmx1500M', str(Path(__file__).parent / 'Trace.java'), str(s.dir / 'scene')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        if s.p.stdout.readline().strip() != 'ready': return None
        import atexit, shutil; atexit.register(lambda: (s.p.kill(), s.p.wait(), shutil.rmtree(s.dir, ignore_errors=True))); return s.p
    def march(s, o, d, tmax=700.0, any_=False, lo=None, hi=None):
        if not hasattr(s, 'jvm'): s.jvm = s.java()
        if s.jvm and len(o):
            lo = np.zeros(3) if lo is None else lo; hi = np.array(s.A.shape) if hi is None else hi
            with open(s.dir / 'in', 'wb') as g: g.write(np.array([len(o), int(any_)], '<i4').tobytes() + np.array([tmax, *lo, *hi], '<f4').tobytes() + np.ascontiguousarray(o, '<f4').tobytes() + np.ascontiguousarray(d, '<f4').tobytes())
            s.p.stdin.write(f"{s.dir / 'in'}|{s.dir / 'out'}\n"); s.p.stdin.flush()
            if s.p.stdout.readline().strip() == 'done': r = np.fromfile(s.dir / 'out', np.dtype([('t', '<f4'), ('f', '<i4'), ('i', '<i4'), ('c', '<f4', 3)])); return r['t'], r['f'].astype(np.int8), r['i'], r['c'].copy()
            raise SystemExit('Trace.java stopped')
        n = len(o); T = np.full(n, np.inf, np.float32); F = np.zeros(n, np.int8); X = np.full(n, -1, np.int32); UV = np.zeros((n, 2), np.float32); tint = np.ones((n, 3), np.float32); ID = np.zeros(n, np.int32)
        lo = np.zeros(3) if lo is None else lo; hi = np.array(s.A.shape) if hi is None else hi
        d = np.where(np.abs(d) < 1e-6, 1e-6, d); inv = 1 / d; a, b = (lo - o) * inv, (hi - o) * inv
        t0 = np.maximum(np.minimum(a, b).max(1), 0) + 1e-3; t1 = np.minimum(np.maximum(a, b).min(1), tmax); ix = np.flatnonzero(t0 < t1); t = t0[ix]; last = np.full(n, -1, np.int32); past = np.full(n, -1.0, np.float32)
        for _ in range(900):
            if not len(ix): break
            oo, dd, iv = o[ix], d[ix], inv[ix]; p = oo + dd * t[:, None]; c = np.floor(p).astype(np.int32); c = np.clip(c, 0, np.array(s.A.shape) - 1)
            k = s.A[c[:, 0], c[:, 1], c[:, 2]]; D = s.D[c[:, 0], c[:, 1], c[:, 2]]
            tn = (((c + (dd > 0)) - oo) * iv).min(1) + 1e-3; tn = np.where(D > 1, np.maximum(tn, t + D - 1.0), tn); done = np.zeros(len(ix), bool)
            j = np.flatnonzero(D == 0)
            if len(j):
                kk = k[j]; best = np.full(len(j), np.inf, np.float32); bf = np.zeros(len(j), np.int8); btx = np.full(len(j), -1, np.int32); uv = np.zeros((len(j), 2), np.float32); al = np.ones(len(j), np.float32); col = np.ones((len(j), 3), np.float32)
                rel = oo[j] - c[j]
                for q in range(s.nb[kk].max() if len(kk) else 0):
                    w = np.flatnonzero(s.nb[kk] > q); B = s.box[kk[w], q]; r, dv, v = rel[w], dd[j[w]], iv[j[w]]; tl = s.tilted[kk[w], q]
                    if tl.any(): Mx = s.M[kk[w][tl], q]; r, dv, v = r.copy(), dv.copy(), v.copy(); r[tl] = np.einsum('nij,nj->ni', Mx, r[tl]) + s.Mc[kk[w][tl], q]; dv[tl] = np.einsum('nij,nj->ni', Mx, dv[tl]); dv = np.where(np.abs(dv) < 1e-6, 1e-6, dv); v = 1 / dv
                    ta, tb = (B[:, :3] - r) * v, (B[:, 3:] - r) * v; near, far = np.minimum(ta, tb), np.maximum(ta, tb); ax = near.argmax(1); tt = near.max(1); fx = ax * 2 + (dv[np.arange(len(w)), ax] < 0)
                    ok = (tt <= far.min(1) + 1e-5) & (tt > t[j[w]] - 0.02 if _ else tt > -9) & (tt > past[ix[j[w]]]) & (tt < best[w]) & (tt > 0) & (tt < tn[j[w]] + .02); g = s.bt[kk[w], q, fx]; ok &= g >= 0
                    h = (r + dv * tt[:, None] - B[:, :3]) / np.maximum(B[:, 3:] - B[:, :3], 1e-4); h = np.clip(h, 0, .9999); u = np.where(ax == 0, h[:, 2], h[:, 0]); u = np.where((fx == 4) | (fx == 1), .9999 - u, u); vv = np.where(ax == 1, h[:, 2], 1 - h[:, 1]); px = s.T[g, (np.clip(vv, 0, .9999) * 32).astype(int), (u * 32).astype(int)]; ok &= px[:, 3] > .1
                    z = w[ok]; best[z], bf[z], btx[z], col[z], al[z] = tt[ok], s.Nf[kk[w[ok]], q, fx[ok]], g[ok], px[ok, :3], px[ok, 3]
                for sg in (0, 1):
                    w = np.flatnonzero(s.cross[kk, 0] >= 0)
                    if not len(w): break
                    r, dv = rel[w], dd[j[w]]; den = dv[:, 0] + (dv[:, 2] if sg else -dv[:, 2]); den = np.where(abs(den) < 1e-6, 1e-6, den); tt = ((1 if sg else 0) - (r[:, 0] + (r[:, 2] if sg else -r[:, 2]))) / den; h = r + dv * tt[:, None]; g = s.cross[kk[w], 0].astype(int)
                    ok = ((h >= 0) & (h < 1)).all(1) & (tt < best[w]) & (tt > 0) & (tt > past[ix[j[w]]]); h = np.clip(h, 0, .9999); px = s.T[g, ((1 - h[:, 1]).clip(0, .9999) * 32).astype(int), (h[:, 0] * 32).astype(int)]; ok &= px[:, 3] > .3
                    z = w[ok]; best[z], bf[z], btx[z], col[z], al[z] = tt[ok], 3, g[ok], px[ok, :3], 1
                hit = np.isfinite(best); clear = hit & (al < .95)
                if any_: past[ix[j[clear]]] = best[clear] + .0015; hit &= ~clear
                else:
                    m = ix[j[clear]]; new = last[m] != btx[clear]; f = (1 - al[clear][:, None]) + al[clear][:, None] * col[clear]; tint[m] *= np.where(new[:, None], f * .92, 1); last[m] = btx[clear]; hit &= ~clear; past[m] = best[clear] + .0015; again = j[clear]; ta_ = best[clear] + .001
                m = ix[j[hit]]; T[m], F[m], X[m], ID[m] = best[hit], bf[hit], btx[hit], kk[hit]; UV_c = col[hit]; tint[m] *= UV_c if not any_ else 1; done[j[hit]] = True
            t = tn.copy()
            if not any_ and len(j) and clear.any(): t[again] = np.minimum(ta_, tn[again] - 1e-4)
            keep = ~done & (t < t1[ix]); ix, t = ix[keep], t[keep]
        return T, F, ID, tint
    def trilin(s, V, p):
        p = np.clip(p - .5, 0, np.array(V.shape) - 1.01); i = np.floor(p).astype(int); f = p - i; r = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): r = r + V[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
        return r
    def shoot(s, eye, yaw, pitch, fov=70, size=(960, 600), mode='day', ortho=None, clip=None, black=False):
        """Minecraft angles: yaw 0 = south, 180 = north; pitch down is positive."""
        w, h = size; y, p = np.radians(yaw), np.radians(pitch); f = np.array([-np.sin(y) * np.cos(p), -np.sin(p), np.cos(y) * np.cos(p)]); r = np.array([-np.cos(y), 0, -np.sin(y)]); u = np.cross(r, f)
        px, py = np.meshgrid((np.arange(w) + .5) / h * 2 - w / h, 1 - (np.arange(h) + .5) / h * 2); e = np.array(eye, float) - (X0, Y0, Z0); px, py = px.ravel()[:, None], py.ravel()[:, None]
        if ortho: o = e + r * px * ortho + u * py * ortho; d = np.repeat(f[None], w * h, 0)
        else: k = np.tan(np.radians(fov) / 2); d = f + r * px * k + u * py * k; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.repeat(e[None], w * h, 0)
        o, d = o.astype(np.float32), d.astype(np.float32); lo = hi = None
        if clip: lo, hi = np.array(clip[0], float) - (X0, Y0, Z0), np.array(clip[1], float) - (X0, Y0, Z0)
        T, F, ID, C = s.march(o, d, lo=lo, hi=hi); hit = np.isfinite(T); up = d[:, 1:2]
        sky = {'day': ((150, 190, 235), (222, 232, 238)), 'dusk': ((38, 44, 92), (236, 150, 110)), 'night': ((10, 13, 34), (34, 42, 80)), 'in': ((14, 18, 40), (14, 18, 40)), 'cut': ((205, 218, 230), (225, 230, 235))}[mode]
        g = np.clip(up * 1.6 + .25, 0, 1); img = (np.array(sky[0]) * g + np.array(sky[1]) * (1 - g)) / 255
        if black: return Image.fromarray(np.where(hit[:, None], 0, 255).astype(np.uint8).repeat(3, 1).reshape(h, w, 3))
        P = o[hit] + d[hit] * T[hit][:, None]; nm = np.array([[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]], np.float32)[F[hit]]; q = P + nm * .55
        cell = np.clip(np.floor(P + nm * .5).astype(int), 0, np.array(s.A.shape) - 1); K = s.trilin(s.K, q) / 15; L = s.trilin(s.L, q) / 15; ao = 1 - .75 * np.clip(s.trilin(s.O, q + .5) - .5 * 0, 0, 1)
        sun = np.array({'day': (.55, .72, .5), 'dusk': (-.75, .3, .45)}.get(mode, (-.4, .7, .5))); sun /= np.linalg.norm(sun); nl = np.clip(nm @ sun, 0, 1)
        sc, ac, bl = {'day': ((1.05, .98, .85), (.52, .58, .68), .55), 'dusk': ((.62, .36, .24), (.24, .25, .40), 1.1), 'night': ((.13, .16, .27), (.12, .14, .25), 1.15), 'in': ((.0, .0, .0), (.30, .31, .38), 1.0), 'cut': ((.35, .33, .3), (.62, .64, .72), .7)}[mode]
        sh = np.zeros(len(P), np.float32)
        if mode != 'in':
            m = nl > 0; t2, *_ = s.march((P[m] + nm[m] * .02).astype(np.float32), np.repeat(sun[None], m.sum(), 0).astype(np.float32), any_=True); sh[m] = ~np.isfinite(t2)
        face = np.array([.86, .86, .62, 1.0, .93, .93])[F[hit]]; lamp = L ** 1.6
        lit = np.array(ac) * (np.maximum(K, .12 if mode not in ('in', 'cut') else .3 if mode == 'in' else .8) * ao * face)[:, None] + np.array(sc) * (nl * sh)[:, None] + np.array([1.0, .80, .55]) * (bl * lamp * (.55 + .45 * ao) * (.8 + .2 * face))[:, None]
        em = s.lv[ID[hit]] > 8; lit[em] = np.maximum(lit[em], 1.15); col = C[hit] * lit
        if not ortho and mode != 'in': fog = np.clip((T[hit] - 120) / 500, 0, .5)[:, None]; col = col * (1 - fog) + np.array(sky[1]) / 255 * fog
        img = np.broadcast_to(img, (w * h, 3)).copy(); img[~hit] *= np.where(C[~hit] < 1, C[~hit], 1); img[hit] = col; img = np.clip(img, 0, 1.0)
        return Image.fromarray((img.reshape(h, w, 3) * 255).astype(np.uint8))
