# What the shops sell and how they show it. Front = north (-z). Shelves are half a block deep and stand at the back of their block.
R = random.Random(5)
def carcass(w='dark', side=True):
    m = M('x'); m.b(0, 0, 14.6, 16, 16, 16, w + '_u')
    for y in (0, 8): m.b(0, y, 7.6, 16, y + 1, 15, w); m.b(0, y - .2 if y else 0, 7.2, 16, y + 1.2, 7.9, w)
    if side: m.b(0, 0, 7.4, .8, 16, 15, w); m.b(15.2, 0, 7.4, 16, 16, 15, w)
    return m
def jar(m, x, y, z, r, h, fill, lid='brass', share=.75):
    m.b(x - r + .25, y + .2, z - r + .25, x + r - .25, y + h * share, z + r - .25, fill); m.b(x - r, y, z - r, x + r, y + h, z + r, 'glass', faces=['north', 'south', 'east', 'west', 'down']); m.b(x - r * .8, y + h, z - r * .8, x + r * .8, y + h + .7, z + r * .8, lid); m.b(x - .4, y + h + .7, z - .4, x + .4, y + h + 1.3, z + .4, lid); return m
def jars(w, fills, lid='brass'):
    m = carcass(w)
    for y, n in ((1, 3), (9, 4)):
        for i in range(n):
            if n == 4 and i == (2 if fills[0] == 'mix_r' else 1): continue
            r = 1.9 if n == 3 else 1.5; jar(m, 16 / n * (i + .5), y, 11 + (i % 2) * .6, r, 4.9 if n == 3 else 4.2 + i % 2, fills[(i + y) % len(fills)], lid, .7 + .1 * (i % 3))
    return m
prop('sweet_jars', 'Shelf of Sweet Jars', [jars('pale', ('mix_r', 'candy_p', 'candy_r')), jars('pale', ('mix_g', 'mint', 'candy_g')), jars('pale', ('mix_y', 'candy_y', 'candy_o')), jars('pale', ('mix_v', 'candy_v', 'candy_b'))], (0, 0, 7, 16, 16, 16))
def table_(m, w, cloth=None, h=12):
    m.b(0, h - 1.4, 0, 16, h, 16, w); m.b(.6, h - 3, .6, 15.4, h - 1.4, 15.4, w)
    for x in (1, 13):
        for z in (1, 13): m.b(x, 0, z, x + 2, h - 1.4, z + 2, w)
    if cloth: m.b(-.2, h - .1, -.2, 16.2, h + .2, 16.2, cloth); m.b(-.3, h - 4, -.3, 16.3, h + .1, .1, cloth); m.b(-.3, h - 4, 15.9, 16.3, h + .1, 16.3, cloth); m.b(-.3, h - 4, 0, .1, h + .1, 16, cloth); m.b(15.9, h - 4, 0, 16.3, h + .1, 16, cloth)
    return m
def tray(k):
    m = table_(M('x'), 'pale', ('cloth_pink', 'cloth_cream', 'cloth_teal')[k]); m.b(1.2, 12.2, 1.6, 14.8, 12.9, 14.4, 'silver'); [m.b(*q, 'silver') for q in ((1.2, 12.9, 1.6, 14.8, 13.6, 2.1), (1.2, 12.9, 13.9, 14.8, 13.6, 14.4), (1.2, 12.9, 1.6, 1.7, 13.6, 14.4), (14.3, 12.9, 1.6, 14.8, 13.6, 14.4))]
    for i in range(5):
        for j in range(4):
            x, z = 2.4 + i * 2.5, 3 + j * 2.7
            if k == 0 and (i, j) not in ((4, 3), (3, 3)): m.b(x, 12.9, z, x + 1.9, 14.3 + (i + j) % 2 * .2, z + 1.9, ('fudge', 'choc', 'candy_p', 'toffee')[j]); 
            if k == 1 and i < 4 and j < 3: q = M('c'); q.cyl(3.6 + i * 3.1, 3.9 + j * 3.7, 1.3, 12.9, 14.6, 'choc'); q.cyl(3.6 + i * 3.1, 3.9 + j * 3.7, 1.05, 14.5, 14.9, 'foam'); m.e += q.e; m.t.update(q.t)
            if k == 2 and i < 4 and j < 3: a = 3.6 + i * 3.1; b = 3.9 + j * 3.7; m.b(a - 1.2, 12.9, b - 1.2, a + 1.2, 14, b + 1.2, 'crust', ('y', 20 * (i + j), (a, 13, b))); m.b(a - .8, 14, b - .8, a + .8, 14.5, b + .8, 'candy_o', ('y', 20 * (i + j), (a, 13, b)))
    return m
prop('sweet_table', 'Table of Fudge and Cakes', [tray(i) for i in range(3)], (0, 0, 0, 16, 13, 16))
def frogs():
    m = table_(M('x'), 'pale', 'cloth_violet')
    def box5(x, y, z, a):
        for i in range(5): m.b(x - 1.1, y, z - 1.5, x + 1.1, y + 2, z + 1.5, 'cloth_night', ('y', 72 * i + a, (x, y, z))); m.b(x - 1.2, y + 1.7, z - 1.6, x + 1.2, y + 2.1, z + 1.6, 'gold', ('y', 72 * i + a, (x, y, z)))
    for x, y, z in ((3.4, 12.2, 4), (8, 12.2, 4.6), (12.6, 12.2, 4), (3.4, 12.2, 9.4), (8, 12.2, 10), (12.6, 12.2, 9.4), (5.7, 14.4, 7), (10.3, 14.4, 7), (8, 16.6, 7.4)): box5(x, y, z, x * 20)
    for x, z in ((3, 13.4), (12.6, 13.6)): m.b(x - 1, 12.2, z - 1.2, x + 1, 13.3, z + 1, 'choc'); m.b(x - .8, 13.2, z - 1.4, x + .8, 14, z, 'choc'); m.b(x - 1.5, 12.2, z, x - .9, 13.6, z + 1.4, 'choc'); m.b(x + .9, 12.2, z, x + 1.5, 13.6, z + 1.4, 'choc')
    return m
prop('frog_boxes', 'Stack of Chocolate Frogs', frogs(), (0, 0, 0, 16, 16, 16))
def cask(m, r0, r1, h, w, hoop='iron', top=None, n=3):
    m.cyl(8, 8, r0, 0, h * .33, w, n); m.cyl(8, 8, r1, h * .3, h * .72, w, n); m.cyl(8, 8, r0, h * .7, h, w, n)
    for y in (h * .1, h * .3, h * .66, h * .88): m.cyl(8, 8, (r1 if .2 < y / h < .8 else r0) + .25, y, y + .9, hoop, n)
    if top: m.cyl(8, 8, r0 - .9, h - .6, h + .3, top, n)
    return m
m = cask(M('x'), 5.8, 6.5, 13, 'cherry_u', 'brass', 'beans'); [m.b(8 + 3.6 * math.cos(a), 13.2, 8 + 3.6 * math.sin(a), 9 + 3.6 * math.cos(a), 14, 9 + 3.6 * math.sin(a), c) for a, c in ((0, 'candy_r'), (1, 'candy_y'), (2.2, 'candy_g'), (3.1, 'candy_v'), (4, 'candy_b'), (5.2, 'candy_o'))]; m.b(6, 13, 6.4, 8.4, 15.4, 8.8, 'silver', ('z', 30, (7, 14, 8))); tube(m, (8, 15, 7.6), (12, 18, 7.6), .7, 'silver'); prop('bean_barrel', "Barrel of Every Flavour Beans", m, (1, 0, 1, 15, 14, 15))
def lollies():
    m = M('x'); m.cyl(8, 8, 4, 0, 1.4, 'pale'); m.cyl(8, 8, 1, 1, 20, 'pale')
    for y, r, n in ((5, 5.5, 8), (11, 4.5, 7), (17, 3.2, 5)):
        m.cyl(8, 8, r * .6, y, y + .8, 'pale')
        for i in range(n):
            a = 2 * math.pi * i / n + y; x, z = 8 + r * math.cos(a), 8 + r * math.sin(a); tube(m, (8 + r * .55 * math.cos(a), y + .6, 8 + r * .55 * math.sin(a)), (x, y + 3, z), .35, 'china'); c = ('candy_r', 'candy_y', 'candy_g', 'candy_p', 'candy_b', 'candy_o', 'candy_v')[(i + int(y)) % 7]
            for t in (0, 45): m.b(x - 1.2, y + 2.6, z - .4, x + 1.2, y + 5, z + .4, c, {'x': 0, 'y': -math.degrees(a) + 90, 'z': t, 'origin': [x, y + 3.8, z]})
            m.b(x - .6, y + 3.2, z - .5, x + .6, y + 4.4, z + .5, 'china', {'x': 0, 'y': -math.degrees(a) + 90, 'z': 20, 'origin': [x, y + 3.8, z]})
    return m
prop('lollipop_stand', 'Lollipop Tree', lollies(), (3, 0, 3, 13, 22, 13))
def quills():
    m = table_(M('x'), 'pale', 'cloth_cream'); 
    for x, c in ((4, 'candy_p'), (8, 'china'), (12, 'mint')):
        m.cyl(x, 8, 1.5, 12.2, 17, 'glass')
        for i in range(4): a = i * 1.57 + x; tube(m, (x, 12.6, 8), (x + 1.8 * math.cos(a), 20, 8 + 1.8 * math.sin(a)), .4, 'china'); tube(m, (x + .9 * math.cos(a), 16.6, 8 + .9 * math.sin(a)), (x + 1.9 * math.cos(a), 20.6, 8 + 1.9 * math.sin(a)), 1.3, c, .3)
    return m
prop('sugar_quills', 'Glasses of Sugar Quills', quills(), (0, 0, 0, 16, 13, 16))
# ---------- jokes
def jokes(k):
    m = M('x')
    if k == 0:                                                              # dungbombs in an open crate
        for y in (0, 3.2, 6.4): [m.b(*q, 'spruce') for q in ((1, y, 1, 15, y + 2.6, 2), (1, y, 14, 15, y + 2.6, 15), (1, y, 2, 2, y + 2.6, 14), (14, y, 2, 15, y + 2.6, 14))]
        m.b(1.6, 0, 1.6, 14.4, 6.6, 14.4, 'straw'); [m.ball(x, 7.6 + (x + z) % 2, z, 1.9, 'cloth_olive') for x in (4, 8, 12) for z in (4, 8, 12)]; [tube(m, (x, 9 + (x + z) % 2, z), (x + .8, 11 + (x + z) % 2, z), .4, 'rope') for x in (4, 8, 12) for z in (4, 8, 12)]; m.b(4, 2, .6, 12, 6, 1, 'patch')
    if k == 1:                                                              # fanged frisbees on a peg board
        table_(m, 'wine', 'cloth_ochre')
        for i, c in enumerate(('candy_g', 'candy_v', 'candy_o')): m.cyl(8 + (i - 1) * .7, 8, 5, 12.3 + i * 1.5, 13.6 + i * 1.5, c, 3)
        for a in range(10): x, z = 8.7 + 5.3 * math.cos(a * .628), 8 + 5.3 * math.sin(a * .628); m.b(x - .4, 14.6, z - .4, x + .4, 16, z + .4, 'china', ('y', 45, (x, 15, z)))
        m.cyl(8.7, 8, 2.6, 16.5, 17, 'cloth_violet'); [m.b(x, 16.8, 6, x + 1, 17.5, 7, 'candy_y') for x in (7, 9.4)]
    if k == 2:                                                              # nose-biting teacups
        table_(m, 'wine', 'cloth_teal')
        for x, z, c in ((4.5, 5, 'china'), (11, 4.6, 'candy_p'), (8, 11, 'candy_b')):
            m.cyl(x, z, 2.9, 12.2, 12.7, c); m.cyl(x, z, 1.6, 12.7, 14, c); m.cyl(x, z, 2.2, 14, 16, c); m.cyl(x, z, 1.8, 15.6, 16.1, 'ink'); m.b(x + 2.1, 13.8, z - .3, x + 3.3, 15.6, z + .3, c); [m.b(x - 1.5 + i, 15.9, z - 2.3, x - 1 + i, 16.8, z - 1.8, 'china') for i in range(4)]
    if k == 3:                                                              # fireworks in an open chest
        m.b(1, 0, 3, 15, 7, 14, 'plumbox') if 0 else m.b(1, 0, 3, 15, 7, 14, 'cloth_plum'); m.b(.8, 6, 2.8, 15.2, 7.2, 14.2, 'gold'); m.b(1, 7, 13.4, 15, 15, 15, 'cloth_plum', ('x', 14, (8, 7, 14))); m.b(7, 3, 2.6, 9, 6, 3.2, 'gold')
        for i, c in enumerate(('candy_r', 'candy_b', 'candy_y', 'candy_g', 'candy_v', 'candy_o', 'candy_r')): x, z = 2.8 + i * 1.75, 6 + (i % 3) * 2.4; q = M('r'); q.cyl(x, z, .95, 6, 12 + i % 3, c); q.cyl(x, z, .6, 12 + i % 3, 13.4 + i % 3, 'gold'); q.b(x - .2, 1, z + .8, x + .2, 8, z + 1.2, 'pale'); q = moved(q, (0, 0, 0), ('z', (i - 3) * 5), (x, 6, z)); m.e += q.e; m.t.update(q.t)
    if k == 4:                                                              # jack in the box
        m.b(2, 0, 2, 14, 10, 14, 'cloth_y'); [m.b(*q, 'cloth_r') for q in ((1.7, 0, 1.7, 14.3, 1, 14.3), (1.7, 9.2, 1.7, 14.3, 10.2, 14.3))]; [m.b(5.5, 2.5, z, 10.5, 7.5, z + .3, 'candy_v', ('z', 45, (8, 5, z))) for z in (1.6, 14.1)]; m.b(2, 10, 13, 14, 21, 14, 'cloth_y', ('x', 12, (8, 10, 14))); tube(m, (14, 5, 8), (16.4, 5, 8), .8, 'brass'); tube(m, (16.2, 5, 8), (16.2, 8, 8), .8, 'brass')
        for i in range(6): m.cyl(8 + math.sin(i) * .8, 8, 2 - i * .1, 10 + i * 1.3, 10.6 + i * 1.3, 'steel')
        m.b(5.5, 17.6, 5.6, 10.5, 22, 10.4, 'china'); [m.b(x, 19.8, 5.3, x + 1, 20.9, 5.7, 'ink') for x in (6.4, 8.8)]; m.b(7.3, 18.8, 4.7, 8.7, 20, 5.7, 'candy_r'); m.b(6.3, 18.1, 5.3, 9.7, 18.6, 5.7, 'candy_r'); [tube(m, (8 + q * 1.5, 22, 8), (8 + q * 5, 25, 8), 2, ('candy_r', 'candy_g')[q > 0]) for q in (-1, 1)]; [m.b(8 + q * 5 - .8, 24.4, 7.2, 8 + q * 5 + .8, 26, 8.8, 'gold') for q in (-1, 1)]
    return m
prop('joke_goods', "Zonko's Wares", [jokes(i) for i in range(5)], (1, 0, 1, 15, 13, 15))
def jokeshelf(k):
    m = carcass('wine'); pal = (('candy_o', 'candy_y', 'candy_r'), ('candy_v', 'candy_b', 'candy_p'), ('candy_g', 'mint', 'candy_y'))[k]
    for y in (1, 9):
        x = 1.4
        for i in range(5):
            w = (2.2, 1.6, 2.6, 1.8, 2.4)[(i + k + y) % 5]; h = (4.6, 3, 5.4, 2.4, 3.8)[(i * 2 + k + y) % 5]; c = pal[(i + y) % 3]
            if x + w > 15: break
            t = (i + k + y) % 4
            if t == 0: m.b(x, y, 9, x + w, y + h, 13, c); m.b(x - .1, y + h * .4, 8.9, x + w + .1, y + h * .6, 13.1, 'gold')
            elif t == 1: m.cyl(x + w / 2, 11, w / 2, y, y + h, c); m.cyl(x + w / 2, 11, w / 2 + .15, y + h - .7, y + h, 'china')
            elif t == 2: m.ball(x + w / 2, y + w / 2, 11, w / 2, c); m.b(x + w / 2 - .2, y + w, 10.8, x + w / 2 + .2, y + w + 1.2, 11.2, 'rope')
            else: m.b(x, y, 9.4, x + w, y + h * .5, 12.6, c); m.b(x + .3, y + h * .5, 9.8, x + w - .3, y + h, 12.2, pal[(i + y + 1) % 3])
            x += w + .9
    return m
prop('joke_shelf', "Shelf of Jokes", [jokeshelf(i) for i in range(3)], (0, 0, 7, 16, 16, 16))
# ---------- robes
def garment(m, x, y, z, c, w=4.6, l=17, t='gold', turn=0):
    q = M('g'); d = 'drape_' + c; q.b(x - w * .5, y - 3, z - .9, x + w * .5, y, z + .9, d); q.b(x - w * .55, y - l * .55, z - 1.1, x + w * .55, y - 2.6, z + 1.1, d); q.b(x - w * .75, y - l, z - 1.4, x + w * .75, y - l * .5, z + 1.4, d); q.b(x - .35, y - l, z - 1.55, x + .35, y - .4, z - 1.2, t); [q.b(x + s * w * .5, y - l * .55, z - .8, x + s * (w * .5 + 1.5), y - .8, z + .8, d, ('z', s * 7, (x + s * w * .5, y - 1, z))) for s in (-1, 1)]; q.b(x - 1.1, y - .6, z - 1, x + 1.1, y + .7, z + 1, d)
    tube(q, (x - w * .45, y - .1, z), (x, y + 1.4, z), .4, 'pale'); tube(q, (x + w * .45, y - .1, z), (x, y + 1.4, z), .4, 'pale'); tube(q, (x, y + 1.2, z), (x, y + 2.6, z), .35, 'iron')
    if turn: q = moved(q, (0, 0, 0), ('y', turn), (x, y, z))
    m.e += q.e; m.t.update(q.t); return m
def rack(cs):
    m = M('x'); [m.b(x, 0, 7.2, x + 1.4, 25, 8.8, 'dark') for x in (-.2, 14.8)]; [m.b(x - .6, 0, 3, x + 2, 1.2, 13, 'dark') for x in (-.2, 14.8)]; tube(m, (0, 24, 8), (16, 24, 8), .9, 'brass')
    for i, c in enumerate(cs): garment(m, 2.6 + i * 2.75, 21.4, 8, c[0], 5, 17 - i % 2 * 1.2, c[1], 78 + i * 6 % 20)
    return m
prop('robe_rack', 'Rack of Robes', [rack((('black', 'cloth_r'), ('black', 'cloth_b'), ('black', 'cloth_g'), ('black', 'cloth_y'), ('black', 'silver'))), rack((('plum', 'gold'), ('violet', 'silver'), ('night', 'gold'), ('teal', 'silver'), ('forest', 'gold'))), rack((('brown', 'gold'), ('ochre', 'ink'), ('olive', 'gold'), ('grey', 'silver'), ('cream', 'bronze')))], (0, 0, 3, 16, 25, 13))
def folded(k):
    m = carcass('dark')
    for y in (1, 9):
        for i in range(3):
            n = (5, 3, 4, 2, 5, 4)[(i + k * 2 + (y > 1) * 3) % 6]
            for j in range(n): c = (('r', 'plum', 'saffron'), ('b', 'teal', 'night'), ('g', 'forest', 'olive'))[k][i] if j % 3 else ('cream', 'silver', 'ochre')[k]; m.b(1.3 + i * 4.8, y + j * 1.1, 8.6 + (j % 2) * .3, 5.5 + i * 4.8 - (j % 2) * .2, y + 1 + j * 1.1, 14, 'cloth_' + c)
    return m
prop('folded_cloaks', 'Shelf of Folded Cloaks', [folded(i) for i in range(3)], (0, 0, 7, 16, 16, 16))
def hat(m, x, y, z, c, band='gold', r=4.2, bent=12):
    m.cyl(x, z, r, y, y + .7, c, 3); m.cyl(x, z, r * .58, y + .6, y + 3, c, 3); m.cyl(x, z, r * .62, y + .6, y + 1.7, band, 3); q = M('h'); q.cyl(x, z, r * .44, y + 2.8, y + 5, c); q.cyl(x, z, r * .3, y + 4.8, y + 6.8, c); q.b(x - r * .14, y + 6.6, z - r * .14, x + r * .14, y + 9, z + r * .14, c, ('z', bent, (x, y + 6.6, z))); q = moved(q, (0, 0, 0), ('z', bent), (x, y + 2.6, z)); m.e += q.e; m.t.update(q.t); return m
def hats():
    m = M('x'); m.cyl(8, 8, 4.4, 0, 1.2, 'dark'); m.cyl(8, 8, .9, 1, 24, 'dark')
    for y, a, c, b in ((8, 20, 'cloth_violet', 'gold'), (11, 200, 'cloth_forest', 'silver'), (16, 110, 'cloth_black', 'cloth_r'), (17.5, 290, 'cloth_plum', 'gold')): g = math.radians(a); x, z = 8 + 4.6 * math.cos(g), 8 + 4.6 * math.sin(g); tube(m, (8, y - 1.5, 8), (x, y, z), .8, 'dark'); hat(m, x, y, z, c, b, 3.6)
    hat(m, 8, 24, 8, 'cloth_night', 'silver', 4, -10) if 0 else m.ball(8, 24.6, 8, 1.4, 'brass'); return m
prop('hat_stand', 'Stand of Pointed Hats', hats(), (3, 0, 3, 13, 25, 13))
def dummy():
    m = M('x'); [m.b(7, .4, 8, 9, 1.8, 14, 'dark', ('y', a, (8, 1, 8))) for a in (0, 120, 240)]; m.cyl(8, 8, .8, 1, 12, 'dark'); d = 'drape_violet'
    m.b(4.6, 12, 5.8, 11.4, 15, 10.2, 'cloth_cream'); m.b(5, 15, 6, 11, 19, 10, 'cloth_cream'); m.b(3.8, 18.6, 5.8, 12.2, 23, 10.2, 'cloth_cream'); m.cyl(8, 8, 1.3, 23, 25, 'cloth_cream'); m.ball(8, 25.6, 8, 1, 'dark'); m.b(3, 4, 9.6, 13, 23, 11.4, d); m.b(2.4, 4, 5.6, 4.2, 22.6, 11, d, ('z', 3, (4, 22, 8))); m.b(11.8, 4, 5.6, 13.6, 22.6, 11, d, ('z', -3, (12, 22, 8))); m.b(3.4, 22, 5.2, 12.6, 23.6, 11, 'cloth_silver'); m.b(7.2, 21.6, 4.8, 8.8, 23, 5.4, 'gold'); tube(m, (4, 21, 5.4), (12.4, 14, 5.4), .5, 'cloth_y'); return m
prop('tailors_dummy', "Tailor's Dummy", dummy(), (3, 0, 4, 13, 26, 12))
def socks():
    m = M('x'); [ringy(m, 8, 8, y, y + 1.6, 6.2 + y * .08, .8, 'straw' if i % 2 else 'rope') for i, y in enumerate((0, 1.7, 3.4, 5.1))]; m.cyl(8, 8, 5.6, 0, 4, 'straw')
    for i, c in enumerate(('candy_r', 'candy_b', 'candy_g', 'candy_y', 'cloth_violet', 'candy_o', 'cloth_teal')): a = i * .9; x, z = 8 + 3 * math.cos(a), 8 + 3 * math.sin(a); q = M('s'); q.b(x - 1, 5, z - .7, x + 1, 9.6 + i % 3, z + .7, c); q.b(x - 1.1, 8.6 + i % 3, z - .8, x + 1.1, 9.8 + i % 3, z + .8, 'china'); q.b(x - 1, 6.4, z - .75, x + 1, 7.2, z + .75, 'china'); q = moved(q, (0, 0, 0), {'x': 14 * math.sin(i), 'y': 50 * i, 'z': 18 * math.cos(i * 2)}, (x, 5, z)); m.e += q.e; m.t.update(q.t)
    return m
prop('sock_basket', 'Basket of Odd Socks', socks(), (2, 0, 2, 14, 9, 14), sound='grass')
# ---------- wands, quills, brooms
def wandshelf(k):
    m = carcass('ebony'); r = random.Random(k + 3)
    for y in (1, 9):
        x = 1
        while x < 14.4:
            n = r.randint(3, 6); w = r.choice((1.5, 1.7, 2)); 
            for j in range(n):
                if y + j * 1.15 + 1 < y + 6.8: m.b(x + r.random() * .2, y + j * 1.15, 8.2 + r.random(), x + w, y + 1.05 + j * 1.15, 14.4, r.choice(('cloth_plum', 'cloth_night', 'cloth_forest', 'cloth_brown', 'paper', 'cloth_grey', 'cloth_wine' if 0 else 'leather'))); 
            x += w + r.choice((.1, .2, .9))
    return m
prop('wand_boxes', 'Shelf of Wand Boxes', [wandshelf(i) for i in range(3)], (0, 0, 7, 16, 16, 16))
m = M('x'); m.b(3, 0, 4, 13, 2.4, 12, 'cloth_plum'); m.b(2.6, .6, 3.6, 13.4, 1.8, 12.4, 'cloth_plum'); [m.ball(x, 1.2, z, .9, 'gold') for x in (2.6, 13.4) for z in (3.6, 12.4)]; m.b(3.4, 2.3, 7.5, 12.6, 3, 8.2, 'walnut', ('y', 14, (8, 2, 8))); m.b(3, 2.2, 7.3, 6, 3.3, 8.4, 'ebony', ('y', 14, (8, 2, 8))); prop('wand_cushion', 'A Single Wand', m, (2, 0, 3, 14, 3, 13), sound='wool')
def broom(m, a, b, k=0):
    """A broom from the tip of the handle to the end of the twigs."""
    a, b = np.array(a, float), np.array(b, float); v = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); p = lambda t: a + v * L * t; w = ('walnut', 'ebony', 'cherry')[k % 3]; tube(m, a, p(.66), .9, w); tube(m, p(.62), p(.72), 1.6, 'gold' if k % 2 else 'silver'); tube(m, p(.7), p(.82), 2.6, 'bristle'); tube(m, p(.8), p(.94), 3.4, 'bristle'); tube(m, p(.92), b, 2.2, 'bristle')
    s = np.cross(v, [0, 0, 1] if abs(v[2]) < .8 else [0, 1, 0]); s /= np.linalg.norm(s); [tube(m, p(.72) + s * q, p(1.0 - .02 * i) + s * q * 2.6, .6, 'bristle') for i, q in enumerate((-1, -.4, .5, 1))]; return m
m = M('x'); m.b(0, 0, 5, 16, 1.2, 15, 'dark'); m.b(0, 20, 12.6, 16, 21.6, 14, 'dark'); [m.b(x, 0, 12.8, x + 1, 21, 13.8, 'dark') for x in (0, 15)]; [broom(m, (2.6 + i * 3.6, 30 - i % 2 * 2, 12.4), (2.8 + i * 3.6, 1.2, 8.4), i) for i in range(4)]; prop('broom_rack', 'Rack of Brooms', m, (0, 0, 5, 16, 22, 15))
m = broom(M('x'), (-13, 9, 11), (30, 7, 11), 1); [m.b(x, 4, 11.6, x + 1, 12, 16, 'iron') for x in (1, 14)]; [m.b(x, 5, 9.6, x + 1, 6.2, 13, 'iron') for x in (1, 14)]; prop('mounted_broom', 'Broom on a Wall', m, (0, 3, 9, 16, 12, 16), solid=False)
def quillshelf(k):
    m = carcass('spruce')
    if k == 0:
        for i in range(4): x = 2.4 + i * 3.7; m.cyl(x, 11, 1.2, 1, 3.4, ('gl_blue', 'gl_green', 'gl_red', 'gl_violet')[i]); m.cyl(x, 11, .6, 3.4, 4.4, 'ink'); m.cyl(x, 11, .8, 4.2, 4.8, 'pale'); m.cyl(x, 11, 1.1, 9, 11, 'china'); [tube(m, (x, 9.4, 11), (x + q * 1.2, 14.8, 11.4 - abs(q)), .9, ('feather', 'owl_tawny', 'candy_g', 'cloth_plum')[(i + q) % 4], .2) for q in (-1, 0, 1)]
    else:
        for y in (1, 9): [m.b(1.4 + (i % 4) * 3.5, y + (i // 4) * 1.7, 8.4, 4.5 + (i % 4) * 3.5, y + 1.5 + (i // 4) * 1.7, 14, ('paper', 'page', 'cloth_cream')[i % 3]) for i in range(10)]
    return m
prop('quill_shelf', 'Shelf of Ink and Parchment', [quillshelf(0), quillshelf(1)], (0, 0, 7, 16, 16, 16))
# ---------- the signs over the street: bracket and hook here, the thing itself hangs in its own model and swings (MovingProp)
def bracket():
    m = M('x'); m.b(6.6, 3, 15, 9.4, 17, 16, 'blackiron'); tube(m, (8, 15, 15.5), (8, 15, -16), 1, 'blackiron'); tube(m, (8, 4, 15.4), (8, 14.6, 4), .8, 'blackiron'); ringx = M('r'); ringz(ringx, 8, 11.6, 7.6, 8.4, 2.6, .7, 'blackiron', 10); q = moved(ringx, (0, 0, 2), ('y', 90)); m.e += q.e; m.t.update(q.t); [m.ball(8, y, z, 1, 'blackiron') for y, z in ((15, -15.4), (17.4, 15.4))]
    [tube(m, (8, 15, z), (8, 12.6, z), .5, 'iron') for z in (-10, 5)]; return m
def hang(m, zs=(-10, 5), y=10): [tube(m, (8, 13.2, z), (8, y, z), .5, 'iron') for z in zs]; return m
def body(k):
    """Hangs below y 13, middle at z -2.5, up to 24 wide and 26 high. Big shapes: they have to be read from twenty blocks."""
    m = M('x'); X, Z = 8, -2.5
    if k == 0:                                                              # jar with single sweets
        hang(m, y=9); m.cyl(X, Z, 9, -13, 2, 'glass', 3); m.cyl(X, Z, 7, 2, 5, 'glass', 3); m.cyl(X, Z, 7.8, 4.6, 7.6, 'brass', 3); m.ball(X, 9, Z, 2, 'brass'); m.cyl(X, Z, 9.3, -14, -12.6, 'brass', 3); r = random.Random(3); cs = ('candy_r', 'candy_y', 'candy_g', 'candy_p', 'candy_v', 'candy_b', 'candy_o')
        for i in range(34): a, q, y = r.random() * 6.28, 6.6 * math.sqrt(r.random()), -11.4 + (i // 9) * 3; x, z = X + q * math.cos(a), Z + q * math.sin(a); m.b(x - 1.4, y - 1.4, z - 1.4, x + 1.4, y + 1.4, z + 1.4, cs[i % 7], {'x': 30, 'y': 40 * i, 'z': 20, 'origin': [x, y, z]})
    if k == 1:                                                              # top hat upside up, rabbit looks out of the crown
        hang(m, y=8); q = M('h'); q.cyl(X, Z, 12, -13.4, -11.6, 'cloth_black', 3); q.cyl(X, Z, 7.4, -12, 3, 'cloth_black', 3); q.cyl(X, Z, 8.2, 2, 4, 'cloth_black', 3); q.cyl(X, Z, 7.7, -11.6, -8, 'cloth_violet', 3); q.cyl(X, Z, 6.6, 3.6, 4.2, 'ink', 3); m.e += q.e; m.t.update(q.t)
        m.b(X - 3, 3, Z - 3, X + 3, 9, Z + 3, 'china'); [m.b(X + s * 1.9 - 1, 8.6, Z - .7, X + s * 1.9 + 1, 15.6, Z + .7, 'china', ('z', -s * 12, (X + s * 1.9, 9, Z))) for s in (-1, 1)]; [m.b(X + s * 1.9 - .5, 9, Z - .9, X + s * 1.9 + .5, 14.6, Z + .9, 'candy_p', ('z', -s * 12, (X + s * 1.9, 9, Z))) for s in (-1, 1)]; [m.b(X - 3.2 * s - .2, 6, Z + q - .6, X - 3.2 * s + .2, 7.4, Z + q + .6, 'ink') for s in (-1, 1) for q in (-1.4, 1.4)]; [m.b(X + q - 1, 3.6, Z + s * 6 - 1.2, X + q + 1, 5.4, Z + s * 6 + 1.2, 'china') for q in (-2, 2) for s in (-1, 1)]
    if k == 2:                                                              # three crossed brooms, seen from the street along x
        hang(m, y=4); q = M('b'); broom(q, (X - 11, 8, Z), (X + 11, -15, Z), 0); broom(q, (X + 11, 8, Z + 1.6), (X - 11, -15, Z + 1.6), 1); broom(q, (X, 11, Z + 3.2), (X, -16, Z + 3.2), 2); q = moved(q, (0, 0, -1), None, (X, -3, Z), 1); q = moved(q, (0, 0, 0), ('y', 90), (X, -3, Z)); tube(q, (X, -6, Z), (X, -2, Z), 5, 'rope'); m.e += q.e; m.t.update(q.t)
    if k == 3:                                                              # teapot, steam comes from the block
        hang(m, y=6); m.cyl(X, Z, 7, -12, -9, 'candy_p', 3); m.cyl(X, Z, 9, -9.4, -3, 'candy_p', 3); m.cyl(X, Z, 7, -3.4, 0, 'candy_p', 3); m.cyl(X, Z, 5, -.4, 1.6, 'china', 3); m.ball(X, 3, Z, 1.8, 'gold'); m.cyl(X, Z, 9.3, -6.6, -5.4, 'gold', 3); tube(m, (X, -8, Z - 8), (X, -2, Z - 13), 3, 'candy_p'); tube(m, (X, -2.4, Z - 12.4), (X, 1.4, Z - 14), 2.2, 'candy_p')
        for a, b in (((-2, 8), (-1, 12)), ((-1, 12), (-5, 14)), ((-5, 14), (-9, 12)), ((-9, 12), (-10, 8))): tube(m, (X, a[0], Z + a[1]), (X, b[0], Z + b[1]), 1.7, 'gold')
    if k == 4:                                                              # sealed letter with wings
        hang(m, y=2); m.b(X - 1.6, -10, Z - 9, X + 1.6, 2, Z + 9, 'paper')
        for s in (-1, 1): tube(m, (X + s * 1.7, 1.6, Z - 8.6), (X + s * 1.7, -5, Z), .5, 'cloth_brown'); tube(m, (X + s * 1.7, 1.6, Z + 8.6), (X + s * 1.7, -5, Z), .5, 'cloth_brown'); q = M('s'); disc(q, X, -5, Z - .5, Z + .5, 2.6, 'candy_r', 4); q = moved(q, (s * 2, 0, 0), ('y', 90), (X, -5, Z)); m.e += q.e; m.t.update(q.t)
        for s in (-1, 1): [m.b(X - .8, -6 + i * 2.6, Z + s * 8.6, X + .8, -3.6 + i * 2.6, Z + s * (15 - i * .6), 'feather', ('x', -s * (24 + i * 14), (X, -5 + i * 2, Z + s * 8.6))) for i in range(4)]
    if k == 5:                                                              # robe on a hanger
        hang(m, y=9); q = M('g'); garment(q, X, 7, Z, 'violet', 9, 22, 'gold'); [q.b(X + s * 6.4 - 1.6, -5.6, Z - 1.4, X + s * 6.4 + 1.6, -4, Z + 1.4, 'gold', ('z', s * 7, (X + s * 4, 5, Z))) for s in (-1, 1)]; q.b(X - 7, -15.2, Z - 1.7, X + 7, -13.8, Z + 1.7, 'gold'); q = moved(q, (0, 0, 0), ('y', 90), (X, 0, Z)); m.e += q.e; m.t.update(q.t)
    if k == 6:                                                              # gear: turns by itself
        q = M('g'); ringz(q, X, -3, Z - 1.6, Z + 1.6, 9.5, 3, 'brass', 12); [q.b(X - 1.6, 4, Z - 1.6, X + 1.6, 9, Z + 1.6, 'brass', ('z', 30 * i, (X, -3, Z))) for i in range(12)]; [spoke(q, X, -3, Z - 1, Z + 1, 0, 7.4, 2, 'bronze', 60 * i) for i in range(6)]; disc(q, X, -3, Z - 2.2, Z + 2.2, 2.8, 'steel', 4); q = moved(q, (0, 0, 0), ('y', 90), (X, -3, Z)); m.e += q.e; m.t.update(q.t)
    if k == 7:                                                              # boar's head, carved
        hang(m, y=8); f = 'walnut'; m.b(X - 6, -8, Z - 2, X + 6, 5, Z + 9, f); m.b(X - 4.6, -7, Z - 8, X + 4.6, 1.6, Z, f); m.b(X - 3.4, -6.4, Z - 13, X + 3.4, -1, Z - 7, f); m.b(X - 3.8, -5.8, Z - 14.2, X + 3.8, -1, Z - 12.6, 'cherry'); [m.b(X + s * 1.6 - .7, -4.4, Z - 14.6, X + s * 1.6 + .7, -2.8, Z - 14, 'ink') for s in (-1, 1)]; [tube(m, (X + s * 3.6, -6, Z - 10), (X + s * 5.4, -1, Z - 12.4), 1.3, 'bone') for s in (-1, 1)]; [m.b(X + s * 6 - 1, 3, Z + 2, X + s * 6 + 1, 10, Z + 6.6, f, ('z', -s * 24, (X + s * 6, 4, Z + 4))) for s in (-1, 1)]; [m.b(X + s * 4.7 - .4, -1.4, Z - 3.8, X + s * 4.7 + .4, .6, Z - 2, 'candy_r') for s in (-1, 1)]; [m.b(X - .8, 5 - i * .6, Z + 8 - i * 3, X + .8, 8.6 - i, Z + 10 - i * 3, 'ebony', ('x', -20, (X, 5, Z + 8 - i * 3))) for i in range(4)]; m.b(X - 5, -12, Z + 3, X + 5, -7.6, Z + 8, f); [m.b(X - 7.5, -9 + i * 5, Z + 8.6, X + 7.5, -4.6 + i * 5, Z + 10.6, 'ebony') for i in range(3)]
    if k == 8:                                                              # quill dips into its ink
        hang(m, y=7); m.cyl(X, Z + 5, 4.6, -15, -9, 'gl_blue', 3); m.cyl(X, Z + 5, 4, -14.6, -10.4, 'ink'); m.cyl(X, Z + 5, 2.6, -9, -7, 'brass'); m.b(X - 7, 6, Z - 8, X + 7, 7, Z + 8, 'dark'); a, b = np.array((X, -10, Z + 5)), np.array((X, 5.4, Z - 10)); tube(m, a, b, .8, 'bone'); v = b - a
        for i in range(9): t = .3 + i * .078; c = a + v * t; w = 5.4 - abs(i - 5) * .6; tube(m, c, c + np.array((0, w * .9, w * .5)), 1.6, 'feather', .7); tube(m, c, c + np.array((0, -w * .2, -w * .9)), 1.6, 'feather', .7)
    return m
prop('shop_sign', 'Wrought Iron Sign', [bracket() for _ in range(9)], (6, 2, 0, 10, 16, 16), solid=False, sound='metal', kind='sign')
prop('shop_sign_body', 'Hanging Shop Sign', [body(i) for i in range(9)], (2, 0, 0, 14, 13, 14), solid=False, sound='metal')
# ---------- lettering over the shops
NAMES = {'ollivander': (['Ollivanders', 'Makers of Fine Wands since 382 B.C.'], '1c1714', 'd9b24c'), 'honeydukes': (['Honeydukes'], 'b65f77', 'fbeecb'), 'zonko': (["Zonko's Joke Shop"], '4f2f6e', 'f0b83a'), 'broomsticks': (['The Three Broomsticks'], '3d2413', 'f0cd72'), 'post': (['Owl Post Office'], '2c3d33', 'efe0b0'), 'gladrags': (['Gladrags Wizardwear'], '372052', 'd8d4e4'), 'hogshead': (["The Hog's Head"], '2b241e', 'a89672'), 'puddifoot': (["Madam Puddifoot's"], 'd58aa4', 'fff6ee'), 'scrivenshaft': (["Scrivenshaft's Quills"], '263a57', 'e9dfc2'), 'dervish': (['Dervish and Banges'], '3b3f43', 'd6a75c'), 'brooms': (['Spintwitches', 'brooms and sporting needs'], '3c4a2a', 'f1dca0'), 'scrolls': (['Tomes and Scrolls'], '4a1f22', 'e8cd94'), 'gringotts': (['Gringotts Bank'], 'd9d5ca', '8a6a1f')}
FASCIA = list(NAMES)
def plate(m, t, x0, x1, y0, y1, z0, z1, back, n=6):
    """A board with lettering on its front, in n pieces."""
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.b(a, y0, z0, b, y1, z1, back, north=t, uv={'north': [16 - 16 * (i + 1) / n, 0, 16 - 16 * i / n, 16]})
def fascia(n):
    l, bg, fg = NAMES[n]; lettered('txt_' + n, 128, 32, [(l[0], .62 if len(l) > 1 else .74)] + ([(l[1], .26)] if len(l) > 1 else []), bg, fg, fg); m = M('x'); plate(m, 'txt_' + n, -15.6, 31.6, 2.4, 13.6, 13.4, 16, 'dark'); m.b(-16, 13, 12.4, 32, 14.6, 16, 'dark'); m.b(-16, 1.6, 12.8, 32, 2.8, 16, 'dark'); [m.b(x, 1, 12.2, x + 1.6, 15, 16, 'gold') for x in (-16, 30.4)]; return m
prop('shop_fascia', 'Painted Shop Board', [fascia(n) for n in FASCIA], (0, 2, 12, 16, 15, 16), solid=False)
# ---------- tavern
def tankard(m, x, z, y=0, a=0):
    q = M('t'); q.cyl(x, z, 1.9, y, y + 4.6, 'oak_u'); [q.cyl(x, z, 2.05, y + h, y + h + .6, 'brass') for h in (.5, 3.4)]; q.cyl(x, z, 1.6, y + 4.3, y + 5.2, 'foam'); q.b(x - 2, y + 4.4, z - .8, x - .6, y + 5, z + .8, 'foam'); q.b(x + 1.8, y + 3.2, z - .4, x + 3.3, y + 3.9, z + .4, 'brass'); q.b(x + 2.8, y + 1, z - .4, x + 3.4, y + 3.9, z + .4, 'brass'); q.b(x + 1.8, y + .9, z - .4, x + 3.3, y + 1.5, z + .4, 'brass'); q = moved(q, (0, 0, 0), ('y', a), (x, y, z)); m.e += q.e; m.t.update(q.t); return m
def platter_(m, x, z, y=0): m.cyl(x, z, 2.8, y, y + .5, 'china'); m.b(x - 1.4, y + .5, z - 1, x + 1, y + 1.7, z + 1, 'crust', ('y', 25, (x, y, z))); m.b(x - .2, y + .5, z + .2, x + 1.8, y + 1.3, z + 1.6, 'ham', ('y', -20, (x, y, z))); return m
m0 = M('x'); tankard(m0, 8, 8, 0, 30); m1 = M('x'); tankard(m1, 4.6, 5, 0, 10); tankard(m1, 11, 6.4, 0, 200); platter_(m1, 7.4, 11.4); m2 = M('x'); tankard(m2, 4, 10, 0, 90); tankard(m2, 11.6, 11, 0, 300); m2.cyl(8, 5, 1.6, 0, .6, 'brass'); m2.cyl(8, 5, .7, .6, 3.6, 'wax'); m2.b(7.7, 3.6, 4.7, 8.3, 4.8, 5.3, 'flamecore', glow=15)
prop('butterbeer_mugs', 'Mugs of Butterbeer', [m0, m1, m2], (2, 0, 2, 14, 5, 14), light=6, solid=False)
def bottle(m, x, z, y, c, h=4.6, r=1.1): m.cyl(x, z, r, y, y + h * .62, c); m.cyl(x, z, r * .45, y + h * .6, y + h, c); m.cyl(x, z, r * .55, y + h - .1, y + h + .7, 'pale'); m.cyl(x, z, r + .05, y + h * .16, y + h * .42, 'paper'); return m
def barshelf(k):
    m = carcass('dark')
    for y in (1, 9):
        for i in range(5):
            x = 2 + i * 3; t = (i + k * 2 + (y > 1)) % 5
            if t == 4: continue
            if k == 2: tankard(m, x, 11, y, 60) if i % 2 == 0 and y == 1 else (m.cyl(x, 12, 1.4, y, y + 3.4, 'china') if y > 1 else None)
            else: bottle(m, x, 10.6 + i % 2, y, ('gl_green', 'gl_amber', 'gl_violet', 'gl_red', 'gl_blue')[(i + k + y) % 5], 4.4 + (i * 7 + k) % 3 * .7, 1.1 + (i % 3) * .15)
    return m
prop('bar_shelf', 'Shelf of Bottles', [barshelf(i) for i in range(3)], (0, 0, 7, 16, 16, 16))
m = M('x'); q = M('k'); cask(q, 5.4, 6.2, 14, 'oak_u', 'iron', 'oak'); q = moved(q, (0, 1, 0), ('x', 90), (8, 7, 8)); m.e += q.e; m.t.update(q.t); [m.b(2, 0, z, 14, 3, z + 2, 'dark') for z in (3, 11)]; tube(m, (8, 4, 1.4), (8, 4, -2), 1, 'brass'); tube(m, (8, 4, -1.6), (8, 2.4, -1.6), .8, 'brass'); tube(m, (6.8, 5.6, -.8), (9.2, 5.6, -.8), .7, 'brass'); m.b(7.7, 4, -1.2, 8.3, 5.6, -.5, 'brass'); prop('tapped_cask', 'Tapped Cask', m, (2, 0, 0, 14, 15, 16))
m = M('x'); m.b(0, 13, 7, 16, 16, 9, 'dark'); [tube(m, (x, 13, 8), (x, 11.6, 8), .4, 'iron') for x in (3, 8, 13)]; [tankard(m, x, 8, 6.6, 90 + x * 9) for x in (3, 8, 13)]; m.e = [e for e in m.e if not any(f['texture'] == '#foam' for f in e['faces'].values())]; [m.b(x, 12.4 - abs(4 - (x % 8)) * .3, 6, x + 1.8, 14, 7.2, ('leaf', 'leafdark')[x % 2], ('z', 30 * x, (x + 1, 13, 6.6))) for x in range(0, 15, 2)]; [m.b(x, 12, 5.8, x + .9, 12.9, 6.7, 'candy_r') for x in (2, 7, 12)]; prop('mug_beam', 'Beam with Mugs and Greens', m, (0, 6, 6, 16, 16, 10), solid=False)
def inntable(k):
    m = M('x')
    if k == 0: m.cyl(8, 8, 8.6, 11, 12.8, 'oak', 4); m.cyl(8, 8, 1.8, 2, 11, 'dark', 3); [m.b(6.8, 0, 8, 9.2, 2.2, 14, 'dark', ('y', 90 * i + 45, (8, 1, 8))) for i in range(4)]; tankard(m, 4.6, 6, 12.8, 40); m.cyl(9.6, 9, 1.3, 12.8, 13.3, 'brass'); m.cyl(9.6, 9, .6, 13.3, 16, 'wax'); m.b(9.3, 16, 8.7, 9.9, 17.1, 9.3, 'flamecore', glow=15)
    else:
        m.b(0, 11, 0, 16, 12.8, 16, 'oak_b')
        if k == 1: m.b(6.5, 0, 1, 9.5, 11, 3, 'dark') if 0 else None; m.b(3, 0, 3, 5, 11, 13, 'dark'); m.b(2.4, 0, 1.6, 5.6, 1.4, 14.4, 'dark'); tankard(m, 10, 4, 12.8, 20); platter_(m, 9, 11, 12.8)
        else: m.b(11, 0, 3, 13, 11, 13, 'dark'); m.b(10.4, 0, 1.6, 13.6, 1.4, 14.4, 'dark'); tankard(m, 4, 11, 12.8, 240); m.cyl(8, 5, 1.3, 12.8, 13.3, 'brass'); m.cyl(8, 5, .6, 13.3, 16, 'wax'); m.b(7.7, 16, 4.7, 8.3, 17.1, 5.3, 'flamecore', glow=15)
    return m
prop('inn_table', 'Inn Table', [inntable(i) for i in range(3)], (0, 0, 0, 16, 13, 16), light=8)
def innchair(k):
    m = M('x'); [m.b(x, 0, z, x + 1.6, 8, z + 1.6, 'dark') for x in (2.6, 11.8) for z in (2.6, 11.8)]; m.b(2, 8, 2, 14, 9.4, 14, 'oak'); m.b(3, 9.4, 3, 13, 10, 12.4, ('cloth_r', 'cloth_forest', 'leather')[k]) if k < 3 else None; [m.b(x, 9, 12.4, x + 1.6, 20, 14, 'dark', ('x', -5, (8, 9, 13))) for x in (2.4, 12)]; [m.b(x, 10, 12.8, x + .9, 18, 13.6, 'dark', ('x', -5, (8, 9, 13))) for x in (5.2, 7.5, 9.8)]; m.b(2, 17.6, 12.2, 14, 20.6, 14.2, 'oak', ('x', -5, (8, 9, 13))); [m.b(3, 3, z, 13, 3.9, z + .9, 'dark') for z in (3, 12.2)]; return m
prop('inn_chair', 'Inn Chair', [innchair(i) for i in range(3)] + [moved(innchair(3), (0, -1, 3), ('x', 90), (8, 8, 8))], (2, 0, 2, 14, 10, 14))
m = M('x'); m.cyl(8, 8, 4.6, 9.4, 11, 'oak', 3); [m.b(7.2, 0, 11, 8.8, 9.6, 12.6, 'dark', {'x': -7, 'y': 90 * i + 45, 'z': 0, 'origin': [8, 9, 8]}) for i in range(4)]; m.cyl(8, 8, 3.8, 4, 4.7, 'brass'); prop('bar_stool', 'Bar Stool', m, (3, 0, 3, 13, 11, 13))
def booth(side): m = M('x'); m.b(0, 0, 4, 16, 7, 15, 'dark_u'); m.b(0, 7, 3, 16, 9.4, 13, 'cloth_r'); m.b(0, 7, 12.6, 16, 23, 16, 'dark_u'); m.b(0, 10, 11.6, 16, 20, 13, 'cloth_r'); [m.b(x - .4, y, 11.2, x + .4, y + .8, 11.8, 'gold') for x in (4, 12) for y in (13, 17)]; m.b(0, 22.6, 12, 16, 24, 16, 'oak'); (m.b(0 if side < 0 else 14, 0, 2, 2 if side < 0 else 16, 26, 16, 'dark_u'), m.b(0 if side < 0 else 13.6, 26, 1.6, 2.4 if side < 0 else 16, 27, 16, 'oak')) if side else None; return m
prop('booth_bench', 'Booth Bench', [booth(s) for s in (-1, 0, 1)], (0, 0, 3, 16, 9, 16))
# ---------- owls and post
def owl(k, c, belly='feather', s=1.0):
    m = M('x'); m.b(5, 2, 5, 11, 9.6, 11.4, c); m.b(5.4, 2.4, 4.6, 10.6, 9, 5.4, belly); [m.b(8 + q * 3 - .7, 2.4, 6, 8 + q * 3 + .7, 9, 12.6, c, ('x', -9, (8, 9, 8))) for q in (-1, 1)]; m.b(6, 0, 10.4, 10, 3.6, 12.4, c, ('x', -24, (8, 3, 11))); [m.b(8 + q * 1.5 - .7, 0, 4.6, 8 + q * 1.5 + .7, 1, 7.4, 'candy_o') for q in (-1, 1)]; [m.b(8 + q * 1.5 - .5, .8, 6, 8 + q * 1.5 + .5, 2.4, 7.4, 'feather') for q in (-1, 1)]
    h = M('h'); h.b(4.6, 9.2, 4.6, 11.4, 14.6, 11, c); [(h.b(8 + q * 1.7 - 1.6, 10.6, 4.1, 8 + q * 1.7 + 1.6, 14, 4.8, belly), h.b(8 + q * 1.6 - .9, 11.5, 3.8, 8 + q * 1.6 + .9, 13.3, 4.3, 'eyeo' if k != 2 else c), h.b(8 + q * 1.6 - .45, 11.9, 3.6, 8 + q * 1.6 + .45, 12.9, 4, 'ink') if k != 2 else h.b(8 + q * 1.6 - .9, 12.2, 3.7, 8 + q * 1.6 + .9, 12.5, 4, 'ink'), h.b(8 + q * 2.6 - .6, 14.2, 5.4, 8 + q * 2.6 + .6, 16.4, 7.4, c, ('z', -q * 18, (8 + q * 2.6, 14, 6))) if c != 'owl_snow' and c != 'owl_barn' else None) for q in (-1, 1)]; h.b(7.4, 10.4, 3, 8.6, 11.8, 4.6, 'candy_y')
    h = moved(h, (0, 0, 0), ('y', (0, 38, -24, 70)[k]), (8, 9, 8)); m.e += h.e; m.t.update(h.t)
    if k == 3: [m.b(8 + q * 3, 6, 8, 8 + q * 13, 9.6, 9, c, ('z', q * 24, (8 + q * 3, 8, 8))) for q in (-1, 1)]; [m.b(8 + q * 6, 3.6, 8.2, 8 + q * 12, 7, 8.8, belly, ('z', q * 24, (8 + q * 3, 8, 8))) for q in (-1, 1)]
    return moved(m, (0, 0, 0), None, (8, 0, 8), s)
OWLS = [(0, 'owl_brown', 'owl_tawny', 1), (1, 'owl_snow', 'china', 1.12), (2, 'owl_tawny', 'feather', .8), (0, 'owl_barn', 'china', .9), (1, 'owl_grey', 'feather', 1.2), (2, 'owl_grey', 'china', .62), (3, 'owl_brown', 'owl_tawny', 1), (2, 'owl_barn', 'china', .9)]
prop('perched_owl', 'Resting Owl', [owl(*o) for o in OWLS], (4, 0, 4, 12, 14, 12), solid=False, sound='wool', kind='owl')
def perch(): m = M('x'); m.b(0, 2, 7, 16, 4, 9, 'bark'); [m.b(x, 3.9, 6.6, x + 1.2, 4.1, 8.4, 'china') for x in (2, 9, 13)]; [tube(m, (x, 4, 8), (x, 16, 8), .4, 'rope') for x in (1, 15)]; return m
prop('owl_perch', 'Hanging Perch', perch(), (0, 2, 7, 16, 4, 9), solid=False)
def holes(k):
    m = M('x'); m.b(0, 0, 14.8, 16, 16, 16, 'spruce'); c = ('cloth_r', 'cloth_b', 'cloth_y', 'cloth_g')[k]
    for i in range(4): m.b(i * 5.05, 0, 7, i * 5.05 + .8, 16, 15, 'spruce'); m.b(0, i * 5.05, 7, 16, i * 5.05 + .8, 15, 'spruce'); 
    m.b(0, 15.2, 6.6, 16, 16, 7.4, c); m.b(0, 0, 6.6, 16, .7, 7.4, c); r = random.Random(k)
    for i in range(3):
        for j in range(3):
            x, y = .9 + i * 5.05, .85 + j * 5.05; t = r.random()
            if t < .55: [m.b(x + .2 + q * .9, y, 7.6 + r.random(), x + .9 + q * .9, y + 2.8 + r.random(), 14, r.choice(('paper', 'page', 'cloth_cream', 'cloth_silver')), ('z', -6, (x, y, 10))) for q in range(r.randint(2, 4))]
            elif t < .85: m.b(x + .4, y, 8, x + 3.4, y + 2.4, 13, 'sack'); m.b(x + 1.7, y, 7.9, x + 2.1, y + 2.5, 13.1, c)
    return m
prop('post_pigeonholes', 'Pigeonholes', [holes(i) for i in range(4)], (0, 0, 7, 16, 16, 16))
def parcels(k):
    m = M('x')
    if k == 0: m.b(1, 0, 2, 11, 6, 13, 'sack', ('y', 8, (6, 0, 7))); m.b(5.4, 0, 1.9, 6.4, 6.2, 13.1, 'cloth_r', ('y', 8, (6, 0, 7))); m.b(3, 6, 4, 9, 10, 11, 'paper', ('y', -14, (6, 6, 7))); m.b(5.6, 6, 3.9, 6.4, 10.2, 11.1, 'rope', ('y', -14, (6, 6, 7))); m.b(11, 0, 9, 15.4, 4, 14.4, 'cloth_teal'); broom(m, (15, 24, 3), (13, 0, 5), 0)
    else: m.cyl(5, 9, 2.6, 0, .6, 'brass'); m.cyl(5, 9, .5, .6, 6, 'brass'); m.b(1, 6, 8.6, 9, 6.6, 9.4, 'brass'); m.cyl(2, 9, 1.8, 3.4, 3.9, 'brass'); m.cyl(8, 9, 1.8, 2.8, 3.3, 'brass'); m.b(7, 3.3, 8, 9, 3.7, 10, 'page'); m.b(11, 0, 3, 15, .5, 7, 'wine'); [m.b(11.4 + i * 1.3, .5, 4, 12.2 + i * 1.3, 3, 5.4, ('candy_r', 'candy_b', 'candy_g')[i]) for i in range(3)]; m.b(10.6, 0, 9, 15.4, .4, 14, 'page', ('y', 12, (13, 0, 11))); tube(m, (14, .4, 11), (15.4, 5, 13), .9, 'feather', .3)
    return m
prop('post_things', 'Parcels and Scales', [parcels(0), parcels(1)], (1, 0, 2, 15, 9, 14), solid=False)
m = M('x'); r = random.Random(2); [m.b(x, 0, z, x + r.choice((.8, 1.4)), .15, z + r.choice((.8, 1.6)), 'china') for x, z in [(r.random() * 14, r.random() * 14) for _ in range(9)]]; [m.b(x, .1, z, x + 3.4, .4, z + .9, 'owl_tawny' if i % 2 else 'feather', ('y', r.random() * 180, (x + 1.7, 0, z))) for i, (x, z) in enumerate([(1 + r.random() * 11, 1 + r.random() * 12) for _ in range(5)])]; prop('owl_litter', 'Feathers and Droppings', m, (0, 0, 0, 16, 1, 16), solid=False, sound='wool')
