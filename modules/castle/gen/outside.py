# The outside: windows and buttresses, Great Hall bays, tower crowns, courtyard, viaduct and gate, gardens, glasshouse, ivy and pines.
# ---------- windows by rule
dress(-22, -37, 22, 32, 81, 111, [(84, 4), (93, 5), (103, 5)], 6)
dress(-57, 2, -33, 38, 81, 104, [(84, 4), (94, 6)], 6); dress(-33, 13, -22, 27, 81, 101, [(84, 4), (93, 5)], 6, butt=False)
dress(22, 9, 66, 30, 81, 101, [(84, 4), (93, 5)], 6); dress(31, 30, 59, 56, 81, 105, [(84, 4), (92, 6), (100, 5)], 7, 3)
dress(-60, -59, 60, -49, 81, 110, [(84, 4), (91, 2), (97, 2), (103, 5)], 6); dress(-7, -49, 7, -37, 81, 110, [(84, 4), (93, 4), (103, 4)], 6, butt=False)
dress(-37, -92, -8, -59, 81, 111, [(84, 4), (93, 4), (103, 6)], 6); dress(12, -49, 28, -40, 81, 90, [(84, 3)], 5, 1, butt=False)
dress(-17, -18, 17, 4, 111, 136, [(119, 5), (128, 6)], 7, 3)
# Great Hall: seven bays; stepped buttresses with pinnacles, a tall pointed window in every bay
for z in [-32] + [z - 3 + 3 for z in BAYS] + [9]:
    for s, x in ((-1, 26), (1, 54)):
        if not empty(x + s, 88, z) or not empty(x + 3 * s, 88, z): continue
        for y in range(80, 104): put(x + s, y, z, BASE if y < 85 else RIB); (put(x + 2 * s, y, z, BASE if y < 85 else RIB) if y < 97 else None); (put(x + 3 * s, y, z, BASE if y < 85 else RIB) if y < 89 else None)
        put(x + 2 * s, 97, z, stairs('tuff_brick', 'west' if s > 0 else 'east')); put(x + 3 * s, 89, z, stairs('tuff_brick', 'west' if s > 0 else 'east'))
        put(x + s, 104, z, TRIM); box(x + s, 105, z, x + s, 109, z, 'stone_brick_wall'); put(x + s, 106, z, 'chiseled_stone_bricks'); put(x + s, 110, z, 'waxed_oxidized_lightning_rod[facing=up,powered=false,waterlogged=false]')
for x in range(-1, 2): put(40 + x, 110 - abs(x), 9, AMBER); put(40 + x, 109 - abs(x), 9, AMBER)
# slits of the round towers
for (cx, cz, r, ys, n, off) in ((0, -70, 8, (85, 92, 99, 106), 7, .2), (70, -60, 9, (84, 91, 97), 8, .1), (-70, -60, 9, (84, 91, 97), 8, .1), (90, 0, 10, (87, 94, 101, 108, 115, 122, 128), 6, .39), (-95, 20, 5, (86, 92, 98), 5, .4), (-34, -18, 11, (88, 95, 102, 109, 116, 123), 7, .35), (-62, 20, 5, (93,), 8, .39)):
    for i in range(n):
        for j, y in enumerate(ys): slit(cx, cz, r, y, off + (i + .5 * (j % 2)) / n * 2 * pi, 3)
# ---------- owlery: open arches under a pointed hat
fillm(ring(-95, 20, 6, 7), 110, 110, RIB); fillm(ring(-95, 20, 6, 7), 111, 111, 'stone_brick_wall')
for i, a, x, z in around(-95, 20, 6.7, 8, .2): box(x, 111, z, x, 120, z, 'stone_bricks')
fillm(ring(-95, 20, 5, 8), 120, 120, 'dark_oak_planks'); fillm(ring(-95, 20, 4, 5), 118, 118, slab('dark_oak'))
cone(-95, 20, 8.6, 121, 132)
for y in range(111, 119): put(-90, y, 20, 'dark_oak_log[axis=y]'); put(-91, y, 20, 'ladder[facing=west,waterlogged=false]')
carve(-91, 119, 20, -91, 120, 20); rail_hole(-95, 20, 1, 4, 111, 0, 0, 'dark_oak_fence')
for i, a, x, z in around(-95, 20, 5.4, 16, .2):                   # straw, nest holes one above the other, perches on the beams
    f = facing_to(x, z, -95, 20)
    if empty(x, 111, z) and i % 2: put(x, 111, z, 'hay_block[axis=y]' if i % 4 == 1 else 'moss_carpet'); setp(x, 112, z, 'golden_perch', f) if i % 4 == 1 else None
for i, a, x, z in around(-95, 20, 6.7, 8, .2):
    f = facing_to(x, z, -95, 20); dx, dz = DIRS[f]
    for y in (113, 115): put(x, y, z, 'barrel[facing=%s,open=true]' % f)
for x in range(-99, -90): put(x, 116, 17, 'dark_oak_log[axis=x]') if empty(x, 116, 17) else None
for x in (-98, -96, -94, -92): prop(x, 117, 17, 'golden_perch', 'south') if empty(x, 117, 17) else None
for x, z in ((-98, 22), (-93, 16)): (prop(x, 111, z, 'school_desk', 'south', 0), prop(x, 112, z, 'parchment', 'south', x % 4)) if empty(x, 111, z) else None
hang(-95, 115, 20, 120)
# ---------- clock tower: a pale dial with black hands, louvres above, a round-headed window below
for x in range(-6, 7):
    for y in range(103, 117):
        q = (x ** 2 + (y - 110) ** 2) ** .5
        if q <= 6.3: put(x, y, 33, 'polished_blackstone_bricks' if q > 5.4 else 'calcite')
for i in range(12): a = i / 12 * 2 * pi; put(round(4.7 * cos(a)), round(110 + 4.7 * sin(a)), 33, 'polished_blackstone_bricks' if i % 3 else 'gold_block')
for k in range(0, 5): put(0, 110 + k, 34, 'polished_blackstone_wall' if k < 4 else 'iron_bars')
for k in range(1, 4): put(k, 110 - k // 2, 34, 'polished_blackstone_bricks')
for x, f in ((-7, 'west'), (7, 'east')): window(x, 112, 25, f, 3, 6)
for x in (-7, 7):
    for z in (18, 34): [put(x, y, z, RIB) for y in range(81 if z == 34 else 112, 121) if empty(x, y, z)]
window(0, 92, 33, 'south', 5, 9, 'yellow_stained_glass', 'orange_stained_glass', lit=False); window(-5, 93, 33, 'south', 1, 6); window(5, 93, 33, 'south', 1, 6)
# great door: three receding orders of stone under a pointed hood
for x in (-5, 5): box(x, 81, 34, x, 88, 34, 'stone_bricks'); put(x, 85, 35, 'lantern[hanging=true,waterlogged=false]'); put(x, 86, 35, 'stone_brick_slab[type=top,waterlogged=false]')
for x in range(-6, 7): (put(x, 91 - abs(x) // 2, 34, stairs('stone_brick', 'west' if x > 0 else 'east')) if x else put(0, 91, 34, 'chiseled_stone_bricks')); (put(x, 90 - abs(x) // 2, 34, TRIM) if abs(x) < 5 else None)
# ---------- dormers, chimneys with smoke
for z in (-28, -17, 10, 20): dormer(-19, 114, z, 'west'); dormer(19, 114, z, 'east')
for x in (36, 53):
    for z in (38, 47): dormer(32 if x < 45 else 58, 109, z, 'west' if x < 45 else 'east')
dormer(45, 109, 54, 'south', 2, 5); dormer(60, 105, 28, 'south'); dormer(52, 105, 28, 'south')
for z in (-85, -78, -70): dormer(-34, 116, z, 'west'); dormer(-11, 116, z, 'east') if z < -80 else None
for x in range(-52, 57, 12): (dormer(x, 113, -57, 'north', 1, 3) if not -40 < x < 14 else None); (dormer(x, 113, -51, 'south', 1, 3) if 14 < abs(x) < 55 else None)
for x, z, y1 in ((-52, 8, 124), (-39, 33, 126), (62, 14, 117), (30, 24, 119), (-14, -34, 134), (11, -20, 133), (-26, -64, 135), (40, -56, 126), (-36, -53, 125)): chimney(x, z, 100 if y1 < 120 else 108, y1)
# ---------- Astronomy Tower: parapet, an open lantern with the orrery, a pointed roof
box(76, 141, -13, 104, 143, 14, 'air')
crenels(90, 0, 14, 141)
for i, a, x, z in around(90, 0, 7.4, 8, pi / 8): box(x, 141, z, x, 151, z, 'stone_bricks'); put(x, 141, z, 'chiseled_stone_bricks'); put(x, 150, z, 'chiseled_stone_bricks')      # an open lantern on eight pillars; the walk outside lies under the sky
fillm(ring(90, 0, 6, 8), 151, 152, RIB); fillm(ring(90, 0, 5, 6), 151, 151, slab('dark_oak', 'top')); cone(90, 0, 9.2, 153, 168, p=1.2, lucarnes=4)
hang(90, 149, 0, 152); mark('castle.mover.great_orrery', (90, 146, 0))
rail_hole(90, 0, 5, 8, 141, 0, 0, 'polished_blackstone_brick_wall')
fillm(ring(90, 0, 9.2, 12.4) & solid2(140), 140, 140, 'dark_prismarine'); fillm((ring(90, 0, 8.6, 9.3) | ring(90, 0, 12.2, 12.9)) & solid2(140), 140, 140, 'waxed_exposed_cut_copper')      # the belt of the twelve signs
for i, a, x, z in around(90, 0, 10.9, 12): put(x, 140, z, 'gold_block' if i % 3 == 0 else 'chiseled_copper') if solid(x, 140, z) else None
for i, a, x, z in around(90, 0, 10.9, 12, pi / 12): put(x, 140, z, 'sea_lantern') if solid(x, 140, z) and i % 2 else None
for x, z, f in ((85, 6, 'south'), (87, 6, 'south'), (84, 5, 'east')): prop(x, 141, z, 'folding_screen', f)      # screens to stand behind
for x, z, f in ((98, 6, 'south'), (98, -6, 'north'), (82, -8, 'north'), (90, 11, 'south'), (101, 2, 'east')): prop(x, 141, z, 'telescope', f) if floor_at(x, 141, z) else None
for x, z, k, v in ((95, 8, 'parchment', 2), (95, -8, 'globe', 0), (80, 4, 'silver_instrument', 1), (84, -9, 'open_book', 0)): (prop(x, 141, z, 'round_table', 'north', 2), prop(x, 142, z, k, 'north', v)) if floor_at(x, 141, z) else None
for i, a, x, z in around(90, 0, 7.4, 8, pi / 8): X, Z = round(90 + 8.6 * cos(a)), round(8.6 * sin(a)); f = facing_to(90, 0, x, z); sconce(x + DIRS[f][0], 144, z + DIRS[f][1], f, 1) if empty(x + DIRS[f][0], 144, z + DIRS[f][1]) else None
# a high footbridge from the headmaster's tower to Ravenclaw Tower, one flat arch with a parapet
def skybridge(x0, z0, x1, z1, y):
    n = max(abs(x1 - x0), abs(z1 - z0)); ax = (0, 1) if abs(x1 - x0) > abs(z1 - z0) else (1, 0)
    for i in range(n + 1):
        t = i / n; cx, cz = round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t); dip = 7 * (1 - abs(2 * t - 1) ** 2) ** .5
        for a in range(-2, 3):
            X, Z = cx + ax[0] * a, cz + ax[1] * a
            for k in range(1, 10 - int(dip)): (put(X, y - k, Z, RIB if k == 1 else WALL) if empty(X, y - k, Z) else None)
            if abs(a) == 2 and empty(X, y, Z): put(X, y, Z, TRIM); (put(X, y + 1, Z, TRIM) if i % 2 else None)
skybridge(-15, -70, -57, -64, 126)
# ---------- courtyard: cobbles in rings, a cloister on three sides, fountains, the bell
cy = dist(0, 60); ca = ang(0, 60); open_ = cy <= 25.4; L = A[:, 80 - Y0, :]
pave = pick(.6 * noise(85, GX // 2, GZ // 2) + .4 * noise(86, GX, GZ), [('cobblestone', .30), ('stone_bricks', .52), ('andesite', .76), ('stone', .9), ('polished_andesite', 1.01)])
for a_, b_, c_ in ((4.5, 5.6, 'polished_deepslate'), (12.5, 13.5, 'polished_deepslate'), (19.6, 20.7, 'polished_deepslate')): pave[(cy > a_) & (cy <= b_)] = S(c_)
pave[(np.abs(((ca / (2 * pi) * 8) % 1) - .5) * 2 * pi * cy / 8 < .6) & (cy > 5.6)] = S('polished_andesite'); pave[(cy <= 4.5)] = S('polished_andesite'); pave[cy <= 1.4] = S('chiseled_stone_bricks'); pave[(cy > 1.4) & (cy <= 2.3)] = S('polished_tuff')     # the light over it is unseen: glowing floor blocks burn out to white with shaders
pave[(np.abs(cy - 16.5) < .4) & (noise(97, GX, GZ) < .5)] = S('mossy_cobblestone'); pave[(np.abs(cy - 23) < .4) & (noise(98, GX, GZ) < .6)] = S('mossy_stone_bricks'); clo = (cy <= 31.4) & (GZ > 33) & ((A[:, 81 - Y0, :] < 2) | open_); L[clo] = pave[clo]
low_ = (cy <= 31.4) & (GZ > 33) & (H < 80)
for y in range(60, 80): fillm(low_ & (H < y), y, y, BASE if y < 70 else WALL)
arc = (cy > 25.4) & (cy <= 31.4) & (GZ > 36) & ~rect(-8, 80, 8, 99) & (A[:, 81 - Y0, :] < 2)
L2 = A[:, 87 - Y0, :]; L2[arc & (L2 < 2)] = S('dark_oak_planks')
wall_ = arc & (cy > 30.3); fillm(wall_ & (np.abs((ca / (2 * pi) * 26) % 1 - .5) < .30), 81, 87, WALL); fillm(wall_, 81, 82, WALL); fillm(wall_, 86, 87, WALL)
for i in range(44):
    a = i / 44 * 2 * pi; x, z = round(26 * cos(a)), round(60 + 26 * sin(a))
    if arc[x - X0, z - Z0] or (cy[x - X0, z - Z0] > 25 and z > 36 and abs(x) > 8 and empty(x, 81, z)):
        (put(x, 81, z, 'chiseled_stone_bricks'), box(x, 82, z, x, 85, z, 'stone_brick_wall')) if i % 2 == 0 else None; put(x, 86, z, 'stone_bricks')
carve(-33, 81, 60, -25, 84, 64); [put(x, 80, z, 'polished_andesite') for x in range(-33, -25) for z in range(60, 65)]      # the way out to the gardens
u_ = np.abs(cy - 28.4) / 4.2; cover(arc | ((cy > 24.4) & (cy <= 32.4) & (GZ > 36) & ~rect(-8, 80, 8, 99) & (A[:, 88 - Y0, :] < 2)), 88 + 4 * np.clip(1 - u_, 0, 1))
for i in range(22):
    a = (i + .5) / 22 * 2 * pi; x, z = round(28.4 * cos(a)), round(60 + 28.4 * sin(a))
    if arc[x - X0, z - Z0]: hang(x, 84, z, 87)
[put(2 * a, 81, 60 + 2 * b, 'light[level=10,waterlogged=false]') for a, b in DIRS.values()]
for s in (-1, 1):                                                 # two fountains: an eagle and a griffin above a stone with four spouts
    x = s * 14; fillm(disc(x, 60, 3), 81, 81, 'polished_andesite'); fillm(disc(x, 60, 2), 81, 81, 'water[level=0]'); fillm(disc(x, 60, 2), 80, 80, 'dark_prismarine'); [put(x + 2 * a, 81, 60 + 2 * b, 'light[level=11,waterlogged=true]') for a, b in DIRS.values()]
    box(x - 1, 81, 59, x + 1, 82, 61, 'stone_bricks'); [box(x + a, 81, 60 + b, x + a, 85, 60 + b, 'stone_brick_wall') for a in (-1, 1) for b in (-1, 1)]; box(x, 81, 60, x, 84, 60, 'chiseled_stone_bricks'); put(x, 85, 60, 'water[level=0]')
    for dx, dz in DIRS.values(): box(x + dx, 82, 60 + dz, x + dx, 84, 60 + dz, 'water[level=8]'); put(x + dx, 81, 60 + dz, 'water[level=0]'); put(x + dx, 85, 60 + dz, 'water[level=1]')
    box(x - 1, 86, 59, x + 1, 86, 61, slab('polished_andesite', 'top')); put(x, 86, 60, 'chiseled_stone_bricks'); prop(x, 87, 60, 'winged_statue', 'west' if s > 0 else 'east', 0 if s < 0 else 1)
for i in range(8):                                                # benches, and plants in tall pots
    a = (i + .5) / 8 * 2 * pi; x, z = round(23.6 * cos(a)), round(60 + 23.6 * sin(a)); f = facing_to(x, z, 0, 60)
    if abs(x) > 9:
        for q in (-1, 0, 1): X, Z = (x + q, z) if DIRS[f][1] else (x, z + q); setp(X, 81, Z, 'bench', f, 1)
for x in (-3, 3): box(x, 81, 37, x, 85, 39, 'stone_bricks'); box(x, 81, 38, x, 87, 38, 'stone_bricks'); [put(x, 86, z, stairs('stone_brick', 'south' if z < 38 else 'north')) for z in (37, 39)]
for x in range(-3, 4): put(x, 88 if abs(x) < 2 else 87, 38, 'dark_oak_log[axis=x]'); put(x, 89 if abs(x) < 2 else 88, 38, slab('deepslate_tile'))
put(0, 87, 38, 'iron_chain[axis=y,waterlogged=false]'); put(0, 86, 38, 'bell[attachment=ceiling,facing=north,powered=false]')
exec(open(HERE / 'approach.py', encoding='utf-8').read())
# ---------- paths, west gate, glasshouses
def path(pts, w=2, b=('dirt_path', 'gravel')):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(z1 - z0)) * 2) + 1
        for i in range(n + 1):
            px, pz = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
            for x in range(int(px) - w, int(px) + w + 2):
                for z in range(int(pz) - w, int(pz) + w + 2):
                    if (x - px) ** 2 + (z - pz) ** 2 <= (w + .3) ** 2:
                        y = ground(x, z)
                        if y > 63 and get(x, y, z).split('[')[0] in ('grass_block', 'dirt', 'moss_block', 'podzol', 'gravel', 'stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone') and empty(x, y + 1, z): put(x, y, z, b[0] if float(noise(81, x, z)) > .3 else b[1])
path([(68, 30), (72, 24), (78, 8), (78, 0)]); path([(58, 3), (70, 4), (78, 0)]); path([(90, 26), (78, 14)]); path([(-31, 62), (-50, 62), (-72, 64), (-85, 76)]); path([(-60, 62), (-60, 98), (-62, 112), (-60, 119)], 3); path([(-72, 64), (-88, 40), (-86, 20)])
fillm(disc(90, 26, 7) & (H == 80), 80, 80, 'cobblestone'); fillm(ring(90, 26, 4, 5), 80, 80, 'polished_deepslate')
def curtain(pts, top=86):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n); g = ground(x, z); broken = int(3 * max(0, smooth(83, x * 1.0, z * 1.0, 5) - .6) * 2.5)
            for dx in (0, 1):
                for y in range(min(g, 80) - 1, top - broken): (put(x + dx, y, z, BASE if y < 82 else WALL) if y > g - 1 else None)
            (put(x, top, z, WALL), put(x + 1, top, z, WALL)) if i % 3 and not broken else None
curtain([(-52, 91), (-36, 90), (-25, 85)]); curtain([(-98, 74), (-84, 88), (-68, 91)])
for x, z, tip in ((-98, 74, 102), (-36, 90, 104)): tower(x, z, 3, 3, 72, 88, 90, tip, inner=False, crown=False, lucarnes=0); [slit(x, z, 3, 84, a, 3) for a in (0, P2, pi, -P2)]
for x, tip in ((-68, 107), (-52, 109)): tower(x, 91, 3, 3, 72, 92, 94, tip, inner=False, crown=False, lucarnes=0); [slit(x, 91, 3, y, a, 3) for a in (0, P2, pi, -P2) for y in (83, 89)]
box(-65, 90, 89, -55, 93, 93, WALL); [put(x, 94, z, TRIM) for x in range(-65, -54) for z in (89, 93) if x % 2]
for x in range(-65, -54): [put(x, y, z, WALL) for y in (87, 88, 89) for z in range(89, 94) if y >= 89 - max(0, abs(x + 60) - 2)]
box(-64, 80, 88, -56, 80, 94, 'cobblestone')
# glasshouses: a long one you can enter and two small ones beside it, iron and green-stained glass on brick
box(-91, 80, 47, -79, 80, 73, 'bricks'); box(-90, 80, 48, -80, 80, 72, 'packed_mud')
for z in range(47, 74):
    for x in range(-91, -78):
        e = z in (47, 73) or x in (-91, -79); h_ = 91 - abs(x + 85) * 2 // 3; fr = z % 5 == 2 or z in (47, 73)
        if e:
            for y in range(81, h_): put(x, y, z, 'bricks' if y < 82 else 'polished_blackstone' if fr and (x + 85) % 3 == 0 or (z % 5 == 2 and x in (-91, -79)) or y == 86 and fr else 'hogwarts_saga:leaded_glass')
        put(x, h_, z, 'polished_blackstone' if fr or x == -85 else 'light_gray_stained_glass')
for x in (-86, -85, -84): [carve(x, 81, z, x, 83 + (x == -85), z) for z in (73, 47)]
opening(-79, 58, -79, 60, 81, 3)
[put(-85, 80, z, FLOOR) for z in range(47, 77)]; [put(x, 80, z, FLOOR) for z in range(48, 73) for x in (-86, -84)]; [put(x, 80, z, FLOOR) for z in (54, 60, 66) for x in range(-90, -79)]; [put(x, 80, z, FLOOR) for x in (-79, -78) for z in (58, 59, 60)]
PODS = []
PL = ['flowering_azalea', 'azalea', 'fern', 'allium', 'torchflower', 'big_dripleaf[facing=north,tilt=none,waterlogged=false]', 'sweet_berry_bush[age=3]', 'blue_orchid']
for i, (x, z) in enumerate([(x, z) for x in (-89, -81) for z in (51, 57, 63, 69)]):
    for dx in (0, 1) if x < -85 else (-1, 0):
        for dz in (-1, 0, 1): put(x + dx, 81, z + dz, 'moss_block'); (put(x + dx, 82, z + dz, PL[i]) if (dx + dz) % 2 == 0 else put(x + dx, 82, z + dz, 'fern'))
    PODS.append((-87 if x < -85 else -83, 81, z))
for z in (50, 60, 70): hang(-85, 87, z, 91); [put(x, 88, z + 2, 'cave_vines[age=20,berries=true]') for x in (-87, -83) if empty(x, 88, z + 2) and not empty(x, 89, z + 2)]
for x, f in ((-90, 'east'), (-80, 'west')):                       # shelves of seedlings along the glass, potting benches with screaming roots, baskets and tools
    for z in range(49, 72):
        if get(x, 81, z) == 'moss_block' or not empty(x, 81, z) or (x == -80 and 57 <= z <= 61): continue
        if z % 6 in (0, 5): prop(x, 81, z, 'school_desk', f, 5); prop(x, 82, z, 'magic_plant', f, z % 5)
        prop(x, 84, z, 'plant_shelf', f) if z % 2 == 0 and empty(x, 84, z) else None
for i, (x, z) in enumerate(((-89, 49), (-81, 49), (-89, 55), (-81, 67), (-89, 71), (-81, 71), (-89, 61))): setp(x, 81, z, ('magic_plant', 'great_barrel')[i % 2], 'north', i)
for z in (54, 66): (prop(-90, 81, z, 'mortar', 'east') if floor_at(-90, 81, z) else None)
for z in (52, 64, 70):                                            # a vine that holds on to the roof, and to whoever stands still
    for q in range(8): x = -89 + q; y = 90 - abs(x + 85) * 2 // 3 - (q % 3 == 1); put(x, y, z + (q // 3) % 2, leaves('jungle')) if empty(x, y, z + (q // 3) % 2) else None
for z0 in (50, 60):                                               # the two small houses
    for x in range(-76, -70):
        for z in range(z0, z0 + 8):
            h_ = 85 - abs(2 * x + 147) // 2 // 1 // 2; e = x in (-76, -71) or z in (z0, z0 + 7)
            if ground(x, z) != 80: continue
            for y in range(81, h_): put(x, y, z, ('bricks' if y < 82 else 'hogwarts_saga:leaded_glass') if e else 'moss_block' if y == 81 and x in (-75, -72) else PL[(x + z) % 3] if y == 82 and x in (-75, -72) else 'air')
            put(x, h_, z, 'polished_blackstone' if z % 4 == 0 or z in (z0, z0 + 7) else 'light_gray_stained_glass')
# ---------- foundations: wherever the rock falls away under a wall, masonry goes down to it, with deep buttresses
for y in range(80, 57, -1):
    up, L = A[:, y + 1 - Y0, :], A[:, y - Y0, :]; stone_ = np.isin(up, [WALL, BASE, RIB, TRIM, TOP]); m = stone_ & (H < y) & ((L < 2) | (L == S('water[level=0]'))) & ~rect(-54, 95, 54, 120) & ~rect(-102, 40, -48, 96); L[m] = BASE if y < 70 else WALL
# ---------- ivy in large connected masses on a few walls, and a parapet of rough stone where people walk near the edge
def ivy(x0, x1, z0, z1, f, seed, top=17, y0=81):
    dx, dz = DIRS[f]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u = x if dz else z; lim = y0 + top * float(smooth(seed, u * 1.0, 7.0, 6)) ** .7 * (1 - .5 * abs((u - (x0 + x1 if dz else z0 + z1) / 2) / max(1, ((x1 - x0) if dz else (z1 - z0)) / 2)) ** 3)
            for y in range(y0, int(lim)):
                if not empty(x, y, z) or int(A[x - dx - X0, y - Y0, z - dz - Z0]) not in IVY or noise(seed + 4, x, y, z) > .97 - .25 * (y - y0) / top: continue
                if any('window' in get(x - dx + a * abs(dz), y + b, z - dz + a * abs(dx)) or 'glass' in get(x - dx + a * abs(dz), y + b, z - dz + a * abs(dx)) for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
                put(x, y, z, leaves(('oak', 'dark_oak', 'azalea')[int(3 * float(noise(seed + 5, x // 2, y // 2, z // 2)))]) if y < lim - 2 or noise(seed + 6, x, y, z) < .5 else 'vine[east=%s,north=%s,south=%s,up=false,west=%s]' % tuple('true' if OPP[f] == q else 'false' for q in ('east', 'north', 'south', 'west')))
IVY = {S(b) for b in (WALL, RIB, TOP, BASE, TRIM, 'stone_bricks', 'tuff_bricks', 'cobblestone', 'mossy_stone_bricks')}
ivy(-57, -33, 39, 41, 'south', 301); ivy(-61, -58, 3, 38, 'west', 302, 14); ivy(60, 63, 32, 56, 'east', 303, 19); ivy(26, 60, -62, -60, 'north', 304, 15); ivy(23, 25, 31, 32, 'south', 305, 12); ivy(-38, -38, -92, -60, 'west', 306, 20); ivy(-12, -8, 33, 34, 'south', 307, 15)
for x, z in np.argwhere((H == 80) & (A[:, 81 - Y0, :] < 2) & (DEDGE < 3) & (GX > -30)):
    X, Z = int(x) + X0, int(z) + Z0
    if any(H[x + a, z + b] < 78 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not (abs(X) < 14 and Z > 80) and noise(84, X // 3, Z // 3) < .8: put(X, 81, Z, 'cobblestone_wall' if noise(84, X, Z) < .6 else 'mossy_cobblestone_wall')
# ---------- dark pines on the slopes and lawns, bare oaks, low growth on the ledges, boulders at the foot
spots = [(-48, 74), (-40, 72), (-74, 40), (-68, 80), (-44, 80), (-104, 34), (-104, 4), (-98, -4), (-80, -22), (-86, -18), (-72, -34), (-90, 40), (-66, -40), (62, 40), (64, 34), (68, -12), (76, -14), (62, -36), (40, -42), (-48, -68), (-52, -78), (-60, -84), (-44, -86), (18, -66), (26, -72), (36, -68), (46, -72), (54, -78), (12, -90), (22, -84), (-20, -100), (-34, -104), (-4, -100), (84, -50), (90, -40), (84, -66), (96, -30), (106, -20), (108, 10), (106, 28), (-86, -70), (-92, -56), (-88, -44), (-100, -30), (-110, 20), (-112, 44), (-108, 60), (-104, 90), (-90, 100), (-80, 106), (-96, 112), (-76, 96), (-46, 100), (-50, 106), (74, 40), (70, 48), (-70, -90), (70, -88), (86, -80), (100, -60), (100, -90), (-100, -90), (40, -100), (60, -106), (-70, -108), (0, -112), (110, -46), (-114, -50), (-112, -10), (112, -80)]
def oak(x, y, z, seed):
    """Broad old tree: short bent trunk, three boughs, a wide flat crown."""
    for j in range(5): put(x + (j > 3), y + j, z, 'dark_oak_wood[axis=y]')
    for i in range(4):
        a = (i + float(noise(seed, i))) / 4 * 2 * pi
        for q in range(1, 4): put(round(x + 1 + q * cos(a)), y + 4 + q // 2, round(z + q * sin(a)), 'dark_oak_wood[axis=y]')
        for X in range(-3, 4):
            for Z in range(-3, 4):
                for Y in range(-1, 2):
                    if X * X + Z * Z + 5 * Y * Y < 8 + 3 * float(noise(seed + 1, X, Y, Z)): px, py, pz = round(x + 1 + 3.4 * cos(a)) + X, y + 6 + Y + i % 2, round(z + 3.4 * sin(a)) + Z; put(px, py, pz, leaves(('oak', 'dark_oak')[seed % 2])) if empty(px, py, pz) else None
def snag(x, y, z, seed):
    """A dead pine: a grey pole with broken stumps of boughs."""
    for j in range(7 + seed % 4):
        put(x, y + j, z, 'stripped_spruce_wood[axis=y]')
        if j > 2 and j % 2: dx, dz = list(DIRS.values())[(j // 2 + seed) % 4]; put(x + dx, y + j, z + dz, 'stripped_spruce_wood[axis=%s]' % ('x' if dx else 'z'))
WALLED = far(np.isin(A[:, 86 - Y0, :], [S(b) for b in (WALL, RIB, TOP, TRIM)]))      # how far every column is from a wall
spots += [(x + dx, z + dz) for x, z in ((-100, -40), (-84, -84), (60, -92), (-108, 70), (100, -76)) for dx, dz in ((0, 0), (5, 3), (-4, 5), (2, -6))]
for i, (x, z) in enumerate(spots):
    g = ground(x, z)
    if g < 63 or not all(empty(x + a, y, z + b) for a in (-2, 0, 2) for b in (-2, 0, 2) for y in (g + 5, g + 9)) or not empty(x, g + 1, z): continue
    if WALLED[x - X0, z - Z0] < (8 if g > 72 else 6) or (14 < x < 66 and -44 < z < 21): continue
    k = i % 7
    if k == 4: bare(x, g + 1, z, 8, i)
    elif k == 2 and g > 70: oak(x, g + 1, z, i)
    elif k == 6: snag(x, g + 1, z, i)
    else: pine(x, g + 1, z, 9 + (i * 7) % 9, i)
# pines that found a foothold on the ledges, with roots over the edge
n_ = 0
for x, z in np.argwhere((H > 65) & (H < 78) & (noise(99, GX, GZ) < .035) & (WALLED > 5)):
    X, Z = int(x) + X0, int(z) + Z0; g = int(H[x, z])
    if n_ < 26 and empty(X, g + 1, Z) and empty(X, g + 7, Z) and max(abs(X), abs(Z)) < 112 and not (abs(X) < 54 and Z > 84):
        n_ += 1; pine(X, g + 1, Z, 5 + n_ % 4, n_)
        for dx, dz in DIRS.values():
            if empty(X + dx, g, Z + dz): [put(X + dx, g - q, Z + dz, 'hanging_roots[waterlogged=false]' if q == 2 else 'rooted_dirt') for q in range(3) if empty(X + dx, g - q, Z + dz)]
FL = ['short_grass', 'short_grass', 'fern', 'short_grass', 'fern', 'short_grass', 'azure_bluet', 'short_grass', 'fern']
gx, gz = np.nonzero((noise(91, GX, GZ) < .22 * (smooth(92, GX, GZ, 9) > .38)) & (H >= 64))
for i, k in zip(gx, gz):
    x, z, g = i + X0, k + Z0, int(H[i, k])
    if get(x, g, z).startswith(('grass', 'podzol')) and A[i, g + 1 - Y0, k] == 0: put(x, g + 1, z, FL[int(float(noise(93, x, z)) * 9)])
gx, gz = np.nonzero((noise(94, GX, GZ) < .006) & (H > 63) & (H < 80))
for i, k in zip(gx, gz):
    x, z, g = i + X0, k + Z0, int(H[i, k])
    if A[i, g + 1 - Y0, k] == 0 and not get(x, g, z).startswith(('dirt_path', 'stone_brick', 'cobble')): put(x, g + 1, z, leaves(['spruce', 'dark_oak'][(x + z) % 2]))
gx, gz = np.nonzero((noise(95, GX, GZ) < .012) & (H == 63) & (np.maximum(np.abs(GX), np.abs(GZ)) < 117) & (GZ < 104))
for i, k in zip(gx, gz):
    for a, b, c in ((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)):
        x, z = i + X0 + a, k + Z0 + c
        if A[x - X0, 64 + b - Y0, z - Z0] == 0 and ground(x, z) == 63: put(x, 64 + b, z, ('mossy_cobblestone', 'stone', 'andesite')[(i + a) % 3])
def post(x, z):
    g = ground(x, z)
    if empty(x, g + 1, z) and empty(x, g + 4, z) and not empty(x, g, z): put(x, g + 1, z, 'cobblestone_wall'); put(x, g + 2, z, 'dark_oak_fence'); put(x, g + 3, z, 'dark_oak_fence'); put(x, g + 4, z, 'lantern[hanging=false,waterlogged=false]')
for x, z in ((74, 30), (81, 10), (64, 8), (84, 30), (95, 24), (-42, 65), (-54, 58), (-66, 60), (-77, 66), (-82, 76), (-64, 70), (-56, 80), (-64, 98), (-57, 106), (-84, 42), (-82, 30), (-26, 40), (-64, 114), (36, -40), (-46, -10)): post(x, z)
# postern
carve(65, 81, 30, 67, 83, 30); put(67, 80, 30, FLOOR); put(68, 80, 30, FLOOR)
# ---------- outside the duelling ring: an old tree in a stone ring with seats, a sundial, trunks that wait to be carried in
fillm(ring(-44, 66, 2, 3) & (H == 80), 81, 81, 'stone_brick_wall'); [put(-44 + a, 80, 66 + b, 'moss_block') for a in (-1, 0, 1) for b in (-1, 0, 1)]
if all(empty(-44, y, 66) for y in range(81, 88)): oak(-44, 81, 66, 8)
for x, z, f in ((-39, 66, 'east'), (-44, 71, 'south')):
    for q in (-1, 0, 1): setp(x + (q if f == 'south' else 0), 81, z + (q if f == 'east' else 0), 'bench', f, 1)
if ground(-38, 58) == 80: fillm(disc(-38, 57, 2) & (H == 80), 80, 80, 'polished_andesite'); setp(-38, 81, 57, 'sundial', 'south')
for i, (x, z) in enumerate(((-9, 37), (-10, 37), (-10, 38), (9, 37))): put(x, 81, z, 'hogwarts_saga:school_trunk[facing=south]') if floor_at(x, 81, z) else None
for s in (-1, 1): statue3(s * 7, 81, 36, 'south', 1 if s < 0 else 3) if floor_at(s * 7, 81, 36) else None
# a balcony for readers on the lake side of the library
for x in range(39, 52):
    for z in range(57, 61): put(x, 90, z, 'polished_andesite' if x in (39, 51) or z == 60 else 'stone_bricks'); box(x, 91, z, x, 96, z, 'air')
    for k in range(1, 4): put(x, 90 - k, 57 + 3 - k, stairs('tuff_brick', 'north', 'top')) if x % 4 == 3 else None; [put(x, 90 - k, z, RIB) for z in range(57, 60 - k)] if x % 4 == 3 else None
    prop(x, 91, 60, 'balustrade', 'north', 0)
for z in range(57, 60): prop(39, 91, z, 'balustrade', 'east', 0); prop(51, 91, z, 'balustrade', 'west', 0)
carve(44, 91, 54, 46, 93, 56); carve(45, 94, 55, 45, 94, 56); box(44, 90, 54, 46, 90, 56, 'polished_andesite'); [put(x, 94, z, stairs('stone_brick', f, 'top')) for x, f in ((44, 'west'), (46, 'east')) for z in (55, 56)]
for x in (41, 42, 48, 49): prop(x, 91, 57, 'bench', 'south', 1)
prop(50, 91, 58, 'telescope', 'south')
# three waterfalls: drains of the castle open at the edge of the rock; the water goes down from ledge to ledge, between mossy stones, into the pool
def waterfall(x0, z0, dx, dz):
    ax, az = abs(dz), abs(dx); q = 0
    while q < 30 and ground(x0 + dx * (q + 1), z0 + dz * (q + 1)) >= 79: q += 1
    x, z, run = x0 + dx * q, z0 + dz * q, 0; g = ground(x, z); first = y = g
    if not empty(x, g + 1, z): return None
    put(x, g, z, 'water[level=0]'); put(x, g + 1, z, 'stone_brick_slab[type=bottom,waterlogged=false]')
    for w in (-1, 1): put(x + w * ax, g, z + w * az, 'polished_deepslate'); put(x + w * ax, g + 1, z + w * az, 'mossy_stone_bricks')
    put(x - dx, g, z - dz, 'polished_deepslate'); put(x - dx, g + 1, z - dz, 'stone_bricks')
    for _ in range(44):
        x += dx; z += dz; n = min(ground(x, z), y - 1) if ground(x, z) < y else y - 1; wet = ground(x, z) < 62; n = 62 if wet else n
        for k in range(y + 1, y + 4): put(x, k, z, 'air') if not empty(x, k, z) else None
        run = run + 1 if run < 6 else 6; put(x, y, z, 'water[level=%d]' % run)
        for k in range(n + 1, y): put(x, k, z, 'water[level=8]')
        if n + 1 < y: run = 0
        if wet: return first, y, (x, z)
        put(x, n, z, 'mossy_cobblestone')
        for w in (-1, 1):
            X, Z = x + w * ax, z + w * az
            for k in range(min(ground(X, Z), n), n + 2): put(X, k, Z, 'mossy_cobblestone' if noise(96, X, k, Z) < .6 else 'cobbled_deepslate') if ground(X, Z) <= k else None
        y = n + 1
    return first, y, None
print('waterfalls', waterfall(61, 47, 1, 0), waterfall(35, 64, 1, 0), waterfall(74, 30, 0, 1))
