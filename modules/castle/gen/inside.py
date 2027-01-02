# Interiors, room by room. Runs inside castle.py after all masses and rooms exist. Texts are our own.
def opening(x0, z0, x1, z1, y, h=4, fl=FLOOR): carve(x0, y, z0, x1, y + h - 1, z1); box(x0, y - 1, z0, x1, y - 1, z1, fl)
def arch(x0, z0, x1, z1, y, h, fl=FLOOR):
    """Opening with a stepped arch: corners of the top row stay closed."""
    opening(x0, z0, x1, z1, y, h, fl); long_x = (x1 - x0) >= (z1 - z0)
    for t in ((x0, x1) if long_x else (z0, z1)):
        for o in (range(z0, z1 + 1) if long_x else range(x0, x1 + 1)):
            X, Z = (t, o) if long_x else (o, t); lo = t == (x0 if long_x else z0); put(X, y + h - 1, Z, stairs('stone_brick', ('west' if lo else 'east') if long_x else ('north' if lo else 'south'), 'top'))
def dbl(x, y, z, face, kind='dark_oak'):
    """Double door across x (face north/south) or z (east/west); (x, z) is the left leaf seen from outside."""
    dx, dz = DIRS[RIGHT[face]]; door(x, y, z, face, kind, 'left'); door(x + dx, y, z + dz, face, kind, 'right')
def lamps(pts, top, y, kind='lantern'):
    for x, z in pts: hang(x, y, z, top, kind)
def pillar(x, z, y0, y1, b='smooth_stone', cap=True):
    box(x, y0, z, x, y1, z, b if b != 'smooth_stone' else 'stone_bricks'); put(x, y0, z, 'chiseled_stone_bricks')
    if cap:
        for f, (dx, dz) in DIRS.items(): (put(x + dx, y1, z + dz, stairs('stone_brick', OPP[f], 'top')) if empty(x + dx, y1, z + dz) else None)
def beams(x0, x1, z0, z1, y, step=5, b='dark_oak'):
    for z in range(z0 + step // 2, z1 + 1, step):
        for x in range(x0, x1 + 1): put(x, y, z, axis('stripped_' + b + '_log', 'x'))
        for x, f in ((x0, 'west'), (x1, 'east')): put(x, y - 1, z, stairs(b, f, 'top'))
def border(x0, z0, x1, z1, y, c, both=True):
    """The way-finding stripe along both walls of a corridor."""
    if x1 - x0 > z1 - z0: [put(x, y - 1, z, c) for x in range(x0, x1 + 1) for z in (z0, z1)]
    else: [put(x, y - 1, z, c) for z in range(z0, z1 + 1) for x in (x0, x1)]
exec(open(HERE / 'furnish.py', encoding='utf-8').read())
GRYFF, HUFF, RAVEN, SLYTH = 'gryffindor', 'hufflepuff', 'ravenclaw', 'slytherin'
HC = {GRYFF: ('red', 'yellow'), HUFF: ('yellow', 'black'), RAVEN: ('blue', 'brown'), SLYTH: ('green', 'light_gray')}
def crest(x, y, z, face, h): put(x, y, z, f'hogwarts_saga:house_banner_{h}[facing={face}]')
def armour(x, y, z, face, metal='iron', weapon='iron_sword'):
    """A suit of armour on a plinth. Cannot be hurt or moved."""
    yaw = {'south': 0.0, 'west': 90.0, 'north': 180.0, 'east': -90.0}[face]; it = lambda n: {'id': 'minecraft:' + n, 'count': 1}
    entity(x + .5, y, z + .5, {'id': 'minecraft:armor_stand', 'Invulnerable': N.Byte(1), 'NoGravity': N.Byte(1), 'ShowArms': N.Byte(1), 'NoBasePlate': N.Byte(1), 'DisabledSlots': 4144959, 'Rotation': [N.Float(yaw), N.Float(0.0)],
        'Pose': {'RightArm': [N.Float(-62.0), N.Float(-18.0), N.Float(0.0)], 'LeftArm': [N.Float(-50.0), N.Float(22.0), N.Float(0.0)]}, 'equipment': {'head': it(metal + '_helmet'), 'chest': it(metal + '_chestplate'), 'legs': it(metal + '_leggings'), 'feet': it(metal + '_boots'), 'mainhand': it(weapon)}})

# ---------- doors and passages
arch(-3, 31, 3, 33, 81, 7, 'calcite'); arch(-4, 2, 4, 2, 81, 7); arch(-12, 2, -8, 2, 81, 6); arch(8, 2, 12, 2, 81, 6)
opening(-5, -20, -5, -20, 81, 2); door(-5, 81, -20, 'east'); opening(5, -20, 5, -20, 81, 2); door(5, 81, -20, 'west')
opening(-10, -27, -10, -26, 81, 3); opening(10, -27, 10, -26, 81, 3)
arch(-34, 18, -33, 22, 81, 5); arch(-34, 18, -33, 22, 91, 5); arch(21, 18, 23, 22, 81, 5); arch(46, 18, 46, 21, 81, 4)
for x in range(-21, -20): box(x, 81, 15, x, 88, 16, WALL); box(x, 81, 24, x, 88, 25, WALL)
arch(37, 7, 43, 10, 81, 7, 'calcite'); arch(53, 1, 55, 4, 81, 5)
opening(-46, 10, -44, 10, 81, 4); opening(-46, 30, -44, 30, 81, 4); opening(-46, 10, -44, 10, 91, 4); opening(-46, 30, -44, 30, 91, 4)
opening(58, -55, 64, -52, 81, 4); opening(-64, -55, -58, -52, 81, 4); opening(-22, -60, -19, -58, 81, 4)
opening(15, -53, 16, -53, 81, 3); opening(-1, -62, 1, -58, 81, 4); opening(-1, -62, 1, -58, 101, 4)
for s in (-1, 1): arch(s * 15, -4, s * 15, -1, 91, 4); arch(s * 15, -4, s * 15, -1, 101, 4); opening(s * 15, 9, s * 15, 11, 91, 3); opening(s * 15, -27, s * 15, -25, 91, 4)
opening(-1, 2, 1, 2, 91, 4); opening(-7, 24, -6, 26, 91, 3)
opening(36, 29, 38, 31, 91, 4); opening(52, 29, 54, 31, 91, 4); opening(32, 24, 33, 24, 91, 3); opening(53, 24, 54, 24, 91, 3)
opening(58, -55, 63, -52, 101, 5); opening(-63, -55, -58, -52, 101, 5); door_r(70, -60, 3 * pi / 4, 6, 11, 4, 101, 4); door_r(-70, -60, pi / 4, 6, 11, 4, 101, 4)
# secret ways: behind the tapestry on the third floor to the lost things; the narrow way behind the statue to the postern
for i in range(5): carve(-35, 96 + i, -58 - i, -34, 100 + i, -58 - i); [put(x, 96 + i, -58 - i, stairs('spruce', 'north')) for x in (-35, -34)]; box(-35, 95 + i, -58 - i, -34, 95 + i, -58 - i, WOOD)
carve(-35, 101, -90, -34, 104, -63); box(-35, 100, -90, -34, 100, -63, WOOD); opening(-33, -87, -33, -86, 101, 3); opening(-20, -81, -18, -81, 101, 4)
opening(44, 29, 45, 30, 81, 3); carve(44, 81, 30, 68, 82, 30); box(44, 80, 30, 68, 80, 30, FLOOR)

# ---------- grand stair: two tiers of one broad and two narrow flights, galleries all round
for y in (91, 101):
    for s in (-1, 1): box(s * 9, y - 1, -14, s * 14, y - 1, 1, 'polished_tuff')
    box(-14, y - 1, -1, 14, y - 1, 1, 'polished_tuff')
    for s in (-1, 1):
        for z in range(-8, -1): put(s * 9, y, z, 'dark_oak_fence')
    for x in list(range(-8, -2)) + list(range(3, 9)): put(x, y, -1, 'dark_oak_fence')
for y in (81, 91):
    flight(0, y, -3, 'north', 5, 5); box(-3, y + 4, -14, 3, y + 4, -8, 'stone_bricks')
    for x in (-2, 2):
        for z in range(-7, -2): h = y + (-3 - z) ; (put(x, h + 1, z, 'polished_tuff_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]'))
    for s, f in ((1, 'east'), (-1, 'west')): flight(s * 4, y + 5, -11, f, 5, 5)
    for x in range(-2, 3): put(x, y + 5, -8, 'air')
    for x in (-3, 3): put(x, y + 5, -8, 'dark_oak_fence')
    rug(-1, -13, 1, -8, y + 5, 'red', None)
for x in range(-8, 9): put(x, 101, -8, 'dark_oak_fence') if empty(x, 101, -8) and not empty(x, 100, -8) else None
chandelier(0, 112, -6, 135, 3); chandelier(0, 124, -6, 135, 2)
for s in (-1, 1): hang(s * 12, 87, -11, 90); hang(s * 12, 87, -2, 90); hang(s * 12, 97, -11, 100); hang(s * 12, 97, -2, 100); hang(s * 12, 106, -8, 109); hang(s * 5, 86, 0, 90); hang(s * 5, 96, 0, 100); pillar(s * 9, 1, 81, 89); pillar(s * 9, -14, 81, 89)
# red runners with brass rods on every flight, and two flights that stop high up in the tower
def runner_on(x, y, z, face, n):
    dx, dz = DIRS[face]; ax, az = (1, 0) if dz else (0, 1); k = 1 if face in ('north', 'east') else -1
    for i in range(n):
        for a in (-1, 0, 1): prop(x + dx * i + ax * a, y + i + 1, z + dz * i + az * a, 'stair_runner', face, {-k: 1, k: 2}.get(a, 0))
for y in (81, 91):
    runner_on(0, y, -3, 'north', 5)
    for s, f in ((1, 'east'), (-1, 'west')): runner_on(s * 4, y + 5, -11, f, 5)
def high_flight(x, y, z, face, n, door_face):
    dx, dz = DIRS[face]; flight(x, y, z, face, n, 3); runner_on(x, y, z, face, n); ends = ((x - 2 * dx, y - 1, z - 2 * dz), (x + dx * (n + 1), y + n - 1, z + dz * (n + 1)))
    for X, Y, Z in ends:
        box(X - 1, Y, Z - 1, X + 1, Y, Z + 1, 'polished_tuff'); ox, oz = DIRS[door_face]
        for a in (-1, 0, 1):
            b = (X + a * oz + ox, Y - 1, Z + a * ox + oz); put(*b, stairs('stone_brick', door_face, 'top')) if empty(*b) else None
        for b in ((X - ox + a * oz, Y + 1, Z - oz + a * ox) for a in (-1, 0, 1)): prop(*b, 'balustrade', door_face) if empty(*b) else None
        door(X + ox * 2, Y + 1, Z + oz * 2, OPP[door_face])
high_flight(-4, 110, -13, 'east', 8, 'north'); high_flight(13, 118, -2, 'north', 7, 'east')
for s in (-1, 1):
    for y, h in ((87, GRYFF if s < 0 else RAVEN), (97, SLYTH if s < 0 else HUFF)): crest(s * 5, y + 8, -14, 'south', h) if empty(s * 5, y + 8, -14) else None
sign(-3, 83, 1, 'north', 'Second, fourth,', 'fifth and sixth', 'floor:', 'please wait'); sign(3, 83, 1, 'north', 'Up: hospital wing', 'Down: kitchens', 'Lost? Ask', 'a portrait')

exec(open(HERE / 'hall.py', encoding='utf-8').read())

exec(open(HERE / 'classes.py', encoding='utf-8').read())
exec(open(HERE / 'classes2.py', encoding='utf-8').read())
exec(open(HERE / 'inside2.py', encoding='utf-8').read())
