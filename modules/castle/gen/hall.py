# Entrance hall and Great Hall.
# ---------- entrance hall: stone vaults, the school's arms in the floor, four house hourglasses five high, a broad way to the stairs
for x in range(-5, 6):                                              # arms of the four houses, set in stone
    for z in range(9, 20):
        q = (x ** 2 + (z - 14) ** 2) ** .5
        if q <= 5.3: put(x, 80, z, 'polished_deepslate' if q > 4.3 else 'chiseled_tuff_bricks' if q < 1 else 'polished_blackstone' if x == 0 or z == 14 else {(False, False): 'red_terracotta', (True, False): 'green_terracotta', (False, True): 'yellow_terracotta', (True, True): 'blue_terracotta'}[x > 0, z > 14])
for s in (-1, 1):
    for z in (8, 14, 20, 26): pillar(s * 13, z, 81, 89)
ribs(-20, 3, 20, 30, 89, (-13, 13), (8, 14, 20, 26))
for x, h in ((-12, GRYFF), (-7, HUFF), (7, RAVEN), (12, SLYTH)):      # the game fills them with the house points
    carve(x - 1, 81, 3, x + 1, 86, 5); box(x - 1, 81, 3, x + 1, 81, 4, 'polished_andesite'); box(x - 1, 82, 3, x + 1, 86, 3, WALL)
    for dx in (-1, 1): box(x + dx, 82, 4, x + dx, 86, 4, 'barrier')
    box(x, 84, 4, x, 86, 4, 'barrier'); prop(x, 83, 4, 'house_hourglass', 'south', HN_[h] * 7 + 3); prop(x, 86, 4, 'house_hourglass_top', 'south', HN_[h] * 7 + 3); mark('castle.hourglass.' + h, (x, 83, 4))
for s in (-1, 1):
    for z in (11, 23): chandelier(s * 7, 85, z, 90, 2, 2)
    hang(s * 17, 86, 6, 89); hang(s * 17, 86, 14, 89)
    for z in range(17, 29): prop(s * 14, 81, z, 'balustrade', 'east', 0) if empty(s * 14, 81, z) else None
    for z in (9, 21): sconce(s * 20, 84, z, 'west' if s > 0 else 'east', 0)
    statue3(s * 6, 81, 29, 'north', 0 if s < 0 else 2)
for z in range(24, 31): [put(x, 81, z, ('yellow' if abs(x) == 2 else 'red') + '_carpet') for x in range(-2, 3) if empty(x, 81, z)]
for x, z in ((-17, 30), (17, 30)): prop(x, 81, z, 'bench', 'south', 1); prop(x + 1, 81, z, 'bench', 'south', 1)

# ---------- Great Hall: four long house tables, the staff table on its dais, floating candles, and slates that show the real sky from inside
for x in range(28, 53):
    top = int(np.floor(101 + 15 * max(0, 1 - abs(x - 40) / 15.01)))
    for z in range(-30, 7):
        box(x, 100, z, x, top - 1, z, 'air'); put(x, top, z, 'dark_oak_log[axis=z]' if x == 40 else 'hogwarts_saga:enchanted_ceiling[facing=%s]' % ('east' if x > 40 else 'west'))
        for y in range(top + 1, 119): put(x, y, z, 'air') if x != 40 and not empty(x, y, z) else None
    for z in (-31, 7): box(x, 98, z, x, top - 1, z, WALL)
BAYS = list(range(-27, 6, 6))
for x0, x1 in ((26, 27), (53, 54)): box(x0, 84, -30, x1, 100, 6, WALL)
for z in range(-24, 1, 6):                                        # tall pointed windows, three wide, clear old glass
    for x, f in ((27, 'west'), (53, 'east')): pointed(x, 88 if z == 0 else 86, z, f, 3, 10 if z == 0 else 12); glow(x + (-3 if x < 40 else 3), 92, z, 9)
for z in BAYS:                                                   # hammer-beam trusses
    for x in range(28, 53):
        d_ = abs(x - 40); top = int(np.floor(101 + 15 * (1 - d_ / 15.01)))
        if x != 40: put(x, top - 1, z, stairs('dark_oak', 'west' if x > 40 else 'east', 'top')) if empty(x, top - 1, z) else None
        if d_ >= 7: put(x, 100, z, axis('stripped_dark_oak_log', 'x'))
        if d_ <= 7: put(x, 107, z, axis('stripped_dark_oak_log', 'x')) if empty(x, 107, z) else None
    for x in (33, 47): box(x, 101, z, x, 106, z, axis('stripped_dark_oak_log')); prop(x, 99, z, 'hanging_lamp', 'north', 3)
    for y in (108, 109, 110): put(40, y, z, axis('stripped_dark_oak_log'))
    for x, f in ((28, 'west'), (52, 'east')):
        box(x, 81, z, x, 85, z, 'polished_andesite'); put(x, 86, z, stairs('polished_andesite', f)); put(x, 96, z, stairs('polished_andesite', f, 'top'))
        for j in range(3): put(x + (1 + j) * (1 if x < 40 else -1), 97 + j, z, stairs('dark_oak', f, 'top'))
        box(x, 97, z, x, 99, z, axis('stripped_dark_oak_log'))
slabfloor(28, -30, 52, 6, 80, 'polished_andesite', 'stone_bricks', 1); [put(x, 80, z, 'polished_deepslate') for z in range(-16, 7) for x in (38, 42)]
for x in (28, 52):                                                # house banners three wide between the windows
    for z, h in zip(BAYS[1:5], (SLYTH, RAVEN, SLYTH, RAVEN) if x < 40 else (HUFF, GRYFF, HUFF, GRYFF)): banner3(x, 94, z, 'east' if x < 40 else 'west', h)
    for z in (-24, -18, -12, -6): sconce(x, 84, z, 'east' if x < 40 else 'west', 0)
TABLES = ((30, SLYTH), (35, RAVEN), (44, HUFF), (49, GRYFF))
def feast(tx):
    def f(i, k):
        if i % 6 == 3 and k == (i // 6) % 2: return ('candelabra', 0)
        if i % 2 == 0: return ('place_setting', 1 + rnd(i, k, tx) % 2)
        return ('platter', 1 + (i * 3 + k * 4 + tx) % 7) if (i // 2 + k) % 2 else ('jug', 0) if i % 3 == 1 else None
    return f
for tx, h in TABLES: table2(tx, -15, 19, 81, 'z', HN_[h], feast(tx), 'bench')
# the dais: three steps over the whole width, a deep red carpet with a gold edge
box(28, 81, -30, 52, 82, -20, 'stone_bricks'); box(28, 83, -30, 52, 83, -20, 'dark_oak_planks')
for i in range(3):
    for x in range(28, 53):
        b = 'red_nether_brick' if abs(x - 40) < 4 else 'polished_andesite'; put(x, 81 + i, -17 - i, stairs(b, 'north')); [put(x, j, -17 - i, 'stone_bricks') for j in range(81, 81 + i)]
for x in range(28, 53):
    for z in range(-30, -19): put(x, 84, z, ('yellow' if z in (-20, -30) or x in (28, 52) or abs(x - 40) == 4 and z > -24 else 'red') + '_carpet')
# end wall: calm stone with carved arches and one tall window of nine
box(28, 84, -31, 52, 103, -31, 'stone_bricks'); box(33, 84, -32, 47, 105, -32, 'stone_bricks')
pointed(40, 89, -31, 'north', 9, 15)
for x in range(36, 45, 2): glow(x, 95, -33, 12)
for x in range(28, 53): put(x, 87, -30, stairs('polished_andesite', 'north', 'top')) if empty(x, 87, -30) else None
for x in (28, 34, 46, 52): box(x, 84, -30, x, 86, -30, 'polished_andesite')
for x in range(28, 53):
    if x not in (28, 34, 46, 52) and not 35 <= x <= 45 and (x - 28) % 6 in (1, 5): put(x, 86, -30, stairs('polished_andesite', 'west' if (x - 28) % 6 == 1 else 'east', 'top'))
for x, h in ((30, SLYTH), (33, RAVEN), (47, HUFF), (50, GRYFF)): banner3(x, 96, -30, 'south', h)
def high(i, k): return None if k else ('place_setting', 1 + i % 2) if i % 2 == 0 else ('candelabra', 1) if i % 8 == 3 else ('platter', 1 + i % 7) if i % 4 == 1 else ('jug', 0)
for x in range(30, 51): put(x, 84, -26, 'air'); put(x, 84, -25, 'air')
table2(30, -26, 21, 84, 'x', 4, high, None)
for i, x in enumerate(range(30, 51, 2)): prop(x, 84, -27, 'headmaster_throne' if x == 40 else 'teacher_chair', 'south', None if x == 40 else i * 2 + (i > 5))
block3(40, 84, -23, 'owl_lectern', 'south', 0, 0, 0)
for x in (31, 49): prop(x, 84, -21, 'brazier')
hearth(28, 81, 0, 'east', 'stone_brick', 'stone_bricks', 1, 3); hearth(52, 81, 0, 'west', 'stone_brick', 'stone_bricks', 1, 3)
n_ = 0
for i in range(420):                                             # floating candles, thick over the tables
    x, z, y = 29 + int(float(noise(31, i)) * 23), -28 + int(float(noise(32, i)) * 34), 88 + int(float(noise(33, i)) ** 1.3 * 10)
    if n_ < 150 and (abs(x - 40) > 3 or i % 3 == 0) and all(empty(x + a, y + b, z + c) for a, b, c in ((0, 0, 0), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))): put(x, y, z, f'hogwarts_saga:floating_candle[length={i % 3}]'); n_ += 1
