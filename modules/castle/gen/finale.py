# The two great rooms that looked bare: the grand staircase (warm walls, banisters, carpets, lamps) and the hospital wing. Also soft light high up in the Chamber. Runs after calm(), when every wall has its final stone.
def walls_of(x0, z0, x1, z1, y0, y1):
    for wx, wz, rx, rz, f, i in inner_wall(x0, z0, x1, z1):
        for y in range(y0, y1 + 1):
            if get(wx, y, wz) in ('stone_bricks', 'calcite', 'polished_andesite') and empty(rx, y, rz) | ('portrait' in get(rx, y, rz)): yield wx, y, wz, rx, rz, f, i
def carpet(x0, z0, x1, z1, y, c, edge):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if empty(x, y, z) and solid(x, y - 1, z): put(x, y, z, (edge if x in (x0, x1) and x1 - x0 < z1 - z0 or z in (z0, z1) and z1 - z0 <= x1 - x0 else c) + '_carpet')
def grand_stair():
    for x, y, z, rx, rz, f, i in list(walls_of(-14, -14, 14, 1, 83, 134)):
        if z == 2 and 90 <= y <= 100: continue                                   # the same stones are the white wall of the hospital wing
        corner = i in (0, 1) or i == (28 if f in ('north', 'south') else 15) or i == (27 if f in ('north', 'south') else 14)
        put(x, y, z, 'chiseled_tuff_bricks' if y in (109, 119, 129) else 'polished_tuff' if corner or y in (89, 99, 108, 110, 118, 120, 128, 130) else 'mud_bricks')
    for x in range(-14, 15):
        for y in range(91, 105):
            for z in range(-14, 2):
                if get(x, y, z).startswith('dark_oak_fence'): along_z = get(x, y, z - 1).startswith(('dark_oak_fence', 'hogwarts_saga:balustrade')) or get(x, y, z + 1).startswith('dark_oak_fence'); prop(x, y, z, 'balustrade', 'east' if along_z and abs(x) == 9 else 'north', 0)
    for y in (91, 101):
        for s in (-1, 1): carpet(s * 12 - 1, -13, s * 12 + 1, 1, y, 'red', 'red')
        carpet(-10, 0, 10, 1, y, 'red', 'red')
    for y, step in ((94, 6), (104, 6), (112, 7), (122, 7), (131, 7)):
        for wx, wz, rx, rz, f, i in inner_wall(-14, -14, 14, 1):
            if i % step == step // 2 and solid(wx, y, wz) and empty(rx, y, rz): prop(rx, y, rz, 'wall_sconce', f, 0)
    for y in (88, 98, 107, 115, 123, 131):
        for x in (-7, 0, 7): glow(x, y, -6, 12)
def hospital():
    for x, y, z, rx, rz, f, i in list(walls_of(-14, 3, 14, 16, 93, 99)): put(x, y, z, 'chiseled_quartz_block' if y == 98 else 'smooth_quartz' if i % 4 == 0 or y == 99 else 'stripped_birch_log[axis=y]' if y == 93 else 'calcite')
    for z, f in ((3, 'south'), (16, 'north')):
        for x in range(-13, 14):
            if not solid(x, 95, z - 1 if f == 'south' else z + 1): continue
            if z == 16 and abs(x) > 8: continue                                 # the windows with their own drapes
            if abs(x) in (5, 9, 13) and empty(x, 94, z): prop(x, 94, z, 'plant_shelf' if x % 8 == 5 else 'jar_shelf', f, x)
            elif abs(x) in (3, 7, 11) and empty(x, 94, z): prop(x, 94, z, 'wall_sconce', f, 0)
    for x in (-4, 4):
        if all(floor_at(x + d, 91, 10) for d in (0, 1)): prop(x, 91, 10, 'spindly_table'); prop(x, 92, 10, 'flower_vase', 'north', 2 if x > 0 else 5); prop(x + 1, 91, 10, 'spindly_table'); prop(x + 1, 92, 10, 'potion_rack', 'north', 1)
    for x in (-12, -6, 0, 6, 12): glow(x, 96, 7, 13); glow(x, 96, 12, 13)
def chamber():
    for i in range(0, 16, 2): a = i / 16 * 2 * pi; x, z = round(17 * cos(a)), round(-20 + 17 * sin(a)); glow(x, 41, z, 12); glow(x, 36, z, 10)
    for x in (-7, 0, 7): glow(x, 38, -33, 13); glow(x, 47, -30, 12)
grand_stair(); hospital(); chamber()
