# Caretaker, staff room, trophies, lobby, classrooms, library, hospital, clock and study rooms, potions, cellars, kitchens. Each thing is a model; see furnish.py for the words used here.
def along(x0, z0, x1, z1): return [(x, z) for x in range(min(x0, x1), max(x0, x1) + 1) for z in range(min(z0, z1), max(z0, z1) + 1)]
def cased(pts, y, b, f, v0=0):
    """Two-high cupboards in a row."""
    for i, (x, z) in enumerate(pts):
        if floor_at(x, y, z): prop(x, y, z, b, f, v0 + i); put(x, y + 1, z, 'barrier')
def jars(pts, ys, f):
    for x, z in pts:
        for y in ys: prop(x, y, z, 'jar_shelf', f, rnd(x, y, z)) if empty(x, y, z) else None
def boards(y, z, f, *xs):
    for i, x in enumerate(xs): prop(x, y, z, 'blackboard', f, i + rnd(x, z))
def spot(x, y, z, kind, f='north', v=0, on='spindly_table', ov=None):
    """Something standing on a small table."""
    if floor_at(x, y, z): prop(x, y, z, on, f, ov); prop(x, y + 1, z, kind, f, v)
# ---------- caretaker: filing drawers to the ceiling, chains on hooks, a cat basket by the stove
LAMP['v'] = 3
for x in range(-4, 5):
    for y in (81, 82, 83) if abs(x) != 4 else (81, 82): prop(x, y, -24, 'file_drawers', 'south')
for z in (-22, -21): [prop(-4, y, z, 'file_drawers', 'east') for y in (81, 82)]
desk(0, 81, -22, 'south', 'spruce'); prop(0, 82, -22, 'desk_lamp', 'north', 1) if empty(0, 82, -22) else None; prop(1, 81, -22, 'round_table', 'north', 0); prop(1, 82, -22, 'book_pile', 'north', 1); chest(3, 81, -23, 'south', 'caretaker')
for x in (-3, 3): [put(x, y, -17, 'iron_chain[axis=y,waterlogged=false]') for y in (84, 85, 86)]
prop(-3, 81, -18, 'cushion', 'east', 0); prop(3, 81, -19, 'round_stove', 'west'); box(3, 82, -19, 3, 82, -19, 'barrier'); box(3, 83, -19, 3, 86, -19, 'polished_blackstone_wall'); prop(4, 83, -21, 'robe_hook', 'west', 3); hang(0, 85, -19, 87); rug(-1, -20, 1, -18, 81, 'brown')
for x in (-7, 7): lamps([(x, -17), (x, -32)], 88, 85); border(x - 1, -34, x + 2, -16, 81, 'polished_deepslate')
hang(0, 85, -30, 88); hang(-8, 85, -25, 88); hang(8, 85, -25, 88)
for x, v in ((-3, 0), (3, 1)): prop(x, 81, -35, 'stone_bust', 'south', v) if empty(x, 81, -35) else None
# ---------- staff room
rug6(-15, -26, 81, 3); round_set(-15, 81, -31, 4, 2, ('tea_set', 0), 'teacher_chair'); sofa3(-19, 81, -26, 'east', SLYTH, 3); prop(-12, 81, -26, 'armchair_ravenclaw', 'west'); prop(-12, 81, -24, 'armchair_gryffindor', 'west'); prop(-16, 81, -22, 'armchair_hufflepuff', 'north')
shelves(-20, -35, -14, -35, 81, 4, 7); cased([(-12, -35)], 81, 'wardrobe', 'south'); spot(-13, 81, -19, 'globe'); spot(-19, 81, -31, 'flower_vase', v=1); cased([(-20, -20), (-20, -19)], 81, 'glass_cabinet', 'east', 2); hang(-16, 85, -28, 88); hang(-16, 85, -20, 88)
for z in (-33, -22): prop(-11, 83, z, 'robe_hook', 'west', z % 4) if empty(-11, 83, z) and solid(-10, 83, z) else None
# ---------- trophies of the ground floor: glass cases along both walls, the great cup in the middle
cased([(11, z) for z in range(-34, -18, 2)], 81, 'glass_cabinet', 'east'); cased([(20, z) for z in range(-34, -18, 2)], 81, 'glass_cabinet', 'west', 1)
for z, v in ((-31, 0), (-26, 1), (-21, 2)): put(15, 81, z, 'chiseled_stone_bricks'); put(16, 81, z, 'chiseled_stone_bricks'); prop(15, 82, z, 'trophy_cup', 'south', v); prop(16, 82, z, 'trophy_cup', 'south', v + 1)
rug(14, -35, 17, -33, 81, 'red', 'yellow'); hang(16, 85, -30, 88); hang(16, 85, -22, 88); hang(13, 85, -26, 88)
# ---------- lobby between entrance, hall and Transfiguration
rug(26, 19, 44, 20, 81, 'red'); rug(39, 12, 41, 26, 81, 'red'); ribs(24, 11, 45, 28, 88, (31, 38), (16, 23), deep=2)
for x, z in ((31, 16), (38, 16), (31, 23), (38, 23)): pillar(x, z, 81, 85); [put(x + dx, 86, z + dz, stairs('polished_andesite', OPP[f], 'top')) if empty(x + dx, 86, z + dz) else None for f, (dx, dz) in DIRS.items()]; box(x, 86, z, x, 88, z, 'polished_andesite')
for x, z in ((27, 14), (27, 25), (35, 19), (43, 14), (43, 25)): chandelier(x, 85, z, 89, 2, 0) if (x, z) == (35, 19) else hang(x, 85, z, 89)
for x, v in ((28, 0), (32, 2), (35, 3)): prop(x, 82, 11, 'notice_board', 'south', v) if solid(x, 82, 10) else None
sign(30, 83, 11, 'south', 'Hogwarts', 'School notices', 'Feast at six,', 'pudding at seven'); sign(30, 82, 11, 'south', 'No magic', 'in corridors.', '', 'A. Filch')
for x in (26, 28, 34): prop(x, 81, 28, 'bench', 'north', 1); prop(x + 1, 81, 28, 'bench', 'north', 1)
statue3(43, 81, 28, 'north', 1)

# ---------- charms: two raised rows of long desks on either side of a clear floor, feathers everywhere, cushions in the air
box(-55, 81, 11, -35, 86, 11, 'spruce_planks'); boards(83, 12, 'south', -49, -45, -41)
box(-55, 89, 11, -35, 89, 29, 'spruce_planks'); [put(x, 88, z, axis('stripped_dark_oak_log', 'x')) for z in (14, 20, 26) for x in range(-55, -34) if empty(x, 88, z)]
slabfloor(-55, 12, -35, 29, 80, 'spruce_planks'); fillm(disc(-45, 20, 6.2), 80, 80, 'smooth_stone')
for r_, b in ((6.1, 'waxed_exposed_cut_copper'), (4, 'polished_andesite'), (1, 'waxed_exposed_cut_copper')): fillm(ring(-45, 20, r_ - .7, r_), 80, 80, b)
for s, xw, f in ((1, -55, 'east'), (-1, -35, 'west')):
    for z in range(13, 30):
        if s < 0 and 17 <= z <= 23: continue
        for k in (0, 1): put(xw + s * k, 81, z, 'spruce_planks')
        if z in (13, 29): put(xw + s * 2, 81, z, stairs('spruce', 'west' if s > 0 else 'east')); continue
        prop(xw + s, 82, z, 'school_desk', OPP[f], 0 if z % 3 else 1); prop(xw, 82, z, 'chair', f, 1) if z % 2 else None
        prop(xw + s * 3, 81, z, 'school_desk', OPP[f], 0 if z % 3 else 1); prop(xw + s * 2, 81, z, 'chair', f, 1) if z % 2 else None
        for q, y in ((1, 83), (3, 82)): prop(xw + s * q, y, z, ('parchment', 'open_book', 'parchment', 'book_pile')[(z + q) % 4], OPP[f], z) if (z + q) % 3 else None
mark('castle.mover.cushion', (-49, 86, 16), (-41, 87, 24), (-47, 87, 24), (-42, 85, 15), (-45, 86, 20), (-50, 87, 21), (-40, 86, 19))
lamps([(-51, 14), (-39, 14), (-51, 26), (-39, 26), (-45, 27)], 89, 86); shelves(-51, 29, -48, 29, 81, 4, 3); shelves(-42, 29, -39, 29, 81, 4, 4); spot(-48, 81, 14, 'book_pile', 'south', 3); spot(-42, 81, 13, 'globe', 'south')
LAMP['v'] = 0; border(-55, 4, -35, 9, 81, 'yellow_terracotta'); lamps([(-52, 7), (-45, 7), (-38, 7)], 89, 86); LAMP['v'] = 3
for x, v in ((-49, 1), (-41, 2)): prop(x, 81, 4, 'stone_bust', 'south', v); tapestry(x + 4, 84, 4, 'south', 3)
shelves(-55, 36, -50, 36, 81, 4, 5); chest(-37, 81, 36, 'north', 'feathers'); cased([(x, 36) for x in (-47, -46, -44, -43)], 81, 'wardrobe', 'north'); junk = [(-53, 32), (-51, 32), (-40, 35)]; [prop(x, 81, z, 'junk_heap', 'north', i) for i, (x, z) in enumerate(junk)]; lamps([(-45, 33), (-52, 33), (-38, 33)], 89, 86); round_set(-45, 81, 33, 4, 0, ('parchment', 1))
border(-32, 15, -21, 25, 81, 'yellow_terracotta'); lamps([(-26, 17), (-26, 23)], 89, 86); lamps([(-26, 17), (-26, 23)], 99, 96); rug(-32, 19, -21, 21, 81, 'yellow'); border(-32, 15, -21, 25, 91, 'cinnabar'); rug(-32, 19, -21, 21, 91, 'red')

# ---------- defence: a long dark hall; a dragon's bones swim on chains under the beams, the wardrobe by the board is not always quiet
beams(-55, -35, 11, 29, 101, 5); box(-55, 90, 11, -35, 90, 29, 'dark_oak_planks'); fillm(disc(-45, 20, 7), 90, 90, 'polished_deepslate'); fillm(ring(-45, 20, 6.1, 7), 90, 90, 'polished_andesite'); fillm(ring(-45, 20, 2.2, 3), 90, 90, 'polished_blackstone')
for i, k in enumerate((0, 1, 1, 3, 6, 2, 2, 2, 3, 4, 4, 4, 5, 5)):
    x, z = -45 + round(1.3 * sin(i / 2.4)), 13 + i; prop(x, 98, z, 'dragon_bones', 'north', k); [put(x, y, z, 'iron_chain[axis=y,waterlogged=false]') for y in range(99, 103) if empty(x, y, z)] if i in (1, 5, 8, 12) else None
box(-55, 91, 11, -35, 97, 11, 'dark_oak_planks'); box(-46, 91, 12, -44, 92, 12, 'barrier'); mark('castle.mover.wardrobe', (-45, 91, 12)); boards(93, 12, 'south', -49); tapestry(-41, 94, 12, 'south', 5)
desk(-53, 91, 13, 'south', 'dark_oak'); prop(-53, 92, 13, 'desk_lamp', 'north', 1) if empty(-53, 92, 13) else None; prop(-54, 91, 13, 'round_table', 'north', 3); prop(-54, 92, 13, 'candle_skull', 'south')
for x, f in ((-55, 'east'), (-35, 'west')):
    for z in (16, 18, 22, 24, 26, 28):
        if x == -35 and 17 <= z <= 23 or x == -55 and 18 < z < 23: continue
        b = {16: 'training_dummy', 24: 'training_dummy'}.get(z)
        if b: block3(x, 91, z, b, f, 0)
        else: spot(x, 91, z, *(('birdcage', f, z), ('crystal_ball', f), ('candle_skull', f), ('birdcage', f, z + 1))[z // 2 % 4], on='school_desk', ov=3)
for z in (15, 21, 27): sconce(-55, 94, z, 'east', 1)
for z in (15, 26): sconce(-35, 94, z, 'west', 1)
lamps([(-51, 15), (-39, 15), (-51, 25), (-39, 25)], 101, 96); chest(-37, 91, 29, 'north', 'defence')
block3(-39, 91, 29, 'seven_lock_trunk', 'north', 0, 0, 0, 1); spot(-42, 91, 29, 'dark_detector', 'north', 0); spot(-43, 91, 29, 'dark_detector', 'north', 1)
for i in range(5):                                                # the stair to the teacher's own door, up in the corner
    for z in (12, 13): put(-39 + i, 91 + i, z, stairs('dark_oak', 'east')) if i < 4 else put(-35, 94, z, 'dark_oak_planks'); [put(-39 + i, y, z, 'dark_oak_planks') for y in range(91, 91 + min(i, 3)) if i < 4]
    (put(-39 + i, 92 + i, 14, 'dark_oak_fence'), [put(-39 + i, y, 14, 'dark_oak_planks') for y in range(91, 92 + i)]) if i < 4 else None
put(-35, 94, 14, 'dark_oak_planks'); put(-35, 95, 14, 'dark_oak_fence'); [put(-35, y, z, 'dark_oak_planks') for y in (91, 92, 93) for z in (12, 13, 14)]; door(-34, 95, 13, 'west', 'dark_oak')
# the inspector's room: fussy, pink, far too tidy
def pink(y, a, x, z): return 'pink_terracotta' if y < 92 else 'cherry_planks' if y < 93 or y == 96 else 'pink_wool' if int(a * 9) % 2 else 'pink_concrete'
lining(-62, 20, 4, 91, 98, pink); fillm(disc(-62, 20, 4), 91, 91, 'white_carpet'); fillm(disc(-62, 20, 3), 91, 91, 'pink_carpet')
for x, z in ((-65, 20), (-65, 21)): put(x, 91, z, 'air'); prop(x, 91, z, 'school_desk', 'west', 2); 
put(-66, 91, 20, 'air'); prop(-66, 91, 20, 'teacher_chair', 'east', 4); prop(-65, 92, 20, 'parchment', 'west', 0); prop(-65, 92, 21, 'flower_vase', 'west', 1)
for x, z in ((-62, 23), (-62, 17)): put(x, 91, z, 'air'); prop(x, 91, z, 'round_table', 'north', 4); prop(x, 92, z, 'flower_vase' if z > 20 else 'tea_set', 'north', 2)
for i, a, x, z in around(-62, 20, 3.9, 20, .05):
    f = facing_to(x, z, -62, 20); dx, dz = DIRS[f]
    for y in (93, 94): prop(x, y, z, 'kitten_plate', f, i + y) if empty(x, y, z) and solid(x - dx, y, z - dz) else None
hang(-62, 95, 20, 99)
shelves(-55, 4, -48, 4, 91, 4, 9); lamps([(-45, 7), (-52, 7), (-38, 7)], 99, 96); lamps([(-45, 33), (-52, 33), (-38, 33)], 99, 96)
for x in (-53, -50, -40, -37): desk(x, 91, 33, 'south', 'spruce'); prop(x, 92, 33, ('open_book', 'parchment')[x % 2], 'north', x)
round_set(-42, 91, 6, 4, 0, ('chess_board', 0)); cased([(x, 36) for x in (-48, -47, -43, -42)], 91, 'glass_cabinet', 'north', 2)

# ---------- transfiguration: strict rows of desks, a great square of inlaid stone, cages with things that are half something else
slabfloor(47, 11, 64, 28, 80, 'stone_bricks')
for i in range(47, 65):
    for j in range(11, 29):
        m = max(abs(i - 55), abs(j - 20))
        if i in (47, 64) or j in (11, 28): put(i, 80, j, 'dark_prismarine')
        elif m == 6 or m == 3: put(i, 80, j, 'polished_deepslate')
        elif m < 6 and abs(i - 55) == abs(j - 20): put(i, 80, j, 'polished_andesite')
        elif m < 3: put(i, 80, j, 'smooth_stone')
box(47, 81, 11, 64, 85, 11, 'dark_oak_planks'); box(54, 81, 13, 56, 81, 15, 'polished_andesite'); boards(83, 12, 'south', 50, 55, 60)
for x0, x1 in ((48, 49), (62, 63)):
    for z in (17, 20, 23, 26):
        for x in (x0, x1): desk(x, 81, z, 'north', 'dark_oak'); prop(x, 82, z, ('birdcage', 'parchment', 'flower_vase', 'open_book', 'birdcage', 'book_pile')[(x + z) % 6], 'south', x + z)
desk(59, 81, 14, 'south', 'dark_oak'); prop(59, 82, 14, 'desk_lamp', 'north', 1); prop(61, 81, 13, 'stool'); prop(61, 82, 13, 'cushion', 'north', 0)
for z in (15, 18, 21, 24): spot(64, 81, z, 'birdcage', 'west', z, on='round_table', ov=3) if floor_at(64, 81, z) else None
lamps([(50, 14), (60, 14), (50, 25), (60, 25), (55, 26)], 90, 87); cased([(54, 28), (55, 28), (56, 28)], 81, 'glass_cabinet', 'north', 1)
# scriptorium and reading room above
for r_, (x0, x1) in enumerate(((24, 42), (44, 64))):
    for x in range(x0 + 2, x1 - 1, 4):
        for z in (14, 18): desk(x, 91, z, 'north', 'spruce'); prop(x, 92, z, ('open_book', 'parchment', 'desk_lamp', 'book_pile')[(x // 4 + z) % 4], 'south', x % 3)
    lamps([(x0 + 4, 16), (x1 - 4, 16), ((x0 + x1) // 2, 21)], 100, 96); shelves(x0, 11, x1, 11, 91, 4, 11 + r_)
LAMP['v'] = 1; border(21, 25, 64, 28, 91, 'brown_terracotta'); lamps([(26, 27), (34, 27), (42, 27), (49, 27), (57, 27), (63, 27)], 99, 95); LAMP['v'] = 3
for x in range(43, 48): box(x, 91, 29, x, 95, 29, 'white_terracotta' if x % 2 else 'calcite')
