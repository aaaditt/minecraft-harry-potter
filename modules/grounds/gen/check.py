"""Walks the generated world: every anchor and marker must be standable, lit and reachable on foot from the gate."""
import json, re
from kit import *

SEALED = {'diagon': (0, 12, 234)}                                  # sets that are reached by story travel; start point inside
GATE = (0, 64, 125)
ROOMS = {'diagon': (0, 12, 222), 'yard': (0, 12, 236), 'pillar': (86, 12, 231), 'train': (62, 12, 206), 'white': (90, 12, 327), 'memory': (140, 12, 330), 'vault': (46, 58, 313)}


def classes(w):
    """0 passable, 1 full block, 2 fence or wall, 3 water, 4 ladder"""
    out = np.zeros(len(w.names), np.uint8)
    for i, s in enumerate(w.names):
        b = s.split('[')[0]
        if b in ('', 'air'): continue
        o = own(s)
        if b.startswith('hogwarts_saga:') and b != 'hogwarts_saga:train_window':
            if not o: print('unknown prop', s); continue
            r, p = o; k = int(p.get('variant', 0)); out[i] = 0 if r.get('kind') == 'door' or r.get('high', 0) <= 1 or r.get('mask') and not r['mask'][k] else 2 if r['high'] >= 3 else 1; continue
        if b == 'barrier': out[i] = 2; continue
        if b == 'water': out[i] = 3
        elif b in ('ladder', 'vine') : out[i] = 4
        elif b.endswith(('_fence', '_wall')): out[i] = 2
        elif b.endswith('_fence_gate'): out[i] = 0
        elif b.endswith('_trapdoor'): out[i] = 0
        elif b in SOFT or b.endswith(THIN) or b in ('snow',): out[i] = 0
        else: out[i] = 1
    return out


def walk(w, start, C, limit=None):
    """Breadth first over feet cells; returns a boolean grid."""
    a = C[w.a]; ground = w.a == 0; a[:64 - Y0][ground[:64 - Y0]] = 1
    seen = np.zeros(a.shape, bool); x, y, z = start; q = np.array([[y - Y0, z - Z0, x - X0]]); seen[tuple(q[0])] = True
    free = lambda y, z, x: (a[y, z, x] == 0) | (a[y, z, x] == 4)
    while len(q):
        nx = []
        y, z, x = q.T
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            Z, X = z + dz, x + dx; m = (Z > 0) & (Z < NZ - 1) & (X > 0) & (X < NX - 1); Y, Z, X = y[m], Z[m], X[m]
            level = free(Y, Z, X) & free(Y + 1, Z, X)
            for d in range(0, 4):                                     # same height or a drop of up to 3
                f = Y - d; ok = level & (f > 1)
                for k in range(1, d + 1): ok &= free(Y - k, Z, X)
                st = ok & ((a[f - 1, Z, X] == 1) | (a[f - 1, Z, X] == 2) | (a[f, Z, X] == 4) | (a[f - 1, Z, X] == 4)); nx.append(np.stack([f[st], Z[st], X[st]], 1))
            up = ~free(Y, Z, X) & (a[Y, Z, X] == 1) & free(Y + 1, Z, X) & free(Y + 2, Z, X) & free(y[m] + 2, z[m], x[m]); nx.append(np.stack([Y[up] + 1, Z[up], X[up]], 1))
        lad = (a[y, z, x] == 4) | (a[y - 1, z, x] == 4)
        for d in (1, -1): Y = y[lad] + d; Z, X = z[lad], x[lad]; ok = free(Y, Z, X) & ((a[Y, Z, X] == 4) | (a[np.maximum(Y - 1, 0), Z, X] == 4) | (a[np.maximum(Y - 1, 0), Z, X] == 1)); nx.append(np.stack([Y[ok], Z[ok], X[ok]], 1))
        q = np.concatenate(nx); q = q[~seen[tuple(q.T)]]
        if len(q): q = np.unique(q, axis=0); seen[tuple(q.T)] = True
    return seen


EMIT = {'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14, 'campfire': 15, 'sea_lantern': 15, 'glowstone': 15, 'shroomlight': 15, 'jack_o_lantern': 15, 'light': 15, 'end_rod': 14, 'magma_block': 3, 'fire': 15, 'blast_furnace': 13}


def light(w):
    """Block light as the game spreads it, good enough for a check."""
    em = np.zeros(len(w.names), np.uint8); op = np.zeros(len(w.names), bool)
    for i, s in enumerate(w.names):
        b = s.split('[')[0]; p = dict(x.split('=') for x in s[:-1].split('[')[1].split(',')) if '[' in s else {}
        o = own(s)
        if o: r = o[0]; g = r.get('glow'); em[i] = 0 if p.get('lit') == 'false' else g[int(p.get('variant', 0))] if g else r.get('light') or 0; continue
        em[i] = 0 if p.get('lit') == 'false' else int(p['level']) if b == 'light' else EMIT.get(b, 0) or (3 * int(p.get('candles', 1)) if b.endswith('candle') and p.get('lit') == 'true' else 0)
        op[i] = bool(b) and b != 'barrier' and b not in SOFT and not b.endswith(THIN) and not b.endswith(('_fence', '_wall', '_pane', '_stairs', '_slab', '_leaves', '_gate', 'glass')) and b not in ('campfire', 'iron_bars', 'snow', 'cauldron', 'water_cauldron', 'chest', 'sea_lantern', 'glowstone', 'shroomlight')
    L = em[w.a].copy(); O = op[w.a]; O[:64 - Y0] |= w.a[:64 - Y0] == 0
    for lv in range(15, 1, -1):
        y, z, x = np.nonzero(L == lv)
        for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            Y, Z, X = y + dy, z + dz, x + dx; m = (Y >= 0) & (Y < NY) & (Z >= 0) & (Z < NZ) & (X >= 0) & (X < NX); Y, Z, X = Y[m], Z[m], X[m]
            k = ~O[Y, Z, X] & (L[Y, Z, X] < lv - 1); L[Y[k], Z[k], X[k]] = lv - 1
    return L


def anchors():
    t = (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text('utf-8')
    return {n.lower(): (int(x), int(y), int(z), int(r)) for n, x, y, z, r in re.findall(r'(\w+)\("grounds", (-?\d+), (-?\d+), (-?\d+), -?\d+, (\d+)', t)}


# markers that are points in the air, in water, on a wall or inside a block on purpose
LOOSE = re.compile(r'^(path\.(crossing|flying)|view\.|quidditch\.hoops|story\.(hostages|street_lamps|braziers|train\.mirror|brick_wall\.(opening|bricks)|relic_cup\.pedestal|memory\.corners|boathouse\.basin|kings_cross\.bench|wand_counter\.shelves)|lamp|boss\.nagini\.hole|boss\.dragon\.chain|grounds\.graveyard\.cauldron|secret\.lake_grotto|grounds\.dive|hogsmeade\.(gringotts|brooms|scrolls|ollivander)|diagon\.gringotts$)')


def run(w, land):
    C = classes(w); a = w.a; bad = []; info = []
    reach = walk(w, GATE, C); L = light(w); rooms = {k: walk(w, p, C) for k, p in ROOMS.items()}
    def state(p):
        x, y, z = p; i = (y - Y0, z - Z0, x - X0); c = lambda dy: 1 if a[i[0] + dy, i[1], i[2]] == 0 and y + dy <= 63 else C[a[i[0] + dy, i[1], i[2]]]
        e = []
        if c(-1) != 1: e.append('no floor')
        if any(c(d) not in (0, 4) for d in (0, 1)): e.append('blocked')
        if c(2) not in (0, 4): e.append('low')
        return e, i
    for n, (x, y, z, r) in anchors().items():
        e, i = state((x, y, z)); lit_ = int(L[i])
        if n == 'diagon': ok = rooms['diagon'][i]; e += [] if ok else ['not reachable inside the set']; how = 'inside the sealed set'
        else: ok = reach[i]; e += [] if ok else ['NOT REACHABLE']; how = 'from the gate'
        if lit_ < 8: e.append(f'light {lit_}')
        info.append(f'anchor {n:10} {x} {y} {z}: light {lit_}, {"reachable " + how if ok else "-"}{" PROBLEM " + ", ".join(e) if e else ""}')
        if e: bad.append(f'anchor {n}: {e}')
    sealed = []
    for n, pts in sorted(w.markers.items()):
        if LOOSE.match(n): continue
        for k, p in enumerate(pts):
            e, i = state(p); e = [q for q in e if q != 'low']
            if not reach[i]:
                room = next((q for q, m in rooms.items() if m[i]), None)
                foreign = n in ('story.umbridge_run',) and land.foreign[i[1], i[2]]
                if room: sealed.append(f'{n} ({room})')
                elif not foreign: e.append('not reachable')
            if e: bad.append(f'marker {n}[{k}] {p}: {", ".join(e)}')
    for p in w.markers['boss.nagini.hole']:                                     # the snake needs its holes and the first two steps into the room
        mx, my, mz = w.markers['boss.nagini'][0]; L_ = math.hypot(mx - p[0], mz - p[2])
        for q in (1.5, 2.5):
            x, z = int(round(p[0] + (mx - p[0]) * q / L_)), int(round(p[2] + (mz - p[2]) * q / L_))
            if C[a[my - Y0, z - Z0, x - X0]] in (1, 2): bad.append(f'boss.nagini.hole {p}: {w.get(x, my, z)} stands before it')
    swim = C.copy(); swim[C == 3] = 4; wet = walk(w, GATE, swim)                # the grotto and the lake floor are reached by swimming
    for n in ('secret.lake_grotto', 'story.hostages', 'story.boathouse.basin'):
        for x, y, z in w.markers[n]:
            if not wet[y - Y0, z - Z0, x - X0]: bad.append(f'{n} {x, y, z}: cannot be reached by swimming')
    x, y, z = w.markers['story.hostages'][0]; info.append(f'lake: {63 - y} blocks of water above the hostages')
    # light along the paths
    dark = tot = 0
    for name, s in land.lines.items():
        for x, z in s[::2]:
            i = (land.h[int(round(z)) - Z0, int(round(x)) - X0] + 1 - Y0, int(round(z)) - Z0, int(round(x)) - X0)
            if land.foreign[i[1:]]: continue
            if C[a[i]] == 1: continue                                   # the line runs under a building
            tot += 1; dark += L[i] < 8
    want = [m['id'] for m in json.loads((ROOT / 'design/markers.json').read_text('utf-8')) if m['owner'] == 'grounds']
    want += ['secret.' + s['id'] for s in json.loads((ROOT / 'design/secrets.json').read_text('utf-8')) if s.get('owner') == 'grounds']
    miss = [m for m in want if m not in w.markers]
    print('\n'.join(info)); print(f'paths: {tot} points, {dark} below light 8 ({100 * dark / tot:.1f}%)'); print('inside sealed sets:', ', '.join(dict.fromkeys(sealed)))
    print('missing markers:', miss or 'none'); print('\n'.join(['PROBLEMS:', *bad]) if bad else 'no problems')
    w.reach, w.light = reach, L
    return not bad and not miss


FALLS = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel', 'anvil', 'dragon_egg')


def integrity(w, land):
    """Things that would look wrong or change by themselves once the game runs: loose water, falling sand, lamps without a hook, half doors, blocks on other modules' ground."""
    a = w.a; N = len(w.names); base = [s.split('[')[0] for s in w.names]; prop = [dict(x.split('=') for x in s[:-1].split('[')[1].split(',')) if '[' in s else {} for s in w.names]
    ar = lambda f: np.array([f(i) for i in range(N)], bool); out = {}
    ys = np.arange(NY)[:, None, None] + Y0; stone = (a == 0) & (ys <= 63); void = (a == 0) & (ys > 63)
    empty = ar(lambda i: base[i] in ('air', 'light', 'cobweb', 'lantern', 'iron_chain', 'ladder', 'torch') or base[i].endswith(('_carpet', '_sign', 'candle')) and base[i] != '')[a] | void
    wet = ar(lambda i: base[i] in ('water', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass'))[a]
    def at(m, dy, dz, dx): return np.roll(m, (-dy, -dz, -dx), (0, 1, 2))                            # value of the neighbour, seen from the cell
    def tell(name, m): out[name] = [tuple(int(v) for v in (x + X0, y + Y0, z + Z0)) for y, z, x in np.argwhere(m)]
    tell('water that would flow', wet & (at(empty, -1, 0, 0) | at(empty, 0, 1, 0) | at(empty, 0, -1, 0) | at(empty, 0, 0, 1) | at(empty, 0, 0, -1)))
    tell('would fall', ar(lambda i: base[i] in FALLS or base[i].endswith('_powder'))[a] & (at(empty, -1, 0, 0) | at(wet, -1, 0, 0)))
    hang = ar(lambda i: base[i].endswith('lantern') and base[i] not in ('sea_lantern', 'jack_o_lantern') and prop[i].get('hanging') == 'true')[a]; stand = ar(lambda i: base[i].endswith('lantern') and base[i] not in ('sea_lantern', 'jack_o_lantern') and prop[i].get('hanging') != 'true')[a]
    loose = ar(lambda i: base[i] in ('air', 'light', 'water', 'snow') or base[i].endswith('_carpet'))[a] | void
    tell('lantern without a hook', hang & at(loose, 1, 0, 0)); tell('lantern on nothing', stand & at(loose, -1, 0, 0))
    ground = ar(lambda i: base[i] in ('short_grass', 'tall_grass', 'fern', 'bush', 'poppy', 'dandelion', 'oxeye_daisy', 'cornflower', 'allium', 'azure_bluet', 'snow', 'sugar_cane', 'dead_bush', 'candle') or base[i].endswith(('_carpet', '_pressure_plate', 'candle', '_door')))[a]
    tell('plant, snow, door or carpet on nothing', ground & at(loose, -1, 0, 0) & ~at(ar(lambda i: base[i] == 'snow')[a], -1, 0, 0))
    for d, (dx, dz) in DIRS.items(): tell(f'wall thing facing {d} on nothing', ar(lambda i: ('wall_sign' in base[i] or 'wall_torch' in base[i] or base[i] == 'ladder') and prop[i].get('facing') == d)[a] & at(loose, 0, -dz, -dx))
    lo, up = ar(lambda i: base[i].endswith('_door') and prop[i].get('half') == 'lower')[a], ar(lambda i: base[i].endswith('_door') and prop[i].get('half') == 'upper')[a]
    tell('half a door', (lo & ~at(up, 1, 0, 0)) | (up & ~at(lo, -1, 0, 0)))
    tell('blocks on ground of other modules', (a != 0) & land.foreign[None])
    e = land.castle ^ (np.pad(land.castle, 1)[2:, 1:-1] | np.pad(land.castle, 1)[:-2, 1:-1] | np.pad(land.castle, 1)[1:-1, 2:] | np.pad(land.castle, 1)[1:-1, :-2] | land.castle)
    ze, xe = np.nonzero(e); out['castle edge not at y 63'] = [(int(x + X0), int(land.h[z, x]), int(z + Z0)) for z, x in zip(ze, xe) if land.h[z, x] != 63 or land.sd[z, x] > 0]
    leaf = ar(lambda i: base[i].endswith('_leaves'))[a]; held = ~leaf & ~loose & ~wet; on = np.zeros_like(leaf); grow = held
    for _ in range(14):                                            # a crown hangs on its trunk, leaf by leaf, corners count
        m = grow.copy()
        for ax in range(3): m |= np.roll(m, 1, ax) | np.roll(m, -1, ax)
        new = on | (m & leaf)
        if (new == on).all(): break
        on = new; grow = on
    tell('leaves that hang on nothing', leaf & ~on)
    for k, v in out.items(): print(f'{len(v):5} {k}', v[:8] if v else '')
    return out
