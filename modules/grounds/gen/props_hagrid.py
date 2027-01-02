# Everything at Hagrid's is a size too large.
def rounddoor():
    """Two wide, four high with a round top. Look 0 shut, look 1 open (inwards, hinge on the right as you stand outside)."""
    def leaf():
        q = M('d'); [(q.b(-16 + i * 8, 0, 6, -8.3 + i * 8, 24, 9.4, 'oak_u' if i % 2 else 'spruce_u'), q.b(-16 + i * 8, 24, 6, -8.3 + i * 8, h, 9.4, 'oak_u' if i % 2 else 'spruce_u')) for i, h in enumerate((49, 59, 59, 49))]; [q.b(x0, y0, 6, x1, y1, 9.4, 'oak_u') for x0, x1, y0, y1 in ((-14, -8.3, 49, 53), (8, 14, 49, 53), (-11, -8.3, 53, 56), (8, 11, 53, 56))]
        for y in (10, 38): q.b(-15, y, 5, 14, y + 4, 10.4, 'blackiron'); [q.ball(x, y + 2, 5, 1, 'iron') for x in (-12, -4, 4, 11)]; q.ball(-15, y + 2, 5.4, 2.2, 'blackiron')
        qq = M('r'); ringz(qq, 10, 24, 3.4, 4.8, 4, 1.1, 'iron', 10); add(q, qq); q.b(8.6, 26, 4.4, 11.4, 29, 6.4, 'iron'); disc(q, -1, 46, 5.4, 10, 4.4, 'brass', 6); disc(q, -1, 46, 5, 10.4, 3.2, 'gl_amber', 6); return q
    return leaf()
_d = moved(rounddoor(), (0, 0, -6)); _o = moved(_d, (0, 0, 0), ('y', -94), (-16, 0, 3.4)); _c = [(x, y, 0) for y in range(4) for x in (-1, 0)]; _parts = []
for m_ in (_d, _o):                                                         # both looks sit in the same eight blocks, so the door can turn without moving any
    for c in _c:
        p_ = M('x'); f_ = lambda v: [v[0] - 16 * c[0], v[1] - 16 * c[1], v[2]]; p_.t = dict(m_.t); _parts.append(p_)
        for e in pieces(m_.e, 15):
            q_ = centre(e) // 16
            if (c[0] == -1 if m_ is _o else q_[0] == c[0]) and min(3, max(0, q_[1])) == c[1]: p_.e.append({**e, 'from': f_(e['from']), 'to': f_(e['to']), **({'rotation': {**e['rotation'], 'origin': f_(e['rotation']['origin'])}} if 'rotation' in e else {})})
big('hagrid_door', "Hagrid's Door", _d, kind='door'); P['hagrid_door'].update(n=16, mask=[octants(q, .1) for q in _parts[:8]] * 2, glow=[0] * 16, at=[v for k in (0, 1) for c in _c for v in (k, *c)]); BIG['hagrid_door'] = [[[*c, i + 8 * k] for i, c in enumerate(_c)] for k in (0, 1)]
[q.b(0, 0, 0, .02, .02, .02, 'dark') for q in _parts if not q.e]                                                      # a model may not be quite empty
for i, q in enumerate(_parts): write(q, f'hagrid_door_{i}')
states('hagrid_door', _parts, False); item('hagrid_door', T('g/hagrid_door_item'))
def bigchair(): m = M('x'); [m.b(x, 0, z, x + 5, 6, z + 5, 'dark') for x in (-10, 21) for z in (-8, 15)]; m.b(-11, 6, -9, 27, 13, 20, 'leather'); m.b(-5, 13, -10, 21, 18, 14, 'patch'); m.b(-9, 12, 13, 25, 40, 20, 'leather', ('x', 8, (8, 13, 17))); m.b(-6, 18, 9.6, 22, 36, 14, 'patch', ('x', 8, (8, 13, 17))); [(m.b(x, 12, -9, x + 8, 22, 16, 'leather'), m.b(x - .6, 21, -10.4, x + 8.6, 24.6, 15, 'leather')) for x in (-14, 22)]; m.b(-8, 32, 12, -2, 40, 22, 'leather', ('x', 8, (8, 13, 17))); m.b(18, 32, 12, 24, 40, 22, 'leather', ('x', 8, (8, 13, 17))); return m
big('hagrid_armchair', 'Enormous Armchair', bigchair(), sound='wool')
def bigbed(): m = M('x'); [m.b(x, 0, z, x + 5, h, z + 5, 'bark') for x in (-15, 26) for z, h in ((-29, 26), (40, 34))]; m.b(-13, 8, -27, 29, 13, 43, 'dark') if 0 else [m.b(-13, 8, z, 29, 13, z + 35, 'dark') for z in (-27, 8)]; [m.b(-12, 13, z, 28, 18, z + 34, 'cloth_cream') for z in (-26, 8)]; [m.b(-14.4, 11, z, 30.4, 19.6, z + 26, 'patch') for z in (-27, -1)]; m.b(-10, 17.6, 28, 7, 24, 40, 'sack', ('y', 4, (0, 18, 34))); m.b(9, 17.6, 28, 26, 23, 40, 'cloth_cream', ('y', -6, (18, 18, 34))); m.b(-12, 12, 41, 28, 32, 44, 'oak_u'); m.b(-12, 12, -29, 28, 22, -26, 'oak_u'); return m
big('hagrid_bed', 'Enormous Bed', bigbed(), sound='wool')
def bigtable():
    m = M('x'); [m.b(-16 + i * 12.2, 15, -14, -4.2 + i * 12.2, 19, 30, 'oak' if i % 2 else 'spruce') for i in range(4)]; [tube(m, (x, 15, z), (x + d, 0, z + e), 5, 'bark') for x, z, d, e in ((-10, -8, -3, -2), (25, -8, 3, -2), (-10, 24, -3, 2), (25, 24, 3, 2))]
    q = M('p'); tankard(q, 8, 8, 0, 200); add(m, moved(q, (-14, 19, -12), None, (8, 0, 8), 1.8)); q = M('p'); tankard(q, 8, 8, 0, 40); add(m, moved(q, (12, 19, 10), None, (8, 0, 8), 1.8)); m.cyl(8, 2, 9, 19, 20.4, 'china', 3); r = random.Random(3)
    for x, z, y in ((4, -1, 20.4), (11, -2, 20.4), (9, 5, 20.4), (3.4, 5, 20.4), (7.4, 1.6, 24)): m.ball(x, y + 2, z, 3, 'crust'); [m.b(x + a, y + 3.6, z + b, x + a + .9, y + 5, z + b + .9, 'choc') for a, b in ((-1, -1), (.6, .4))]
    m.b(20, 19, -10, 28, 21, 0, 'page', ('y', 20, (24, 19, -5))); m.cyl(-8, 22, 3, 19, 20, 'iron', 3); m.cyl(-8, 22, 1.8, 20, 27, 'wax'); m.b(-8.5, 27, 21.5, -7.5, 29, 22.5, 'flamecore', glow=15); return m
big('hagrid_table', 'Table with Rock Cakes', bigtable(), light=10)
m = M('x'); m.b(-14, 0, 12, -11, 30, 15, 'blackiron'); tube(m, (-12.5, 29, 13.4), (16, 29, 8), 1.8, 'blackiron'); tube(m, (-12.5, 18, 13.4), (0, 28.6, 11), 1.2, 'blackiron'); tube(m, (8, 29, 9.4), (8, 24, 9), .9, 'iron'); m.cyl(8, 9, 7.6, 7, 11, 'copper', 4); m.cyl(8, 9, 8.6, 11, 16, 'copper', 4); m.cyl(8, 9, 6.6, 16, 18.6, 'copper', 4); m.cyl(8, 9, 3, 18.6, 19.6, 'copper'); m.ball(8, 20.4, 9, 1.2, 'brass'); tube(m, (2, 17, 9), (4, 24, 9), 1, 'iron'); tube(m, (14, 17, 9), (12, 24, 9), 1, 'iron'); tube(m, (4, 24, 9), (12, 24, 9), 1, 'iron'); tube(m, (15, 12, 9), (21, 18, 9), 2.4, 'copper'); prop('copper_kettle', 'Great Copper Kettle', m, (0, 5, 1, 16, 20, 16), solid=False, sound='metal')
def rafters(k):
    m = M('x')
    if k == 0: 
        for x, L, r in ((4, 9, 3.2), (12, 13, 2.6)): tube(m, (x, 16, 8), (x, 16 - L * .5, 8), .6, 'rope'); m.cyl(x, 8, r * .6, 13 - L * .5, 16 - L * .5, 'bone'); m.cyl(x, 8, r, 5 - L * .4, 13.4 - L * .5, 'ham', 3); m.cyl(x, 8, r * .8, 2 - L * .4, 5.2 - L * .4, 'ham', 3)
    if k == 1: [(tube(m, (2 + i * 4, 16, 8), (2 + i * 4, 11, 8), .5, 'rope'), [tube(m, (2 + i * 4, 12, 8), (2 + i * 4 + 2.4 * math.cos(j), 1 + j % 3, 8 + 2.4 * math.sin(j)), .8, ('leafdark', 'dryleaf', 'heather', 'leaf')[i]) for j in range(7)]) for i in range(4)]
    if k == 2: [(tube(m, (3 + i * 5, 16, 8), (3 + i * 5, 10, 8), .5, 'rope'), m.ball(3 + i * 5, 8, 8, 2.2, 'crust'), m.ball(3 + i * 5, 4.6, 8, 2, 'cloth_cream')) for i in range(3)]
    return m
prop('rafter_stores', 'Hams and Herbs', [rafters(i) for i in range(3)], (1, 2, 4, 15, 16, 12), solid=False)
m = M('x'); tube(m, (-8, 4, 13), (24, 12, 13), 3, 'walnut'); tube(m, (16, 20, 12.6), (21, 11, 11), 1.8, 'steel'); tube(m, (21, 11, 11), (26, 2, 12.6), 1.8, 'steel'); tube(m, (16, 20, 12.6), (4, 7.6, 11.4), .4, 'rope'); tube(m, (26, 2, 12.6), (4, 7.6, 11.4), .4, 'rope'); tube(m, (2, 7, 11), (24, 12.6, 11), .9, 'pale'); m.b(-9, 1, 11.6, -5, 7, 14.4, 'walnut', ('z', 14, (-7, 4, 13))); [m.b(x, y, 14, x + 2, y + 2, 16, 'iron') for x, y in ((0, 4), (16, 8.4))]; prop('wall_crossbow', "Hagrid's Crossbow", m, (0, 2, 10, 16, 14, 16), solid=False)
m = M('x'); m.cyl(8, 8, 4.4, 0, 1, 'iron', 3); ringy(m, 8, 8, 1, 14, 4.2, .7, 'blackiron', 8); q = M('u'); tube(q, (8, 1, 8), (8, 26, 8), .8, 'walnut'); [q.cyl(8, 8, r, 5 + i * 3.4, 8.6 + i * 3.4, 'candy_p', 3) for i, r in enumerate((1.3, 2.2, 2.8, 2.9, 2))]; tube(q, (8, 26, 8), (10.6, 28.4, 8), 1.1, 'walnut'); tube(q, (10.6, 28.4, 8), (12.4, 25.6, 8), 1.1, 'walnut'); add(m, moved(q, (0, 0, 0), ('z', 7), (8, 0, 8))); prop('pink_umbrella', 'Pink Flowery Umbrella', m, (4, 0, 4, 12, 24, 12), sound='metal')
m = M('x'); [ringy(m, 8, 8, y, y + 2.2, 15 + y * .3, 2.4, 'straw' if i % 2 else 'rope', 14) for i, y in enumerate((0, 2, 4))]; m.cyl(8, 8, 13, 0, 3, 'patch', 4); tube(m, (4, 4, 6), (12, 4, 9), 1.6, 'bone'); [m.ball(x, 4, z, 1.5, 'bone') for x, z in ((4, 5), (3.4, 7), (12.6, 8), (12, 10))]; m.b(10, 2.6, 0, 18, 4, 7, 'cloth_grey', ('y', 24, (13, 3, 3))); prop('dog_basket', "Fang's Basket", m, (0, 0, 0, 16, 5, 16), solid=False, sound='grass')
def boots(): m = M('x'); [add(m, moved((lambda q: (q.b(4, 0, 2, 11, 2, 16, 'leather_d'), q.b(4.4, 2, 3, 10.6, 6.6, 15.6, 'leather'), q.b(4.6, 6, 8.6, 10.4, 16, 15.6, 'leather'), q.b(4.2, 15, 8.2, 10.8, 17, 16, 'leather_d'), q)[-1])(M('b')), d, ('y', a), (8, 0, 8))) for d, a in (((-5, 0, 0), 10), ((5, 0, -2), -24))]; return m
prop('giant_boots', "Hagrid's Boots", boots(), (0, 0, 2, 16, 10, 16), solid=False, sound='wool')
def pumpkin(s, a=0):
    m = M('x'); n = 9
    for i in range(n):
        for w, h, d in ((.36, .5, .96), (.3, .78, .82), (.24, .92, .6)): m.b(8 - w * s, s * .78 * (1 - h), 8, 8 + w * s, s * .78 * (1 + h), 8 + d * s, 'pumpkin', {'x': 0, 'y': 360 / n * i, 'z': 0, 'origin': [8, 0, 8]})
    m.cyl(8, 8, s * .5, s * .1, s * 1.4, 'pumpkin', 3); tube(m, (8, s * 1.4, 8), (8 + s * .14, s * 1.78, 8), s * .24, 'pumpstem'); tube(m, (8 + s * .14, s * 1.74, 8), (8 + s * .4, s * 1.9, 8 + s * .1), s * .16, 'pumpstem'); [tube(m, (8 + s * .2, s * 1.6, 8), (8 + s * math.cos(k) * .8, s * 1.32, 8 + s * math.sin(k) * .8), s * .07, 'pumpstem') for k in (1, 3.4)]; m.b(8 + s * .5, s * 1.3, 8 - s * .3, 8 + s * 1.2, s * 1.36, 8 + s * .4, 'leaf', ('z', -24, (8 + s * .5, s * 1.3, 8))); return m
prop('round_pumpkin', 'Round Pumpkin', [pumpkin(7), pumpkin(10), pumpkin(13)], (1, 0, 1, 15, 12, 15)); big('giant_pumpkin', 'Giant Pumpkin', [pumpkin(20), pumpkin(27)], grid=3)
def scarecrow():
    m = M('x'); m.b(7, 0, 7, 9, 31, 9, 'weather_u'); tube(m, (-10, 27, 8), (26, 28, 8), 1.8, 'weather'); m.b(2, 12, 5, 14, 29, 11, 'cloth_olive' if 0 else 'cloth_brown'); m.b(1.6, 10, 4.6, 14.4, 13, 11.4, 'straw'); m.b(7.4, 14, 4.6, 8.6, 27, 5.2, 'candy_r'); [(m.b(8 + s * 6, 24.6, 5.6, 8 + s * 16, 30, 10.4, 'cloth_brown', ('z', s * 2, (8, 27, 8))), [tube(m, (8 + s * 16, 27 + a, 8), (8 + s * 20, 26 + a * 2.4, 8 + a), .6, 'straw') for a in (-1, 0, 1)]) for s in (-1, 1)]; return m
def scarehead(): m = M('x'); m.b(3, 0, 3.4, 13, 9.4, 12.6, 'sack'); [m.b(8 + s * 2.2 - 1, 4.6, 3, 8 + s * 2.2 + 1, 6.6, 3.6, 'ink', ('z', 45, (8 + s * 2.2, 5.6, 3))) for s in (-1, 1)]; m.b(5, 2, 3, 11, 2.7, 3.6, 'ink'); [m.b(x, 1.4, 2.9, x + .5, 3.3, 3.5, 'ink') for x in (5.6, 7.6, 9.6)]; hat(m, 8, 9, 8, 'leather', 'rope', 8, 16); [tube(m, (x, .4, 4 + x % 3), (x + 1, -3, 3 + x % 3), .6, 'straw') for x in (4, 7, 10, 12)]; return m
b = scarecrow(); big('scarecrow', 'Scarecrow', join('x', b, moved(scarehead(), (0, 30, 0), ('z', 6), (8, 0, 8))), sound='grass')
def crop(k):
    m = M('x')
    if k == 0: m.ball(8, 5, 8, 4, 'leaf'); [m.b(8 - 3.4, 1, 8 + 2, 8 + 3.4, 8, 8 + 3, 'leaf', {'x': 24, 'y': 51.4 * i, 'z': 0, 'origin': [8, 1, 8]}) for i in range(7)]; [m.b(8 - 4.6, .4, 8 + 4, 8 + 4.6, 6, 8 + 5, 'leafdark', {'x': 46, 'y': 51.4 * i + 25, 'z': 0, 'origin': [8, 1, 8]}) for i in range(7)]
    if k == 1: [(m.cyl(x, z, 1.2, 0, 1.4, 'candy_o'), [tube(m, (x, 1.2, z), (x + 2.6 * math.cos(j * 1.25), 7 + j % 2, z + 2.6 * math.sin(j * 1.25)), .6, 'leaf') for j in range(5)]) for x, z in ((4, 4), (12, 5), (5, 12), (12, 12))]
    if k == 2: [(tube(m, (x, 0, 8), (x, 28, 8), 1, 'pale'), [m.b(x - 1.6 + (j % 2) * 1.4, 3 + j * 3.4, 6 + j % 3, x + .6 + (j % 2) * 1.4, 5.6 + j * 3.4, 8.4 + j % 3, 'leaf' if j % 3 else 'leafdark', ('y', 50 * j, (x, 3, 8))) for j in range(7)], [tube(m, (x + .9, 8 + j * 7, 7), (x + 1.1, 4 + j * 7, 6.6), .7, 'candy_g') for j in range(3)]) for x in (3, 12)]
    return m
prop('garden_row', 'Vegetable Row', [crop(i) for i in range(3)], (2, 0, 2, 14, 9, 14), solid=False, sound='grass')
