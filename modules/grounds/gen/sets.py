"""Hidden sets in the solid stone below the map: Diagon Alley, platform pillar, night train, the white station, the memory stage. All sealed."""
from kit import *
from hogsmeade import lit, rug, SIGNS, BOARDS

F = 12                                      # feet height of every set


def shell_box(w, a, b, s):
    """Hollow box: walls of s around the air between a and b."""
    w.fill((a[0] - 1, a[1] - 1, a[2] - 1), (b[0] + 1, b[1] + 1, b[2] + 1), s); w.air(a, b)


def front(w, x0, x1, z, side, mats, floors=3, sign=None, open_=False):
    """Leaning front: every storey comes one block further out. side -1: north side of the street, looking south."""
    wall, post_, wood, roofm, glass = mats; out = 1 if side < 0 else -1; m = (x0 + x1) // 2; y = F
    for fl in range(floors):
        zz = z + out * fl; h = 5 if fl == 0 else 4
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or (x == m and x1 - x0 > 8 and fl)
            w.fill((x, y, zz), (x, y + h - 1, zz), post_ if edge else wall)
            w.set(x, y + h - 1, zz, post_.replace('axis=y', 'axis=x')) if 'axis' in post_ else None
            if fl + 1 < floors: w.set(x, y + h - 1, zz + out, f"{wood}_stairs[facing={'north' if side < 0 else 'south'},half=top]")
            if not edge and 0 < (x - x0) % 4 and y + 1 and not (fl == 0 and abs(x - m) <= 1):
                for yy in (y + 1, y + 2): w.set(x, yy, zz, 'glass_pane'); w.set(x, yy, zz - out, 'shroomlight' if (x + fl) % 3 == 0 and not (open_ and fl == 0) else ('orange_terracotta' if (x + yy) % 2 else 'brown_terracotta') if not (open_ and fl == 0) else 'air')
        y += h
    zz = z + out * (floors - 1)
    for i in range((x1 - x0) // 2 + 1):
        for x in range(x0 + i, x1 - i + 1): w.set(x, y + i, zz, wall)
        for x, d in ((x0 + i, 'east'), (x1 - i, 'west')): w.set(x, y + i, zz, FULL[roofm]); w.set(x, y + i, zz + out, f'{roofm}_stairs[facing={d}]')
        if y + i > 31: break
    if not open_:
        for x in (m, m + 1): w.set(x, F, z, f'{wood}_planks'); w.set(x, F + 1, z, f'{wood}_planks'); w.set(x, F + 2, z, 'glass_pane'); w.set(x, F + 2, z - out, 'shroomlight')
        w.set(m, F + 1, z + out, f"{wood}_wall_sign[facing={'south' if side < 0 else 'north'}]", sign_nbt(['', 'closed', 'back soon', '']))


def diagon(w):
    x0, x1, z0, z1 = -30, 30, 217, 227
    w.air((x0, F, z0), (x1, 31, z1))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            q = w.fine[z - Z0, x - X0]; w.set(x, F - 1, z, 'cobblestone' if q > .2 else 'stone_bricks' if q > -.2 else 'andesite' if q > -.5 else 'mossy_cobblestone')
            w.set(x, 32, z, 'light_blue_concrete')
            if x % 5 == 0 and z % 4 == 0: w.set(x, 31, z, 'light[level=15]')
    for z in range(z0, z1 + 1):                                             # painted ends: the street seems to go on
        for x, k in ((x0 - 1, 0), (x1 + 1, 1)):
            for y in range(F, 32):
                far = abs(z - 222) + (y - F) * .35
                w.set(x, y, z, 'light_blue_concrete' if y > 24 + abs(z - 222) * -.6 + 3 else ('brown_terracotta', 'gray_terracotta', 'cyan_terracotta', 'yellow_terracotta', 'white_terracotta')[(z * 3 + y // 5) % 5] if abs(z - 222) > 1 else 'gray_concrete' if y < F + 2 else 'light_gray_concrete')
    for z in range(z0, z1 + 1):                                             # the far end: the white bank, lit, leaning to one side
        for y in range(F, 32):
            lean = (y - F) // 7; u = z - 222 - lean; top_ = 27 - max(0, abs(u) - 1)
            if abs(u) <= 5 and y <= top_: w.set(x0 - 1, y, z, 'quartz_pillar[axis=y]' if abs(u) in (1, 3, 5) and y < 23 else 'shroomlight' if abs(u) in (2, 4) and y in (17, 18, 21) else 'chiseled_quartz_block' if y in (19, 23) else 'dark_oak_planks' if u == 0 and y < F + 3 else 'smooth_quartz')
    A = {'olli': ('dark_oak_planks', 'stripped_dark_oak_log[axis=y]', 'dark_oak', 'dark_oak', 0), 'bank': ('smooth_quartz', 'quartz_pillar[axis=y]', 'pale_oak', 'pale_oak', 0), 'brooms': ('light_blue_terracotta', 'stripped_spruce_log[axis=y]', 'spruce', 'spruce', 0),
         'dark': ('gray_concrete', 'dark_oak_log[axis=y]', 'dark_oak', 'blackstone', 0), 'books': ('red_terracotta', 'stripped_oak_log[axis=y]', 'oak', 'deepslate_tile', 0), 'robes': ('purple_terracotta', 'stripped_dark_oak_log[axis=y]', 'dark_oak', 'cobbled_deepslate', 0),
         'cauldrons': ('green_terracotta', 'spruce_log[axis=y]', 'spruce', 'spruce', 0), 'ice': ('pink_terracotta', 'stripped_cherry_log[axis=y]', 'cherry', 'dark_prismarine', 0), 'stars': ('blue_terracotta', 'stripped_spruce_log[axis=y]', 'spruce', 'dark_oak', 0)}
    # rooms behind the open shops
    def room(a0, a1, b0, b1, floor, wall, h=4): w.fill((a0 - 1, F - 1, b0 - 1), (a1 + 1, F + h, b1), wall); w.fill((a0, F - 1, b0), (a1, F - 1, b1), floor); w.air((a0, F, b0), (a1, F + h - 1, b1))
    room(-29, -18, 208, 215, 'polished_diorite', 'quartz_bricks', 5); room(-5, 5, 206, 215, 'dark_oak_planks', 'dark_oak_planks', 5); room(9, 17, 209, 215, 'spruce_planks', 'spruce_planks'); room(21, 28, 208, 215, 'polished_blackstone', 'dark_oak_planks')
    front(w, -30, -17, 216, -1, A['bank'], open_=True); front(w, -16, -7, 216, -1, A['books']); front(w, -6, 6, 216, -1, A['olli'], open_=True); front(w, 7, 18, 216, -1, A['brooms'], open_=True); front(w, 19, 30, 216, -1, A['dark'], open_=True)
    front(w, -30, -21, 228, 1, A['cauldrons']); front(w, -20, -12, 228, 1, A['stars']); front(w, -11, -5, 228, 1, A['ice']); front(w, 5, 14, 228, 1, A['robes']); front(w, 15, 22, 228, 1, A['books']); front(w, 23, 30, 228, 1, A['cauldrons'])
    signs = {(-12, 217): ('Books of all', 'kinds'), (-26, 227): ('Cauldrons,', 'tin to gold'), (-16, 227): ('Star globes', 'and telescopes'), (-8, 227): ('Ices', ''), (9, 227): ('Robes for', 'all occasions'), (18, 227): ('Second-hand', 'books'), (26, 227): ('Potions', 'and jars')}
    for (x, z), t in signs.items(): w.set(x + 2, F + 3, z, f"dark_oak_wall_sign[facing={'south' if z < 220 else 'north'}]", sign_nbt(['', *t]))
    # Ollivander
    for x in (0, 1): w.air((x, F, 216), (x, F + 2, 216))
    f = w.frame(0, 216, 'south', F); door(f, 0, 0, 0, 'dark_oak', double=True); f.fill(0, 2, 0, 1, 2, 0, 'dark_oak_planks'); f.sign(-1, 2, -1, ['Ollivander', 'Wands', '', ''], 'dark_oak_wall_sign')
    f.fill(-4, 0, 6, 4, 0, 6, 'dark_oak_planks'); f.fill(-4, 1, 6, 4, 1, 6, 'dark_oak_slab'); f.set(4, 0, 6, 'air'); f.set(4, 1, 6, 'air'); f.set(-3, 1, 6, 'candle[candles=3,lit=true]'); f.set(2, 1, 6, 'black_carpet')
    for u in range(-5, 6):
        for y in range(5):
            f.set(u, y, 10, 'dark_oak_planks'); f.put(u, y, 9, 'wand_boxes', (u * 3 + y) % PROPS['wand_boxes']['n']) if abs(u) < 5 else None
    for v in range(1, 10):
        for y in range(5): f.set(-5, y, v, 'bookshelf' if (v + y) % 4 else 'chiseled_bookshelf[facing=@R]'); f.set(5, y, v, 'bookshelf' if (v * 3 + y) % 4 else 'chiseled_bookshelf[facing=@L]')
    for u, v in ((-3, 2), (3, 2), (0, 5), (-2, 8), (2, 8)): lit(f, u, 4, v)
    falls = [(-4, 3), (4, 3), (-4, 8), (3, 8)]
    for u, v in falls: f.fill(u, 0, v, u, 2, v, 'chiseled_bookshelf[facing=@F,slot_0_occupied=true,slot_1_occupied=true]')
    w.mark('story.wand_counter', (0, F, 212)); w.mark('story.wand_counter.shelves', *[f.pos(u, 0, v) for u, v in falls]); w.mark('npc.ollivander.1', (0, F, 208))
    # bank with goblin desk
    for x in range(-29, -17):
        if x % 3 == 0: w.fill((x, F, 217), (x, F + 9, 217), 'quartz_pillar[axis=y]')
    f = w.frame(-24, 216, 'south', F); f.fill(0, 0, 0, 1, 2, 0, 'air'); door(f, 0, 0, 0, 'pale_oak', double=True); f.fill(0, 2, 0, 1, 2, 0, 'gold_block'); w.air((-24, F, 217), (-23, F + 3, 217)); f.fill(-4, 0, 5, 5, 1, 5, 'dark_oak_planks'); f.set(5, 0, 5, 'air'); f.set(5, 1, 5, 'air'); f.fill(-4, 2, 5, 4, 2, 5, 'iron_bars'); f.set(0, 2, 5, 'air'); f.set(1, 2, 5, 'gold_block'); f.set(-3, 2, 5, 'gold_block')
    for u in (-3, 0, 4): lit(f, u, 4, 3); lit(f, u, 4, 7)
    f.fill(-2, 0, 6, 2, 0, 6, 'dark_oak_slab[type=top]'); f.sign(2, 2, -1, ['Gringotts', '', 'be honest', ''], 'pale_oak_wall_sign'); w.mark('diagon.gringotts', f.pos(0, 1, 6)); w.mark('diagon.gringotts.desk', f.pos(0, 0, 3))
    # owls and brooms
    f = w.frame(12, 216, 'south', F); f.fill(0, 0, 0, 1, 2, 0, 'air'); door(f, 0, 0, 0, 'spruce', double=True); f.fill(0, 2, 0, 1, 2, 0, 'spruce_planks'); f.sign(2, 2, -1, ['Owls & Brooms', '', '', ''], 'spruce_wall_sign') if False else f.sign(-1, 2, -1, ['Feather', 'and Twig', '', 'owls, brooms'], 'spruce_wall_sign')
    for u in (-3, -2, 3, 4): f.put(u, 0, 1, 'broom_rack') if u % 2 else f.put(u, 0, 1, 'owl_stand')
    for v in (2, 4): f.put(-3, 0, v, 'owl_stand', 0, '@R'); f.put(-3, 1, v, 'perched_owl', v // 2, '@R'); f.set(5, 0, v, 'spruce_planks'); f.put(5, 1, v, 'birdcage', 0, '@L')
    f.fill(-1, 0, 5, 3, 0, 5, 'spruce_planks'); f.fill(-1, 1, 5, 3, 1, 5, 'spruce_slab'); lit(f, 0, 3, 3); lit(f, 3, 3, 5); w.mark('diagon.brooms', f.pos(1, 0, 6))
    # dark shop with the twin cabinet
    f = w.frame(24, 216, 'south', F); f.fill(0, 0, 0, 1, 2, 0, 'air'); door(f, 0, 0, 0, 'dark_oak', double=True); f.fill(0, 2, 0, 1, 2, 0, 'dark_oak_planks'); f.sign(-1, 2, -1, ['Curiosities', '', 'touch nothing', ''], 'dark_oak_wall_sign')
    f.fill(-1, 0, 7, 2, 3, 8, 'dark_oak_log[axis=y]'); f.fill(0, 0, 7, 1, 2, 7, 'black_concrete'); f.set(0, 3, 7, 'dark_oak_trapdoor[facing=@F,half=bottom,open=true]'); f.set(1, 3, 7, 'dark_oak_trapdoor[facing=@F,half=bottom,open=true]')
    for u, v, s in ((-3, 2, 'skeleton_skull'), (-3, 4, 'decorated_pot'), (4, 2, 'soul_lantern'), (4, 4, 'black_candle[candles=3,lit=true]')): f.set(u, 0, v, 'polished_blackstone'); f.set(u, 1, v, s)
    for u, v in ((-2, 1), (3, 6)): f.set(u, 3, v, 'soul_lantern[hanging=true]')
    f.set(0, 3, 4, 'soul_lantern[hanging=true]'); w.mark('diagon.cabinet', f.pos(0, 0, 6))
    # yard with the wall of bricks
    shell_box(w, (-4, F, 231), (4, F + 9, 239), 'bricks'); w.fill((-4, F + 10, 231), (4, F + 10, 239), 'light_blue_concrete')
    for x in range(-4, 5):
        for z in range(231, 240): w.set(x, F - 1, z, 'cobblestone' if (x * 3 + z) % 4 else 'mossy_cobblestone')
        w.fill((x, F, 228), (x, 31, 230), 'bricks')
    w.set(0, F + 9, 235, 'light[level=15]'); w.set(3, F, 238, 'barrel[facing=up]'); w.set(3, F, 237, 'composter'); w.set(-3, F, 238, 'cauldron'); w.set(-4, F + 2, 236, 'lantern') if False else None
    for x in (-4, 4): w.set(x, F + 2, 233, f"wall_torch[facing={'east' if x < 0 else 'west'}]")
    for x in range(-3, 4):                                                    # stone arch round the part that opens, 5 x 5
        for y in range(F, F + 6):
            if abs(x) == 3 or y == F + 5:
                for z in (228, 229, 230): w.set(x, y, z, 'stone_bricks')
    for z in (228, 229): w.air((-2, F, z), (2, F + 4, z))
    for x in range(-2, 3): w.set(x, F - 1, 228, 'cobblestone'); w.set(x, F - 1, 229, 'cobblestone'); w.set(x, F - 1, 230, 'cobblestone')
    w.set(0, F + 2, 230, 'mud_bricks'); w.set(1, F + 2, 230, 'granite'); w.set(1, F + 3, 230, 'granite')
    for x, y, z, d in ((-4, F, 232, 'east'), (-4, F + 1, 232, 'east'), (-4, F + 2, 232, 'east'), (-4, F + 1, 237, 'east'), (4, F, 236, 'west'), (4, F + 1, 236, 'west'), (4, F + 3, 235, 'west'), (-2, F, 239, 'north'), (-2, F + 1, 239, 'north'), (-1, F + 2, 239, 'north')): put(w, x, y, z, 'wall_ivy', d, (y + z) % 3)
    put(w, 2, F, 239, 'jetty_things', 'north', 2); put(w, 3, F, 236, 'jetty_things', 'west', 2)
    w.mark('story.brick_wall', (0, F, 236)); w.mark('story.brick_wall.opening', (-2, F, 230), (2, F + 4, 230)); w.mark('story.brick_wall.bricks', (0, F + 2, 230), (1, F + 2, 230), (1, F + 3, 230)); w.mark('diagon.exit', (0, F, 234))
    # street things
    for x, z in ((-22, 225), (-10, 219), (9, 225), (22, 219)): w.set(x, F, z, 'polished_blackstone_wall'); w.fill((x, F + 1, z), (x, F + 2, z), 'dark_oak_fence'); w.set(x, F + 3, z, 'lantern')
    for x, z, s in ((-14, 226, 'cauldron'), (-13, 226, 'cauldron'), (17, 226, 'barrel[facing=up]'), (-28, 226, 'cauldron')): w.set(x, F, z, s)
    for x, z, n, k, d in ((-14, 218, 'trunk_pile', 1, 'south'), (8, 218, 'broom_rack', 0, 'south'), (-8, 226, 'park_bench', 0, 'north'), (13, 226, 'owl_stand', 0, 'north'), (18, 218, 'trunk_pile', 0, 'south')): put(w, x, F, z, n, d, k)
    for x in range(-27, 29, 9):                                                # strings of lamps over the street
        for z in range(219, 226):
            y = 25 - (2 if abs(222 - z) < 2 else 1 if abs(222 - z) < 3 else 0); w.set(x, y, z, 'iron_chain[axis=z]'); w.set(x, y - 1, z, 'lantern[hanging=true]') if z % 2 == 0 else None
    w.mark('npc.villager.diagon', (-10, F, 222), (12, F, 223), (-20, F, 221), (20, F, 224), (4, F, 225))


def pillar(w):
    shell_box(w, (74, F, 214), (98, F + 9, 232), 'bricks')
    for x in range(74, 99):
        for z in range(214, 233):
            track = 77 <= x <= 80 or 92 <= x <= 95
            w.set(x, F - 1, z, 'gravel' if track else 'smooth_stone' if x in (76, 81, 91, 96) else 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
            if track: w.set(x, F - 1, z, 'air'); w.set(x, F - 2, z, 'gravel' if z % 2 else 'dark_oak_planks'); w.set(x, F - 3, z, 'stone')
            if track: put(w, x, F - 1, z, 'railway_track', 'north', 0 if x in (77, 80, 92, 95) else 1)
            w.set(x, F + 10, z, 'iron_block' if x % 4 == 0 else 'light_gray_stained_glass'); w.set(x, F + 11, z, 'black_concrete')
        for z in (215, 223, 231): w.set(x, F + 9, z, 'polished_deepslate')
    for z in (217, 222, 227): w.fill((85, F, z - 1), (87, F + 9, z + 1), 'bricks'); w.fill((85, F, z - 1), (87, F, z + 1), 'stone_bricks')
    for x, d, n in ((84, 'west', '9'), (88, 'east', '10')):
        for z in (217, 222, 227): w.set(x, F + 3, z, f'dark_oak_wall_sign[facing={d}]', sign_nbt(['Platform', n, '', '']))
    for x in (83, 89, 75, 97):
        for z in range(216, 232, 5): w.set(x, F + 8, z, 'lantern[hanging=true]'); w.set(x, F + 9, z, 'iron_chain')
    for x, z, s in ((89, 231, 'chest[facing=north]'),): w.set(x, F, z, s, chest_nbt())
    for x, z, n, k, d in ((83, 231, 'trunk_pile', 0, 'north'), (82, 231, 'trunk_pile', 2, 'north'), (90, 215, 'trunk_pile', 1, 'south'), (82, 215, 'park_bench', 0, 'south'), (90, 219, 'luggage_trolley', 0, 'north')): put(w, x, F, z, n, d, k)
    for d, x in (('west', 84), ('east', 88)): put(w, x, F + 5, 222, 'station_clock', d)
    for z in range(216, 232, 3):                                             # the gas light of a hall, and something to read on the brick
        for x in (82, 90, 86): w.set(x, F + 4, z, 'light[level=15]') if w.get(x, F + 4, z) in ('', 'air') else None
    for x, d in ((75, 'east'), (97, 'west')):
        for k, z in enumerate((217, 220, 224, 228)): put(w, x, F + 2, z, 'street_bill' if k % 2 else 'timetable', d, k if k % 2 else 0) if w.get(x, F + 2, z) in ('', 'air') else None
    for z in (216, 221, 226): put(w, 97, F, z + 1, 'park_bench', 'west', 1) if w.get(97, F, z + 1) in ('', 'air') else None
    w.mark('story.pillar', (86, F, 224)); w.mark('story.pillar.start', (86, F, 231)); w.mark('npc.villager.platform', (83, F, 220), (90, F, 226))


def train(w):
    """Carriage 60..100 along x, corridor on the north side, four compartments on the south side."""
    x0, x1 = 60, 100
    w.fill((x0 - 1, F - 2, 203), (x1 + 1, F + 5, 213), 'black_concrete')
    for x in range(x0, x1 + 1):
        for z in range(204, 213):
            for y in range(F - 1, F + 5):
                if z in (204, 212): s = f'hogwarts_saga:train_window[phase={x % 8},upper={"true" if y >= F + 2 else "false"},south={"true" if z == 212 else "false"}]' if F + 1 <= y <= F + 2 else 'black_concrete'
                elif y == F - 1: s = 'dark_oak_planks' if z != 208 else 'spruce_planks'
                elif y == F + 4: s = 'smooth_sandstone' if (x - x0) % 5 else 'stripped_dark_oak_log[axis=z]'
                elif z in (205, 211): s = 'stripped_dark_oak_wood[axis=y]' if (x - x0) % 5 == 0 else 'red_terracotta' if y == F else 'glass_pane' if y < F + 3 else 'dark_oak_planks'
                elif x in (x0, x1): s = 'dark_oak_planks'
                else: s = 'air'
                w.set(x, y, z, s)
        w.set(x, F, 206, 'red_carpet') if x0 < x < x1 else None; w.set(x, F, 207, 'red_carpet') if x0 < x < x1 else None
    mids = []
    for i in range(4):                                                        # compartments 8 long between partitions
        a = 63 + i * 9; b = a + 8; m = a + 4; mids.append(m)
        for x in (a, b + 0):
            for z in (208, 209, 210): w.fill((x, F, z), (x, F + 3, z), 'dark_oak_planks')
        for x in range(a, b + 1): w.fill((x, F, 208), (x, F + 3, 208), 'dark_oak_planks'); w.fill((x, F + 1, 208), (x, F + 2, 208), 'glass_pane') if x not in (a, b, m) else None
        w.air((m, F, 208), (m, F + 2, 208))
        for x, d in ((a + 2, 'west'), (b - 2, 'east')):
            for z in (209, 210): put(w, x - (1 if d == 'west' else -1), F, z, 'train_seat', OPP[d], (0 if z == 209 else 2) if d == 'east' else (2 if z == 209 else 0)); put(w, x - (1 if d == 'west' else -1), F + 2, z, 'luggage_rack', OPP[d], (i + z) % 3)
        w.set(m, F + 3, 209, 'lantern[hanging=true]')
    for i in range(4): put(w, 67 + i * 9, F, 210, 'inn_table', 'north', 0) if 0 else None
    for x in range(64, 100, 6): w.set(x, F + 3, 206, 'lantern[hanging=true]')
    m = mids[1]
    w.set(m, F + 1, 211, 'tinted_glass'); w.set(m, F + 2, 211, 'tinted_glass')
    w.mark('story.train', (mids[1], F, 209)); w.mark('story.train.seats', *[(m, F, 209) for m in mids]); w.mark('story.train.mirror', (mids[1], F + 1, 211)); w.mark('story.train.corridor', (62, F, 206), (98, F, 206))


def white_station(w):
    shell_box(w, (75, F - 1, 323), (105, F + 8, 337), 'white_concrete')
    for x in range(75, 106):
        for z in range(323, 338):
            t = 329 <= z <= 331
            w.set(x, F - 1, z, 'air' if t else 'smooth_quartz' if z in (328, 332) else 'white_concrete' if (x + z) % 3 else 'calcite')
            if t: w.set(x, F - 2, z, 'white_concrete_powder' if x % 2 else 'smooth_quartz')
            if x % 4 == 1 and z % 4 == 1: w.set(x, F + 9, z, 'sea_lantern')
        if x % 6 == 0:
            for z in (324, 336): w.fill((x, F, z), (x, F + 8, z), 'quartz_pillar[axis=y]')
    for z in (326, 334):
        for x in (89, 90, 91): w.set(x, F, z, f"quartz_stairs[facing={'north' if z < 330 else 'south'}]")
    for x in range(75, 106):                                                 # a glass vault on white ribs; the ends are lost in bright mist
        for k, z in enumerate(range(323, 330)):
            y = F + 5 + (0, 1, 2, 2, 3, 3, 3)[k]
            for zz in (z, 660 - z):
                if w.get(x, y, zz) in ('', 'air'): w.set(x, y, zz, 'smooth_quartz' if x % 6 == 0 else 'white_stained_glass' if k < 6 else 'glass')
        if x % 3 == 0:
            for y_, z_ in ((F + 7, 330), (F + 3, 330), (F + 3, 326), (F + 3, 334)): w.set(x, y_, z_, 'light[level=15]') if w.get(x, y_, z_) in ('', 'air') else None
    for x in (75, 76, 105, 104):
        for z in range(323, 338):
            for y in range(F, F + 8):
                if w.get(x, y, z) in ('', 'air') and not (x == 104 and abs(z - 327) < 2 and y < F + 3): w.set(x, y, z, 'white_stained_glass') if x in (75, 105) else None
    for x in (82, 98): w.set(x, F - 1, 330, 'smooth_quartz_stairs[facing=west]') if False else None
    for x in (76, 104):
        for z in (329, 331): w.set(x, F - 1, z, f"quartz_stairs[facing={'north' if z == 329 else 'south'}]")
    w.mark('story.kings_cross', (90, F, 327)); w.mark('story.kings_cross.bench', (90, F, 326)); w.mark('story.kings_cross.far', (90, F, 333)); w.mark('story.kings_cross.exit', (104, F, 327))


def memory(w):
    shell_box(w, (130, F, 320), (150, F + 9, 340), 'black_concrete')
    for x in range(130, 151):
        for z in range(320, 341):
            d = math.hypot(x - 140, z - 330); w.set(x, F - 1, z, 'gray_concrete' if d < 7 else 'cyan_terracotta' if d < 9 else 'black_concrete')
    for x, z in ((133, 323), (147, 323), (133, 337), (147, 337), (140, 330)): w.set(x, F + 4, z, 'light[level=15]')
    w.mark('story.memory', (140, F, 330)); w.mark('story.memory.corners', (130, F, 320), (150, F + 9, 340))


def build(w): diagon(w); train(w); pillar(w); white_station(w); memory(w)
