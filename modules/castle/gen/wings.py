# Last dressing of the ways: wing plaques, busts, window seats, tapestries, lamps of the great stair, the swinging flight. Runs at the end of dressing.py.
def plaque(x, y, z, f, v):
    dx, dz = DIRS[f]; return solid(x - dx, y, z - dz) and setp(x, y, z, 'wing_plaque', f, v)
for x, y, z, f, v in ((-47, 84, 9, 'north', 0), (-43, 84, 9, 'north', 0), (-32, 84, 17, 'east', 0), (-32, 94, 17, 'east', 1), (-47, 94, 9, 'north', 1), (-43, 94, 9, 'north', 1), (-47, 84, 31, 'south', 0), (-47, 94, 31, 'south', 1), (45, 84, 17, 'west', 2), (45, 84, 22, 'west', 2), (-28, 74, -29, 'east', 3), (-28, 74, -24, 'east', 3),
                      (2, 94, 1, 'north', 6), (-2, 94, 1, 'north', 6), (16, 94, 8, 'east', 6), (-16, 94, 8, 'west', 6), (39, 94, 28, 'north', 5), (35, 94, 28, 'north', 5), (55, 94, 28, 'north', 5), (-20, 84, 13, 'east', 0), (20, 84, 17, 'west', 2), (5, 84, 1, 'north', 5), (-15, 94, 20, 'west', 4), (57, 84, -54, 'west', 4)): plaque(x, y, z, f, v)
ribs(-57, -57, 57, -51, 88, tuple(range(-54, 58, 12)), (), deep=2); ribs(-57, -57, 57, -51, 109, tuple(range(-54, 58, 12)), (), deep=3)      # vaults over the two long corridors
for x, v in ((40, 1), (45, 3), (50, 1)): tapestry(x, 99, 33, 'south', v) or tapestry(x, 99, 32, 'south', v)
def walk(room, y, step, seed, looks=(0, 1, 2, 3, 4, 5)):
    """Something to look at every `step` blocks along a corridor: a seat under a picture, a bust between lamps, a woven picture."""
    for n, (wx, wz, rx, rz, f, i) in enumerate(inner_wall(*room)):
        if i % step != step // 2 or not floor_at(rx, y, rz): continue
        dx, dz = DIRS[f]; ax, az = (1, 0) if dz else (0, 1); k = (rnd(rx, rz, seed) + i // step) % 4; ok = all(solid(rx - dx + ax * a, y + j, rz - dz + az * a) and empty(rx + ax * a, y + j, rz + az * a) for a in (-1, 0, 1) for j in (0, 1, 2))
        if not ok: continue
        if k == 0: [prop(rx + ax * a, y, rz + az * a, 'bench', f, 1) for a in (-1, 0, 1)]; portrait(rx, y + 2, rz, f, n)
        elif k == 1: prop(rx, y, rz, 'stone_bust', f, n % 3); [sconce(rx + ax * a, y + 2, rz + az * a, f, seed % 3) for a in (-1, 1)]
        elif k == 2: tapestry(rx, y + 2, rz, f, looks[n % len(looks)])
        else: block3(rx, y, rz, 'glass_cabinet', f, n); [portrait(rx + ax * a, y + 2, rz + az * a, f, n + a) for a in (-1, 1)]
for room, y, st, sd in (((-57, -57, 57, -51), 81, 10, 1), ((-57, -57, 57, -51), 101, 10, 2), ((-20, -35, -16, 30), 91, 14, 3), ((16, -35, 20, 30), 91, 14, 4), ((21, 25, 64, 28), 91, 12, 5), ((-32, 15, -21, 25), 91, 9, 6), ((-9, -35, 9, -15), 81, 12, 7), ((-20, -35, 20, -16), 101, 13, 8), ((-5, -50, 5, -36), 81, 9, 9), ((-5, -50, 5, -36), 91, 9, 10), ((-5, -50, 5, -36), 101, 9, 11), ((-57, -57, -38, -51), 91, 11, 12), ((-20, -15, -16, 2), 101, 9, 13), ((16, -15, 20, 2), 101, 9, 14)): walk(room, y, st, sd)
# lamps of several kinds in the well of the great stair, and a flight that is never where one needs it
for i, (x, z) in enumerate(((-7, -11), (7, -11), (-7, -2), (7, -2), (-10, -6), (10, -6))):
    for y in (105, 115, 125):
        if (i + y // 10) % 2: LAMP['v'] = (0, 2, 3)[(i + y) % 3]; hang(x, y + i % 3, z, 135) if all(empty(x, q, z) for q in range(y, 130)) else None
LAMP['v'] = 3
for x in (-13, -12, -11): [put(x, 112, z, 'polished_tuff') for z in (-7, -6, -5) if empty(x, 112, z)]
mark('castle.mover.flight', (-10, 113, -6)); [put(-11, y, -6, 'polished_tuff') for y in (110, 111) if empty(-11, y, -6)]
# ---------- star tower: the great orrery turns in the lantern; telescopes, charts, twelve signs in the floor
