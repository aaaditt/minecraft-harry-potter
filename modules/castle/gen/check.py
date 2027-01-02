"""Walks the finished castle like a player: flood fill from the arrival anchor, then tests every anchor and marker.

  python check.py snapshot.npz [--anchors-only]
Feet heights are in half blocks. A step is at most one block up or down (so every way works in both directions); 1.8 of head room is needed,
and room to jump where a step is higher than 0.6. Doors open, ladders and water can be climbed. Nothing is broken, placed or flown over.
"""
import re, sys
from collections import deque
import numpy as np
from kit import PROPS, X0, Y0, Z0, ROOT, split, is_full
from render import spread, light_of
SOFT = re.compile(r'^(void|air|water|light|ladder|tripwire_hook|short_grass|fern|cobweb|kelp|kelp_plant|vine|lily_of_the_valley|cornflower|allium|oxeye_daisy|azure_bluet|blue_orchid|poppy|dandelion|torch|wall_torch|soul_wall_torch|sweet_berry_bush|cave_vines|cave_vines_plant|pink_petals|torchflower|amethyst_cluster)$|_(carpet|door|tulip|sign|banner|leaf|torch)$')
class Walk:
    def __init__(s, path):
        import json
        d = np.load(path); s.A = d['A'].copy(); st = [str(x) for x in d['states']] + ['stone', 'dirt', 'grass_block']; k = len(st); s.marks = json.loads(str(d['marks'])); V = s.A == 0; ys = np.arange(s.A.shape[1]) + Y0
        for a, b, i in ((0, 59, k - 3), (60, 62, k - 2), (63, 63, k - 1)): m = (ys >= a) & (ys <= b); s.A[:, m, :] = np.where(V[:, m, :], i, s.A[:, m, :])
        s.st = st; n = len(st); top = np.full(n, 2, np.int8); bot = np.zeros(n, np.int8); s.climb = np.zeros(n, bool)      # solid part of a cell in half blocks: bot..top; top 0 = nothing
        for i, q in enumerate(st):
            b, p = split(q); own = b.startswith('hogwarts_saga:'); b = b.split(':')[-1]
            if SOFT.search(b) or b in ('floating_candle', 'portrait', 'house_door') or b.startswith('house_banner'): top[i] = 0
            elif b.endswith('_slab') and p['type'] != 'double': top[i], bot[i] = (1, 0) if p['type'] == 'bottom' else (2, 1)
            elif b.endswith('trapdoor'): top[i] = 0 if p.get('open') == 'true' or p.get('half') == 'top' else 1
            elif b in ('chest', 'pensieve', 'school_trunk') or b.endswith(('_bed', '_wall', '_fence')) or b in ('campfire',): top[i] = 3 if b.endswith(('_wall', '_fence')) else 2
            if own and b in PROPS: top[i], bot[i] = PROPS[b]['high'], 0
            if b in ('ladder', 'water', 'kelp', 'kelp_plant') or (b.endswith('trapdoor') and p.get('half') == 'top'): s.climb[i] = True
            if b == 'magma_block' or b == 'campfire': top[i] = 3                                                            # never stand here
            if b in ('iron_door',): top[i] = 2
        s.top, s.bot = top, bot
        s.stairs = {i: split(q)[1] for i, q in enumerate(st) if q.split('[')[0].endswith('_stairs')}
    def cell(s, x, y, z): return s.A[x - X0, y - Y0, z - Z0]
    def floors(s, x, z):
        """Every height (half blocks) at which a player can stand in this column."""
        col = s.A[x - X0, :, z - Z0]; t, b = s.top[col].astype(int), s.bot[col].astype(int); out = []
        solid = np.zeros(len(col) * 2 + 8, bool)
        for y in np.flatnonzero(t): lo, hi = y * 2 + b[y], y * 2 + t[y]; solid[lo:hi] = True
        cl = s.climb[col]
        for h in range(2, len(col) * 2):
            if not solid[h:h + 4].any() and (solid[h - 1] or (h % 2 == 0 and cl[h // 2]) or (h % 2 == 0 and cl[h // 2 - 1])):
                if solid[h - 1] and t[(h - 1) // 2] == 3 and (h % 2): continue
                out.append(h + Y0 * 2)
        for y in range(1, len(col) - 3):                                       # stairs: the low half can be stood on too, needed only for lookups
            pass
        return out, solid
    def run(s, start):
        nx, _, nz = s.A.shape; s.F, s.Sol = {}, {}
        def col(x, z):
            if (x, z) not in s.F:
                if not (X0 <= x < X0 + nx and Z0 <= z < Z0 + nz): s.F[x, z], s.Sol[x, z] = [], None
                else: s.F[x, z], s.Sol[x, z] = s.floors(x, z)
            return s.F[x, z]
        col(start[0], start[2]); st = (start[0], start[1] * 2, start[2])
        if st[1] not in s.F[start[0], start[2]]: raise SystemExit(f'cannot stand at the start {start}')
        prev, q = {st: None}, deque([st])
        while q:
            x, h, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for g in col(x + dx, z + dz):
                    if abs(g - h) > 2 or (x + dx, g, z + dz) in prev: continue
                    lo, hi = (h, g) if g > h else (g, h); lx, lz = (x, z) if g > h else (x + dx, z + dz)
                    if s.Sol[lx, lz][lo - 2 * Y0:hi - 2 * Y0 + 4].any(): continue                                          # head room on the lower side
                    prev[x + dx, g, z + dz] = (x, h, z); q.append((x + dx, g, z + dz))
            for g in s.F[x, z]:
                if 0 < abs(g - h) <= 2 and (x, g, z) not in prev: prev[x, g, z] = (x, h, z); q.append((x, g, z))
        s.prev = prev; return prev
    def reach(s, x, y, z): return next(((x, h, z) for h in (y * 2, y * 2 + 1, y * 2 - 1) if (x, h, z) in s.prev), None)
    def steps(s, p):
        n = 0
        while s.prev[p]: p = s.prev[p]; n += 1
        return n
def anchors():
    t = (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text('utf-8')
    return {m[0].lower(): tuple(map(int, m[1:4])) for m in re.findall(r'(\w+)\("castle", (-?\d+), (-?\d+), (-?\d+)', t)}
# markers that are not places to stand: hanging things, faces of walls, water, points in the air
LOOK = re.compile(r'^(castle\.hourglass|castle\.mover|boss\.troll\.chandelier|boss\.basilisk\.(pool|statue)|story\.(portrait|taps|pensieve|bell|hat|goblet|decree|fountain|pipe_top|relic_diadem|troll_door|clue_page)|path\.flying\.circuit|lesson\.(charms\.board|transfiguration\.stand|potions\.shelves|astronomy\.orrery|potions\.cauldrons)|scroll\.|secret\.|lamp\.)')
def required():
    import json
    m = json.loads((ROOT / 'design/markers.json').read_text('utf-8')); s = json.loads((ROOT / 'design/secrets.json').read_text('utf-8'))
    rows = m if isinstance(m, list) else [dict(v, id=k) for k, v in m.items()]
    return [r.get('id') or r.get('name') or r.get('marker') for r in rows if r.get('owner') == 'castle'] + ['secret.' + r['id'] for r in s if r['owner'] == 'castle']
if __name__ == '__main__':
    w = Walk(sys.argv[1]); w.run((0, 81, 110)); bad = 0; print(len(w.prev), 'standing places reached')
    full = np.array([is_full(split(x)[0].split(':')[-1]) and not re.search('glass|leaves|ice$|grate|enchanted_ceiling', x) for x in w.st]); lv = np.array([light_of(x) for x in w.st], np.int8); L = spread(lv[w.A], full[w.A]); w.L = L
    sky = np.where(np.cumprod((w.top == 0)[w.A][:, ::-1], 1)[:, ::-1], 15, 0).astype(np.int8); w.K = spread(sky, full[w.A])
    for n, (x, y, z) in anchors().items():
        r = w.reach(x, y, z); air = all(w.top[w.cell(x, y + i, z)] == 0 for i in range(3)); l, k = int(L[x - X0, y - Y0, z - Z0]), int(w.K[x - X0, y - Y0, z - Z0]); ok = bool(r) and r[1] == y * 2 and air and l >= 8; bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {n:16} {x, y, z}  steps {w.steps(r) if r else '-'}  3 air {air}  lamp light {l}  sky {k}")
    if '--anchors-only' not in sys.argv:
        need = required(); miss = [m for m in need if m not in w.marks]; print('missing markers:', miss); bad += len(miss); far = []
        for n, pts in w.marks.items():
            for p in pts:
                if not w.reach(*p):
                    if LOOK.search(n):
                        if not any(w.reach(p[0] + a, p[1] + b, p[2] + c) for a in range(-4, 5) for b in range(-12, 3) for c in range(-4, 5)) and not n.startswith('path.flying'): far.append((n, p, 'nothing near'))
                    else: far.append((n, p, w.st[w.cell(*p)], 'on', w.st[w.cell(p[0], p[1] - 1, p[2])]))
        print(len(w.marks), 'markers,', len(far), 'not reachable'); [print('  ', *f) for f in far]; bad += len(far)
        dark = [(x, h // 2, z) for (x, h, z) in w.prev if L[x - X0, h // 2 - Y0, z - Z0] < 8 and w.K[x - X0, h // 2 - Y0, z - Z0] < 8]
        print(len(dark), 'reached places darker than 8 (lamp and sky)'); import collections
        for k, v in collections.Counter((x // 12 * 12, y // 10 * 10, z // 12 * 12) for x, y, z in dark).most_common(14): print('  ', k, v)
    print('RESULT', 'OK' if not bad else f'{bad} problems'); sys.exit(bool(bad))
