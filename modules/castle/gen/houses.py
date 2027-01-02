# The four common rooms, their dormitories and the ways to their doors.
COL = {GRYFF: 'red', HUFF: 'yellow', RAVEN: 'blue', SLYTH: 'green'}
def bed_bay(x, y, z, f, h, n):
    """Four-poster with its own rug, bedside table, trunk and robes. (x, z) is the foot, f points to the head."""
    dx, dz = DIRS[f]; rx, rz = DIRS[RIGHT[f]]; lx, lz = DIRS[LEFT[f]]
    if not all(floor_at(x + dx * j, y, z + dz * j) for j in (0, 1)): return False
    bed(x, y, z, f, COL[h]); hx, hz = x + dx, z + dz
    if floor_at(hx + rx, y, hz + rz): prop(hx + rx, y, hz + rz, 'spindly_table' if h == RAVEN else 'stool', OPP[f]); prop(hx + rx, y + 1, hz + rz, *(('candle_skull', OPP[f], 0), ('book_pile', OPP[f], n), ('desk_lamp', OPP[f], HN_[h] and {1: 1, 2: 2, 3: 0}[HN_[h]] or 3), ('flower_vase', OPP[f], n))[n % 4])
    if floor_at(x + lx, y, z + lz): put(x + lx, y, z + lz, 'hogwarts_saga:school_trunk[facing=%s]' % OPP[f])
    for i in (1, 2):
        if empty(x - dx * i, y, z - dz * i) and solid(x - dx * i, y - 1, z - dz * i): put(x - dx * i, y, z - dz * i, COL[h] + '_carpet')
    for k, (ox, oz) in enumerate(((lx, lz), (rx, rz))):
        X, Z = hx + ox, hz + oz
        if empty(X, y + 2, Z) and solid(X + dx, y + 2, Z + dz): (prop(X, y + 2, Z, 'robe_hook', OPP[f], HN_[h]) if k == 0 else portrait(X, y + 2, Z, OPP[f], n * 3))
    return True
def dormitory(cx, cz, r, y, h, angles, wood):
    for n, a in enumerate(angles):
        x, z = round(cx + r * cos(a)), round(cz + r * sin(a)); f = near_face(a); bed_bay(x, y, z, f, h, n)
    for a0, a1 in zip(angles, list(angles[1:]) + [angles[0] + 2 * pi]):       # a low carved screen between two bays
        m = (a0 + a1) / 2
        if a1 - a0 > 1.5: continue
        for q in (r + 1, r + 2, r + 3):
            x, z = round(cx + q * cos(m)), round(cz + q * sin(m))
            if floor_at(x, y, z): box(x, y, z, x, y + 1, z, wood + '_planks'); put(x, y + 2, z, wood + '_slab[type=bottom,waterlogged=false]')
def stair_rail(cx, cz, R, y0, sx, wood, face):
    """The stair to the dormitory: a closed, panelled side below and a rail on its inner edge."""
    d = dist(cx, cz); rel = ((ang(cx, cz) + P2) * -sx) % (2 * pi); q = np.round(np.clip((rel - .5) / 3.6, 0, 1) * 9 * 2) / 2
    for x, z in np.argwhere((d > R - 2.65) & (d <= R - 1.55) & (rel > .6) & (rel < 4.3)):
        X, Z = int(x) + X0, int(z) + Z0; h = float(q[x, z]); f = int(y0 + np.floor(h))
        if h < .5: continue
        for y in range(y0, f + (1 if h % 1 else 0)): put(X, y, Z, 'bookshelf' if h >= 5 and 0 < y - y0 < 4 and int(float(rel[x, z]) * 9.4) % 5 < 3 else face if (y - y0) % 4 else wood + '_planks')
        top = f + (1 if h % 1 else 0); put(X, top, Z, wood + '_fence') if empty(X, top, Z) else None
    for x, z in np.argwhere((d > R - 1.55) & (d <= R + .35) & (rel > 1.2) & (rel < 4.3)):       # nothing hollow behind the panels
        X, Z = int(x) + X0, int(z) + Z0; f = int(y0 + np.floor(float(q[x, z])))
        for y in range(y0, f - 1): put(X, y, Z, wood + '_planks') if empty(X, y, Z) else None
def screen(cx, cz, R, y, wood, face, trim):
    """Panelled wall round the head of the way up, with an arch to step through."""
    a0, dirn, s0, s1 = WAY[cx]; d, a = dist(cx, cz), ang(cx, cz); rel = ((a - a0) * dirn) % (2 * pi); r_in = R - 3.8; end = s1 + .30
    for x, z in np.argwhere(((d > r_in) & (d <= r_in + 1.05) & (rel > s0 - .30) & (rel < end + .05)) | ((d > r_in) & (d <= R + .35) & (np.abs(rel - s0 + .22) * d < .6)) | ((d > r_in) & (d <= R + .35) & (np.abs(rel - end) * d < .6))):
        X, Z = int(x) + X0, int(z) + Z0; door_ = abs(float(rel[x, z]) - end) * d[x, z] < .75 and r_in + 1.05 < d[x, z] <= R - .1
        if not (empty(X, y, Z) or empty(X, y + 1, Z) or door_): continue
        for j in range(5):
            if door_ and j < 3: (put(X, y + j, Z, 'air') if not empty(X, y + j, Z) else None); put(X, y - 1, Z, wood + '_planks'); continue
            put(X, y + j, Z, trim if j in (0, 4) or door_ else face)
        put(X, y + 5, Z, wood + '_slab[type=bottom,waterlogged=false]')
def windows_of(cx, cz, R, n, y0, y1, look):
    """Warm curtains beside every lancet of a round room."""
    for i in range(n):
        a = i / n * 2 * pi; f = near_face(a); x, z = round(cx + (R - .1) * cos(a)), round(cz + (R - .1) * sin(a)); dx, dz = DIRS[f]
        if empty(x, y1, z) and not empty(x + dx, y1, z + dz): prop(x, y1, z, 'window_curtain', OPP[f], look)

# ---------- Gryffindor Tower: round and crowded, a sunken circle before a big fire, low warm lamps under dark beams
def gryffindor():
    cx, cz, y, R = 70, -60, 111, 12; LAMP['v'] = 2; d = dist(cx, cz)
    fl = disc(cx, cz, 12); L = A[:, y - 1 - Y0, :]; L[fl & (L > 1)] = S('dark_oak_planks'); L[fl & (L > 1) & (d > 8.2) & (d < 9.3)] = S('mangrove_planks'); C_ = A[:, 119 - Y0, :]; C_[fl & (C_ > 1)] = S('dark_oak_planks')
    lining(cx, cz, 12, 111, 118, lambda y, a, x, z: 'dark_oak_planks' if y < 113 else 'mangrove_planks' if y == 113 else 'stripped_dark_oak_log[axis=y]' if int(a / (2 * pi) * 40) % 4 == 0 or y == 118 else 'red_terracotta' if y == 117 else 'red_wool')
    for x in range(58, 83):                                          # beams under the ceiling
        for z in (-66, -60, -54): put(x, 118, z, axis('stripped_dark_oak_log', 'x')) if empty(x, 118, z) else None
    stair_rail(cx, cz, R, y, 1, 'dark_oak', 'spruce_planks'); screen(cx, cz, R, y, 'dark_oak', 'spruce_planks', 'stripped_dark_oak_log[axis=y]')
    hearth(70, 111, -71, 'south', 'brick', 'bricks', 2, 4)
    fire = dist(70, -66); m = (fire <= 3.9) & (A[:, 111 - Y0, :] < 2) & (GZ > -71); fillm(m, 110, 110, 'air'); fillm(m, 109, 109, 'mangrove_planks'); fillm(m & (fire > 3.1), 110, 110, slab('dark_oak'))      # one step down
    fillm(m & (fire <= 3.1), 109, 109, 'red_wool'); fillm(m & (fire <= 3.1) & (fire > 2.2), 109, 109, 'orange_wool'); fillm(m & (fire <= 1.2), 109, 109, 'yellow_wool')
    for x in range(68, 73): put(x, 110, -70, 'bricks')
    for z in (-67, -66, -65): prop(67, 110, z, 'sofa_gryffindor', 'east', z + 67); prop(73, 110, z, 'sofa_gryffindor', 'west', -65 - z)
    for x in (69, 71): prop(x, 110, -63, 'armchair_gryffindor', 'north')
    prop(70, 110, -65, 'round_table', 'north', 0); prop(70, 111, -65, 'tea_set')
    for x, f in ((66, 'south'), (74, 'south')): prop(x, 111, -70, 'armchair_gryffindor', f) if floor_at(x, 111, -70) else None
    table2(64, -58, 3, 111, 'z', 0, lamp_things(3, 1), sv=0); table2(67, -54, 4, 111, 'x', 0, lamp_things(1, 4), sv=0); table2(74, -58, 3, 111, 'z', 0, lamp_things(3, 7), sv=0)
    prop(63, 111, -65, 'round_table', 'north', 0); prop(63, 112, -65, 'chess_board'); prop(62, 111, -65, 'armchair_gryffindor', 'east'); prop(64, 111, -65, 'armchair_gryffindor', 'west')
    for x, z, f in ((62, -62, 'east'), (77, -56, 'west'), (64, -68, 'south'), (76, -69, 'south')): put(x, 111, z, 'hogwarts_saga:school_trunk[facing=%s]' % f) if floor_at(x, 111, z) else None
    for x, z, f in ((77, -60, 'west'), (62, -60, 'east')): (prop(x, 112, z, 'notice_board', f, 0) if f == 'west' and empty(x, 112, z) and solid(x + 1, 112, z) else tapestry(x, 113, z, f, 0))
    for z in (-57, -63): tapestry(61, 113, z, 'east', 5); tapestry(77, 114, z, 'west', 5)
    rug6(70, -58, 111, 0)
    for x in (66, 74): shelves(x, -71, x, -71, 111, 4, x) if empty(x, 111, -71) else None
    for x, z in ((66, -57), (74, -57), (70, -53), (63, -65), (77, -64), (70, -60)): hang(x, 115, z, 118) if empty(x, 115, z) and empty(x, 114, z) else None
    crest(68, 117, -71, 'south', GRYFF); crest(72, 117, -71, 'south', GRYFF); round_wall(cx, cz, 12, (114, 116), 5, 3); windows_of(cx, cz, 12, 10, 111, 115, 2)
    round_wall(cx, cz, 8.6, (112, 114), 31, 3)
    # dormitory: six bays round an iron stove
    lining(cx, cz, 12, 120, 127, lambda y, a, x, z: 'dark_oak_planks' if y < 122 or y == 127 else 'red_terracotta' if int(a / (2 * pi) * 40) % 4 else 'stripped_dark_oak_log[axis=y]')
    dormitory(cx, cz, 9, 120, GRYFF, [1.35, 2.0, 2.75, 3.5, 4.25, 5.0], 'dark_oak'); prop(70, 120, -62, 'round_stove', 'south'); put(70, 121, -62, 'barrier'); [prop(70 + i, 120, -62 + j, 'armchair_gryffindor', f) for i, j, f in ((-3, 0, 'east'), (3, 0, 'west'))]
    for y_ in range(122, 130): put(70, y_, -62, 'polished_blackstone_wall') if empty(70, y_, -62) else None
    prop(70, 120, -57, 'lion_rug', 'south', 0); mark('castle.mover.lion', (70, 120, -57)); hang(66, 125, -60, 128); hang(74, 125, -60, 128); round_wall(cx, cz, 12, (124,), 9, 4)
    LAMP['v'] = 3

# ---------- Ravenclaw Tower: airy, blue and bronze; the heavens turn over the middle, desks stand round the edge, seats between books under the windows
def ravenclaw():
    cx, cz, y, R = -70, -60, 111, 11; LAMP['v'] = 0; d, a = dist(cx, cz), ang(cx, cz); L = A[:, 110 - Y0, :]; fl = disc(cx, cz, 11)
    L[fl & (L > 1)] = S('birch_planks'); m_ = fl & (L > 1) & (d > 4.6) & (d < 6.4); L[m_] = S('calcite'); L[fl & (L > 1) & (d >= 6.4) & (d < 7.3)] = S('blue_terracotta')
    lining(cx, cz, 11, 111, 118, lambda y, a, x, z: 'polished_andesite' if y < 113 else 'waxed_exposed_cut_copper' if y in (113, 118) else 'blue_wool' if int(a / (2 * pi) * 30) % 3 == 1 else 'calcite')
    lining(cx, cz, 11, 120, 133, lambda y, a, x, z: 'birch_planks' if y < 122 else 'waxed_exposed_cut_copper' if y in (122, 128) else 'light_blue_terracotta' if int(a / (2 * pi) * 30) % 3 else 'calcite')
    for x, z in np.argwhere(fl & (A[:, 119 - Y0, :] > 1)):
        n = float(noise(66, int(x), int(z))); r = d[x, z]; prop(int(x) + X0, 119, int(z) + Z0, 'night_ceiling', 'north', 0 if n < .35 else 1 if n < .6 else 2 if n < .8 else 3 if n < .93 else 4)
    stair_rail(cx, cz, R, y, -1, 'birch', 'calcite'); screen(cx, cz, R, y, 'birch', 'calcite', 'stripped_birch_log[axis=y]')
    hearth(-70, 111, -70, 'south', 'stone_brick', 'calcite', 1, 4)
    mark('castle.mover.orrery', (-70, 115, -60)); box(-70, 117, -60, -70, 118, -60, 'iron_chain[axis=y,waterlogged=false]')
    for i in range(14):                                               # bookcases between the windows, soft seats under them
        b = 3.55 + i * .2; f = near_face(b); x, z = round(cx + 10.3 * cos(b)), round(cz + 10.3 * sin(b))
        if not floor_at(x, y, z) or abs(x + 70) < 3: continue
        if i % 3 == 0: shelves(x, z, x, z, y, 5, i)
        else: prop(x, y, z, 'sofa_ravenclaw', OPP[f], 1)
    for b in (4.05, 5.35, 5.85, 2.55, 2.05, 1.5, 1.0, .45):                # writing desks round the edge, their backs to the room
        x, z = round(cx + 7.2 * cos(b)), round(cz + 7.2 * sin(b)); f = near_face(b); dx, dz = DIRS[f]
        if floor_at(x, y, z) and floor_at(x - dx, y, z - dz): prop(x, y, z, 'school_desk', OPP[f], rnd(x, z)); prop(x - dx, y, z - dz, 'chair', f, 2)
    for x, z, v in ((-73, -65, 0), (-67, -65, 1)): prop(x, 111, z, 'armchair_ravenclaw', 'east' if x < -70 else 'west')
    prop(-70, 111, -66, 'round_table', 'north', 2); prop(-70, 112, -66, 'crystal_ball'); rug6(-70, -60, 111, 2)
    x, z = (-64, -66); statue3(x, 111, z, 'south', 2) if floor_at(x, 111, z) else None
    for x, z, f in ((-77, -64, 'west'), (-64, -56, 'east')): prop(x, 111, z, 'telescope', f) if floor_at(x, 111, z) else None
    prop(-75, 111, -56, 'round_table', 'north', 2); prop(-75, 112, -56, 'globe'); prop(-74, 111, -56, 'chair', 'west', 2)
    for i, a_, x, z in around(cx, cz, 6.6, 6, .3): hang(x, 115, z, 119) if empty(x, 114, z) else None
    round_wall(cx, cz, 7.6, (112, 114), 33, 3)
    crest(-72, 117, -70, 'south', RAVEN); crest(-68, 117, -70, 'south', RAVEN); round_wall(cx, cz, 11, (115,), 2, 4); windows_of(cx, cz, 11, 10, 111, 116, 3)
    prop(-63, 112, -60, 'notice_board', 'west', 2) if empty(-63, 112, -60) and solid(-62, 112, -60) else None; tapestry(-63, 113, -57, 'west', 1)
    for y in range(133, 144):                                   # a night sky in the cone above the beds
        L2, lo = A[:, y - Y0, :], A[:, y - 1 - Y0, :]; q = disc(cx, cz, 12) & (L2 > 1) & (lo == 1)
        for x, z in np.argwhere(q): n = float(noise(63, int(x), int(z), y)); prop(int(x) + X0, y, int(z) + Z0, 'night_ceiling', 'north', int(n * 4.99))
    L = A[:, 119 - Y0, :]
    dormitory(cx, cz, 8, 120, RAVEN, [pi - 1.35, pi - 2.0, pi - 2.75, pi - 3.5, pi - 4.25, pi - 5.0], 'birch'); rug6(-70, -58, 120, 2); prop(-70, 120, -62, 'round_stove', 'south'); put(-70, 121, -62, 'barrier')
    for y_ in range(122, 134): put(-70, y_, -62, 'polished_blackstone_wall') if empty(-70, y_, -62) else None
    hang(-66, 126, -60, 138); hang(-74, 126, -60, 138); round_wall(cx, cz, 11, (124,), 7, 4); LAMP['v'] = 3
    for x in range(cx - 11, cx + 12):                            # the ceiling of stars below is the floor here: a carpet covers it
        for z in range(cz - 11, cz + 12):
            if get(x, 119, z).find('night_ceiling') >= 0 and empty(x, 120, z): put(x, 120, z, 'light_gray_carpet' if 8 < ((x - cx) ** 2 + (z - cz) ** 2) ** .5 < 9.2 else 'blue_carpet')

# ---------- Slytherin dungeon: long and low, dark ribs and green lamps; the whole west wall looks into the lake
def lake_tank(x0, x1, z0, z1, y0, y1):
    """Water with rocks, weed and fish behind a window in the east. Dark towards the back; its lamps are hidden over the window and behind the rocks."""
    n = x1 - x0; box(x0 - 1, y0 - 2, z0 - 1, x1, y1 + 1, z1 + 1, 'deepslate_tiles')
    for x in range(x0 - 1, x1 + 1):
        t = (x1 - x) / n; b = 'dark_prismarine' if t < .5 else 'prismarine_bricks' if t < .8 else 'prismarine'
        for z in (z0 - 1, z1 + 1): box(x, y0, z, x, y1, z, b)
        box(x, y1 + 1, z0, x, y1 + 1, z1, b)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            back = (x1 - x) / n; side = max(0, abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + 3) / 3; r = float(smooth(61, x * 1.0, z * 1.0, 3)); h = int(max(0, (back * 3.4 + side * 2.2) * r * 1.5 - .4 + (r > .62) * 1.5)); h = min(h, y1 - y0 - 1) if x < x1 else min(h, 1)
            box(x, y0, z, x, y1, z, 'water[level=0]'); put(x, y0 - 1, z, ('gravel', 'mossy_cobblestone', 'clay', 'deepslate_tiles')[int(float(noise(62, x, z)) * 4)])
            for j in range(h): put(x, y0 + j, z, ('mossy_cobblestone', 'cobbled_deepslate', 'deepslate[axis=y]', 'tuff', 'prismarine')[int(float(noise(63, x // 2, y0 + j, z // 2)) * 5)])
            k = float(noise(64, x, z)); top = y0 + h
            if top < y1 - 1 and k < .42 and x < x1:
                if k < .16:
                    H_ = min(y1 - 1, top + 2 + int(k * 25)); [put(x, q, z, 'kelp_plant') for q in range(top, H_)]; put(x, H_, z, 'kelp[age=25]')
                elif k < .24 and top + 1 < y1: put(x, top, z, 'tall_seagrass[half=lower]'); put(x, top + 1, z, 'tall_seagrass[half=upper]')
                elif k < .42: put(x, top, z, 'seagrass')
    for z in range(z0, z1 + 1, 2):                                       # lamps nobody sees, through the whole depth of the water
        for x in range(x1, x0 - 1, -2):
            for y in range(y1, y0 + 1, -3): put(x, y, z, 'light[level=%d,waterlogged=true]' % (14 if x == x1 or x < x0 + 3 else 12)) if 'water[' in get(x, y, z) else None
    box(x0 - 1, y0, z0, x0 - 1, y1, z1, 'prismarine')
    for z in range(z0 + 1, z1, 4): box(x0 - 1, y0 + 2, z, x0 - 1, y1 - 2, z + 1, 'sea_lantern')
    mid = (z0 + z1) // 2; put(x1 - 3, y0, z1 - 1, 'light[level=10,waterlogged=true]'); put(x1 - 3, y0, z0 + 1, 'light[level=10,waterlogged=true]')
    if n > 8:                                                         # a drowned arch, and a long dark shape that sometimes comes close
        ax = x1 - 7
        for z in (mid - 3, mid + 2): box(ax, y0, z, ax, y0 + 4, z, 'mossy_stone_bricks'); put(ax, y0 + 4, z, 'chiseled_stone_bricks')
        for z in range(mid - 2, mid + 2): put(ax, y0 + 5, z, 'mossy_stone_bricks') if z != mid else None
        for i, kind in enumerate(('squid', 'cod', 'cod', 'salmon', 'cod', 'salmon')): entity(x1 - (8.5 if i == 0 else 2.5 + i), y0 + 3.5 + i % 2, mid - 4 + i * 1.6, {'id': 'minecraft:' + kind, 'PersistenceRequired': N.Byte(1), 'Invulnerable': N.Byte(1)})
def lake_window(x, zs, y0, y1, rib='polished_blackstone_bricks'):
    """Bays of three green panes between carved dark ribs; zs are the ribs."""
    for a, b in zip(zs, zs[1:]):
        for z in range(a + 1, b):
            for y in range(y0, y1 + 1):
                if y == y1 and z in (a + 1, b - 1): put(x, y, z, stairs('polished_blackstone_brick', 'north' if z == a + 1 else 'south', 'top'))
                else: prop(x, y, z, 'leaded_window', 'east', 2)
    for z in zs: box(x, y0 - 1, z, x, y1 + 1, z, rib); put(x + 1, y0 - 1, z, 'chiseled_polished_blackstone'); box(x + 1, y0, z, x + 1, y1 - 1, z, 'polished_blackstone_brick_wall'); prop(x + 1, y1, z, 'serpent_head', 'east')
def slytherin():
    LAMP['v'] = 1; lake_tank(-98, -86, -9, 9, 66, 73); box(-85, 66, -10, -85, 73, 10, 'polished_blackstone_bricks'); lake_window(-85, (-9, -5, -1, 3, 7), 67, 72)
    box(-85, 66, 8, -85, 73, 10, 'polished_blackstone_bricks')
    for x in range(-82, -59, 5):                                      # ribs of carved black stone with a pointed spring
        for z, f in ((-10, 'south'), (10, 'north')):
            s = 1 if z < 0 else -1; box(x, 66, z, x, 72, z, 'polished_blackstone_bricks'); put(x, 72, z + s, stairs('polished_blackstone_brick', OPP[f], 'top')); put(x, 66, z, 'chiseled_polished_blackstone')
            prop(x, 70, z + s, 'wall_sconce', f, 2) if empty(x, 70, z + s) else None
        for z in range(-10, 11): put(x, 73, z, 'polished_blackstone_bricks') if empty(x, 73, z) else None
        for z in (-9, 9): put(x, 73, z, 'chiseled_polished_blackstone')
    for x in range(-83, -58):
        for z in range(-2, 3): setp(x, 66, z, 'serpent_runner', 'north' if z < 2 else 'south', 1 if abs(z) == 2 else 0)
    hearth(-70, 66, -10, 'south', 'polished_blackstone_brick', 'polished_blackstone_bricks', 2, 4)
    for s in (-1, 1): prop(-70 + 4 * s, 66, -9, 'stone_bust', 'south', 1); prop(-70 + s * 3, 71, -9, 'serpent_head', 'south')
    for z in (-7, -6, -5): prop(-73, 66, z, 'sofa_slytherin', 'east', z + 7); prop(-67, 66, z, 'sofa_slytherin', 'west', -5 - z)
    for x in (-71, -69): prop(x, 66, -4, 'armchair_slytherin', 'north')
    for cx_, cz_ in ((-79, -6), (-62, -6)):                            # low tables with green lamps
        prop(cx_, 66, cz_, 'round_table', 'north', 3); prop(cx_, 67, cz_, 'desk_lamp', 'south', 0); prop(cx_ - 1, 66, cz_, 'armchair_slytherin', 'east'); prop(cx_ + 1, 66, cz_, 'armchair_slytherin', 'west')
    for x0 in (-82, -69): table2(x0, 5, 4, 66, 'x', 3, lamp_things(0, x0), 'chair', sv=3)
    for z in (-4, 4): prop(-82, 66, z, 'sofa_slytherin', 'west', 0 if z < 0 else 2); prop(-82, 66, z + 1, 'sofa_slytherin', 'west', 1); prop(-82, 66, z - 1, 'sofa_slytherin', 'west', 1)
    for x, z in ((-64, -9), (-77, -9), (-60, 8)): prop(x, 66, z, 'glass_cabinet', 'south' if z < 0 else 'north', 1); put(x, 67, z, 'barrier')
    for x in (-77, -67, -62): hang(x, 70, -3, 73); hang(x, 70, 3, 73)
    chandelier(-72, 70, 0, 73, 2, 3)
    for x in (-79, -74, -69, -64):                                    # silver chains in loops under the ceiling
        for z in (-8, 8): [put(x + q, 72, z, 'iron_chain[axis=x,waterlogged=false]') for q in (-1, 0, 1) if empty(x + q, 72, z)]
    for x, z, f in ((-79, -10, 'south'), (-64, -10, 'south'), (-79, 10, 'north'), (-67, 10, 'north')): tapestry(x, 69, z, f, 2)
    for x, z, f in ((-62, -10, 'south'), (-76, 10, 'north'), (-65, 10, 'north'), (-61, 10, 'north')): portrait(x, 69, z, f, x) if empty(x, 69, z) else None
    for z in (2, 6):                                                  # the door between two serpents
        box(-58, 66, z, -58, 70, z, 'dark_prismarine'); prop(-59, 70, z, 'serpent_head', 'west'); [put(-59, y, z, 'prismarine_wall') for y in range(66, 70)]
    box(-58, 70, 3, -58, 71, 5, 'dark_prismarine')
    # dormitory: five bays under stone arches with a second, smaller window into the lake
    lake_tank(-91, -86, 14, 23, 67, 70); box(-85, 66, 13, -85, 71, 24, 'polished_blackstone_bricks'); lake_window(-85, (14, 18, 22), 67, 70)
    for i, x in enumerate(range(-82, -62, 4)):
        bed_bay(x, 66, 22, 'south', SLYTH, i)
        if i: box(x - 2, 66, 23, x - 2, 70, 24, 'polished_blackstone_bricks'); box(x - 2, 66, 21, x - 2, 69, 22, 'polished_blackstone_brick_wall'); put(x - 2, 70, 22, stairs('polished_blackstone_brick', 'south', 'top')); put(x - 2, 71, 21, 'polished_blackstone_bricks')
    for x in (-81, -73, -65): hang(x, 69, 18, 72)
    for x in range(-83, -62):
        for z in (17, 18, 19): setp(x, 66, z, 'serpent_runner', 'north' if z < 19 else 'south', 1 if z != 18 else 0)
    prop(-64, 66, 14, 'wardrobe', 'south', 0); put(-64, 67, 14, 'barrier'); prop(-79, 66, 14, 'round_stove', 'south'); put(-79, 67, 14, 'barrier'); box(-79, 68, 14, -79, 71, 14, 'polished_blackstone_wall'); LAMP['v'] = 3

# ---------- Hufflepuff basement: a low round burrow of honey wood, copper, barrels and growing things
def hufflepuff():
    d = dist(70, 0); L = A[:, 70 - Y0, :]; L[(d > 6.4) & (d < 7.6) & (L > 1)] = S('waxed_exposed_cut_copper'); LAMP['v'] = 2
    for x, z in np.argwhere((d > 10.35) & (d <= 11.4)):
        for y in range(71, 75):
            if int(A[x, y - Y0, z]) == S('mud_bricks'): A[x, y - Y0, z] = S('oak_planks' if y in (72, 73) else 'spruce_planks' if y < 74 else 'stripped_spruce_log[axis=y]')
    rug6(70, 0, 71, 1); hearth(79, 71, 0, 'west', 'brick', 'bricks', 1, 3)
    for z in (-2, 2): prop(76, 71, z, 'armchair_hufflepuff', 'east')
    sofa3(73, 71, -1, 'east', HUFF, 3)
    for x, z, f in ((74, -5, 'south'), (75, 5, 'north')): prop(x, 71, z, 'armchair_hufflepuff', f)
    def tea(i, k): return (('tea_set', 0), ('platter', 6), ('book_pile', 1), ('tea_set', 0), ('platter', 5), ('flower_vase', 0), ('jug', 0))[(i * 3 + k * 2) % 7]
    fillm(disc(70, 0, 10) & (d <= 6.4) | disc(70, 0, 10) & (d >= 7.6), 70, 70, 'oak_planks'); fillm(disc(70, 18, 6), 70, 70, 'oak_planks')
    table2(62, 1, 5, 71, 'z', 1, tea, 'chair', sv=1); table2(66, -8, 4, 71, 'x', 1, lamp_things(1, 2), 'chair', sv=1)
    for i, a, x, z in around(70, 0, 9.4, 18, .17):                     # plants, casks and shelves along the wall
        if not floor_at(x, 71, z) or (x < 63 and -8 < z < 0) or z > 6 and abs(x - 70) < 4 or x > 76 and abs(z) < 4: continue
        f = OPP[near_face(a)]
        if i % 3 == 0: prop(x, 71, z, 'magic_plant', f, i)
        elif i % 3 == 1: prop(x, 71, z, 'great_barrel', f, i)
        else: shelves(x, z, x, z, 71, 2, i); prop(x, 73, z, 'flower_vase', f, i)
    for a in np.arange(0, 2 * pi, pi / 12):
        f = near_face(a); dx, dz = DIRS[f]
        for r in (9, 10): 
            x, z = round(70 + r * cos(a)), round(r * sin(a))
            if empty(x, 74, z) and solid(x + dx, 74, z + dz) and not solid(x, 73, z):
                k = int(round(a / (pi / 12))) % 4; prop(x, 74, z, ('pan_rack', 'plant_shelf', 'honey_window', 'plant_shelf')[k], OPP[f], k) if all(empty(x + DIRS[RIGHT[f]][0] * q, 74, z + DIRS[RIGHT[f]][1] * q) for q in (-1, 1)) and not any(PROPS_AT.get((x + i, z + j)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)) else None; PROPS_AT[x, z] = not empty(x, 74, z)
    for i, a, x, z in around(70, 0, 7, 20, .1): (put(x, 76, z, 'cave_vines[age=20,berries=true]')) if empty(x, 76, z) and not empty(x, 77, z) and i % 2 else None
    for x, z in ((66, 0), (74, 0), (70, -4), (70, 4)): hang(x, 75, z, 78)
    chandelier(70, 76, 0, 78, 2, 4)
    for s in (-1, 1): prop(70 + 2 * s, 72, 9, 'barrel_lid', 'north') if empty(70 + 2 * s, 72, 9) else None       # round doors stand open on both sides of the way to the beds
    rug6(70, 18, 71, 1); dormitory(70, 18, 4, 71, HUFF, [-.55, .35, 1.2, 2.0, 2.85, 3.7], 'poplar'); hang(70, 74, 18, 76); LAMP['v'] = 3
PROPS_AT = {}
gryffindor(); ravenclaw(); slytherin(); hufflepuff()
