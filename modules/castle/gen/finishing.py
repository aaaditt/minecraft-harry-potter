# Last decisions, taken when everything stands: which picture hangs where, what the glass of each window becomes, real models for every small stand-in, calm walls inside. Runs after dressing.py, before weather().
PIC = {i: ((22, 26, -5), (16, 18, -1), (14, 16, 1), (10, 12, 2))[i % 4] for i in range(16)}
PIC.update({16 + i: (w, h, max(-15, 8 - h / 2)) for i, (w, h) in enumerate(((38, 24), (20, 30), (30, 22), (18, 20), (28, 18), (16, 24), (40, 26), (44, 22), (26, 26), (20, 40), (20, 40), (20, 24), (28, 20), (24, 18), (34, 24), (36, 28)))})
def pictures():
    """Large ones first, then the gaps; never the same twice within eight blocks, never over an edge or a neighbour."""
    want = [(x, y, z, f, n) for x, y, z, f, n in PICS if get(x, y, z).startswith('hogwarts_saga:portrait')]; done, n_ = [], 0
    for x, y, z, f, n in want: put(x, y, z, 'air')
    want = list(dict.fromkeys(want)); want.sort(key=lambda p: rnd(*p[:3]))
    for turn in (0, 1):
        for i, (x, y, z, f, n) in enumerate(want):
            if any(d[0] == (x, y, z) for d in done) or (turn == 0 and i % 5 > 2): continue
            dx, dz = DIRS[f]; ax = (1, 0) if dz else (0, 1); plane = (f, z if dz else x); A_ = (x if dz else z) * 16 + 8; order = sorted(range(32), key=lambda k: rnd(x, y, z, k)); order = [k for k in order if (PIC[k][0] > 18) == (turn == 0)] + ([k for k in order if PIC[k][0] <= 18] if turn == 0 else [])
            for k in order:
                w, h, lo = PIC[k]; a0, a1, b0, b1 = A_ - w / 2 - 1.5, A_ + w / 2 + 1.5, y * 16 + lo - 1, y * 16 + lo + h + 2
                if any(p == plane and a0 < q[1] and a1 > q[0] and b0 < q[3] and b1 > q[2] for _, p, q, _ in done): continue
                if any(k == m and abs(c[0] - x) + abs(c[1] - y) + abs(c[2] - z) < 9 for c, _, _, m in done): continue
                cells = [(x + ax[0] * u, v, z + ax[1] * u) for u in range(int((a0 + 1.5) // 16) - A_ // 16, int((a1 - 1.6) // 16) - A_ // 16 + 1) for v in range(int((b0 + 1) // 16), int((b1 - 2.1) // 16) + 1)]
                if not all(empty(*c) and solid(c[0] - dx, c[1], c[2] - dz) for c in cells): continue
                put(x, y, z, f'hogwarts_saga:portrait[facing={f},picture={k},pose=ahead]'); done.append(((x, y, z), plane, (a0, a1, b0, b1), k)); n_ += 1; break
    print(n_, 'pictures of', len(want), 'places')
def glazing():
    """Leaded panes where a room lies behind, hidden lamps only where there is none."""
    see = 0
    for x, y, z, f, lit in WINS:
        b = get(x, y, z)
        if not ('glass' in b or 'froglight' in b) or 'hogwarts' in b: continue
        dx, dz = DIRS[f]
        if empty(x - dx, y, z - dz): see += 1; prop(x, y, z, 'lit_window' if lit and y > 110 and rnd(x // 3, y // 8, z // 3) % 3 == 0 else 'leaded_window', f, None if lit and y > 110 and rnd(x // 3, y // 8, z // 3) % 3 == 0 else 1 if rnd(x // 3, y // 8, z // 3) % 4 == 0 else 0)
        elif not lit: prop(x, y, z, 'leaded_glass', f)
    for s in ('yellow_stained_glass', 'orange_stained_glass'):
        if s in IDS:
            for i, k, j in np.argwhere(A == IDS[s]): x, y, z = int(i) + X0, int(k) + Y0, int(j) + Z0; prop(x, y, z, 'lit_leaded_glass' if noise(99, x // 4, y // 9, z // 4) < .4 else 'leaded_glass')
    print(see, 'panes one can see through')
CURTAIN = [((-55, 11, -35, 29), 81, 1), ((-55, 11, -35, 29), 91, 5), ((47, 11, 64, 28), 81, 3), ((-14, 3, 14, 16), 91, 0), ((33, 32, 57, 54), 91, 4), ((24, 11, 64, 23), 91, 1), ((-20, 3, 20, 16), 101, 3), ((-20, -35, 20, -16), 101, 2), ((-20, -35, -11, -17), 81, 4), ((-55, 31, -35, 36), 91, 2)]
def curtains():
    """Drapes at both sides of every window of the rooms in the list."""
    n = 0
    for room, y0, look in CURTAIN:
        for y in range(y0 + 8, y0, -1):
            for wx, wz, rx, rz, f, i in inner_wall(*room):
                dx, dz = DIRS[f]; w = lambda q, h: any('window' in get(wx - dx * d + (q if dz else 0), h, wz - dz * d + (0 if dz else q)) for d in (0, 1))
                if not empty(rx, y, rz) or not w(0, y) or w(0, y + 1) or not w(0, y - 1): continue
                run = [q for q in range(-2, 3) if w(q, y - 1)]; mid = sorted(run)[len(run) // 2]
                if mid == 0 and all(empty(rx + (q if dz else 0), y - 1, rz + (0 if dz else q)) for q in (-1, 0, 1)) and 'curtain' not in get(rx, y, rz): prop(rx, y - 1, rz, 'window_curtain', f, look); n += 1
    print(n, 'curtains')
ZONES = [((-16, 1, 16, 18), 90, 101, 'calcite')]                         # rooms with a wall of their own instead of plain brick
def standins():
    n = 0
    for s in list(range(2, len(STATES))):
        b, p = split(STATES[s]); f = p.get('facing', 'south'); f = f if f in DIRS else 'south'
        if not (b in ('decorated_pot', 'waxed_exposed_copper_golem_statue', 'heavy_core', 'conduit', 'end_rod', 'bell', 'light_weighted_pressure_plate', 'target', 'cake', 'jack_o_lantern') or b.startswith('potted_') or b == 'flower_pot' and False): continue
        for i, k, j in np.argwhere(A == s):
            x, y, z = int(i) + X0, int(k) + Y0, int(j) + Z0; q = rnd(x, y, z); low = get(x, y - 1, z); floor_ = solid(x, y - 1, z) and solid(x + 1, y - 1, z) and solid(x - 1, y - 1, z); n += 1
            if b == 'decorated_pot': prop(x, y, z, 'stone_bust' if floor_ else 'flower_vase', f, q)
            elif b.endswith('golem_statue'): prop(x, y, z, 'founder_statue', f, q % 4); put(x, y - 1, z, 'barrier')
            elif b in ('heavy_core', 'conduit'): prop(x, y, z, 'silver_instrument', f, q)
            elif b == 'end_rod': prop(x, y, z, 'candelabra', f, q % 3)
            elif b == 'bell' and p.get('attachment') == 'floor': prop(x, y, z, 'trophy_cup', f, q)
            elif b == 'light_weighted_pressure_plate': prop(x, y, z, 'place_setting', 'west' if q % 2 else 'east', q)
            elif b in ('cake', 'jack_o_lantern'): prop(x, y, z, 'platter', 'south', 1 + q % 7)
            elif b == 'target': prop(x, y, z, 'training_dummy', f) if floor_ else put(x, y, z, 'air')
            elif b.startswith('potted_'): prop(x, y, z, 'magic_plant' if floor_ or y > 78 and q % 3 == 0 else 'flower_vase', f, 2 + q % 3 if floor_ else q)
    print(n, 'small stand-ins replaced')
def calm():
    """No weathering indoors: what faces a room gets one quiet stone. Dungeons, the bathhouse and the secret ways stay old."""
    from light import spread
    op = np.array([is_full(split(x)[0].split(':')[-1]) and 'leaves' not in x or 'glass' in x or '_window' in x or 'ceiling' in x for x in STATES])[A]; sky = np.where(np.cumprod(~op[:, ::-1], 1)[:, ::-1], 15, 0).astype(np.int8); K = spread(sky, op); room_ = ~op & (K < 9); near = np.zeros(A.shape, bool)
    for ax in range(3):
        for sh in (1, -1): near |= np.roll(room_, sh, ax)
    near[:, :80 - Y0] = False; near[14 - X0:28 - X0, :, -53 - Z0:-40 - Z0] = False; near[-36 - X0:-32 - X0, 95 - Y0:107 - Y0, -64 - Z0:-57 - Z0] = False
    for ph, b in ((WALL, 'stone_bricks'), (TOP, 'stone_bricks'), (RIB, 'polished_andesite'), (BASE, 'stone_bricks')): A[near & (A == ph)] = S(b)
    for (x0, z0, x1, z1), y0, y1, b in ZONES: m = A[x0 - X0:x1 - X0 + 1, y0 - Y0:y1 - Y0 + 1, z0 - Z0:z1 - Z0 + 1]; m[m == S('stone_bricks')] = S(b)
