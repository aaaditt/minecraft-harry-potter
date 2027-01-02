# The Hogwarts Express, its line and Hogsmeade station. The engine looks north (-z); the rail head is at y -9 of the block it stands on.
def add(m, q): m.e += q.e; m.t.update(q.t); return m
def barrel(m, x, y, z0, z1, r, mat, n=8, **k):
    """A lying cylinder along z, in pieces no longer than 44."""
    p = max(1, math.ceil((z1 - z0) / 44)); d = (z1 - z0) / p
    for i in range(p): disc(m, x, y, z0 + d * i, z0 + d * (i + 1), r, mat, n, **k)
    return m
def long(m, x0, y0, x1, y1, z0, z1, mat, **k):
    p = max(1, math.ceil((z1 - z0) / 40)); d = (z1 - z0) / p
    for i in range(p): m.b(x0, y0, z0 + d * i, x1, y1, z0 + d * (i + 1), mat, **k)
    return m
def sidewheel(m, s, z, r, kind, off=32, y0=-9):
    """A wheel on side s (-1, 1) of the engine; kind: 'drive' or 'small'."""
    q = M('w'); y = y0 + r
    if kind == 'drive': wheel(q, 8, y, 0, 3.4, r, 2.4, 14, 'crimson', 'steel', 'steel', 20, 1.3, 3.4); ringz(q, 8, y, .6, 2.8, r - 2.3, .8, 'crimson_dark', 20); q.b(8 - 5, y - r + 2.6, .2, 8 + 5, y - r + 6, 3, 'crimson')
    else: wheel(q, 8, y, 0, 3.2, r, 2.2, 10, 'enamel', 'steel', 'steel', 14, 1.2, 2.6)
    q = moved(q, (8 + s * off - 8, 0, z - 1.6), ('y', 90), (8, 0, 1.6)); return add(m, q)
def engine():
    m = M('x'); X = 8
    long(m, X - 15, 10, X + 15, 20, 6, 250, 'enamel'); long(m, X - 32, 6, X + 32, 8.5, 250, 256, 'enamel')
    # buffer beam, buffers, hook
    for a in (-38, 0): m.b(X + a, 8, 0, X + a + 38, 24, 5, 'crimson')
    for a in (-38, 0): m.b(X + a, 7.2, -.3, X + a + 38, 8.2, 5.2, 'gold'); m.b(X + a, 23.4, -.3, X + a + 38, 24.4, 5.2, 'gold')
    for s in (-1, 1): disc(m, X + s * 27, 15, -5, 1, 4.6, 'enamel', 4); disc(m, X + s * 27, 15, -8, -5, 2.6, 'steel', 4); disc(m, X + s * 27, 15, -10, -8, 6.6, 'steel', 6)
    tube(m, (X, 15, 0), (X, 15, -6), 2.2, 'steel'); tube(m, (X, 15, -6), (X, 19, -7.6), 1.8, 'steel'); [tube(m, (X + a, 14, -4), (X + b, 5, -4.4), 1.3, 'iron') for a, b in ((-2, -3), (2, 3))]; tube(m, (X - 3, 5, -4.4), (X + 3, 5, -4.4), 1.3, 'iron'); [tube(m, (X + s * 13, 14, -1), (X + s * 15, 2, -4), 1.6, 'leather_d') for s in (-1, 1)]
    [tube(m, (X + s * 20, 8, 4), (X + s * 24, -7, 2), 2.2, 'enamel') for s in (-1, 1)]
    # smokebox with a round door
    Y = 52; barrel(m, X, Y, 12, 44, 28, 'enamel'); disc(m, X, Y, 9, 12.5, 27, 'iron'); disc(m, X, Y, 6.4, 9.5, 22.5, 'enamel'); ringz(m, X, Y, 5.8, 9, 23.4, 1.4, 'steel', 24)
    for y in (Y - 9, Y + 9): m.b(X - 24, y - 1.6, 5, X + 12, y + 1.6, 6.8, 'steel'); m.cyl(X - 24.4, 7.4, 1.6, y - 3, y + 3, 'steel')
    q = M('h'); ringz(q, X, Y, 1.6, 2.8, 6, 1.1, 'brass', 12); [spoke(q, X, Y, 1.9, 2.5, 0, 5.4, .9, 'brass', a) for a in (0, 90, 180, 270)]; disc(q, X, Y, 1.4, 6.6, 1.6, 'brass', 4); add(m, q); tube(m, (X, Y, 2), (X + 7, Y - 9, 3), 1.1, 'steel')
    lettered('txt_5972', 64, 16, [('5972', .9)], '17171b', 'e2b13c', 'e2b13c'); plate(m, 'txt_5972', X - 11, X + 11, Y + 13, Y + 19, 4.6, 6.8, 'brass', 2)
    # lamp on the smokebox, two below
    def headlamp(x, y, z, s=1): q = M('l'); q.b(x - 3.4, y, z - 3, x + 3.4, y + 8, z + 3, 'enamel'); disc(q, x, y + 4.2, z - 4.6, z - 2.6, 3.3, 'brass', 6); disc(q, x, y + 4.2, z - 5, z - 4, 2.5, 'flamecore', 6, glow=15); q.cyl(x, z, 2, y + 8, y + 10, 'enamel'); q.cyl(x, z, 2.6, y + 9.6, y + 10.6, 'brass'); add(m, moved(q, (0, 0, 0), None, (x, y, z), s))
    headlamp(X, Y + 27, 13, 1.25); headlamp(X - 30, 24.4, 6, .8); headlamp(X + 30, 24.4, 6, .8)
    # boiler, bands, dome, valves, chimney
    barrel(m, X, Y, 44, 192, 29, 'crimson'); [barrel(m, X, Y, z, z + 1.4, 29.5, 'brass') for z in (43, 80, 117, 154, 190)]
    for y0, y1, r in ((78, 82, 11), (82, 88, 8.4), (88, 96, 7.6), (96, 104, 8.4), (104, 107, 9.8), (107, 110, 10.6), (110, 111.4, 9.6)): m.cyl(X, 28, r, y0, y1, 'copper' if y0 >= 104 else 'enamel', 4)
    m.cyl(X, 28, 7, 111, 111.6, 'soot', 3); m.cyl(X, 100, 10, 78, 84, 'brass', 4); m.cyl(X, 100, 8.6, 84, 90, 'brass', 4); m.cyl(X, 100, 6, 90, 93, 'brass', 4); m.cyl(X, 100, 3, 93, 95, 'brass'); [m.cyl(X + s * 4, 160, 1.8, 80, 90, 'brass') for s in (-1, 1)]; m.b(X - 8, 79, 154, X + 8, 82, 166, 'brass'); m.cyl(X + 9, 176, 1.1, 78, 90, 'brass')
    # running board, handrails, splashers
    for s in (-1, 1):
        a = X + s * 24; b = X + s * 38; long(m, min(a, b), 25, max(a, b), 27, 8, 192, 'enamel'); long(m, X + s * 38 - .6, 23.6, X + s * 38 + .6, 25.4, 8, 192, 'gold')
        [tube(m, (X + s * 30.5, Y + 12, z), (X + s * 30.5, Y + 12, z + 42), 1, 'brass') for z in (20, 62, 104, 146)]; [tube(m, (X + s * 27, Y + 11, z), (X + s * 30.6, Y + 12, z), 1.2, 'brass') for z in (20, 62, 104, 146, 188)]
        for z in (96, 142, 188 - 14):
            for i in range(7): g = math.radians(-66 + 22 * i); c = (X + s * 32, 11 + 22.5 * math.cos(g), z + 22.5 * math.sin(g)); (m.b(c[0] - 5.4, c[1] - .9, c[2] - 4.8, c[0] + 5.4, c[1] + .9, c[2] + 4.8, 'crimson', ('x', -66 + 22 * i if False else (-66 + 22 * i), c)) if c[1] > 24 else None)
            m.b(X + s * 27.6 - .5, 27, z - 17, X + s * 27.6 + .5, 31, z + 17, 'crimson')
        k = 'txt_express'; lettered(k, 128, 16, [('Hogwarts Express', .84)], '17171b', 'e2b13c', 'e2b13c') if s < 0 else None; q = M('n'); plate(q, k, 8 - 20, 8 + 20, 35.6, 41.6, 0, 1.4, 'brass'); add(m, moved(q, (s * 30.4, 0, 142), ('y', 90 if s < 0 else -90), (8, 0, 0)))
        # cylinder, piston, rods, wheels
        z0 = 42; barrel(m, X + s * 32, 11, z0, z0 + 24, 7.4, 'crimson', 6); [disc(m, X + s * 32, 11, z, z + 1.6, 7.9, 'gold' if z < 50 else 'brass', 6) for z in (z0 - .6, z0 + 23)]; disc(m, X + s * 32, 11, z0 - 2.4, z0, 3.4, 'steel', 4); m.b(X + s * 32 - 5, 18, z0 + 1, X + s * 32 + 5, 24.6, z0 + 23, 'enamel')
        for z in (24, 76 - 2): sidewheel(m, s, z if z < 30 else 74, 10 if z < 30 else 10, 'small')
        for z in (104, 146, 188): pass
        for z in (108, 150, 190): sidewheel(m, s, z, 19, 'drive')
        o = X + s * 36; tube(m, (o, 4.6, 108), (o, 4.6, 150), 2.6, 'steel', 1.4); tube(m, (o, 4.6, 150), (o, 4.6, 190), 2.6, 'steel', 1.4); [add(m, moved(disc(M('p'), 8, 4.6, 0, 3, 2.6, 'steel', 4), (o - 8, 0, z - 1.5), ('y', 90), (8, 4.6, 1.5))) for z in (108, 150, 190)]
        o2 = X + s * 37.4; tube(m, (o2, 11, 66), (o2, 11, 84), 1.8, 'steel'); m.b(o2 - 1.4, 8, 82, o2 + 1.4, 14, 87, 'steel'); tube(m, (o2, 11, 86), (o2, 5.4, 129), 2.2, 'steel', 1.4); tube(m, (o2, 5.4, 129), (o2, 4.6, 150), 2.2, 'steel', 1.4); tube(m, (o2, 20, 62), (o2, 18, 96), 1.2, 'steel'); tube(m, (o2, 18, 96), (o2, 9, 104), 1.2, 'steel'); tube(m, (o2, 8, 92), (o2, 24, 100), 1.4, 'steel')
    # cab
    for s in (-1, 1):
        a = X + s * 38; c = lambda y0, y1, z0, z1, t='crimson': m.b(min(a, a - s * 2.2), y0, z0, max(a, a - s * 2.2), y1, z1, t)
        c(22, 52, 192, 232); c(52, 76, 192, 199); c(52, 76, 220, 226); c(76, 86, 192, 230); c(52, 76, 208.6, 210.4, 'gold'); [c(y, y + 1, 192, 232, 'gold') for y in (51.4, 76)]; c(22, 52, 232, 240); tube(m, (a, 24, 250), (a, 68, 250), 1.2, 'brass'); tube(m, (a, 24, 241), (a, 62, 241), 1.2, 'brass'); [m.b(min(a, a - s * 9), y, 241, max(a, a - s * 9), y + 1.6, 250, 'enamel') for y in (-2, 8)]
        m.b(min(a + s * .1, a + s * .6), 30, 198, max(a + s * .1, a + s * .6), 31, 228, 'gold'); m.b(min(a + s * .1, a + s * .6), 46, 198, max(a + s * .1, a + s * .6), 47, 228, 'gold'); [m.b(min(a + s * .1, a + s * .6), 30, z, max(a + s * .1, a + s * .6), 47, z + 1, 'gold') for z in (198, 227)]
    for i in range(9): g = math.radians(-60 + 15 * i); R0 = 44; c = (X + R0 * math.sin(g), 52 + R0 * math.cos(g), 222); long_ = (190, 222); [m.b(c[0] - 6.2, c[1] - .9, z, c[0] + 6.2, c[1] + .9, z + 34, 'roofgrey', ('z', 60 - 15 * i - 0 if False else -(-60 + 15 * i), (c[0], c[1], z + 17))) for z in long_]
    for a in (-36, 0): m.b(X + a, 24, 192, X + a + 36, 76, 194, 'crimson'); m.b(X + a, 17, 192, X + a + 36, 22, 254, 'dark_b')
    for s in (-1, 1): disc(m, X + s * 26, 66, 190.6, 195, 6.6, 'brass', 6); disc(m, X + s * 26, 66, 190, 195.6, 5.2, 'glass', 6)
    disc(m, X, 48, 194, 198, 20, 'enamel'); m.b(X - 6, 32, 197, X + 6, 42, 199.4, 'iron'); m.b(X - 4.4, 33.4, 198.6, X + 4.4, 40.4, 200, 'fire', glow=15); [disc(m, X + a, y, 197, 199.6, 3, 'brass', 4) for a, y in ((-10, 56), (0, 60), (10, 56))]; [disc(m, X + a, y, 199.4, 199.9, 2.2, 'china', 4) for a, y in ((-10, 56), (0, 60), (10, 56))]; tube(m, (X - 14, 46, 200), (X + 4, 50, 202), 1.3, 'steel'); tube(m, (X + 12, 40, 199), (X + 12, 54, 203), 1.1, 'brass')
    # tender
    z0, z1 = 260, 366; long(m, X - 15, 8, X + 15, 20, z0, z1, 'enamel')
    for s in (-1, 1):
        a = X + s * 38; lo, hi = min(a, a - s * 3), max(a, a - s * 3); long(m, lo, 20, hi, 58, z0, z1, 'crimson'); long(m, lo - .4, 57.6, hi + .4, 60, z0, z1, 'brass'); long(m, lo - .3, 24, hi + .3, 25, z0 + 6, z1 - 6, 'gold'); long(m, lo - .3, 52, hi + .3, 53, z0 + 6, z1 - 6, 'gold'); [m.b(lo - .3, 24, z, hi + .3, 53, z + 1, 'gold') for z in (z0 + 6, z1 - 7)]
        for z in (280, 313, 346): sidewheel(m, s, z, 10, 'small')
        long(m, X + s * 32 - 4, 12, X + s * 32 + 4, 19.6, z0 + 2, z1 - 2, 'enamel')
    for z in (z0, z1 - 3):
        for a in (-38, 0): m.b(X + a, 20, z, X + a + 38, 58, z + 3, 'crimson')
    r = random.Random(4)
    for i in range(6):
        for j in range(4): x, z = X - 27 + j * 18, z0 + 12 + i * 16; h = 50 + 9 * math.sin((j + .7) * .9) + r.random() * 4; m.b(x - 11, 40, z - 10, x + 11, h, z + 10, 'coal', ('y', r.random() * 50, (x, 50, z))); m.b(x - 4, h - 1, z - 4, x + 5, h + 3, z + 4, 'coal', ('y', r.random() * 90, (x, 50, z)))
    return m
big('hogwarts_express', 'Hogwarts Express', engine(), grid=3, sound='metal')
def track(k):
    m = M('x')
    if k == 0: m.b(6.6, 6, 0, 9.4, 7, 16, 'steel'); m.b(7.5, 3, 0, 8.5, 6, 16, 'rust'); m.b(5.6, 2, 0, 10.4, 3, 16, 'rust'); [(m.b(-4, 0, z, 20, 2, z + 4.6, 'dark'), m.b(4, 1.6, z + .6, 12, 2.8, z + 4, 'iron'), m.b(4.6, 2, z + 1, 6, 4.6, z + 3.6, 'iron'), m.b(10, 2, z + 1, 11.4, 4.6, z + 3.6, 'iron')) for z in (1.6, 9.6)]
    else: [m.b(0, 0, z, 16, 2, z + 4.6, 'dark') for z in (1.6, 9.6)]
    return m
prop('railway_track', 'Railway Track', [track(0), track(1)], (0, 0, 0, 16, 7, 16), high=0, solid=False, sound='metal')
m = M('x'); [m.b(x, 0, 4, x + 3, 15, 8, 'dark') for x in (-20, 33)]; [m.b(a, 8, 2, a + 30, 16, 6, 'crimson') for a in (-22, 8)]; [(disc(m, x, 12, -5, 2, 2.6, 'steel', 4), disc(m, x, 12, -7, -5, 6, 'steel', 6)) for x in (-19, 35)]; [tube(m, (x, 12, 6), (x, 0, 22), 3, 'dark') for x in (-18, 34)]; m.b(-4, 16, 3, 20, 20, 5, 'china'); [m.b(x, 16, 2.8, x + 5, 20, 3.2, 'candy_r', ('z', 30, (x, 18, 3))) for x in (-1, 11)]; big('buffer_stop', 'Buffer Stop', m, sound='metal')
# ---------- carriages: a wall column is one wide and four high, outside = north
def column(k):
    """0 and 1: left and right half of a window, 2: pier, 3: door, 4: doorway standing open."""
    m = M('x'); c, t = 'crimson', 'gold'
    if k == 4:
        for y in (0, 32): m.b(-1, y, 6, 1, y + 32 - (16 if y else 0), 12, c); m.b(15, y, 6, 17, y + 32 - (16 if y else 0), 12, c)
        m.b(-1, 46, 5, 17, 64, 11, 'creampaint'); m.b(-1, 46, 4.6, 17, 47.2, 11.4, t); q = M('d'); q.b(0, 1, 0, 15, 22, 1.6, c); q.b(0, 38, 0, 15, 45, 1.6, c); q.b(0, 22, 0, 3, 38, 1.6, c); q.b(12, 22, 0, 15, 38, 1.6, c); q.b(3, 22, .6, 12, 38, 1, 'glass'); q.b(12, 18, -.8, 14, 19, 2.4, 'brass'); add(m, moved(q, (15.4, 0, 5), ('y', 84), (0, 0, 0))); return m
    for y0, y1, mt in ((0, 20, c), (44, 48, c), (48, 64, 'creampaint')): m.b(0, y0, 6, 16, y1, 11, mt)
    m.b(0, 19, 5.3, 16, 20, 11.2, t); m.b(0, 2, 5.5, 16, 3, 6, t); m.b(0, 47.4, 5.3, 16, 48.4, 11, t); m.b(0, 62, 3.6, 16, 63.6, 8, 'iron')
    if k in (0, 1):
        s = k == 0; m.b(0 if not s else 12.6, 20, 6, 3.4 if not s else 16, 44, 11, c); m.b(0 if s else 3.4, 20, 9, 12.6 if s else 16, 44, 9.6, 'glass'); a, b = (0, 12.6) if s else (3.4, 16); m.b(a, 20, 5, b, 21.6, 11, 'brass'); m.b(a, 42.6, 5.4, b, 44, 11, 'brass'); m.b(a if not s else 11.4, 21, 5.4, a + 1.2 if not s else 12.6, 43, 11, 'brass'); m.b(a if not s else 7.6, 20, 11, a + 5 if not s else 12.6, 44, 12.4, 'drape_r'); m.b(a, 41, 11, b, 44.4, 13, 'cloth_y'); m.b(a, 34.6, 8.6, b, 35.4, 10, 'brass')
    if k == 2: m.b(0, 20, 6, 16, 44, 11, c); m.b(3, 5, 5.4, 13, 6, 6, t); m.b(3, 16, 5.4, 13, 17, 6, t); m.b(3, 5, 5.4, 4, 17, 6, t); m.b(12, 5, 5.4, 13, 17, 6, t)
    if k == 3: m.b(0, 20, 6, 2.6, 44, 11, c); m.b(13.4, 20, 6, 16, 44, 11, c); m.b(2.6, 20, 8.4, 13.4, 44, 9, 'glass'); m.b(0, 0, 4.6, .9, 47, 7, 'iron'); m.b(15.1, 0, 4.6, 16, 47, 7, 'iron'); m.b(2, 20, 5.4, 14, 21.2, 9, 'brass'); m.b(11.6, 15.4, 4, 14.4, 16.6, 6, 'brass'); tube(m, (1.8, 22, 4.6), (1.8, 36, 4.6), .8, 'brass'); [m.b(.6, y, 5, 2.4, y + 2.4, 6.2, 'brass') for y in (6, 38)]; m.b(1, -3, 1.6, 15, -1.6, 8, 'dark')
    return m
big('carriage_wall', 'Carriage Wall', [column(i) for i in range(5)], sound='metal')
def coachroof():
    m = M('x'); R0 = 62
    for i in range(7): g = -36 + 12 * i; a = math.radians(g); c = (8 + R0 * math.sin(a), R0 * math.cos(a) - 48, 16); [m.b(c[0] - 6.8, c[1] - 1, z, c[0] + 6.8, c[1] + 1, z + 16, 'roofgrey', ('z', -g, (c[0], c[1], z + 8))) for z in (0, 16)]
    m.b(-28, 0, 0, 8, 1.6, 32, 'creampaint'); m.b(8, 0, 0, 44, 1.6, 32, 'creampaint'); q = M('v'); q.cyl(8, 16, 3, 13, 17.6, 'iron', 3); q.cyl(8, 16, 4.6, 17.4, 18.8, 'iron', 3); add(m, q); [m.b(x, -1.4, 0, x + 2, 1, 32, 'brass') for x in (-35, 49)]; return m
big('carriage_roof', 'Carriage Roof', coachroof(), grid=3, sound='metal')
def coachend():
    m = M('x')
    for a, w in ((-32, 24), (24, 24)): m.b(a, 0, 5, a + w, 46, 11, 'crimson') if 0 else [m.b(a, y, 5, a + w, y + 32, 11, 'crimson') for y in (0, 32)]
    m.b(-8, 48, 5, 24, 64, 11, 'crimson'); [m.b(x, 0, -3, x + 3, 48, 6, 'leather_d') for x in (-9, 22)] if 0 else [m.b(x, y, z, x + 3, y + 25, z + 1.8, 'leather_d') for x in (-9, 22) for z in (-4, -1, 2) for y in (0, 25)]; [m.b(-9, 49, z, 25, 52, z + 1.8, 'leather_d') for z in (-4, -1, 2)]; m.b(-7, 0, -4, 23, 1.4, 10, 'dark'); [tube(m, (x, 6, 4), (x, 50, 4), 1, 'brass') for x in (-28, 44)]; return m
big('carriage_end', 'Carriage End', coachend(), sound='metal')
def bogie():
    m = M('x'); [sidewheel(m, s, z, 10, 'small') for s in (-1, 1) for z in (-10, 26)]; [(m.b(8 + s * 36 - 1.6, -2, -24, 8 + s * 36 + 1.6, 4, 8, 'enamel'), m.b(8 + s * 36 - 1.6, -2, 8, 8 + s * 36 + 1.6, 4, 40, 'enamel'), [m.b(8 + s * 37 - 2, -3, z - 3.4, 8 + s * 37 + 2, 5, z + 3.4, 'iron') for z in (-10, 26)], [m.b(8 + s * 37 - 1.4, 3.6 + i * 1.1, 1 + i * 1.6, 8 + s * 37 + 1.4, 4.6 + i * 1.1, 15 - i * 1.6, 'steel') for i in range(4)]) for s in (-1, 1)]; [m.b(x, -2, 4, x + 36, 4, 12, 'enamel') for x in (-28, 8)]; return m
big('carriage_bogie', 'Carriage Wheels', bogie(), grid=3, sound='metal', solid=False)
lettered('txt_coach', 128, 16, [('HOGWARTS  EXPRESS', .8)], 'd9c9a0', '6d1317'); m = M('x'); plate(m, 'txt_coach', -15, 31, 3, 11, 14.6, 16, 'creampaint'); prop('carriage_name', 'Carriage Lettering', m, (0, 3, 14, 16, 11, 16), solid=False)
def trainseat(s):
    m = M('x'); m.b(0, 0, 4, 16, 6, 15, 'dark'); m.b(0, 6, 2.4, 16, 9.6, 14, 'cloth_r'); m.b(0, 8, 13, 16, 26, 16, 'dark'); m.b(0, 10, 11, 16, 24, 14, 'cloth_r', ('x', -6, (8, 10, 13))); [m.b(x - .5, y, 10.4, x + .5, y + 1, 11.4, 'gold', ('x', -6, (8, 10, 13))) for x in (4, 12) for y in (13, 17, 21)]; m.b(0, 25, 12.6, 16, 27, 16, 'walnut')
    if s: x = 0 if s < 0 else 13.4; m.b(x, 9, 3, x + 2.6, 14, 14, 'cloth_r'); m.b(x - .2, 14, 2.4, x + 2.8, 15.2, 14, 'walnut')
    return m
prop('train_seat', 'Buttoned Train Seat', [trainseat(s) for s in (-1, 0, 1)], (0, 0, 2, 16, 10, 16), sound='wool')
def luggage(k):
    m = M('x'); [tube(m, (0, 2, z), (16, 2, z), .8, 'brass') for z in (4, 7, 10, 13)]; tube(m, (0, 5, 3.4), (16, 5, 3.4), .9, 'brass'); [tube(m, (x, 2, 3.4), (x, -2, 15.6), .8, 'brass') for x in (2, 14)]; [tube(m, (x, 2, 3.6), (x, 5, 3.4), .6, 'brass') for x in (2, 14)]
    if k: trunk(m, 8, 9, 2.6, 13, 7, 7, ('leather', 'cloth_forest')[k - 1], 6)
    return m
def trunk(m, x, z, y, w, h, d, c, a=0, t='brass'):
    q = M('t'); q.b(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, c); q.b(x - w / 2 - .2, y + h * .62, z - d / 2 - .2, x + w / 2 + .2, y + h * .7, z + d / 2 + .2, 'leather_d')
    for s in (-.34, .34): q.b(x + w * s - .8, y - .05, z - d / 2 - .3, x + w * s + .8, y + h + .3, z + d / 2 + .3, 'leather_d')
    for a_ in (-1, 1):
        for b in (-1, 1):
            for yy in (y, y + h - 1.4): q.b(x + a_ * w / 2 - .9, yy - .2, z + b * d / 2 - .9, x + a_ * w / 2 + .9, yy + 1.6, z + b * d / 2 + .9, t)
    q.b(x - 1, y + h * .5, z - d / 2 - .6, x + 1, y + h * .8, z - d / 2, t); q.b(x - 2, y + h, z - .6, x + 2, y + h + .9, z + .6, 'leather_d'); return add(m, moved(q, (0, 0, 0), ('y', a), (x, y, z)))
prop('luggage_rack', 'Luggage Rack', [luggage(i) for i in range(3)], (0, 0, 3, 16, 9, 16), solid=False, sound='metal')
def pile(k):
    m = M('x')
    if k == 0: trunk(m, 8, 9, 0, 15, 8, 9, 'leather', 4); trunk(m, 7.4, 8.6, 8.2, 12, 6, 8, 'cloth_forest', -9); trunk(m, 8.6, 9, 14.6, 9, 4.4, 6, 'cloth_plum', 14)
    if k == 1: trunk(m, 5, 9, 0, 9.6, 12, 9, 'cloth_night', -6); trunk(m, 12, 6, 0, 8, 6, 6, 'leather', 20); hat(m, 12, 6.2, 6, 'cloth_black', 'cloth_r', 3.6)
    if k == 2: trunk(m, 8, 9, 0, 14, 9, 9, 'cloth_wine' if 0 else 'cherry', 0); cagebits(m, 8, 9.2, 9, 1); 
    return m
def cagebits(m, x, y, z, s=1):
    q = M('c'); q.cyl(x, z, 4.4, y, y + 1, 'brass', 3); [tube(q, (x + 4 * math.cos(i * .628), y + 1, z + 4 * math.sin(i * .628)), (x + 4 * math.cos(i * .628), y + 8, z + 4 * math.sin(i * .628)), .4, 'brass') for i in range(10)]; [tube(q, (x + 4 * math.cos(i * 1.256), y + 8, z + 4 * math.sin(i * 1.256)), (x, y + 11, z), .4, 'brass') for i in range(5)]; ringy(q, x, z, y + 7.6, y + 8.3, 4.4, .6, 'brass'); q.ball(x, y + 11.6, z, .8, 'brass'); add(q, moved(owl(2, 'owl_snow', 'china', .5), (x - 8, y + 1, z - 8), None)); return add(m, moved(q, (0, 0, 0), None, (x, y, z), s))
prop('trunk_pile', 'Pile of Trunks', [pile(i) for i in range(3)], (1, 0, 2, 15, 14, 14))
m = M('x'); [wheel(m, x, 5, z, z + 1.6, 5, 1.2, 6, 'blackiron', 'brass', None, 10, .8) for x in (-9, 20) for z in (1, 13.4)]; [m.b(-14 + i * 10, 9, 1, -4.4 + i * 10, 10.4, 15, 'weather') for i in range(4)]; [tube(m, (25, 10, z), (31, 26, z), 1.2, 'blackiron') for z in (2, 14)]; tube(m, (31, 26, 2), (31, 26, 14), 1.4, 'brass'); trunk(m, -4, 8, 10.4, 15, 9, 10, 'leather', 5); trunk(m, 13, 7.6, 10.4, 13, 7, 9, 'cloth_forest', -8); trunk(m, -3, 8, 19.8, 11, 6, 8, 'cloth_plum', -12); cagebits(m, 13, 17.8, 8, 1.1); prop('luggage_trolley', 'Luggage Trolley', m, (0, 0, 0, 16, 16, 16))
# ---------- station
def clockface():
    m = M('x'); disc(m, 8, 8, 14.6, 16, 22, 'creampaint', 12); ringz(m, 8, 8, 12.4, 16, 24, 3, 'blackiron', 24); ringz(m, 8, 8, 13, 16, 21.4, .8, 'brass', 24)
    for i in range(12): w, l = (1.6, 5) if i % 3 == 0 else (1, 3.2); m.b(8 - w / 2, 8 + 19.4 - l, 14, 8 + w / 2, 8 + 19.4, 14.8, 'ink', ('z', 30 * i, (8, 8, 14)))
    return m
def hand(l, w): m = M('x'); m.b(8 - w / 2, 5, 12.6, 8 + w / 2, 8 + l, 13.2, 'ink'); m.b(8 - w, 8 + l * .55, 12.6, 8 + w, 8 + l * .7, 13.2, 'ink'); disc(m, 8, 8, 12.2, 13.6, 1.6, 'brass', 4); return m
prop('station_clock', 'Station Clock', clockface(), (0, 0, 12, 16, 16, 16), solid=False, sound='metal', kind='clock'); prop('clock_hand', 'Clock Hand', [hand(11, 2.2), hand(17, 1.4)], (6, 0, 12, 10, 16, 14), solid=False, sound='metal')
lettered('txt_hogsmeade', 128, 32, [('HOGSMEADE', .8)], '2b4a32', 'efe6c8', 'efe6c8'); m = M('x'); [m.b(x, 0, 7, x + 2, 23, 9, 'creampaint') for x in (-13, 27)]; [m.b(x - .5, 23, 6.5, x + 2.5, 25, 9.5, 'cloth_forest') for x in (-13, 27)]; plate(m, 'txt_hogsmeade', -15.6, 31.6, 9, 20, 6.4, 8, 'cloth_forest'); [m.b(-16, y, 5.8, 31.9, y + 1, 9, 'creampaint') for y in (8.4, 20)]; prop('station_board', 'Hogsmeade Name Board', m, (0, 0, 6, 16, 20, 10))
def pillar_(k):
    m = M('x'); m.cyl(8, 8, 4, 0, 3, 'cloth_forest', 3); m.cyl(8, 8, 2, 3, 40, 'cloth_forest', 3); m.cyl(8, 8, 2, 40, 76, 'cloth_forest', 3); [m.cyl(8, 8, 2.8, y, y + 1.4, 'creampaint', 3) for y in (12, 52)]; m.cyl(8, 8, 4, 73, 76, 'creampaint', 3)
    for a in (0, 90, 180, 270):
        q = M('b'); p = [(8, 54, 6)] + [(8, 54 + 20 * math.sin(t), 6 - 18 + 18 * math.cos(t)) for t in (.4, .8, 1.2, 1.57)]; [tube(q, p[i], p[i + 1], 1.3, 'cloth_forest') for i in range(4)]; q2 = M('r'); ringz(q2, 8, 68, 7.5, 8.5, 4, .9, 'creampaint', 10); add(q, moved(q2, (0, 0, -7), ('y', 90))); add(m, moved(q, (0, 0, 0), ('y', a), (8, 0, 8)))
    return m
big('canopy_column', 'Iron Canopy Column', pillar_(0), sound='metal')
m = M('x'); m.b(0, 13, 7, 16, 16, 9, 'cloth_forest'); [(m.b(x, 5 if i % 2 == 0 else 7, 7.4, x + 3.9, 13.4, 8.6, 'cloth_forest' if i % 2 == 0 else 'creampaint'), m.b(x + 1.95 - 1.4, (5 if i % 2 == 0 else 7) - 1.4, 7.4, x + 1.95 + 1.4, (5 if i % 2 == 0 else 7) + 1.4, 8.6, 'cloth_forest' if i % 2 == 0 else 'creampaint', ('z', 45, (x + 1.95, 5 if i % 2 == 0 else 7, 8)))) for i, x in enumerate((0, 4, 8, 12))]; prop('dagger_board', 'Dagger Board', m, (0, 4, 7, 16, 16, 9), solid=False)
def ticket():
    m = M('x'); m.b(-16, -16, 8, 32, 0, 12, 'spruce_u'); m.b(-16, 0, 4, 32, 1.8, 14, 'oak'); [m.b(x, 1.8, 8, x + 6, 31, 12, 'spruce_u') for x in (-16, 26)]; m.b(-10, 25, 8, 26, 31, 12, 'spruce'); [tube(m, (x, 5, 10), (x, 25, 10), .8, 'brass') for x in range(-8, 26, 4)]; tube(m, (-10, 15, 10), (26, 15, 10), .8, 'brass'); [m.b(x, 1.8, 9, x + 1.4, 5, 11, 'brass') for x in (-1, 15.6)]; m.b(-1, 4.6, 9, 17, 5.6, 11, 'brass'); m.b(2, 1.8, 5, 8, 2.1, 8, 'page'); lettered('txt_tickets', 64, 16, [('TICKETS', .9)], '2b4a32', 'efe6c8', 'efe6c8'); plate(m, 'txt_tickets', -6, 22, 25.6, 30.4, 7.2, 8, 'spruce', 3); m.cyl(-8, 7, 1.6, 1.8, 2.6, 'brass'); m.ball(-8, 3.2, 7, 1.2, 'brass'); return m
big('ticket_window', 'Ticket Window', ticket())
lettered('txt_times', 128, 128, [('TRAINS', .2), ('London  11.00', .17), ('Village  7.02', .17), ('Return  10.30', .17), ('No dragons', .15)], 'e6d9b4', '2a2420'); m = M('x'); m.b(-4, -2, 14.6, 20, 22, 16, 'dark'); plate(m, 'txt_times', -2.6, 18.6, -.6, 20.6, 14, 14.8, 'paper', 3); prop('timetable', 'Timetable', m, (0, 0, 14, 16, 16, 16), solid=False)
m = carcass('spruce'); trunk(m, 4.4, 11.4, 1, 6, 4, 5, 'leather', 5); m.b(9, 1, 9, 14, 3.4, 13, 'cloth_plum', ('y', 12, (11, 1, 11))); hat(m, 4.6, 9, 11.4, 'cloth_forest', 'cloth_y', 2.6); m.cyl(9.4, 11, 1, 9, 14, 'cloth_black'); tube(m, (13, 9, 10), (14.4, 15, 14), .6, 'dark'); tube(m, (13.2, 9.8, 10.4), (14, 13, 12.6), 1.6, 'cloth_r'); prop('lost_property', 'Lost Property', m, (0, 0, 7, 16, 16, 16))
