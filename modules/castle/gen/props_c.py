# Stone, wood and strange things: statues, plaques, chess men, cages, hourglasses, the orrery, junk, plants. Runs inside props.py after props_b.py.
cos, sin, pi = math.cos, math.sin, math.pi
# ---------- a wing's sign over doors and at junctions: a carved round with a raised emblem
def plaque(k):
    m = M('x'); m.cyl(8, 8, 0, 0, 0, 'stonecut') if 0 else None
    for a in (0, 45): m.b(1.4, 1.4, 14.6, 14.6, 14.6, 16, 'stonecut', ('z', a, (8, 8, 15)))
    for a in range(0, 180, 45): m.b(.4, 5.3, 14, 1.8, 10.7, 15.6, 'bronze', ('z', a, (8, 8, 15))); m.b(14.2, 5.3, 14, 15.6, 10.7, 15.6, 'bronze', ('z', a, (8, 8, 15)))
    B = lambda x0, y0, x1, y1, c='gold', r=0, z=13.4: m.b(x0, y0, z, x1, y1, 15, c, ('z', r, (8, 8, 14)) if r else None)
    if k == 0: [B(7.7, 2.5, 8.3, 13, 'brass', -35), B(6, 6, 8, 12.4, 'feather', -35), B(8, 5, 9.8, 13, 'feather', -35), B(7, 12, 9, 14, 'feather', -35)]                      # feather: charms
    if k == 1: B(4.6, 6.4, 11.4, 12.4, 'hide_r'); B(5.6, 4.6, 10.4, 6.6, 'hide_r'); B(6.8, 3, 9.2, 4.8, 'hide_r'); B(7.4, 3.6, 8.6, 12.8, 'gold', 0, 13); B(4.4, 8.6, 11.6, 9.8, 'gold', 0, 13)     # shield: defence
    if k == 2: B(4.6, 4.6, 11.4, 11.4, 'oxid', 45); B(6.2, 6.2, 9.8, 9.8, 'gold', 0, 13); B(7.2, 7.2, 8.8, 8.8, 'ruby', 45, 12.6)                                                             # cube: transfiguration
    if k == 3: B(4.4, 3, 11.6, 7, 'gl_green'); B(5.6, 7, 10.4, 8.6, 'gl_green'); B(7, 8.4, 9, 12, 'china'); B(6.4, 11.8, 9.6, 13, 'staves')                                                  # flask: potions
    if k == 4: [B(7, 2.4, 9, 13.6, 'gold', a) for a in (0, 60, 120)]; B(6, 6, 10, 10, 'ember', 30, 13)                                                                                      # star: astronomy
    if k == 5: B(7.4, 2.4, 8.6, 10, 'brass'); B(8.4, 2.6, 10.8, 3.6, 'brass'); B(8.4, 4.6, 10.2, 5.6, 'brass'); B(5.4, 9.6, 10.6, 10.8, 'gold'); B(5.4, 12.4, 10.6, 13.6, 'gold'); B(5.4, 10, 6.6, 13.2, 'gold'); B(9.4, 10, 10.6, 13.2, 'gold')    # key: library
    if k == 6: B(6.6, 3, 9.4, 13, 'china'); B(3, 6.6, 13, 9.4, 'china'); B(7.4, 3.6, 8.6, 12.4, 'ruby', 0, 13); B(3.6, 7.4, 12.4, 8.6, 'ruby', 0, 13)                                          # cross: hospital
    return m
prop('wing_plaque', 'Carved Wing Sign', [plaque(i) for i in range(7)], (1, 1, 14, 15, 15, 16), solid=False, sound='stone')
# ---------- stone people
def bust(k):
    m = M('x'); c = ('marble', 'bronze', 'stonecut', 'marble')[k]; m.b(2, 0, 2, 14, 2, 14, 'stonedark'); m.b(3.4, 2, 3.4, 12.6, 12, 12.6, 'stonecut'); m.b(2.4, 12, 2.4, 13.6, 14, 13.6, 'stonedark'); m.b(5, 14, 5.4, 11, 15.4, 10.6, c)
    m.b(3.4, 15.4, 5.6, 12.6, 19, 10.6, c); m.b(6.4, 18.6, 6.4, 9.6, 21, 9.8, c); m.b(5, 20.6, 4.6, 11, 27.4, 11, c); m.b(7.3, 22.4, 3.6, 8.7, 24.6, 4.8, c); m.b(5.6, 24.8, 4.2, 10.4, 25.6, 4.8, c); [m.b(x, 23.8, 4.4, x + 1.2, 24.8, 4.9, 'stonedark') for x in (5.9, 8.9)]
    if k == 0: m.b(4.6, 16, 4.2, 11.4, 22, 6, c); m.b(5.4, 13.6, 4.4, 10.6, 17, 6, c); m.b(4.6, 26.6, 4.4, 11.4, 28, 11.4, c)            # long beard
    if k == 1: m.b(3.6, 26.8, 3.4, 12.4, 27.8, 12.4, c); m.b(5.2, 27.8, 5, 10.8, 30, 10.8, c); m.b(6.4, 30, 6.4, 9.8, 32, 10.2, c)      # pointed hat
    if k == 2: m.b(4.2, 21, 6, 5.2, 28, 11.6, c); m.b(10.8, 21, 6, 11.8, 28, 11.6, c); m.b(4.4, 19, 9.6, 11.6, 28.4, 12, c)               # long hair
    if k == 3: m.b(4.6, 26.4, 4.2, 11.4, 27.6, 11.4, 'gold'); [m.b(x, 27.4, 4.2, x + 1, 29, 5, 'gold') for x in (5, 7.5, 10)]; m.b(4.4, 20, 10, 11.6, 27, 12, c)     # a diadem
    return m
prop('stone_bust', 'Stone Bust', [bust(i) for i in range(4)], (2, 0, 2, 14, 16, 14), sound='stone')
def founder(k):                                                      # robed figure, three high on a plinth. 0-3 founders, 4 covered with a sheet, 5 the witch with one eye
    m = M('x'); c = ('stonecut', 'marble', 'marble', 'stonedark', 'cloth_white', 'andesite')[k]; m.b(0, -16, 0, 16, -13, 16, 'stonedark'); m.b(1.4, -13, 1.4, 14.6, -8, 14.6, 'stonecut'); m.b(.6, -8, .6, 15.4, -6.4, 15.4, 'stonedark')
    if k == 4: m.b(1.4, -6.4, 1.6, 14.6, 8, 14, c); m.b(2.6, 8, 3, 13.4, 21, 12.6, c); m.b(4.4, 21, 4.4, 11.6, 29, 11.4, c); [m.b(x, -6.4, .9, x + 1.6, 6 + x % 3, 1.8, 'drape_white') for x in (2, 5, 8.6, 11.4)]; m.b(3.4, 8, 12.4, 12.6, 22, 13.4, 'drape_white'); return m
    m.b(2, -6.4, 3, 14, -2, 14, c); m.b(3, -2, 3.8, 13, 8, 13, c); m.b(3.6, 8, 4.4, 12.4, 19, 12, c); m.b(3, 16.4, 4.6, 13, 19.6, 11.6, c); m.b(6.8, 19, 6.4, 9.2, 21, 9.6, c); m.b(5.2, 20.6, 4.8, 10.8, 27, 11, c); m.b(7.4, 22.6, 4, 8.6, 24.4, 5, c); [m.b(x, -6.2, 2.6, x + 1, 7, 4, c) for x in (3.4, 6, 9, 11.6)]
    if k == 5: m.b(3.4, 13, 10.6, 12.6, 22, 15.6, c); m.b(4, 27, 4, 12, 28, 12, c); m.b(6, 28, 6, 10, 31, 10, c); m.b(6, 23.6, 4.4, 7.4, 24.6, 5, 'ink'); m.b(10.6, 8, 2, 12.6, 18, 4.4, c, ('x', 30, (11, 17, 5))); m.b(12, -6, 0, 13, 14, 1, 'stonedark'); return m
    for q in (-1, 1): m.b(8 + q * 4.4, 9, 2.4, 8 + q * 6.8, 18.6, 9, c, ('x', -14, (8, 18, 7)))
    if k == 0: m.b(7.3, -5, 1, 8.7, 13, 2.2, 'steel'); m.b(4.6, 11.4, .8, 11.4, 12.6, 2.4, 'gold'); m.b(7.4, 12.6, 1, 8.6, 16, 2.2, 'gold'); m.b(4.6, 25.6, 4.4, 11.4, 28.4, 11.6, c); m.b(5, 18, 4, 11, 22.6, 6, c)
    if k == 1: m.b(4.8, 11, 0, 11.2, 12.4, 4.6, 'hide_b', ('x', -18, (8, 12, 3))); m.b(5.2, 12.2, .4, 10.8, 13, 4.2, 'page', ('x', -18, (8, 12, 3))); m.b(4.8, 26, 4.4, 11.2, 27.4, 11.4, 'bronze'); m.b(7, 27, 4.2, 9, 30, 5.4, 'bronze'); m.b(7.4, 27.4, 4, 8.6, 28.8, 4.4, 'sapphire'); m.b(4.6, 14, 9.6, 11.4, 27, 12.4, c)
    if k == 2: m.b(5.4, 11, .4, 10.6, 14.4, 4.4, 'gold'); m.b(3.8, 11.8, 1.6, 12.2, 13, 2.8, 'gold'); m.b(4.6, 19, 9, 11.4, 27.8, 12.2, c); m.b(4.4, 26, 5, 11.6, 28.4, 12, c)
    if k == 3: m.b(5, 14, 3.8, 11, 22, 5.6, c); m.b(6.6, 9, 4, 9.4, 14, 5.2, c); m.b(12.4, -6, 1.6, 13.6, 20, 2.8, 'silver'); m.b(11.6, 19.6, .8, 14.4, 22.4, 3.6, 'emerald'); m.b(4.6, 26, 5, 11.4, 28, 12, c)
    return m
prop('founder_statue', 'Stone Statue', [founder(i) for i in range(6)], (1, 0, 1, 15, 16, 15), sound='stone')
def gargoyle():                                                      # crouching on its haunches, wings half open, head low; the block is the middle one of three
    m = M('x'); c, d = 'stonecut', 'stonedark'; m.b(-1, -16, -1, 17, -12, 17, d); m.b(1, -12, 1, 15, -9, 15, c)
    for q in (-1, 1):
        S_ = lambda a, b_, c_, d_, e, f, mt=c, rot=None: m.b(8 + q * a, b_, c_, 8 + q * d_, e, f, mt, rot)
        S_(2.2, -9, 5, 7.4, 1, 14); S_(2.6, -9, .4, 6.4, -6.6, 8); [S_(2.6 + i * 1.4, -9, -1, 3.4 + i * 1.4, -7.4, 1, 'bone') for i in range(3)]                          # haunch, foot, claws
        S_(3.4, -8.6, 1, 5.8, 8, 3.8, c, ('x', 8, (8, 0, 3))); S_(3, -9, -.6, 6.2, -7, 3); S_(3.2, 6, 2.6, 7.4, 13, 9)                                                    # arm, hand, shoulder
        o = ('y', q * -28, (8 + q * 4, 10, 11)); S_(4, 8, 11, 6, 22, 12.4, d, o); S_(6, 14, 11.2, 9.4, 27, 12.2, c, o); S_(9.4, 12, 11.2, 12.6, 31, 12.2, c, o); S_(12.6, 8, 11.2, 15.4, 28, 12.2, c, o); [S_(a, b_, 10.8, a + .9, 30 - abs(a - 11), 12.6, d, o) for a, b_ in ((9, 11), (12.4, 7), (15, 6))]
        S_(1.6, 19, 2.6, 4, 24.4, 5, d, ('z', q * -16, (8 + q * 2, 19, 4))); S_(4, 15, 2, 6.4, 18.4, 4.4); S_(1.1, 15.8, -2.5, 2.7, 17.2, -1.6, 'ember')                    # horn, ear, eye
        S_(.8, 9.6, -5, 1.6, 11.6, -4, 'bone'); S_(1.8, 9.8, -4.6, 2.6, 11.2, -3.6, 'bone')
    m.b(3.6, -8.6, 5, 12.4, 6, 13, c); m.b(3, 4, 4, 13, 14, 12.6, c); m.b(5, -6, 3.6, 11, 4, 5.4, d); m.b(4.4, 11, -2, 11.6, 19.4, 6, c); m.b(5, 11, -5.4, 11, 14.6, -1, c); m.b(5.4, 8.6, -4.6, 10.6, 10.2, 1, c); m.b(4.4, 17, -2.8, 11.6, 18.6, -1.6, d); m.b(6.4, 14, -6, 9.6, 15.6, -3.4, d)
    [m.b(7.2, y, z, 8.8, y + 2.4, z + 2, d) for y, z in ((19, 2), (15, 11.6), (10, 12.4), (4, 12.8), (-2, 12.8))]; m.b(7, -9, 12.6, 9, -7, 17, d); m.b(9, -9, 15, 16, -7.2, 17, d); return m
prop('stone_gargoyle', 'Stone Gargoyle', gargoyle(), (0, 0, 0, 16, 16, 16), sound='stone')
def balustrade(k):
    m = M('x'); c = ('stonecut', 'dark', 'marble', 'spruce')[k]; m.b(0, 0, 5, 16, 2, 11, c); m.b(0, 13, 4.6, 16, 15, 11.4, c); m.b(0, 15, 5.4, 16, 16, 10.6, c)
    for x in (2, 6, 10, 14): m.b(x - .8, 2, 7.2, x + .8, 13, 8.8, c); m.b(x - 1.5, 4, 6.5, x + 1.5, 8, 9.5, c); m.b(x - 1.2, 2, 6.8, x + 1.2, 3, 9.2, c); m.b(x - 1.2, 11, 6.8, x + 1.2, 12, 9.2, c)
    return m
prop('balustrade', 'Balustrade', [balustrade(i) for i in range(4)], (0, 0, 5, 16, 24, 11), high=3, sound='stone')
def sundial(): m = M('x'); m.cyl(8, 8, 6, 0, 2, 'stonecut'); m.cyl(8, 8, 2.6, 2, 12, 'stonecut'); m.cyl(8, 8, 3.6, 5, 6.4, 'stonedark'); m.cyl(8, 8, 6.8, 12, 14, 'stonecut', 3); m.cyl(8, 8, 5.6, 14, 14.4, 'bronze', 3); m.b(7.7, 14.4, 3.4, 8.3, 15.4, 12, 'gold'); m.b(7.7, 14.4, 8, 8.3, 19, 12, 'gold', ('x', -20, (8, 14.4, 12))); [m.b(7.6, 14.3, 2.8, 8.4, 14.8, 4.2, 'ink', ('y', a, (8, 14, 8))) for a in range(0, 360, 45)]; return m
prop('sundial', 'Sundial', sundial(), (2, 0, 2, 14, 15, 14), sound='stone')
def beast(k):                                                        # fountain figures: eagle and griffin with spread wings
    m = M('x'); c = 'bronze' if k == 0 else 'stonecut'; h = 'gold'; m.b(4, 0, 4, 12, 3, 12, 'stonedark'); m.b(5, 3, 5, 11, 5, 11, 'stonecut')
    if k: m.b(5, 5, 4, 11, 14, 14, c); [m.b(x, 3, 2.6, x + 2.2, 11, 5, c) for x in (4.6, 9.2)]; m.b(7, 5, 14, 9, 7, 19, c); m.b(7, 7, 17.6, 9, 13, 19, c); m.b(6.4, 12.6, 17, 9.6, 15.6, 19.8, c)
    else: m.b(5.6, 7, 6, 10.4, 16, 11, c, ('x', -12, (8, 8, 8))); m.b(6, 4, 10, 10, 9, 14, c, ('x', 24, (8, 8, 10))); [m.b(x, 4.4, 6, x + 1.6, 8, 8, h) for x in (5.8, 8.6)]
    y = 14; m.b(5.8, y, 4, 10.2, y + 6, 9, c); m.b(5.2, y + 5, 2.4, 10.8, y + 10, 8, c); m.b(6.8, y + 6, -.6, 9.2, y + 8.2, 2.6, h); m.b(7.2, y + 4.8, -.8, 8.8, y + 6.4, .6, h); [m.b(x, y + 7.4, 2, x + .9, y + 8.4, 2.8, 'ruby') for x in (5.4, 9.7)]
    for q in (-1, 1):
        for i, (w, a) in enumerate(((13, 38), (12, 24), (10, 10), (8, -4))): m.b(8 + q * 2.4, 13 + i * .3, 9 + i * .5, 8 + q * (2.4 + w), 15.6 + i * .3, 10 + i * .5, c, ('z', q * a, (8 + q * 2.4, 13.6, 9)))
    return m
prop('winged_statue', 'Winged Statue', [beast(0), beast(1)], (3, 0, 3, 13, 16, 13), sound='stone')
# ---------- wizard chess: six kinds, light and dark, up to three blocks high; 12-14 are broken
def man(k, w):
    m = M('x'); c, d = ('marble', 'gold') if w else ('stonedark', 'silver'); m.cyl(8, 8, 7.4, 0, 3, c); m.cyl(8, 8, 6, 3, 5, d); m.cyl(8, 8, 5, 5, 8, c); H = (22, 26, 26, 28, 31, 31)[k]
    if k == 0: m.cyl(8, 8, 3.4, 8, 15, c); m.cyl(8, 8, 4.6, 15, 16.4, d); m.ball(8, 20, 8, 4, c)
    if k == 1: m.cyl(8, 8, 5, 8, 20, c); m.cyl(8, 8, 6.4, 20, 25, c); m.cyl(8, 8, 6.6, 20, 21, d); [m.b(8 + a * 5 - 1.6, 25, 8 + b * 5 - 1.6, 8 + a * 5 + 1.6, 28, 8 + b * 5 + 1.6, c) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if k == 2: m.b(4.6, 8, 4, 11.4, 18, 13, c); m.b(5, 16, 3, 11, 27, 11.6, c, ('x', 14, (8, 17, 8))); m.b(5.4, 20, -4, 10.6, 25, 5, c, ('x', -14, (8, 22, 4))); [m.b(x, 27, 7, x + 1.6, 30, 9, c) for x in (5.4, 9)]; m.b(7, 14, 11, 9, 29, 14, d); [m.b(x, 24, .6, x + .6, 25.4, 2, 'ember') for x in (4.9, 10.5)]
    if k == 3: m.b(4, 8, 5, 12, 20, 11, c); m.b(3.4, 18, 4.6, 12.6, 21, 11.4, d); m.b(5.6, 21, 5.4, 10.4, 26, 10.6, c); m.b(5, 26, 5, 11, 28, 11, d); m.b(6, 28, 6, 10, 30.6, 10, c); m.b(7, 30.4, 7, 9, 32, 9, d); m.b(12.4, 2, 4, 13.6, 28, 5.2, d)
    if k == 4: m.b(3.6, 8, 4.6, 12.4, 14, 11.6, c); m.b(4.6, 14, 5.2, 11.4, 21, 10.8, c); m.b(3.6, 19, 5, 12.4, 21.4, 11, d); m.b(5.6, 21, 5.4, 10.4, 27, 10.6, c); m.b(5, 26.6, 4.8, 11, 28, 11.2, d); [m.b(x, 28, z, x + 1.2, 30.6, z + 1.2, d) for x in (5, 9.8) for z in (4.8, 10)]; m.b(7.2, 28, 4.8, 8.8, 31.4, 6, d)
    if k == 5: m.b(3, 8, 4.4, 13, 21, 11.6, c); m.b(2, 18, 4, 14, 21.4, 12, d); m.b(5, 21, 5, 11, 27, 11, c); m.b(4.4, 26.6, 4.4, 11.6, 28.4, 11.6, d); m.b(7.3, 28, 7.3, 8.7, 32, 8.7, d); m.b(6, 29.6, 7.3, 10, 30.8, 8.7, d); m.b(7.2, 3, 1.6, 8.8, 18, 3, 'steel'); m.b(4.6, 16, 1.4, 11.4, 17.6, 3.2, d)
    return m
def broken(k):
    m = M('x'); c = 'marble' if k % 2 else 'stonedark'; r = random.Random(k + 8); m.cyl(8, 8, 7, 0, 3, c); m.b(4, 3, 4, 11, 7 + k * 2, 11, c); m.b(5, 7, 5, 9, 10 + k * 2, 10, c)
    for i in range(9): x, z, s_ = r.uniform(-8, 22), r.uniform(-8, 22), r.uniform(1, 3); m.b(x, 0, z, x + s_ * 1.4, s_, z + s_, c, ('y', r.uniform(-40, 40), (x, 0, z)))
    m.b(12, 0, -4, 19, 5, 2, c, ('z', 24, (15, 2, 0))); return m
prop('chess_piece', 'Stone Chess Piece', [man(k, w) for w in (1, 0) for k in range(6)] + [broken(i) for i in range(3)], (1, 0, 1, 15, 16, 15), sound='stone')
# ---------- cages, perch, cushions
def cage(k):
    m = M('x'); m.cyl(8, 8, 6, 0, 1.4, 'brass', 3); m.cyl(8, 8, 6, 12, 12.8, 'brass', 3); m.cyl(8, 8, 2.4, 15, 16, 'brass'); m.b(7.4, 15, 7.4, 8.6, 18, 8.6, 'brass')
    for a in range(0, 360, 30): m.b(7.75, 1.4, 2.4, 8.25, 12.4, 2.9, 'brass', ('y', a, (8, 8, 8)))
    for a in range(0, 180, 45): m.b(7.7, 12.6, 2.6, 8.3, 13.2, 8, 'brass', {'x': -28, 'y': a, 'z': 0, 'origin': [8, 13, 8]}) if 0 else None; m.b(3.6, 14, 7.7, 12.4, 14.6, 8.3, 'brass', ('y', a, (8, 14, 8))); m.b(2.6, 12.8, 7.7, 13.4, 14, 8.3, 'brass', ('y', a, (8, 14, 8)))
    if k == 1: m.b(5, 1.4, 5, 11, 6, 11, 'cloth_violet'); m.b(6, 6, 5, 10, 9.6, 9, 'cloth_violet'); [m.b(x, 9, 6, x + 1.6, 11.6, 7, 'cloth_violet') for x in (5.6, 8.8)]; m.b(6.6, 2, 11, 9.4, 4, 12.6, 'china')       # half teapot, half rabbit
    if k == 2: m.b(4.6, 1.4, 6, 11.4, 5.4, 10, 'shell'); m.b(4, 3, 7, 5, 6.6, 9, 'greens'); m.ball(8, 6.6, 8, 1.8, 'eye'); m.b(7.4, 6, 5.9, 8.6, 7.2, 6.3, 'ink')
    if k == 3: m.b(3.4, 6, 7.6, 12.6, 6.8, 8.4, 'spruce'); m.b(6.4, 6.8, 6.4, 9.6, 11.4, 10, 'feather'); m.b(6.8, 10.6, 5.8, 9.2, 12.6, 8.8, 'feather'); m.b(7.6, 10.8, 5, 8.4, 11.6, 6, 'orange'); m.b(7, 5, 9.4, 9, 7, 11.4, 'feather')
    return m
prop('birdcage', 'Brass Cage', [cage(i) for i in range(4)], (2, 0, 2, 14, 16, 14), sound='metal')
def perch(): m = M('x'); m.cyl(8, 8, 5.6, 0, 1.6, 'gold'); m.cyl(8, 8, 3.4, 1.6, 3, 'brass'); m.b(7.2, 3, 7.2, 8.8, 14, 8.8, 'gold'); m.ball(8, 8, 8, 1.8, 'gold'); m.b(0, 13, 7, 16, 15, 9, 'gold'); m.ball(0, 14, 8, 1.8, 'gold'); m.ball(16, 14, 8, 1.8, 'gold'); m.cyl(14.4, 8, 2, 15, 16.6, 'silver'); m.cyl(8, 8, 4.8, 1.6, 2.1, 'stonedark'); return m
prop('golden_perch', 'Golden Perch', perch(), (0, 0, 5, 16, 15, 11), sound='metal')
CUSH = ('r', 'y', 'b', 'g', 'violet', 'saffron', 'pink', 'night')
def cushion(c): m = M('x'); m.b(2, 0, 2, 14, 3.6, 14, 'cloth_' + c); m.b(3, .3, 1.2, 13, 3.2, 14.8, 'cloth_' + c); m.b(1.2, .3, 3, 14.8, 3.2, 13, 'cloth_' + c); m.b(4, 3.4, 4, 12, 4.4, 12, 'cloth_' + c); m.b(7.4, 4.2, 7.4, 8.6, 4.8, 8.6, 'gold'); [(m.b(x, .8, z, x + 1.6, 2.6, z + 1.6, 'gold')) for x in (.6, 13.8) for z in (.6, 13.8)]; return m
prop('cushion', 'Cushion', [cushion(c) for c in CUSH], (1, 0, 1, 15, 4, 15), high=0, solid=False, sound='wool')
# ---------- house hourglass: three wide and five high. The lower block carries the bottom bulb, the upper one (three above) the top bulb. variant = house * 7 + level
def glass_low(g, n):
    m = M('x'); m.b(-12, -16, -6, 28, -12, 16, 'walnut'); m.b(-10, -12, -4, 26, -10, 16, 'brass'); [(m.cyl(x, 6, 1.8, -10, 32, 'brass'), m.ball(x, 10, 6, 2.6, 'brass')) for x in (-7, 23)]
    for y0, y1, r in ((-10, -4, 11), (-4, 10, 12.6), (10, 18, 11), (18, 24, 8), (24, 29, 5), (29, 32, 2.6)): m.cyl(8, 6, r, y0, y1, 'glass')
    if n:
        top = -9.6 + n * 4.4; y = -9.6
        for i in range(12):
            y1 = min(top, y + 3); r = (10 if y < -4 else 11.4 if y < 10 else 9.8 if y < 18 else 6.6); 
            if y >= top: break
            r *= 1 if top - y > 4 else .7; m.cyl(8, 6, r, y, y1, g); y = y1
        q = random.Random(n); [m.b(8 + cos(a) * (6 + q.random() * 3) - 1, top - 3, 6 + sin(a) * (6 + q.random() * 3) - 1, 8 + cos(a) * 7 + 1, top - .6, 6 + sin(a) * 7 + 1, g, ('y', q.randrange(-40, 40), (8 + cos(a) * 7, top, 6 + sin(a) * 7))) for a in (.4, 1.5, 2.8, 3.9, 5.2)]
        [m.b(7.4, y_, 5.4, 8.6, y_ + 1.2, 6.6, g, ('y', 45, (8, y_, 6))) for y_ in range(int(top) + 2, 31, 5)]
    return m
def glass_high(g, n):
    m = M('x'); [(m.cyl(x, 6, 1.8, -16, 12, 'brass'), m.ball(x, -2, 6, 2.6, 'brass')) for x in (-7, 23)]; m.b(-10, 12, -4, 26, 14, 16, 'brass'); m.b(-12, 14, -6, 28, 17, 16, 'walnut'); m.b(0, 17, 0, 16, 20, 16, 'walnut'); m.ball(8, 22, 8, 3, 'brass')
    for y0, y1, r in ((-16, -14, 2.6), (-14, -10, 5), (-10, -5, 8), (-5, 2, 11), (2, 12, 12)): m.cyl(8, 6, r, y0, y1, 'glass')
    left = 6 - n
    if left: top = -13 + left * 3.6; [m.cyl(8, 6, r, y0, min(y1, top), g) for y0, y1, r in ((-14, -10, 4), (-10, -5, 7), (-5, 2, 10), (2, 12, 11)) if top > y0 + .3]
    return m
prop('house_hourglass', 'House Hourglass', [glass_low(g, n) for g in ('ruby', 'topaz', 'sapphire', 'emerald') for n in range(7)], (0, 0, 0, 16, 16, 16), sound='glass'); prop('house_hourglass_top', 'House Hourglass (Top)', [glass_high(g, n) for g in ('ruby', 'topaz', 'sapphire', 'emerald') for n in range(7)], (0, 0, 0, 16, 16, 16), sound='glass')
# ---------- the orrery: 0 foot with sun, 1-3 arms with planets; turned by Movers.java (each part turns about the block's middle)
def orrery(k):
    m = M('x')
    if k == 0: m.cyl(8, 8, 6, -16, -13, 'mahogany'); m.cyl(8, 8, 4, -13, -11, 'brass'); m.b(7, -11, 7, 9, 4, 9, 'brass'); m.ball(8, -4, 8, 2, 'brass'); m.ball(8, 8, 8, 4, 'ember', glow=15); [m.b(7.6, 3, 7.6, 8.4, 14.6, 8.4, 'gold', ('z', a, (8, 8, 8))) for a in (45, 90, 135)]; return m
    R_, y, c, s_ = ((9, 3, 'gl_red', 1.6), (15, 1, 'globe', 2.2), (22, -1, 'cloth_y', 2.8))[k - 1]
    m.b(8, y, 7.6, 8 + R_, y + .8, 8.4, 'brass'); m.b(8 - R_ * .5, y, 7.6, 8, y + .8, 8.4, 'brass'); m.ball(8 - R_ * .5, y + .4, 8, 1.2, 'gold'); m.cyl(8, 8, 1.6, y - .2, y + 1.2, 'gold'); m.b(7.6 + R_, y, 7.6, 8.4 + R_, 8, 8.4, 'brass'); m.ball(8 + R_, 8, 8, s_, c if k != 1 else 'orange')
    for a in range(0, 360, 30): m.b(8 - R_ * .27, y - .7, 8 - R_ - .3, 8 + R_ * .27, y - .1, 8 - R_ + .4, 'brass', ('y', a, (8, y, 8)))
    if k == 2: m.ball(8 + R_ + 3.4, 9.4, 8, .8, 'china')
    if k == 3: [m.b(8 + R_ - 4.4, 7.6, 8 - 4.4, 8 + R_ + 4.4, 8.3, 8 - 3.6, 'gold', {'x': 0, 'y': a, 'z': 0, 'origin': [30, 8, 8]}) for a in (0, 90, 180, 270)] if 0 else [m.b(27, 7.7, 5, 33, 8.2, 5.7, 'gold'), m.b(27, 7.7, 10.3, 33, 8.2, 11, 'gold')]
    return m
prop('orrery', 'Orrery', [orrery(i) for i in range(4)], (2, 0, 2, 14, 14, 14), light=10, sound='metal')
# ---------- mirrors, chests of secrets
def mirror(k):                                                       # three high, two wide, on lion's feet; the block is the lower one
    m = M('x'); f, g = (('gold', 'silver'), ('dark', 'silver'))[k]; m.b(-3, 3, 8, 19, 30, 9, g, uv={'north': [0, 0, 16, 16]}); [m.b(-1 + i * 5, 6 + i * 3, 7.8, i * 5, 14 + i * 3, 8.1, 'china', ('z', -38, (i * 5, 10 + i * 3, 8))) for i in range(4)]
    for x in (-5, 18): m.b(x, 2, 6.6, x + 3, 30, 10, f); m.b(x - .8, 0, 4, x + 3.8, 3, 13, f); [m.b(x + q, 0, 2.6, x + q + .9, 1.6, 4.4, f) for q in (-.6, 1, 2.6)]; m.ball(x + 1.5, 16, 7.6, 2.4, f)
    m.b(-5, 1.6, 6.6, 21, 4, 10, f); m.b(-5, 28, 6.6, 21, 31, 10, f); m.b(3, 30, 7, 13, 32, 10, f); m.ball(8, 30, 6.4, 2, 'ruby' if k == 0 else f); return m
prop('tall_mirror', 'Tall Mirror', [mirror(0), mirror(1)], (0, 0, 5, 16, 16, 11), sound='glass')
def seven():
    m = M('x'); m.b(-6, 0, 1, 22, 9, 15, 'hide_r'); m.b(-6.4, 9, .6, 22.4, 14, 15.4, 'hide_r'); m.b(-6, 14, 2, 22, 15.4, 14, 'hide_r'); [m.b(x, -.1, .3, x + 1.6, 15.7, 15.7, 'iron') for x in (-6.6, 1, 13.4, 21)]
    for i in range(7): x = -4.6 + i * 3.9; m.b(x, 6.6, -.4, x + 2.4, 10.4, 1, 'brass'); m.b(x + .9, 7.4, -.7, x + 1.5, 9, -.3, 'ink')
    return m
prop('seven_lock_trunk', 'Trunk with Seven Locks', seven(), (0, 0, 1, 16, 15, 15))
def detector(k):
    m = M('x')
    if k == 0: m.cyl(8, 8, 4, D, D + 1, 'bronze'); m.b(7.5, D + 1, 7.5, 8.5, D + 5, 8.5, 'bronze'); m.b(4, D + 5, 6, 12, D + 6, 10, 'gl_red', ('z', 14, (8, D + 5, 8))); m.b(7.6, D + 6, 7.6, 8.4, D + 13, 8.4, 'silver', ('z', -20, (8, D + 6, 8))); m.ball(10.6, D + 12.4, 8, 1.2, 'ember', glow=8)
    if k == 1: m.cyl(8, 8, 3, D, D + 1, 'dark'); m.ball(8, D + 5.4, 8, 4, 'glass'); m.b(7.4, D + 3, 7.4, 8.6, D + 8, 8.6, 'cloth_grey', ('z', 30, (8, D + 5, 8))); m.b(6, D + 4, 7, 9, D + 5, 9, 'cloth_grey')
    if k == 2: m.b(2, D, 6.4, 14, D + 1, 9.6, 'dark'); m.b(3, D + 1, 7.4, 13, D + 13, 8.2, 'slateboard'); [m.b(*q, 'gold') for q in ((2.4, D + 1, 7, 3.6, D + 14, 8.6), (12.4, D + 1, 7, 13.6, D + 14, 8.6), (2.4, D + 13, 7, 13.6, D + 14.2, 8.6))]; [m.b(x, D + 2, 7.2, x + 1.6, D + h, 7.6, 'cloth_grey') for x, h in ((4, 8), (7, 9.6), (10, 7))]
    return m
prop('dark_detector', 'Dark Detector', [detector(i) for i in range(3)], (2, 0, 5, 14, 13, 11), high=0, solid=False, sound='metal')
# ---------- bones and dragons. The skeleton hangs from chains: 0 skull, 1 neck, 2 ribs, 3 hip, 4 tail, 5 tail end, 6 wing bones
def dragon(k):
    m = M('x'); b = 'bone'; 
    if k == 0: m.b(4, 6, -2, 12, 12, 10, b); m.b(5.4, 6.4, -14, 10.6, 9.6, -2, b); m.b(5, 3, -11, 11, 4.6, 8, b, ('x', 8, (8, 4, 8))); [(m.b(x, 4.6, z, x + .8, 6.6, z + .9, 'china'), m.b(x, 4.2, z + 1.2, x + .8, 5.4, z + 2, 'china')) for x in (5.2, 10) for z in (-13, -10, -7, -4)]; [m.b(x, 8, -1, x + 2, 10.6, 2.4, 'ink') for x in (3.8, 10.2)]; [m.b(x, 11, 6, x + 1.6, 13, 18, b, ('x', 24, (8, 11, 6))) for x in (4.4, 10)]; m.b(7, 7, 10, 9, 9, 16, b)
    else:
        for z in (0, 5.4, 10.8): m.b(7, 7, z, 9, 9, z + 4, b); m.b(7.4, 9, z + 1, 8.6, 11.6 if k < 5 else 10, z + 3, b); m.b(5.6, 7.4, z + 1.2, 10.4, 8.4, z + 2.6, b)
    if k == 2:
        for z in (1, 6.4, 11.8):
            for q in (-1, 1): m.b(8, 7.4, z, 8 + q * 9, 8.6, z + 1.2, b, ('z', q * -18, (8, 8, z))); m.b(8 + q * 8.4, -3, z, 8 + q * 9.6, 5.6, z + 1.2, b); m.b(8 + q * 3, -4, z, 8 + q * 9, -2.8, z + 1.2, b, ('z', q * 14, (8 + q * 9, -3, z)))
    if k == 3: [(m.b(8, 6, 4, 8 + q * 6, 9, 10, b), m.b(8 + q * 5, -4, 5, 8 + q * 6.6, 7, 7, b, ('x', 24, (8, 7, 6))), m.b(8 + q * 5, -12, 0, 8 + q * 6.4, -2, 1.6, b, ('x', -20, (8, -2, 1)))) for q in (-1, 1)]
    if k == 6:
        for q in (-1, 1): m.b(8, 8, 7, 8 + q * 14, 9.4, 8.4, b, ('z', q * 24, (8, 8, 8))); [m.b(8 + q * 13, 13.4, 7, 8 + q * 14, 14.2, 7 + L_, b, ('y', q * a, (8 + q * 13, 14, 7.6))) for a, L_ in ((10, 20), (38, 18), (64, 14))]
    return m
prop('dragon_bones', 'Dragon Skeleton', [dragon(i) for i in range(7)], (4, 4, 0, 12, 12, 16), high=0, solid=False, sound='stone')
def bones(k):
    m = M('x'); r = random.Random(k + 30)
    for i in range(9 if k < 2 else 5): x, z, L_ = r.uniform(3, 12), r.uniform(3, 12), r.uniform(4, 8); y = r.uniform(0, 2.4); o = ('y', r.uniform(-90, 90), (x, y, z)); m.b(x - L_ / 2, y, z - .5, x + L_ / 2, y + 1, z + .5, 'bone', o); [m.b(x + q * L_ / 2 - .8, y - .1, z - .9, x + q * L_ / 2 + .8, y + 1.2, z + .9, 'bone', o) for q in (-1, 1)]
    if k: x, z = 9, 8; m.b(x - 2.4, 1, z - 2.4, x + 2.4, 5.6, z + 3, 'bone', ('y', 20, (x, 1, z))); [m.b(x + q, 3, z - 2.7, x + q + 1.3, 4.6, z - 2, 'ink', ('y', 20, (x, 1, z))) for q in (-1.8, .5)]
    return m
prop('bone_pile', 'Heap of Bones', [bones(i) for i in range(3)], (2, 0, 2, 14, 4, 14), high=0, solid=False, sound='stone')
def serpent():                                                       # a stone snake's head, jaws open, two and a half blocks long; the neck joins at the back
    m = M('x'); c = 'stonecut'; m.b(-2, 6, 6, 18, 22, 16, c); m.b(-4, 10, -4, 20, 21, 8, c); m.b(-1, 12, -16, 17, 19, -4, c); m.b(0, 19, -12, 16, 22, 6, 'stonedark'); m.b(-1, 0, -13, 17, 4, 8, c, ('x', 14, (8, 4, 8))); m.b(1, 3.6, -11, 15, 5, 6, 'hide_g', ('x', 14, (8, 4, 8)))
    for q in (-1, 1): m.b(8 + q * 5, 3, -14, 8 + q * 7, 12.4, -12, 'bone'); m.b(8 + q * 9.4, 15, -4.6, 8 + q * 12.4, 18.4, -1, 'emerald', glow=8); m.b(8 + q * 9, 18.4, -6, 8 + q * 13, 21, 2, 'stonedark')
    m.b(7, 5, -16, 9, 6, 2, 'cloth_r', ('x', 8, (8, 5, 2))); [m.b(x, 21, z, x + 4, 24, z + 4, 'stonedark') for x in (2, 10) for z in (2, 9)]; return m
prop('serpent_head', 'Stone Serpent Head', serpent(), (0, 0, 0, 16, 16, 16), light=5, sound='stone')
def skin(k): m = M('x'); [m.b(1 + abs(i - 2) * .4, 0, i * 3.2, 15 - abs(i - 2) * .4, 5 + (i % 2) - (2 if k and i > 2 else 0), i * 3.2 + 3, 'shell' if i % 2 else 'paper', ('y', (6, -4, 8, -7, 3)[i], (8, 0, i * 3.2))) for i in range(5)]; return m
prop('shed_skin', 'Shed Snake Skin', [skin(0), skin(1)], (1, 0, 0, 15, 5, 16), high=0, solid=False, sound='wool')
# ---------- barrels, pans, plants, herbs
def butt(k):                                                         # a barrel lying on its side; k: 0 one block, 1 bigger, 2 biggest
    m = M('x'); r = (7.6, 10.6, 14.6)[k]; cy = r - 0 + (0 if k == 0 else 0); z0 = (3, -2, -6)[k]; H_ = [(-1, .383, .924), (0, .707, .707), (1, .924, .383)]
    def rnd(rr, a, b, mt):
        for ang_ in (0, 45, 90, 135): q = rr * .414; m.b(8 - q, cy - rr, a, 8 + q, cy + rr, b, mt, ('z', ang_, (8, cy, 8)))
        g = rr * .8; m.b(8 - g, cy - g, a + .02, 8 + g, cy + g, b - .02, mt)
    rnd(r * .93, z0 + 1, 16, 'staves'); rnd(r, z0 + 5, 14, 'staves'); [rnd(r * f + .3, z, z + 1.3, 'iron') for z, f in ((z0 + 1.6, .93), (z0 + 6, 1), (13.4, 1))]; rnd(r * .8, z0 + .6, z0 + 2, 'spruce'); m.b(8 - r * .72, cy - .9, z0, 8 + r * .72, cy + .9, z0 + .8, 'oak'); m.b(7.2, cy - r * .62, z0 - 2.4, 8.8, cy - r * .62 + 1.4, z0 + 1, 'brass'); m.b(7.4, cy - r * .62 + 1.2, z0 - 1.8, 8.6, cy - r * .62 + 3, z0 - .8, 'brass')
    m.b(8 - r * .8, -.01, z0 + 3, 8 - r * .4, 2.4, 14, 'dark'); m.b(8 + r * .4, -.01, z0 + 3, 8 + r * .8, 2.4, 14, 'dark'); return m
prop('great_barrel', 'Great Barrel', [butt(i) for i in range(3)], (0, 0, 0, 16, 16, 16))
def pans(k):
    m = M('x'); m.b(-8, 13, 11, 24, 14, 12, 'iron'); [m.b(x, 13, 11, x + 1, 14.4, 16, 'iron') for x in (-7, 22)]
    for i, (x, r, c) in enumerate(((-4, 4, 'copper'), (4.4, 3, 'copper'), (12, 4.6, 'copper'), (20, 3.2, 'iron')) if k == 0 else ((-3, 3, 'bronze'), (4, 4.4, 'copper'), (13, 3, 'copper'), (20, 2.4, 'brass'))): m.b(x - .5, 5, 11.4, x + .5, 13.8, 12, c if i % 2 else 'iron'); [m.b(x - r, 5 - r - r * f, 10.4, x + r, 5 - r + r * f, 13 - i % 2, c, ('z', a, (x, 5 - r, 12))) for a, f in ((0, .414), (45, .414), (90, .414), (135, .414))]
    return m
prop('pan_rack', 'Copper Pans', [pans(0), pans(1)], (0, 4, 10, 16, 15, 16), high=0, solid=False, sound='metal')
def herbs(k):
    m = M('x'); m.b(-6, 14.4, 7.4, 22, 15.4, 8.6, 'spruce'); r = random.Random(k)
    for x in range(-4, 22, 5): c = r.choice(('greens', 'moss', 'cloth_violet', 'jam', 'custard', 'rope')); h = r.uniform(5, 9); m.b(x - .5, 11, 7.6, x + .5, 15, 8.4, 'rope'); m.b(x - 1.6, 14 - h, 6.4, x + 1.6, 12, 9.6, c); m.b(x - 2.4, 13 - h - 1, 5.8, x + 2.4, 14.6 - h, 10.2, c, ('y', 40, (x, 8, 8)))
    return m
prop('hanging_herbs', 'Hanging Herbs', [herbs(i) for i in range(3)], (0, 6, 5, 16, 16, 11), high=0, solid=False, sound='wool')
def plant(k):
    m = M('x'); m.cyl(8, 8, 3.6, 0, 5, 'crust'); m.cyl(8, 8, 4.4, 5, 7, 'crust'); m.cyl(8, 8, 3.6, 6.4, 7.2, 'choc'); r = random.Random(k)
    if k == 0:                                                       # shrieking root in its pot, face and all
        m.b(5.4, 7, 5.6, 10.6, 13, 10.6, 'potato'); [m.b(x, 10.4, 5.2, x + 1.2, 11.6, 5.8, 'ink') for x in (6.2, 8.6)]; m.b(6.6, 8, 5.2, 9.4, 9.8, 5.8, 'ink'); [m.b(8 - .8 + a, 12.6, 8 - 2, 8.8 + a, 19, 8 + 2, 'greens', {'x': b, 'y': 0, 'z': -a * 12, 'origin': [8, 13, 8]}) for a, b in ((-1.6, 10), (1.6, -8), (0, 24), (.4, -26))]
    elif k == 1:                                                     # red spiky vine that feels about with its arms
        for i in range(7):
            a = i * 52; m.b(7.3, 7, 7.3, 8.7, 16, 8.7, 'jam', {'x': 34, 'y': a, 'z': 0, 'origin': [8, 7, 8]}); m.b(7.5, 13, 9, 8.5, 21, 10, 'jam', {'x': 62 if i % 2 else 12, 'y': a, 'z': 0, 'origin': [8, 13, 8]}); m.b(6.9, 12, 7.9, 9.1, 13.4, 9.6, 'greens', {'x': 34, 'y': a, 'z': 0, 'origin': [8, 7, 8]})
        m.ball(8, 12, 8, 3, 'crimson')
    elif k == 2: [m.b(7.6, 7, 7.6, 8.4, 14 + i % 3 * 2, 8.4, 'greens', {'x': 16 + i % 2 * 14, 'y': i * 60, 'z': 0, 'origin': [8, 7, 8]}) for i in range(6)]; [m.b(4.8, 14, 9 + i % 2 * 3, 11.2, 14.7, 15 + i % 2 * 2, 'greens', {'x': 20, 'y': i * 60, 'z': 0, 'origin': [8, 13, 8]}) for i in range(6)]
    elif k == 3: m.b(7, 7, 7, 9, 12, 9, 'greens'); [m.ball(8 + 3.4 * cos(a), 13 + (i % 2) * 2.4, 8 + 3.4 * sin(a), 2.2, 'gl_green' if i % 2 else 'lime') for i, a in enumerate((0, 1.2, 2.5, 3.8, 5))]                    # pods
    elif k == 4: [m.b(7.7, 7, 7.7, 8.3, 14 + i % 3, 8.3, 'greens', {'x': 14, 'y': i * 72, 'z': 0, 'origin': [8, 7, 8]}) for i in range(5)]; [m.ball(8 + 2.6 * sin(i * 1.257), 15 + i % 3, 8 + 2.6 * cos(i * 1.257), 1.6, ('cloth_violet', 'cloth_pink', 'cloth_white')[i % 3]) for i in range(5)]
    return m
prop('magic_plant', 'Potted Magical Plant', [plant(i) for i in range(5)], (4, 0, 4, 12, 14, 12), sound='wool')
def pshelf(): m = M('x'); m.b(-6, 6, 8, 22, 7, 16, 'spruce'); [m.b(x, 2, 9, x + 1, 6, 16, 'spruce', ('x', -20, (x, 6, 15))) for x in (-4, 19)]; [(m.cyl(x, 12, 2.2, 7, 10.4, 'crust'), m.cyl(x, 12, 1.8, 10, 10.6, 'choc'), [m.b(x - .4, 10, 11.6, x + .4, 15 + i % 2, 12.4, 'greens', {'x': 22, 'y': i * 72, 'z': 0, 'origin': [x, 10, 12]}) for i in range(5)], m.ball(x, 14.6, 12, 1.5, c)) for x, c in ((-2, 'cloth_y'), (5, 'greens'), (12, 'cloth_white'), (18.6, 'jam'))]; [m.b(x, y, 8.4, x + 1.2, 7, 9.6, 'greens') for x, y in ((0, -4), (7, 0), (14, -7), (20, -2))]; return m
prop('plant_shelf', 'Plant Shelf', pshelf(), (0, 2, 8, 16, 12, 16), high=0, solid=False)
# ---------- rooms' own things
def owl_stand():                                                     # the speaker's stand: a golden owl with open wings carries the book
    m = M('x'); m.cyl(8, 8, 6, 0, 1.6, 'gold'); m.cyl(8, 8, 4, 1.6, 3, 'gold'); m.cyl(8, 8, 1.8, 3, 11, 'gold'); m.ball(8, 7, 8, 2.6, 'gold'); m.b(5.4, 11, 9.4, 10.6, 19, 13, 'gold'); m.b(5.2, 18.6, 9, 10.8, 23, 13.4, 'gold'); [(m.b(x, 20.4, 13, x + 1.8, 22.2, 14, 'ember'), m.b(x + .5, 20.8, 13.8, x + 1.3, 21.6, 14.3, 'ink')) for x in (5.7, 8.5)]; m.b(7.5, 19.2, 13, 8.5, 20.4, 14.6, 'brass'); [m.b(x, 22.6, 10, x + 1.4, 24.6, 11.6, 'gold') for x in (5.2, 9.4)]
    for q in (-1, 1): [m.b(8 + q * 2, 12 + i * 2, 10.4, 8 + q * (12 - i * .8), 14.4 + i * 2, 11.6, 'gold' if i % 2 else 'brass', ('z', q * (14 + i * 6), (8 + q * 2, 13 + i * 2, 11))) for i in range(4)]
    m.b(-1, 20, 1, 17, 21.2, 10, 'mahogany', ('x', -24, (8, 20, 8))); m.b(1, 21.2, 1.6, 15, 22.2, 9, 'page', ('x', -24, (8, 20, 8))); return m
prop('owl_lectern', "Speaker's Owl Stand", owl_stand(), (2, 0, 2, 14, 16, 14), sound='metal')
def harp(): m = M('x'); m.b(0, 0, 4, 16, 2, 12, 'gold'); m.b(1, 2, 6.6, 3.4, 27, 9.4, 'gold'); m.b(2, 25, 6.6, 15, 27.6, 9.4, 'gold', ('z', -12, (2, 26, 8))); m.b(12.4, 1, 6.4, 15.4, 25, 9.6, 'mahogany', ('z', 6, (14, 2, 8))); m.ball(2.2, 28, 8, 2, 'gold'); [m.b(4.2 + i * 1.3, 2, 7.85, 4.45 + i * 1.3, 25.6 - i * .3, 8.15, 'china') for i in range(7)]; return m
prop('harp', 'Harp', harp(), (0, 0, 4, 16, 16, 12))
def kitten(k):
    m = M('x'); [m.b(2.4, 2.4, 14.6, 13.6, 13.6, 16, 'china', ('z', a, (8, 8, 15))) for a in (0, 45)]; [m.b(1.6, 5.4, 14.4, 14.4, 10.6, 15.4, 'cloth_pink', ('z', a, (8, 8, 15))) for a in (0, 45, 90, 135)]; [m.b(3.4, 3.4, 14, 12.6, 12.6, 15, 'china', ('z', a, (8, 8, 15))) for a in (0, 45)]; c = ('crust', 'cloth_grey', 'cream', 'ink')[k]
    m.b(5, 4.6, 12.6, 11, 9.4, 14.6, c); m.b(5.4, 8.4, 12.2, 10.6, 11.4, 14.4, c) if 0 else None; m.b(5, 9.4, 13, 6.8, 11.2, 14.4, c, ('z', 10, (6, 9, 14))); m.b(9.2, 9.4, 13, 11, 11.2, 14.4, c, ('z', -10, (10, 9, 14))); [m.b(x, 7.2, 12.3, x + 1.2, 8.4, 12.8, 'emerald') for x in (6, 8.8)]; m.b(7.5, 6.2, 12.2, 8.5, 6.8, 12.8, 'cloth_pink'); m.b(6.4, 3.4, 12.4, 9.6, 4.8, 14, 'cloth_r'); return m
prop('kitten_plate', 'Kitten Plate', [kitten(i) for i in range(4)], (2, 2, 13, 14, 14, 16), high=0, solid=False, sound='glass')
def dummy(): m = M('x'); m.b(2, 0, 7, 14, 1.4, 9, 'spruce'); m.b(7, 0, 2, 9, 1.4, 14, 'spruce'); m.b(7, 1, 7, 9, 12, 9, 'spruce'); m.b(4, 10, 5, 12, 22, 11, 'rope'); m.b(-1, 18, 7, 17, 20, 9, 'spruce'); m.b(5, 22.6, 5, 11, 28.6, 11, 'rope'); [m.b(5.4, y, 4.8, 10.6, y + 1, 11.2, 'staves') for y in (13, 21.8)]; [m.b(7 - r, 14.6 - r, 4.4 + i * -.15, 9 + r, 16.6 + r, 5, c) for i, (r, c) in enumerate(((2, 'cloth_white'), (1, 'cloth_r'), (0, 'cloth_white')))]; m.b(4, 28, 4, 12, 29, 12, 'fleece'); m.b(6, 29, 6, 10, 32, 10, 'fleece'); return m
prop('training_dummy', 'Training Dummy', dummy(), (3, 0, 3, 13, 16, 13))
def tap(k):
    m = M('x'); c = 'gold' if k == 0 else 'bronze'; m.b(5, 0, 11, 11, 2, 16, c); m.b(6.8, 2, 12, 9.2, 9, 14.4, c); m.b(6.8, 8, 4, 9.2, 10.4, 14.4, c); m.b(6.8, 5, 3.6, 9.2, 9, 6, c); m.b(3, 5, 12.4, 13, 6.4, 14, c); [m.ball(x, 5.7, 13.2, 1.7, 'china' if k == 0 else c) for x in (2.6, 13.4)]
    m.b(7.6, 10.4, 11, 8.4, 12.4, 14, 'emerald' if k == 0 else 'silver') ; m.b(7.2, 0, 4, 8.8, 5, 5.6, 'gl_blue') if k == 0 else [m.b(7.6 - i % 2 * .6, 10.6 + i, 9 - i * 1.4, 8.6 - i % 2 * .6, 11.6 + i, 10.6 - i * 1.4, 'silver') for i in range(3)]; return m
prop('fancy_tap', 'Ornate Tap', [tap(0), tap(1)], (3, 0, 3, 13, 12, 16), high=0, solid=False, sound='metal')
def junk(k):                                                         # one block of the great heap: broken chairs, books, frames, cages, pots
    m = M('x'); r = random.Random(k * 5 + 1)
    for i in range(15):
        x, y, z = r.uniform(1, 15), r.uniform(0, 12), r.uniform(1, 15); o = ('y', r.uniform(-90, 90), (x, y, z)); q = r.randrange(7); c = r.choice(('spruce', 'dark', 'mahogany', 'oak'))
        if q == 0: m.b(x - 5, y, z - 4, x + 5, y + 1.4, z + 4, c, o); [m.b(x + a, y + 1.4, z + b, x + a + 1.3, y + 7, z + b + 1.3, c, o) for a in (-5, 3.7) for b in (-4, 2.7)]
        elif q == 1: m.b(x - 3, y, z - 4, x + 3, y + 2.2, z + 4, r.choice(('hide_r', 'hide_g', 'hide_b')), o); m.b(x - 2.7, y + .4, z - 4.1, x + 3.1, y + 1.8, z + 4.1, 'page', o)
        elif q == 2: o = ('z', r.uniform(-40, 40), (x, y, z)); [m.b(x + a, y + b, z, x + c_, y + d, z + 1.2, 'gold', o) for a, b, c_, d in ((-5, -5, 5, -3.6), (-5, 3.6, 5, 5), (-5, -5, -3.6, 5), (3.6, -5, 5, 5))]; m.b(x - 4, y - 4, z + .4, x + 4, y + 4, z + .9, r.choice(('night' and 'cloth_night', 'walnut', 'cloth_g')), o)
        elif q == 3: m.cyl(x, z, 2.6, y, y + 4, r.choice(('copper', 'iron', 'bronze', 'china'))); m.cyl(x, z, 1.8, y + 4, y + 5.4, 'bronze')
        elif q == 4: m.b(x - 4, y, z - 3, x + 4, y + 5, z + 3, r.choice(('hide_r', 'hide_y', 'staves')), o); m.b(x - 4.2, y + 3.2, z - 3.2, x + 4.2, y + 4, z + 3.2, 'iron', o)
        elif q == 5: m.b(x - .6, y - 6, z - .6, x + .6, y + 9, z + .6, r.choice(('steel', 'spruce', 'brass')), ('z', r.uniform(-44, 44), (x, y, z)))
        else: m.b(x - 4, y, z - 3, x + 4, y + 2, z + 3, r.choice(('cloth_r', 'cloth_violet', 'cloth_grey', 'cloth_g')), o)
    m.b(2, 0, 2, 14, 7, 14, r.choice(('spruce', 'dark')), ('y', 12, (8, 0, 8))); return m
prop('junk_heap', 'Heap of Lost Things', [junk(i) for i in range(6)], (1, 0, 1, 15, 14, 15))
def hat_shelf(): m = M('x'); m.b(-2, 0, 6, 18, 2, 16, 'mahogany'); [m.b(x, -6, 8, x + 2, 0, 16, 'mahogany', ('x', -18, (x, 0, 15))) for x in (0, 14)]; h = 'hide_y'; m.b(1, 2, 7, 15, 3, 16, 'choc'); m.b(3.4, 3, 8, 12.6, 8, 14.6, 'choc'); m.b(4.4, 8, 9, 11.6, 13, 14, 'choc', ('z', 8, (8, 8, 12))); m.b(5.6, 12, 9.6, 10, 17, 13.4, 'choc', ('z', 20, (8, 12, 12))); m.b(3, 16, 10, 7.4, 18.6, 13, 'choc', ('z', 48, (6, 17, 12))); m.b(4.6, 5.6, 7.6, 7, 6.6, 8.4, 'ink', ('z', -12, (6, 6, 8))); m.b(9, 5.6, 7.6, 11.4, 6.6, 8.4, 'ink', ('z', 12, (10, 6, 8))); m.b(5, 3.4, 7.6, 11, 4.4, 8.4, 'ink'); return m
prop('old_hat', 'Very Old Hat on a Shelf', hat_shelf(), (0, 0, 6, 16, 14, 16), high=0, solid=False, sound='wool')
def sword_case(): m = M('x'); m.b(-14, 2, 13, 30, 14, 16, 'mahogany'); m.b(-12, 4, 12.4, 28, 12, 13.2, 'cloth_r'); m.b(-13, 3, 11, 29, 13, 11.4, 'glass', faces=['north', 'south']); m.b(-10, 7.4, 11.6, 14, 8.6, 12.4, 'steel'); m.b(14, 5, 11.4, 15.6, 11, 12.6, 'gold'); m.b(15.6, 7.3, 11.6, 21, 8.7, 12.4, 'gold'); m.ball(22, 8, 12, 1.5, 'ruby'); [m.b(*q, 'gold') for q in ((-14, 13, 10.6, 30, 14.4, 16), (-14, 1.6, 10.6, 30, 3, 16), (-14.4, 1.6, 10.6, -13, 14.4, 16), (29, 1.6, 10.6, 30.4, 14.4, 16))]; return m
prop('sword_case', 'Sword in a Glass Case', sword_case(), (0, 2, 11, 16, 14, 16), high=0, solid=False, sound='glass')
def lion():                                                          # a skin rug, five blocks of floor; the head is a second part so that it can turn
    m = M('x'); c = 'crust'; m.b(-4, 0, -8, 20, 1, 26, c); m.b(-1, 1, -4, 17, 1.8, 22, c); [m.b(8 + q * 10, 0, z, 8 + q * 23, 1, z + 6, c, ('y', q * a, (8 + q * 10, 0, z + 3))) for q in (-1, 1) for z, a in ((-6, 18), (20, -18))]; m.b(7, 0, 24, 9, 1.2, 32, c); return m
def lion_head(): m = M('x'); m.b(1, 0, 3, 15, 9, 12, 'choc'); m.b(0, 2, 5, 16, 12, 11, 'choc'); m.b(3, 9, 5, 13, 14, 11, 'choc'); m.b(3.4, 1, -2, 12.6, 10, 6, 'crust'); m.b(5, 1, -6, 11, 5.4, -1, 'cream'); m.b(6.6, 4.4, -6.6, 9.4, 6, -5, 'ink'); [m.b(x, 6.4, -2.6, x + 1.8, 8, -1.8, 'ember') for x in (4.2, 10)]; [m.b(x, 10, 1, x + 2.6, 12.6, 3, 'crust') for x in (3, 10.4)]; [m.b(x, -.2, -5.6, x + .8, 1.4, -4.8, 'china') for x in (5.4, 9.8)]; return m
prop('lion_rug', 'Lion Skin Rug', [lion(), lion_head()], (0, 0, 0, 16, 1, 16), high=0, solid=False, sound='wool')
def round_door_(o): m = M('x'); [m.b(8 - 15.4 * .414, 8 - 15.4, 12, 8 + 15.4 * .414, 8 + 15.4, 15, 'staves', ('z', a, (8, 8, 8))) for a in (0, 45, 90, 135)]; [m.b(8 - 6.4, 8 + 14.4, 11, 8 + 6.4, 8 + 16, 16, 'iron', ('z', a, (8, 8, 8))) for a in range(0, 360, 45)]; m.b(-3, 6.6, 11, 19, 9.4, 12.4, 'oak'); m.ball(16, 8, 10.6, 1.4, 'brass'); return m
prop('barrel_lid', 'Barrel-Lid Door', round_door_(0), (0, 0, 11, 16, 16, 16))
def stove(): m = M('x'); m.cyl(8, 8, 9, 0, 3, 'stonedark'); m.cyl(8, 8, 7, 3, 19, 'iron', 3); m.cyl(8, 8, 7.8, 3, 4.4, 'brass', 3); m.cyl(8, 8, 7.8, 18, 19.6, 'brass', 3); m.cyl(8, 8, 3, 19, 32, 'iron'); m.b(4, 6, -.6, 12, 14, 2, 'iron'); m.b(5, 7, -1, 11, 13, 0, 'fire', glow=14); [m.b(x, 6.6, -1.4, x + .8, 13.4, -.6, 'iron') for x in (5, 6.8, 8.4, 10.2)]; return m
prop('round_stove', 'Round Stove', stove(), (1, 0, 1, 15, 16, 15), light=12, sound='metal')
def tapestry(k):
    m = M('x'); a, b, c = (('cloth_r', 'gold', 'cloth_y'), ('cloth_b', 'bronze', 'cloth_white'), ('cloth_g', 'silver', 'cloth_grey'), ('cloth_y', 'ink', 'choc'), ('cloth_violet', 'gold', 'cloth_night'), ('hide_r', 'gold', 'paper'))[k]; m.b(-13, 30, 12, 29, 31.4, 13.4, 'gold'); m.ball(-14, 30.7, 12.7, 1.6, 'gold'); m.ball(30, 30.7, 12.7, 1.6, 'gold')
    for i in range(6): m.b(-12 + i * 6.67, -14 + (i % 2), 13.6 - (i % 2) * .7, -12 + (i + 1) * 6.67, 30.4, 15 - (i % 2) * .4, a)
    for q in ((-12, 27, 12.6, 28, 28.4, 14), (-12, -11, 12.6, 28, -9.6, 14), (-12, -11, 12.6, -10.6, 28, 14), (26.6, -11, 12.6, 28, 28, 14)): m.b(*q, b)
    r = random.Random(k); m.b(-8, -7, 12.5, 24, 0, 13.6, 'moss'); m.b(5.4, -2, 12.1, 10.6, 10, 13.4, c); m.b(6, 10, 12, 10, 14.4, 13.4, 'cream'); m.b(5, 14, 11.9, 11, 16, 13.4, b); m.b(10, 2, 11.8, 18, 4, 13, b, ('z', 38, (10, 3, 12))); m.ball(-2, 20, 13.4, 3, b); [m.b(x, 0, 12.3, x + 1.6, 9 + x % 4, 13.5, 'walnut') for x in (-6, 19)]; [m.b(x - 3, 7 + x % 4, 12.1, x + 4.6, 15 + x % 4, 13.5, 'greens') for x in (-6, 19)]; [m.b(-11.6 + i * 3.4, -15.6, 13, -10.4 + i * 3.4, -13.6, 14, b) for i in range(12)]; return m
prop('tapestry', 'Tapestry', [tapestry(i) for i in range(6)], (0, 0, 13, 16, 16, 16), high=0, solid=False, sound='wool')
