# Furniture. Runs inside props.py. Front = north (-z); somebody who sits looks north.
def feet(m, xs, zs, h, mat, s=2):
    for x in xs:
        for z in zs: m.b(x, 0, z, x + s, h, z + s, mat); m.b(x - .3, 0, z - .3, x + s + .3, 1, z + s + .3, mat)
    return m
# ---------- armchairs and sofas: wings, rolled arms, piping, a cushion that has been sat on
def armchair(k):
    m = M('x'); h, w, t = 'hide_' + k, WOOD_OF[k], TRIM_OF[k]; feet(m, (1, 13), (1.5, 12.5), 3, w)
    m.b(1, 3, 2, 15, 6, 15, h); m.b(3.6, 6, 1.4, 12.4, 8.4, 12, 'cloth_' + k); m.b(3.4, 7.8, 1.2, 12.6, 8.1, 12.1, t); m.b(4.2, 8.4, 2.2, 11.8, 8.9, 11, 'cloth_' + k)
    m.b(2, 6, 11.5, 14, 19, 15, h, ('x', -7, (8, 6, 13))); m.b(3, 18.4, 12.8, 13, 20.4, 15.9, h, ('x', -7, (8, 6, 13))); m.b(4.6, 20.2, 13.4, 11.4, 21, 15.6, w, ('x', -7, (8, 6, 13)))
    for x, y in ((5, 11), (8, 11), (11, 11), (6.5, 14), (9.5, 14), (5, 17), (8, 17), (11, 17)): m.b(x - .4, y - .4, 11.2, x + .4, y + .4, 11.8, t, ('x', -7, (8, 6, 13)))
    for x in (0, 13): m.b(x, 5, 2.4, x + 3, 10, 14, h); m.b(x - .4, 9.4, 1.6, x + 3.4, 12, 14, h); m.b(x + .4, 10, 1.3, x + 2.6, 11.5, 1.7, t); m.b(x + .5, 12, 10, x + 2.5, 17, 14.6, h)
    return m
def sofa(k, side):                                                  # side -1: left end (the sitter's right hand), 1: other end, 0 middle
    m = M('x'); h, w, t = 'hide_' + k, WOOD_OF[k], TRIM_OF[k]; x0, x1 = (3 if side < 0 else 0), (13 if side > 0 else 16)
    if side < 0: feet(m, (.6,), (1.5, 12.5), 3, w)
    if side > 0: feet(m, (13.4,), (1.5, 12.5), 3, w)
    m.b(0 if side >= 0 else 1, 3, 2, 16 if side <= 0 else 15, 6, 15, h); m.b(x0 + .3, 6, 1.4, x1 - .3, 8.6, 12, 'cloth_' + k); m.b(x0 + .2, 7.8, 1.2, x1 - .2, 8.1, 12.1, t)
    m.b(1 if side < 0 else 0, 6, 11.5, 15 if side > 0 else 16, 17, 15, h, ('x', -7, (8, 6, 13))); m.b(0, 16.6, 11.8, 16, 18.6, 15.6, h, ('x', -7, (8, 6, 13)))
    for x in range(2, 16, 4): m.b(x - .4, 12.6, 11.2, x + .4, 13.4, 11.8, t, ('x', -7, (8, 6, 13)))
    if side: x = 0 if side < 0 else 13; m.b(x, 5, 2.4, x + 3, 10, 14.6, h); m.b(x - .4, 9.4, 1.6, x + 3.4, 12, 15, h); m.b(x + .4, 10, 1.3, x + 2.6, 11.5, 1.7, t); m.b(x + 3.4 if side < 0 else x - 4.6, 8.6, 6, x + 4.6 if side < 0 else x - .6 - .0, 13.6, 11, 'cloth_' + ('y' if k in 'rb' else 'white'), ('z', -14 if side < 0 else 14, (x + 1.5, 9, 9)))
    return m
for k in 'rybg':
    prop(f'armchair_{HOUSE_OF[k]}', f'{HN[k]} Armchair', armchair(k), (0, 0, 1, 16, 10, 16), sound='wool'); prop(f'sofa_{HOUSE_OF[k]}', f'{HN[k]} Sofa', [sofa(k, s_) for s_ in (-1, 0, 1)], (0, 0, 1, 16, 10, 16), sound='wool')
# ---------- chairs and benches
def chair(w='dark', c='cloth_r', top=22, crown=None):
    m = M('x'); feet(m, (2, 12), (2, 12), 8, w); m.b(1.6, 8, 1.6, 14.4, 9.6, 14.4, w); m.b(2.6, 9.6, 2.4, 13.4, 10.6, 13, c)
    for x in (2, 12): m.b(x, 9, 12.4, x + 2, top, 14.4, w); m.b(x - .3, top, 12.1, x + 2.3, top + 1.4, 14.7, w)
    m.b(4, 11, 13, 12, 12.4, 14, w); m.b(4, top - 3, 13, 12, top - 1, 14, w); m.b(4.6, 12.4, 13.2, 11.4, top - 3, 13.9, c); m.b(7.4, 12.4, 12.8, 8.6, top - 3, 14.1, w); m.b(3, 3.4, 3, 13, 4.4, 4, w); m.b(3, 3.4, 12, 13, 4.4, 13, w)
    m.b(5.5, top - 1, 13, 10.5, top + .8, 14, w)
    if crown: m.b(6.6, top + .8, 13, 9.4, top + 3, 14, crown); m.b(7.4, top + 3, 13.1, 8.6, top + 4.4, 13.9, crown)
    return m
prop('chair', 'Carved Chair', [chair('dark', 'cloth_r'), chair('spruce', 'hide_y', 19), chair('walnut', 'cloth_b'), chair('ink', 'cloth_g'), chair('birch', 'cloth_white', 18)], (2, 0, 2, 14, 10, 14))
prop('teacher_chair', "Teacher's Chair", [chair('dark', 'cloth_violet', 26, 'gold'), chair('mahogany', 'cloth_g', 27, 'silver'), chair('walnut', 'cloth_night', 25, 'brass'), chair('dark', 'cloth_y', 23, 'bronze'), chair('ink', 'cloth_grey', 27.5, 'iron')], (2, 0, 2, 14, 10, 14))
def throne():                                                        # carved gold, wings of the back like a phoenix fan
    m = M('x'); feet(m, (0, 13), (1, 12), 7, 'gold', 3); m.b(-.5, 7, .5, 16.5, 9.5, 15.5, 'gold'); m.b(2, 9.5, 1.6, 14, 11.4, 13, 'cloth_r'); m.b(1, 9, 12.6, 15, 27, 15, 'gold'); m.b(3, 11.4, 12, 13, 26, 13, 'cloth_r')
    for x in (-.5, 14): m.b(x, 9, 1.4, x + 2.5, 14, 13, 'gold'); m.b(x - .4, 14, .6, x + 2.9, 15.6, 13.4, 'mahogany'); m.b(x - .6, 13.6, -.2, x + 3.1, 16.2, 2, 'gold')
    for i in range(7): a = (i - 3) * 14; m.b(7, 25, 13, 9, 31.5 - abs(i - 3) * .8, 14.6, 'gold' if i % 2 == 0 else 'brass', ('z', -a, (8, 20, 14)))
    m.ball(8, 27, 12.6, 1.6, 'ruby'); return m
prop('headmaster_throne', "Headmaster's Golden Chair", throne(), (0, 0, 1, 16, 11, 16), sound='metal')
def bench(end): m = M('x'); m.b(0, 7, 4, 16, 9, 12, 'dark'); m.b(0, 5.6, 5, 16, 7, 6, 'dark'); m.b(0, 5.6, 10, 16, 7, 11, 'dark'); (m.b(3, 0, 4.5, 5, 7, 11.5, 'darklog'), m.b(2.6, 0, 4, 5.4, 1, 12, 'dark')) if end else None; return m
prop('bench', 'Long Bench', [bench(0), bench(1)], (0, 0, 4, 16, 9, 12))
m = M('x'); m.cyl(8, 8, 5, 8, 10, 'spruce'); [m.b(8 + a * 3 - 1, 0, 8 + c * 3 - 1, 8 + a * 3 + 1, 8, 8 + c * 3 + 1, 'spruce', ('z', a * 8, (8 + a * 3, 8, 8))) for a in (-1, 1) for c in (-1, 1)]; m.b(4, 3.5, 7.4, 12, 4.5, 8.6, 'spruce'); prop('stool', 'Stool', m, (3, 0, 3, 13, 10, 13))
# ---------- tables. The long hall table is two blocks wide: front = the side where people sit
def hall(k, leg):
    m = M('x'); c = {'w': 'cloth_white'}.get(k, 'cloth_' + k); m.b(0, 12.6, 1, 16, 15, 16, 'dark'); m.b(0, 11.4, 2.4, 16, 12.6, 3.6, 'darklog'); m.b(0, 15, 10.6 if k != 'w' else .8, 16, 15.35, 16, c)
    if k == 'w': m.b(0, 7.5, .6, 16, 15.3, 1, 'drape_white'); m.b(0, 7.5, .5, 16, 8.3, .9, 'gold')
    else: m.b(0, 15, 9.8, 16, 15.4, 10.6, dict(r='gold', y='ink', b='bronze', g='silver')[k])
    if leg: m.b(5, 1.6, 6, 11, 11.4, 9, 'darklog'); m.b(4, 0, 3, 12, 1.6, 16, 'dark'); m.b(4, 10, 4, 12, 12.6, 16, 'dark'); m.b(6.4, 4.4, 9, 9.6, 6.4, 16, 'dark')
    return m
prop('hall_table', 'Great Hall Table', [hall(k, l) for k in 'rybgw' for l in (0, 1)], (0, 12, 1, 16, 15, 16))
def round_table(w, c=None):
    m = M('x'); m.cyl(8, 8, 7.8, 13, 15, w, 3); m.cyl(8, 8, 1.6, 3, 13, w); m.cyl(8, 8, 2.6, 6, 8, w)
    for a in range(4): m.b(7, 0, 8, 9, 2, 14.4, w, ('y', 45 + 90 * a, (8, 1, 8))); m.b(7.2, 1.6, 8, 8.8, 4, 11, w, ('y', 45 + 90 * a, (8, 1, 8)))
    if c: m.cyl(8, 8, 8, 14.8, 15.3, c, 3)
    return m
prop('round_table', 'Round Table', [round_table('dark'), round_table('spruce', 'cloth_y'), round_table('walnut', 'cloth_night'), round_table('ink', 'cloth_g'), round_table('mahogany', 'cloth_r')], (1, 0, 1, 15, 15, 15))
def spindly():                                                       # thin legs, one of them crooked, as if it could walk away
    m = M('x'); m.cyl(8, 8, 5.4, 14, 15, 'mahogany', 3); m.cyl(8, 8, 5.7, 14.3, 14.7, 'brass', 3)
    for a in range(3): m.b(7.5, 7, 10, 8.5, 14, 11, 'mahogany', ('y', 120 * a, (8, 8, 8))); m.b(7.5, 0, 12, 8.5, 7.6, 13, 'mahogany', ('y', 120 * a, (8, 8, 8))); m.b(7.4, 6.6, 9.8, 8.6, 7.8, 13.2, 'brass', ('y', 120 * a, (8, 8, 8))); m.b(7.2, 0, 11.6, 8.8, 1, 14.4, 'brass', ('y', 120 * a, (8, 8, 8)))
    return m
prop('spindly_table', 'Spindle-Legged Table', spindly(), (2, 0, 2, 14, 15, 14))
def desk_(w, extra):                                                 # sloping lid towards the pupil, who sits at the front
    m = M('x'); feet(m, (.6, 13.4), (1, 13), 9, w); m.b(0, 9, .6, 16, 12, 15.6, w); m.b(0, 12.2, .4, 16, 13.4, 11.4, w, ('x', 9, (8, 12, 12))); m.b(0, 12, 11.4, 16, 13.8, 15.6, w); m.b(1, 4, 13.4, 15, 5, 14.4, w); m.b(6.6, 10, .3, 9.4, 11, .7, 'brass')
    m.cyl(13, 13.4, 1.1, 13.8, 15.6, 'ink'); m.cyl(13, 13.4, 1.3, 13.7, 14.1, 'brass'); m.b(12.8, 14.6, 13.2, 13.2, 21, 13.6, 'feather', ('z', -20, (13, 15, 13.4))); m.b(12.6, 17, 12.7, 13.4, 22, 14.1, 'feather', ('z', -20, (13, 15, 13.4)))
    if extra == 1: m.b(3, 13.3, 2.4, 10, 13.7, 10, 'page', ('x', 9, (8, 12, 12)), uv={'up': [0, 0, 14, 16]})
    if extra == 2: m.b(2, 13.3, 2, 7.6, 14.3, 9.4, 'page', ('x', 9, (8, 12, 12))); m.b(7.8, 13.3, 2, 13.4, 14.3, 9.4, 'page', ('x', 9, (8, 12, 12))); m.b(1.6, 13.2, 1.6, 13.8, 13.6, 9.8, 'hide_r', ('x', 9, (8, 12, 12)))
    if extra == 3: m.b(2, 13.8, 11.8, 8, 15.4, 15, 'hide_g'); m.b(2.2, 14, 11.7, 7.8, 15.2, 14.6, 'page'); m.b(2.6, 15.4, 12, 8.6, 16.8, 15.2, 'hide_b', ('y', 12, (5, 16, 13)))
    return m
prop('school_desk', 'School Desk', [desk_('spruce', 0), desk_('spruce', 1), desk_('spruce', 2), desk_('spruce', 3), desk_('dark', 1), desk_('dark', 2)], (0, 0, 0, 16, 14, 16))
def big_desk():                                                      # three blocks wide; lion feet, leather top, drawers; the headmaster sits at the south side
    m = M('x'); w = 'mahogany'; m.b(-15, 13, -3, 31, 15.4, 17, w); m.b(-13.4, 15.4, -1.6, 29.4, 15.7, 15.6, 'hide_g'); m.b(-15.4, 14, -3.4, 31.4, 14.7, 17.4, 'gold')
    for x in (-14, 18): m.b(x, 3, -2, x + 12, 13, 16, w); [(m.b(x + 1, y, -2.6, x + 11, y + 2.6, -1.8, 'mahogany'), m.b(x + 5, y + .8, -3.2, x + 7, y + 1.7, -2.5, 'gold')) for y in (3.8, 6.9, 10)]
    m.b(-2, 8, 6, 18, 13, 8, w); m.b(2, 9, 5.4, 14, 12.4, 6.1, 'walnut'); m.ball(8, 10.8, 5.2, 1.3, 'gold')
    for x in (-15, -4, 17, 28):
        for z in (-3, 14): m.b(x, 0, z, x + 3, 3.4, z + 3, 'gold'); m.b(x - .4, 0, z - 1, x + 3.4, 1.3, z + 3.2, 'gold')
    m.b(-10, 15.7, 4, -3, 16.1, 13, 'paper', ('y', 8, (-6, 16, 8))); m.b(-9, 16.1, 3, -2, 16.4, 12, 'page', ('y', -9, (-6, 16, 8))); m.b(9, 15.7, 5, 15, 16.8, 12, 'page'); m.b(15.4, 15.7, 5, 21.4, 16.8, 12, 'page'); m.b(8.6, 15.6, 4.6, 21.8, 16.1, 12.4, 'hide_r')
    m.cyl(24, 12, 1.4, 15.7, 18, 'ink'); m.b(23.7, 17, 11.7, 24.3, 27, 12.3, 'cloth_r', ('z', -22, (24, 17, 12))); m.b(23.2, 21, 11.2, 24.8, 28, 12.8, 'cloth_r', ('z', -22, (24, 17, 12)))
    m.cyl(1, 11, 2.2, 15.7, 17.4, 'gl_violet'); [m.b(1 + a - .6, 17, 11 + c - .6, 1 + a + .6, 18.2, 11 + c + .6, 'custard', ('y', 30, (1, 17, 11))) for a, c in ((-1, 0), (.8, .6), (0, -.9))]; return m
prop('headmaster_desk', "Headmaster's Desk", big_desk(), (0, 0, 0, 16, 15.4, 16))
# ---------- shelves, boards, cabinets
def frame(m, w, back='walnut', h=16, d=6): m.b(0, 0, 16 - d, 1.4, h, 16, w); m.b(14.6, 0, 16 - d, 16, h, 16, w); m.b(0, 0, 15.2, 16, h, 16, back); return m
def jar(m, x, y, z, r, h, liquid, stuff=None, lid='brass'):
    m.cyl(x, z, r, y, y + h, liquid); m.b(x - r * .7, y + h, z - r * .7, x + r * .7, y + h + .9, z + r * .7, lid)
    if stuff: m.b(x - r * .5, y + .6, z - r * .5, x + r * .4, y + h * .66, z + r * .5, stuff, ('y', 25, (x, y, z)))
def jar_shelf(i):
    m = frame(M('x'), 'spruce'); r = random.Random(i * 7 + 3)
    for y in (0, 7.6): m.b(1.4, y, 10.6, 14.6, y + 1, 15.4, 'spruce')
    m.b(0, 15, 10, 16, 16, 16, 'spruce')
    for y, top in ((1, 6), (8.6, 6)):
        x = 3
        while x < 14:
            q = r.random(); R_ = r.choice((1.2, 1.5, 1.8)); h = r.uniform(2.6, 5); L_ = r.choice(('gl_green', 'gl_amber', 'gl_violet', 'gl_blue', 'gl_red', 'gl_teal', 'glass', 'glass')); x += R_
            if x + R_ > 14.4: break
            if q < .72: jar(m, x, y, 13, R_, h, L_, r.choice(('eye', 'bone', 'leaf', 'meat', 'shell', None)) if L_ == 'glass' else None, r.choice(('brass', 'staves', 'iron')))
            elif q < .86: m.b(x - 1.2, y, 11.6, x + 1.2, y + 1.6, 14.4, 'bone'); m.b(x - .9, y + 1.6, 12, x + .9, y + 3, 14, 'bone'); m.b(x - .8, y + 1.7, 11.8, x - .2, y + 2.3, 12.1, 'ink'); m.b(x + .2, y + 1.7, 11.8, x + .8, y + 2.3, 12.1, 'ink')
            else: m.b(x - 1, y, 12, x + 1, y + 2.4, 14.4, 'rope'); m.b(x - .7, y + 2.4, 12.4, x + .7, y + 3.4, 14, 'greens')
            x += R_ + .5
    return m
prop('jar_shelf', 'Shelf of Jars', [jar_shelf(i) for i in range(6)], (0, 0, 10, 16, 16, 16))
def rack(i):
    m = M('x'); r = random.Random(i + 60); m.b(1, 0, 5, 15, 1, 12, 'spruce'); m.b(1, 5, 7, 15, 5.7, 10.6, 'spruce'); [m.b(x, 0, 6, x + 1, 7, 11, 'spruce') for x in (1, 14)]
    for x in (4, 8, 12): c = r.choice(('gl_green', 'gl_amber', 'gl_violet', 'gl_blue', 'gl_red', 'gl_teal')); m.cyl(x, 8.8, 1.5, 1, 4.4, c); m.b(x - .6, 4.4, 8.2, x + .6, 7.6, 9.4, 'glass'); m.b(x - .7, 7.6, 8.1, x + .7, 8.6, 9.5, 'staves')
    return m
prop('potion_rack', 'Potion Rack', [rack(i) for i in range(4)], (1, 0, 5, 15, 8, 12), high=0, sound='glass')
def chalk(kind):                                                     # three wide, two high; the block is the lower middle one
    m = M('x'); m.b(-15, 2, 14.4, 31, 31, 15.6, 'slateboard')
    for a, b_, c, d in ((-16, 1, 32, 3), (-16, 30, 32, 32)): m.b(a, b_, 13.2, c, d, 16, 'dark')
    for x in (-16, 30): m.b(x, 1, 13.2, x + 2, 32, 16, 'dark')
    m.b(-13, 2.4, 11.6, 29, 3.4, 13.4, 'dark'); [m.b(x, 3.4, 12, x + 2.4, 4.1, 12.7, 'china') for x in (-6, 3, 20)]; m.b(12, 3.4, 11.8, 16, 5, 13.2, 'cloth_grey'); L = lambda x0, y0, x1, y1: m.b(x0, y0, 14.1, x1, y1, 14.5, 'china'); r = random.Random(kind)
    for y in (27, 24.6, 22.2): x = -12; [(L(x + q, y, x + q + r.choice((2, 3, 4)), y + .7)) for q in range(0, 16, 5)]
    if kind == 0:                                                    # a wand and the movement it makes: swish and flick
        for i in range(12): a = i / 11 * 3.1; X, Y = 18 - 7 * math.cos(a), 12 + 7 * math.sin(a); L(X - .5, Y - .5, X + .5, Y + .5)
        L(24, 8, 26.4, 8.8); L(25.4, 9, 26.6, 10.4); L(-11, 10, 2, 10.7); L(-4.8, 10.7, -4, 15); L(-6.6, 14.4, -2.2, 15.1)
    elif kind == 1:                                                  # a goblet that becomes a bird: two outlines and an arrow
        for a in ((-11, 8, -5, 8.7), (-8.4, 8.7, -7.6, 12), (-11, 12, -5, 12.7), (-11.6, 12.7, -10.8, 18), (-5.2, 12.7, -4.4, 18), (0, 13, 8, 13.8), (6.4, 14.4, 7.2, 15.2), (6.4, 11.6, 7.2, 12.4), (14, 10, 22, 10.7), (13, 10.7, 14, 15), (22, 10.7, 23, 14), (14, 15, 19, 15.7), (22, 14, 27, 14.8), (19, 15.6, 20, 19), (15, 18.6, 20, 19.3), (15.8, 17, 16.6, 17.8)): L(*a)
    elif kind == 2:                                                  # a creature with teeth and three warnings
        for i in range(14): a = i / 14 * 6.283; L(18 + 7.6 * math.cos(a) - .5, 13 + 6 * math.sin(a) - .5, 18 + 7.6 * math.cos(a) + .5, 13 + 6 * math.sin(a) + .5)
        for x in (15, 20): L(x, 14.6, x + 1.4, 16)
        for x in (13.6, 15.6, 17.6, 19.6, 21.6): L(x, 9.8, x + .8, 11.4)
        for y in (16, 12, 8): L(-12, y, -10.6, y + 1.4); L(-9, y + .3, 3, y + 1)
    else:                                                            # stars joined by lines
        s_ = ((-10, 8), (-6, 14), (0, 16), (5, 12), (12, 18), (18, 14), (24, 20), (22, 9)); [L(x - .7, y - .7, x + .7, y + .7) for x, y in s_]
        for (a, b_), (c, d) in zip(s_, s_[1:]): [L(a + (c - a) * q / 5 - .2, b_ + (d - b_) * q / 5 - .2, a + (c - a) * q / 5 + .2, b_ + (d - b_) * q / 5 + .2) for q in range(1, 5)]
    return m
prop('blackboard', 'Blackboard', [chalk(i) for i in range(4)], (0, 0, 13, 16, 16, 16))
def notice(k):
    m = M('x'); m.b(-6, 1, 14.6, 22, 21, 15.8, 'rope'); w = 'dark'; [m.b(*q, w) for q in ((-7, 0, 13.6, 23, 1.8, 16), (-7, 20.2, 13.6, 23, 22, 16), (-7, 0, 13.6, -5.2, 22, 16), (21.2, 0, 13.6, 23, 22, 16))]; m.b(-3, 22, 14, 19, 24, 15.6, w); m.b(5, 21.6, 13.4, 11, 25, 15, 'cloth_' + k); r = random.Random(5)
    for x, y, w_, h, a, c in ((-4, 11, 6, 7, 5, 'page'), (3.4, 12, 5, 6, -4, 'paper'), (10, 10, 7, 8, 3, 'page'), (-3.6, 3, 7, 6, -3, 'paper'), (5, 3, 6, 7, 4, 'page'), (13, 3, 6, 5, -6, 'cloth_' + k), (17.6, 9.4, 3, 4, 8, 'cloth_y')): m.b(x, y, 14.1 + r.random() * .2, x + w_, y + h, 14.6, c, ('z', a, (x + w_ / 2, y + h, 14.5))); m.b(x + w_ / 2 - .4, y + h - 1.4, 13.6, x + w_ / 2 + .4, y + h - .6, 14.2, 'brass')
    return m
prop('notice_board', 'Notice Board', [notice(k) for k in 'rybg'], (0, 0, 13, 16, 16, 16))
def cabinet(kind):                                                   # two high, glass front
    m = M('x'); w = 'mahogany' if kind != 3 else 'birch'; m.b(0, 0, 4, 16, 3, 16, w); m.b(0, 3, 14.8, 16, 29, 16, 'cloth_r' if kind < 2 else w); m.b(0, 3, 5, 1.6, 29, 16, w); m.b(14.4, 3, 5, 16, 29, 16, w); m.b(-.6, 28.6, 3.6, 16.6, 31, 16, w); m.b(3, 31, 5, 13, 32, 16, 'gold' if kind != 3 else w)
    for y in (11, 20): m.b(1.6, y, 6, 14.4, y + .8, 14.8, w)
    m.b(1.6, 3, 5.2, 14.4, 28.6, 5.6, 'glass', faces=['north', 'south']); m.b(7.5, 3, 4.8, 8.5, 28.6, 6, w); m.b(6.6, 14, 4.2, 7.2, 16, 4.9, 'gold'); m.b(8.8, 14, 4.2, 9.4, 16, 4.9, 'gold')
    for i, y in enumerate((3, 11.8, 20.8)):
        if kind == 0: cup(m, 4.6, y, 10.4, .8, 'gold' if i != 1 else 'silver'); cup(m, 11.4, y, 10.4, .65, 'silver' if i != 1 else 'gold')
        elif kind == 1: m.b(3, y + 1, 12.6, 7, y + 6, 13.6, 'silver', ('z', 45, (5, y + 3.5, 13))); m.b(4, y + 2.4, 12.2, 6, y + 4.6, 12.8, 'gold'); m.cyl(11.4, 11, 1.8, y, y + .8, 'brass'); m.b(10.8, y + .8, 10.4, 12, y + 5, 11.6, 'gold'); m.ball(11.4, y + 5.6, 11, 1.2, 'gold')
        elif kind == 2: silver(m, 4.8, y, 10, .55, i); silver(m, 11.2, y, 10, .55, i + 1)
        else: [jar(m, x, y, 10 + (x % 2), 1.2, 3 + (x * 3 + i) % 3, ('gl_green', 'gl_amber', 'gl_blue', 'gl_red')[(x + i) % 4]) for x in (3, 6, 10, 13)]
    return m
def cup(m, x, y, z, s_, mat):
    B = lambda a, b_, c, d, e, f: m.b(x + a * s_, y + b_ * s_, z + c * s_, x + d * s_, y + e * s_, z + f * s_, mat)
    m.b(x - 2 * s_, y, z - 2 * s_, x + 2 * s_, y + 1.2 * s_, z + 2 * s_, 'walnut'); B(-1, 1.2, -1, 1, 2.2, 1); B(-.5, 2.2, -.5, .5, 4, .5); B(-1.6, 4, -1.6, 1.6, 5, 1.6); B(-2.2, 5, -2.2, 2.2, 8.4, 2.2); B(-2.5, 8.4, -2.5, 2.5, 9, 2.5)
    for q in (-1, 1): B(q * 2.2, 7.4, -.4, q * 3.8, 8.1, .4); B(q * 3.2, 5.4, -.4, q * 3.8, 7.6, .4); B(q * 2.2, 5, -.4, q * 3.8, 5.6, .4)
def silver(m, x, y, z, s_, kind):
    """The headmaster's instruments: a spinning top in rings, a puffing pot, a leaning globe with moons."""
    B = lambda a, b_, c, d, e, f, t='silver', rot=None: m.b(x + a * s_, y + b_ * s_, z + c * s_, x + d * s_, y + e * s_, z + f * s_, t, (rot[0], rot[1], (x + rot[2][0] * s_, y + rot[2][1] * s_, z + rot[2][2] * s_)) if rot else None)
    kind %= 3; B(-3, 0, -3, 3, 1, 3); B(-2, 1, -2, 2, 1.8, 2, 'brass'); B(-.5, 1.8, -.5, .5, 5, .5)
    if kind == 0:
        for a in (20, 70, 120):
            for p, q in ((-4, 3.4), (3.4, 4)): B(-4, 8 + p, -.35, 4, 8 + p + .6, .35, 'silver', ('y', a, (0, 8, 0))); B(p, 4, -.35, p + .6, 12, .35, 'silver', ('y', a, (0, 8, 0)))
        B(-1.4, 6.6, -1.4, 1.4, 9.4, 1.4, 'gl_blue', ('z', 45, (0, 8, 0)))
    elif kind == 1:
        B(-2.4, 5, -2.4, 2.4, 9, 2.4); B(-1.6, 9, -1.6, 1.6, 10, 1.6, 'brass'); B(-.6, 10, -.6, .6, 13, .6); B(2.4, 7, -.5, 5, 8, .5, 'silver', ('z', 30, (2.4, 7, 0))); B(-1.1, 13, -1.1, 1.1, 13.8, 1.1, 'brass'); [B(q * 3.2 - .3, 3, -.3, q * 3.2 + .3, 9, .3, 'brass', ('z', q * 10, (0, 3, 0))) for q in (-1, 1)]
    else:
        B(-2, 6, -2, 2, 10, 2, 'globe', ('z', 23, (0, 8, 0))); B(-4.6, 7.7, -4.6, 4.6, 8.3, -4, 'silver', ('z', 23, (0, 8, 0))); B(-4.6, 7.7, 4, 4.6, 8.3, 4.6, 'silver', ('z', 23, (0, 8, 0))); B(-4.6, 7.7, -4, -4, 8.3, 4, 'silver', ('z', 23, (0, 8, 0))); B(4, 7.7, -4, 4.6, 8.3, 4, 'silver', ('z', 23, (0, 8, 0))); B(3.6, 7.3, -1, 5, 8.7, .4, 'ember', ('z', 23, (0, 8, 0)))
def solo(fn, *a): m = M('x'); fn(m, *a); return m
prop('glass_cabinet', 'Glass Cabinet', [cabinet(i) for i in range(4)], (0, 0, 4, 16, 16, 16)); prop('trophy_cup', 'Trophy Cup', [solo(cup, 8, 0, 8, 1.3, 'gold'), solo(cup, 8, 0, 8, 1.1, 'silver'), solo(cup, 8, 0, 8, .9, 'bronze')], (4, 0, 4, 12, 12, 12), high=0, sound='metal')
prop('silver_instrument', 'Silver Instrument', [solo(silver, 8, 0, 8, 1.05, i) for i in range(3)], (4, 0, 4, 12, 13, 12), high=0, sound='metal')
def wardrobe(o):
    m = M('x'); w = 'walnut'; m.b(0, 1, 2, 16, 30, 16, w); [m.b(x, 0, z, x + 2, 1.4, z + 2, w) for x in (0, 14) for z in (2, 14)]; m.b(-1, 29, 1, 17, 31.6, 16, 'dark'); m.b(3, 31.4, 1.6, 13, 32, 3, 'dark')
    for x in (.8, 8.3): m.b(x, 3, 1.2, x + 6.9, 28, 2.2, 'dark'); m.b(x + 1.2, 5, .7, x + 5.7, 14, 1.4, w); m.b(x + 1.2, 16, .7, x + 5.7, 26, 1.4, w)
    m.b(6.6, 14, .4, 7.3, 16.6, 1.2, 'brass'); m.b(8.7, 14, .4, 9.4, 16.6, 1.2, 'brass')
    if o: m.b(-2, 12, .2, 18, 13, 17, 'iron'); m.b(-2, 21, .2, 18, 22, 17, 'iron'); m.b(6, 11, -.8, 10, 15, .6, 'iron')
    return m
prop('wardrobe', 'Wardrobe', [wardrobe(0), wardrobe(1)], (0, 0, 2, 16, 16, 16))
def drawers():
    m = frame(M('x'), 'spruce', 'spruce', 16, 14)
    for y in (0, 5.3, 10.6):
        for x in (1.4, 8.1): m.b(x, y + .3, 2.6, x + 6.5, y + 5, 15, 'spruce'); m.b(x + .5, y + .8, 2, x + 6, y + 4.5, 2.8, 'oak'); m.b(x + 1.6, y + 2.6, 1.6, x + 4.9, y + 4, 2.2, 'paper'); m.b(x + 2.4, y + 1.2, 1.1, x + 4.1, y + 2, 2.2, 'brass')
    m.b(8.6, 5.8, -2, 14, 6.4, 3, 'oak'); m.b(9, 6.4, -1.4, 13.6, 9.4, 3, 'page'); return m
prop('file_drawers', 'Filing Drawers', drawers(), (0, 0, 2, 16, 16, 16))
# ---------- beds: the frame stands over an ordinary bed. The block is the one above the pillow; the bed runs north
def canopy(k):
    m = M('x'); w, c, t = WOOD_OF[k], 'drape_' + k, TRIM_OF[k]
    for x in (-1, 15):
        for z in (-16, 14): m.b(x, -16, z, x + 2, 20, z + 2, w); m.b(x - .4, -9, z - .4, x + 2.4, -7.6, z + 2.4, w); m.b(x + .4, 21.6, z + .4, x + 1.6, 24, z + 1.6, t)
        m.b(x + .5, 3, 5, x + 1.5, 19, 14, c); m.b(x + .5, -13, 8.6, x + 1.5, 4, 14, c); m.b(x + .2, 2.6, 7.8, x + 1.8, 4, 14.2, t); m.b(x + .5, 3, -14, x + 1.5, 19, -8, c); m.b(x + .5, -13, -14, x + 1.5, 4, -10.4, c); m.b(x + .2, 2.6, -14.2, x + 1.8, 4, -9.6, t)
    m.b(-1.6, 19, -16, 17.6, 21.6, 16, w); m.b(-.4, 18, -15.4, 16.4, 19.2, 15.4, 'cloth_' + k); [m.b(*q, c) for q in ((-1.7, 14.6, -16, 17.7, 19, -15.4), (-1.8, 14.6, -15, -1.2, 19, 15), (17.2, 14.6, -15, 17.8, 19, 15))]; [m.b(*q, t) for q in ((-1.8, 14, -16, 17.8, 14.8, -15.3), (-1.9, 14, -15, -1.1, 14.8, 15), (17.1, 14, -15, 17.9, 14.8, 15))]
    m.b(-.6, -12, 14.4, 16.6, 6, 15.8, w); m.b(1, -10, 13.9, 15, 4, 14.6, 'cloth_' + k); m.b(6, -4, 13.4, 10, 1, 14.1, t); m.b(1.6, -9.4, 5.4, 14.4, -5.4, 12.6, 'cloth_white', ('x', -12, (8, -7, 9))); m.b(-.4, -8.2, -15, 16.4, -6.6, 5, 'cloth_' + k); m.b(-.5, -8.3, 2.4, 16.5, -6.4, 4.8, 'cloth_white'); m.b(-.5, -8.3, -13.6, 16.5, -6.5, -12.4, t); return m
for k in 'rybg': prop(f'bed_canopy_{HOUSE_OF[k]}', f'{HN[k]} Four-Poster Canopy', canopy(k), (0, 0, 14, 16, 16, 16), solid=False, sound='wool')
def iron_bed():
    m = M('x')
    for z, h in ((-15.6, 0), (14.4, 4)):
        for x in (0, 15): m.b(x, -16, z, x + 1, h, z + 1, 'iron'); m.ball(x + .5, h + .6, z + .5, .9, 'iron')
        m.b(0, h - 2, z + .2, 16, h - 1.2, z + .8, 'iron'); m.b(0, -9, z + .2, 16, -8.2, z + .8, 'iron'); [m.b(x, -9, z + .3, x + .6, h - 1.4, z + .7, 'iron') for x in (3, 5.5, 8, 10.5, 13)]
    m.b(1.4, -8.6, 6, 14.6, -5, 13.6, 'cloth_white', ('x', -10, (8, -7, 9))); m.b(-.3, -8.4, -14.4, 16.3, -6.8, 5, 'cloth_white'); m.b(-.4, -8.5, -14.6, 16.4, -6.6, -7, 'cloth_b'); return m
prop('iron_bed_frame', 'Hospital Bed Frame', iron_bed(), (0, 0, 14, 16, 4, 16), solid=False, sound='metal')
def screen():
    m = M('x')
    for i, (x, a) in enumerate(((-10, 24), (2.6, -24), (15.2, 24))): o = ('y', a, (x + 5.6, 8, 8)); m.b(x, 1.4, 7.5, x + 11.4, 28, 8.5, 'birch', o); m.b(x + 1, 3, 7.2, x + 10.4, 26.6, 8.8, 'drape_white', o); [m.b(x + q, 0, 7.3, x + q + 1.2, 29, 8.7, 'birch', o) for q in (0, 10.2)]
    return m
prop('folding_screen', 'Folding Screen', screen(), (0, 0, 5, 16, 16, 11), sound='wool')
def curtain(c):
    m = M('x'); m.b(-8, 29, 13, 24, 30, 14, 'brass'); m.ball(-8.4, 29.5, 13.5, 1.3, 'brass'); m.ball(24.4, 29.5, 13.5, 1.3, 'brass')
    for s_, x in ((-1, -6), (1, 17)):
        for i in range(4): m.b(x + i * 1.3, 11, 13.4 - (i % 2) * 1.1, x + i * 1.3 + 1.6, 29.4, 14.8 - (i % 2) * .6, c)
        for i in range(3): m.b(x + (0 if s_ < 0 else 1.4) + i * 1.2, -15, 13.4 - (i % 2) * 1.1, x + (0 if s_ < 0 else 1.4) + i * 1.2 + 1.5, 11.6, 14.8 - (i % 2) * .6, c)
        m.b(x - .2, 10.4, 12, x + 5.6, 11.8, 15, 'gold')
    for i in range(8): m.b(-8 + i * 4, 25 + abs(i - 3.5) * .7, 12.4 - (i % 2) * .5, -4 + i * 4, 30.4, 13.4, c)
    return m
CURT = ('white', 'saffron', 'r', 'b', 'g', 'violet', 'pink', 'y'); prop('window_curtain', 'Window Curtain', [curtain('drape_' + c) for c in CURT], (0, 12, 13, 16, 16, 16), solid=False, sound='wool')
def robe(c):
    m = M('x'); m.b(2, 11, 14.6, 14, 14, 16, 'dark'); [(m.b(x, 11.6, 12, x + 1, 12.6, 14.8, 'brass'), m.b(x, 12.4, 11.6, x + 1, 13.8, 12.6, 'brass')) for x in (4, 11)]
    m.b(1.6, -9, 12.4, 7.4, 11, 14.8, 'cloth_grey' if c == 'w' else 'ink'); m.b(1, -10, 12, 3, 9, 15, 'ink'); m.b(6, -10, 12, 8, 9, 15, 'ink'); m.b(3, -8, 12.1, 4.2, 10, 12.6, 'cloth_' + c); m.b(3.2, 8, 11.6, 6, 11.8, 14.4, 'cloth_' + c); m.b(10.4, -2, 12.4, 12.6, 12, 14.4, 'cloth_' + c); [m.b(10.3, y, 12.3, 12.7, y + 1.4, 14.5, TRIM_OF[c]) for y in (-1, 3, 7)]; return m
prop('robe_hook', 'Robes on a Hook', [robe(k) for k in 'rybg'], (1, 0, 12, 14, 14, 16), solid=False, sound='wool')
