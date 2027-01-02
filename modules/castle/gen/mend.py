# ---------- the last round before the weather: what a walk through the finished house found
def air_(x, y, z): return empty(x, y, z) or get(x, y, z).split(':')[-1].startswith('light[')
# piers that stood in the middle of an arch or a corridor, where one walks
for x, y1 in ((-24, 97), (-23, 99), (-32, 99)): box(x, 92, 20, x, y1 - 1, 20, 'air')
put(-32, 99, 20, 'dark_oak_planks'); put(-23, 99, 20, 'dark_oak_planks'); put(-24, 97, 20, 'air')
box(0, 101, -48, 0, 107, -48, 'air'); [box(x, 101, -38, x, 108, -38, 'air') for x in (-3, 3)]
# what is fixed to a wall needs one; what stands on a wall top stands on it
box(-54, 91, -51, -54, 94, -51, WALL)                                                                        # behind the ladder to the chess board
for x in (-3, 3): put(x, 83, 1, 'air')                                                                     # signs in mid air in the stair hall
put(-57, 94, 20, 'pink_concrete')
for x in (-12, 12):
    if empty(x, 129, -37) and not empty(x, 130, -37): put(x, 129, -37, 'deepslate_tile_wall')
if empty(102, 143, 8):
    for y in range(140, 144): put(102, y, 8, 'polished_blackstone_bricks' if y < 143 else 'gray_concrete') if air_(102, y, 8) else None
for x, z in ((-39, 57), (-39, 58), (-37, 58), (-36, 58), (26, -42)): put(x, 80, z, 'moss_block')
# the corridor was built later than the outer wall behind it: its windows looked into the Room of Requirement, and one cut into the bare wall. From inside they stay as blind niches
for x in range(-37, -7):
    for y in range(101, 113):
        if any(k in get(x, y, -58) for k in ('glass', 'pane', 'window')): put(x, y, -58, 'smooth_stone' if -22 <= x <= -18 and y <= 104 else WALL)
# every chain goes up to something: a beam or the roof above it
HANGS = re.compile(r'hanging_lamp|candle_ring|hanging=true|iron_chain.*axis=y|pendulum')
def chains():
    h = np.array([bool(HANGS.search(s)) for s in STATES]); left = []
    for x, y, z in np.argwhere(h[A]):
        x, y, z = int(x) + X0, int(y) + Y0, int(z) + Z0
        if not air_(x, y + 1, z): continue
        q = y + 1
        while q < Y0 + NY - 1 and air_(x, q, z): q += 1
        if q >= Y0 + NY - 1: left.append((x, y, z)); continue
        if q - y > 14:                                         # a high hall: a beam across it carries the lamp, twelve above it at the most
            q = y + 8
            for s, ax in ((a * k, i) for i in (0, 1) for a in (-1, 1) for k in (1,)): pass
            runs = []
            for ax in (0, 1):
                e = []
                for s in (-1, 1):
                    k = 1
                    while k < 20 and air_(x + s * k * (1 - ax), q, z + s * k * ax): k += 1
                    e.append(k)
                runs.append((sum(e), ax, e))
            _, ax, e = min(runs)
            for k in range(-e[0] + 1, e[1]): put(x + k * (1 - ax), q, z + k * ax, 'dark_oak_log[axis=%s]' % 'xz'[ax])
        for j in range(y + 1, q): put(x, j, z, 'iron_chain[axis=y,waterlogged=false]')
    print('hanging in the air:', left)
chains()
bad_ = [s for s in STATES if 'concrete_powder' in s and (A == S(s)).any()]; assert not bad_, bad_
