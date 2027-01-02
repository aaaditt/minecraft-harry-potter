"""Building parts of the castle: weathered walls, lancet windows, steep slate roofs, towers with cones, turrets, stairs and furniture."""
from math import pi, cos, sin, atan2
from kit import *

WALL, BASE, TOP, RIB = S('#wall'), S('#base'), S('#top'), S('#rib')          # resolved by weather() at the end
TRIM = S('polished_andesite')
SLATE = [('deepslate_tiles', .50), ('cracked_deepslate_tiles', .62), ('deepslate_bricks', .74), ('gray_concrete', .80), ('polished_blackstone_bricks', .90), ('polished_deepslate', 1.01)]
FLOOR = 'polished_tuff'
AMBER = 'ochre_froglight[axis=y]'
PLAIN = 'yellow_stained_glass'
def prop(x, y, z, b, face='north', v=None):
    """One of our own furniture blocks; face = the way its front looks."""
    n = PROPS[b]['n']; put(x, y, z, f'hogwarts_saga:{b}[facing={face}' + (f',variant={int(v or 0) % n}' if n > 1 else '') + ']')
def rnd(*c): return int(float(noise(777, *c)) * 9973)
WINS = []                                                            # glass of windows: (x, y, z, outward face, lit); finishing.py decides what it becomes
def pick(n, tab):
    """Array of numbers 0..1 -> block numbers by a cumulative table."""
    out = np.zeros(np.shape(n), np.uint16); lo = -1
    for b, hi in tab: m = (n > lo) & (n <= hi); out[m] = S(b); lo = hi
    return out
def slate(y, eave=None):
    """Slate in courses: colour changes in small patches along a course, darker towards the eaves."""
    n = .6 * noise(201, (GX + (y % 2) * 2) // 3, np.full(GX.shape, y // 2), (GZ + (y % 2)) // 3) + .4 * noise(202, GX, np.full(GX.shape, y), GZ)
    if eave is not None and y < eave + 3: n = n * .4 + .55
    return pick(np.clip(n * 1.25 - .12, 0, 1), SLATE)
def ang(cx, cz): return np.arctan2(GZ - cz, GX - cx)

def cover(m, h, mat=slate, hollow=True, slabs='deepslate_tile'):
    """Roof from a height field h (float) over mask m. mat(y) gives an array of blocks. Half steps become slabs."""
    hh = np.where(m, h, -99.0); low = hh.copy()
    for ax in (0, 1):
        for s in (1, -1): low = np.minimum(low, np.where(np.roll(m, s, ax), np.roll(hh, s, ax), 0))
    y0, y1 = int(np.floor(hh[m].min())), int(np.ceil(hh[m].max()))
    for y in range(y0, y1 + 1):
        c = m & (y <= np.floor(hh)); c &= (y > low - 2.2) if hollow else True
        L = A[:, y - Y0, :]; L[c] = mat(y)[c]
        s = m & (np.floor(hh) + 1 == y) & (hh - np.floor(hh) >= .5) & (L < 2); L[s] = S(slab(slabs))
def finial(x, y, z, kind='rod'):
    put(x, y + 1, z, 'deepslate_tile_wall'); put(x, y + 2, z, 'tuff_bricks'); put(x, y + 3, z, 'waxed_oxidized_lightning_rod[facing=up,powered=false,waterlogged=false]')
    if kind == 'vane':                                          # weathervane: a golden arrow
        put(x, y + 3, z, 'deepslate_tile_wall'); put(x, y + 4, z, 'gold_block')
        for dx in (-3, -2, -1, 1, 2, 3): put(x + dx, y + 4, z, 'iron_bars' if dx != 3 else 'gold_block')
        put(x, y + 5, z, 'waxed_oxidized_lightning_rod[facing=up,powered=false,waterlogged=false]')
def cone(cx, cz, R, base, tip, square=False, p=1.0, lucarnes=0, fin='rod'):
    """Steep slate cone with a bell-cast eave; square=True makes a pyramid."""
    H = tip - base; d = np.maximum(np.abs(GX - cx), np.abs(GZ - cz)).astype(float) if square else dist(cx, cz)
    rad = lambda y: R * max(0.0, 1 - (y - base) / H) ** p * .93 + (.9 if y == base else .45 if y == base + 1 else 0) + .1
    for y in range(base, tip + 1):
        r, r2 = rad(y), rad(y + 1); m = (d <= r + .3) & (d > min(r2 - 1.4, r - 1.7)); L = A[:, y - Y0, :]; L[m] = slate(y, base)[m]
    L = A[:, base - Y0, :]; m = (d <= R + 1.6) & (d > R + 1.0) & (L < 2); L[m] = S(slab('deepslate_tile', 'top'))
    for i in range(lucarnes):                                   # little lit dormers low on the cone
        a = (i + .5) / lucarnes * 2 * pi; y = base + max(2, int(H * .16)); r = rad(y); f = min(DIRS, key=lambda k: -(DIRS[k][0] * cos(a) + DIRS[k][1] * sin(a))); X, Z = round(cx + r * cos(a)), round(cz + r * sin(a)); dx, dz = DIRS[f]
        for q in (0, 1): put(X - dx * q, y, Z - dz * q, WALL); put(X - dx * q, y + 1, Z - dz * q, AMBER); put(X - dx * q, y + 2, Z - dz * q, WALL if q else TRIM); put(X - dx * q, y + 3, Z - dz * q, stairs('deepslate_tile', OPP[f]))
    finial(cx, tip, cz, fin); return cx, tip, cz

def wing(x0, z0, x1, z1, y0, y1):
    """Solid mass of a rectangular wing; x0..x1, z0..z1 are the outer faces."""
    box(x0, y0, z0, x1, y1, z1, WALL)
def carve(x0, y0, z0, x1, y1, z1): box(x0, y0, z0, x1, y1, z1, 'air')
def slabfloor(x0, z0, x1, z1, y, b=FLOOR, b2=None, tile=2):
    box(x0, y, z0, x1, y, z1, b)
    if b2:
        m = rect(x0, z0, x1, z1) & (((GX // tile + GZ // tile) % 2) == 0); fillm(m, y, y, b2)

WKIND = {3: ('window_three', 3), 5: ('window_five', 5), 9: ('window_nine', 8)}
def pointed(px, y, pz, face, w, h, depth=2, stone='polished_andesite', transom=None, at=None):
    """A tall pointed window of 3, 5 or 9 blocks with stone tracery (props_e.py). (px, pz) is the inner face of the wall, `face` looks out; h counts to the point; `at` is the layer of the glass, counted from inside (the outermost by default)."""
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1); hw = w // 2; id_, head = WKIND[w]; s = 1 if face in ('south', 'west') else -1; transom = (h - head) // 2 if transom is None else transom
    for a in range(-hw - 1, hw + 2):
        for b in range(-1, h + 1):
            X, Y, Z = px + ax * a, y + b, pz + az * a; k = b - (h - head); inn = abs(a) <= hw and 0 <= b < h
            reach = hw + 1 if k < 0 else (w * max(0, 1 - (max(0, k + .2) / (head + .1)) ** 2) ** .5 - w / 2 + .9)
            for d in range(depth):
                x_, z_ = X + dx * d, Z + dz * d
                if inn and abs(a) < reach:
                    if d == (depth - 1 if at is None else at): prop(x_, Y, z_, id_, face, (hw - a * s) + w * (2 + k if k >= 0 else 1 if b == transom else 0))
                    else: put(x_, Y, z_, 'air')
                else: put(x_, Y, z_, stone if d in (0, depth - 1) and (abs(a) > hw or b < 0 or abs(a) < reach + 1.2) else WALL)
def window(px, y, pz, face, w, h, c1=PLAIN, c2='orange_stained_glass', depth=2, lit=None):
    """Lancet through a wall whose OUTER face is at (px, pz) looking to `face`. Frame flush with the wall, glass set back by one."""
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1); hw = w // 2
    if lit is None: lit = float(noise(97, px, y, pz)) < .6                    # six in ten windows glow
    if w == 3 and h >= 5 or w == 5 and h >= 8:                                  # large ones get real tracery; a lamp behind it where there is no room
        behind = [(px - 2 * dx + ax * a, y + b, pz - 2 * dz + az * a) for a in range(-hw, hw + 1) for b in range(h - 1)]; blind = not empty(px - 2 * dx, y + 1, pz - 2 * dz)
        pointed(px - dx, y, pz - dz, face, w, h, at=0)
        if blind and lit: [put(*q, AMBER) for q in behind if not empty(*q) and not empty(q[0] - dx, q[1], q[2] - dz)]
        return
    for a in range(-hw - 1, w - hw + 1):
        for b in range(-1, h + 2):
            c = abs(a + (0 if w % 2 else .5)); top = h if w == 1 else h - c * (1.0 if w < 4 else .8); inside = -hw <= a < w - hw and 0 <= b < max(1, top); X, Y, Z = px + ax * a, y + b, pz + az * a
            if inside:
                put(X, Y, Z, 'air'); mullion = w > 3 and a == 0 and b < h - 3
                g = 'stone_brick_wall' if mullion else c2 if b >= top - 1.5 and w > 2 else AMBER if lit and w < 4 else c1
                for d in range(1, depth): put(X - dx * d, Y, Z - dz * d, g if d == 1 else 'air')
                if not mullion: WINS.append((X - dx, Y, Z - dz, face, lit))
            elif b >= 0 and b < top + 2 and not empty(X, Y, Z): put(X, Y, Z, TRIM)
    for a in range(-hw - (1 if w > 1 else 0), w - hw + (1 if w > 1 else 0)):
        if empty(px + ax * a + dx, y - 1, pz + az * a + dz): put(px + ax * a + dx, y - 1, pz + az * a + dz, stairs('stone_brick', OPP[face], 'top'))
def free(px, y, pz, face, n=3, w=1):
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1)
    return all(empty(px + dx * i + ax * a, y + j, pz + dz * i + az * a) for i in range(1, n + 1) for j in (0, 3) for a in (-w, 0, w))
def dress(x0, z0, x1, z1, y0, y1, rows, bay=7, ww=2, skip=(), butt=True, c=None):
    """Buttresses, string courses and windows on the free sides. rows: (window sill y, height)."""
    for face, fixed, a0, a1 in (('north', z0, x0, x1), ('south', z1, x0, x1), ('west', x0, z0, z1), ('east', x1, z0, z1)):
        if face in skip: continue
        dx, dz = DIRS[face]; n = max(1, round((a1 - a0) / bay)); st = (a1 - a0) / n
        P = lambda a: (int(round(a)), fixed) if dz else (fixed, int(round(a)))
        for a in range(a0, a1 + 1):                             # string courses, corbel table and parapet
            X, Z = P(a)
            for y, _ in rows:
                if empty(X + dx, y - 3, Z + dz) and not empty(X, y - 3, Z): put(X, y - 3, Z, RIB)
            if empty(X + dx, y1, Z + dz):
                put(X + dx, y1, Z + dz, stairs('stone_brick', OPP[face], 'top')); put(X, y1 - 1, Z, TRIM)
                if a % 2 == 0 and empty(X + dx, y1 - 1, Z + dz): put(X + dx, y1 - 1, Z + dz, stairs('cobbled_deepslate', OPP[face], 'top'))
        if butt:
            for i in range(n + 1):
                X, Z = P(a0 + i * st)
                if not free(X, y0 + 1, Z, face, 2, 0): continue
                h1, h2 = y1 - 3, int(y0 + (y1 - y0) * .55)
                for y in range(y0, h1):
                    if not empty(X + dx, y, Z + dz): continue
                    put(X + dx, y, Z + dz, BASE if y < y0 + 4 else RIB)
                    if y < h2 and empty(X + 2 * dx, y, Z + 2 * dz): put(X + 2 * dx, y, Z + 2 * dz, BASE if y < y0 + 4 else RIB)
                if empty(X + dx, h1, Z + dz): put(X + dx, h1, Z + dz, stairs('tuff_brick', OPP[face]))
                if empty(X + 2 * dx, h2, Z + 2 * dz): put(X + 2 * dx, h2, Z + 2 * dz, stairs('tuff_brick', OPP[face]))
        for i in range(n):
            X, Z = P(a0 + (i + .5) * st)
            for j, (y, h) in enumerate(rows):
                w = ww if st >= 6 else 1
                if free(X, y, Z, face, 3) and not empty(X, y, Z) and empty(X - 2 * dx, y + 1, Z - 2 * dz): window(X, y, Z, face, w, h, *(c or ()))
def roof_gable(x0, z0, x1, z1, base, H, along='z', p=1.0, hip=0.0, ends=True, eave=1):
    """Steep slate roof, ridge along x or z. hip > 0 slopes the ends too; otherwise crow-stepped gables in stone."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; hx, hz = (x1 - x0) / 2 + .01 + eave, (z1 - z0) / 2 + .01 + eave; m = rect(x0 - eave, z0 - eave, x1 + eave, z1 + eave)
    u = np.abs(GX - cx) / hx if along == 'z' else np.abs(GZ - cz) / hz; e = np.abs(GZ - cz) if along == 'z' else np.abs(GX - cx); L = hz if along == 'z' else hx; W = hx if along == 'z' else hz
    if hip: u = np.maximum(u, 1 - np.clip((L - e) / (W * hip), 0, 1))
    h = base + H * np.clip(1 - u, 0, 1) ** p; m &= True
    cover(m, h, lambda y: slate(y, base))
    a0, a1 = (z0, z1) if along == 'z' else (x0, x1); inset = int(W * hip * .95) if hip else 0; top = int(base + H)
    for a in range(a0 - eave + inset, a1 + eave + 1 - inset):    # ridge crest of stone cresting and small spikes
        X, Z = (round(cx), a) if along == 'z' else (a, round(cz)); y = top + 1
        while empty(X, y - 1, Z) and y > base: y -= 1
        put(X, y, Z, 'deepslate_tile_wall' if a % 4 else 'polished_blackstone_bricks')
        if a % 8 == 0: put(X, y + 1, Z, 'deepslate_tile_wall')
    if not hip and ends:                                         # gable ends in stone, crow steps above the slates, a lit round window
        for f, a in ((0, a0), (1, a1)):
            for y in range(int(base) - 1, top + 2):
                w = W * (1 - max(0, (y - base) / H) ** (1 / p)); q = (np.abs(GX - cx) < w + .4) & (GZ == a) if along == 'z' else (np.abs(GZ - cz) < w + .4) & (GX == a)
                L_ = A[:, y - Y0, :]; L_[q] = WALL if y < top else S(TRIM)
            yy = int(base + max(3, H * .3)); r = 2 if W > 7 else 1; X, Z = (round(cx), a) if along == 'z' else (a, round(cz))
            for i in range(-r - 1, r + 2):
                for j in range(-r - 1, r + 2):
                    q = i * i + j * j
                    if q <= r * r + 4: put(X + (i if along == 'z' else 0), yy + j, Z + (0 if along == 'z' else i), AMBER if q <= r * r + (1 if r > 1 else 0) else TRIM)
            put(X, top + 2, Z, 'deepslate_tile_wall'); put(X, top + 3, Z, 'waxed_oxidized_lightning_rod[facing=up,powered=false,waterlogged=false]')
def dormer(x, y, z, face, w=1, h=4):
    """Steep little gable standing on a roof slope with one lit lancet."""
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1)
    for d in range(-5, 2):
        for a in range(-w - 1, w + 2):
            for b in range(-2, h + w + 3):
                over = b - h; roof_ = over >= 0 and abs(a) == w + 1 - over; body = b < h and abs(a) <= w or 0 <= over < w + 1 - abs(a)
                if not (roof_ or body): continue
                X, Z = x + dx * d + ax * a, z + dz * d + az * a; front = d == 1
                if roof_: put(X, y + b, Z, stairs('deepslate_tile', ('east' if a < 0 else 'west') if dz else ('south' if a < 0 else 'north')) if a else 'deepslate_tile_slab[type=bottom,waterlogged=false]')
                elif body and not (front and roof_): put(X, y + b, Z, AMBER if front and a == 0 and 0 <= b < h - 0 else TRIM if front else WALL)
def chimney(x, z, y0, y1, w=1):
    for y in range(y0, y1): box(x, y, z, x + w, y, z + 1, 'stone_bricks' if (y * 7 + x) % 4 else 'mud_bricks') if y < y1 - 1 else box(x, y, z, x + w, y, z + 1, 'cobbled_deepslate')
    put(x, y1, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); put(x + w, y1, z + 1, 'flower_pot')

def crenels(cx, cz, r, y):
    """Parapet round a tower: a full course, then a merlon every other block."""
    q = ring(cx, cz, r - 1, r); fillm(q, y, y, TOP); fillm(q & (((ang(cx, cz) / (2 * pi) * max(8, round(2 * pi * r / 4)) * 2).astype(int)) % 2 == 0), y + 1, y + 1, TOP)
def tower(cx, cz, r, R, y0, neck, eave, tip, inner=True, crown=True, roof=True, low=0, n=8, off=0.0, glass=PLAIN, lights=.34, lucarnes=4, fin='rod', slits=()):
    """Round shaft with a battered foot. crown: from `neck` the wall corbels out to R for the top storey, with lancets all round; then a steep cone from the eave to the tip."""
    d, a = dist(cx, cz), ang(cx, cz)
    batter = lambda y: r + (1.5 if y < y0 + 2 else .9 if y < y0 + 5 else 0) + max(0, y0 - y) * .10
    for y in range(low or y0, eave + 1):
        t = np.clip((y - neck) / 5.0, 0, 1); rr = batter(y) if y < neck else r + (R - r) * t if crown else r
        L = A[:, y - Y0, :]; m = d <= rr + .35; L[m] = BASE if y < y0 + 4 else TOP if (y >= neck + 5 and crown) or (not crown and y > eave - 5) else WALL
        if crown and neck <= y < neck + 5:                       # corbels: every other rib hangs lower
            q = (d <= rr + 1.35) & (d > rr + .35) & ((np.floor(a / (2 * pi) * round(2 * pi * R / 2)) % 2) == 0) & (L < 2); L[q] = RIB
        if y in (neck - 1, eave) or (crown and y == neck + 5) or (y0 + 6 < y < neck - 4 and (y - y0) % 13 == 12): L[(d <= rr + 1.0) & (d > rr - .6)] = RIB if y != eave else S(TRIM)
    if inner:
        fillm(disc(cx, cz, r - 2), y0, neck - 1, 'air')
        if crown: fillm(disc(cx, cz, R - 2), neck + 6, eave - 1, 'air')
    if crown and lights:                                         # lancets of the top storey
        f = np.abs(((a - off) / (2 * pi) * n) % 1 - .5) * 2 * pi * np.maximum(d, 1) / n
        for y in range(neck + 8, eave - 1):
            w = (pi * R / n) * lights * min(1, (eave - 1 - y) / 3 + .1); m = (d > R - 1.7) & (d <= R + .35) & (f < w); L = A[:, y - Y0, :]; L[m] = 1; L[m & (d <= R - .6)] = S(glass)
            e = (d > R - .65) & (d <= R + .35) & (f >= w) & (f < w + 1.1); L[e] = S(TRIM)
    if roof: cone(cx, cz, (R if crown else r) + 1.0, eave + 1, tip, lucarnes=lucarnes, fin=fin, p=1.35 if R > 8 else 1.15)
    for y, k, o in slits:
        for i in range(k): slit(cx, cz, r, y, o + i / k * 2 * pi)
def turret(cx, cz, r, y0, y1, tip, corbel=True, crown=False):
    """Small round turret; with corbel it grows out of a wall on a stone cone instead of standing on the ground."""
    d = dist(cx, cz)
    if corbel:
        for i in range(1, r * 2 + 1): fillm((d <= r + .35 - i * .5) & (A[:, y0 - i - Y0, :] < 2), y0 - i, y0 - i, WALL if i > 1 else RIB)
    for y in range(y0, y1 + 1):
        L = A[:, y - Y0, :]; m = (d <= r + .35) & (L < 2); L[m] = TOP if y > y1 - 3 else BASE if not corbel and y < 84 else WALL
        if y in (y0, y1 - 4, y1): L[(d <= r + 1.0) & (d > r - .4) & (L < 2)] = RIB
    for q in range(4):
        dx, dz = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
        for y in range(y1 - 3, y0 + 1, -7):
            X, Z = cx + dx * r, cz + dz * r
            if empty(X + dx, y, Z + dz) and empty(X + 3 * dx, y, Z + 3 * dz) and y - 2 > y0: [put(X, y - j, Z, AMBER if j < 2 else TRIM) for j in range(-1, 3) if j != -1] ; put(X, y + 1, Z, TRIM)
    cone(cx, cz, r + 1.0, y1 + 1, tip, p=1.1)
def slit(cx, cz, r, y, a, h=4, glass='orange_stained_glass'):
    """Narrow lit window in a round shaft at angle a, with a pale frame."""
    X, Z = cx + cos(a) * r, cz + sin(a) * r
    if not empty(round(cx + cos(a) * (r + 2)), y + 1, round(cz + sin(a) * (r + 2))): return
    lit = noise(98, round(X), y, round(Z)) < .65
    thin = not empty(round(X), y + 1, round(Z)) and empty(round(cx + cos(a) * (r - 1)), y + 1, round(cz + sin(a) * (r - 1)))      # a wall of one block: glass in its face, and nothing of the stair behind is touched
    for j in range(-1, h + 1):
        x, z = round(X), round(Z)
        if j in (-1, h): put(x, y + j, z, TRIM); continue
        if not thin: put(x, y + j, z, 'air'); x, z = round(cx + cos(a) * (r - 1)), round(cz + sin(a) * (r - 1))
        put(x, y + j, z, AMBER if lit else glass); WINS.append((x, y + j, z, min(DIRS, key=lambda k: -(DIRS[k][0] * cos(a) + DIRS[k][1] * sin(a))), lit))
def spiral(cx, cz, r0, r1, y0, turns, a0, dirn=1, pitch=10, block='polished_tuff', sl='polished_tuff', w=.35, clear=4, last=1.0):
    """Ring stair in half steps. y0 is the feet height at the start; every full turn comes past angle a0 on a flat landing."""
    d = dist(cx, cz); rel = ((ang(cx, cz) - a0) * dirn) % (2 * pi); q = np.round(np.clip((rel - w) / (2 * pi - 2 * w), 0, 1) * pitch * 2) / 2; m0 = (d > r0 + .35) & (d <= r1 + .35)
    for n in range(turns):
        for h in np.unique(q[m0]):
            m = m0 & (q == h); 
            if n == turns - 1 and h >= pitch and last == 1.0: continue
            Y = y0 + n * pitch + h; f = int(np.floor(Y)); fillm(m, f, f + clear, 'air')
            fillm(m, f - 1, f - 1, block)
            if Y > f: fillm(m, f, f, slab(sl))
def door_r(cx, cz, a, r0, r1, w, y, h=4, b='air'):
    """Opening through round walls along angle a."""
    dx, dz = GX - cx, GZ - cz; al, pe = dx * cos(a) + dz * sin(a), -dx * sin(a) + dz * cos(a); m = (al >= r0) & (al <= r1) & (np.abs(pe) <= w / 2)
    fillm(m, y, y + h - 1, b); fillm(m, y - 1, y - 1, FLOOR)
def flight(x, y, z, face, n, w, kind='stone_brick', under='polished_tuff', clear=5):
    """n stair steps going up towards `face`; (x, y, z) is the feet cell of the first step's middle."""
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1)
    for i in range(n):
        for a in range(-(w // 2), w - w // 2):
            X, Z = x + dx * i + ax * a, z + dz * i + az * a
            for j in range(1, clear + 1): put(X, y + i + j, Z, 'air')
            put(X, y + i, Z, stairs(kind, face)); put(X, y + i - 1, Z, under)
            if i > 0 : put(X, y + i - 2, Z, stairs(kind, OPP[face], 'top')) if empty(X, y + i - 2, Z) else None

# ---------- furniture
def rug(x0, z0, x1, z1, y, c, edge=None):
    box(x0, y, z0, x1, y, z1, c + '_carpet')
    if edge:
        for x in range(x0, x1 + 1): put(x, y, z0, edge + '_carpet'); put(x, y, z1, edge + '_carpet')
        for z in range(z0, z1 + 1): put(x0, y, z, edge + '_carpet'); put(x1, y, z, edge + '_carpet')
def hang(x, y, z, top, kind='lantern'):
    """Lamp at y on a chain up to the block below `top`."""
    (prop(x, y, z, 'hanging_lamp', v=2 if 'copper' in kind else LAMP.get('v', 3)) if 'soul' not in kind else put(x, y, z, lantern(kind))); ch = 'iron_chain[axis=y,waterlogged=false]' if 'copper' not in kind else 'iron_chain[axis=y,waterlogged=false]'
    for j in range(y + 1, top): put(x, j, z, ch)
LAMP = {}
def chandelier(x, y, z, top, r=2, kind=0):
    """A ring of candles three blocks wide; large halls get a second ring above it."""
    for j in range(y + 1, top): put(x, j, z, 'iron_chain[axis=y,waterlogged=false]')
    prop(x, y, z, 'candle_ring', v=kind); prop(x, y + 4, z, 'candle_ring', v=kind) if r > 2 and top > y + 9 else None
def shelves(x0, z0, x1, z1, y, h, seed=1):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            for j in range(h): n = float(noise(seed, x, z, y + j)); put(x, y + j, z, 'bookshelf' if n > .16 else 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]')
def desk(x, y, z, face, kind='spruce', thing=None):
    """Table cell with a stool on the side the pupil sits; the pupil looks to `face`."""
    dx, dz = DIRS[face]; prop(x, y, z, 'school_desk', OPP[face], rnd(x, y, z) % 4 + (2 if kind == 'dark_oak' else 0)); prop(x - dx, y, z - dz, 'chair', face, 1)
def bed(x, y, z, face, c):
    dx, dz = DIRS[face]; put(x, y, z, f'{c}_bed[facing={face},occupied=false,part=foot]'); put(x + dx, y, z + dz, f'{c}_bed[facing={face},occupied=false,part=head]')
    k = {'red': 'gryffindor', 'yellow': 'hufflepuff', 'blue': 'ravenclaw', 'green': 'slytherin'}.get(c); prop(x + dx, y + 1, z + dz, 'bed_canopy_' + k if k else 'iron_bed_frame', OPP[face])
def hearth(x, y, z, face, stone='mud_brick', full='mud_bricks', w=2, h=4):
    """Fireplace against a wall; (x, z) is the fire, `face` looks into the room."""
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1)
    for a in range(-w - 1, w + 2):
        for j in range(0, h + 2):
            X, Z = x + ax * a, z + az * a
            if abs(a) <= w - 1 and j < h - 1 + (abs(a) < w - 1): put(X, y + j, Z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if j == 0 else 'air'); put(X - dx, y + j, Z - dz, full)
            else: put(X, y + j, Z, full)
            put(X, y - 1, Z, full)
    for a in range(-w - 1, w + 2): put(x + ax * a + dx, y + h, z + az * a + dz, stairs(stone, OPP[face], 'top')); (put(x + ax * a + dx, y + h + 1, z + az * a + dz, 'candle[candles=2,lit=true,waterlogged=false]') if a % 2 == 0 else None)
def pot(x, y, z, plant): put(x, y, z, 'potted_' + plant)
def pine(x, y, z, h=12, seed=0, kind='spruce'):
    """Dark pine: bare foot, ragged skirts of needles, a thin top."""
    for j in range(h): put(x, y + j, z, axis(kind + '_log')) if empty(x, y + j, z) else None
    for j in range(max(2, h // 5), h + 2):
        t = (j - h / 5) / (h * .8 + 2); r = (3.3 if h > 11 else 2.5) * (1 - t) * (.62 + .38 * ((h - j) % 3) / 2) + .35
        for i in range(-4, 5):
            for k in range(-4, 5):
                if (i * i + k * k) ** .5 <= r + .5 * float(noise(seed, x + i, y + j, z + k)) - .2 and empty(x + i, y + j, z + k): put(x + i, y + j, z + k, leaves(kind))
def bare(x, y, z, h=7, seed=0):
    """Old leafless oak, crooked."""
    px, pz = x, z
    for j in range(h):
        put(px, y + j, pz, 'dark_oak_wood[axis=y]')
        if j > h // 3:
            i = int(float(noise(seed, x, j, z)) * 4); dx, dz = list(DIRS.values())[i]
            for q in range(1, 2 + (h - j) // 2): put(px + dx * q, y + j + q // 2, pz + dz * q, 'dark_oak_wood[axis=%s]' % ('x' if dx else 'z')) if empty(px + dx * q, y + j + q // 2, pz + dz * q) else None
        if j in (2, 5): px += 1 if noise(seed + 1, x, j) > .5 else 0
def weather():
    """Turn the stone placeholders into old stone: calm fields of brick, clusters of andesite and tuff, warm patches of age, moss and dark damp near the ground, paler crowns."""
    tabs = ((WALL, (('stone_bricks', .50), ('andesite', .62), ('polished_andesite', .68), ('stone', .76), ('tuff_bricks', .87), ('cracked_stone_bricks', .92), ('cobblestone', .955), ('dripstone_block', .985), ('mud_bricks', 1.01))),
            (BASE, (('cobbled_deepslate', .30), ('deepslate_bricks', .48), ('tuff_bricks', .62), ('cobblestone', .76), ('mossy_cobblestone', .92), ('mossy_stone_bricks', 1.01))),
            (TOP, (('polished_andesite', .40), ('stone_bricks', .74), ('andesite', .92), ('cracked_stone_bricks', 1.01))), (RIB, (('tuff_bricks', .62), ('polished_tuff', .84), ('stone_bricks', 1.01))))
    for ph, tab in tabs:
        x, y, z = np.nonzero(A == ph)
        if not len(x): continue
        n = .50 * noise(3, (x + (y // 2) % 3) // 3, y // 2, z // 3) + .30 * smooth(5, (x + z) * 1.0, y * 1.0, 5) + .20 * noise(4, x, y, z)
        n = (np.argsort(np.argsort(n)) + .5) / len(n); out = pick(n, tab)
        if ph == WALL:                                           # damp climbs unevenly from the ground
            wy = y + Y0; damp = 85 + 7 * smooth(6, x * 1.0, z * 1.0, 6); m = (wy < damp) & (wy > 62) & (noise(7, x // 2, y, z // 2) < .34); out[m] = S('mossy_stone_bricks')
        A[x, y, z] = out
