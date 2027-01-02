# ---------- library: a well of galleries, long tables with green lamps, tall windows to the lake
for y in (96, 101):
    for a, b, c, d in ((33, 32, 36, 54), (54, 32, 57, 54), (33, 32, 57, 34), (33, 52, 57, 54)): box(a, y - 1, b, c, y - 1, d, 'spruce_planks')
    for x in range(37, 54): prop(x, y, 34, 'balustrade', 'south', 3); prop(x, y, 52, 'balustrade', 'north', 3)
    for z in range(35, 52): prop(36, y, z, 'balustrade', 'east', 3); prop(54, y, z, 'balustrade', 'west', 3)
    for x, z in ((36, 34), (54, 34), (36, 52), (54, 52)): put(x, y, z, 'stripped_spruce_log[axis=y]'); put(x, y + 1, z, 'spruce_slab[type=bottom,waterlogged=false]')
for y in (91, 96, 101):
    h_ = 4 if y < 101 else 3
    for z in range(33, 54, 3):
        shelves(33, z, 34, z, y, h_, y) if y == 91 else shelves(33, z, 33, z, y, h_, y); (shelves(56, z, 57, z, y, h_, y + 1) if y == 91 else shelves(57, z, 57, z, y, h_, y + 1))
        if y == 91:                                               # carved ends of the cases
            for x in (35, 55): box(x, y, z, x, y + h_ - 2, z, 'stripped_dark_oak_log[axis=y]'); put(x, y + h_ - 1, z, stairs('dark_oak', 'west' if x < 45 else 'east', 'bottom'))
    for x in range(39, 53, 3): (shelves(x, 54, x, 54, y, h_, y + 2) if not (y == 91 and x in (45, 51)) else None)
for y in range(105, 121):
    fillm(rect(33, 32, 57, 54) & (y <= 105 + 13 * np.clip(1 - np.maximum(np.abs(GX - 45) / 14.0, (np.abs(GZ - 43) - 1) / 13.0), 0, 1) ** 1.35 - 2), y, y, 'air')
flight(39, 91, 48, 'west', 5, 3, 'spruce', 'spruce_planks'); box(34, 95, 47, 36, 95, 49, 'spruce_planks')
for z in (47, 48, 49): put(36, 96, z, 'air'); put(35, 96, z, 'air')
flight(51, 96, 33, 'east', 5, 2, 'spruce', 'spruce_planks'); carve(51, 101, 32, 55, 103, 33); [put(x, 101, 34, 'spruce_fence') for x in range(50, 56)]; put(54, 101, 34, 'air'); box(56, 100, 32, 57, 100, 34, 'spruce_planks'); carve(56, 101, 32, 57, 103, 35); put(54, 101, 35, 'spruce_fence')
def reading(i, k): return ('desk_lamp', 0) if i % 3 == 1 and k == 0 else (('open_book', i), ('book_pile', i + k), ('parchment', i), None, ('open_book', 1))[(i * 2 + k * 3) % 5]
for z in (35, 39, 43):
    for x in (38, 47): table2(x, z, 5, 91, 'x', 3, reading, 'chair', sv=0)
for (x, z), v in zip(((37, 34), (53, 34), (53, 46), (43, 54), (47, 54)), (0, 1, 2, 1, 0)): prop(x, 91, z, 'stone_bust', 'south' if z < 40 else 'west' if x > 50 else 'north', v) if floor_at(x, 91, z) else None
for x, z in ((37, 46), (53, 38)): spot(x, 91, z, 'globe', on='round_table', ov=0)
for x, z in ((44, 47), (46, 47)): spot(x, 91, z, 'book_pile', v=x, on='stool')
for z in (34, 40, 52): [put(35, y, z, 'ladder[facing=east,waterlogged=false]') for y in (91, 92, 93)] if all(empty(35, y, z) and solid(34, y, z) for y in (91, 92, 93)) else None
mark('castle.mover.book', (41, 98, 38), (49, 99, 41), (44, 101, 45), (47, 97, 36), (42, 103, 42), (50, 102, 46))
chandelier(45, 101, 43, 115, 3, 2)
for x, z in ((35, 35), (35, 44), (35, 51), (55, 35), (55, 44), (55, 50), (42, 53), (48, 53), (43, 33)): (hang(x, 94, z, 95), hang(x, 99, z, 100))
lectern(56, 91, 32, 'south', 'On Shutting Doors', 'Speak to a door as you would to a guest who has stayed too long: kindly, and once.')
lectern(45, 91, 47, 'north', 'Four Founders, One Roof', 'Four friends chose a rock above a black lake because nobody else wanted it.\n\nThey agreed about the view and about very little after that.', 'Gryffindor asked for brave pupils, Ravenclaw for clever ones, Slytherin for hungry ones. Hufflepuff took the rest, and says to this day that she got the best of the bargain.')
# restricted section below, behind a grille: stair from the library's north-east corner
carve(50, 91, 50, 52, 94, 51); 
for i in range(10): x = 50 - i; carve(x, 81 + 9 - i, 50, x, 95 - i if i > 3 else 94, 51); [put(x, 90 - i, z, stairs('polished_deepslate', 'east')) for z in (50, 51)]; box(x, 89 - i, 50, x, 89 - i, 51, 'polished_deepslate')
for x in range(41, 51): put(x, 91, 49, 'iron_bars'); put(x, 92, 49, 'iron_bars'); put(x, 91, 52, 'iron_bars'); put(x, 92, 52, 'iron_bars')
for z in (50, 51): put(40, 91, z, 'iron_bars'); put(40, 92, z, 'iron_bars')
ribs(33, 32, 57, 54, 88, (41, 49), (40, 47), 'polished_deepslate', 'deepslate_tiles', 2)
for x, z in ((41, 40), (49, 40), (41, 47)): box(x, 81, z, x, 86, z, 'polished_deepslate') if all(empty(x, y, z) for y in (81, 82)) else None
for z in range(34, 54, 4):
    for x0 in (34, 45, 53): shelves(x0, z, x0 + 3, z, 81, 5, z) if not (z > 48 and x0 == 45) else None
    for x in (34, 37, 53, 56): [put(x, y, z + 1, 'iron_chain[axis=y,waterlogged=false]') for y in range(82, 86) if empty(x, y, z + 1)]
for x in range(50, 53): [put(x, y, 38, 'iron_bars') for y in range(81, 88) if empty(x, y, 38)] if x != 51 else None
lamps([(43, 36), (43, 44), (51, 41), (51, 48)], 89, 84, 'soul_lantern'); put(56, 81, 53, 'crying_obsidian'); lectern(56, 81, 52, 'north', 'Do Not', 'Thank you for not reading this book.\n\nIt has been a long century and it bites.')
spot(43, 81, 40, 'candle_skull'); spot(39, 81, 44, 'open_book', v=2)

# ---------- hospital wing: white stone, iron beds between folding screens, flowers and bottles
slabfloor(-14, 3, 14, 16, 90, 'calcite', 'smooth_quartz', 2); ribs(-14, 3, 14, 16, 99, (-7, 7), (), 'smooth_quartz', 'calcite', 3)
for x in (-13, -9, -5, 5, 9, 13):
    bed(x, 91, 5, 'north', 'white'); bed(x, 91, 14, 'south', 'white')
    for z, f in ((4, 'south'), (15, 'north')):
        if x < 12 and floor_at(x + 1, 91, z): prop(x + 1, 91, z, 'spindly_table'); prop(x + 1, 92, z, ('flower_vase', 'potion_rack', 'jug')[(x + z) % 3], f, x)
for x in (-11, -7, 7, 11):
    for z in (5, 14): prop(x, 91, z, 'folding_screen', 'east') if floor_at(x, 91, z) else None
bed(0, 91, 6, 'north', 'light_blue'); chandelier(0, 97, 10, 101, 2, 3); lamps([(-10, 9), (10, 9)], 100, 96); [put(x, 91, z, 'white_carpet') for x in range(-12, 13) for z in (9, 10) if empty(x, 91, z)]
cased([(-2, 16), (-1, 16), (1, 16), (2, 16)], 91, 'glass_cabinet', 'north', 3); jars([(0, 16)], (92, 93), 'north'); spot(-3, 91, 5, 'flower_vase', v=3); spot(3, 91, 5, 'potion_rack', v=1)
for x in (-11, 11): pointed(x, 93, 17, 'south', 3, 5, depth=1)                   # two real windows over the court
# ---------- map room
for x in (-9, -3, 3, 9): desk(x, 91, -25, 'north', 'spruce'); prop(x, 92, -25, 'parchment', 'south', x); spot(x + 1, 91, -25, 'globe' if x % 2 else 'scales', 'south', on='round_table', ov=0)
for i in range(-7, 8):                                          # a floor map of the bay
    for j in range(-3, 4):
        n_ = float(smooth(41, i * 3, j * 3, 7)); put(i, 90, -31 + j, 'cyan_terracotta' if n_ < .45 else 'light_blue_terracotta' if n_ < .52 else 'yellow_terracotta' if n_ < .58 else 'green_terracotta')
shelves(-15, -17, -4, -17, 91, 4, 13); shelves(4, -17, 14, -17, 91, 4, 14); lamps([(-10, -22), (10, -22), (0, -22), (-10, -31), (10, -31)], 99, 95); round_set(0, 91, -20, 4, 0, ('parchment', 2)); [prop(x, 91, -34, 'telescope', 'north') for x in (-12, 12) if floor_at(x, 91, -34)]
for x in (-18, 18): LAMP['v'] = 0 if x < 0 else 1; lamps([(x, -30), (x, -20), (x, -8), (x, 6), (x, 16), (x, 26)], 99, 95); LAMP['v'] = 3; rug(x - 1, -34, x + 1, 29, 91, 'light_blue' if x < 0 else 'brown'); lamps([(x, -10), (x, 0)], 110, 106)
lamps([(-12, 24), (12, 24)], 99, 95); round_set(-12, 91, 20, 4, 0, ('scales', 0)); round_set(12, 91, 20, 4, 0, ('book_pile', 2)); junk = [(-14, 29), (-12, 29), (14, 29)]; [prop(x, 91, z, 'junk_heap', 'north', i) for i, (x, z) in enumerate(junk) if floor_at(x, 91, z)]
# ---------- clock stair and clock room
for z in (21, 25, 29): put(-5 if z != 25 else 0, 100, z, 'air')
for y in range(92, 109): put(0, y, 25, 'iron_chain[axis=y,waterlogged=false]')
put(0, 93, 25, 'gold_block'); put(0, 92, 25, 'gold_block'); hang(4, 116, 24, 119); hang(-4, 116, 24, 119)
for x in range(-3, 4):                                           # works behind the dial
    for y in range(112, 119):
        q = (x * x + (y - 115) ** 2) ** .5
        if 2.3 < q < 3.3: put(x, y, 30, 'waxed_exposed_cut_copper')
put(0, 115, 30, 'gold_block'); chest(-4, 111, 21, 'south', 'clock')
# ---------- seventh floor of the keep: gallery with two fountains, study hall
lamps([(-12, -30), (0, -30), (12, -30), (-12, -20), (0, -20), (12, -20)], 110, 106); rug(-2, -34, 2, -17, 101, 'red', 'yellow')
for x in (-18, -14, 14, 18): pillar(x, -25, 101, 109)
for x in (-9, 9): box(x - 1, 101, -26, x + 1, 101, -24, 'polished_andesite'); put(x, 101, -25, 'water[level=0]'); put(x, 100, -25, 'sea_lantern')
for x in (-5, 5): statue3(x, 101, -34, 'south', 0 if x < 0 else 3)
for x in (-18, -12, 4, 10): table2(x, 12, 5, 101, 'x', 2 if x < 0 else 1, reading, 'chair', sv=0)
lamps([(-16, 9), (-8, 9), (0, 9), (8, 9), (16, 9)], 110, 106); shelves(-13, 3, 13, 3, 101, 5, 15); rug(-14, 6, 14, 8, 101, 'light_blue')

# ---------- potions: walls of bottles, ribbed vaults, a drain along the floor, bundles drying overhead
slabfloor(-50, -33, -30, -18, 70, 'mud_bricks', 'packed_mud', 1)
CAULD = [(-45, -27), (-42, -27), (-39, -27), (-36, -27)]
for x, z in CAULD:
    put(x, 71, z, 'four_houses:cauldron'); put(x, 70, z, 'magma_block'); prop(x, 71, z + 2, 'school_desk', 'south', 4); prop(x, 72, z + 2, ('mortar', 'scales', 'potion_rack', 'mortar')[x % 4], 'south', x); prop(x + 1, 71, z + 2, 'school_desk', 'south', 4); prop(x + 1, 72, z + 2, 'potion_rack' if x % 2 else 'parchment', 'south', x)
ribs(-50, -33, -30, -18, 77, (-44, -37), (-25,), 'polished_deepslate', 'tuff_bricks', 2)
jars([(x, -33) for x in range(-50, -29)], range(71, 77), 'south'); jars([(-50, z) for z in range(-31, -18)], (72, 73, 74, 75), 'east')
for z in range(-31, -18): put(-50, 71, z, 'spruce_planks') if empty(-50, 71, z) else None
for x in range(-48, -31): put(x, 70, -23, 'deepslate_tile_slab[type=bottom,waterlogged=false]')
for x in (-46, -43, -37, -34): desk(x, 71, -20, 'north', 'dark_oak'); prop(x, 72, -20, ('potion_rack', 'open_book', 'mortar', 'parchment')[x % 4], 'south', x)
for x, z in ((-47, -29), (-41, -31), (-34, -29), (-47, -22), (-40, -19), (-34, -24)): prop(x, 76, z, 'hanging_herbs', 'north', x) if empty(x, 76, z) else None
LAMP['v'] = 1; lamps([(-47, -24), (-40, -22), (-33, -25)], 78, 75); lamps([(-40, -29)], 78, 75); LAMP['v'] = 3
for x in (-48, -32): sconce(x, 74, -18, 'north', 2)
put(-32, 71, -19, 'spruce_planks'); chest(-31, 71, -20, 'west', 'potions'); jars([(-31, -19)], (71, 72, 73), 'north')
box(-31, 71, -31, -30, 73, -30, 'spruce_planks'); chest(-30, 71, -32, 'west', 'cupboard')
# ---------- undercroft: four fat pillars under low vaults, casks, things under sheets; three candle wheels that can fall
ribs(-51, -55, -29, -35, 79, (-46, -34), (-51, -39), 'polished_deepslate', 'tuff_bricks', 3)
for x in (-46, -34):
    for z in (-51, -39): box(x - 1, 71, z - 1, x + 1, 79, z + 1, 'tuff_bricks'); box(x - 1, 71, z - 1, x + 1, 71, z + 1, 'polished_deepslate'); box(x - 1, 76, z - 1, x + 1, 76, z + 1, 'polished_deepslate'); [put(x + dx * 2, 77, z + dz * 2, stairs('tuff_brick', OPP[f], 'top')) for f, (dx, dz) in DIRS.items()]
CH = [(-40, 77, -50), (-45, 77, -44), (-35, 77, -44)]
for x, y, z in CH: chandelier(x, y, z, 80, 2, 0)
for i, (x, z, f) in enumerate(((-51, -36, 'east'), (-51, -37, 'east'), (-50, -35, 'north'), (-51, -55, 'east'), (-50, -55, 'south'), (-49, -55, 'south'), (-29, -55, 'west'), (-30, -55, 'south'), (-29, -54, 'west'), (-29, -36, 'west'))): prop(x, 71, z, 'great_barrel', f, i); prop(x, 72, z, 'great_barrel', f, i + 1) if i % 3 == 0 else None
for x, z, f in ((-42, -55, 'south'), (-36, -55, 'south'), (-32, -35, 'north'), (-47, -35, 'north')): statue3(x, 71, z, f, 4) if floor_at(x, 71, z) else None
for x, z in ((-43, -41), (-37, -47), (-48, -46), (-33, -52)): prop(x, 71, z, 'bone_pile', 'north', x) if x % 2 else setp(x, 71, z, 'junk_heap', 'north', 4)
lamps([(-40, -37)], 80, 76); hang(-53, 73, -45, 75); lamps([(-52, -60), (-45, -60), (-38, -60)], 76, 74, 'soul_lantern')
# ---------- cellar passages
for x in range(-42, 55, 8): hang(x, 74, 10, 76, 'soul_lantern' if x < -20 else 'lantern')
for z in range(-46, 6, 8): hang(-26, 74, z, 76, 'soul_lantern')
hang(-47, 74, 5, 76); LAMP['v'] = 2; hang(55, 74, -2, 76); hang(55, 74, 7, 76); LAMP['v'] = 3
for s in (-17, 17): hang(s, 74, 15, 76)
for x in range(-40, 54, 9): (prop(x, 71, 8, 'great_barrel', 'south', x) if solid(x, 72, 7) else None) if x > 0 and floor_at(x, 71, 8) else None
for x in (-52, -54): sconce(x, 73 - (abs(x) - 50), 2, 'south', 2)
for z, y in ((-6, 71), (-5, 71), (5, 71), (6, 71), (0, 71)):          # a stack of casks by the door that is none of them
    for q in ((0, 1) if z != 0 else (0,)): prop(57 if z > 0 or z == -6 else 53, y + q, z, 'great_barrel', 'west' if z > 0 or z == -6 else 'east', z + q) if empty(57 if z > 0 or z == -6 else 53, y + q, z) else None
# ---------- kitchens: four long tables exactly below the four above, a range with copper, two bread hearths
def larder(tx):
    return lambda i, k: (('platter', 1 + (i + k * 3 + tx) % 7), None, ('mortar', 0), ('platter', 5), ('jug', 0), ('platter', 1 + (i * 2 + tx) % 7), ('scales', 0), ('place_setting', 0))[(i + k * 4 + tx) % 8]
slabfloor(28, -24, 52, 4, 70, 'mud_bricks', 'packed_mud', 1)
for tx, h in TABLES: table2(tx, -18, 17, 71, 'z', HN_[h], larder(tx), None)
box(29, 76, -24, 51, 77, -23, 'bricks'); [put(x, 75, -23, stairs('brick', 'north', 'top')) for x in range(29, 52)]
for x in range(30, 51, 3): put(x, 71, -24, ['smoker[facing=south,lit=true]', 'furnace[facing=south,lit=true]', 'blast_furnace[facing=south,lit=false]'][x % 3]); put(x + 1, 71, -24, 'water_cauldron[level=3]'); put(x - 1, 71, -24, 'bricks'); prop(x - 1, 72, -24, ('jug', 'mortar', 'platter')[x % 3], 'south', 1)
for x in range(31, 51, 4): prop(x, 74, -24, 'pan_rack', 'south', x)
hearth(28, 71, -10, 'east', w=2, h=4); hearth(52, 71, -14, 'west', w=2, h=4)
for z in (-20, -3, 1): prop(28, 74, z, 'pan_rack', 'east', z) if solid(27, 74, z) else None; prop(52, 74, z, 'pan_rack', 'west', z + 1) if solid(53, 74, z) else None
for i, (x, z, f) in enumerate(((28, 3, 'east'), (28, 2, 'east'), (29, 4, 'north'), (52, 3, 'west'), (52, 2, 'west'), (51, 4, 'north'), (28, -22, 'east'), (52, -22, 'west'))): prop(x, 71, z, 'great_barrel', f, i)
for x in (33, 46): [prop(x, 77, z, 'hanging_herbs', 'north', z) for z in (-15, -9, -3)]
LAMP['v'] = 2; lamps([(38, -18), (42, -18), (33, -12), (47, -12), (38, -6), (42, -6), (40, 2), (40, -12)], 78, 75); LAMP['v'] = 3; rug(39, -22, 41, 3, 71, 'orange', 'brown')
arch(38, 5, 42, 7, 71, 4)
# ---------- star tower landings
for y in range(91, 140, 10): spot(92, y, 2, 'candelabra', v=1); spot(93, y, 0, 'globe' if y % 20 == 11 else 'crystal_ball')
hang(90, 84, 0, 90)
