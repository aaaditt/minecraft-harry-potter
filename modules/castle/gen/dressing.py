# Panelling, tapestries and paintings on the inner walls. Runs after routes.py, before the stone gets its final look; only solid wall is replaced.
def inner_wall(x0, z0, x1, z1):
    """(wall x, wall z, room x, room z, face into the room, index along the wall) all round a room."""
    for x in range(x0, x1 + 1): yield x, z0 - 1, x, z0, 'south', x - x0; yield x, z1 + 1, x, z1, 'north', x - x0
    for z in range(z0, z1 + 1): yield x0 - 1, z, x0, z, 'east', z - z0; yield x1 + 1, z, x1, z, 'west', z - z0
def is_wall(x, y, z): return A[x - X0, y - Y0, z - Z0] in (S(WALL), S(TRIM), S(BASE), S(RIB))
def panel(room, y, low, cap, cloth=None, every=8, paintings=0, high=2):
    n = 0
    for wx, wz, rx, rz, f, i in inner_wall(*room):
        dx, dz = DIRS[f]
        if not is_wall(wx, y, wz): continue
        for j in range(high):
            if is_wall(wx, y + j, wz) and not empty(wx - dx, y + j, wz - dz): put(wx, y + j, wz, low if j < high - 1 else cap)
        if any(not is_wall(wx, y + j, wz) for j in (3, 4)) or any(not empty(rx, y + j, rz) for j in (2, 3, 4)): continue
        if cloth and i % every == every // 2: n += bool(tapestry(rx, y + 3, rz, f, CLOTH[cloth[n % len(cloth)][0]]))
        elif paintings and i % every == 1: portrait(rx, y + 2, rz, f, paintings * 5 + n * 3); n += 1
CLOTH = {'red': 0, 'blue': 1, 'green': 2, 'yellow': 3, 'gray': 4, 'brown': 5, 'white': 1}                              # which woven picture stands for which colour
HOUSE4 = [GRYFF, SLYTH, HUFF, RAVEN]
OLD = ('red', (('gradient', 'black'), ('cross', 'yellow'), ('border', 'yellow'))); GRN = ('green', (('gradient', 'black'), ('rhombus', 'light_gray'), ('border', 'light_gray')))
BLU = ('blue', (('gradient', 'black'), ('triangles_top', 'orange'), ('border', 'orange'))); GLD = ('yellow', (('gradient', 'brown'), ('stripe_downright', 'black'), ('border', 'black'))); ALL4 = (OLD, GRN, GLD, BLU)
SAFFRON = ('yellow', (('gradient', 'orange'), ('rhombus', 'white'), ('border', 'orange'))); RUST = ('brown', (('gradient', 'black'), ('cross', 'red'), ('border', 'black'))); TEAL = ('gray', (('rhombus', 'cyan'), ('border', 'cyan')))
panel((-20, 3, 20, 30), 81, 'stone_bricks', 'polished_andesite', ALL4, 7)
panel((-14, -14, 14, 1), 81, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', ALL4, 8); panel((-14, -14, 14, 1), 91, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', None, 3, 2); panel((-14, -14, 14, 1), 101, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', None, 3, 1)
panel((28, -20, 52, 6), 81, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', high=4)
panel((-20, -35, -11, -17), 81, 'spruce_planks', 'stripped_spruce_log[axis=y]', None, 5, 2); panel((11, -35, 20, -17), 81, 'spruce_planks', 'stripped_spruce_log[axis=y]', ALL4, 6)
for x0, x1 in ((-20, -16), (16, 20)): panel((x0, -35, x1, 30), 91, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', None, 5, 3)
panel((-14, 3, 14, 16), 91, 'birch_planks', 'calcite', (('white', (('cross', 'light_blue'), ('border', 'light_blue'))),), 9)
panel((-15, -35, 15, -16), 91, 'spruce_planks', 'stripped_spruce_log[axis=y]', ALL4, 7)
panel((-20, 3, 20, 16), 101, 'spruce_planks', 'stripped_spruce_log[axis=y]', ALL4, 7); panel((-20, -35, 20, -16), 101, 'stone_bricks', 'polished_andesite', ALL4, 8)
panel((-55, 11, -35, 29), 81, 'spruce_planks', 'yellow_terracotta', (SAFFRON,), 6); panel((-55, 11, -35, 29), 91, 'dark_oak_planks', 'cinnabar_bricks', (RUST,), 6)
panel((-55, 4, -35, 9), 81, 'spruce_planks', 'yellow_terracotta', None, 5, 1); panel((-55, 31, -35, 36), 91, 'dark_oak_planks', 'cinnabar_bricks', None, 6, 4)
panel((24, 11, 45, 28), 81, 'stone_bricks', 'polished_andesite', ALL4, 5); panel((47, 11, 64, 28), 81, 'polished_andesite', 'cyan_terracotta', (TEAL,), 6)
panel((33, 32, 57, 54), 91, 'spruce_planks', 'stripped_spruce_log[axis=y]'); panel((24, 11, 42, 23), 91, 'spruce_planks', 'stripped_spruce_log[axis=y]', None, 5, 2); panel((44, 11, 64, 23), 91, 'spruce_planks', 'stripped_spruce_log[axis=y]', None, 5, 5); panel((21, 25, 64, 28), 91, 'spruce_planks', 'brown_terracotta', None, 7, 1)
panel((-30, -80, -10, -60), 101, 'dark_oak_planks', 'polished_deepslate', ALL4, 6, high=3)
panel((-57, -57, 57, -51), 101, 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', None, 7, 2); panel((-57, -57, 57, -51), 81, 'stone_bricks', 'polished_andesite', None, 9, 5)
panel((-32, 15, -21, 25), 81, 'spruce_planks', 'yellow_terracotta', (SAFFRON,), 6); panel((-32, 15, -21, 25), 91, 'dark_oak_planks', 'cinnabar_bricks', (RUST,), 6)
# the grand staircase: portraits from the banisters to the rafters, on every wall of the great tower
def flat_wall(x0, z0, x1, z1, y0, y1, dx=3, dy=3, seed=0):
    for wx, wz, rx, rz, f, i in inner_wall(x0, z0, x1, z1):
        for y in range(y0, y1, dy):
            if (i + (y // dy) % 2) % dx == 1 and is_wall(wx, y, wz) and empty(rx, y, rz) and noise(seed, i, y, len(f)) < .86: portrait(rx, y, rz, f, i * 5 + y * 3 + len(f))
flat_wall(-14, -14, 14, 1, 95, 133, 2, 3, 401); flat_wall(-20, 3, 20, 30, 84, 88, 3, 2, 402); flat_wall(-15, -35, 15, -16, 95, 98, 4, 3, 403); flat_wall(-57, -57, 57, -51, 104, 107, 4, 3, 404)
for x, z in ((-13, -13), (13, -13), (-13, 0), (13, 0)):
    for y in (110, 118, 126): hang(x, y, z, 135) if empty(x, y, z) else None
# suits of armour stand along the walls
for x, y, z, f, m_ in ((-19, 81, 10, 'east', 'iron'), (19, 81, 10, 'west', 'iron'), (-6, 81, 29, 'north', 'iron'), (6, 81, 29, 'north', 'iron'), (-13, 81, -13, 'south', 'chainmail'), (13, 81, -13, 'south', 'chainmail'), (25, 81, 27, 'north', 'iron'), (25, 81, 12, 'south', 'iron'), (-20, 91, -18, 'east', 'iron'), (-20, 91, 12, 'east', 'iron'), (20, 91, -12, 'west', 'iron'), (20, 91, 4, 'west', 'iron'),
                       (-28, 101, -57, 'south', 'chainmail'), (-40, 101, -57, 'south', 'iron'), (12, 101, -57, 'south', 'iron'), (24, 101, -57, 'south', 'chainmail'), (36, 101, -57, 'south', 'iron'), (-52, 101, -51, 'north', 'iron'), (40, 101, -51, 'north', 'iron'), (22, 81, -57, 'south', 'iron'), (-20, 81, -57, 'south', 'chainmail'), (-54, 91, 28, 'east', 'iron'), (30, 71, 11, 'north', 'chainmail'), (-10, 71, 11, 'north', 'iron')):
    if empty(x, y, z) and empty(x, y + 1, z) and not empty(x, y - 1, z): armour(x, y, z, f, m_)
# the headmaster's study: small tables with silver things, chairs for guests, a round carpet
exec(open(HERE / 'wings.py', encoding='utf-8').read())
