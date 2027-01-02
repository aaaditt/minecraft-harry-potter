# Street and road: lamps, posts, windows, stalls, winter things.
def lantern4(m, x, y, z, s=1.0, top='blackiron', gl='gl_amber'):
    """A four-sided lantern; y is its foot, about 9 high."""
    q = M('l'); q.b(x - 2.6, y, z - 2.6, x + 2.6, y + .8, z + 2.6, top); q.b(x - 2.1, y + .8, z - 2.1, x + 2.1, y + 6.4, z + 2.1, 'amber', glow=15); q.b(x - .8, y + 1, z - .8, x + .8, y + 5, z + .8, 'flamecore', glow=15)
    for a in (-1, 1):
        for b in (-1, 1): tube(q, (x + a * 2.1, y + .6, z + b * 2.1), (x + a * 2.8, y + 6.6, z + b * 2.8), .6, top)
    [q.b(x - 2.5, y + 3.2, z + b * 2.4 - .2, x + 2.5, y + 3.6, z + b * 2.4 + .2, top) for b in (-1, 1)]; [q.b(x + b * 2.4 - .2, y + 3.2, z - 2.5, x + b * 2.4 + .2, y + 3.6, z + 2.5, top) for b in (-1, 1)]
    for i, r in enumerate((3.4, 2.5, 1.5)): q.b(x - r, y + 6.4 + i * .9, z - r, x + r, y + 7.5 + i * .9, z + r, top)
    q.b(x - .5, y + 9.2, z - .5, x + .5, y + 10.4, z + .5, top); q = moved(q, (0, 0, 0), None, (x, y, z), s); m.e += q.e; m.t.update(q.t); return m
def villagelamp():
    m = M('x'); m.cyl(8, 8, 4, 0, 2, 'blackiron', 3); m.cyl(8, 8, 2.9, 2, 4, 'blackiron', 3); m.cyl(8, 8, 1.5, 4, 48, 'blackiron', 3); [m.cyl(8, 8, 2.1, y, y + 1, 'blackiron', 3) for y in (9, 30, 44)]; [m.b(7.6, 4, 9 if s > 0 else 5.4, 8.4, 13, 10.4 if s > 0 else 7, 'blackiron') for s in (-1, 1)]; tube(m, (3.4, 41, 8), (12.6, 41, 8), .9, 'blackiron'); [m.ball(x, 41, 8, .9, 'brass') for x in (3.2, 12.8)]; lantern4(m, 8, 48, 8, 1.32); return m
big('street_lamp', 'Village Street Lamp', villagelamp(), light=15, sound='metal', lit=True, lamps=[(0, 3, 0)])
def roadlamp():
    m = M('x'); m.cyl(8, 8, 3.4, 0, 2.4, 'stone_moss', 3); m.cyl(8, 8, 1.1, 2, 34, 'blackiron'); [m.cyl(8, 8, 1.6, y, y + .9, 'blackiron') for y in (8, 28)]; p = [(8, 34, 8)] + [(8, 34 + 7 * math.sin(a), 8 - 6.5 + 6.5 * math.cos(a)) for a in (.5, 1, 1.6, 2.2, 2.8, 3.3)]; [tube(m, p[i], p[i + 1], 1, 'blackiron') for i in range(6)]; tube(m, (8, 31, 8), (8, 36, 1.4), .6, 'blackiron'); m.b(7.7, 29.5, -4.6, 8.3, 34, -4, 'iron'); lantern4(m, 8, 20.5, -4.3, .95); return m
big('road_lamp', 'Crook Lamp', roadlamp(), light=15, sound='metal', lamps=[(0, 1, -1)])
m = M('x'); m.cyl(8, 8, 5.6, 0, 2.6, 'stone_moss', 3); m.b(4.4, 2.6, 4.4, 11.6, 8, 11.6, 'stone'); [m.b(8 + a * 3.4 - .9, 8, 8 + b * 3.4 - .9, 8 + a * 3.4 + .9, 13, 8 + b * 3.4 + .9, 'stone') for a in (-1, 1) for b in (-1, 1)]; m.b(5.4, 8, 5.4, 10.6, 12.6, 10.6, 'amber', glow=15); m.b(3, 13, 3, 13, 14.6, 13, 'stone_moss'); m.b(4.6, 14.6, 4.6, 11.4, 16, 11.4, 'stone'); prop('stone_lamp', 'Low Stone Lamp', m, (2, 0, 2, 14, 16, 14), light=15, sound='stone')
def gravelamp():
    m = M('x'); m.cyl(8, 8, 3, 0, 1.6, 'dark_moss'); q = M('p'); tube(q, (8, 0, 8), (8, 26, 8), 1.3, 'rust'); tube(q, (8, 25.6, 8), (8, 28, 2), 1, 'rust'); tube(q, (8, 20, 8), (8, 26.6, 4), .7, 'rust'); q = moved(q, (0, 0, 0), ('z', 9), (8, 0, 8)); m.e += q.e; m.t.update(q.t); tube(m, (3.8, 27, 2.4), (3.8, 22, 2.4), .4, 'rust'); lantern4(m, 3.8, 14, 2.4, .8, 'rust'); return m
prop('grave_lamp', 'Rusty Lamp', gravelamp(), (5, 0, 5, 11, 28, 11), light=11, high=4, sound='metal')
# ---------- finger posts: every one has its own arms. (text, direction: 0 = north, 90 = east, ...)
POSTS = {'gate': [('Hogwarts', 0), ('Hogsmeade', 180), ('The Lake', 90), ("Hagrid's Hut", 270)], 'village': [('Hogsmeade', 180), ('Hogwarts', 0), ('Station', 110)], 'shore': [('Lake Shore', 90), ('Quidditch', 20), ('Castle Gate', 270)], 'grave': [('Graveyard', 235), ('Castle', 70)], 'hut': [("Hagrid's Hut", 290), ('Forest', 320), ('Castle', 20)], 'jetty': [('The Jetty', 20), ('Shrieking Shack', 90), ('Hogsmeade', 250)], 'pitch': [('Quidditch', 0), ('Dragon Keepers', 90), ('The Lake', 250)], 'far': [('Far Shore', 20), ('Dragon Keepers', 80), ('Shack', 265)]}
def post(n):
    m = M('x'); m.cyl(8, 8, 3, 0, 1.6, 'stone_moss'); m.b(6.8, 0, 6.8, 9.2, 30, 9.2, 'weather_u'); m.b(6.2, 30, 6.2, 9.8, 31, 9.8, 'weather'); m.b(7, 31, 7, 9, 32, 9, 'weather')
    for i, (t, a) in enumerate(POSTS[n]):
        k = f'txt_way_{n}_{i}'; lettered(k, 64, 16, [(t, .72)], '8a8071', '2a231c'); y = 25.4 - i * 5.1; q = M('a')
        for z0, z1, face in ((5.9, 6.9, 'north'), (9.1, 10.1, 'south')):
            pass
        for j in range(4): a0, b0 = -9 + j * 4.6, -4.4 + j * 4.6; u0, u1 = 4 * (3 - j), 4 * (4 - j); q.b(a0, y, 5.7, b0, y + 4.2, 6.9, 'weather', north=k, south=k, uv={'north': [u0, 0, u1, 16], 'south': [16 - u1, 0, 16 - u0, 16]})
        q.b(-11.4, y + .7, 5.7, -8.9, y + 3.5, 6.9, 'weather'); q.b(-12.8, y + 1.5, 5.7, -11.3, y + 2.7, 6.9, 'weather'); q.b(8.4, y + 1, 5.5, 9.3, y + 1.9, 5.8, 'rust')
        q = moved(q, (0, 0, 0), ('y', -(a - 270)), (8, 0, 8)); q = moved(q, (0, 0, 0), ('z', (2, -3, 1.5, -2)[i]), (8, y, 8)); m.e += q.e; m.t.update(q.t)
    return m
WAY = list(POSTS); prop('finger_post', 'Finger Post', [post(n) for n in WAY], (6, 0, 6, 10, 32, 10), high=4)
# ---------- windows with a belly: three wide, three high, in front of the wall
def bow(w, trim):
    m = M('x')
    for x0, x1, z, a in ((-7, 23, 8.2, 0), (-16.4, -5.4, 12.2, 38), (21.4, 32.4, 12.2, -38)):
        q = M('b'); q.b(x0, -12, z - .8, x1, -4, z + 1.2, w + '_u'); q.b(x0 - .4, -4, z - 2, x1 + .4, -2.6, z + 2, trim); q.b(x0, 24, z - .8, x1, 27, z + 1.2, w); q.b(x0, -2.6, z - .1, x1, 24, z + .2, 'glass'); n = 5 if not a else 2; W = x1 - x0
        for i in range(n + 1): X = x0 + W * i / n; q.b(X - .6, -2.6, z - .6, X + .6, 24, z + .8, w)
        [q.b(x0, y - .5, z - .5, x1, y + .5, z + .7, w) for y in (4, 10.8, 17.6)]
        if a: q = moved(q, (0, 0, 0), ('y', a), ((x0 + x1) / 2, 0, z))
        m.e += q.e; m.t.update(q.t)
    for i, (y, d) in enumerate(((27, 0), (28.6, 1.4), (30.2, 3))): m.b(-16 + d, y, 5 + d * 1.6, 32 - d, y + 1.7, 16, 'slate' if i else trim)
    m.b(-14, -2.8, 9, 30, -1.6, 16, w); m.b(-15.5, -12, 9, 31.5, -10.6, 16, trim); [tube(m, (x, -15.6, 15), (x, -11, 9), 1.6, w) for x in (-8, 8, 24)]; return m
prop('bow_window', 'Bow Window', [bow('dark', 'oak'), bow('ebony', 'ebony'), bow('cherry', 'creampaint'), bow('mauve', 'gold'), bow('spruce', 'pale')], (0, 0, 7, 16, 16, 16), sound='glass')
# ---------- winter
def ice(k): m = M('x'); r = random.Random(k); [m.b(x, 15.1, 1.2, x + 3.4, 16, 3.4, 'ice') for x in (.4, 5, 8.2, 12.2)]; [(m.b(x, 15 - L, 1.8, x + .9, 15, 2.8, 'ice'), m.b(x + .2, 15 - L * 1.5, 2.1, x + .7, 15 - L, 2.6, 'ice')) for x, L in ((1 + i * 2.2 + r.random(), 1.6 + r.random() * 6) for i in range(7))]; return m
# a rope of pine across the street, one piece a block: 0 hangs lowest, 3 is tied to the wall; baubles, and a lantern under every second piece
def garland(i):
    import random
    m = M('x'); r = random.Random(40 + i); h = lambda z: 4 + 28.8 * ((i + z / 16 - .5) / 3.5) ** 2 - 16 * (0, 0, 0, 1)[i]; p = [(8, h(z), z) for z in (0, 4, 8, 12, 16)]
    for a, b in zip(p, p[1:]): tube(m, a, b, 2.3, 'leafdark')
    for k in range(13):
        z = .6 + k * 1.2; y = h(z); a = k * 2.4 + i; l = 2.6 + r.random() * 1.4; tube(m, (8, y, z), (8 + l * math.cos(a), y + l * math.sin(a), z + r.uniform(-1.4, 1.4)), 1.1, 'leafdark' if k % 3 else 'leaf')
    for k, c in ((3, 'candy_r'), (8, 'gold'), (13, 'candy_r')): m.ball(8 + (1.6 if k == 8 else -1.6), h(k) - 1.8, k, 1.25, c)
    if i % 2 == 0: tube(m, (8, h(8), 8), (8, h(8) - 4, 8), .4, 'blackiron'); lantern4(m, 8, h(8) - 14, 8, .95)
    return m
prop('pine_garland', 'Pine Garland', [garland(i) for i in range(4)], (4, 0, 0, 12, 10, 16), light=13, solid=False, sound='grass', lit=True)
prop('icicles', 'Icicles', [ice(i) for i in range(4)], (0, 8, 1, 16, 16, 4), solid=False, sound='glass')
def garland(k):
    m = M('x'); pts = [(x, 13.6 - 5.2 * (1 - ((x - 8) / 8) ** 2), 14.4) for x in range(0, 17, 2)]; [tube(m, pts[i], pts[i + 1], 1.6, 'leafdark') for i in range(8)]; r = random.Random(k); [m.b(x - 1, y - 1, 12.9, x + 1, y + 1, 15.6, ('leaf', 'leafdark')[i % 2], ('z', 40 * i + 15, (x, y, 14))) for i, (x, y, z) in enumerate(pts)]
    for i, (x, y, z) in enumerate(pts[1::2]): (m.b(x - .6, y - 2.1, 13.4, x + .6, y - .8, 14.6, 'amber', glow=15) if k == 0 else m.ball(x, y - 1.4, 13.6, .8, 'candy_r'))
    for x in (1, 15): m.b(x - 1.6, 12.4, 12.8, x + 1.6, 15, 14, 'cloth_r', ('z', 45, (x, 13.6, 13)))
    return m
prop('winter_garland', 'Winter Garland', [garland(0), garland(1)], (0, 8, 12, 16, 16, 16), light=7, solid=False, sound='grass')
def sledge(): m = M('x'); [(tube(m, (x, .6, -4), (x, .6, 16), 1, 'iron'), tube(m, (x, .6, -4), (x, 3.4, -7), 1, 'iron'), tube(m, (x, 3.2, -7), (x, 5.2, -5.6), 1, 'dark'), [m.b(x - .5, .8, z, x + .5, 4, z + 1, 'dark') for z in (0, 7, 14)]) for x in (3, 13)]; [m.b(2, 4, -3 + i * 3.2, 14, 5, -.4 + i * 3.2, 'oak') for i in range(6)]; tube(m, (3, 5, -5.6), (8, 2, -12), .5, 'rope'); tube(m, (13, 5, -5.6), (8, 2, -12), .5, 'rope'); m.b(4, 5, 6, 12, 9, 13, 'cloth_r', ('y', 10, (8, 5, 9))); m.b(4, 6.4, 5.9, 12, 7, 13.1, 'rope', ('y', 10, (8, 5, 9))); return m
prop('sledge', 'Sledge', sledge(), (1, 0, 0, 15, 6, 16), high=1)
# ---------- stalls, well, benches
def stall(k):
    m = M('x'); a, b = (('cloth_r', 'cloth_cream'), ('cloth_forest', 'cloth_cream'))[k]; [m.b(x, 0, z, x + 1.8, h, z + 1.8, 'weather_u') for x in (-15, 29.2) for z, h in ((0, 31), (13.4, 36))]; m.b(-14, 0, 1, 30, 11, 2.4, 'spruce_u'); m.b(-15.6, 11, -1, 31.6, 12.6, 14, 'oak'); m.b(-14, 0, 2, -12.6, 11, 13, 'spruce_u'); m.b(28.6, 0, 2, 30, 11, 13, 'spruce_u')
    for i in range(8): x = -16 + i * 6; m.b(x, 32.6, -6, x + 6, 33.6, 16, a if i % 2 else b, ('x', -16, (8, 33, 8))); m.b(x, 26.8, -6.6, x + 6, 30.4, -5.8, a if i % 2 else b); m.b(x + 1.4, 25.6, -6.6, x + 4.6, 26.8, -5.8, a if i % 2 else b)
    if k == 0:                                                              # roast chestnuts
        m.cyl(0, 6, 5.4, 12.6, 17.4, 'blackiron', 3); m.cyl(0, 6, 4.7, 17, 17.8, 'ember', 3, glow=12); m.cyl(0, 6, 5, 18.2, 19, 'iron', 3); r = random.Random(1); [m.ball(x, 19.6, z, .9, 'leather') for x, z in [(0 + 3.6 * math.cos(i * 2.4) * math.sqrt(i / 14), 6 + 3.6 * math.sin(i * 2.4) * math.sqrt(i / 14)) for i in range(14)]]
        for i in range(5): x = 11 + i * 3.6; q = M('c'); q.cyl(x, 4, 1.1, 12.6, 15, 'paper'); q.cyl(x, 4, 1.5, 15, 16.6, 'page'); q.ball(x, 17, 4, 1, 'leather'); m.e += q.e; m.t.update(q.t)
        m.b(12, 12.6, 8, 26, 15, 13, 'sack'); [m.ball(14 + i * 2.6, 15.3, 10.4, 1, 'leather') for i in range(5)]
    else:
        for i in range(6):
            x = -11 + i * 7.6; c = ('candy_r', 'candy_y', 'candy_v', 'china', 'candy_p', 'candy_b')[i]; m.cyl(x, 5 + i % 2 * 4, 2.6, 12.6, 16.4, ('copper', 'china')[i % 2]); [(tube(m, (x, 15, 5 + i % 2 * 4), (x + 2.4 * math.cos(j * 1.3), 20 + j % 2 * 2, 5 + i % 2 * 4 + 2.4 * math.sin(j * 1.3)), .4, 'leaf'), m.ball(x + 2.4 * math.cos(j * 1.3), 20.6 + j % 2 * 2, 5 + i % 2 * 4 + 2.4 * math.sin(j * 1.3), 1.2, c)) for j in range(5)]; m.cyl(x, 5 + i % 2 * 4, 2.3, 16, 17.6, 'leaf')
    return m
big('market_stall', 'Market Stall', [stall(0), stall(1)], light=10)
def well():
    m = M('x')
    for i in range(12): a = i * 30; m.b(3.4, 0, 20, 12.6, 11, 25, ('stone', 'stone_moss', 'stone_crack')[i % 3], ('y', a, (8, 5, 8))); m.b(3, 11, 19.4, 13, 13, 25.6, 'stone', ('y', a, (8, 12, 8)))
    m.cyl(8, 8, 13, 0, 3, 'wetstone', 3); [m.b(x, 11, 6.6, x + 2.8, 40, 9.4, 'weather_u') for x in (-12, 25.2)]; m.b(-12, 39, 6, 28, 41.4, 10, 'weather')
    for s in (-1, 1): [m.b(-17 + i * 7.15, 44 - 1, 8 - 1, -10 + i * 7.15, 45.2, 8 + 21, 'slate' if (i + s) % 3 else 'stone_moss', {'x': 38, 'y': 0 if s > 0 else 180, 'z': 0, 'origin': [8, 50, 8]}) for i in range(7)]
    tube(m, (-12, 30, 8), (28, 30, 8), 2.6, 'oak'); tube(m, (28, 30, 8), (31, 30, 8), 1, 'iron'); tube(m, (31, 30, 8), (31, 25, 8), 1, 'iron'); tube(m, (31, 25, 8), (34, 25, 8), 1.2, 'dark'); [m.cyl(8, 8, 0, 0, 0, 'rope') if 0 else tube(m, (4 + i * 1.4, 28.4, 8), (4 + i * 1.4, 31.6, 8), 3.4, 'rope', .9) for i in range(5)]; tube(m, (10, 29, 6.4), (10, 18, 6.4), .6, 'rope'); q = M('b'); q.cyl(10, 6.4, 3, 11, 17, 'oak_u', 3); [q.cyl(10, 6.4, 3.25, y, y + .8, 'iron', 3) for y in (12, 15.4)]; q.cyl(10, 6.4, 2.4, 16.4, 17.1, 'ink', 3); m.e += q.e; m.t.update(q.t); return m
big('roofed_well', 'Village Well', well(), sound='stone')
def seat(k):
    m = M('x')
    if k < 2:
        w = ('weather', 'dark')[k]; [(m.b(x, 0, 4, x + 2, 7, 12, 'blackiron' if k else 'weather_u'), m.b(x, 7, 11.6, x + 1.6, 17, 13, 'blackiron' if k else 'weather_u', ('x', 8, (8, 7, 12)))) for x in (-14, 7, 28)]; [m.b(-16, 7 + .02 * i, 3.4 + i * 2.8, 32, 8.2, 5.8 + i * 2.8, w) for i in range(3)]; [m.b(-16, 10 + i * 3.4, 12, 32, 12.4 + i * 3.4, 13, w, ('x', 8, (8, 7, 12))) for i in range(2)]
    else: m.b(-14, 0, 4, -8, 7, 12, 'stone_moss'); m.b(24, 0, 4, 30, 7, 12, 'stone'); m.b(-16, 7, 3, 32, 10, 13, 'stone_moss')
    return m
prop('park_bench', 'Long Bench', [seat(0), seat(1), seat(2)], (0, 0, 3, 16, 9, 13))
m = M('x'); m.cyl(8, 8, 3.4, 0, 1.4, 'spruce'); m.cyl(8, 8, .9, 1, 22, 'spruce'); tube(m, (1, 22, 8), (15, 22, 8), 1.4, 'bark'); m.b(5, 15, 5, 11, 15.8, 11, 'brass'); m.b(5.6, 15.8, 5.6, 10.4, 16.4, 10.4, 'straw'); prop('owl_stand', 'Owl Stand', m, (4, 0, 4, 12, 22, 12))
def pot(k):
    m = M('x'); h, r = ((16, 4), (11, 5), (20, 3.2))[k]; c = ('copper', 'stone', 'rust')[k]; m.cyl(8, 8, r, 0, h * .8, c, 3); m.cyl(8, 8, r + 1, h * .78, h * .9, c, 3); m.cyl(8, 8, r + .3, h * .9, h, c, 3); m.cyl(8, 8, r - .9, h - .2, h + .2, 'soot', 3); m = moved(m, (0, 0, 0), ('z', (4, -3, 6)[k]), (8, 0, 8)); return m
prop('chimney_pot', 'Smoking Chimney Pot', [pot(i) for i in range(3)], (4, 0, 4, 12, 15, 12), sound='stone', kind='smoke')
def barrow():
    m = M('x'); q = M('w'); [wheel(q, 8, 9, z, z + 2.2, 9, 1.8, 10, 'oak', 'dark', 'iron', 14, 1.1) for z in (-9, 23)]; q = moved(q, (0, 0, 0), None); m.e += q.e; m.t.update(q.t); tube(m, (8, 9, -8), (8, 9, 25), 1.8, 'iron')
    m.b(-14, 11, -5, 30, 12.6, 21, 'weather'); [m.b(-14, 12.6 + i * 3.2, z, 30, 15.4 + i * 3.2, z + 1, 'weather') for z in (-5, 20) for i in range(2)]; [m.b(x, 12.6 + i * 3.2, -5, x + 1, 15.4 + i * 3.2, 21, 'weather') for x in (-14,) for i in range(2)]; [tube(m, (28, 12, z), (46, 9, z), 1.8, 'weather_u') for z in (-3, 19)]; tube(m, (45, 9, -3), (45, 9, 19), 1.4, 'weather_u'); [m.b(x, 0, 7, x + 1.6, 11, 9, 'weather_u') for x in (26,)]
    m.b(-12, 12.6, -3, 4, 21, 9, 'straw', ('y', 6, (-4, 12, 3))); m.b(6, 12.6, 3, 20, 20, 17, 'sack', ('y', -12, (13, 12, 10))); q = M('p'); [q.ball(x, 17, z, 4.4, 'pumpkin') for x, z in ((23, 2), (-4, 15))]; m.e += q.e; m.t.update(q.t); return m
big('hand_cart', 'Handcart', barrow())

m = M('x'); ringy(m, 8, 8, 0, 2, 5, 1.4, 'blackiron', 10); prop('smoke_vent', 'Smoke Vent', m, (2, 0, 2, 14, 2, 14), solid=False, sound='metal', kind='smoke')
