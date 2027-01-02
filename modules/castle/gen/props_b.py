# Small things, food, lights, school equipment, the strange and the broken. Runs inside props.py after props_a.py. Things that stand on a table start at y = 0 (the table top is at 15: put them in the block above, they sink by one pixel).
D = -1                                                               # the table top seen from the block above
def many(fns): return [solo(*f) if isinstance(f, tuple) else solo(f) for f in fns]
# ---------- the feast
def plate(m, x, z, y=D, r=3.4, mat='gold'): m.cyl(x, z, r * .6, y, y + .3, mat); m.cyl(x, z, r, y + .3, y + .7, mat, 3)
def goblet_(m, x, z, y=D, s_=1, mat='gold', wine='jam'): m.cyl(x, z, 1.2 * s_, y, y + .4, mat); m.b(x - .35 * s_, y, z - .35 * s_, x + .35 * s_, y + 2.4 * s_, z + .35 * s_, mat); m.cyl(x, z, 1.35 * s_, y + 2.2 * s_, y + 5 * s_, mat); m.b(x - .8 * s_, y + 4.9 * s_, z - .8 * s_, x + .8 * s_, y + 5.1 * s_, z + .8 * s_, wine)
def setting(m, full):                                                # the guest sits at the front
    plate(m, 7, 4.6, r=3.6); goblet_(m, 12.6, 7); m.b(2, D, 2, 2.5, D + .3, 7, 'silver'); m.b(1.7, D, 6.6, 2.8, D + .3, 8, 'silver'); m.b(11.2, D, 2, 11.7, D + .3, 7.6, 'silver'); m.b(13, D, 1.6, 15, D + .5, 4.4, 'cloth_white', ('y', 12, (14, 0, 3)))
    if full == 1: m.b(5, D + .7, 3.4, 8, D + 2, 5.6, 'meat', ('y', 20, (7, 0, 4))); m.ball(8.8, D + 1.3, 5.8, .9, 'potato'); m.ball(7.6, D + 1.2, 6.6, .8, 'potato'); [m.b(4.6 + i * .8, D + .7, 5.8, 5.2 + i * .8, D + 1.5, 6.6, 'greens') for i in range(3)]; m.b(5.4, D + 1.9, 3.8, 7.6, D + 2.2, 5.2, 'choc', ('y', 20, (7, 0, 4)))
    if full == 2: m.b(5.2, D + .7, 3.2, 9, D + 2.2, 6, 'crust', ('y', -15, (7, 0, 4))); m.b(5.6, D + 2.2, 3.5, 8.6, D + 2.8, 5.7, 'custard', ('y', -15, (7, 0, 4))); m.ball(7, D + 3.2, 4.6, .7, 'jam')
prop('place_setting', 'Place Setting', [solo(setting, i) for i in range(3)], (2, 0, 1, 15, 4, 9), high=0, solid=False, sound='metal')
def dish(m, k):
    for x, r in ((8, 5.6),): m.cyl(x, 8, r * .5, D, D + .5, 'gold'); m.cyl(x, 8, r, D + .5, D + 1.1, 'gold', 3)
    y = D + 1.1
    if k == 1:                                                       # roast bird
        m.ball(8, y + 2.4, 8, 3, 'skin'); m.b(5.4, y + .4, 5, 10.6, y + 3.6, 11.6, 'skin'); [(m.b(8 + q * 3.2 - .9, y + 1, 4.6, 8 + q * 3.2 + .9, y + 2.8, 9, 'skin', ('y', q * 14, (8, y, 8))), m.b(8 + q * 3.2 - .4, y + 1.5, 2, 8 + q * 3.2 + .4, y + 2.3, 5, 'bone', ('y', q * 14, (8, y, 8))), m.b(8 + q * 2.6 - .5, y + 2, 8.4, 8 + q * 2.6 + .5, y + 4, 11, 'crust')) for q in (-1, 1)]
        for i in range(8): a = i * .785; m.ball(8 + 4.7 * math.cos(a), y + .7, 8 + 4.7 * math.sin(a), .85, ('potato', 'orange', 'greens')[i % 3])
    elif k == 2:                                                     # pie with a lattice, one slice missing
        m.cyl(8, 8, 4.8, y, y + 2, 'crust', 3); m.cyl(8, 8, 4.2, y + 1.8, y + 2.3, 'jam', 3); [m.b(3.8 + i * 2, y + 2.2, 4, 4.5 + i * 2, y + 2.7, 12, 'crust') for i in range(5)]; [m.b(4, y + 2.4, 3.8 + i * 2, 12, y + 2.9, 4.5 + i * 2, 'crust') for i in range(5)]; m.b(7.4, y + 2.6, 7.4, 8.6, y + 3.8, 8.6, 'crust')
    elif k == 3:                                                     # pyramid of fruit
        r = random.Random(2); 
        for lv, (n, R_) in enumerate(((8, 3.9), (5, 2.5), (3, 1.2), (1, 0))):
            for i in range(n): a = i / n * 6.283 + lv; m.ball(8 + R_ * math.cos(a), y + 1.1 + lv * 1.75, 8 + R_ * math.sin(a), 1.35, r.choice(('apple', 'lime', 'orange', 'grape', 'apple')))
        m.b(7.7, y + 7.4, 7.7, 8.3, y + 9, 8.3, 'choc'); m.b(8, y + 8, 7.4, 10, y + 8.3, 8.6, 'greens', ('z', 20, (8, y + 8, 8)))
    elif k == 4:                                                     # trembling pudding with cream
        m.cyl(8, 8, 4.4, y, y + 2, 'choc', 3); m.cyl(8, 8, 3.7, y + 2, y + 4, 'choc', 3); m.cyl(8, 8, 2.8, y + 4, y + 5.4, 'cream'); [m.b(8 + 3 * math.cos(a) - .5, y + 2.6 + (i % 2), 8 + 3 * math.sin(a) - .5, 8 + 3.6 * math.cos(a) + .5, y + 4.6, 8 + 3.6 * math.sin(a) + .5, 'cream') for i, a in enumerate((0, .9, 1.8, 2.7, 3.6, 4.5, 5.4))]; m.ball(8, y + 6, 8, .9, 'apple')
    elif k == 5: [m.b(3.6 + i * 2.3, y, 5 + i % 2, 5.4 + i * 2.3, y + 2, 11 - i % 2, 'crust', ('y', 10 - i * 7, (8, y, 8))) for i in range(4)]; [m.b(4.4 + i * 2, y + 1.8, 6, 6.2 + i * 2, y + 3.4, 11, 'crust', ('y', -12 + i * 9, (8, y, 8))) for i in range(3)]; [m.b(3.8 + i * 2.3, y + 2, 7 + q * 1.6, 5.2 + i * 2.3, y + 2.2, 7.6 + q * 1.6, 'cream', ('y', 10 - i * 7, (8, y, 8))) for i in range(4) for q in range(2)]      # loaves
    elif k == 6:                                                     # treacle tart and small cakes on a stand
        m.b(7.6, y, 7.6, 8.4, y + 7, 8.4, 'gold'); m.cyl(8, 8, 3.4, y + 4, y + 4.4, 'gold', 3)
        for i in range(7): a = i * .9; m.b(8 + 3.9 * math.cos(a) - 1, y, 8 + 3.9 * math.sin(a) - 1, 8 + 3.9 * math.cos(a) + 1, y + 1.5, 8 + 3.9 * math.sin(a) + 1, 'crust'); m.b(8 + 3.9 * math.cos(a) - .9, y + 1.5, 8 + 3.9 * math.sin(a) - .9, 8 + 3.9 * math.cos(a) + .9, y + 2.2, 8 + 3.9 * math.sin(a) + .9, ('cloth_pink', 'cream', 'custard')[i % 3])
        for i in range(5): a = i * 1.256; m.b(8 + 2.2 * math.cos(a) - .8, y + 4.4, 8 + 2.2 * math.sin(a) - .8, 8 + 2.2 * math.cos(a) + .8, y + 5.6, 8 + 2.2 * math.sin(a) + .8, 'custard'); m.ball(8 + 2.2 * math.cos(a), y + 6, 8 + 2.2 * math.sin(a), .5, 'jam')
    elif k == 7: m.cyl(8, 8, 4, y, y + 2.4, 'china', 3); r = random.Random(3); [m.ball(8 + r.uniform(-2.8, 2.8), y + 2.6 + r.random(), 8 + r.uniform(-2.8, 2.8), 1.1, 'potato') for i in range(12)]; [m.b(8 + r.uniform(-3, 3), y + 3.4, 8 + r.uniform(-3, 3), 8.6 + r.uniform(-3, 3), y + 3.9, 8.6 + r.uniform(-3, 3), 'greens') for i in range(4)]
prop('platter', 'Feast Platter', [solo(dish, i) for i in range(8)], (2, 0, 2, 14, 6, 14), high=0, solid=False, sound='metal')
def jug_(m): m.cyl(8, 8, 2, D, D + .6, 'gold'); m.cyl(8, 8, 3, D + .6, D + 5, 'gold'); m.cyl(8, 8, 2, D + 5, D + 8, 'gold'); m.cyl(8, 8, 2.5, D + 8, D + 8.6, 'gold'); m.b(7.2, D + 7.4, 4.4, 8.8, D + 8.8, 6.4, 'gold'); [m.b(*q, 'gold') for q in ((7.5, D + 2.6, 10.6, 8.5, D + 3.4, 13), (7.5, D + 3, 12.4, 8.5, D + 7.6, 13.2), (7.5, D + 7, 9.6, 8.5, D + 7.8, 13.2))]; goblet_(m, 3, 5, wine='orange'); m.ball(8, D + 3, 5, .6, 'ruby')
prop('jug', 'Pumpkin Juice Jug', solo(jug_), (4, 0, 4, 12, 8, 12), high=0, solid=False, sound='metal')
def candle_(m, x, y, z, h, r=.8, lit=True):
    m.b(x - r, y, z - r, x + r, y + h, z + r, 'wax'); m.b(x - r - .3, y + h * .35, z - r * .5, x - r + .1, y + h - .2, z + r * .4, 'wax'); m.b(x + r * .1, y + h * .55, z + r - .1, x + r * .9, y + h, z + r + .3, 'wax'); m.b(x - .15, y + h, z - .15, x + .15, y + h + .7, z + .15, 'ink')
    if lit: m.b(x - .6, y + h + .5, z - .6, x + .6, y + h + 1.6, z + .6, 'fire', glow=15); m.b(x - .4, y + h + 1.4, z - .4, x + .4, y + h + 2.5, z + .4, 'ember', glow=15); m.b(x - .2, y + h + 2.3, z - .2, x + .2, y + h + 3.3, z + .2, 'ember', glow=15)
def candelabra_(m, mat='gold', y=D):
    m.cyl(8, 8, 2.6, y, y + .8, mat); m.b(7.5, y, 7.5, 8.5, y + 9, 8.5, mat); m.ball(8, y + 3, 8, 1.1, mat); m.b(2.6, y + 6, 7.6, 13.4, y + 6.7, 8.4, mat); m.b(7.6, y + 6, 2.6, 8.4, y + 6.7, 13.4, mat)
    for x, z in ((3, 8), (13, 8), (8, 3), (8, 13)): m.b(x - .4, y + 6, z - .4, x + .4, y + 8, z + .4, mat); m.b(x - 1.2, y + 8, z - 1.2, x + 1.2, y + 8.5, z + 1.2, mat); candle_(m, x, y + 8.5, z, 3.4, .6)
    m.b(6.8, y + 9, 6.8, 9.2, y + 9.5, 9.2, mat); candle_(m, 8, y + 9.5, 8, 4.4, .7)
prop('candelabra', 'Candelabra', [solo(candelabra_, 'gold'), solo(candelabra_, 'silver'), solo(candelabra_, 'iron')], (3, 0, 3, 13, 14, 13), light=14, high=0, solid=False, sound='metal')
def tea(m):
    m.cyl(9, 9, 2.6, D, D + 3.6, 'china'); m.cyl(9, 9, 1.4, D + 3.6, D + 4.2, 'cloth_y'); m.ball(9, D + 4.6, 9, .5, 'gold'); m.b(5, D + 1.6, 8.6, 6.8, D + 2.4, 9.4, 'china'); m.b(4.6, D + 2, 8.6, 5.4, D + 3.8, 9.4, 'china'); m.b(11.4, D + .8, 8.6, 13, D + 1.4, 9.4, 'china'); m.b(12.4, D + 1, 8.6, 13, D + 3, 9.4, 'china')
    for x, z in ((3.4, 4), (12.4, 3.4)): m.cyl(x, z, 1.9, D, D + .3, 'china'); m.cyl(x, z, 1.1, D + .3, D + 2, 'china'); m.b(x - .7, D + 1.9, z - .7, x + .7, D + 2.1, z + .7, 'choc')
    m.cyl(3.4, 12, 2.2, D, D + .3, 'cloth_y'); [m.b(2 + i, D + .3, 11 + i % 2, 3.4 + i, D + 1, 12.6 + i % 2, 'crust') for i in range(3)]
prop('tea_set', 'Tea and Biscuits', solo(tea), (1, 0, 2, 14, 4, 14), high=0, solid=False, sound='glass')
# ---------- books and paper
def obook(m, k):
    c = ('hide_r', 'hide_g', 'hide_b')[k]
    for q in (-1, 1): o = ('z', q * 9, (8, D, 8)); m.b(8, D, 3.4, 8 + q * 6.4, D + .5, 12.6, c, o); m.b(8, D + .5, 3.9, 8 + q * 5.9, D + 1.5, 12.1, 'page', o)
    m.b(7.7, D + 1.2, 3.2, 8.3, D + 1.9, 10, 'jam'); m.b(7.6, D, 2, 8.4, D + .3, 4, 'jam')
    if k == 2: m.b(9.4, D + 2.2, 5, 12.4, D + 2.5, 8, 'cloth_y', ('z', 9, (8, D, 8)))
prop('open_book', 'Open Book', [solo(obook, i) for i in range(3)], (1, 0, 3, 15, 2, 13), high=0, solid=False, sound='wool')
def pile(m, k):
    r = random.Random(k + 11); y = D
    for i in range((3, 5, 7, 2)[k]):
        h, w, d, a = r.choice((1.4, 1.8, 2.4)), r.uniform(5, 7), r.uniform(7, 9), r.uniform(-24, 24); c = r.choice(('hide_r', 'hide_g', 'hide_b', 'hide_y', 'cloth_violet', 'choc')); o = ('y', a, (8, y, 8)); m.b(8 - w / 2, y, 8 - d / 2, 8 + w / 2, y + .35, 8 + d / 2, c, o); m.b(8 - w / 2 + .5, y + .35, 8 - d / 2 + .4, 8 + w / 2, y + h - .35, 8 + d / 2 - .4, 'page', o); m.b(8 - w / 2, y + h - .35, 8 - d / 2, 8 + w / 2, y + h, 8 + d / 2, c, o); m.b(8 + w / 2 - .4, y, 8 - d / 2, 8 + w / 2 + .2, y + h, 8 + d / 2, c, o); m.b(8 + w / 2, y + .3, 8 - d / 4, 8 + w / 2 + .3, y + h - .3, 8 - d / 4 + .8, 'gold', o); y += h
    if k == 3: candle_(m, 7.4, y, 8, 3)
prop('book_pile', 'Pile of Books', [solo(pile, i) for i in range(4)], (3, 0, 3, 13, 10, 13), high=0, solid=False, sound='wool')
def paper_(m, k):
    if k == 0: m.b(3, D, 3, 11, D + .25, 13, 'page', ('y', 10, (8, 0, 8))); m.b(2.6, D, 2.4, 11.4, D + 1.2, 3.6, 'paper', ('y', 10, (8, 0, 8))); m.cyl(13, 11, 1.2, D, D + 2, 'ink'); m.b(12.7, D + 1, 10.7, 13.3, D + 10, 11.3, 'feather', ('z', -24, (13, D + 1, 11))); m.b(12.2, D + 4.6, 10.3, 13.8, D + 10.4, 11.7, 'feather', ('z', -24, (13, D + 1, 11)))
    elif k == 1: [(m.b(4, D + y, z, 13, D + y + 1.8, z + 1.8, 'paper', ('y', a, (8, 0, 8))), m.b(7.8, D + y - .1, z - .1, 9.4, D + y + 1.9, z + 1.9, c, ('y', a, (8, 0, 8)))) for y, z, a, c in ((0, 5, 8, 'cloth_r'), (0, 7.6, -5, 'cloth_g'), (0, 10, 12, 'cloth_b'), (1.7, 6.6, 20, 'cloth_y'))]
    elif k == 2: m.b(1, D, 2, 15, D + .25, 14, 'paper'); m.b(3, D + .2, 4, 8, D + .35, 9, 'moss'); m.b(9, D + .2, 6, 13, D + .35, 12, 'globe'); m.b(.6, D, 1.6, 15.4, D + .9, 2.4, 'paper'); m.cyl(13, 4, .9, D, D + .7, 'brass'); m.b(4, D + .3, 10, 11, D + .5, 10.5, 'jam', ('y', 25, (8, 0, 10)))      # a map
    else: [m.b(4 + i * .3, D + i * .5, 4 + (i * 7 % 3) * .4, 11 + i * .3, D + i * .5 + .4, 9 + (i * 7 % 3) * .4, 'paper', ('y', i * 17 - 30, (8, 0, 7))) for i in range(5)]; m.b(7, D + 2.4, 5.6, 8.4, D + 2.9, 7, 'jam', ('y', 38, (8, 0, 7)))      # letters with a seal
prop('parchment', 'Parchment', [solo(paper_, i) for i in range(4)], (2, 0, 2, 14, 2, 14), high=0, solid=False, sound='wool')
# ---------- instruments
def globe_(m): m.cyl(8, 8, 3.4, D, D + 1, 'walnut'); m.b(7.5, D + 1, 7.5, 8.5, D + 3, 8.5, 'brass'); m.ball(8, D + 7.4, 8, 3.9, 'globe'); [m.b(*q, 'brass', ('z', 23, (8, D + 7.4, 8))) for q in ((7.6, D + 2.6, 7.6, 8.4, D + 12.2, 8.4), (3, D + 7, 7.6, 3.7, D + 7.8, 8.4))]; [m.b(8 + 4.8 * math.cos(a) - .5, D + 7.4 + 4.8 * math.sin(a) - .9, 7.5, 8 + 4.8 * math.cos(a) + .5, D + 7.4 + 4.8 * math.sin(a) + .9, 8.5, 'brass', ('z', math.degrees(a), (8 + 4.8 * math.cos(a), D + 7.4 + 4.8 * math.sin(a), 8))) for a in [i * .4 - 1.7 for i in range(9)]]
def scales(m): m.b(5, D, 6, 11, D + 1, 10, 'walnut'); m.b(7.5, D + 1, 7.5, 8.5, D + 10, 8.5, 'brass'); m.ball(8, D + 10.4, 8, .8, 'brass'); m.b(2, D + 9, 7.7, 14, D + 9.6, 8.3, 'brass', ('z', 7, (8, D + 9.3, 8))); [(m.b(x - .15, y + 1, 7.85, x + .15, D + 9.3 + q, 8.15, 'brass'), m.cyl(x, 8, 2.1, y, y + .6, 'brass')) for x, y, q in ((2.4, D + 2.6, -.6), (13.6, D + 4.4, .6))]; m.ball(2.4, D + 4, 8, .9, 'moss'); m.b(13, D + 5, 7.4, 14.2, D + 6, 8.6, 'iron')
def crystal(m): m.cyl(8, 8, 3, D, D + .8, 'gold'); m.cyl(8, 8, 2, D + .8, D + 1.6, 'cloth_violet'); m.ball(8, D + 5, 8, 3.4, 'gl_violet'); m.ball(8, D + 5, 8, 1.4, 'china', glow=9)
def skull_(m): m.b(5, D + 2, 5, 11, D + 7.4, 12, 'bone'); m.b(5.6, D + 7, 5.6, 10.4, D + 8.2, 11, 'bone'); m.b(6, D, 5.2, 10, D + 2, 8.4, 'bone'); [m.b(x, D + 3.6, 4.7, x + 1.6, D + 5.4, 5.6, 'ink') for x in (5.8, 8.6)]; m.b(7.6, D + 2.6, 4.7, 8.4, D + 3.4, 5.6, 'ink'); [m.b(6.2 + i, D + 1.4, 4.9, 6.8 + i, D + 2.2, 5.4, 'china') for i in range(4)]; candle_(m, 8, D + 8.2, 8.4, 2, .9)
def lamp_(m, c='gl_green', mat='brass'): m.cyl(8, 8, 2.6, D, D + .8, mat); m.b(7.6, D, 7.6, 8.4, D + 6.6, 8.4, mat); m.b(3.4, D + 6.6, 5.6, 12.6, D + 9, 10.4, c, glow=12); m.b(4.4, D + 9, 6.4, 11.6, D + 10, 9.6, c, glow=12); m.b(3, D + 6.3, 5.2, 13, D + 6.8, 10.8, mat); m.b(7.4, D + 10, 7.4, 8.6, D + 11, 8.6, mat)
def vase(m, c): m.cyl(8, 8, 1.6, D, D + 1, 'china'); m.cyl(8, 8, 2.3, D + 1, D + 4, 'china'); m.cyl(8, 8, 1.4, D + 4, D + 5, 'china'); r = random.Random(4); [(m.b(7.85, D + 4.4, 7.85, 8.15, D + 9 + i % 3, 8.15, 'greens', {'x': r.uniform(-22, 22), 'y': 0, 'z': r.uniform(-22, 22), 'origin': [8, 4, 8]}), m.b(7.1, D + 9 + i % 3, 7.1, 8.9, D + 10.4 + i % 3, 8.9, c if i % 3 else 'cloth_white', m.e[-1]['rotation'])) for i in range(6)]
def mortar(m): m.cyl(7, 8, 1.8, D, D + .8, 'stonecut'); m.cyl(7, 8, 2.8, D + .8, D + 4, 'stonecut'); m.b(5.4, D + 3.9, 6.4, 8.6, D + 4.1, 9.6, 'moss'); m.b(6.6, D + 3, 7.6, 7.4, D + 8, 8.4, 'bone', ('z', -28, (7, D + 3, 8))); m.b(11, D, 4, 12.2, D + .3, 11, 'silver', ('y', 14, (12, 0, 8))); m.b(10.8, D, 10.4, 12.4, D + .7, 13, 'walnut', ('y', 14, (12, 0, 8))); m.b(12.6, D, 5, 14.6, D + 1.4, 6.4, 'greens')
prop('globe', 'Globe', solo(globe_), (3, 0, 4, 13, 12, 12), high=0, sound='metal'); prop('scales', 'Brass Scales', solo(scales), (1, 0, 6, 15, 11, 10), high=0, solid=False, sound='metal'); prop('crystal_ball', 'Crystal Ball', solo(crystal), (4, 0, 4, 12, 8, 12), light=6, high=0, sound='glass'); prop('candle_skull', 'Skull with a Candle', solo(skull_), (5, 0, 5, 11, 8, 12), light=9, high=0, sound='stone')
prop('desk_lamp', 'Desk Lamp', [solo(lamp_, 'gl_green'), solo(lamp_, 'gl_amber'), solo(lamp_, 'gl_blue', 'silver'), solo(lamp_, 'gl_red')], (3, 0, 5, 13, 11, 11), light=14, high=0, solid=False, sound='glass'); prop('flower_vase', 'Vase of Flowers', [solo(vase, c) for c in ('cloth_r', 'cloth_y', 'cloth_pink', 'cloth_violet')], (5, 0, 5, 11, 10, 11), high=0, solid=False, sound='glass'); prop('mortar', 'Mortar and Knife', solo(mortar), (4, 0, 3, 15, 5, 13), high=0, solid=False, sound='stone')
def chess(m):
    m.b(1, D, 1, 15, D + 1.2, 15, 'walnut'); [m.b(2 + i * 1.5, D + 1.2, 2 + j * 1.5, 3.5 + i * 1.5, D + 1.4, 3.5 + j * 1.5, 'china' if (i + j) % 2 else 'jam') for i in range(8) for j in range(8)]
    for i, j, c, h in ((0, 0, 'ink', 2.4), (1, 0, 'ink', 3), (3, 0, 'ink', 4), (4, 0, 'ink', 4.4), (7, 0, 'ink', 2.4), (0, 1, 'ink', 1.6), (2, 2, 'ink', 1.6), (4, 3, 'ink', 1.6), (6, 1, 'ink', 1.6), (0, 7, 'china', 2.4), (3, 7, 'china', 4), (4, 7, 'china', 4.4), (6, 7, 'china', 3), (7, 7, 'china', 2.4), (1, 6, 'china', 1.6), (3, 4, 'china', 1.6), (5, 5, 'china', 3), (7, 6, 'china', 1.6)): x, z = 2.75 + i * 1.5, 2.75 + j * 1.5; m.b(x - .55, D + 1.4, z - .55, x + .55, D + 1.9, z + .55, c); m.b(x - .35, D + 1.9, z - .35, x + .35, D + 1.4 + h, z + .35, c); m.b(x - .5, D + .8 + h, z - .5, x + .5, D + 1.4 + h, z + .5, c)
prop('chess_board', 'Wizard Chess Board', solo(chess), (1, 0, 1, 15, 3, 15), high=0, solid=False)
def scope(m):                                                        # on a tripod, two blocks high, looking up and north
    for a in (30, 150, 270): m.b(7.4, 0, 7.4, 8.6, 15, 8.6, 'mahogany', {'x': 0, 'y': a, 'z': 17, 'origin': [8, 15, 8]}); m.b(7.2, 0, 7.2, 8.8, 1.4, 8.8, 'brass', {'x': 0, 'y': a, 'z': 17, 'origin': [8, 15, 8]})
    m.cyl(8, 8, 2, 14, 16.4, 'brass'); m.b(7.2, 16, 7.2, 8.8, 19, 8.8, 'brass'); o = ('x', 28, (8, 20, 8))
    for z0, z1, r, c in ((-8, 0, 2.7, 'brass'), (-9, -7.4, 3.1, 'gold'), (0, 9, 2.2, 'mahogany'), (-.8, .8, 2.9, 'gold'), (8.4, 9.6, 2.5, 'gold'), (9.6, 15, 1.6, 'brass'), (14.6, 16, 2, 'gold')): m.b(8 - r, 20 - r * .6, z0, 8 + r, 20 + r * .6, z1, c, o); m.b(8 - r * .6, 20 - r, z0 + .01, 8 + r * .6, 20 + r, z1 - .01, c, o)
    m.b(6, 18, -9.1, 10, 22, -8.8, 'gl_blue', o); m.b(9.6, 22, 6, 11, 23.4, 13, 'brass', o); m.ball(11, 19, 3, 1.2, 'gold')
prop('telescope', 'Brass Telescope', solo(scope), (3, 0, 3, 13, 16, 13), sound='metal')
# ---------- lights
def ringlamp(k):                                                     # hangs from the block above; three blocks wide
    m = M('x'); mat = ('iron', 'gold', 'bronze', 'silver', 'copper')[k]; c = {3: 'gl_green', 2: 'gl_blue'}.get(k); m.b(7.4, 8, 7.4, 8.6, 32, 8.6, 'iron'); R_ = 15
    for i in range(12): a = i * 30; m.b(8 - 4.1, 2, 8 - R_ - .6, 8 + 4.1, 3.6, 8 - R_ + .8, mat, ('y', a, (8, 3, 8)))
    for i in range(4): m.b(7.6, 2.4, -6.6, 8.4, 3.2, 8, mat, ('y', i * 90, (8, 3, 8))); m.b(7.7, 3, -5, 8.3, 3.6, 13, 'iron', {'x': -38 if i % 2 else 38, 'y': i // 2 * 90, 'z': 0, 'origin': [8, 14, 8]}) if i < 0 else None
    for i in range(4): m.b(7.7, 13, 7.7, 8.3, 13.6, 25, 'iron', {'x': 41, 'y': i * 90, 'z': 0, 'origin': [8, 13.4, 8]})
    m.ball(8, 13, 8, 1.8, mat); m.ball(8, 3, 8, 2.2, mat)
    for i in range(8):
        a = i * math.pi / 4 + .39; x, z = 8 + R_ * math.cos(a), 8 + R_ * math.sin(a); m.b(x - 1.4, 3.6, z - 1.4, x + 1.4, 4.2, z + 1.4, mat)
        if c and i % 2: m.b(x - 1.6, -2, z - 1.6, x + 1.6, 2, z + 1.6, c, glow=14); m.b(x - 1, -2.8, z - 1, x + 1, -2, z + 1, mat)
        else: candle_(m, x, 4.2, z, (4, 3, 4.6)[i % 3], .75)
    if k == 1: [m.b(8 + 12 * math.cos(q) - .5, -3, 8 + 12 * math.sin(q) - .5, 8 + 12 * math.cos(q) + .5, 2, 8 + 12 * math.sin(q) + .5, 'cloth_r') for q in (0, 1.57, 3.14, 4.71)]
    return m
prop('candle_ring', 'Candle Ring', [ringlamp(i) for i in range(5)], (2, 0, 2, 14, 14, 14), light=15, solid=False, sound='metal')
def sconce(k):
    m = M('x'); mat = ('brass', 'iron', 'silver')[k]; m.b(6, 3, 15, 10, 12, 16, mat); m.b(7, 1.6, 14.8, 9, 13.4, 15.6, mat); m.b(7.5, 5, 10, 8.5, 6, 15, mat); m.b(7.4, 5, 9.6, 8.6, 8, 10.8, mat); m.b(5.8, 8, 8, 10.2, 8.8, 12.4, mat)
    if k == 0: candle_(m, 8, 8.8, 10.2, 4, 1)
    elif k == 1: m.b(6.6, 6, 8.8, 9.4, 12, 11.6, 'walnut'); [m.b(8 - r, 12 + y, 10.2 - r, 8 + r, 14 + y, 10.2 + r, c, glow=15) for y, r, c in ((0, 1.7, 'fire'), (1.6, 1.2, 'ember'), (3, .6, 'ember'))]
    else: m.b(6.2, 8.8, 8.4, 9.8, 13.6, 12, 'gl_green', glow=15); m.b(5.8, 13.6, 8, 10.2, 14.4, 12.4, mat); m.b(7, 14.4, 9.2, 9, 15.4, 11.2, mat)
    return m
prop('wall_sconce', 'Wall Sconce', [sconce(i) for i in range(3)], (5, 2, 8, 11, 16, 16), light=14, solid=False, sound='metal')
def hanging(k):
    m = M('x'); m.b(7.5, 11, 7.5, 8.5, 16, 8.5, 'iron')
    if k == 0:                                                       # brass star for the scholars
        for ax, a in ((('z', 0), 0), (('z', 45), 0), (('x', 45), 0)): m.b(6, 0, 6, 10, 10, 10, 'gl_amber', (ax[0], ax[1], (8, 5, 8)), glow=14)
        for q in ((7.4, -2, 7.4, 8.6, 12, 8.6), (1, 4.4, 7.4, 15, 5.6, 8.6), (7.4, 4.4, 1, 8.6, 5.6, 15)): m.b(*q, 'brass')
    elif k == 1: m.cyl(8, 8, 3.4, 1, 8, 'gl_green', glow=14); m.cyl(8, 8, 3.8, .4, 1.2, 'silver'); m.cyl(8, 8, 3.8, 7.8, 8.8, 'silver'); m.cyl(8, 8, 2, 8.8, 11, 'silver'); m.b(7.2, -2, 7.2, 8.8, .4, 8.8, 'silver')
    elif k == 2: m.cyl(8, 8, 4.6, 3, 8, 'copper'); m.cyl(8, 8, 3, 8, 11, 'copper'); m.cyl(8, 8, 3.6, 1.4, 3.2, 'gl_amber', glow=15)
    else: m.b(4.6, 1, 4.6, 11.4, 9, 11.4, 'gl_amber', glow=14); [m.b(x, .4, z, x + 1, 9.6, z + 1, 'iron') for x in (4.2, 10.8) for z in (4.2, 10.8)]; m.b(3.8, 9, 3.8, 12.2, 10, 12.2, 'iron'); m.b(5.6, 10, 5.6, 10.4, 11.4, 10.4, 'iron'); m.b(3.8, 0, 3.8, 12.2, 1, 12.2, 'iron')
    return m
prop('hanging_lamp', 'Hanging Lamp', [hanging(i) for i in range(4)], (4, 0, 4, 12, 12, 12), light=15, solid=False, sound='metal')
def brazier():
    m = M('x'); [m.b(7.3, 0, 7.3, 8.7, 19, 8.7, 'iron', {'x': 0, 'y': a, 'z': 14, 'origin': [8, 16, 8]}) for a in (0, 120, 240)]; m.cyl(8, 8, 3.4, 8, 9, 'iron'); m.cyl(8, 8, 5, 16, 18, 'iron'); m.cyl(8, 8, 6.6, 18, 21, 'iron'); m.cyl(8, 8, 7.2, 20.4, 21.6, 'gold'); m.cyl(8, 8, 5.6, 20, 21.8, 'choc')
    for x, z, h, a in ((8, 8, 9.5, 0), (5.4, 7, 6, 20), (10.6, 9, 6.6, 50), (8, 11, 5, 70), (8.4, 5, 5.4, 33)): o = ('y', a, (x, 22, z)); m.b(x - 1.7, 21, z - 1.7, x + 1.7, 21 + h * .5, z + 1.7, 'fire', o, glow=15); m.b(x - 1.1, 21 + h * .4, z - 1.1, x + 1.1, 21 + h * .8, z + 1.1, 'ember', o, glow=15); m.b(x - .5, 21 + h * .7, z - .5, x + .5, 21 + h, z + .5, 'ember', o, glow=15)
    return m
prop('brazier', 'Tall Brazier', brazier(), (2, 0, 2, 14, 16, 14), light=15, sound='metal')
