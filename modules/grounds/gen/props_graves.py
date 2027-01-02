# The graveyard. Stones come in eight shapes and four turns of 22.5 degrees, which with the four directions makes sixteen.
def stone(k, c, d):
    m = M('x'); m.b(2, 0, 5.6, 14, 2, 11.4, d)
    if k == 0: m.b(3.2, 2, 6.8, 12.8, 13, 9.8, c); [m.b(3.2 + i * .9 if i < 4 else 0, 13 + i * 1.1, 6.8, 12.8 - i * .9 if i < 4 else 0, 14.1 + i * 1.1, 9.8, c) for i in range(4)]; m.b(4.6, 6, 6.4, 11.4, 6.6, 6.9, d); m.b(4.6, 8, 6.4, 11.4, 8.6, 6.9, d); m.b(5.6, 10.4, 6.4, 10.4, 13, 6.9, d)                                                                    # arched
    if k == 1: m.b(3, 2, 6.6, 13, 8, 9.8, c); m.b(3, 8, 6.6, 8, 11, 9.8, c); m.b(3, 11, 6.6, 5.4, 13, 9.8, c); m.b(7, 0, 1, 14, 3, 5.4, c, {'x': 12, 'y': 24, 'z': 8, 'origin': [10, 1, 3]}); m.b(4.6, 5, 6.2, 11.4, 5.6, 6.7, d)                                                                                                       # broken, its head lies in front
    if k == 2: q = M('q'); q.b(3.6, 0, 6.8, 12.4, 15, 9.4, c); q.b(4.6, 15, 6.8, 11.4, 16.6, 9.4, c); q.b(5, 9, 6.4, 11, 13.4, 6.9, d); [q.b(5, y, 6.4, 11, y + .6, 6.9, d) for y in (4, 6)]; add(m, moved(q, (0, 0, 0), {'x': -14, 'y': 0, 'z': 9}, (8, 0, 8)))                                                                          # leaning
    if k == 3:                                                              # celtic cross
        m.b(4.4, 2, 6, 11.6, 5, 10.4, c); m.b(6.6, 5, 7, 9.4, 27, 9.6, c); m.b(2, 18, 7, 14, 21, 9.6, c); ringz(m, 8, 19.5, 7.2, 9.4, 5, 1.5, c, 12); disc(m, 8, 19.5, 6.6, 7.2, 1.3, d, 4); m.b(7.4, 7, 6.7, 8.6, 15, 7.1, d)
    if k == 4: m.b(3.4, 2, 4, 12.6, 5, 12, c); m.b(4.4, 5, 5, 11.6, 9, 11, c); [m.b(5.2 + i * .35, 9 + i * 5, 5.4 + i * .35, 10.8 - i * .35, 14 + i * 5, 10.6 - i * .35, c) for i in range(4)]; m.b(6.8, 29, 6.8, 9.2, 30.6, 9.2, c); m.b(5.8, 5.6, 4.7, 10.2, 8.4, 5.1, d)                                                            # obelisk
    if k == 5: m.b(1, 0, -4, 15, 2, 14, d); [m.b(x, 2, z, x + 2.4, 8, z + 2.4, c) for x in (1.6, 12) for z in (-3, 10.6)]; m.b(5, 2, -1, 11, 8, 11, d); m.b(.4, 8, -4.6, 15.6, 10, 14.6, c, ('z', 2, (8, 8, 5))); m.b(4, 10, 0, 12, 10.4, 9, d, ('z', 2, (8, 8, 5)))                                                               # table tomb
    if k == 6: m.b(5, 2, 7, 11, 7.4, 9.4, c); m.b(5.8, 7.4, 7, 10.2, 8.6, 9.4, c); m.ball(8, 9.6, 8, 1.3, c); [m.b(8 + s * 1.2, 8.6, 8, 8 + s * 4, 10.4, 8.6, c, ('z', s * 20, (8, 9, 8))) for s in (-1, 1)]; m.cyl(12.4, 5, .9, 0, 2, 'china'); m.ball(12.4, 3, 5, 1, 'dryleaf')                                                      # small stone of a child
    if k == 7:                                                              # mourning angel
        m.b(3, 2, 4, 13, 9, 12, c); m.b(2.4, 9, 3.4, 13.6, 10.4, 12.6, d); m.b(4.6, 10.4, 5, 11.4, 17, 11, c); m.b(5.2, 17, 5.6, 10.8, 23, 10, c); m.b(6, 22.6, 4.6, 10, 27, 8.8, c, ('x', -18, (8, 23, 7))); m.b(5.6, 23, 6, 10.4, 27.6, 9.6, c, ('x', -18, (8, 23, 7))); [m.b(8 + s * 2.8 - .9, 15, 3.6, 8 + s * 2.8 + .9, 21.6, 5.8, c, {'x': -16, 'y': 0, 'z': -s * 16, 'origin': [8 + s * 2.8, 21, 5]}) for s in (-1, 1)]; [m.b(8 + s * (3 + i * 2.2) - 1.3, 12 + i * 2.6, 10.4, 8 + s * (3 + i * 2.2) + 1.3, 26 + i * 1.6, 11.6, c, ('z', -s * 12, (8 + s * 3, 20, 11))) for s in (-1, 1) for i in range(3)]
    return m
def graves(c, d): return [moved(stone(k, c, d), (0, 0, 0), ('y', -22.5 * t) if t else None) for k in range(8) for t in range(4)]
prop('gravestone', 'Old Gravestone', graves('stone', 'stonedark'), (2, 0, 5, 14, 14, 11), sound='stone', high=2); prop('mossy_gravestone', 'Mossy Gravestone', graves('stone_moss', 'dark_moss'), (2, 0, 5, 14, 14, 11), sound='stone', high=2); prop('cracked_gravestone', 'Cracked Gravestone', graves('stone_crack', 'granite'), (2, 0, 5, 14, 14, 11), sound='stone', high=2)
def reaper():
    """The Riddle tomb: plinth two blocks high, above it a hooded figure with wings and a scythe whose shaft can hold somebody. 3 wide, 7 high with the plinth. Looks north."""
    m = M('x'); c, d = 'granite', 'stonedark'; X = 8
    for i, (r, y0, y1) in enumerate(((27, 0, 5), (24, 5, 9), (20, 9, 27), (23, 27, 31))): [m.b(X + a, y0, X + b, X + a + r, y1, X + b + r, d if i != 2 else c) for a in (-r, 0) for b in (-r, 0)]
    lettered('txt_riddle', 64, 16, [('TOM RIDDLE', .8)], '55585c', 'b9bcc0'); plate(m, 'txt_riddle', X - 15, X + 15, 15, 23, 8 - 20.8, 8 - 19.8, 'marble', 3)
    # robe: falls in folds, narrower above
    for i, (y0, y1, w, t) in enumerate(((31, 44, 13, 10), (44, 58, 11, 8.4), (58, 72, 9.4, 7), (72, 84, 10.4, 6.6))): m.b(X - w, y0, 8 - t, X + w, y1, 8 + t, c)
    for i in range(7): x = X - 12 + i * 4; m.b(x - 1.1, 31, -4.6 + abs(i - 3) * .5, x + 1.1, 66 - i % 3 * 7, -.6, d if i % 2 else c, ('x', 3, (x, 31, -2)))
    m.b(X - 12.6, 78, 1, X + 12.6, 86, 15, c, None); [m.b(X + s * 11 - 4, 74, 2, X + s * 11 + 4, 84.6, 14, c, ('z', -s * 18, (X + s * 11, 80, 8))) for s in (-1, 1)]
    # hood and skull
    m.b(X - 8, 84, 2, X + 8, 103, 16, c); m.b(X - 7.4, 101, 3.4, X + 7.4, 107, 15, c, ('x', -8, (X, 103, 9))); [m.b(X + s * 6.6 - 1.8, 83, -3.4, X + s * 6.6 + 1.8, 104, 4, c, ('z', s * 4, (X + s * 6.6, 90, 0))) for s in (-1, 1)]; m.b(X - 7.8, 101, -4.4, X + 7.8, 105, 6, c, ('x', -6, (X, 103, 0))); m.b(X - 6, 84, 1.6, X + 6, 101.6, 2.4, 'ink')
    m.b(X - 4.6, 91, -1.6, X + 4.6, 100, 3, 'bone'); m.b(X - 3, 87, -1.4, X + 3, 91.4, 2.4, 'bone'); [m.b(X + s * 2.2 - 1.5, 94, -2, X + s * 2.2 + 1.5, 97, -1.4, 'ink') for s in (-1, 1)]; m.b(X - .8, 91.6, -2, X + .8, 93.6, -1.4, 'ink'); [m.b(X - 2.6 + i * 1.2, 88.6, -1.9, X - 1.9 + i * 1.2, 90.4, -1.2, 'ink') for i in range(5)]
    # wings
    for s in (-1, 1):
        for i in range(6): a = 8 + i * 11; L = 52 - i * 3.4; tube(m, (X + s * 9, 82, 14), (X + s * (9 + L * math.sin(math.radians(a + 6))), 82 + L * math.cos(math.radians(a + 6)) * (1 if i < 5 else .8), 17 + i * .5), 9.5, d if i % 2 else c, 1.8)
        tube(m, (X + s * 8, 78, 13.4), (X + s * 16, 104, 14.4), 3.4, c); tube(m, (X + s * 16, 104, 14.4), (X + s * 20, 128, 15), 2.6, c)
    # arms and bony hands hold the shaft across the body
    for s, hy, hx in ((-1, 62, -15), (1, 76, 15)):
        tube(m, (X + s * 12, 80, 6), (X + hx, hy + 3, -6), 6, c); tube(m, (X + hx - s * 1, hy + 6, -4.6), (X + hx, hy - 4, -7), 7.6, c, 4) if 0 else None; [tube(m, (X + hx - 2.4 + i * 1.5, hy + 4, -8), (X + hx - 2.4 + i * 1.5, hy - .6, -11.4), 1, 'bone') for i in range(4)]; m.b(X + hx - 2.8, hy + 1, -9, X + hx + 2.8, hy + 4.6, -5, 'bone')
    p, q = np.array((X - 26, 46, -9.4)), np.array((X + 24, 100, -9.4)); tube(m, p, (p + q) / 2, 2.2, 'deadwood'); tube(m, (p + q) / 2, q, 2.2, 'deadwood'); tube(m, p * .0 + q - 2, q + 1.6, 3.4, 'rust')
    for i in range(7): a0, a1 = math.radians(40 + i * 17), math.radians(40 + (i + 1) * 17); c0 = np.array((X - 4, 74, -9.4)); R0 = 38; f = lambda a: c0 + R0 * np.array((math.cos(a), math.sin(a) * .9, 0)); tube(m, f(a0), f(a1), 6.6 - i * .85, 'steel', .9); tube(m, f(a0) + (0, -1.2, 0), f(a1) + (0, -1.2, 0), 7 - i * .9, 'rust', .5)
    return m
big('riddle_statue', 'Winged Statue with a Scythe', reaper(), sound='stone')
# ---------- iron fence: post and arms like the game's own bars; written by hand because it connects
def rail(k):
    m = M('x')
    if k == 'post': m.b(6.9, 0, 6.9, 9.1, 24, 9.1, 'blackiron'); m.b(6.3, 0, 6.3, 9.7, 1.6, 9.7, 'stone_moss'); m.ball(8, 25.2, 8, 1.4, 'blackiron'); return m
    t = 'rust' if k in (1, 3) else 'blackiron'; [m.b(7.5, y, 0, 8.5, y + 1, 7.4, t) for y in ((4, 17) if k != 2 else (4,))]
    for i, z in enumerate((1.6, 4.6)):
        if k == 2 and i == 0: q = M('b'); q.b(7.6, 0, z - .4, 8.4, 15, z + .4, 'rust'); add(m, moved(q, (0, 0, 0), ('x', 24), (8, 2, z))); continue
        if k == 3 and i: m.b(7.6, 0, z - .4, 8.4, 9, z + .4, t, ('z', 9, (8, 0, z))); continue
        m.b(7.6, 1, z - .4, 8.4, 21, z + .4, t); m.b(7.3, 21, z - .8, 8.7, 22.4, z + .8, t); m.b(7.6, 22.4, z - .4, 8.4, 24.4, z + .4, t)
    return m
for k in ('post', 0, 1, 2, 3): write(rail(k), f'grave_railing_{k}')
js('blockstates/grave_railing.json', {'multipart': [{'apply': {'model': T('g/grave_railing_post')}}] + [{'when': {f: 'true'}, 'apply': [{'model': T(f'g/grave_railing_{k}'), 'weight': w, **({'y': r} if r else {})} for k, w in ((0, 5), (1, 3), (2, 1), (3, 1))]} for f, r in ROT.items()]}); iv = join('x', rail('post'), rail(0), moved(rail(1), (0, 0, 0), ('y', 180))); write(iv, 'grave_railing_item'); item('grave_railing', T('g/grave_railing_item'))
row('grave_railing', 'Wrought Iron Railing', 1, shape=None, mask=None, light=0, high=3, solid=True, sound='metal', lit=False, kind='railing')
def gate():
    """Two leaves, standing open to the inside (south), between posts with an arch. The way is three wide."""
    m = M('x')
    for s in (-1, 1):
        x = 8 + s * 32; [m.b(x - 7, y, 1, x + 7, y + 28, 15, 'dark_moss' if y == 0 else 'stonedark') for y in (0, 28)]; m.b(x - 9, 56, -1, x + 9, 60, 17, 'stone_moss'); m.b(x - 8.4, 0, -.4, x + 8.4, 5, 16.4, 'stone_moss'); m.ball(x, 65, 8, 5.6, 'stonedark')
        q = M('l'); [q.b(0, y, -.7, 22, y + 1.4, .7, t) for y, t in ((4, 'blackiron'), (26, 'rust'), (40, 'blackiron'))]; [(q.b(a, 2, -.5, a + 1, 25, .5, 'blackiron'), q.b(a, 25, -.5, a + 1, 47 + a * .35, .5, 'blackiron' if a % 3 else 'rust'), q.b(a - .5, 47 + a * .35, -.5, a + 1.5, 49 + a * .35, .5, 'blackiron')) for a in range(1, 22, 4)]; q2 = M('r'); ringz(q2, 11, 33, -.5, .5, 5, 1, 'blackiron', 12); add(q, q2)
        q = moved(q, (x - s * 7, 0, 12), ('y', -72 if s < 0 else 180 + 64), (0, 0, 0)); add(m, q)
    p = [(8 + 27 * math.cos(a), 58 + 17 * math.sin(a), 8) for a in np.linspace(0, math.pi, 11)]; [tube(m, p[i], p[i + 1], 1.5, 'blackiron') for i in range(10)]; p2 = [(8 + 27 * math.cos(a), 52 + 13 * math.sin(a), 8) for a in np.linspace(0, math.pi, 11)]; [tube(m, p2[i], p2[i + 1], 1.2, 'rust' if i % 4 == 1 else 'blackiron') for i in range(10)]; [tube(m, p[i], p2[i], 1, 'blackiron') for i in range(1, 10)]; [tube(m, p[i], (p[i][0], p[i][1] + 6, 8), .9, 'blackiron') for i in (3, 5, 7)]; tube(m, (8, 65, 8), (8, 60, 8), .6, 'iron'); return m
big('graveyard_gate', 'Graveyard Gate', gate(), sound='metal')
# ---------- dead things and the chapel
def twigs(k):
    m = M('x'); r = random.Random(20 + k)
    def grow(p, v, L, w, n):
        q = p + v * L; tube(m, p, q, w, 'deadwood' if k % 2 == 0 else 'bark')
        if n: [grow(p + v * L * t, (lambda u: u / np.linalg.norm(u))(v + np.array([r.uniform(-.8, .8), r.uniform(-.1, .7), r.uniform(-.8, .8)])), L * .62, w * .6, n - 1) for t in (.55, 1)]
    for i in range(2 + k % 2): a = r.random() * 6.28; grow(np.array((8., 1. if k < 4 else 8., 8.)), (lambda u: u / np.linalg.norm(u))(np.array((.55 * math.cos(a), .9 if k < 4 else .25, .55 * math.sin(a)))), 11, 2.2, 2)
    return m
prop('bare_twigs', 'Bare Twigs', [twigs(i) for i in range(6)], (4, 0, 4, 12, 14, 12), solid=False)
def blades(k):
    m = M('x'); r = random.Random(60 + k); c = ('straw', 'dryleaf', 'reeddark', 'straw')[k]
    for i in range(13): x, z = 1 + r.random() * 14, 1 + r.random() * 14; h = (5, 9, 12, 14)[k] * (.6 + r.random() * .7); tube(m, (x, 0, z), (x + r.uniform(-2, 2), h, z + r.uniform(-2, 2)), .55, c if i % 3 else 'dryleaf', .2)
    return m
prop('withered_grass', 'Withered Grass', [blades(i) for i in range(4)], (1, 0, 1, 15, 9, 15), solid=False, sound='grass')
def crow(k):
    m = M('x'); m.b(6, 2, 5, 10, 5.6, 11, 'ink', ('x', 12, (8, 4, 8))); m.b(6.6, 3, 10.4, 9.4, 4.4, 14.6, 'ink', ('x', 14, (8, 4, 10))); [m.b(8 + s * 1 - .25, 0, 7, 8 + s * 1 + .25, 2.4, 7.5, 'iron') for s in (-1, 1)]; h = M('h'); h.b(6.6, 5, 3.6, 9.4, 7.8, 6.6, 'ink'); h.b(7.5, 5.6, 1.4, 8.5, 6.5, 3.8, 'iron'); [h.b(8 + s * 1.4 - .1, 6.4, 4.2, 8 + s * 1.4 + .1, 7, 4.8, 'china') for s in (-1, 1)]; add(m, moved(h, (0, 0, 0), ('y', (0, 48, -36)[k]), (8, 5, 6))); [m.b(8 + s * 2 - .4, 2.6, 5.6, 8 + s * 2 + .4, 5.2, 12, 'enamel', ('x', 12, (8, 4, 8))) for s in (-1, 1)]; return m
prop('sitting_crow', 'Crow', [crow(i) for i in range(3)], (5, 0, 3, 11, 8, 14), solid=False, sound='wool')
def tracery():
    """Pointed window five high, three wide, half of its stone bars broken out."""
    m = M('x'); s_ = 'stone_moss'; [m.b(x, y, 5, x + 4, y + 24, 11, s_) for x in (-16, 28) for y in (0, 24)]; m.b(-16, 0, 4, 32, 3, 12, 'stone')
    for s in (-1, 1): p = [(8 + s * (22 - 24 * (1 - math.cos(a))) , 48 + 31 * math.sin(a), 8) for a in np.linspace(0, 1.47, 7)]; [tube(m, p[i], p[i + 1], 4, s_, 6) for i in range(6)]
    m.b(-4, 3, 7, -2, 40, 9, 'stone'); m.b(18, 3, 7, 20, 22, 9, 'stone_crack'); m.b(17.4, 22, 6.8, 20, 25, 9, 'stone', ('z', 30, (19, 22, 8))); ringz(m, -2, 48, 7, 9, 9, 1.8, 'stone', 12, 180, 450); ringz(m, 8, 62, 7, 9, 9, 1.8, 'stone_moss', 12, 200, 400); [m.b(x, y, 7.8, x + w, y + h, 8.2, c) for x, y, w, h, c in ((-12, 3, 6, 9, 'gl_violet'), (-11, 30, 4, 8, 'gl_blue'), (-1.6, 3, 7, 5, 'gl_red'), (-1.6, 34, 5, 7, 'gl_amber'))]; return m
big('broken_tracery', 'Broken Church Window', tracery(), sound='stone')
m = M('x'); q = M('b'); [q.cyl(8, 8, r, y0, y1, 'verdigris' if i % 3 else 'copper', 4) for i, (r, y0, y1) in enumerate(((11, 0, 3), (10, 3, 7), (8.6, 7, 12), (7.6, 12, 17), (6, 17, 20), (3, 20, 22)))]; q.cyl(8, 8, 9.4, -.2, .2, 'ink', 4); tube(q, (8, 2, 8), (8, -4, 8), 1.4, 'rust'); q.ball(8, -4.6, 8, 2, 'rust'); ringx = M('r'); ringz(ringx, 8, 24, 7, 9, 3, 1.2, 'rust', 8); add(q, ringx); add(m, moved(q, (0, 5, -2), {'x': 76, 'y': 20, 'z': 8}, (8, 6, 8))); prop('fallen_bell', 'Fallen Bell', m, (0, 0, 0, 16, 16, 16), sound='metal')
