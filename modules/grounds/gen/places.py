"""Station and train, Hagrid, boathouse, pitch, shack, graveyard, arena, and small things along the paths."""
from kit import *
from hogsmeade import lit, rug, hearth
import land as LAND


def ring(cx, cz, r0, r1):
    R = int(r1) + 1
    for dz in range(-R, R + 1):
        for dx in range(-R, R + 1):
            q = math.hypot(dx, dz)
            if r0 <= q < r1: yield cx + dx, cz + dz, q


# ---------- station

def carriage(w, x0, x1, z, y, open_=True, lights=True):
    """Railway carriage along x, 5 wide, floor block at y, doors towards -z. Inside feet y + 1. Walls, roof and wheels are models; the middle column stands open."""
    m = (x0 + x1) // 2
    w.air((x0, y + 1, z - 2), (x1, y + 5, z + 2))
    for x in range(x0, x1 + 1):
        for dz in range(-2, 3): w.set(x, y, z + dz, 'dark_oak_planks' if abs(dz) < 2 else 'polished_blackstone')
    for x in range(x0 + 1, x1):
        k = (x - x0) % 4
        for s, f in ((-2, 'north'), (2, 'south')):
            look = 4 if open_ and x == m and s < 0 else 3 if (x in (x0 + 1, x1 - 1) or x == m and s < 0) else (1, 0)[x % 2] if s < 0 else (0, 1)[x % 2]
            put(w, x, y + 1, z + s, 'carriage_wall', f, look)
    for x, f in ((x0, 'west'), (x1, 'east')): put(w, x, y + 1, z, 'carriage_end', f)
    for x in range(x0, x1, 2): put(w, x, y + 5, z, 'carriage_roof', 'west')
    for x in (x0 + 2, x1 - 3): put(w, x, y, z, 'carriage_bogie', 'west', force=False)
    for x in (x0 + 4, x1 - 4): put(w, x, y + 4, z - 3, 'carriage_name', 'north')
    for x in range(x0 + 1, x1):
        k = (x - x0) % 5
        if k == 0 and abs(x - m) > 1:
            for q in (0, 1): put(w, x, y + 1, z + q, 'train_seat', 'east', 2 if q else 0) if x + 1 < x1 else None
        if k == 4 and abs(x - m) > 1:
            for q in (0, 1): put(w, x, y + 1, z + q, 'train_seat', 'west', 0 if q else 2)
        if k in (1, 2, 3) and abs(x - m) > 1: put(w, x, y + 3, z + 1, 'luggage_rack', 'north', (x * 7) % 3) if w.get(x, y + 3, z + 1) in ('', 'air') else None
        if k == 2: w.set(x, y + 4, z, 'lantern[hanging=true]'); w.set(x, y + 5, z, 'iron_chain') if w.get(x, y + 5, z) in ('', 'air') else None
    return m


def engine(w, x0, z, y):
    """The Hogwarts Express, one model of 87 blocks, facing west; x0 is the front. The smoke comes out of the chimney without any flame."""
    put(w, x0 + 1, y, z, 'hogwarts_express', 'west'); q = (x0 + 2, y + 7, z); w.set(*q, 'hogwarts_saga:smoke_vent[facing=north]')


def station(w, land):
    z = 337
    # line: cutting one deep from the buffers to the tunnel
    for x in range(52, 386):
        for dz in range(-3, 4):
            w.set(x, 63, z + dz, 'air'); w.set(x, 62, z + dz, 'gravel' if (x + dz) % 5 else 'andesite')
        for dz in (-3, -2, -1, 0, 1, 2, 3): put(w, x, 63, z + dz, 'railway_track', 'east', 0 if abs(dz) == 2 else 1) if abs(dz) < 3 or x < 130 and 0 else None
    # tunnel in the eastern hills
    for x in range(372, 392):
        for dz in range(-5, 6):
            for y in range(63, 73):
                q = math.hypot(dz, max(0, y - 67)); e = q <= 3.6
                if e: w.set(x, y, z + dz, 'black_concrete' if x > 384 else 'air')
                elif q <= 5.4: w.set(x, y, z + dz, ('stone_bricks' if q < 4.6 else 'polished_andesite') if x < 375 else 'stone')
    for x in range(372, 385):
        for dz in range(-2, 3): w.set(x, 63, z + dz, 'air'); put(w, x, 63, z + dz, 'railway_track', 'east', 0 if abs(dz) == 2 else 1)
    put(w, 53, 64, z, 'buffer_stop', 'east'); w.set(52, 66, z, 'lantern'); w.set(52, 65, z, 'dark_oak_fence'); w.set(52, 64, z, 'dark_oak_fence')
    # platform
    for x in range(64, 128):
        for zz in range(325, 334):
            w.set(x, 63, zz, 'smooth_stone' if zz == 333 else 'stone_bricks' if (x * 3 + zz * 5) % 7 else 'cracked_stone_bricks' if (x + zz) % 5 == 0 else 'polished_andesite')
    for x in (65, 126): w.set(x, 63, 334, 'stone_brick_stairs[facing=north]')
    engine(w, 56, z, 64)
    doors = [carriage(w, a, a + 13, z, 64) for a in (81, 96, 111)]
    for m in doors: w.set(m, 63, 334, 'smooth_stone'); None
    # canopy: iron columns with curved brackets, a strip of glass, dagger boards along the edge
    for x in range(72, 121):
        for zz in range(325, 333): w.set(x, 69, zz, 'glass' if zz in (328, 329) else 'dark_oak_slab[type=bottom]')
        put(w, x, 68, 332, 'dagger_board', 'south')
        if (x - 72) % 8 == 0:
            w.air((x, 64, 331), (x, 68, 331)); put(w, x, 64, 331, 'canopy_column', 'north'); w.set(x, 69, 331, 'dark_oak_planks')
    for x in range(76, 120, 8): w.lamps.append((x, 68, 329)); w.set(x, 68, 329, 'lantern[hanging=true]')
    # building
    f = w.frame(76, 316, 'north'); s = TIMBER['cream']
    y, _ = house(f, 25, 9, 'cream', h1=6, floors=1, ridge='u', pitch=1, snow=.35, chimney=(22, 6), jetty=0)
    for v, face in ((0, '@F'), (8, '@B')):
        for u in (2, 6, 16, 20): window(f, u, 1, v, 3, 3, 'spruce', face)
        f.fill(11, 0, v, 13, 3, v, 'air'); f.set(11, 3, v, 'spruce_stairs[facing=@L,half=top]'); f.set(13, 3, v, 'spruce_stairs[facing=@R,half=top]'); f.fill(11, 4, v, 13, 4, v, 'stripped_spruce_log[axis=x]')
    for u in (2, 12, 22): f.put(u, 4, -1, 'winter_garland', 0)
    # waiting room: stove in the middle, benches round it, ticket window, timetable, lost property
    f.fill(17, 0, 1, 17, 4, 7, 'spruce_planks'); f.fill(17, 0, 3, 17, 2, 3, 'air')
    f.put(6, 0, 3, 'round_stove')
    for u, v, d, k in ((3, 3, '@R', 1), (9, 3, '@L', 1), (6, 6, '@F', 0)): f.put(u, 0, v, 'park_bench', k, d)
    f.fill(15, 0, 5, 16, 4, 5, 'spruce_planks') if 0 else None
    f.fill(18, 0, 5, 23, 4, 5, 'spruce_planks'); f.fill(19, 0, 5, 21, 2, 5, 'air'); f.fill(19, 0, 5, 21, 0, 5, 'spruce_planks'); f.put(20, 1, 5, 'ticket_window', 0)
    f.put(19, 2, 1, 'timetable', 0, '@B') if 0 else f.put(14, 1, 7, 'timetable', 0, '@F'); f.put(10, 1, 7, 'timetable', 0, '@F')
    for v in (5, 6, 7): f.put(1, 0, v, 'lost_property', 0, '@R'); f.put(1, 1, v, 'lost_property', 0, '@R')
    f.set(1, 0, 1, 'chest[facing=@R]', chest_nbt()); f.put(1, 0, 2, 'trunk_pile', 0, '@R'); f.put(23, 0, 1, 'trunk_pile', 2, '@L'); f.put(18, 0, 1, 'owl_stand')
    for u in (4, 12, 20): lit(f, u, 4, 4)
    rug(f, 4, 1, 8, 5, 'red', 'brown'); f.put(6, 0, 3, 'round_stove')
    for y in range(3): f.put(23, y, 7, 'post_pigeonholes', y % 2)
    line_room(f, 1, 1, 23, 7, 0, 4, 1, 2)
    f.put(21, 0, 7, 'inn_chair', 0, '@F')
    # clock tower at the east end
    f = w.frame(101, 316, 'north'); f.fill(0, 0, 0, 6, 15, 6, 'stone_bricks'); f.fill(1, 0, 1, 5, 14, 5, 'air'); f.box(0, 11, 0, 6, 11, 6, 'tuff_bricks')
    for u, v, c in ((3, -1, '@F'), (3, 7, '@B'), (-1, 3, '@L'), (7, 3, '@R')): f.put(u, 13, v, 'station_clock', 0, c)
    for u, v in ((0, 0), (6, 0), (0, 6), (6, 6)): f.fill(u, 0, v, u, 15, v, 'polished_andesite')
    roof(f, 0, 6, 0, 6, 16, 'deepslate_tile', 'v', 2, 1, .3, 'stone_bricks'); window(f, 2, 5, 0, 3, 2, 'dark_oak', sill=False)
    # forecourt, luggage, name boards
    for x in range(70, 112):
        for zz in range(309, 316):
            if w.get(x, 64, zz) in ('', 'air'): w.set(x, 63, zz, 'cobblestone' if (x * 5 + zz * 3) % 4 else 'andesite')
    for x in range(70, 128):
        if w.get(x, 63, 324) in ('', 'grass_block') and w.get(x, 64, 324) == '': w.set(x, 63, 324, 'stone_bricks')
    for x, zz, n, k, d in ((92, 326, 'trunk_pile', 0, 'south'), (93, 326, 'trunk_pile', 2, 'south'), (91, 326, 'trunk_pile', 1, 'south'), (104, 327, 'luggage_trolley', 0, 'east'), (80, 326, 'park_bench', 0, 'south'), (84, 326, 'park_bench', 1, 'south'), (108, 326, 'park_bench', 1, 'south'), (116, 326, 'park_bench', 2, 'south'), (119, 327, 'trunk_pile', 2, 'west'), (74, 327, 'luggage_trolley', 0, 'west'), (70, 326, 'station_board', 0, 'south'), (124, 326, 'station_board', 0, 'south'), (96, 325, 'station_board', 0, 'south')): put(w, x, 64, zz, n, d, k)
    for x in (100, 88, 76, 112): w.fill((x, 64, 325), (x, 67, 325), 'bricks')           # brick pillars; the fourth is the secret
    lamp(w, 72, 311, 64, 'village', (0, 1)); lamp(w, 96, 310, 64, 'village', (0, 1)); lamp(w, 66, 327, 64, 'village', (0, 1)); lamp(w, 123, 329, 64, 'village', (0, 1))
    w.mark('story.train_stop', (90, 64, 330)); w.mark('story.hagrid_platform', (94, 64, 330)); w.mark('story.toad', (100, 63, 334)); w.mark('secret.station_platform', (112, 64, 326)); w.mark('npc.stationmaster.1', (86, 64, 328)); w.mark('npc.villager.station', (108, 64, 329), (83, 64, 320))


# ---------- Hagrid

def cone(w, cx, cz, r, y, steep=1.0):
    """Thatch: straw in darker and lighter bundles, moss at the eaves, the tip a little crooked."""
    q, yy = r + 1.4, y; lumps = noise(81, 3.1)
    while q > 0:
        for x, z, d in ring(cx, cz, max(0, q - 1.5), q): w.set(x + (yy > y + 6), yy, z, 'moss_block' if yy < y + 2 and lumps[z - Z0, x - X0] > .25 else 'packed_mud' if lumps[(z + yy * 3) - Z0, x - X0] > .45 else 'hay_block[axis=%s]' % ('x' if abs(x - cx) > abs(z - cz) else 'z') if (yy + x + z) % 6 == 0 else 'mud_bricks' if yy % 3 == 2 else 'packed_mud')
        q -= 1 / steep if steep > 1 else 1; yy += 1
    w.set(cx + 1, yy, cz, 'dark_oak_fence')
    return yy


def hagrid(w):
    cx, cz = -140, 76
    for (x0, z0, r, h) in ((cx, cz, 6.5, 5), (-131, 78, 4.4, 4)):
        for x, z, d in ring(x0, z0, 0, r):
            w.set(x, 63, z, 'spruce_planks' if d < r - 1 else 'cobblestone')
            for y in range(64, 64 + h):
                if d >= r - 1: w.set(x, y, z, 'mossy_cobblestone' if w.fine[z - Z0, x - X0] + (66 - y) * .15 > .25 else 'cobblestone' if (x + y * 3 + z) % 4 else 'andesite')
                elif w.get(x, y, z) == '' or math.hypot(x - x0, z - z0) < r - 1: w.set(x, y, z, 'air')
        cone(w, x0, z0, r, 64 + h, 1.5 if r > 5 else 1.3)
    for x, z, d in ring(cx, cz, 0, 5.3):
        for y in range(64, 69): w.set(x, y, z, 'air')
        w.set(x, 69, z, 'dark_oak_planks') if (x + 140) % 3 == 0 else None
    for x, z, d in ring(-131, 78, 0, 3.3):
        for y in range(64, 68): w.set(x, y, z, 'air')
    w.air((-135, 64, 77), (-133, 66, 78))                                                 # doorway between the two rooms
    for x in (-141, -140, -139): w.air((x, 64, 70), (x, 67, 71))
    f = w.frame(-141, 70, 'north')
    for x in (-142, -138): w.fill((x, 64, 70), (x, 67, 70), 'stripped_spruce_log[axis=y]')
    w.fill((-142, 68, 70), (-138, 68, 70), 'stripped_spruce_log[axis=x]'); w.set(-141, 64, 70, 'spruce_fence'); w.air((-141, 64, 70), (-139, 66, 70)); w.set(-141, 67, 70, 'spruce_trapdoor[facing=north,half=top]'); w.set(-139, 67, 70, 'spruce_trapdoor[facing=north,half=top]'); w.set(-140, 67, 70, 'spruce_trapdoor[facing=north,half=top]')
    w.set(-141, 64, 70, 'stripped_spruce_log[axis=y]')
    w.fill((-142, 64, 70), (-138, 69, 70), 'mossy_cobblestone'); w.fill((-142, 64, 70), (-142, 68, 70), 'stripped_spruce_log[axis=y]'); w.fill((-139 + 1, 64, 70), (-138, 68, 70), 'stripped_spruce_log[axis=y]'); w.fill((-141, 64, 70), (-141, 68, 70), 'stripped_spruce_log[axis=y]'); w.fill((-142, 68, 70), (-138, 68, 70), 'stripped_spruce_log[axis=x]')
    w.air((-140, 64, 69), (-139, 67, 71)); put(w, -139, 64, 70, 'hagrid_door', 'north'); w.set(-137, 66, 69, 'air'); w.set(-140, 65, 69, 'air')
    # inside: everything a size too large
    w.fill((-142, 64, 81), (-138, 67, 81), 'cobblestone'); w.air((-141, 64, 81), (-139, 65, 81)); w.set(-140, 64, 81, 'campfire[lit=true]'); w.set(-141, 64, 81, 'cobblestone'); w.set(-139, 64, 81, 'cobblestone'); w.set(-140, 66, 81, 'iron_chain'); w.set(-140, 65, 81, 'air')
    for y in range(68, 79): k = y > 75; w.set(-140 + k, y, 82, 'cobblestone' if y % 3 else 'mossy_cobblestone'); w.set(-141 + k, y, 82, 'andesite' if y % 4 else 'cobblestone') if y < 77 else None
    put(w, -139, 79, 82, 'chimney_pot', 'north', 0)
    put(w, -144, 64, 76, 'hagrid_bed', 'north'); put(w, -138, 64, 76, 'hagrid_table', 'north'); put(w, -142, 64, 79, 'hagrid_armchair', 'east') if w.get(-142, 65, 79) == 'air' else None
    put(w, -139, 64, 79, 'dog_basket', 'north'); put(w, -140, 65, 80, 'copper_kettle', 'north'); put(w, -136, 64, 73, 'pink_umbrella', 'west'); put(w, -140, 66, 80, 'wall_crossbow', 'north') if 0 else put(w, -138, 67, 80, 'wall_crossbow', 'north'); put(w, -136, 64, 79, 'dragon_egg_model', 'west', 1)
    for x, z, k in ((-143, 74, 0), (-141, 74, 1), (-139, 74, 2), (-137, 76, 0), (-141, 79, 1), (-143, 78, 2), (-137, 78, 1)): put(w, x, 68, z, 'rafter_stores', 'north', k) if w.get(x, 69, z) not in ('', 'air') else None
    for x, z in ((-142, 73), (-138, 78), (-131, 78)): w.set(x, 67, z, 'lantern[hanging=true]'); w.set(x, 68, z, 'iron_chain')
    for x, z, n, k, d in ((-129, 80, 'jetty_things', 3, 'west'), (-129, 79, 'jetty_things', 2, 'west'), (-131, 80, 'birdcage', 0, 'north'), (-132, 80, 'jetty_things', 3, 'north'), (-130, 76, 'round_pumpkin', 0, 'north'), (-131, 75, 'jetty_things', 2, 'south')): put(w, x, 64, z, n, d, k)
    w.set(-129, 64, 77, 'cauldron')
    for x, y, z in ((-146, 66, 76),): w.set(x, y, z, 'glass_pane'); w.set(x, y, z + 1, 'glass_pane')
    put(w, -143, 64, 69, 'giant_boots', 'north'); put(w, -136, 64, 68, 'garden_row', 'north', 2) if 0 else None
    # fire outside with logs, where people wake up
    w.set(-141, 64, 57, 'campfire[lit=true]')
    for x, z, ax in ((-141, 54, 'x'), (-140, 54, 'x'), (-144, 57, 'z'), (-144, 56, 'z')): w.set(x, 64, z, f'stripped_oak_log[axis={ax}]')
    # pumpkin patch
    for x in range(-135, -126):
        for z in range(38, 53):
            e = x in (-135, -127) or z in (38, 52)
            if e: w.set(x, 64, z, 'spruce_fence' if not (z == 52 and x == -131) else 'spruce_fence_gate[facing=north,open=true]')
            elif z == 51: w.set(x, 63, z, 'coarse_dirt')
            elif x % 2: w.set(x, 63, z, 'farmland[moisture=7]'); put(w, x, 64, z, 'garden_row', 'north', (0, 1, 2)[(z - 38) // 5 % 3]) if z > 46 and z != 51 else put(w, x, 64, z, 'round_pumpkin', ('north', 'east', 'south', 'west')[(x + z) % 4], (x * 3 + z) % 3) if (x * 7 + z * 5) % 5 == 0 else w.set(x, 64, z, 'pumpkin_stem[age=7]') if (x + z) % 3 == 0 else None
            else: w.set(x, 63, z, 'coarse_dirt')
    for x, z, k, d in ((-131, 43, 1, 'north'), (-129, 47, 0, 'east'), (-133, 46, 0, 'west')):
        w.air((x - 1, 64, z - 1), (x + 1, 66, z + 1)); put(w, x, 64, z, 'giant_pumpkin', d, k)
    w.air((-134, 64, 40), (-132, 66, 42)); put(w, -133, 64, 41, 'scarecrow', 'west')
    # pen
    for x in range(-165, -150):
        for z in range(53, 68):
            if x in (-165, -151) or z in (53, 67): w.set(x, 64, z, 'oak_fence' if not (x == -151 and z in (60, 61)) else 'oak_fence_gate[facing=east,open=true]')
            else: w.set(x, 63, z, 'coarse_dirt' if w.fine[z - Z0, x - X0] > .1 else 'grass_block' if w.fine[z - Z0, x - X0] > -.4 else 'packed_mud')
    for x, z in ((-164, 54), (-163, 54), (-164, 55)): w.set(x, 64, z, 'hay_block')
    w.set(-153, 64, 66, 'water_cauldron[level=3]'); w.set(-154, 64, 66, 'water_cauldron[level=3]')
    # post for the hippogriff
    w.set(-153, 64, 46, 'stripped_oak_log[axis=y]'); w.set(-153, 65, 46, 'stripped_oak_log[axis=y]'); w.set(-153, 66, 46, 'iron_chain') if False else None
    for x, z in ((-155, 48), (-154, 49)): w.set(x, 64, z, 'hay_block')
    for x, z in ((-147, 63), (-137, 64), (-149, 51), (-128, 66), (-147, 82), (-150, 70)): lamp(w, x, z, 64)
    # building plot
    for x in range(-147, -126):
        for z in range(90, 111):
            if x in (-147, -127) or z in (90, 110): w.set(x, 63, z, 'cobblestone' if (x + z) % 3 else 'mossy_cobblestone')
    for x, z in ((-147, 90), (-127, 90), (-147, 110), (-127, 110)): w.set(x, 64, z, 'cobblestone_wall'); w.set(x, 65, z, 'lantern'); w.lamps.append((x, 65, z))
    w.set(-126, 64, 98, 'spruce_sign[rotation=12]', sign_nbt(['Free plot', 'Build what you', 'like in here.', 'Hagrid']))
    w.mark('safe.grounds', (-140, 64, 60)); w.mark('story.clue_spiders', (-148, 64, 73), (-153, 64, 75), (-159, 64, 78), (-166, 64, 81)); w.mark('story.hippogriff', (-150, 64, 48)); w.mark('lesson.creatures.pen', (-158, 64, 60)); w.mark('secret.hagrid_garden', (-131, 64, 51))
    w.mark('npc.hagrid.1', (-143, 64, 62)); w.mark('npc.hagrid.hut', (-140, 64, 74)); w.mark('grounds.plot', (-146, 64, 91), (-128, 64, 109))


# ---------- boathouse, jetty, tomb

def rowboat(w, x, y, z, ax='z', bow=None):
    """A boat of the first crossing, afloat; y is the water block under it."""
    put(w, x, y + 1, z, 'rowing_boat', bow or ('north' if ax == 'z' else 'west'))


def boathouse(w):
    """Written for x 52..69, z 128..141, open to the south; stands 14 further west, so that every tower shows at view.headland."""
    w.fill((52, 63, 128), (69, 63, 142), 'spruce_planks'); w.fill((52, 59, 136), (69, 62, 143), 'stone_bricks')
    w.fill((60, 60, 134), (65, 62, 150), 'water'); w.air((60, 63, 134), (65, 63, 146)); w.fill((60, 59, 134), (65, 59, 146), 'stone_bricks')
    for y in range(60, 63): w.fill((60, y, 133), (65, y, 133), 'stone_bricks'); w.fill((66, y, 134), (66, y, 143), 'stone_bricks'); w.fill((59, y, 134), (59, y, 143), 'stone_bricks')
    w.fill((53, 59, 134), (57, 59, 138), 'black_concrete'); w.fill((53, 60, 134), (57, 62, 138), 'water'); w.air((53, 63, 134), (57, 63, 138))
    for a in (52, 58): w.fill((a, 59, 133), (a, 62, 139), 'black_concrete')
    for b in (133, 139): w.fill((52, 59, b), (58, 62, b), 'black_concrete')
    for x in (52, 69):
        for z in range(128, 143): w.fill((x, 64, z), (x, 68, z), 'dark_oak_planks' if z % 5 else 'dark_oak_log[axis=y]'); w.fill((x, 64, z), (x, 65, z), 'mossy_stone_bricks' if z % 3 == 0 else 'stone_bricks')
        for z in (129, 131, 133, 136, 138, 141): w.fill((x, 65, z), (x, 67, z), 'hogwarts_saga:lit_leaded_glass') if 0 else w.fill((x, 65, z), (x, 67, z), 'yellow_stained_glass_pane' if z % 2 else 'orange_stained_glass_pane')          # narrow amber lancets
    for x in range(52, 70):
        w.fill((x, 64, 128), (x, 68, 128), 'dark_oak_planks' if x % 5 else 'dark_oak_log[axis=y]'); w.fill((x, 64, 128), (x, 65, 128), 'stone_bricks' if x % 4 else 'mossy_stone_bricks')
        w.fill((x, 68, 142), (x, 68, 142), 'dark_oak_log[axis=x]')
        if x in (52, 53, 58, 59, 66, 67, 68, 69): w.fill((x, 64, 142), (x, 67, 142), 'stone_bricks' if (x * 3) % 5 else 'mossy_stone_bricks')
    for x, st in ((60, 'west'), (65, 'east')): w.set(x, 66, 142, f'stone_brick_stairs[facing={st},half=top]'); w.set(x, 67, 142, 'stone_bricks')                # the boats leave under a pointed arch
    for x, st in ((61, 'west'), (64, 'east')): w.set(x, 67, 142, f'stone_brick_stairs[facing={st},half=top]')
    for x in (59, 66): w.fill((x, 60, 144), (x, 65, 144), 'stone_bricks'); w.set(x, 66, 144, 'stone_brick_stairs[facing=north]'); w.fill((x, 60, 143), (x, 67, 143), 'stone_bricks')
    for x in (55, 68): w.fill((x, 65, 142), (x, 66, 142), 'orange_stained_glass_pane')
    w.air((60, 64, 128), (61, 66, 128)); f = w.frame(60, 128, 'north'); door(f, 0, 0, 0, 'spruce', double=True); f.fill(0, 2, 0, 1, 2, 0, 'dark_oak_planks')
    f = w.frame(52, 142, 'south')                                       # two low gables: one high roof hid the castle at view.headland
    for u0, u1, pt_ in ((0, 7, 2), (8, 17, 1)): roof(f, u0, u1, 0, 14, 5, 'deepslate_tile', 'v', pt_, 1, 0, 'dark_oak_planks')                # the boat hall stays low: over it the Owlery shows at the headland
    w.fill((59, 69, 127), (60, 69, 143), 'dark_oak_log[axis=z]')
    for x in (55, 56, 64, 65): w.fill((x, 71, 142), (x, 72, 142), 'yellow_stained_glass_pane'); w.set(x, 71, 140, 'light[level=14]') if w.get(x, 71, 140) in ('', 'air') else None
    for z in (130, 135, 140): w.fill((53, 69, z), (68, 69, z), 'dark_oak_log[axis=x]'); w.set(60, 68, z, 'lantern[hanging=true]'); w.set(66, 68, z, 'lantern[hanging=true]'); w.set(55, 68, z, 'lantern[hanging=true]')
    for x in (66, 67): w.set(x, 64, 130, 'spruce_stairs[facing=north]')
    w.set(68, 64, 130, 'barrel[facing=up]'); w.set(54, 64, 130, 'barrel[facing=west]'); w.set(53, 64, 130, 'chest[facing=south]', chest_nbt()); w.set(68, 64, 133, 'hay_block'); w.set(53, 64, 140, 'spruce_fence')
    rowboat(w, 62, 62, 138, bow='south'); rowboat(w, 63, 62, 147, bow='south'); w.set(68, 64, 137, 'dark_oak_planks'); w.set(68, 64, 138, 'dark_oak_slab'); w.set(68, 64, 139, 'dark_oak_planks')      # the broken boat
    for x, z, k, d in ((53, 131, 5, 'east'), (53, 139, 4, 'east'), (68, 134, 1, 'west'), (68, 141, 0, 'west'), (53, 133, 1, 'east')): put(w, x, 64, z, 'jetty_things', d, k) if w.get(x, 64, z) in ('', 'air') else None
    # below the floor the water runs in under a pointed arch; above the west gable a slim turret
    for y, a, b in ((62, 59, 66), (63, 59, 66)): pass
    w.fill((55, 77, 134), (57, 80, 136), 'dark_oak_planks'); [w.set(*c, 'yellow_stained_glass_pane') for c in ((56, 79, 136), (56, 79, 134), (55, 79, 135), (57, 79, 135))]; w.set(56, 79, 135, 'lantern')
    for dy, q in ((81, 2), (82, 1), (83, 1), (84, 0), (85, 0)):
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1): w.set(56 + dx, dy, 135 + dz, 'deepslate_tile_slab' if max(abs(dx), abs(dz)) == q and q and dy != 82 else 'deepslate_tiles')
    w.set(56, 86, 135, 'lightning_rod[facing=up]')
    for x, z, b in ((56, 147, 'south'), (70, 145, 'west'), (72, 140, 'south'), (50, 146, 'east'), (68, 149, 'south')):          # more boats at their moorings
        if all(w.get(x + a, 62, z + c) == 'water' and w.get(x + a, 63, z + c) in ('', 'air') for a in (-1, 0, 1) for c in (-2, -1, 0, 1, 2)): rowboat(w, x, 62, z, bow=b)
    w.mark('story.boathouse', (60, 64, 130)); w.mark('story.boathouse.basin', (55, 63, 136)); w.mark('story.boathouse.bench', (66, 64, 131)); w.mark('secret.boathouse_boat', (67, 64, 138)); w.mark('npc.snape.boathouse', (66, 64, 132))


def lake(w):
    boathouse(Shift(w, LAND.BOATHOUSE_DX))
    # jetty in the south
    w.fill((106, 63, 226), (110, 63, 244), 'spruce_planks')
    for z in range(228, 244, 4):
        for x in (106, 110): w.fill((x, 57, z), (x, 63, z), 'stripped_spruce_log[axis=y]'); w.set(x, 64, z, 'spruce_fence'); (w.set(x, 65, z, 'lantern'), w.lamps.append((x, 65, z))) if (z // 4) % 2 == (x == 106) else None
    rowboat(w, 103, 62, 231); rowboat(w, 113, 62, 235, bow='south'); rowboat(w, 103, 62, 238, bow='east'); put(w, 107, 64, 243, 'jetty_things', 'west', 0); put(w, 109, 64, 227, 'jetty_things', 'west', 4); put(w, 107, 64, 227, 'jetty_things', 'east', 1)
    w.mark('path.crossing', *[(x, 63, z) for x, z in LAND.CROSSING]); w.mark('view.headland', (84, 63, 150)); w.mark('view.reveal_end', (70, 63, 138)); w.mark('grounds.jetty', (108, 64, 232))
    # clearing for the tomb: plinth only, the tomb itself comes with the story
    for x, z, d in ring(110, 149, 0, 5.5): w.set(x, 63, z, 'moss_block' if d < 4 or (x + z) % 3 else 'calcite')
    for x, z in ((105, 146), (115, 146)): tree(w, x, z, 'willow', .9, 64)
    w.mark('story.white_tomb', (110, 64, 150))
    # shore
    for x, z, s in ((158, 148, 2), (176, 150, 2), (182, 134, 2), (160, 126, 3)): boulder(w, x, z, s)
    w.mark('boss.dementors', (165, 64, 140)); w.mark('story.shore_patients', (160, 64, 146), (173, 64, 148), (167, 64, 145)); w.mark('story.far_shore', (205, 64, 171))
    for x, z in ((156, 131), (182, 143), (150, 143)): lamp(w, x, z, 64, 'stone')
    put(w, 232, 63, 190, 'giant_tentacle', 'south') if w.get(232, 62, 190) == 'water' else None
    # on the lake floor: posts for the hostages between weed and stones
    for x, z in ((200, 149), (203, 152)):
        b = max(y for y in range(38, 60) if w.get(x, y, z) != 'water' and w.get(x, y, z) != '' and w.get(x, y + 1, z) == 'water')
        put(w, x, b + 1, z, 'lake_post', 'north')
        w.markers.setdefault('story.hostages', []).append([x - 1, b + 1, z])
    # grotto below the cliff: weed gap, then air
    for z in range(156, 166):
        for x in range(116, 127):
            for y in range(55, 63):
                q = ((x - 121) / 5.2) ** 2 + ((y - 57.5) / 4.2) ** 2 + ((z - 160.5) / 4.8) ** 2
                if q < .8: w.set(x, y, z, 'air' if y > 56 else 'water')
                elif q < 1.6: w.set(x, y, z, 'mossy_cobblestone' if (x + y + z) % 4 == 0 else 'tuff')
    for z in range(163, 186):
        for x in range(119, 124):
            for y in range(52, 58):
                if math.hypot(x - 121, y - 54.5) < 2.3 and w.get(x, y, z) != 'air': w.set(x, y, z, 'water')
    for x, z in ((120, 170), (121, 171), (122, 170)):
        for y in range(53, 57): w.set(x, y, z, 'kelp_plant' if y < 56 else 'kelp[age=20]')
    w.fill((119, 57, 157), (123, 57, 159), 'moss_block'); w.air((119, 58, 157), (123, 60, 159)); w.set(119, 58, 157, 'glow_lichen[down=true]'); w.set(123, 58, 157, 'chest[facing=south]', chest_nbt('chests/grounds_secret')); w.set(121, 61, 160, 'sea_lantern'); w.set(118, 58, 160, 'amethyst_block')
    w.mark('secret.lake_grotto', (121, 58, 158))


# ---------- Quidditch

HOUSES = [('red_wool', 'yellow_terracotta'), ('blue_wool', 'waxed_exposed_cut_copper'), ('green_wool', 'light_gray_wool'), ('yellow_wool', 'black_wool')]
LOOK = {'red_wool': 0, 'blue_wool': 2, 'green_wool': 3, 'yellow_wool': 1}                 # order of the banners and flags


def climb(w, x, z, H, cx, cz, col):
    """Way up inside a tower: a doorway on the side away from the grass, a ladder on the wall beside it, light on the way."""
    w.fill((x - 2, 63, z - 2), (x + 2, 63, z + 2), 'spruce_planks'); w.air((x - 2, 64, z - 2), (x + 2, H - 1, z + 2))
    ox = 1 if x > cx else -1; oz = 1 if z > cz else -1
    w.air((x + 3 * ox, 64, z - 1), (x + 3 * ox, 66, z + 1)); w.fill((x + 3 * ox, 67, z - 1), (x + 3 * ox, 67, z + 1), 'dark_oak_planks')
    for k in range(4, 7):                                                     # keep the doorway free of stand and fence
        for t in (-1, 0, 1):
            if w.get(x + k * ox, 64, z + t) not in ('', 'air'): w.air((x + k * ox, 64, z + t), (x + k * ox, 66, z + t))
    for y in range(64, H + 1): w.set(x, y, z + 2 * oz, f"ladder[facing={'north' if oz > 0 else 'south'}]")
    for y in range(H - 1, 66, -7): w.set(x - 2 * ox, y, z - 2 * oz, 'light[level=13]')
    w.set(x, H - 1, z, 'lantern[hanging=true]'); w.set(x - ox, 64, z - 2 * oz, 'barrel[facing=up]'); w.set(x - 2 * ox, 64, z - 2 * oz, col)


def pitch(w):
    cx, cz, A, B = 230, 0, 33, 54
    def rad(x, z, a, b): return (abs((x - cx) / a) ** 2.6 + abs((z - cz) / b) ** 2.6) ** (1 / 2.6)
    def house_at(x, z): return HOUSES[(0 if z < 0 else 2) + (1 if x > cx else 0)]
    for z in range(-68, 69):
        for x in range(180, 281):
            r = rad(x, z, A, B)
            if r > 1.45: continue
            d = (r - 1) * (A if abs(x - cx) / A > abs(z - cz) / B else B) * .98
            if d < 0:                                                                 # mown grass and marks
                hoop = min(math.hypot(x - hx, z - s * 46) for hx in (220, 230, 240) for s in (-1, 1)); c = math.hypot(x - cx, z)
                if hoop < 5.5 and abs(z) < 53: w.set(x, 63, z, 'sand')
                elif abs(c - 5) < .5 or abs(x - cx) in (1, 2) and abs(z) <= 2 and (abs(x - cx) == 2 or z == 0) or x == cx and z == 0: w.set(x, 63, z, 'white_wool' if (x + z) % 7 else 'grass_block')
                elif -2.2 < d <= -1.2: w.set(x, 63, z, 'white_wool' if (x * 3 + z) % 9 else 'grass_block')
                elif w.patch[z - Z0, x - X0] > .5: w.set(x, 63, z, 'moss_block')
                elif w.fine[z - Z0, x - X0] > .8: w.set(x, 63, z, 'coarse_dirt')
                continue
            west, south = abs(z - cz) <= 2 and x < cx, abs(x - 240) <= 2 and z > cz
            gate = west or south
            a, b = house_at(x, z); d = int(d)
            if d > 7 or gate and d <= 8:
                if gate: w.set(x, 63, z, 'gravel' if (x + z) % 3 else 'dirt_path')
                if d > 7: continue
                if d >= 3: w.set(x, 69, z, 'dark_oak_planks'); w.set(x, 68, z, 'lantern[hanging=true]') if (d == 5 and (z == 0 if west else x == 240)) else None
                if d >= 3: w.set(x, 70, z, a)
                continue
            beside = (3 <= abs(z - cz) <= 4 and x < cx) or (3 <= abs(x - 240) <= 4 and z > cz)
            top = 66 + d
            if beside and d < 5: top = (66, 66, 65, 64, 64)[d]
            lo = 64 if d in (0, 7) or beside else top - 1
            w.fill((x, lo, z), (x, top - 1, z), 'spruce_planks')
            along = z if abs(x - cx) / A > abs(z - cz) / B else x; post_ = along % 5 == 0; face = ('east' if x < cx else 'west') if abs(x - cx) / A > abs(z - cz) / B else ('south' if z < cz else 'north')
            if d == 0 and not beside: w.fill((x, 64, z), (x, 66, z), 'dark_oak_log[axis=y]' if post_ else 'spruce_planks' if along % 5 in (1, 4) else a); w.set(x, 66, z, b) if not post_ else None
            elif d == 7:                                                         # open timber frame with cloth, now lower, now higher
                hi = top + 1 + (along // 10) % 3 * 2
                for y in range(64, hi + 1): w.set(x, y, z, 'dark_oak_log[axis=y]' if post_ else f'stripped_dark_oak_log[axis={"z" if face in ("east", "west") else "x"}]' if y in (67, 71, hi) else a if y < 71 and along % 10 < 5 else 'air' if y < 71 and along % 5 == 2 and y < 67 else 'spruce_planks')
                w.set(x, hi + 1, z, 'dark_oak_fence' if not post_ else 'dark_oak_planks')
                if post_ and along % 20 == 0: put(w, x, hi + 2, z, 'house_flag', 'north', LOOK[a])
            else:
                w.set(x, top, z, 'spruce_planks' if d % 2 else 'stripped_spruce_log[axis=x]')
                if d in (2, 6) and not beside and along % 8 > 1: put(w, x, top + 1, z, 'stand_bench', face, 1 if d == 2 and abs(z) < 12 and x > cx else 0)
    # towers
    pts = [(math.cos(t), math.sin(t)) for t in [math.radians(k) for k in (28, 62, 118, 152, 208, 242, 298, 332)]]
    seats = []
    for i, (c, s) in enumerate(pts):
        k = 1 / (abs(c / (A + 9)) ** 2.6 + abs(s / (B + 9)) ** 2.6) ** (1 / 2.6); x, z = int(round(cx + c * k)), int(round(cz + s * k)); a, b = house_at(x, z); H = 84 + (6, 15, 9, 12, 8, 14, 10, 7)[i]
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                m = max(abs(dx), abs(dz)); corner = abs(dx) == 3 and abs(dz) == 3
                if m == 3:
                    if corner: w.fill((x + dx, 64, z + dz), (x + dx, H + 5, z + dz), 'dark_oak_log[axis=y]'); continue
                    e = dx if abs(dz) == 3 else dz
                    for y in range(64, H + 2): w.set(x + dx, y, z + dz, 'dark_oak_planks' if y in (H + 1, H - 9) or (y - 64) % 9 == 8 and y < H - 9 else a if abs(e) < 2 else b if abs(e) == 2 and y > H - 10 else 'spruce_planks')
                    w.air((x + dx, H + 2, z + dz), (x + dx, H + 5, z + dz))
                else:
                    w.set(x + dx, H, z + dz, 'spruce_planks'); w.air((x + dx, H + 1, z + dz), (x + dx, H + 5, z + dz))
        for d, (ox, oz) in DIRS.items():
            put(w, x + 4 * ox, H - 1, z + 4 * oz, 'stadium_banner', d, LOOK[a], force=True)
            for e in range(-4, 5): put(w, x + 4 * ox + (e if ox == 0 else 0), H + 5, z + 4 * oz + (e if oz == 0 else 0), 'roof_scallop', d, LOOK[a])
        q = 4                                                                 # the roof: steep, stripes running up to the tip
        for y in range(H + 6, H + 17):
            for dx in range(-q, q + 1):
                for dz in range(-q, q + 1):
                    if max(abs(dx), abs(dz)) == q or q == 0 or (y == H + 6 and q == 4): w.set(x + dx, y, z + dz, a if int((math.degrees(math.atan2(dz, dx)) + 372) // 22.5) % 2 or q == 0 else b)
            if y > H + 6 and (y - H) % 2 == 0: q = max(0, q - 1)
        put(w, x, H + 17, z, 'house_flag', 'east', LOOK[a]); w.set(x, H + 5, z, 'lantern[hanging=true]'); climb(w, x, z, H, cx, cz, a)
        put(w, x + (2 if x < cx else -2), H + 1, z + 2, 'fire_bowl', 'north', 0); seats.append((x, H + 1, z))
    # hoops: one round model each, opening six blocks wide; the centres are the markers
    for s, nm in ((-1, 'north'), (1, 'south')):
        ctr = []
        for hx, base in ((220, 80), (230, 83), (240, 80)): put(w, hx, base, 46 * s, 'quidditch_hoop', 'north', base > 80); ctr.append((hx, base, 46 * s))
        w.mark(f'quidditch.hoops_{nm}', *ctr)
    y = max(w.top(x, -61) for x in range(227, 234)); put(w, 230, y + 1, -61, 'stadium_board', 'south')
    put(w, 195, 71, 0, 'commentator_desk', 'east')
    # changing rooms and broom shed outside the west gate
    for zz, st, wd, t in ((-18, 'oak', 12, ['Changing', 'rooms']), (8, 'brown', 9, ['Brooms', 'and balls'])):
        f = w.frame(179, zz, 'west'); house(f, wd, 8, st, h1=5, floors=1, jetty=0, ridge='u', pitch=1, snow=0); m = wd // 2; door(f, m, 0, 0, TIMBER[st]['wood']); f.sign(m + 1, 1, -1, t, 'dark_oak_wall_sign'); lit(f, m, 3, 4)
        window(f, 1, 1, 0, 2, 2, 'spruce')
        for u in range(1, wd - 1):
            if zz < 0: f.set(u, 0, 6, 'barrel[facing=@F]' if u % 3 else 'spruce_stairs[facing=@B]'); f.set(u, 1, 6, 'barrel[facing=@F]' if u % 3 else 'air'); f.put(u, 0, 6, 'robe_rack', u % 3) if u % 3 == 0 and u != 4 else f.set(u, 2, 6, 'dark_oak_slab')
            else: f.put(u, 0, 6, 'broom_rack') if u % 2 else f.set(u, 0, 6, 'barrel[facing=up]')
        if zz < 0: w.mark('secret.pitch_locker', f.pos(8, 0, 5)); w.mark('quidditch.ladder', f.pos(4, 0, 4)); f.fill(1, 0, 3, 1, 0, 5, 'spruce_slab'); f.set(4, 0, 6, 'chest[facing=@F]', chest_nbt())
    w.set(230, 64, 0, 'chiseled_bookshelf[facing=west]') if False else None
    for x, z in ((228, 6), (232, -6)): pass
    # climb: open stair into one tower on the west side is not needed; seats are on the tiers
    tiers = []
    for ang in (165, 195, 172, 188, 100, 260, 104, 256, 15, 345, 80, 280, 8, 352, 172, 188, 90, 270):
        t = math.radians(ang); c, s = math.cos(t), math.sin(t); k = 1 / (abs(c / A) ** 2.6 + abs(s / B) ** 2.6) ** (1 / 2.6); d = 4.6
        x, z = int(round(cx + c * (k + d))), int(round(cz + s * (k + d))); tiers.append((x, w.top(x, z) + 1, z)) if w.top(x, z) < 74 and len(tiers) < 12 and (x, w.top(x, z) + 1, z) not in tiers else None
    w.mark('quidditch.stands', *tiers); w.mark('quidditch.towers', *seats); w.mark('quidditch.centre', (230, 64, 0)); w.mark('npc.hooch.1', (224, 64, 4)); w.mark('npc.lee.1', tiers[0])
    ringp = []
    for i in range(14):
        t = 2 * math.pi * i / 14 + math.pi; ringp.append((int(round(cx + 24 * math.cos(t))), 72 + int(round(6 + 6 * math.sin(2 * t))), int(round(38 * math.sin(t)))))
    w.mark('path.flying.rings', *ringp)
    w.mark('path.maze', (230, 64, 40), (222, 64, 22), (238, 64, 0), (223, 64, -20), (230, 64, -38)); w.mark('story.cup', (230, 64, -40))
    for x, z in ((188, 5), (188, -5), (236, 71), (244, 71)): lamp(w, x, z, 64)
    for x, z in ((199, 4), (199, -4), (210, 30), (210, -30), (250, 30), (250, -30), (262, 0), (230, 52), (230, -52)):                 # braziers round the grass
        put(w, x, 64, z, 'fire_bowl', 'north', 1)
    w.fill((235, 70, 60), (245, 70, 60), 'air') if False else None


# ---------- Shrieking Shack

def shack(w):
    r = w.rng; x0, z0, x1, z1 = 141, 261, 159, 279                       # outside; walls are hollow so that something can move in them
    plank = lambda x, y, z: 'hogwarts_saga:weathered_boards'
    w.fill((x0, 63, z0), (x1, 63, z1), 'dark_oak_planks')
    for fl, (yb, yt) in enumerate(((64, 69), (70, 75))):
        lean = fl
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                m = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(yb, yt + 1):
                    if y == yt: s = plank(x, y, z)
                    elif m == 0: s = plank(x, y, z)
                    elif m == 1: s = 'air'
                    elif m == 2: s = 'dark_oak_planks' if (x + z) % 5 else 'spruce_planks'
                    else: s = 'air'
                    w.set(x + (lean if fl else 0), y, z, s)
    # posts, broken boards, boarded windows
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): w.fill((x, 64, z), (x, 69, z), 'dark_oak_log[axis=y]'); w.fill((x + 1, 70, z), (x + 1, 75, z), 'dark_oak_log[axis=y]')
    for (x, z, ax) in ((146, z0, 0), (154, z0, 0), (146, z1, 0), (154, z1, 0), (x1, 266, 1), (x1, 274, 1), (x0, 275, 1)):
        for yb in (65, 72):
            for a in range(2):
                xx, zz = (x + a + (yb > 70), z) if not ax else (x + (yb > 70), z + a); d = {z0: 'north', z1: 'south'}.get(z) if not ax else ('east' if x == x1 else 'west')
                for y in (yb, yb + 1): w.set(xx, y, zz, 'glass_pane' if (xx * 3 + y * 5 + zz) % 3 else 'air')
            o = DIRS[d]; c = (x + (yb > 70) + o[0], yb + 1, z + o[1])
            if w.get(*c) in ('', 'air'): put(w, *c, 'nailed_boards', d, 0)
            c2 = (c[0] + (1 if not ax else 0), yb, c[2] + (1 if ax else 0))
            if w.get(*c2) in ('', 'air'): put(w, *c2, 'nailed_boards', d, 1)
    # one window upstairs still open towards the castle
    w.fill((150, 72, z0), (152, 73, z0), 'air'); w.fill((150, 72, z0 + 1), (152, 73, z0 + 2), 'air'); w.set(150, 74, z0, 'dark_oak_planks')
    # front door west: gap in the boards
    w.air((x0, 64, 269), (x0 + 2, 66, 270)); w.set(x0, 66, 269, 'dark_oak_slab[type=top]'); w.set(x0, 64, 268, 'dark_oak_log[axis=y]'); w.set(x0, 65, 268, 'dark_oak_log[axis=y]'); w.set(x0 - 1, 64, 271, 'dark_oak_trapdoor[facing=west,half=bottom]')
    for z in (268, 271): w.fill((x0 + 1, 64, z), (x0 + 1, 68, z), 'dark_oak_planks')
    w.fill((x0 + 1, 67, 269), (x0 + 1, 67, 270), 'dark_oak_planks')
    # holes: 2 wide, 2 high, black behind
    holes = [((144, 64, 264), (145, 65, 263), 'z'), ((143, 64, 266), (143, 65, 267), 'x'), ((143, 64, 275), (143, 65, 276), 'x'), ((157, 64, 266), (157, 65, 267), 'x'), ((157, 64, 273), (157, 65, 274), 'x'), ((148, 64, 277), (149, 65, 277), 'z')]
    holes[0] = ((145, 64, 263), (146, 65, 263), 'z')
    for a, b, k in holes: w.air(a, b)
    w.mark('boss.nagini.hole', *[a for a, b, k in holes])
    # ground floor
    r0 = lambda *a: w.set(*a)
    for x, z in ((147, 266), (152, 273), (155, 268), (146, 274)): r0(x, 63, z, 'coarse_dirt')
    for x, z, s in ((155, 275, 'cobweb'), (146, 266, 'decorated_pot'), (155, 265, 'barrel[facing=west]'), (145, 275, 'cobweb'), (155, 264, 'cobweb')): r0(x, 64, z, s)
    r0(152, 68, 270, 'iron_chain'); r0(152, 67, 270, 'lantern[hanging=true]'); r0(147, 68, 273, 'soul_lantern[hanging=true]'); r0(147, 68, 266, 'soul_lantern[hanging=true]')
    w.fill((147, 64, 279 - 2), (147, 64, 277), 'dark_oak_planks')
    put(w, 146, 64, 272, 'broken_piano', 'east'); put(w, 153, 64, 271, 'inn_chair', 'west', 3); put(w, 152, 64, 276, 'claw_marks', 'north', 0); put(w, 150, 64, 276, 'claw_marks', 'north', 1)
    furn = [(155, 64, 270, 'inn_table', 'west', 1), (154, 64, 270, 'inn_chair', 'east', 3), (154, 64, 275, 'armchair_gryffindor', 'north', 0), (152, 64, 263, 'junk_heap', 'south', 1), (151, 64, 275, 'file_drawers', 'north', 0), (155, 64, 269, 'junk_heap', 'west', 3)]          # along the walls: middle and holes belong to the snake
    for a, b, c, n, d, k in furn:
        if (n in PROPS or n in CASTLE_PROPS) and w.get(a, b, c) == 'air': put(w, a, b, c, n, d, k)
    # stairs along the east wall
    for i in range(6):
        for zz in (264, 265):
            x = 149 + i; w.set(x, 64 + i, zz, 'dark_oak_stairs[facing=east]')
            for y in range(64, 64 + i): w.set(x, y, zz, 'dark_oak_planks')
            w.air((x, 69, zz), (x, 69, zz)) if i < 5 else None
    w.air((149, 69, 264), (153, 69, 265)); w.set(154, 69, 264, 'dark_oak_stairs[facing=east]'); w.set(154, 69, 265, 'dark_oak_stairs[facing=east]')
    for x in range(149, 154): w.set(x, 70, 266, 'dark_oak_fence')
    # upstairs: bed, claw marks, torn paper
    f = w.frame(145, 276, 'north', 70)
    put(w, 154, 70, 274, 'ripped_bed', 'north')
    for x in (147, 149, 151): put(w, x, 70, 276, 'claw_marks', 'north', x % 2)
    for x, z, s in ((156, 268, 'cobweb'), (156, 266, 'bookshelf')): w.set(x, 70, z, s)
    w.set(151, 74, 270, 'lantern[hanging=true]'); w.set(147, 74, 274, 'soul_lantern[hanging=true]')
    # roof, crooked, with a hole
    f = w.frame(x0 + 1, z0, 'north', 64); top = roof(f, 0, 18, 0, 18, 12, 'cobbled_deepslate', 'v', 2, 1, .12, 'dark_oak_planks')
    for x, y, z in ((146, 82, 268), (147, 84, 269), (147, 83, 269), (146, 83, 269), (147, 85, 268), (146, 81, 268), (147, 84, 268), (146, 82, 269)): w.set(x, y, z, 'air')
    chimney_stack(f, 14, 13, 14, top + 1, False)
    # leaning tower room
    f = w.frame(156, 272, 'south', 64); f.fill(0, 6, 0, 5, 17, 5, 'dark_oak_planks'); f.fill(1, 7, 1, 4, 16, 4, 'air'); f.fill(5, 0, 0, 5, 5, 0, 'dark_oak_log[axis=y]'); f.fill(5, 0, 5, 5, 5, 5, 'dark_oak_log[axis=y]')
    f.fill(2, 12, 0, 3, 13, 0, 'glass_pane'); f.fill(5, 12, 2, 5, 13, 3, 'yellow_stained_glass_pane'); roof(f, 0, 5, 0, 5, 18, 'cobbled_deepslate', 'v', 2, 1, .1, 'dark_oak_planks')
    w.air((154, 70, 267), (156, 74, 271)); 
    for x, y, z, s in ((151, 74, 270, 'lantern[hanging=true]'),): w.set(x, y, z, s)
    # cellar with the tunnel mouth
    w.fill((145, 57, 259), (155, 62, 269), 'stone'); w.fill((146, 58, 260), (154, 61, 268), 'air'); w.fill((146, 57, 260), (154, 57, 268), 'coarse_dirt')
    for x in range(146, 155):
        for z in range(260, 269):
            if (x * 5 + z * 3) % 7 == 0: w.set(x, 57, z, 'packed_mud')
    for z in range(232, 260):                                             # the last bit of tunnel, closed by a fall of earth
        for x in range(148, 153):
            for y in range(57, 62): w.set(x, y, z, 'air' if 149 <= x <= 151 and 58 <= y <= 60 and z > 240 else 'rooted_dirt' if (x + y + z) % 3 else 'coarse_dirt')
        if z % 6 == 0 and z > 240: w.set(149, 60, z, 'dark_oak_fence'); w.set(151, 60, z, 'dark_oak_fence'); w.set(150, 60, z, 'lantern[hanging=true]') if z % 12 == 0 else None
    w.set(150, 61, 264, 'lantern[hanging=true]')
    for y in range(58, 63): w.set(146, y, 268, 'ladder[facing=east]'); w.set(145, y, 268, 'stone')
    w.set(146, 63, 268, 'dark_oak_trapdoor[facing=east,half=top,open=false]')
    # paper hangs on every inner wall, whole below the ceiling, in rags lower down; upstairs the moon falls through the gaps
    for fl, (ya, yb) in enumerate(((64, 68), (70, 74))):
        for z in range(z0 + 3, z1 - 2):
            for x in range(x0 + 3, x1 - 1 + fl):
                for d, (ox, oz) in DIRS.items():
                    bx, bz = x - ox, z - oz
                    if not (bx in (x0 + 2 + fl, x1 - 2 + fl) or bz in (z0 + 2, z1 - 2)): continue
                    for y in range(ya, yb + 1):
                        q = (x * 7 + z * 11 + y * 5) % 9
                        if w.get(x, y, z) != 'air' or w.get(bx, y, bz) not in ('dark_oak_planks', 'spruce_planks'): continue
                        k = 0 if y >= yb - 1 and q else 1 if y == yb - 2 and q > 2 else 2 if y == ya and q > 3 else None
                        if k is not None: put(w, x, y, z, 'torn_wallpaper', d, k)
    for x, z in ((148, 268), (153, 272), (150, 275)): w.set(x, 73, z, 'light[level=7]') if w.get(x, 73, z) == 'air' else None
    for a, b, c, n, d, k in ((149, 70, 269, 'junk_heap', 'north', 2), (154, 70, 269, 'inn_chair', 'north', 3), (147, 70, 272, 'wardrobe', 'east', 0), (152, 70, 275, 'torn_wallpaper', 'north', 2)):
        if (n in PROPS or n in CASTLE_PROPS) and w.get(a, b, c) == 'air': put(w, a, b, c, n, d, k)
    w.mark('story.tunnel_b', (150, 58, 262)); w.mark('story.shack_room', (150, 70, 271)); w.mark('boss.nagini', (150, 64, 270)); w.mark('secret.shack_wallpaper', (149, 70, 275)); w.mark('npc.lupin.shack', (152, 70, 272)); w.mark('grounds.shack_tunnel', (150, 58, 242), (150, 58, 258))
    # fence with a gap, dead trees, warning
    for x in range(132, 169):
        for z in range(252, 290):
            if (x in (132, 168) or z in (252, 289)) and not (x == 132 and 267 <= z <= 272) and (x * 7 + z * 3) % 11: h = w.top(x, z); w.set(x, h + 1, z, 'dark_oak_fence')
    w.set(131, 64, 266, 'dark_oak_sign[rotation=4]', sign_nbt(['Keep out', '', 'It screams', 'at night']))
    for x, z in ((136, 256), (164, 257), (163, 285), (137, 284)): tree(w, x, z, 'dead', 1.1)
    lamp(w, 130, 274, None, 'grave'); lamp(w, 138, 267, 64, 'grave'); put(w, 131, w.top(131, 262) + 1, 262, 'snowy_stile', 'west')


# ---------- graveyard

def graveyard(w):
    cx, cz, r = -250, 260, w.rng; way = lambda x, z: abs(z - (257 + 3 * smooth((-232 - x) / 22))) if x > -259 else 99
    for x, z, d in ring(cx, cz, 0, 23):
        q, p = w.fine[z - Z0, x - X0], w.patch[z - Z0, x - X0]; e = way(x, z)
        w.set(x, 63, z, ('gravel' if q > .2 else 'coarse_dirt') if e < 1.3 else 'coarse_dirt' if e < 2.2 and q > 0 else 'soul_soil' if q > .5 else 'mud' if q < -.62 else 'pale_moss_block' if p > -.1 else 'grass_block')
    for x, z, d in ring(cx, cz, 23, 24.3):
        if x > cx and abs(z - 257) <= 3: continue
        w.set(x, 63, z, 'mossy_cobblestone' if (x + z) % 3 else 'cobblestone')
        if (x * 3 + z * 7) % 23 == 0: w.fill((x, 64, z), (x, 65, z), 'mossy_stone_bricks'); w.set(x, 66, z, 'stone_brick_slab')
        else: w.set(x, 64, z, 'hogwarts_saga:grave_railing')
    for z in (253, 254, 260, 261): w.set(-227, 64, z, 'hogwarts_saga:grave_railing')
    put(w, -227, 64, 257, 'graveyard_gate', 'east'); lamp(w, -225, 253, 64, 'grave'); lamp(w, -225, 261, 64, 'grave')
    # graves in crooked rows that lead to the tomb; the middle stays open for the duel
    n = 0; kinds = ('gravestone', 'mossy_gravestone', 'cracked_gravestone', 'mossy_gravestone')
    for gz in range(241, 282, 4):
        for gx in range(-270, -230, 4):
            x, z = gx + gz // 4 % 2 * 2 + (gx * 3 + gz) % 2, gz + (gx % 3) - 1; d = math.hypot(x - cx, z - cz)
            if d < 8 or d > 21 or way(x, z) < 2.4 or (-264 <= x <= -252 and z < 259) or (-266 <= x <= -257 and 256 <= z <= 264) or (-244 < x < -236 and 247 < z < 255) or math.hypot(x + 240, z - 271) < 4 or math.hypot(x + 262, z - 272) < 3 or abs(x + 236) < 2 and abs(z - 262) < 2: continue
            n += 1; k = (n * 5 + gz) % 8; put(w, x, 64, z, kinds[(n * 7 + gx) % 4], 'east', k * 4 + (n * 3) % 4)
            for t in (1, 2):
                if w.get(x + t, 64, z) == '': w.set(x + t, 63, z, 'rooted_dirt' if n % 4 else 'mud')
            if n % 9 == 0 and w.get(x + 1, 64, z) == '': w.set(x + 1, 64, z, 'candle[candles=2,lit=true]')
            elif n % 11 == 3 and w.get(x + 1, 64, z) == '': w.set(x + 1, 64, z, 'wither_rose')
    # the stone with the name
    put(w, -240, 64, 250, 'gravestone', 'south', 0); w.set(-241, 64, 250, 'mossy_cobblestone_wall'); w.set(-241, 65, 250, 'pale_oak_sign[rotation=0]', sign_nbt(['Corvin Thale', '', 'A quiet pupil', '']))
    w.set(-241, 64, 251, 'candle[candles=1,lit=true]')
    w.mark('story.thale_stone', (-240, 64, 252))
    # the tomb of the Riddles: a winged figure with a scythe that holds its prisoner
    put(w, -263, 64, 260, 'riddle_statue', 'east'); w.set(-259, 64, 260, 'cauldron')
    for z in (256, 264): w.set(-261, 64, z, 'black_candle[candles=3,lit=true]')
    # one enormous yew, bare, leaning over the graves: a trunk of several stems grown together, limbs that reach out level and then bend up
    x, z = -240, 271; core = lambda i: (x - .2 * max(0, i - 3) - .018 * i * i, z - .12 * i)
    for i in range(13):
        cx_, cz_ = core(i); q = 2.5 - .8 * min(i, 2) * .5 - .1 * i
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                a = math.atan2(dz, dx); X_, Z_ = int(round(cx_)) + dx, int(round(cz_)) + dz
                if math.hypot(X_ - cx_, Z_ - cz_) < q * (1 + .22 * math.sin(a * 3 + i * .35)): w.set(X_, 64 + i, Z_, 'dark_oak_wood')
    for a, L in ((.3, 4), (1.7, 4), (2.9, 3), (4.1, 4), (5.3, 3)): limb(w, (x + 1.5 * math.cos(a), 65, z + 1.5 * math.sin(a)), (x + L * math.cos(a), 64, z + L * math.sin(a)), 'dark_oak_wood')      # roots
    for k in range(10):
        a = k * 2.4 + .4; i = 5 + k * 5 % 8; cx_, cz_ = core(i); L = 8.5 - i * .3 + r.rand() * 2.5; kn = (cx_ + L * .55 * math.cos(a), 64 + i + 1.2, cz_ + L * .55 * math.sin(a)); end = (cx_ + L * math.cos(a + .25), 64 + i + 3.4 + r.rand() * 2, cz_ + L * math.sin(a + .25))
        limb(w, (cx_, 64 + i, cz_), kn, 'dark_oak_wood'); up = limb(w, kn, end, 'dark_oak_wood', 'dark_oak_fence'); side = limb(w, kn, (kn[0] + 2.6 * math.cos(a - .9), kn[1] + 2, kn[2] + 2.6 * math.sin(a - .9)), 'dark_oak_fence')
        for p in (up[-1], side[-1], up[len(up) // 2]):
            u = (p[0], p[1] + 1, p[2]); put(w, *u, 'bare_twigs', ('north', 'east', 'south', 'west')[k % 4], 1 + 2 * (k % 3)) if w.get(*u) in ('', 'air') else None
    cx_, cz_ = core(12); limb(w, (cx_, 76, cz_), (cx_ - 1, 80, cz_ + 1), 'dark_oak_wood', 'dark_oak_fence')
    for p, k in (((-245, 64, 250), 0), ((-262, 72, 260), 1), ((-233, 64, 266), 2)):
        y = p[1]
        while w.get(p[0], y, p[2]) not in ('', 'air'): y += 1
        put(w, p[0], y, p[2], 'sitting_crow', 'east', k)
    for x, z, d in ring(cx, cz, 0, 22.5):
        if w.get(x, 64, z) == '' and way(x, z) > 1.5 and w.get(x, 63, z) != 'gravel':
            q = r.rand()
            if q < (.05 if d < 7 else .17): put(w, x, 64, z, 'withered_grass', ('north', 'east', 'south', 'west')[int(q * 997) % 4], int(q * 9973) % 4)
            elif q < .24: w.set(x, 64, z, f'leaf_litter[facing=north,segment_amount={1 + int(q * 997) % 4}]')
            elif q < .29 and d > 7: w.set(x, 64, z, 'pale_moss_carpet')
    # crypt chapel, north west, half fallen in
    f = w.frame(-262, 247, 'south'); W, D = 9, 11
    f.fill(0, -1, 0, W - 1, -1, D - 1, 'stone_bricks'); f.box(0, 0, 0, W - 1, 6, D - 1, 'stone_bricks'); f.fill(1, 0, 1, W - 2, 7, D - 2, 'air')
    for u in range(W):
        for v in range(D):
            if u in (0, W - 1) or v in (0, D - 1):
                X, _, Z = f.pos(u, 0, v); cutoff = 7 - int(max(0, (v - 4) * .9 + 2 * w.fine[Z - Z0, X - X0]))
                f.fill(u, max(1, cutoff), v, u, 7, v, 'air')
                for y in range(cutoff):
                    if w.fine[(Z + y * 5 - Z0) % NZ, X - X0] > .3: f.set(u, y, v, 'mossy_stone_bricks' if y < 4 else 'cracked_stone_bricks')
    for v in (3, 6): f.fill(0, 2, v, 0, 4, v, 'air'); f.fill(W - 1, 2, v, W - 1, 4, v, 'air')
    f.fill(3, 0, 0, 5, 3, 0, 'air'); f.set(3, 3, 0, 'stone_brick_stairs[facing=@L,half=top]'); f.set(5, 3, 0, 'stone_brick_stairs[facing=@R,half=top]')
    for u in range(W):
        i = min(u, W - 1 - u)
        f.fill(u, 7, 0, u, 7 + i, 0, 'stone_bricks')
        for v in range(0, 5): f.set(u, 8 + i, v, f'deepslate_tile_stairs[facing={"@R" if u < W // 2 else "@L"}]' if u != W // 2 else 'deepslate_tile_slab[type=bottom]')
    f.fill(4, 7, 0, 4, 8, 0, 'air'); f.set(4, 13, 0, 'stone_brick_wall'); f.set(4, 14, 0, 'stone_brick_wall')
    f.fill(2, 0, 8, 6, 0, 8, 'chiseled_stone_bricks'); f.set(4, 1, 8, 'soul_lantern'); f.set(2, 1, 8, 'black_candle[candles=3,lit=true]')
    f.fill(3, 0, 5, 5, 0, 6, 'polished_deepslate_slab'); f.sign(4, 1, 7, ['the darkest', 'name', '', ''], 'dark_oak_wall_sign') if False else None
    # crypt below: stair behind the altar
    f.fill(1, -6, 0, 7, -2, 9, 'deepslate_bricks'); f.fill(2, -5, 1, 6, -3, 8, 'air')
    f.fill(6, -1, 4, 7, -1, 8, 'air') if False else None
    for i in range(5): f.fill(1, -1 - i, 7 - i, 1, 1, 7 - i, 'air'); f.set(1, -1 - i, 7 - i, 'stone_brick_stairs[facing=@B]'); f.set(0, -1 - i, 7 - i, 'deepslate_bricks')
    f.fill(1, -5, 1, 1, -3, 2, 'air'); f.fill(1, -5, 3, 1, -3, 3, 'air'); f.set(1, -5, 3, 'stone_brick_stairs[facing=@B]'); f.set(1, -1, 7, 'stone_brick_stairs[facing=@B]')
    for u, v in ((3, 6), (5, 6)): f.fill(u, -5, v, u, -5, v + 1, 'polished_deepslate'); f.fill(u, -4, v, u, -4, v + 1, 'deepslate_tile_slab')
    f.set(4, -3, 4, 'soul_lantern[hanging=true]'); f.set(4, -4, 8, 'chiseled_deepslate'); f.set(6, -5, 1, 'cobweb')
    w.mark('secret.graveyard_crypt', f.pos(4, -5, 5))
    w.mark('boss.voldemort_return', (cx, 64, cz)); w.mark('boss.voldemort_return.cup', (-262, 64, 272)); w.mark('grounds.graveyard.cauldron', (-259, 64, 260)); w.mark('npc.villager.graveyard', (-236, 64, 262))
    for x, z in ((-262, 272), (-263, 272), (-262, 273), (-261, 272)):
        for y in (64, 65, 66, 67): w.set(x, y, z, 'air') if w.get(x, y, z) else None
    for x, z in ((-256, 279), (-233, 266), (-270, 268)): tree(w, x, z, 'dead', 1, 64) if w.get(x, 64, z) in ('', 'air') else None
    # the church window still stands in the east wall; its bell lies in the grass
    f.fill(3, 0, 10, 5, 6, 10, 'air'); f.fill(3, 0, 10, 5, 0, 10, 'mossy_stone_bricks'); f.put(4, 1, 10, 'broken_tracery'); put(w, -252, 64, 250, 'fallen_bell', 'east')
    for v in (2, 6, 9):
        for u, d in ((-1, '@L'), (W, '@R')): f.fill(u, 0, v, u, 2, v, 'mossy_stone_bricks') if f.get(u, 0, v) in ('', 'air') else None; f.set(u, 3, v, f"stone_brick_stairs[facing={'@R' if u < 0 else '@L'}]") if f.get(u, 3, v) in ('', 'air') else None
    for v in (1, 4, 5, 8):
        for u, d in ((-1, '@L'), (W, '@R')):
            for y in range(5):
                if f.get(u, y, v) in ('', 'air') and f.get(0 if u < 0 else W - 1, y, v) not in ('', 'air') and (y * 3 + v) % 4: f.put(u, y, v, 'wall_ivy', (y + v) % 3, d)
    for v in range(-5, 0):
        for u in (3, 4, 5): f.set(u, -1, v, 'mossy_stone_bricks' if (u + v) % 3 else 'gravel') if f.get(u, 0, v) in ('', 'air') else None


TIMBER['gaunt'] = dict(base='stone_bricks', base2='cracked_stone_bricks', post='polished_andesite', beam='stone_bricks', fill='andesite', floor='dark_oak_planks', roof='deepslate_tile', wood='dark_oak')


def manor(w, land):
    """The Riddle house: three grey storeys on the rise behind the tomb, in line with gate and statue. Closed; one window is lit."""
    X1, z0, W, D = -306, 253, 25, 13; hs = [land.h[z - Z0, x - X0] for x in range(X1 - D, X1 + 1) for z in range(z0, z0 + W)]; y = max(int(np.median(hs)), 66) + 1
    for x in range(X1 - D - 1, X1 + 3):
        for z in range(z0 - 2, z0 + W + 2):
            h = int(land.h[z - Z0, x - X0]); inside = X1 - D < x <= X1 and z0 <= z < z0 + W
            if h >= y: w.fill((x, y, z), (x, h, z), 'air')
            w.fill((x, min(h, y - 1), z), (x, y - 1, z), 'cobblestone' if inside else 'mossy_cobblestone' if (x + z) % 3 else 'coarse_dirt')
    f = w.frame(X1, z0, 'east', y); yy, t = house(f, W, D, 'gaunt', h1=6, h2=5, floors=3, ridge='u', jetty=0, snow=0, chimney=None)
    for u in (3, 20): chimney_stack(f, u, 6, yy, t + 3, False)
    for u in (4, 18): dormer(f, u, yy, 0, TIMBER['gaunt'])
    f.fill(9, 6, -2, 15, 6, -1, 'deepslate_tiles'); [f.fill(u, 0, -2, u, 5, -2, 'stone_brick_wall') for u in (9, 15)]; f.fill(11, 0, 0, 13, 3, 0, 'dark_oak_planks'); f.fill(12, 0, 0, 12, 2, 0, 'dark_oak_log[axis=y]')
    f.fill(1, 7, 4, 23, 16, 4, 'black_concrete'); f.fill(16, 13, 1, 16, 15, 3, 'black_concrete'); f.fill(20, 13, 1, 20, 15, 3, 'black_concrete'); f.set(18, 14, 2, 'light[level=15]'); lit(f, 18, 16, 2)
    for u in (2, 6, 17, 21): window(f, u, 1, 0, 2, 3, 'dark_oak', lit=False); f.put(u, 2, -1, 'nailed_boards', u % 2)
    for u in range(W):
        for q in range(12):
            if (u * 5 + q * 3) % 7 < 3 and w.fine[(z0 + u) - Z0, q + 200] > -.1 and f.get(u, q, -1) in ('', 'air') and f.get(u, q, 0) not in ('', 'air', 'glass_pane'): f.put(u, q, -1, 'wall_ivy', (u + q) % 3)
    for x in range(X1 + 3, -274):                                          # weedy drive
        for z in range(263, 267): h = int(land.h[z - Z0, x - X0]); w.set(x, h, z, 'gravel' if w.fine[z - Z0, x - X0] > -.2 else 'coarse_dirt')
    for x, z in ((X1 + 8, 256), (X1 + 12, 273), (X1 + 5, 277)): tree(w, x, z, 'dead', 1.1)


# ---------- dragon arena

def arena(w, land):
    cx, cz = 330, 200; beds, burn = noise(71, 13), noise(72, 9)
    for z in range(cz - 41, cz + 42):
        for x in range(cx - 41, cx + 42):
            d = math.hypot(x - cx, z - cz); q = w.fine[z - Z0, x - X0]; p = w.patch[z - Z0, x - X0]
            if d > 40.5: continue
            west = x < cx and abs(z - 200) <= 2; east = x > cx and abs(z - 200) <= 3
            if d < 29.3:                                                       # broad beds of gravel and trodden earth, scorched where the fire falls
                b = beds[z - Z0, x - X0] + q * .12
                w.set(x, 63, z, 'blackstone' if burn[z - Z0, x - X0] + q * .1 > .55 and d < 24 else 'gravel' if b > .22 else 'coarse_dirt' if b > -.2 else 'tuff'); continue
            if west or east:
                w.set(x, 63, z, 'gravel'); w.fill((x, 64, z), (x, 68, z), 'air')
                if d > 30: w.set(x, 69, z, 'dark_oak_planks'); w.set(x, 70, z, 'dark_oak_planks') if d < 40 else None
                if west and 34 < d < 35: w.set(x, 68, z, 'lantern[hanging=true]') if z == 200 else None
                if east and 31 <= d < 32: w.fill((x, 64, z), (x, 68, z), 'iron_bars')
                continue
            if d < 32.5: H = 70 + int(round(p * 2 + (d - 29) * .8)); w.fill((x, 64, z), (x, H, z), 'stone'); [w.set(x, y, z, rock(w, x, y, z)) for y in range(64, H + 1)]
            else:
                t = int((d - 32.5) / 1.6); top = 71 + t; sect = int((math.degrees(math.atan2(z - cz, x - cx)) + 360) // 15)
                gate_side = (3 <= abs(z - 200) <= 4 and x < cx)
                w.set(x, top, z, 'spruce_planks' if t % 2 else 'stripped_spruce_log[axis=x]'); w.set(x, top - 1, z, 'spruce_planks')
                if d > 39.4: w.fill((x, 64, z), (x, top + 1, z), 'dark_oak_log[axis=y]' if (x * 3 + z * 5) % 7 == 0 else ('red_wool', 'blue_wool', 'green_wool', 'yellow_wool')[sect // 2 % 4] if sect % 2 else 'spruce_planks'); w.set(x, top + 2, z, 'spruce_fence')
                if 34 < d < 35: w.set(x, top - 2, z, 'spruce_planks')
    for i in range(40):                                                     # scratched and burnt quarry wall, chains at shoulder height
        t = math.radians(9 * i + 4); x, z = int(round(cx + 28.6 * math.cos(t))), int(round(cz + 28.6 * math.sin(t))); d = ('east' if x < cx else 'west') if abs(x - cx) > abs(z - cz) else ('south' if z < cz else 'north'); o = DIRS[OPP[d]]
        for y in (64, 65, 66):
            if w.get(x, y, z) in ('', 'air') and w.solid(x + o[0], y, z + o[1]) and (i * 7 + y) % 4 == 0: put(w, x, y, z, 'claw_marks', d, (i + y) % 2)
    # stair up to the stands, outside north of the west gate
    for i in range(12):
        for zz in (190, 191):
            x = 284 + i
            y = 64 + i
            if i < 12: w.fill((x, 64, zz), (x, y - 1, zz), 'spruce_planks') if i else None; w.set(x, y, zz, 'spruce_stairs[facing=east]'); w.air((x, y + 1, zz), (x, y + 3, zz))
    for x in range(290, 297):
        for zz in (190, 191):
            if w.get(x, 77, zz) or x > 294: w.air((x, 76, zz), (x, 79, zz)); w.set(x, 75, zz, 'spruce_planks')
    # rocks to hide behind: 4 x 4, 4 high
    rocks = []
    for i in range(8):
        t = math.radians(22.5 + 45 * i); R = 15 if i % 2 else 20; x, z = int(round(cx + R * math.cos(t))) - 2, int(round(cz + R * math.sin(t))) - 2
        top_ = (69, 67, 68, 66, 69, 67, 68, 67)[i]; hot = math.atan2(178 - z, 330 - x)
        for y in range(64, top_ + 1):                                        # jagged and leaning, no two alike; always four wide where people crouch
            lean = (y - 64) * (.35 if i % 2 else -.3); cut_ = max(0, y - 66) * .8
            for dx in range(4):
                for dz in range(4):
                    if y > 65 and (dx < cut_ * (i % 3 == 0) or dx > 3 - cut_ * (i % 3 == 1) or dz < cut_ * (i % 2) or dz > 3 - cut_ * (i % 2 == 0)): continue
                    px, pz = x + dx + int(round(lean if y > 66 else 0)), z + dz; face_ = math.cos(math.atan2(dz - 1.5, dx - 1.5) - hot) > .35
                    w.set(px, y, pz, ('blackstone' if (dx + dz + y) % 3 else 'basalt') if face_ and y < 68 else rock(w, px, y + 2, pz))
        for q in range(4): w.set(x + q, top_ + 1, z + (q * 3 + i) % 4, 'tuff_slab') if w.get(x + q, top_, z + (q * 3 + i) % 4) not in ('', 'air') else None
        for q in range(14):                                                   # fallen pieces round the foot, a shard standing on the top
            a = q * 2.4 + i; px, pz = int(round(x + 1.5 + 3.2 * math.cos(a))), int(round(z + 1.5 + 3.2 * math.sin(a)))
            if w.get(px, 64, pz) in ('', 'air') and (px, pz) != (x + 2, z + 4) and q % 3: w.set(px, 64, pz, ('tuff_slab', 'cobblestone_slab', 'andesite_slab', 'blackstone_slab', 'tuff_wall')[(q + i) % 5])
        for dx in range(5):
            for dz in range(5):
                if top_ + 1 < 72 and w.get(x + dx, top_, z + dz) not in ('', 'air', 'tuff_slab') and (dx * 3 + dz * 5 + i) % 7 == 0: w.set(x + dx, top_ + 1, z + dz, 'tuff' if i % 2 else 'stone'); w.set(x + dx, top_ + 2, z + dz, 'tuff_wall' if i % 2 else 'andesite_wall')
        rocks.append((x + 2, 64, z + 4))
    w.mark('boss.dragon.rocks', *rocks); w.set(rocks[2][0], 63, rocks[2][2], 'smooth_basalt'); w.mark('secret.dragon_eggshell', rocks[2])
    # nest
    for x, z, d in ring(330, 178, 0, 6.2):
        w.set(x, 63, z, 'packed_mud' if d < 2.6 else 'blackstone' if (x * 3 + z) % 4 else 'tuff')
        if d >= 3.6 and z < 178: w.fill((x, 64, z), (x, 64 + int((d - 3.2) * 1.2 + w.fine[z - Z0, x - X0]), z), 'tuff' if (x + z) % 3 else 'blackstone')
    put(w, 330, 64, 178, 'dragon_nest', 'south'); put(w, 329, 64, 178, 'dragon_egg_model', 'north', 1); put(w, 331, 64, 177, 'dragon_egg_model', 'west', 2)
    for x, z, k in ((325, 182, 2), (336, 181, 5), (334, 185, 1), (323, 177, 0)): put(w, x, 64, z, 'dragon_bones', ('north', 'east', 'south', 'west')[k % 4], k % 7)
    w.mark('boss.dragon', (cx, 64, cz)); w.mark('boss.dragon.nest', (330, 64, 178)); w.set(338, 64, 206, 'polished_blackstone'); put(w, 339, 64, 206, 'heavy_chain', 'north'); put(w, 340, 64, 206, 'heavy_chain', 'north'); w.mark('boss.dragon.chain', (338, 64, 206))
    for i in range(12):
        t = math.radians(15 + 30 * i); x, z = int(round(cx + 28.4 * math.cos(t))), int(round(cz + 28.4 * math.sin(t))); put(w, x, 64, z, 'fire_bowl', 'north', 1)
        x, z = int(round(cx + 39 * math.cos(t))), int(round(cz + 39 * math.sin(t))); y = w.top(x, z)
        if abs(z - 200) > 6: w.fill((x, y + 1, z), (x, y + 2, z), 'dark_oak_fence'); put(w, x, y + 3, z, 'house_flag', 'north', i % 4)
    # champions' tent
    f = w.frame(285, 206, 'north'); roofc = ('white', 'purple')
    for v in range(0, 9):
        for u in range(-5, 6):
            h = 6 - abs(u); c = roofc[(v // 2) % 2]; f.set(5 + u, h, v, f'{c}_wool'); f.set(5 + u, h - 1, v, f'{c}_wool') if abs(u) > 0 and h > 1 else None
            f.fill(5 + u, 0, v, 5 + u, max(0, h - 2), v, 'air') if abs(u) < 5 else None; f.set(5 + u, -1, v, 'spruce_planks') if abs(u) < 5 else None
    for u in range(-4, 5): f.fill(5 + u, 0, 8, 5 + u, 5 - abs(u), 8, 'purple_wool')
    lit(f, 5, 4, 4); f.set(5, 5, 4, 'dark_oak_planks'); f.put(3, 0, 6, 'tent_bunk'); f.put(7, 0, 6, 'tent_bunk'); f.put(4, 0, 3, 'brazier') if f.get(4, 0, 3) == 'air' else None; f.set(5, 0, 7, 'spruce_planks'); f.put(5, 1, 7, 'model_dragon', 0); f.put(6, 0, 7, 'inn_table', 1); f.put(4, 0, 7, 'jetty_things', 2); f.put(4, 1, 7, 'model_dragon', 3); rug(f, 4, 4, 6, 5, 'purple', 'yellow')
    for u, d in ((-1, '@L'), (11, '@R')):
        for v in (1, 4, 7): f.put(u, 0, v, 'guy_rope', 0, d) if f.get(u, 0, v) in ('', 'air') else None
    f.put(5, 7, 4, 'house_flag', 1)
    w.mark('grounds.champions_tent', f.pos(5, 0, 5)); w.mark('npc.hooch.dragon', f.pos(6, 0, 3))
    for x, z in ((294, 205), (294, 195), (288, 196)): lamp(w, x, z)


# ---------- wayside

BRIDGE = (121, 151, 206)                  # the long viaduct: begins at the castle's round stand, leaves the height of the gate, comes down to the road
def bridge_top(z):
    """Half blocks the deck lies below y 81 at z."""
    a, b, c = BRIDGE; return int(round(34 * min(1.0, max(0.0, (z - b) / (c - 1 - b)))))


def viaduct(w):
    """Eighty-five blocks on pointed arches, slim twin legs, balustrades and lanterns. The castle builds the first three blocks (approach.py) in the same form."""
    a, b, c = BRIDGE; gap = (1, 1, 2, 4, 7, 99, 99); n1, n2 = noise(911, 3.5), noise(912, 11)
    def stone(x, y, z):
        q = n1[(z + y * 3) % NZ, (x * 3 + y * 5) % NX]; r = n2[(z + y) % NZ, (x + y * 2) % NX]
        if y < 66: return 'mossy_cobblestone' if q > .25 else 'cobbled_deepslate' if r < 0 else 'deepslate_bricks'
        if r > .38: return 'andesite' if q > -.1 else 'polished_andesite'
        if q > .55: return 'cracked_stone_bricks' if y > 70 else 'mossy_stone_bricks'
        return 'tuff_bricks' if r < -.5 and q < 0 else 'stone_bricks'
    def solid(x, y, z, b_): w.set(x, y, z, b_)
    for z in range(a, c + 1):
        h2 = bridge_top(z); top = 80 - (h2 + 1) // 2; half = h2 % 2; m = (z - a - 6) % 12; d = min(m, 12 - m); pier = d <= 1; u = 6 - d
        for x in range(-4, 5):
            ax = abs(x); w.air((x, top + 1, z), (x, top + 6, z))
            solid(x, top, z, 'polished_andesite' if ax == 4 else ('stone_bricks', 'andesite', 'stone_bricks', 'cobblestone')[int((n1[z, (x * 7) % NX] + 1) * 1.99)])
            if half: solid(x, top + 1, z, 'stone_bricks' if ax == 4 else 'stone_brick_slab')
            if ax == 4:
                if top > 65: w.set(x, top - 1, z, f'stone_brick_stairs[facing={"west" if x > 0 else "east"},half=top]')
                if pier and d == 0 and top > 67:                       # a buttress under every lantern
                    for y in range(59, top - 1): solid(x, y, z, stone(x, y, z))
                    s_ = 1 if x > 0 else -1
                    for y in range(59, min(top - 3, 69)): solid(x + s_, y, z, stone(x, y, z))
                    w.set(x + s_, min(top - 3, 69), z, 'stone_brick_slab') if top > 70 else None
                y = top + 1 + half
                if d == 0 or z == c: w.set(x, y, z, 'chiseled_stone_bricks'); w.set(x, y + 1, z, 'stone_brick_wall'); w.set(x, y + 2, z, 'lantern[hanging=false]'); w.lamps.append((x, y + 2, z))
                else: put(w, x, y, z, 'balustrade', 'west' if x > 0 else 'east', 0, force=True)
                continue
            for y in range(59, top):
                arch = y > top - 1 - gap[u]; leg = pier and (ax >= 2 or y > top - 1 - (4, 3)[min(ax, 1)] or top < 69)
                if y == top - 1 or leg or (arch and not pier) or top < 67: solid(x, y, z, 'tuff_bricks' if ax == 3 and not pier and y == top - gap[u] else stone(x, y, z))
    for s in (-1, 1):                                                  # the school's gate: two pillars, a winged boar on each
        for y in range(60, 69): w.fill((s * 6 - 1, y, c + 1), (s * 6 + 1, y, c + 3), 'deepslate_bricks' if y < 65 else 'stone_bricks')
        for x, z in ((s * 6 - 1, c + 1), (s * 6 + 1, c + 1), (s * 6 - 1, c + 3), (s * 6 + 1, c + 3)): w.fill((x, 64, z), (x, 68, z), 'polished_andesite')
        w.fill((s * 6 - 1, 69, c + 1), (s * 6 + 1, 69, c + 3), 'polished_andesite'); put(w, s * 6, 70, c + 2, 'winged_boar', 'south', force=True)
        put(w, s * 6, 66, c + 4, 'wall_sconce', 'south', force=True) if 'wall_sconce' in CASTLE_PROPS else None
    w.mark('grounds.viaduct', (0, 81, a + 9), (0, 81, b - 1), (0, 64, c + 2))


def wayside(w, land):
    mark = []
    def y_at(x, z): return land.h[z - Z0, x - X0] + 1
    def post(x, z, k): put(w, x, y_at(x, z), z, 'finger_post', 'north', k)                 # arms point to the true directions
    post(-5, 128, 0); post(6, 236, 1); post(130, 133, 2); post(-70, 164, 3); post(-128, 70, 4); post(96, 266, 5); post(247, 118, 6); post(208, 262, 7)
    y = y_at(-122, -88); w.set(-122, y, -88, 'spruce_sign[rotation=8]', sign_nbt(['Do not feed', 'the tree', '', '']))
    for x, z, d in ((-24, 131, 'north'), (-22, 131, 'north'), (-20, 131, 'north')): put(w, x, y_at(x, z), z, 'broom_rack', d)
    y = y_at(-62, 188); put(w, -62, y, 188, 'giant_chess_piece', 'east', 0) if 0 else None
    def circle(cx, cz, r, n, y=None):
        for i in range(n):
            t = 2 * math.pi * i / n; x, z = int(round(cx + r * math.cos(t))), int(round(cz + r * math.sin(t))); y = y_at(x, z); h = 3 + (i * 5) % 3
            if i % 7 == 3: w.fill((x, y, z), (x + 2, y, z), 'stone'); continue
            w.fill((x, y - 1, z), (x, y + h, z), 'andesite' if i % 2 else 'stone'); w.set(x, y + 1, z, 'mossy_cobblestone')
            if i % 3 == 0 and i + 1 < n: t2 = 2 * math.pi * (i + 1) / n; w.set(int(round(cx + r * math.cos((t + t2) / 2))), y + h, int(round(cz + r * math.sin((t + t2) / 2))), 'stone_slab')
        mark.append((cx, y_at(cx, cz), cz))
    circle(-20, -160, 7, 12); circle(-52, 196, 5, 9)
    def arch(x, z, ax='x'):
        y = y_at(x, z)
        for s in (-3, 3):
            a, b = (x + s, z) if ax == 'x' else (x, z + s); h = 6 if s < 0 else 4; w.fill((a, y_at(a, b) - 1, b), (a, y + h, b), 'mossy_stone_bricks')
        for t in range(-3, 1): a, b = (x + t, z) if ax == 'x' else (x, z + t); w.set(a, y + 7 if t > -2 else y + 6, b, 'stone_bricks'); 
        mark.append((x, y, z))
    arch(141, 52, 'x'); arch(70, -131, 'z'); arch(-90, 180, 'x')
    def well(x, z):
        y = y_at(x, z)
        for dx in range(-1, 3):
            for dz in (-1, 0, 1): w.fill((x + dx, 64, z + dz), (x + dx, y - 1, z + dz), 'mossy_cobblestone') if y > 64 else None; w.air((x + dx, y, z + dz), (x + dx, y + 2, z + dz))
        put(w, x, y, z, 'roofed_well', 'north'); mark.append((x, y_at(x, z + 2), z + 2))
    well(9, 176); well(-162 + 12, 236)
    def owl(x, z):
        y = y_at(x, z); put(w, x, y, z, 'owl_carving', 'east' if x < 0 else 'west'); mark.append((x, y, z + 1))
    owl(-7, 150); owl(7, 150); owl(152, 24); owl(-130, -40)
    def bench(x, z, f):
        y = y_at(x, z); dx, dz = DIRS[f]; px, pz = (1, 0) if dz else (0, 1)
        put(w, x, y, z, 'park_bench', f, 0)
    bench(8, 214, 'west'); bench(150, 147, 'south'); bench(-60, 125, 'south') if False else None; bench(118, 129, 'south'); bench(212, 200, 'west'); bench(-126, 20, 'east'); bench(284, 145, 'west')
    def cart(x, z):
        y = y_at(x, z); w.air((x - 1, y, z - 1), (x + 3, y + 1, z + 1)); put(w, x + 1, y, z, 'hand_cart', 'north'); mark.append((x, y, z + 2))
    cart(32, 256); cart(-100, 134); cart(-104, 308)
    # gibbet tree and forgotten church stones on the graveyard road
    for x, z in ((-186, 230), (-206, 252), (-160, 218)): tree(w, x, z, 'dead', 1.3)
    # giant toadstools north of the castle
    for x, z in ((-62, -146), (-58, -150), (-66, -152)):
        y = y_at(x, z); h = 3 + (x % 3); w.fill((x, y, z), (x, y + h - 1, z), 'mushroom_stem'); blob(w, x, y + h, z, 2, 1, 2, 'red_mushroom_block', rough=0)
    # cave-in nook in the crag beside the village road
    cx, cz = -34, 222
    for z in range(cz - 3, cz + 3):
        for x in range(cx - 4, cx + 5):
            if ((x - cx) / 4.2) ** 2 + ((z - cz) / 2.8) ** 2 < 1: w.fill((x, 63, z), (x, 63, z), 'stone'); w.fill((x, 64, z), (x, 66, z), 'air'); w.set(x, 67, z, rock(w, x, 67, z)) if w.get(x, 67, z) in ('', 'air') else None
    top = lambda x: max(land.h[z - Z0, x - X0] for z in (cz - 1, cz))
    end = next((x for x in range(cx + 8, cx + 26) if top(x) <= 66 and top(x + 1) <= top(x)), cx + 14)                 # climbs one step a block and comes out where the knoll is low
    for x in range(cx + 3, end + 1):
        fl = max(63, top(end) - (end - x))
        for z in (cz - 1, cz):
            w.fill((x, 63, z), (x, fl, z), 'stone'); w.fill((x, fl + 1, z), (x, fl + 3, z), 'air')
            for zz in (cz - 2, cz + 1):
                for y in range(fl + 1, fl + 4):
                    if land.h[zz - Z0, x - X0] >= y: w.set(x, y, zz, rock(w, x, y, zz))
            if land.h[z - Z0, x - X0] >= fl + 3: w.set(x, fl + 4, z, rock(w, x, fl + 4, z))
    for x, z, y in ((cx - 4, cz, 64), (cx - 3, cz + 1, 64), (cx - 4, cz - 1, 65), (cx - 3, cz + 2, 65), (cx - 4, cz, 65)): w.set(x, y, z, 'cobblestone')
    w.set(cx, 64, cz - 2, 'chest[facing=south]', chest_nbt('chests/grounds_secret')); w.set(cx + 1, 64, cz - 2, 'gold_block'); w.set(cx - 1, 66, cz, 'lantern[hanging=true]'); w.set(cx + 2, 64, cz + 1, 'decorated_pot')
    w.mark('passage.mirror.b', (cx, 64, cz)); w.mark('grounds.wayside', *mark)


def fill_light(w, land, L):
    """Where the lamps leave a path or an anchor dark, an invisible light block helps: the posts stay few, nobody walks blind."""
    spots = [(x, 66, z, 12) for x, z in ((231, 1), (330, 200), (170, 140), (0, 300), (-20, 300), (20, 300))] + [(-250, 66, 260, 10), (0, 14, 220, 14), (-18, 14, 222, 13), (18, 14, 222, 13), (0, 14, 234, 12), (230, 66, -44, 10), (230, 66, 44, 10), (165, 66, 147, 11), (330, 66, 180, 12), (346, 66, 214, 10), (314, 66, 186, 10), (205, 66, 171, 10)]
    for x, y, z, v in spots: w.set(x, y, z, f'light[level={v}]') if w.get(x, y, z) in ('', 'air') else print('no room for light at', x, y, z)
    done = [(x, z) for x, _, z, _ in spots]; n = 0
    for name, s in land.lines.items():
        for x, z in s[::2]:
            x, z = int(round(x)), int(round(z)); k = (z - Z0, x - X0); y = int(land.h[k]) + 1
            if land.foreign[k] or L[y - Y0, k[0], k[1]] >= 8 or any((x - a) ** 2 + (z - b) ** 2 < 14 for a, b in done): continue
            if w.get(x, y + 2, z) not in ('', 'air'): continue
            w.set(x, y + 2, z, 'light[level=14]'); done.append((x, z)); n += 1
    print(n, 'hidden lights on paths')


def path_lamps(w, land):
    """A lamp every 17 blocks, sides alternating, on every path; each kind of path has its own."""
    seen = []
    for name, width, kind, _ in LAND.PATHS:
        s = land.lines[name]; acc, side = 6.0, 1
        for i in range(1, len(s) - 1):
            acc += float(np.hypot(*(s[i] - s[i - 1])))
            if acc < 17: continue
            t = s[i + 1] - s[i - 1]; t = t / (np.hypot(*t) or 1); ok = False
            for sd in (side, -side):
                for off in (width / 2 + 1.6, width / 2 + 2.6):
                    x, z = int(round(s[i][0] - t[1] * sd * off)), int(round(s[i][1] + t[0] * sd * off)); k = (z - Z0, x - X0)
                    if land.foreign[k] or not land.land[k] or land.pd[k] < .8 or any((x - a) ** 2 + (z - b) ** 2 < 64 for a, _, b in w.lamps): continue
                    y = land.h[k] + 1; ax = (int(round(t[1] * sd)), 0) if abs(t[1]) > abs(t[0]) else (0, -int(round(t[0] * sd)))
                    if abs(land.h[int(s[i][1]) - Z0, int(s[i][0]) - X0] + 1 - y) > 1: continue
                    if any(w.a[y + q - Y0, k[0] + dz, k[1] + dx] for q in range(5) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if not (q == 0)): continue
                    lamp(w, x, z, y, {'shore': 'stone', 'tomb': 'stone', 'jetty': 'stone', 'farshore': 'stone', 'grave': 'grave', 'gravewest': 'grave'}.get(name, 'road'), ax); ok = True; break
                if ok: break
            if ok: acc = 0; side = -side
            else: acc = 14
