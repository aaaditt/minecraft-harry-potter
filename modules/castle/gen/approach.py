# ---------- the way in: a slim viaduct on tall pointed arches, a round stand before the gate, a curved way down on both sides; then the gatehouse
GAP = (1, 2, 3, 5, 99)                                            # how far the soffit of a pointed arch of nine lies below its point, by distance from the middle
def stonework(y, x, z): return 'cobbled_deepslate' if y < 61 else BASE if y < 66 else WALL
def lay(x, y, z, b): put(x, y, z, b) if A[x - X0, y - Y0, z - Z0] in (0, 1, S('water[level=0]')) or y > ground(x, z) else None
def post_lamp(x, y, z): put(x, y, z, 'chiseled_stone_bricks'); put(x, y + 1, z, 'stone_brick_wall'); put(x, y + 2, z, 'lantern[hanging=false,waterlogged=false]')
def cobbles(x, z, edge=False): return 'polished_andesite' if edge else ('stone_bricks', 'andesite', 'stone_bricks', 'cobblestone')[int(float(noise(87, x, z)) * 4)]
# the span between stand and gate
for z in range(94, 105):
    u = abs(z - 99)
    for x in range(-4, 5):
        box(x, 81, z, x, 92, z, 'air'); put(x, 80, z, cobbles(x, z, abs(x) == 4))
        for y in range(58, 80):
            if (u >= 5 and abs(x) < 4) or (u < 5 and y > 78 - GAP[u] and abs(x) < 4): lay(x, y, z, RIB if abs(x) == 3 and u < 5 and y == 79 - GAP[u] else stonework(y, x, z))
            elif u < 5 and y > max(63, ground(x, z)): put(x, y, z, 'air')
    for s in (-1, 1): put(s * 4, 79, z, stairs('stone_brick', 'west' if s > 0 else 'east', 'top')); prop(s * 4, 81, z, 'balustrade', 'west' if s > 0 else 'east', 0) if z > 95 else None
LAMP1 = (-4, 83, 99)
for s in (-1, 1): post_lamp(s * 4, 81, 99)
# the stand: a round platform on eight piers with pointed openings between them
def piers8(a): return abs(((a / (2 * pi) * 8 + .5) % 1) - .5) * 2 * pi / 8 * 7.5                                # blocks along the rim from the nearest pier
for x in range(-9, 10):
    for z in range(101, 119):
        q = (x * x + (z - 110) ** 2) ** .5; p = piers8(atan2(z - 110, x) % (2 * pi))
        if q > 8.4: continue
        box(x, 81, z, x, 90, z, 'air'); put(x, 80, z, cobbles(x, z, q > 7.4 or 3.6 < q < 4.6)); put(x, 79, z, WALL)
        for y in range(58, 79):
            k = min(4, int(max(0, 3.1 - p)) + (p < .9)) if q > 5.6 else 0; soff = 78 - (GAP[max(0, min(3, int(3.2 - p)))] if p > .9 else 99)
            if (q > 5.6 and q < 7.9 and (p <= .9 or y > soff)) or q < 1.6 or (q <= 5.6 and y > 77): lay(x, y, z, stonework(y, x, z))
            elif y > max(63, ground(x, z)): put(x, y, z, 'air')
for i in range(8):                                                # cutwaters at the foot of every pier, a stepped buttress above
    a = i / 8 * 2 * pi; dx, dz = cos(a), sin(a)
    for r_, h_ in ((8.3, 73), (9.3, 67)):
        x, z = round(r_ * dx), round(110 + r_ * dz)
        if z > 118 or (abs(x) > 7 and abs(z - 110) < 3) or (z < 103 and abs(x) < 3): continue
        for y in range(57, h_): lay(x, y, z, stonework(y, x, z))
        put(x, h_, z, slab('stone_brick')) if empty(x, h_, z) else None
for x in range(-9, 10):
    for z in range(101, 119):
        q = (x * x + (z - 110) ** 2) ** .5
        if 7.45 < q <= 8.4 and not (abs(x) > 6 and abs(z - 110) <= 2) and not (z < 104 and abs(x) < 4):
            f = ('west' if x > 0 else 'east') if abs(x) > abs(z - 110) else 'north' if z > 110 else 'south'
            if (abs(x), abs(z - 110)) in ((6, 5), (5, 6), (6, 6)): post_lamp(x, 81, z) if abs(x) == 6 else prop(x, 81, z, 'balustrade', f, 0)
            else: prop(x, 81, z, 'balustrade', f, 0)
fillm(ring(0, 110, 2, 3), 83, 83, 'light[level=14,waterlogged=false]')
# the descents: a curve that bends towards the rock and back, half a block at a time
for s in (-1, 1):
    C = [(7.5 + 39.5 * t, 110 - 5.5 * sin(pi * t) ** 1.2 + 2 * t) for t in np.linspace(0, 1, 400)]; L_ = [0.0]
    for p, q in zip(C, C[1:]): L_.append(L_[-1] + ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5)
    T_ = L_[-1]
    for x in range(7, 50):
        for z in range(100, 118):
            j = min(range(0, 400), key=lambda k: (C[k][0] - x) ** 2 + (C[k][1] - z) ** 2); d_ = ((C[j][0] - x) ** 2 + (C[j][1] - z) ** 2) ** .5
            if d_ > 4.3 or (x * x + (z - 110) ** 2) ** .5 <= 8.4 or x > 47: continue
            l = L_[j]; h2 = round(34 * min(1, max(0, (l - 1) / (T_ - 2)))); top = 80 - (h2 + 1) // 2; half = h2 % 2; X = s * x; rim = d_ > 3.3; c_ = (l + 1) % 11; u = abs(c_ - 5.5); pier = u > 4.4; g = ground(X, z)
            box(X, top + 1, z, X, top + 7, z, 'air')
            for y in range(57, top + 1):
                if y == top: put(X, y, z, 'polished_andesite' if rim else cobbles(X, z))
                elif rim: put(X, y, z, stairs('stone_brick', 'north' if z > C[j][1] else 'south', 'top')) if y == top - 1 else lay(X, y, z, stonework(y, X, z)) if pier and y < top - 4 else put(X, y, z, 'air') if y > max(63, g) else None
                elif pier or y > top - 1 - GAP[min(4, int(u))] - (top < 70 and u > 2): lay(X, y, z, stonework(y, X, z))
                elif y > max(63, g): put(X, y, z, 'air')
            if half and not rim: put(X, top + 1, z, slab('stone_brick'))
            if rim:
                f = 'north' if z > C[j][1] else 'south'
                if half: put(X, top + 1, z, 'stone_bricks')
                post_lamp(X, top + 1 + half, z) if pier and c_ < .8 and d_ > 3.6 else prop(X, top + 1 + half, z, 'balustrade', f, 0)
    # the lower terrace: paving, a low wall towards the water, seats and a lamp on each side
    for x in range(46, 55):
        for z in range(106, 121): X = s * x; put(X, 63, z, 'polished_deepslate' if x in (46, 54) or z == 106 else cobbles(X, z)); box(X, 64, z, X, 80, z, 'air') if not (x < 48 and get(X, 64, z) != 'air') else None
    for z in range(107, 117): prop(s * 54, 64, z, 'balustrade', 'west' if s > 0 else 'east', 0)
    for z in (109, 110, 111): prop(s * 53, 64, z, 'bench', 'west' if s > 0 else 'east', 1)
    post_lamp(s * 54, 64, 106); post_lamp(s * 54, 64, 117)
    for x in range(0, 53):
        for z in (118, 119, 120): put(s * x, 63, z, 'gravel' if noise(89, s * x, z) < .3 else 'dirt_path') if x < 46 else None; box(s * x, 64, z, s * x, 76, z, 'air') if z > 118 or abs(x) > 3 else None
    put(s * 36, 64, 116, 'stone_brick_wall'); put(s * 36, 63, 116, 'stone_bricks'); put(s * 36, 65, 116, 'lantern[hanging=false,waterlogged=false]')
# the gatehouse on the edge of the rock. The gate is tall on purpose: from the stand the clock and the great tower are seen through it
for s in (-1, 1): tower(s * 9, 91, 4, 4, 60, 102, 107, 125 if s > 0 else 129, inner=False, crown=False, lucarnes=4); [slit(s * 9, 91, 4, y, a, 3) for y in (70, 78, 85, 100) for a in (P2, -P2, 0 if s > 0 else pi)]
box(-6, 81, 88, 6, 104, 94, WALL)
for x in range(-4, 5):
    ax = abs(x); apex = 96 - (0, 0, 1, 3, 5)[ax]
    for z in range(88, 95): put(x, 80, z, cobbles(x, z)); box(x, 81, z, x, apex, z, 'air'); put(x, apex + 1, z, 'polished_andesite' if z in (88, 94) else WALL)
    for y in range(93, apex + 1): put(x, y, 92, 'iron_bars')         # the portcullis, drawn up
    if ax % 2 == 0 and ax < 4: put(x, 92, 92, 'iron_bars')
for s in (-1, 1):
    for z in (88, 94): box(s * 4, 81, z, s * 4, 81, z, 'chiseled_stone_bricks'); box(s * 5, 81, z, s * 5, 96, z, 'polished_andesite')
    sconce(s * 4, 85, 91, 'west' if s > 0 else 'east', 1); put(s * 5, 97, 94, 'chiseled_stone_bricks')
for a in range(-3, 4):                                            # the rose
    for b in range(-3, 4):
        if a * a + b * b <= 13: put(a, 101 + b, 93, 'air'); put(a, 101 + b, 92, 'light[level=13,waterlogged=false]' if (a + b) % 2 == 0 else 'air'); prop(a, 101 + b, 94, 'rose_window', 'south', (3 - a) + 7 * (b + 3))
for x in range(-7, 8): put(x, 105, 95, stairs('stone_brick', 'north', 'top')) if empty(x, 105, 95) else None; put(x, 105, 94, TRIM); put(x, 105, 88, TRIM); (put(x, 106, 94, TRIM), put(x, 106, 88, TRIM)) if x % 2 else None
box(-5, 105, 89, 5, 105, 93, 'deepslate_tiles')
for x, h_ in ((-9, 'gryffindor'), (9, 'slytherin')): banner3(x, 97, 96, 'south', h_)
for x, h_ in ((-6, 'hufflepuff'), (6, 'ravenclaw')): prop(x, 91, 95, 'house_banner_' + h_, 'south') if 'house_banner_' + h_ in PROPS else put(x, 91, 95, f'hogwarts_saga:house_banner_{h_}[facing=south]')
for s in (-1, 1):                                                 # beasts on posts where the bridge meets the gate
    box(s * 5, 78, 96, s * 5, 82, 96, 'stone_bricks'); put(s * 5, 83, 96, 'chiseled_stone_bricks'); prop(s * 5, 84, 96, 'winged_statue', 'south', 0 if s < 0 else 1)
# the long viaduct of the grounds begins here (grounds/gen/places.py, viaduct): the stand opens to the south
for z in range(117, 121):
    for x in range(-4, 5):
        box(x, 81, z, x, 90, z, 'air'); put(x, 80, z, cobbles(x, z, abs(x) == 4)); put(x, 79, z, WALL if abs(x) < 4 else stairs('stone_brick', 'west' if x > 0 else 'east', 'top')); put(x, 78, z, WALL if abs(x) < 4 else 'air')
        if z > 118 and abs(x) < 4: put(x, 77, z, WALL)
    for s in (-1, 1): prop(s * 4, 81, z, 'balustrade', 'west' if s > 0 else 'east', 0)
for s in (-1, 1): put(s * 5, 81, 117, 'stone_brick_wall') if empty(s * 5, 81, 117) and not empty(s * 5, 80, 117) else None
