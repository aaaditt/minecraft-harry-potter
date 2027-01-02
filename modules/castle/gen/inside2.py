# House rooms, towers, the north range and the secrets.
def sofa(x, z, y, face, n, kind):
    dx, dz = DIRS[RIGHT[face]]
    for i in range(n): put(x + dx * i, y, z + dz * i, stairs(kind, OPP[face]))
def rail_hole(cx, cz, r0, r1, y, a_from, a_to, b):
    """Fence round the open part of a ring stair on the floor whose feet height is y."""
    for x in range(cx - r1 - 2, cx + r1 + 3):
        for z in range(cz - r1 - 2, cz + r1 + 3):
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** .5
            if (r1 + .35 < d <= r1 + 1.35 or r0 - .65 < d <= r0 + .35) and empty(x, y, z) and not empty(x, y - 1, z) and any(empty(x + i, y - 1, z + k) for i, k in DIRS.values()): put(x, y, z, b)
def dorm(cx, cz, r, y, c, wood, n=6, off=0.0):
    for i, a, x, z in around(cx, cz, r, n, off):
        f = min(DIRS, key=lambda k: -(DIRS[k][0] * cos(a) + DIRS[k][1] * sin(a))); dx, dz = DIRS[f]
        if not all(empty(x + dx * j, y, z + dz * j) and not empty(x + dx * j, y - 1, z + dz * j) for j in (0, 1)): continue
        bed(x, y, z, f, c); tx, tz = x + DIRS[RIGHT[f]][0], z + DIRS[RIGHT[f]][1]
        if empty(tx, y, tz) and not empty(tx, y - 1, tz): put(tx, y, tz, 'hogwarts_saga:school_trunk[facing=%s]' % OPP[f])
        if empty(x + DIRS[LEFT[f]][0], y, z + DIRS[LEFT[f]][1]): put(x + DIRS[LEFT[f]][0], y, z + DIRS[LEFT[f]][1], f'{wood}_planks'); put(x + DIRS[LEFT[f]][0], y + 1, z + DIRS[LEFT[f]][1], 'candle[candles=2,lit=true,waterlogged=false]')

def round_wall(cx, cz, R, ys, seed=0, gap=3, only=None):
    """Portraits on a round wall, wherever a flat bit of wall faces the room."""
    d = dist(cx, cz); last = {}
    for y in ys:
        for x, z in np.argwhere((d <= R + .35) & (d > R - 1.6)):
            x, z = int(x) + X0, int(z) + Z0
            for f, (dx, dz) in DIRS.items():
                if not (empty(x, y, z) and not empty(x - dx, y, z - dz) and is_full(split(get(x - dx, y, z - dz))[0].split(':')[-1]) and 'glass' not in get(x - dx, y, z - dz) and dx * (cx - x) + dz * (cz - z) > R * .6): continue
                if any(abs(x - q[0]) + abs(z - q[1]) < gap for q in last.get(y, [])) or (only and not only(x, z)): continue
                last.setdefault(y, []).append((x, z)); portrait(x, y, z, f, x * 7 + z * 3 + y + seed); break
def pattern(rows, x0, y, z0, pal):
    for i, p in enumerate(rows):
        for j, ch in enumerate(p):
            if ch in pal: put(x0 + j, y, z0 + i, pal[ch])
def statue(x, y, z, face, colour, metal='golden'):
    """A robed figure on a plinth."""
    put(x, y, z, 'chiseled_stone_bricks'); yaw = {'south': 0.0, 'west': 90.0, 'north': 180.0, 'east': -90.0}[face]; robe = lambda n: {'id': 'minecraft:leather_' + n, 'count': 1, 'components': {'minecraft:dyed_color': colour}}
    entity(x + .5, y + 1, z + .5, {'id': 'minecraft:armor_stand', 'Invulnerable': N.Byte(1), 'NoGravity': N.Byte(1), 'ShowArms': N.Byte(1), 'NoBasePlate': N.Byte(1), 'DisabledSlots': 4144959, 'Rotation': [N.Float(yaw), N.Float(0.0)], 'equipment': {'head': {'id': f'minecraft:{metal}_helmet', 'count': 1}, 'chest': robe('chestplate'), 'legs': robe('leggings'), 'feet': robe('boots'), 'mainhand': {'id': 'minecraft:book', 'count': 1}}})

exec(open(HERE / 'houses.py', encoding='utf-8').read())
for cx, r in ((70, 12), (-70, 11)):
    box(cx - 0, 90, -60, cx, 90, -60, WOOD)
    for i, a, x, z in around(cx, -60, 5, 4, .4): hang(x, 87, z, 90)
fillm(disc(70, -60, 3), 81, 81, 'red_carpet'); [put(x, 81, z, b) for x, z, b in ((66, -64, 'note_block'), (74, -64, 'jukebox[has_record=false]'), (70, -66, 'note_block'), (75, -58, 'bell[attachment=floor,facing=north,powered=false]'))]
[put(x, 81, z, b) for x, z, b in ((-66, -64, 'grindstone[face=floor,facing=north]'), (-74, -64, 'anvil[facing=north]'), (-70, -66, 'smithing_table'), (-75, -58, 'waxed_exposed_copper_golem_statue[copper_golem_pose=running,facing=east,waterlogged=false]'), (-70, -60, 'waxed_copper_block'))]
# landings in front of the two tower doors: wide enough to wait in, lit, with a place to sit
for s, h in ((1, GRYFF), (-1, RAVEN)):
    X = lambda x: s * x
    carve(min(X(58), X(63)), 101, -57, max(X(58), X(63)), 105, -50); box(min(X(58), X(63)), 100, -57, max(X(58), X(63)), 100, -50, 'polished_andesite'); box(min(X(58), X(63)), 106, -57, max(X(58), X(63)), 106, -50, 'dark_oak_planks')
    for x in range(48, 64):
        for z in (-55, -54, -53): put(X(x), 101, z, ('red' if s > 0 else 'blue') + '_carpet') if empty(X(x), 101, z) else None
    for z, f in ((-57, 'south'), (-50, 'north')):
        tapestry(X(60), 103, z, f, 0 if s > 0 else 1); portrait(X(62), 103, z, f, 5 + z); portrait(X(58), 103, z, f, 9 + z); prop(X(62), 101, z, 'bench', f, 1); prop(X(58), 101, z, 'stone_bust' if s < 0 else 'flower_vase', f, 0) if s < 0 else None
    LAMP['v'] = 2 if s > 0 else 0; hang(X(60), 104, -54, 106); LAMP['v'] = 3; banner = s * 57
    for z, f in ((-56, 'west' if s > 0 else 'east'), (-51, 'west' if s > 0 else 'east')): sconce(X(63), 103, z, f, 0 if s > 0 else 1)

# ---------- headmaster's tower: a well below, the spiral stair, a study on three round tiers
def rail_round(cx, cz, r, y, v, skip):
    """Carved balustrade along the edge of an opening in a round floor; `skip` is the cell where one steps off the stair."""
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            if (x - cx) ** 2 + (z - cz) ** 2 > (r + .35) ** 2 or not floor_at(x, y, z) or (x - skip[0]) ** 2 + (z - skip[1]) ** 2 < 7: continue
            for f, (dx, dz) in DIRS.items():
                if all(empty(x + dx, y - j, z + dz) for j in (0, 1, 2)): prop(x, y, z, 'balustrade', f, v); break
def headmaster():
    fillm(disc(0, -70, 3), 80, 80, 'water[level=0]'); fillm(ring(0, -70, 3, 4), 80, 80, 'waxed_exposed_cut_copper'); fillm(disc(0, -70, 3), 79, 79, 'sea_lantern')
    for i, a, x, z in around(0, -70, 5, 6, .5): prop(x, 81, z, 'brazier') if z < -65 else None
    d = dist(0, -70); hi = (GZ < -74) & (d <= 12.35)
    lining(0, -70, 12, 121, 133, lambda y, a, x, z: 'dark_oak_planks' if y < 124 or y in (128, 133) else 'stripped_dark_oak_log[axis=y]' if int(a / (2 * pi) * 40) % 5 == 0 else 'polished_deepslate' if y > 128 else 'stone_bricks')
    fillm(hi, 121, 121, 'dark_oak_planks'); fillm(hi & (d > 8.6) & (GZ < -78), 122, 122, 'dark_oak_planks')
    for x in range(-11, 12): put(x, 121, -74, stairs('dark_oak', 'north')) if x * x + 16 <= 12.35 ** 2 and empty(x, 121, -74) else None
    a0, dirn, s0, s1 = WAY[0]; e = a0 + dirn * (s1 + .22); rail_round(0, -70, 12, 121, 3, (round(10 * cos(e)), round(-70 + 10 * sin(e))))
    # the desk in the middle of the upper step, his chair behind it, both towards the visitor
    block3(0, 122, -76, 'headmaster_desk', 'north', 0, 0, 0, 1); prop(-1, 123, -76, 'desk_lamp', 'south', 1); prop(0, 122, -79, 'headmaster_throne', 'south') if empty(0, 122, -79) else prop(0, 123, -79, 'headmaster_throne', 'south')
    prop(2, 122, -77, 'golden_perch', 'south')
    put(8, 121, -72, 'chiseled_stone_bricks'); put(8, 122, -72, 'hogwarts_saga:pensieve')
    for x, v in ((-2, 2), (2, 3)): prop(x, 121, -72, 'teacher_chair', 'north', v)
    rug6(0, -67, 121, 4); at = []
    for a in (-.25, .42, .85, 1.25, pi + .12):                        # five thin-legged tables with silver things that never stand still
        x, z = round(9.6 * cos(a)), round(-70 + 9.6 * sin(a))
        if floor_at(x, 121, z): prop(x, 121, z, 'spindly_table'); at.append((x, 122, z))
    mark('castle.mover.instrument', *at)
    for x, f in ((-12, 'east'),): [(prop(x, 121, z, 'glass_cabinet', f, i), put(x, 122, z, 'barrier')) for i, z in enumerate((-71, -70, -69)) if empty(x, 121, z)]
    prop(-12, 124, -70, 'old_hat', 'east'); prop(12, 124, -70, 'sword_case', 'west')
    for i, a_, x, z in around(0, -70, 11.5, 22, .22):
        if z < -66 and abs(z + 70) > 1 and abs(x) > 1:
            y = next((q for q in (121, 122, 123) if empty(x, q, z) and not empty(x, q - 1, z)), None); shelves(x, z, x, z, y, 5, i) if y and i % 3 else None
    for x, z in ((-7, -76), (7, -76)): prop(x, 122, z, 'spindly_table') if floor_at(x, 122, z) else None; prop(x, 123, z, 'globe' if x < 0 else 'telescope', 'south') if empty(x, 123, z) and x < 0 else None
    for i, a_, x, z in around(0, -70, 7, 6, .1): hang(x, 128, z, 137)
    chandelier(0, 128, -70, 141, 3); round_wall(0, -70, 12, (125, 127, 130, 132), 0, 2)
    # the gargoyle's niche in the long gallery: deep and pointed, with a recess at its side into which it steps
    carve(-1, 101, -59, 1, 105, -58); carve(-4, 101, -58, 1, 104, -58); put(0, 106, -58, 'chiseled_stone_bricks')
    for x in range(-3, 4):
        for y in range(101, 109):
            ax = abs(x); edge = ax == 2 and y < 105 or ax + (y - 105) in (2, 3) and y >= 105 and ax <= 3
            if edge and not (x == -2 and y < 105): put(x, y, -58, 'polished_andesite')
    prop(3, 103, -57, 'wall_sconce', 'south', 1)
    prop(-5, 103, -57, 'wall_sconce', 'south', 1); mark('castle.mover.gargoyle', (0, 102, -58)); box(-2, 100, -58, 2, 100, -57, 'polished_deepslate')
headmaster()

# ---------- north range: ground corridor, third-floor gallery, the Long Gallery above
for y, c in ((81, 'andesite'), (101, 'red_terracotta')): border(-57, -57, 57, -51, y, c)
for x in range(-52, 57, 8):
    if not 12 < x < 28: hang(x, 85, -52, 89)
    hang(x, 85, -56, 89)
    if x not in (44, 52): hang(x, 93, -54, 95)
    hang(x, 98, -54, 100) if x not in (44, 52) else None; hang(x, 105, -54, 110); 
for x in range(-56, 57, 8):
    for z in (-57, -51): (box(x, 101, z, x, 107, z, 'stone_bricks')) if not empty(x, 100, z) and abs(x) > 6 and abs(x + 20) > 4 else None
box(-46, 101, -55, 46, 101, -53, 'red_carpet'); [put(x, 101, z, 'brown_carpet') for x in range(-46, 47) for z in (-55, -53)]
for x in range(48, 58): [put(x, 101, z, 'air') for z in (-57, -56, -55)]
flight(44, 91, -56, 'east', 5, 3); flight(51, 96, -56, 'east', 5, 3)
for x in range(49, 57): [put(x, 101, z, 'air') for z in (-57, -56, -55)]
for x in range(51, 56): put(x, 101, -54, 'dark_oak_fence')
for x in range(44, 49): put(x, 96, -54, 'dark_oak_fence')
put(43, 96, -56, 'dark_oak_fence'); put(43, 96, -57, 'dark_oak_fence'); put(43, 96, -55, 'dark_oak_fence'); put(50, 101, -56, 'dark_oak_fence'); put(50, 101, -57, 'dark_oak_fence'); put(50, 101, -55, 'dark_oak_fence')
# rooms on 91 and 96: partitions with doors
for x, y in ((-37, 91), (-37, 96), (14, 96), (30, 96), (-14, 91), (14, 91)): box(x, y, -57, x, y + 3, -51, WOOD); opening(x, -54, x, -54, y, 2, WOOD); door(x, y, -54, 'east')
for x in range(-34, -15, 5): desk(x, 91, -56, 'north', 'spruce'); desk(x, 91, -52, 'south', 'spruce'); prop(x, 92, -56, 'open_book', 'south', x); prop(x, 92, -52, 'parchment', 'north', x)
for x in range(17, 40, 5): bed(x, 91, -56, 'north', 'light_gray'); spot(x + 1, 91, -57, 'book_pile', 'south', x); put(x + 2, 91, -57, 'hogwarts_saga:school_trunk[facing=south]') if empty(x + 2, 91, -57) else None
for i, x in enumerate(range(-32, 14, 4)):                          # third floor picture gallery
    if -36 <= x <= -33: continue
    if empty(x, 97, -57): portrait(x, 97, -57, 'south', i)
    if empty(x + 2, 97, -51): portrait(x + 2, 97, -51, 'north', i + 3 + 6)
cased([(x, -57) for x in range(15, 30, 2)], 96, 'glass_cabinet', 'south'); rug(17, -55, 27, -53, 96, 'red', 'yellow')
for x in (16, 19, 25, 28): put(x, 96, -51, 'chiseled_stone_bricks'); prop(x, 97, -51, 'trophy_cup', 'north', x)
box(21, 96, -51, 23, 96, -51, 'dark_oak_planks'); prop(22, 97, -51, 'wing_plaque', 'north', 1); prop(21, 97, -51, 'trophy_cup', 'north', 1); prop(23, 97, -51, 'trophy_cup', 'north', 1); chest(29, 96, -52, 'west', 'trophies')
# the forbidden corridor (music puts its guard to sleep) with a trapdoor to the giant chess board below
box(-57, 95, -57, -38, 95, -51, 'deepslate_tiles')
for x in range(-57, -37):                                         # scratched walls; something large lives here
    for z in (-58, -50):
        for y in range(96, 100): put(x, y, z, 'cracked_deepslate_bricks' if noise(74, x // 2, y, z) < .35 else 'deepslate_bricks') if solid(x, y, z) and not empty(x, y, z) else None
put(-54, 95, -52, trap('dark_oak', 'south', 'top')); [put(-54, y, -52, 'ladder[facing=north,waterlogged=false]') for y in (91, 92, 93, 94)]
for x, z, v in ((-56, -56, 0), (-41, -57, 1), (-50, -51, 2), (-43, -51, 0), (-51, -57, 1)): setp(x, 96, z, 'bone_pile', 'north', v)
for x in (-56, -47, -40): [put(x, y, -57, 'iron_chain[axis=y,waterlogged=false]') for y in (97, 98, 99) if empty(x, y, -57)]
prop(-56, 96, -53, 'harp', 'east'); put(-56, 97, -53, 'barrier'); hang(-42, 98, -54, 100, 'soul_lantern'); setp(-56, 96, -54, 'stool')
# the giant chess board: squares of two, stone men three high, some of them already beaten
for i in range(-52, -40):
    for j in range(-57, -50): put(i, 90, j, 'polished_andesite' if (i // 2 + (j + 57) // 2) % 2 else 'polished_blackstone')
for x, z, v in ((-51, -57, 1), (-49, -57, 2), (-47, -57, 5), (-45, -57, 4), (-43, -57, 3), (-51, -51, 7), (-49, -51, 8), (-47, -51, 11), (-45, -51, 10), (-43, -51, 9), (-49, -55, 0), (-43, -55, 0), (-51, -53, 6)):
    if floor_at(x, 91, z): prop(x, 92, z, 'giant_chess_piece', 'south' if z < -54 else 'north', v); put(x, 91, z, 'barrier')
for x, z, v in ((-46, -53, 0), (-42, -53, 1), (-41, -56, 2)): setp(x, 91, z, 'giant_chess_piece', 'north', 12 + v)
# the one-eyed witch: her hump hides a crawl space
box(-36, 96, -52, -34, 96, -51, 'polished_andesite'); put(-35, 96, -51, 'air'); put(-35, 97, -51, 'air'); put(-35, 97, -52, 'barrier'); prop(-35, 98, -52, 'founder_statue', 'north', 5); put(-35, 99, -52, 'barrier')
# ruined bathroom: cracked tiles, ferns, the ring of taps round the drowned stair
for x in range(14, 27):
    for z in range(-52, -41):
        n_ = float(noise(71, x, z)); 
        if n_ < .16 and not empty(x, 80, z): put(x, 80, z, 'moss_block')
        if n_ > .93 and not empty(x, 80, z) and empty(x, 81, z) and z > -43: put(x, 81, z, 'fern')
rail_hole(20, -48, 2, 5, 81, 0, 0, 'prismarine_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
fillm(disc(20, -48, 1), 80, 80, 'air')
TAPS = [(17, 82, -42), (19, 82, -42), (21, 82, -42), (23, 82, -42)]
for x, y, z in TAPS: put(x, 81, z, 'water_cauldron[level=2]'); put(x, 82, z, 'air'); put(x, 83, z, 'tuff_bricks'); prop(x, 82, z, 'fancy_tap', 'north', 1)
for x in range(16, 25): put(x, 84, -42, 'cyan_stained_glass'); 
for x, z in ((15, -51), (25, -51), (15, -43), (25, -43)): hang(x, 85, z, 89)
# workshop and attic store under the Room of Requirement
for z in range(-88, -63, 6):
    for x in (-30, -16): put(x, 81, z, slab('spruce', 'top')); put(x + 1, 81, z, slab('spruce', 'top')); prop(x, 82, z, ('globe', 'scales', 'mortar', 'silver_instrument', 'book_pile')[(z // 6) % 5], 'south', z); hang(x, 86, z + 2, 90)
[put(x, 81, -89, b) for x, b in ((-33, 'anvil[facing=west]'), (-30, 'smithing_table'), (-27, 'loom[facing=south]'), (-24, 'crafting_table'), (-21, 'fletching_table'), (-18, 'cartography_table'))]
for x in range(-23, -17): put(x, 81, -76, 'tuff_bricks'); put(x, 82, -76, 'waxed_copper_grate[waterlogged=false]')
# the Room of Requirement as a duelling hall; the room of hidden things in the aisles behind
for i in range(-10, 11):
    for j in range(-10, 11):
        q = (i * i + j * j) ** .5
        if 7.5 < q < 8.5 or q < 1.5: put(-20 + i, 100, -70 + j, 'chiseled_stone_bricks' if q > 2 else 'chiseled_tuff_bricks')
for x in (-29, -11):
    for z in range(-79, -60, 6): pillar(x, z, 101, 112)
for z in range(-79, -60, 6):
    for x in range(-30, -9): put(x, 112, z, 'dark_oak_log[axis=x]')
LAMP['v'] = 0; chandelier(-20, 108, -70, 112, 3, 1); lamps([(-27, -64), (-13, -64), (-27, -76), (-13, -76)], 112, 107); LAMP['v'] = 3
for z in (-76, -70, -64): block3(-30, 101, z, 'tall_mirror', 'east', z); prop(-10, 101, z, 'tall_mirror', 'west', 1); put(-10, 102, z, 'barrier')
for x in (-27, -25, -15, -13): shelves(x, -80, x, -80, 101, 4, x); block3(x + (1 if x < -20 else -1), 101, -80, 'training_dummy', 'south') if floor_at(x + (1 if x < -20 else -1), 101, -80) else None
for i, (x, z) in enumerate(((-28, -67), (-28, -73), (-12, -67), (-12, -73), (-27, -79), (-13, -79), (-26, -61), (-14, -61), (-28, -62), (-12, -62), (-13, -78), (-27, -78))): setp(x, 101, z, 'cushion', 'north', i)
for z in (-76, -64): setp(-28, 103, z, 'hammock', 'east'); setp(-12, 103, z, 'hammock', 'east')
for x in range(-22, -17): box(x, 101, -58, x, 104, -58, 'smooth_stone')
HEAP = ['barrel[facing=up,open=false]', 'bookshelf', 'dark_oak_planks', 'spruce_planks', 'barrel[facing=south,open=false]', 'stripped_dark_oak_log[axis=x]', 'brown_wool', 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]', 'mangrove_planks', 'barrel[facing=up,open=false]']
for x in range(-32, -9):                                          # mountains of things that somebody hid, with lanes between them
    for z in range(-90, -81):
        lane = z in (-86, -85) or -22 <= x <= -17 or x in (-27, -12, -13) and z > -87 or x <= -29 and z > -86 or x >= -11 and z <= -86 or not floor_at(x, 101, z)
        if lane: continue
        e = min(abs(z + 86) if z < -86 else abs(z + 85), min(abs(x + 22), abs(x + 17)), 3); h = int(1 + e * 1.6 + 5 * float(smooth(73, x * 1.0, z * 1.0, 3)) - 1.5); h = max(1, min(h, 8))
        for k in range(h): put(x, 101 + k, z, HEAP[int(float(noise(72, x // 2, k, z)) * len(HEAP))])
        n_ = rnd(x, z, 5); b = ('junk_heap', 'junk_heap', 'old_hat', 'globe', 'junk_heap', 'birdcage', 'crystal_ball', 'junk_heap', 'harp', 'stone_bust', 'junk_heap', 'chair', 'book_pile', 'cushion')[n_ % 14]; prop(x, 101 + h, z, b, list(DIRS)[n_ % 4], n_)
for x in (-22, -17): put(x, 101, -89, 'air')
put(-20, 101, -89, 'chiseled_stone_bricks'); prop(-20, 102, -89, 'stone_bust', 'south', 3); put(-20, 109, -88, 'light[level=15,waterlogged=false]'); [put(x, 102, -90, 'bookshelf') for x in (-21, -19)]; [put(x, 101, -90, 'dark_oak_planks') for x in (-21, -20, -19)]
for z in (-88, -80, -72, -65): hang(-34, 106, z, 110)
for z in range(-90, -61, 5): lamps([(-28, z), (-14, z)], 99, 96); shelves(-22, z, -20, z, 91, 3, z)
[put(-10, y, -88, 'ladder[facing=west,waterlogged=false]') for y in range(81, 91)]; put(-10, 90, -88, 'ladder[facing=west,waterlogged=false]')

# ---------- the Odd Stair: four rooms that belong to nobody's floor
def odd():
    cx, cz = -34, -18
    for y in (91, 101, 111, 121): fillm(disc(cx, cz, 5), y - 1, y - 1, {91: 'calcite', 101: 'dark_prismarine', 111: 'smooth_quartz', 121: 'dark_oak_planks'}[y]); hang(cx, y + 6, cz + 2, y + 9)
    # fourth floor down: statues, one of which would rather be somewhere else; the others wait under sheets
    for x, z, f, v in ((-38, -18, 'east', 1), (-36, -22, 'south', 4), (-36, -14, 'north', 4), (-32, -22, 'south', 3)): statue3(x, 91, z, f, v) if floor_at(x, 91, z) else None
    for z in range(-20, -15):                                   # a wall of dark glass with a gap behind it
        for y in range(101, 106): put(-37, y, z, 'waxed_exposed_cut_copper' if z in (-20, -16) or y == 105 else 'tinted_glass')
    put(-37, 101, -17, 'air'); put(-37, 102, -17, 'air'); block3(-36, 101, -19, 'tall_mirror', 'east', 1) if empty(-36, 101, -19) else None
    for x, z in ((-33, -22), (-33, -14)): statue3(x, 101, z, 'south' if z < -18 else 'north', 4) if floor_at(x, 101, z) else None
    # fifth: the prefects' bath, a marble basin three deep, a row of golden taps, foam, a mermaid in coloured glass
    lining(cx, cz, 5, 111, 117, lambda y, a, x, z: 'calcite' if y in (111, 117) or int(a / (2 * pi) * 24) % 4 == 0 else 'smooth_quartz' if y < 114 else 'prismarine_bricks')
    fillm(disc(cx - 1, cz, 3), 108, 110, 'smooth_quartz'); fillm(disc(cx - 1, cz, 2), 108, 110, 'water[level=0]'); fillm(disc(cx - 1, cz, 2), 107, 107, 'sea_lantern')
    for i, a, x, z in around(cx, cz, 4.7, 16, .2):
        if x > -32 or not floor_at(x, 111, z): continue
        f = facing_to(x, z, cx, cz); prop(x, 111, z, ('fancy_tap', 'fancy_tap', 'flower_vase', 'candelabra')[i % 4], f, 0 if i % 4 < 2 else 1)
    for x, z in ((-34, -18), (-36, -19), (-35, -17), (-36, -17), (-35, -20)): prop(x, 111, z, 'bath_foam', 'north', x) if get(x, 110, z).startswith('water') else None
    prop(-39, 114, -18, 'mermaid_window', 'east') if solid(-40, 114, -18) and empty(-39, 114, -18) else None
    # sixth: the tall glass with feet of gold, desks stacked and things under sheets
    block3(-38, 121, -18, 'tall_mirror', 'east', 0)
    for x, z, v in ((-36, -22, 4), (-32, -22, 4)): statue3(x, 121, z, 'south', v) if floor_at(x, 121, z) else None
    for x, z in ((-36, -14), (-35, -14), (-33, -14)): (prop(x, 121, z, 'school_desk', 'north', 1), prop(x, 122, z, 'chair', 'south', 1)) if floor_at(x, 121, z) else None
    prop(-31, 121, -15, 'junk_heap', 'west', 3) if floor_at(-31, 121, -15) else None
odd()
