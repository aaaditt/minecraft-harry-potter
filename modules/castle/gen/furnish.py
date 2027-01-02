# Words for setting a room: tables with things on them, chairs that look at them, tapestries, lamps. Runs at the start of inside.py.
SIDE = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
HN_ = {'gryffindor': 0, 'hufflepuff': 1, 'ravenclaw': 2, 'slytherin': 3}                 # order of our house looks: red, yellow, blue, green
def solid(x, y, z): b = split(get(x, y, z))[0].split(':')[-1]; return is_full(b) and 'glass' not in b and 'froglight' not in b
def setp(x, y, z, b, f='north', v=None):
    """Places a model only where there is air."""
    if empty(x, y, z): prop(x, y, z, b, f, v); return True
    return False
def floor_at(x, y, z): return empty(x, y, z) and empty(x, y + 1, z) and solid(x, y - 1, z)
def facing_to(x, z, cx, cz):
    dx, dz = cx - x, cz - z; return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else ('south' if dz > 0 else 'north')
def table2(x0, z0, n, y, along, c, things=None, seats='chair', gap=1, leg=3, sv=None, ends=0):
    """A table two cells wide and n long. c: 0 red, 1 yellow, 2 blue, 3 green runner, 4 white cloth. things(i, side) -> (block, look) or None; seats at every `gap`-th cell."""
    sides = (('west', 0), ('east', 1)) if along == 'z' else (('north', 0), ('south', 1))
    for i in range(n):
        for f, k in sides:
            x, z = (x0 + k, z0 + i) if along == 'z' else (x0 + i, z0 + k); prop(x, y, z, 'hall_table', f, c * 2 + (1 if i % leg == (leg // 2 if n < 6 else 0) or i == n - 1 else 0))
            t = things(i, k) if things else None
            if t: prop(x, y + 1, z, t[0], f, t[1])
            dx, dz = SIDE[f]
            if seats and i % gap == 0 and empty(x + dx, y, z + dz) and not empty(x + dx, y - 1, z + dz): prop(x + dx, y, z + dz, seats, OPP[f], (rnd(x, z, y) if sv is None else sv) if seats != 'bench' else 1 if i % 4 == 1 or i in (0, n - 1) else 0)
def homework(seed=0):
    """What lies on a table where eight people have been working since supper."""
    bag = (('open_book', 0), ('book_pile', 1), ('parchment', 0), ('desk_lamp', None), ('open_book', 1), ('parchment', 2), ('book_pile', 3), None, ('tea_set', 0), ('parchment', 1), ('open_book', 2), ('scales', 0))
    return lambda i, k: bag[(i * 5 + k * 7 + seed) % len(bag)]
def lamp_things(lamp, seed=0):
    h = homework(seed)
    def f(i, k): t = h(i, k); return ('desk_lamp', lamp) if t and t[0] == 'desk_lamp' or i == 1 and k == 0 else t
    return f
def round_set(x, y, z, n=4, v=0, thing=None, kind='chair', kv=None):
    if not floor_at(x, y, z): return
    prop(x, y, z, 'round_table', 'north', v)
    if thing: prop(x, y + 1, z, thing[0], 'north', thing[1])
    for f in list(SIDE)[:n]:
        dx, dz = SIDE[f]
        if floor_at(x + dx, y, z + dz): prop(x + dx, y, z + dz, kind, OPP[f], rnd(x, z) if kv is None else kv)
def sofa3(x, y, z, look, h, n=3):
    """Sofa of n cells, the sitter looks to `look`; (x, z) is the left end seen by the sitter."""
    dx, dz = DIRS[RIGHT[look]]
    for i in range(n): prop(x + dx * i, y, z + dz * i, 'sofa_' + h, look, 0 if i == 0 else 2 if i == n - 1 else 1)
def tapestry(x, y, z, f, v):
    """Three by three, the middle at (x, y, z); needs the wall behind it."""
    dx, dz = DIRS[f]; ax, az = (1, 0) if dz else (0, 1); c = [(x + ax * a, y + b, z + az * a) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    if all(empty(*q) and solid(q[0] - dx, q[1], q[2] - dz) for q in c): prop(x, y, z, 'tapestry', f, v); return True
    return False
def sconce(x, y, z, f, v=0):
    dx, dz = DIRS[f]; return solid(x - dx, y, z - dz) and setp(x, y, z, 'wall_sconce', f, v)
def block3(x, y, z, b, f, v=0, low=0, high=1, side=0):
    """A tall statue or case: the model in one cell, unseen barriers in the others so nobody walks through it."""
    prop(x, y, z, b, f, v); dx, dz = DIRS[RIGHT[f]]
    for s in range(-side, side + 1):
        for j in range(-low, high + 1):
            if (s or j) and empty(x + dx * s, y + j, z + dz * s): put(x + dx * s, y + j, z + dz * s, 'barrier')
def statue3(x, y, z, f, v): block3(x, y + 1, z, 'founder_statue', f, v, 1, 1)
def banner3(x, y, z, f, h): prop(x, y, z, 'great_banner_' + h, f, 0); prop(x, y - 3, z, 'great_banner_' + h, f, 1)
def glow(x, y, z, n=11): put(x, y, z, f'light[level={n},waterlogged=false]') if empty(x, y, z) else None
def ribs(x0, z0, x1, z1, y, xs, zs, stone='polished_andesite', fill='stone_bricks', deep=3, infill=None):
    """Stone vault under a flat top: an arch over every line of piers (xs, zs), crossing ribs in the ceiling of every bay. y is the highest air layer."""
    X_, Z_ = sorted({x0 - 1, *xs, x1 + 1}), sorted({z0 - 1, *zs, z1 + 1})
    near = lambda v, L: min(abs(v - q) for q in L)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            i, j = max(k for k, q in enumerate(X_) if q <= x), max(k for k, q in enumerate(Z_) if q <= z); i, j = min(i, len(X_) - 2), min(j, len(Z_) - 2); u, w = (x - X_[i]) / (X_[i + 1] - X_[i]), (z - Z_[j]) / (Z_[j + 1] - Z_[j]); t = .55 / min(X_[i + 1] - X_[i], Z_[j + 1] - Z_[j])
            dia = abs(u - w) < t or abs(u + w - 1) < t; put(x, y + 1, z, 'chiseled_stone_bricks' if abs(u - .5) < t and abs(w - .5) < t else stone if dia else infill or fill)
            for on, v, L, lo_f, hi_f in ((x in xs, z, Z_, 'north', 'south'), (z in zs, x, X_, 'west', 'east')):
                if not on: continue
                d = near(v, L); n = max(range(len(L)), key=lambda k: -abs(L[k] - v)); f = lo_f if v > L[n] else hi_f
                if empty(x, y, z): put(x, y, z, stone)
                for k in range(1, deep + 1):
                    if d <= deep - k + 1 and empty(x, y - k, z): put(x, y - k, z, stone if d < deep - k + 1 else stairs(stone, f, 'top'))
def lining(cx, cz, R, y0, y1, fn):
    """Dresses the inner face of a round wall. fn(y, angle, x, z) gives a block or None."""
    d, a = dist(cx, cz), ang(cx, cz)
    for x, z in np.argwhere((d > R + .35) & (d <= R + 1.45)):
        for y in range(y0, y1 + 1):
            if int(A[x, y - Y0, z]) in (WALL, TOP, RIB, BASE, TRIM):
                b = fn(y, float(a[x, z]), int(x) + X0, int(z) + Z0)
                if b: A[x, y - Y0, z] = S(b)
PICS = []
def portrait(x, y, z, face, n): put(x, y, z, f'hogwarts_saga:portrait[facing={face},picture={int(n) % 16},pose=ahead]'); PICS.append((int(x), int(y), int(z), face, int(n)))
def around(cx, cz, r, n, off=0.0):
    for i in range(n): a = off + i / n * 2 * pi; yield i, a, round(cx + r * cos(a)), round(cz + r * sin(a))
def rug6(cx, cz, y, v):
    """Round rug six across; (cx, cz) is the corner between the four middle cells."""
    for x, z, f in ((cx - 2, cz - 2, 'north'), (cx + 1, cz - 2, 'east'), (cx + 1, cz + 1, 'south'), (cx - 2, cz + 1, 'west')): setp(x, y, z, 'round_rug', f, v)
def near_face(a): return min(DIRS, key=lambda k: -(DIRS[k][0] * cos(a) + DIRS[k][1] * sin(a)))
def solid2(y): return A[:, y - Y0, :] > 1
