# Lake, meadow, road and arena.
def reeds(h, k):
    m = M('x'); r = random.Random(h * 7 + k); L = (13, 22, 30)[h]
    for i in range((9, 10, 9)[h]):
        x, z = 1.5 + r.random() * 13, 1.5 + r.random() * 13; l = L * (.72 + r.random() * .3); dx, dz = r.uniform(-3, 3), r.uniform(-3, 3); tube(m, (x, -2, z), (x + dx * .4, l * .6, z + dz * .4), .8, 'reed' if i % 3 else 'reeddark', .35); tube(m, (x + dx * .4, l * .58, z + dz * .4), (x + dx, l, z + dz), .6, 'reed' if i % 2 else 'reeddark', .3)
        if h and i % 3 == 0: q = (x + dx * .7, l * .8, z + dz * .7); tube(m, (q[0], q[1], q[2]), (q[0] + dx * .15, q[1] + 4.6, q[2] + dz * .15), 1.5, 'cattail'); tube(m, (q[0] + dx * .15, q[1] + 4.4, q[2] + dz * .15), (q[0] + dx * .2, q[1] + 6.4, q[2] + dz * .2), .35, 'straw')
    return m
prop('lake_reed', 'Lake Reeds', [reeds(h, k) for h in range(3) for k in range(2)], (1, 0, 1, 15, 13, 15), solid=False, sound='grass', kind='wet')
def drift(k):
    m = M('x')
    if k == 0: tube(m, (-12, 2.4, 3), (24, 3.4, 12), 4.6, 'drift'); tube(m, (8, 4, 8), (15, 11, 2), 2, 'drift'); tube(m, (15, 11, 2), (17, 16, 3), 1.2, 'drift'); tube(m, (0, 3, 6), (-5, 8, 11), 1.6, 'drift')
    if k == 1: tube(m, (-2, 1.4, 12), (15, 2, 4), 2.6, 'drift'); tube(m, (3, 1, 3), (12, 2.2, 13), 1.8, 'weather'); tube(m, (9, 2, 7), (13, 7, 5), 1.2, 'drift'); m.b(1, 0, 6, 4, 1.4, 9, 'stone'); m.b(12, 0, 9, 14, 1, 12, 'stonedark')
    if k == 2: [m.b(x, 0, z, x + w, h, z + w * .8, c, ('y', a, (x + 1, 0, z + 1))) for x, z, w, h, a, c in ((2, 3, 4, 2, 20, 'stone'), (9, 2, 3, 1.4, 50, 'granite'), (5, 9, 5, 2.4, 10, 'stonedark'), (12, 11, 2.6, 1.2, 70, 'stone'), (1, 13, 2, 1, 5, 'wetstone'), (12, 6, 2, 1.6, 33, 'wetstone'))]
    return m
prop('driftwood', 'Driftwood and Pebbles', [drift(i) for i in range(3)], (1, 0, 2, 15, 4, 14), solid=False)
def rowing():
    """The same shape and colours as the boats of the first crossing: 1 wide inside, 2.6 long, lantern at the bow (north)."""
    m = M('x'); m.b(-4, -6, -12, 20, -4, 30, 'oak_b'); m.b(-4, -6, 30, 20, -4, 40, 'oak_b') if 0 else None
    for s in (-1, 1):
        for y, o, c in ((-5, 12, 'dark'), (-1, 13.4, 'dark'), (3, 14.6, 'oak')): m.b(8 + s * o - .9, y, -12, 8 + s * o + .9, y + 4.2, 12, c); m.b(8 + s * o - .9, y, 12, 8 + s * o + .9, y + 4.2, 36, c); tube(m, (8 + s * o, y + 2.1, -11.4), (8 + s * (o - 8), y + 2.6, -23), 1.8, c, 4.2); tube(m, (8 + s * (o - 8), y + 2.6, -22.6), (8 + s * .8, y + 3.4, -28), 1.8, c, 4.2)
        tube(m, (8 + s * 10, 8, 6), (8 + s * 28, -3, 18), 1.3, 'pale'); tube(m, (8 + s * 25, -1.2, 16), (8 + s * 32, -5.4, 20.6), 3.4, 'pale', .8); m.b(8 + s * 14.6 - 1, 7, 5, 8 + s * 14.6 + 1, 9.4, 7, 'iron')
    m.b(-4, -5, 34, 20, 7, 36.4, 'dark'); [m.b(-5, 1.6, z, 21, 3.2, z + 5, 'oak') for z in (-8, 9, 25)]; tube(m, (8, 4, -26), (8, 17, -28), 1.3, 'iron'); tube(m, (8, 17, -28), (8, 17, -23), 1, 'iron'); lantern4(m, 8, 5.4, -23.4, .9); m.cyl(3, 30, 3, -4, -2.4, 'rope', 3); return moved(m, (0, 3, 0))
big('rowing_boat', 'Rowing Boat', rowing(), grid=3, light=14, kind='wet')
BIG['rowing_boat:solid'] = [[]]
def lakepost():
    m = M('x'); m.b(5, 0, 5, 11, 24, 11, 'dark_moss'); m.b(5, 24, 5, 11, 46, 11, 'wetstone'); m.b(3.4, 46, 3.4, 12.6, 49, 12.6, 'dark_moss'); m.b(3, 0, 3, 13, 3, 13, 'wetstone')
    for i, y in enumerate((16, 18, 20.4, 30, 32)): [m.b(4, y, z, 12, y + 1.4, z + .9, 'rope', ('z', (-6, 5, 3)[i % 3], (8, y, 8))) for z in (4.2, 10.9)]; [m.b(x, y, 4, x + .9, y + 1.4, 12, 'rope', ('x', (4, -6, 5)[i % 3], (8, y, 8))) for x in (4.2, 10.9)]
    tube(m, (11.6, 20, 6), (16, 9, 3), .8, 'rope'); [tube(m, (x, 0, z), (x + d, h, z + 1), 1.8, 'weed', .4) for x, z, h, d in ((2, 2, 22, 2), (13.6, 4, 16, 1), (13, 13, 28, -1), (3, 12.6, 14, -2))]; m.ball(8, 53, 8, 3.4, 'gl_blue' if 0 else 'ice'); return m
big('lake_post', 'Rope-wound Lake Post', lakepost(), light=10, sound='stone', kind='wet')
def mer(k):
    m = M('x')
    if k == 0: m.b(1, 0, 4, 15, 20, 12, 'wetstone', ('z', 4, (8, 0, 8))); m.b(2, 20, 5, 13, 28, 11, 'dark_moss', ('z', 8, (8, 18, 8))); ringz(m, 8, 14, 3.2, 4.4, 5, 1, 'verdigris', 12); tube(m, (8, 19, 3.8), (8, 5, 3.8), .9, 'verdigris'); [tube(m, (8, 7, 3.8), (8 + s * 4, 4, 3.8), .9, 'verdigris') for s in (-1, 1)]; [tube(m, (8 + d, 19, 3.8), (8 + d * 1.3, 22.6, 3.8), .8, 'verdigris') for d in (-2.6, 0, 2.6)]
    if k == 1: m.cyl(8, 8, 9, 0, 4, 'dark_moss', 4); m.cyl(8, 8, 6.6, 4, 24, 'stone_moss', 4); m.cyl(8, 8, 6.4, 24, 29, 'stone', 3)
    if k == 2: q = M('c'); q.cyl(8, 8, 6.4, -14, 12, 'stone_moss', 4); q.cyl(8, 8, 8.4, 12, 16, 'stone', 4); add(m, moved(q, (0, -1, 0), {'x': 84, 'y': 24, 'z': 0}, (8, 8, 8)))
    return m
prop('lake_ruin', 'Carved Lake Stone', [mer(i) for i in range(3)], (1, 0, 3, 15, 16, 13), sound='stone', kind='wet')
def weeds(k): m = M('x'); r = random.Random(k); [(tube(m, (x, -1, z), (x + d * .5, L * .5, z + e), 2, 'weed', .4), tube(m, (x + d * .5, L * .48, z + e), (x + d * -.4, L, z), 1.6, 'weed', .35)) for x, z, d, e, L in ((2 + r.random() * 12, 2 + r.random() * 12, r.uniform(-4, 4), r.uniform(-2, 2), 14 + r.random() * 16) for _ in range(7))]; return m
prop('lake_weed', 'Long Lake Weed', [weeds(i) for i in range(3)], (1, 0, 1, 15, 15, 15), solid=False, sound='grass', kind='wet')
def jetty(k):
    m = M('x')
    if k == 0:                                                              # lifebelt on a post
        m.b(7, 0, 7, 9, 22, 9, 'weather_u'); ringz(m, 8, 15, 4, 7, 7, 2.8, 'china', 16); [m.b(6.4, 19, 3.8, 9.6, 22.2, 7.2, 'candy_r', ('z', a, (8, 15, 5.5))) for a in (45, 135, 225, 315)]; tube(m, (8, 22, 6), (8, 15, 5), .5, 'rope')
    if k == 1: [ringy(m, 8, 8, y, y + 1.4, r, 1.4, 'rope') for y, r in ((0, 5.6), (1.3, 5.2), (2.6, 5.4), (0, 3.8))]; tube(m, (13, .7, 8), (20, .6, 12), 1.3, 'rope')
    if k == 2: [m.b(*q, 'weather') for q in ((1, 0, 1, 15, 1.4, 15), (1, 1.4, 1, 15, 5, 2.2), (1, 6.4, 1, 15, 10, 2.2), (1, 1.4, 13.8, 15, 5, 15), (1, 6.4, 13.8, 15, 10, 15), (1, 1.4, 2, 2.2, 5, 14), (1, 6.4, 2, 2.2, 10, 14), (13.8, 1.4, 2, 15, 5, 14), (13.8, 6.4, 2, 15, 10, 14))]; [m.b(a, 0, b, a + 1.6, 11, b + 1.6, 'dark') for a in (.6, 13.8) for b in (.6, 13.8)]; m.b(2.2, 1.4, 2.2, 13.8, 7, 13.8, 'sack')
    if k == 3: m.b(3, 0, 3, 13, 9, 13, 'sack'); m.b(4, 9, 4, 12, 11.4, 12, 'sack', ('y', 14, (8, 9, 8))); m.b(6, 11, 6, 10, 13.4, 10, 'sack', ('y', 40, (8, 9, 8))); m.b(5.8, 10.8, 5.8, 10.2, 11.7, 10.2, 'rope', ('y', 40, (8, 9, 8)))
    if k == 4:                                                              # nets on a frame
        [m.b(x, 0, 7, x + 1.4, 24, 8.6, 'weather_u', ('z', s * 3, (x, 0, 8))) for x, s in ((0, -1), (14.4, 1))]; tube(m, (-1, 22, 8), (17, 22, 8), 1.2, 'weather'); [tube(m, (i * 1.8 + .6, 21.6, 7), (i * 1.8 + 1.4, 3 + abs(i - 4), 5.6), .35, 'rope') for i in range(9)]; [tube(m, (0, y, 6.6), (16, y - .8, 6.4), .35, 'rope') for y in (6, 9.4, 12.8, 16.2, 19.4)]; [m.ball(x, 4 + x % 3, 5.6, 1, 'candy_o') for x in (2, 7, 13)]
    if k == 5: [tube(m, (3 + i * 3, 0, 12 - i), (1 + i * 5, 30, 14), 1, 'pale') for i in range(3)]; [tube(m, (1 + i * 5, 24, 13.6), (.6 + i * 5.2, 32, 14), 2.8, 'pale', .7) for i in range(3)]
    return m
prop('jetty_things', 'Jetty Things', [jetty(i) for i in range(6)], (1, 0, 1, 15, 10, 15))
def heather(k):
    m = M('x'); r = random.Random(k + 30)
    for i in range((14, 11, 6)[k]):
        x, z = 1 + r.random() * 14, 1 + r.random() * 14; h = (5, 8, 13)[k] * (.7 + r.random() * .5); e = (x + r.uniform(-2, 2), h, z + r.uniform(-2, 2)); tube(m, (x, 0, z), e, .5, 'leafdark')
        if k < 2: tube(m, (x * .5 + e[0] * .5, h * .5, z * .5 + e[2] * .5), (e[0], h + 1, e[2]), 1.3, 'heather' if i % 4 else 'leafdark')
        else: m.ball(e[0], h, e[2], 1.3, 'leafdark'); m.b(e[0] - 1, h + .8, e[2] - 1, e[0] + 1, h + 2.4, e[2] + 1, 'thistle', ('y', i * 30, (e[0], h, e[2]))); [tube(m, (x, h * t, z), (x + 3 * math.cos(i + t * 9), h * t + 1.4, z + 3 * math.sin(i + t * 9)), 1.1, 'leafdark', .3) for t in (.2, .45, .65)]
    return m
prop('moor_plants', 'Heather and Thistle', [heather(i) for i in range(3)], (1, 0, 1, 15, 8, 15), solid=False, sound='grass')
def boar():
    m = M('x'); c, d = 'stonedark', 'granite'; m.b(-5, 0, -5, 21, 4, 21, 'stone_moss'); m.b(-2, 4, -2, 18, 22, 18, 'stone'); m.b(-2, 22, -2, 18, 41, 18, 'stone_crack'); m.b(-5, 41, -5, 21, 45, 21, 'stone_moss'); y = 45
    m.b(1, y + 7, 2, 15, y + 19, 22, c); m.b(2, y + 9, -5, 14, y + 20, 4, c); m.b(4, y + 9, -11, 12, y + 15, -4, c); m.b(3.6, y + 9.4, -12.4, 12.4, y + 14.6, -10.8, d); [(tube(m, (8 + s * 4.4, y + 10, -9), (8 + s * 6, y + 16, -11), 1.4, 'marble'), m.b(8 + s * 5 - 1, y + 19, -1, 8 + s * 5 + 1, y + 24, 2, c, ('z', -s * 18, (8 + s * 5, y + 19, 0))), [m.b(8 + s * 4.6 - 2, y, z, 8 + s * 4.6 + 2, y + 8, z + 4, c) for z in (4, 17)]) for s in (-1, 1)]
    for s in (-1, 1): [tube(m, (8 + s * 6, y + 17, 10), (8 + s * (10 + i * 3), y + 36 - i * 4, 15 + i * 3.4), 5, d if i % 2 else c, 1.4) for i in range(5)]
    [m.b(7, y + 19 - i * .2, 2 + i * 4, 9, y + 22 - i * .4, 5 + i * 4, d) for i in range(5)]; tube(m, (8, y + 15, 22), (8, y + 19, 25), 1.4, c); return m
big('winged_boar', 'Winged Boar Pillar', boar(), sound='stone')
def tentacle():
    m = M('x'); p = [(8, -30, 8), (9, -14, 8), (12, 2, 7), (11, 18, 6), (4, 30, 6), (-7, 36, 7), (-15, 31, 8), (-15, 24, 8), (-10, 21, 8)]
    for i in range(8): w = 9 - i * .95; tube(m, p[i], p[i + 1], w, 'weed'); m.ball(*p[i + 1], w * .5, 'weed'); a = np.array(p[i], float); b = np.array(p[i + 1], float); v = (b - a) / np.linalg.norm(b - a); n = np.array((-v[1], v[0], 0)); [(lambda c: m.b(c[0] - w * .22, c[1] - w * .22, c[2] - w * .22, c[0] + w * .22, c[1] + w * .22, c[2] + w * .22, 'candy_p', ('z', math.degrees(math.atan2(n[1], n[0])), tuple(c))))(a + v * np.linalg.norm(b - a) * t + n * w * .5) for t in (.3, .8)]
    return m
big('giant_tentacle', 'Tentacle of the Giant Squid', tentacle(), grid=3, solid=False, sound='wool', kind='wet')
def carvedowl(): m = M('x'); m.b(-1, 0, 0, 17, 6, 16, 'stone_moss'); m.b(1, 6, 2, 15, 9, 14, 'stone'); o = owl(0, 'stone', 'stonedark', 1.5); o.e = [e for e in o.e]; [o.t.__setitem__(k, T('g_stone') if k in ('eyeo', 'candy_y', 'candy_o', 'feather') else v) for k, v in list(o.t.items())]; return add(m, moved(o, (0, 9, 0)))
prop('owl_carving', 'Owl Carved in Stone', carvedowl(), (1, 0, 1, 15, 16, 15), high=4, sound='stone')
# ---------- dragons
def egg(k):
    m = M('x'); c, t = (('gold', 'brass'), ('cloth_grey', 'stonedark'), ('bronze', 'rust'))[k]; [m.cyl(8, 8, r, y, y + h, c, 4) for r, y, h in ((4.4, 1, 3), (5.8, 3.6, 5), (5.2, 8.4, 3.4), (3.8, 11.6, 2.6), (2, 14, 1.6))]; [m.b(7.2, 2 + j * 3, 1.8 + abs(j - 1.4) * .5, 8.8, 4 + j * 3, 3.4 + abs(j - 1.4) * .5, t, {'x': 0, 'y': i * 40 + j * 20, 'z': 45, 'origin': [8, 3 + j * 3, 8]}) for i in range(9) for j in range(4)]; return moved(m, (0, -1, 0), ('z', (6, -14, 12)[k]), (8, 0, 8))
prop('dragon_egg_model', 'Dragon Egg', [egg(i) for i in range(3)], (3, 0, 3, 13, 15, 13), light=7, sound='stone')
def nest():
    m = M('x'); r = random.Random(9)
    for i in range(120):
        a = r.random() * 6.28; q = 31 + r.uniform(-7, 9); y = 2 + (i / 120) * 15 * (1 - abs(q - 33) / 16); b = a + r.choice((-1, 1)) * r.uniform(.35, .7); x0, z0, x1, z1 = 8 + q * math.cos(a), 8 + q * math.sin(a), 8 + (q + r.uniform(-6, 6)) * math.cos(b), 8 + (q + r.uniform(-6, 6)) * math.sin(b); tube(m, (x0, y, z0), (x1, y + r.uniform(-3, 4), z1), r.uniform(1.4, 3.2), r.choice(('bark', 'deadwood', 'dark', 'bark', 'soot', 'weather')))
    for i in range(14): a = r.random() * 6.28; q = 27 + r.random() * 12; tube(m, (8 + q * math.cos(a), 12, 8 + q * math.sin(a)), (8 + (q + 8) * math.cos(a + .2), 19 + r.random() * 6, 8 + (q + 8) * math.sin(a + .2)), 1.6, 'bone' if i % 3 else 'deadwood')
    for i in range(20): a = r.random() * 6.28; q = 20 * math.sqrt(r.random()); m.b(8 + q * math.cos(a) - 8, 0, 8 + q * math.sin(a) - 8, 8 + q * math.cos(a) + 8, 2 + r.random(), 8 + q * math.sin(a) + 8, r.choice(('ash', 'soot', 'straw', 'dryleaf')), ('y', r.random() * 90, (8 + q * math.cos(a), 0, 8 + q * math.sin(a))))
    return m
big('dragon_nest', 'Dragon Nest', nest(), grid=3, sound='grass'); BIG['dragon_nest:solid'] = [[]]
def claws(k):
    """Four gouges raked across in one sweep: dark at the bottom, a pale torn edge beside them, splinters where they end."""
    m = M('x'); c, e = (('soot', 'ash'), ('ebony', 'pale'))[k]
    for i in range(4):
        x, y = 1.6 + i * 2.7, 14.6 + (0, 1, .6, -1)[i]; L = (11, 14, 13, 9)[i]; n = 5
        for j in range(n):
            a, b = j / n, (j + 1) / n; q = .35 + 1.0 * math.sin(math.pi * (.12 + .8 * (a + b) / 2)); f = lambda t: (x + 4.6 * t + 1.1 * math.sin(t * 2.6), y - L * t); p0, p1 = f(a), f(b)
            tube(m, (*p0, 15.8), (*p1, 15.8), q, c, .5); tube(m, (p0[0] + q * .62, p0[1], 15.7), (p1[0] + q * .62, p1[1], 15.7), .34, e, .8)
        p = f(1); tube(m, (*p, 15.6), (p[0] + .9, p[1] - 1.3, 14.4), .5, e)
    return m
prop('claw_marks', 'Claw Marks', [claws(0), claws(1)], (1, 0, 14, 15, 16, 16), solid=False)
def minidragon(k):
    m = M('x'); c, d = (('candy_g', 'gold'), ('cloth_b', 'silver'), ('candy_r', 'candy_y'), ('blackiron', 'bronze'))[k]; m.cyl(8, 8, 5, 0, 1, 'walnut', 3); m.b(6, 3, 6, 10, 6, 11, c); tube(m, (8, 5, 6.6), (8, 9, 4), 2, c); m.b(6.8, 8, 1.4, 9.2, 10, 4.8, c); tube(m, (8, 5, 10.6), (9, 2.4, 14.6), 1.6, c); tube(m, (9, 2.4, 14.6), (12, 1.6, 15), .9, d); [(tube(m, (8 + s * 2, 6, 8), (8 + s * 6, 11, 9), .8, c), [tube(m, (8 + s * 6, 11, 9), (8 + s * (6.6 - i * 1.6), 4.6 + i, 9 + i * 2.2), 1.4, d, .3) for i in range(3)], [m.b(8 + s * 1.7 - .6, 1, z, 8 + s * 1.7 + .6, 3.6, z + 1.4, c) for z in (6.2, 9.4)]) for s in (-1, 1)]; [m.b(8 + s * .9 - .2, 10, 3.6, 8 + s * .9 + .2, 11.6, 4.2, d) for s in (-1, 1)]; return m
prop('model_dragon', 'Model Dragon', [minidragon(i) for i in range(4)], (3, 0, 2, 13, 11, 15), solid=False)
def tentbits(k):
    m = M('x')
    if k == 0: [m.b(x, 0, z, x + 1.6, 26, z + 1.6, 'dark') for x in (.4, 14) for z in (-14, 28)]; [(m.b(1, y, -14, 15, y + 2, 29, 'dark'), m.b(1.4, y + 2, -13, 14.6, y + 5, 28, 'cloth_cream'), m.b(1.2, y + 3, -2, 14.8, y + 5.8, 28.4, c), m.b(3, y + 5, -12, 13, y + 7.6, -5, 'china')) for y, c in ((4, 'cloth_plum'), (18, 'cloth_y'))]; [tube(m, (.4, y, -6), (.4, y, 2), .8, 'dark') for y in (10, 14)]
    if k == 1: m.b(7, 0, 7, 9, 5, 9, 'weather_u', ('x', 24, (8, 0, 8))); tube(m, (8, 4, 9), (8, 31, -14), .7, 'rope'); m.ball(8, 4.4, 9, 1.2, 'rope')
    return m
prop('tent_bunk', 'Tent Bunk', tentbits(0), (0, 0, 0, 16, 12, 16)); prop('guy_rope', 'Guy Rope and Peg', tentbits(1), (6, 0, 6, 10, 5, 10), solid=False)
def links():
    m = M('x')
    for i in range(3): q = M('l'); ringz(q, 8, 3, 7, 9, 3.4, 1.3, 'iron', 8); add(m, moved(q, (i * 5 - 5, 0, 0), ('x', 0 if i % 2 else 80), (8, 3, 8)))
    return m
prop('heavy_chain', 'Heavy Chain', links(), (0, 0, 4, 16, 6, 12), solid=False, sound='metal')
# ---------- the shack
def nailed(k):
    m = M('x')
    if k == 0: [m.b(-5, 5, 13.6 - i * 1.1, 21, 10, 14.7 - i * 1.1, 'weather', ('z', a, (8, 8, 14))) for i, a in enumerate((32, -28))]; [m.cyl(x, 0, 0, 0, 0, 'rust') if 0 else m.b(x - .5, y - .5, 12, x + .5, y + .5, 13.2, 'rust') for x, y in ((-2, 1.6), (18, 14), (-2, 13.4), (18, 2.4))]
    else: [m.b(-3, 1 + i * 5, 13.8, 19, 4.6 + i * 5, 15, 'weather', ('z', (4, -7, 3)[i], (8, 3 + i * 5, 14))) for i in range(3)]
    return m
prop('nailed_boards', 'Nailed Boards', [nailed(0), nailed(1)], (0, 0, 13, 16, 16, 16), solid=False)
def piano():
    m = M('x'); m.b(-14, 0, 6, 30, 24, 16, 'ebony'); m.b(-14, 12, -3, 30, 14.4, 7, 'ebony'); [m.b(x, 0, -2, x + 2.4, 12, 1, 'ebony') for x in (-13, 26.6)]; m.b(-15, 24, 4, 20, 25.6, 16, 'ebony'); m.b(14, 25, 3, 31, 26.4, 15, 'ebony', ('z', 22, (22, 25, 9)))
    for i in range(20): x = -11.6 + i * 2; (m.b(x, 14.2, -2.4, x + 1.7, 15.2 + (i * 7 % 5 == 0) * 1.4, 4, 'bone', ('x', -9 if i * 7 % 5 == 0 else 0, (x, 14, 4))) if i % 6 != 4 else None); (m.b(x + 1.3, 15, .8, x + 2.4, 15.9, 4, 'ink') if i % 7 not in (2, 6) else None)
    [tube(m, (-6 + i * 3, 20, 6), (-9 + i * 4, 26 + i * 2, 1), .3, 'steel') for i in range(4)]; m.b(-4, 16, 5.4, 12, 22, 6.2, 'page', ('x', -12, (4, 16, 6))); return m
big('broken_piano', 'Broken Piano', piano())
def tornbed():
    m = M('x'); [m.b(x, 0, z, x + 2.4, h, z + 2.4, 'ebony') for x, z, h in ((-14, -14, 31), (28, -14, 14), (-14, 28, 31), (28, 28, 31))]; m.b(-13, 6, -13, 30, 9, 30, 'ebony'); m.b(-12, 9, -12, 29, 13, 29, 'cloth_wine' if 0 else 'cloth_plum'); m.b(-10, 12.4, 16, 8, 16, 28, 'cloth_cream', ('y', 7, (0, 12, 22))); m.b(8, 12.6, -11, 29.4, 13.8, 13, 'cloth_grey', ('z', -5, (20, 13, 0))); m.b(-14, 9, 29, 30, 27, 31, 'ebony'); [tube(m, (a, 30.4, b), (c, 30.4, d), 1.6, 'ebony') for a, b, c, d in ((-13, -13, -13, 29), (-13, 29, 29, 29))]; tube(m, (29, 14, -12), (20, 9, -26), 2, 'ebony'); [m.b(-13.4, 31 - h, z, -12.8, 31, z + 4, 'drape_plum') for z, h in ((-12, 16), (-7, 9), (-2, 21), (6, 12), (14, 19), (22, 8))]; [tube(m, (x, 13.2, -4), (x + 6, 13.4, 8), .8, 'straw') for x in (-8, -4, 0)]; return m
big('ripped_bed', 'Ripped Four-poster', tornbed())
def paper_(k): m = M('x'); m.b(0, 0, 15.5, 16, 16, 16, 'wallpaper') if k == 0 else [m.b(x, y0, 15.5, x + 4, y1, 16, 'wallpaper') for x, y0, y1 in (((0, 3, 16), (4, 7, 16), (8, 2, 16), (12, 9, 16)) if k == 1 else ((0, 0, 9), (4, 0, 5), (8, 0, 12), (12, 0, 4)))]; (m.b(4, 1, 13.4, 8, 7, 14, 'paper', ('x', -24, (6, 7, 15))), m.b(12, 4, 13, 16, 9, 13.6, 'paper', ('x', -30, (14, 9, 15)))) if k == 1 else None; return m
prop('torn_wallpaper', 'Torn Wallpaper', [paper_(i) for i in range(3)], (0, 0, 15, 16, 16, 16), solid=False, sound='grass')
# ---------- yard of the chapel, ivy, stile
def ivy(k): m = M('x'); r = random.Random(k + 80); [tube(m, (x, 0, 15.6), (x + r.uniform(-3, 3), 16, 15.6), .5, 'bark') for x in (3, 9, 13)]; [m.b(x, y, 14.2 + r.random(), x + 2.6, y + 2.2, 15.6, r.choice(('leaf', 'leafdark', 'leafdark')), ('z', r.random() * 90, (x + 1.3, y + 1.1, 15))) for x, y in ((r.random() * 14, r.random() * 14) for _ in range((22, 13, 8)[k]))]; return m
prop('wall_ivy', 'Ivy', [ivy(i) for i in range(3)], (0, 0, 14, 16, 16, 16), solid=False, sound='grass')
m = M('x'); [m.b(x, 0, 6, x + 2, 24, 8, 'weather_u') for x in (-15, 29)]; [m.b(-15, y, 6.4, 31, y + 2.4, 7.6, 'weather') for y in (6, 13, 20)]; [(m.b(1, 7, z, 15, 9, z + 6, 'oak'), m.b(2, 0, z + 2, 4, 7, z + 4, 'weather_u'), m.b(12, 0, z + 2, 14, 7, z + 4, 'weather_u')) for z in (-3, 11)]; m.b(0, 13.6, 3, 16, 15.2, 12, 'oak'); m.b(0, 15.2, 3.2, 16, 16.4, 11.8, 'snow'); m.b(-15, 22.4, 6, 31, 23.6, 8, 'snow'); prop('snowy_stile', 'Snowy Stile', m, (0, 0, 3, 16, 15, 12), high=1)
# half a block of ground, in the colour of the meadow around it
def turfmodel(k):
    top = 'minecraft:block/snow' if k else 'minecraft:block/grass_block_top'; side = top; S4 = ('north', 'south', 'west', 'east'); f = lambda t, **x: {s: {'uv': [0, 0, 16, 8], 'texture': t, 'cullface': s, **x} for s in S4}
    return {'parent': 'minecraft:block/block', 'textures': {'particle': 'minecraft:block/dirt', 'bottom': 'minecraft:block/dirt', 'top': top, 'side': side, **{}}, 'elements': [{'from': [0, 0, 0], 'to': [16, 8, 16], 'faces': {'down': {'uv': [0, 0, 16, 16], 'texture': '#bottom', 'cullface': 'down'}, 'up': {'uv': [0, 0, 16, 16], 'texture': '#top', **({} if k else {'tintindex': 0})}, **(f('#side') if k else f('#side', tintindex=0))}}] }
for k in (0, 1): js(f'models/block/g/turf_slab_{k}.json', turfmodel(k))
class _N:
    def __init__(s, n): s.n = n
row('turf_slab', 'Turf Slab', 2, shape=[0, 0, 0, 16, 8, 16], mask=None, light=0, high=1, solid=True, sound='grass', lit=False, kind='turf'); states('turf_slab', [_N('turf_slab_0'), _N('turf_slab_1')], False)
js('items/turf_slab.json', {'model': {'type': 'minecraft:model', 'model': T('g/turf_slab_0'), 'tints': [{'type': 'minecraft:grass', 'downfall': 1.0, 'temperature': 0.5}]}})
m = M('x'); m.b(0, 0, 0, 16, 16, 16, 'weather'); write(m, 'weathered_boards'); row('weathered_boards', 'Weathered Boards', 1, shape=None, mask=None, light=0, high=2, solid=True, sound='wood', lit=False, kind='full'); js('blockstates/weathered_boards.json', {'variants': {'': {'model': T('g/weathered_boards')}}}); item('weathered_boards', T('g/weathered_boards'))

# ---------- linings for rooms: a thin board or paper on the wall, so that no shop shows its bare outer stone inside
def lining(k):
    m = M('x')
    if k in (0, 1):
        w = ('walnut', 'spruce')[k]; m.b(0, 0, 15.3, 16, 16, 16, w + '_u'); m.b(0, 0, 14.6, 16, 2.2, 16, w); m.b(0, 14, 14.5, 16, 16, 16, w); [m.b(x, 2.2, 14.9, x + 1.8, 14, 16, w) for x in (0, 14.2)]
    else: m.b(0, 0, 15.5, 16, 16, 16, ('limewash', 'paper_g', 'paper_r', 'paper_o')[k - 2])
    return m
tone('limewash', 'cdbf9f', 4, 21, specks(.95, 30)); stripe = lambda t, x, y: (dim(t, x % 8 < 3, .86), dim(t, (x % 8 == 5) & (y % 8 == 3) | (x % 8 == 5) & (y % 8 == 5) | (x % 8 == 4) & (y % 8 == 4) | (x % 8 == 6) & (y % 8 == 4), 1.35))
for n_, h_ in (('paper_g', '4c6650'), ('paper_r', '7a3a44'), ('paper_o', 'b0662c')): tone(n_, h_, 3, 21, stripe)
prop('wall_lining', 'Wall Panelling', [lining(i) for i in range(6)], (0, 0, 15, 16, 16, 16), solid=False)
BILLS = [('bill_beer', 'e6d9b4', '5a2a1a', [('BUTTER', .2), ('BEER', .2), ('hot, two', .14), ('sickles', .14)]), ('bill_toad', 'dccfae', '2a2420', [('LOST', .24), ('one toad', .17), ('answers to', .13), ('no name', .15)]), ('bill_feast', '5a2030', 'e9d9a0', [('FEAST', .22), ('on Sunday', .15), ('bring your', .13), ('own owl', .16)]), ('bill_broom', '2b4a32', 'efe6c8', [('BROOMS', .2), ('mended', .17), ('while you', .14), ('wait', .17)])]
def bill(k): n, bg, fg, l = BILLS[k]; lettered('txt_' + n, 64, 64, l, bg, fg); m = M('x'); plate(m, 'txt_' + n, 1.5, 14.5, 1, 15.4, 15.3, 15.9, 'paper', 2); m.b(7.5, 14, 15, 8.5, 15, 15.6, 'iron'); m.b(11.5, .6, 14.6, 14.6, 2.6, 15.2, 'paper', ('x', 24, (13, 1, 15))); return m
prop('street_bill', 'Bill on the Wall', [bill(i) for i in range(4)], (1, 1, 15, 15, 15, 16), solid=False, sound='grass')

def portrait():
    """A fair-haired girl at the end of a garden path; behind her the way to the castle."""
    p = Pad(64, 64); p.grad('5f7a86', 'b9a878'); p.p([(0, 40), (22, 32), (44, 35), (64, 30), (64, 64), (0, 64)], '47603a'); p.p([(24, 64), (40, 64), (35, 34), (31, 34)], 'b5a070'); [p.e(x, 26, 7, 9, '33482e') for x in (4, 13, 54, 62)]
    p.p([(24, 62), (41, 62), (36, 38), (29, 38)], '5f86ae'); p.p([(28, 47), (22, 55), (24, 57), (30, 50)], 'e6c3a2'); p.p([(37, 47), (43, 55), (41, 57), (35, 50)], 'e6c3a2'); p.e(32.5, 29, 8, 9, 'd9b254'); p.p([(25, 29), (40, 29), (42, 45), (36, 40), (29, 40), (23, 45)], 'd9b254'); p.e(32.5, 30.5, 5.2, 6.4, 'eccdae'); p.p([(27, 27), (38, 27), (36, 22), (29, 22)], 'd9b254'); [p.e(x, 30.5, .8, .9, '2f4358') for x in (30.4, 34.8)]; p.l([(31.2, 34.2), (34, 34.2)], 'a8604c', .7)
    a = np.array(p.out()).astype(float); a[..., 3] = 255; png('g_txt_girl', a); m = M('x'); plate(m, 'txt_girl', 1.5, 30.5, 1.5, 30.5, 14.6, 15.8, 'dark', 2); [m.b(*q, 'gold') for q in ((0, 0, 13.6, 32, 2, 16), (0, 30, 13.6, 31.9, 31.9, 16), (0, 2, 13.6, 2, 30, 16), (30, 2, 13.6, 31.9, 30, 16))]; return m
prop('girl_portrait', 'Portrait of a Fair-haired Girl', portrait(), (0, 0, 13, 16, 16, 16), solid=False)
