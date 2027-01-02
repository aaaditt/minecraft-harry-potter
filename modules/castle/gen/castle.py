"""Hogwarts, built on the fixed anchors of CONTRACT.md: rock and water, masses, roofs, rooms, cellars and the Chamber. Run: python castle.py [snapshot.npz] [--export]"""
import sys
from parts import *
P2 = pi / 2

# ============================== 1. the rock and the water at its foot
def far(m):
    """Distance of every column to mask m."""
    e = np.argwhere(m & ~erode(m)); out = np.full(m.shape, 999.0)
    for k in range(0, len(e), 200): c = e[k:k + 200]; out = np.minimum(out, np.sqrt((np.arange(NX)[:, None, None] - c[:, 0]) ** 2 + (np.arange(NZ)[None, :, None] - c[:, 1]) ** 2).min(2))
    out[m] = 0; return out
def land():
    sup = rect(-60, -61, 61, 30) | rect(-39, -93, -5, -58) | disc(0, -70, 15) | disc(70, -60, 11) | disc(-70, -60, 11) | disc(90, 0, 12) | disc(90, 26, 9) | rect(60, -13, 90, 30) | disc(0, 60, 31) | rect(28, 28, 55, 51) \
        | rect(-97, 44, -72, 78) | disc(-95, 20, 11) | rect(-94, -14, -56, 28) | rect(-76, 24, -28, 92) | rect(58, 28, 72, 42)
    D = far(sup); n1, n2, n3 = smooth(11, GX, GZ, 15), smooth(12, GX, GZ, 5), smooth(13, GX, GZ, 4); d = D - 5.5 * n1 - 2.5 * n2 + .6
    prof = np.interp(d + (n3 - .5) * 1.8, [0, .5, 1.3, 4.6, 5.0, 5.9, 9.4, 10.0, 10.8, 13, 16], [80, 76, 73, 72.2, 69, 67, 66.2, 64.6, 64, 63.4, 63])
    h = np.where(d <= 0, 80, prof); west = np.clip((-GX - 48) / 14.0, 0, 1) * np.clip((GZ + 34) / 16.0, 0, 1)      # the gentle side: a lawn that runs down to Hagrid's hut
    h = h * (1 - west) + (80 - np.clip((D - 1) * .82 + n1 * 2 + 5 * np.maximum(0, n2 - .5) * (D > 4), 0, 17)) * west
    edge = np.maximum(np.abs(GX), np.abs(GZ)); h = np.minimum(h, 63 + np.clip(121 - edge, 0, 17) * 1.5); h = np.round(h).astype(int)
    keep_dry = rect(-58, 105, -37, 120) | rect(38, 105, 53, 120) | rect(-58, 117, 53, 120) | rect(-120, 90, -52, 120); cove = smooth(18, GX, GZ, 11)
    lake = (d > 9.5 + 2 * n2) & (GX > -46) & (GZ > 34 + 9 * n1) & (((GX - 62) / 52.0) ** 2 + ((GZ - 66) / 52.0) ** 2 < 1.12 - .42 * cove) & (GX < 118) & (GZ < 118) & ~keep_dry & (h < 66)
    lake |= rect(-37, 93, 60, 116) & ~keep_dry & (np.abs(GX) < 31 + 9 * n2) & (h < 70) & (D > 1.5)
    h[lake] = (62 - np.clip(far(~lake) * .8 + n2 * 1.5, 1, 6)[lake]).astype(int); h[edge > 120] = 0
    steep = np.zeros(h.shape, bool)
    for ax in (0, 1):
        for sh in (1, -1): steep |= (h - np.roll(h, sh, ax)) > 1
    slope_ = np.zeros(h.shape, bool)
    for ax in (0, 1):
        for sh in (1, -1): slope_ |= (h - np.roll(h, sh, ax)) > 0
    v, w = noise(14, GX // 2, GZ // 2), noise(17, GX, GZ)
    for y in range(56, 81):
        m = h >= y; L = A[:, y - Y0, :]; nn = .8 * noise(15, (GX + y // 5) // 6, GZ // 6, np.full(GX.shape, y // 5)) + .2 * noise(16, GX // 2, GZ // 2, np.full(GX.shape, y // 2)); crack = np.abs(smooth(19, GX + y * .25, GZ - y * .2, 9) - .5) < .012; wet = smooth(20, GX, GZ, 4) > .80; lo = (76 - y) / 40.0
        r = pick(np.clip(nn - lo * .35 + .1, 0, 1), [('deepslate[axis=y]', .16), ('cobbled_deepslate', .28), ('tuff', .44), ('stone', .66), ('andesite', .90), ('cobblestone', 1.01)])
        r[crack] = S('deepslate[axis=y]'); r[wet & (nn > .45)] = S('mossy_cobblestone')
        if y >= 64: L[m] = r[m]
        else: L[m & (lake | (edge <= 120) & (h > 63) & (y > 60))] = r[m & (lake | (edge <= 120) & (h > 63) & (y > 60))]
        t = h == y
        if y >= 64: L[t] = np.where((steep & (v < .07)) | (slope_ & (smooth(21, GX, GZ, 4) < np.where(west > .3, .45, .30))), S('moss_block'), np.where((steep & (v < .80)) | (slope_ & (w > np.where(west > .3, .84, .40))), r, np.where(v < .03, S('podzol[snowy=false]'), np.where((v > .93) & (y < 79), S('gravel'), S('grass_block[snowy=false]')))))[t]
        if y >= 64: sub = m & ~t & (h - y < 3) & ~steep; L[sub] = S('dirt')
        elif lake.any(): L[t & lake] = np.where(w < .3, S('gravel'), np.where(w < .5, S('clay'), np.where(w < .8, S('dirt'), S('mossy_cobblestone'))))[t & lake]
    for y in range(57, 63): L = A[:, y - Y0, :]; L[lake & (h < y)] = S('water[level=0]')
    A[:, 63 - Y0, :][lake] = 1
    return h, lake, D
H, LAKE, DEDGE = land()
def ground(x, z): return int(H[int(x) - X0, int(z) - Z0])

# ============================== 2. masses (solid), biggest first
KEEP, WEST, EAST = (-22, -37, 22, 32), (-57, 3, -33, 37), (32, 9, 66, 56)
wing(-22, -37, 22, 32, 81, 111)                 # keep
wing(-57, 2, -33, 38, 81, 104)                  # west wing
wing(-33, 13, -22, 27, 81, 101)                 # west link
wing(22, 9, 66, 30, 81, 101)                    # hall lobby and Transfiguration
wing(31, 30, 59, 56, 81, 105)                   # library
wing(26, -32, 54, 9, 81, 100)                   # Great Hall
wing(-60, -59, 60, -49, 81, 110)                # north range
wing(-7, -49, 7, -37, 81, 110)                  # spine
wing(-37, -92, -8, -59, 81, 111)                # block of the Room of Requirement
wing(12, -49, 28, -40, 81, 90)                  # ruined bathroom
box(-60, 91, 13, -57, 100, 27, WALL)
wing(-17, -18, 17, 4, 111, 136)                 # the great tower over the grand staircase
land_top = A.copy()

# round towers (solid shells are hollowed inside)
tower(0, -70, 8, 14, 81, 112, 134, 158, inner=False, n=12, lucarnes=6, fin='vane')          # headmaster
tower(70, -60, 9, 14, 81, 102, 128, 150, inner=False, n=10, lucarnes=5)                     # Gryffindor
tower(-70, -60, 9, 13, 81, 102, 134, 154, inner=False, n=10, lights=.42, lucarnes=5)        # Ravenclaw
tower(90, 0, 10, 14, 81, 133, 139, 168, inner=False, roof=False)                            # Astronomy
tower(-95, 20, 5, 7, 81, 103, 109, 132, inner=False, roof=False)                            # owlery
tower(-34, -18, 11, 11, 81, 132, 131, 146, inner=False, crown=False, lucarnes=6)            # the Odd Stair
wing(58, -57, 65, -48, 81, 110); wing(-65, -57, -58, -48, 81, 110)                          # vestibules of the house towers
tower(-62, 20, 5, 6, 91, 92, 101, 115, inner=False, crown=False, low=91, lucarnes=0)        # oriel of the High Inquisitor
for i in range(6):
    m = disc(-62, 20, 5 - i * .9); fillm(m & (A[:, 90 - i - Y0, :] < 2), 90 - i, 90 - i, RIB if i == 0 else WALL)
wing(-7, 18, 7, 33, 81, 120)                    # clock tower, rising from the front of the keep

# ============================== 3. roofs
def attic(x0, z0, x1, z1, y): box(x0 + 2, y, z0 + 2, x1 - 2, y, z1 - 2, 'dark_oak_planks')
roof_gable(-22, -37, -1, 32, 112, 16, 'z'); roof_gable(1, -37, 22, 32, 112, 16, 'z')        # two steep roofs side by side, a lead gutter between
roof_gable(-22, 8, 22, 18, 112, 9, 'x')
roof_gable(-57, 2, -33, 38, 105, 15, 'z'); roof_gable(-57, 14, -33, 26, 105, 11, 'x')
roof_gable(-33, 13, -22, 27, 102, 9, 'x', ends=False)
roof_gable(22, 9, 66, 30, 102, 8, 'x', hip=1.0)
roof_gable(31, 30, 59, 56, 106, 17, 'z', hip=.8)
roof_gable(-60, -59, 60, -49, 111, 10, 'x')
roof_gable(-7, -49, 7, -37, 111, 11, 'z', ends=False)
roof_gable(-37, -92, -8, -59, 112, 19, 'z', hip=.75)
roof_gable(12, -49, 28, -40, 91, 6, 'x', hip=.7)
wing(-17, -18, 17, 4, 111, 136); wing(-7, 18, 7, 33, 81, 120)                               # great tower and clock tower go through the roofs
roof_gable(-17, -18, 17, 4, 137, 15, 'x', hip=.9)
tower(0, -7, 8, 9, 136, 150, 157, 180, inner=False, n=8, lucarnes=4, fin='vane', slits=((141, 8, .2), (146, 8, .6)))                 # the highest roof of the school
for q in range(4): turret(round(11 * cos(q * P2 + .8)), round(-7 + 8 * sin(q * P2 + .8)), 2, 143, 151 + q, 163 + q * 2)
for x, z, r, y1, tip in ((-17, -18, 3, 143, 156), (17, -18, 3, 143, 154), (-17, 4, 3, 146, 160), (17, 4, 3, 144, 157)): turret(x, z, r, 124, y1, tip)
cone(0, 25, 8.6, 121, 138, square=True, fin='vane')
for x in (-7, 7):
    for z in (18, 33): box(x, 118, z, x, 124, z, RIB); put(x, 125, z, 'deepslate_tile_wall'); put(x, 126, z, 'deepslate_tile_wall')
# Great Hall: a building of its own with a steep roof; its slates are the enchanted ceiling (see inside.py)
roof_gable(26, -32, 54, 9, 101, 15, 'z')
# turrets: some stand on the ground, some grow out of a corner high up; no two alike
for x, z, r, y1, tip in ((-23, 33, 3, 128, 146), (23, 33, 3, 122, 139), (-23, -38, 3, 126, 142), (23, -38, 3, 131, 149), (59, 57, 4, 112, 130), (-38, -93, 4, 119, 138), (-7, -93, 3, 115, 131), (-58, 39, 3, 110, 126), (26, -33, 3, 109, 124), (55, -33, 3, 107, 121)): turret(x, z, r, 81, y1, tip, corbel=False)
for x, z, r, y0, y1, tip in ((-58, 1, 2, 98, 111, 122), (67, 8, 3, 95, 108, 121), (67, 31, 2, 96, 107, 117), (30, 57, 2, 99, 111, 122), (34, -60, 2, 103, 117, 128), (-46, -60, 2, 101, 114, 124), (14, -60, 2, 105, 119, 131), (58, -47, 2, 104, 116, 127), (-58, -47, 2, 102, 118, 130),
                             (83, -52, 4, 115, 133, 145), (62, -73, 3, 112, 125, 137), (-82, -66, 3, 117, 131, 143), (-64, -48, 3, 114, 126, 138), (13, -64, 4, 119, 137, 150), (-12, -76, 3, 122, 140, 152), (3, -84, 3, 114, 128, 141), (90, -14, 3, 128, 146, 160), (102, 8, 2, 122, 136, 146), (-43, -25, 3, 118, 135, 147), (-25, -10, 2, 112, 128, 139)): turret(x, z, r, y0, y1, tip)

# ============================== 4. rooms (air), then floors
def room(x0, z0, x1, z1, y0, h, fl=FLOOR, fl2=None, ceil=None, tile=2):
    carve(x0, y0, z0, x1, y0 + h - 1, z1); slabfloor(x0, z0, x1, z1, y0 - 1, fl, fl2, tile)
    if ceil: box(x0, y0 + h, z0, x1, y0 + h, z1, ceil)
WOOD = 'dark_oak_planks'
# keep: ground
room(-20, 3, 20, 30, 81, 9, 'polished_andesite', 'polished_tuff', WOOD, 2)             # entrance hall
room(-14, -14, 14, 1, 81, 54, 'polished_tuff', 'polished_andesite', WOOD, 3)            # the great tower: one open well from the ground to the roof
room(-4, -24, 4, -16, 81, 6, 'spruce_planks', None, WOOD)                    # caretaker
room(-9, -35, -6, -15, 81, 7, FLOOR, None, WOOD); room(6, -35, 9, -15, 81, 7, FLOOR, None, WOOD); room(-9, -35, 9, -26, 81, 7, FLOOR, 'polished_andesite', WOOD)
room(-20, -35, -11, -17, 81, 7, 'spruce_planks', None, WOOD); room(11, -35, 20, -17, 81, 7, 'spruce_planks', None, WOOD)
# keep: first floor
room(-20, -35, -16, 30, 91, 8, FLOOR, 'polished_andesite', WOOD); room(16, -35, 20, 30, 91, 8, FLOOR, 'polished_andesite', WOOD)
room(-14, 3, 14, 16, 91, 9, 'birch_planks', 'calcite', 'birch_planks', 3)     # infirmary
room(-15, -35, 15, -16, 91, 8, 'spruce_planks', None, WOOD)                   # map room
room(-15, 18, -8, 30, 91, 8, FLOOR, None, WOOD); room(8, 18, 15, 30, 91, 8, FLOOR, None, WOOD)
# keep: seventh floor
room(-20, -35, 20, -16, 101, 9, FLOOR, 'polished_andesite', WOOD); room(-20, 3, 20, 16, 101, 9, 'spruce_planks', None, WOOD); room(-20, -15, -16, 2, 101, 9, FLOOR, None, WOOD); room(16, -15, 20, 2, 101, 9, FLOOR, None, WOOD)
# west wing and link
room(-32, 15, -21, 25, 81, 8, FLOOR, 'polished_andesite', WOOD); room(-32, 15, -21, 25, 91, 8, FLOOR, 'polished_andesite', WOOD)
room(-55, 11, -35, 29, 81, 9, 'spruce_planks', None, WOOD); room(-55, 11, -35, 29, 91, 12, 'dark_oak_planks', None, 'spruce_planks')
room(-55, 4, -35, 9, 81, 8, FLOOR, 'polished_andesite', WOOD); room(-55, 31, -35, 36, 81, 8, 'spruce_planks', None, WOOD); room(-55, 4, -35, 9, 91, 8, 'spruce_planks', None, WOOD); room(-55, 31, -35, 36, 91, 8, 'spruce_planks', None, WOOD)
# east block
room(24, 11, 45, 28, 81, 8, 'polished_andesite', 'polished_tuff', WOOD, 2); room(47, 11, 64, 28, 81, 9, 'polished_andesite', 'stone_bricks', WOOD, 1)
room(21, 25, 64, 28, 91, 8, FLOOR, 'polished_andesite', WOOD); room(24, 11, 42, 23, 91, 9, 'spruce_planks', None, WOOD); room(44, 11, 64, 23, 91, 9, 'spruce_planks', None, WOOD)
room(33, 32, 57, 54, 81, 8, 'deepslate_tiles', None, 'deepslate_tiles'); room(33, 32, 57, 54, 91, 14, 'spruce_planks', None, None)
# great hall
room(28, -30, 52, 6, 81, 20, 'polished_andesite', 'polished_tuff', None, 1); box(28, 81, 7, 52, 100, 7, WALL)
h_in = 101 + 11 * np.clip(1 - np.abs(GX - 40) / 15.0, 0, 1) ** 1.15 - 3
for y in range(100, 112): fillm(rect(28, -30, 52, 6) & (y <= h_in), y, y, 'air')
# north range
room(-57, -57, 57, -54, 81, 8, FLOOR, 'polished_andesite', WOOD); room(-57, -53, 11, -51, 81, 8, FLOOR, 'polished_andesite', WOOD); room(29, -53, 57, -51, 81, 8, FLOOR, 'polished_andesite', WOOD)
room(-57, -57, 57, -51, 91, 4, FLOOR, None, WOOD); room(-57, -57, 57, -51, 96, 4, 'spruce_planks', None, WOOD); room(-57, -57, 57, -51, 101, 9, 'polished_andesite', 'polished_tuff', None, 1)
for x in range(-57, 58):
    for i, z in ((0, -57), (1, -56), (0, -51), (1, -52)): put(x, 109 if i else 108, z, WOOD) ; (put(x, 109, z, WOOD) if not i else None)
    for z in range(-55, -52): put(x, 110, z, WOOD)
room(14, -52, 26, -42, 81, 8, 'mud_bricks', 'polished_granite', None)          # bathhouse
room(-5, -50, 5, -36, 81, 8, FLOOR, 'polished_andesite', WOOD); room(-5, -50, 5, -36, 91, 8, FLOOR, None, WOOD); room(-5, -50, 5, -36, 101, 8, FLOOR, 'polished_andesite', WOOD)
# Unmarked Room, the lost things behind it, and the hall of makers below
room(-30, -80, -10, -60, 101, 11, 'polished_tuff', 'stone_bricks', None, 3); room(-32, -90, -10, -82, 101, 10, 'spruce_planks', None, WOOD); room(-35, -90, -34, -61, 101, 9, 'spruce_planks', None, WOOD)
room(-35, -90, -10, -61, 81, 9, 'mud_bricks', 'packed_mud', WOOD, 1); room(-32, -90, -10, -61, 91, 8, 'spruce_planks', None, WOOD)

# ============================== 5. tower insides
def tower_floor(cx, cz, r, y, b=FLOOR): fillm(disc(cx, cz, r), y, y, b)
WS = -3 * pi / 4 + pi                                                        # helper: +45 degrees
def winding(cx, cz, a0, dirn, R, y0=101, rise=10, out=5, top=119):
    """Way up to a common room: it starts round the newel, moves outwards as the tower widens and comes up beside the outer wall, so the floor of the room stays whole."""
    S_ = np.arange(0, rise * 2 + 1.01, .1); rho = 4.9 + np.clip((S_ - out) / 8, 0, 1) * (R - 2 - 4.9); th = .5 + np.concatenate([[0], np.cumsum(np.sqrt(np.maximum(.01 ** 2, .1 ** 2 - np.diff(rho) ** 2)) / rho[1:])]); px, pz = cx + rho * np.cos(a0 + dirn * th), cz + rho * np.sin(a0 + dirn * th)
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = ((x - cx) ** 2 + (z - cz) ** 2) ** .5; d2 = (px - x) ** 2 + (pz - z) ** 2; k = int(d2.argmin())
            if d2[k] > 1.5 ** 2 or r > R + .35 or r <= 3.35 or (k == 0 and d2[k] > 1.2): continue
            h = min(rise * 2, int(S_[k] + .25)) / 2; f = int(y0 + h)
            for y in range(f, min(f + 5, top)): put(x, y, z, 'air')
            put(x, f - 1, z, 'polished_tuff'); (put(x, f, z, slab('polished_tuff')) if h % 1 else None)
    WAY[cx] = (a0, dirn, float(th[rise * 20 - 80]), float(th[-1]))
WAY = {}
# headmaster's tower (0,-70)
fillm(disc(0, -70, 6), 81, 118, 'air'); tower_floor(0, -70, 6, 80, 'dark_prismarine'); tower_floor(0, -70, 6, 100)
fillm(disc(0, -70, 12), 121, 134, 'air'); tower_floor(0, -70, 12, 120, 'dark_oak_planks'); fillm(disc(0, -70, 3), 101, 119, WALL); fillm(disc(0, -70, 3), 120, 120, 'polished_deepslate')
for y in range(135, 143): fillm(disc(0, -70, 12 - (y - 134) * 1.2), y, y, 'air')
winding(0, -70, P2, 1, 12, 101, 20, 24, 126)
# house towers
for sx, cx in ((1, 70), (-1, -70)):
    R = 12 if sx > 0 else 11; a0 = 3 * pi / 4 if sx > 0 else pi / 4
    fillm(disc(cx, -60, 7), 81, 89, 'air'); tower_floor(cx, -60, 7, 80, 'polished_andesite'); tower_floor(cx, -60, 7, 90, WOOD); fillm(disc(cx, -60, 7), 91, 99, 'air')
    fillm(disc(cx, -60, 7), 101, 109, 'air'); tower_floor(cx, -60, 7, 100); fillm(disc(cx, -60, R), 111, 118, 'air'); tower_floor(cx, -60, R, 110, 'spruce_planks' if sx > 0 else 'birch_planks')
    fillm(disc(cx, -60, R), 120, 128 if sx > 0 else 134, 'air'); tower_floor(cx, -60, R, 119, WOOD)
    for i in range(1, 9): fillm(disc(cx, -60, R - i * 1.3), (128 if sx > 0 else 134) + i, (128 if sx > 0 else 134) + i, 'air')
    fillm(disc(cx, -60, 3), 101, 109, WALL); winding(cx, -60, a0, -sx, R)
    # stair to the dormitory along the outer wall of the common room, most of a turn
    d = dist(cx, -60); rel = ((ang(cx, -60) + P2) * -sx) % (2 * pi); q = np.round(np.clip((rel - .5) / 3.6, 0, 1) * 9 * 2) / 2; m0 = (d > R - 2.65) & (d <= R + .35) & (rel < 4.3) & (rel > .45)
    for h_ in np.unique(q[m0]):
        if h_ == 0: continue
        m = m0 & (q == h_); f = int(111 + np.floor(h_)); fillm(m, f, f + 3, 'air'); fillm(m, f - 1, f - 1, 'dark_oak_planks'); fillm(m, f, f, slab('dark_oak')) if h_ % 1 else None
# Astronomy Tower (90,0)
fillm(disc(90, 0, 8), 81, 139, 'air')
for y in range(80, 140, 10): tower_floor(90, 0, 8, y)
fillm(ring(90, 0, 4, 5), 81, 139, WALL); tower_floor(90, 0, 14, 140, 'polished_blackstone_bricks'); fillm(disc(90, 0, 3), 140, 140, 'dark_prismarine')
spiral(90, 0, 5, 8, 81, 6, pi, -1, 10)
for y in range(81, 140, 10): door_r(90, 0, pi, 3, 6, 3, y, 3)
door_r(90, 0, pi, 8, 13, 3, 81, 4)
# owlery (-95,20)
fillm(disc(-95, 20, 4), 81, 109, 'air'); fillm(disc(-95, 20, 1), 81, 109, WALL); tower_floor(-95, 20, 8, 110, 'spruce_planks'); fillm(disc(-95, 20, 7), 111, 120, 'air')
spiral(-95, 20, 1, 4, 81, 3, 0, 1, 10); door_r(-95, 20, 0, 3, 9, 2.9, 81, 3)
# the Odd Stair (-34,-18)
fillm(disc(-34, -18, 9), 81, 131, 'air')
fillm(ring(-34, -18, 5, 6), 81, 131, WALL)
for y in range(80, 131, 10): tower_floor(-34, -18, 5, y, 'dark_oak_planks')
tower_floor(-34, -18, 9, 80); tower_floor(-34, -18, 9, 131, WOOD); spiral(-34, -18, 6, 9, 81, 4, 0, 1, 10)
fillm(ring(-34, -18, 6, 9) & (np.abs(ang(-34, -18)) < .5), 120, 120, FLOOR)
for y in (91, 101, 111, 121): door_r(-34, -18, 0, 4, 7, 3, y, 3)
door_r(-34, -18, 0, 8, 14, 3, 81, 3)
# clock tower stair 91 -> 111
carve(-5, 91, 20, 5, 118, 31); box(-5, 90, 20, 5, 90, 31, FLOOR); fillm(octo(0, 25, 5), 110, 110, 'dark_oak_planks'); fillm(disc(0, 25, 1), 91, 110, 'air')
box(-5, 110, 20, 5, 110, 31, 'dark_oak_planks'); spiral(0, 25, 2, 5, 91, 2, pi, 1, 10); carve(-1, 104, 24, 1, 110, 26)
carve(-5, 119, 20, 5, 119, 31)

# inspector's oriel
fillm(disc(-62, 20, 4), 91, 98, 'air'); tower_floor(-62, 20, 4, 90, 'birch_planks'); carve(-60, 91, 19, -55, 93, 21); box(-60, 90, 19, -56, 90, 21, 'birch_planks')

# ============================== 6. below the ground
def vault(x0, z0, x1, z1, y0, h, fl, wall, ceil, fl2=None):
    box(x0 - 1, y0 - 1, z0 - 1, x1 + 1, y0 + h, z1 + 1, wall); room(x0, z0, x1, z1, y0, h, fl, fl2, None); 
    box(x0, y0 + h, z0, x1, y0 + h, z1, ceil)
DW, DF = 'tuff_bricks', 'polished_tuff'
vault(-50, -33, -30, 18 - 36, 71, 7, 'mud_bricks', DW, DW, 'packed_mud')       # potions
vault(-51, -55, -29, -35, 71, 9, DF, DW, DW, 'tuff'); m = rect(-52, -56, -28, -34) & (land_top[:, 81 - Y0, :] < 2); fillm(m, 80, 80, 'grass_block[snowy=false]')      # undercroft, lawn above
vault(-55, -62, -35, -58, 71, 5, DF, DW, DW)                                  # long passage of the vision
vault(-54, -47, -53, -42, 71, 4, DF, DW, DW)                                  # barred alcove
vault(28, -24, 52, 4, 71, 7, 'mud_bricks', 'mud_bricks', 'spruce_planks', 'deepslate_tiles')   # kitchens
vault(-84, -10, -58, 10, 66, 8, 'polished_deepslate', 'dark_prismarine', 'dark_oak_planks', 'polished_blackstone_bricks')
vault(-84, 13, -62, 24, 66, 6, 'dark_oak_planks', 'dark_prismarine', 'dark_oak_planks')
m = disc(70, 0, 11); fillm(m, 70, 79, 'mud_bricks'); fillm(disc(70, 0, 10), 71, 74, 'air')
for i, r in ((75, 9.3), (76, 8.2), (77, 6.3)): fillm(disc(70, 0, r), i, i, 'air')
fillm(disc(70, 0, 10), 70, 70, 'poplar_planks'); fillm(disc(70, 18, 7), 70, 76, 'mud_bricks'); fillm(disc(70, 18, 6), 71, 74, 'air'); fillm(disc(70, 18, 5), 75, 75, 'air'); fillm(disc(70, 18, 6), 70, 70, 'poplar_planks')
def passage(x0, z0, x1, z1, y0, h=4): 
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            for y in range(y0 - 1, y0 + h + 1):
                inn = x0 <= x <= x1 and z0 <= z <= z1
                if inn: put(x, y, z, 'air' if y0 <= y < y0 + h else DW if y >= y0 else DF)
                elif get(x, y, z) not in ('air',) or y < y0: put(x, y, z, DW) if get(x, y, z) != 'air' and not get(x, y, z).startswith(('polished', 'mud_bricks', 'poplar')) else None
passage(-45, 8, 57, 12, 71, 5)                                               # main dungeon passage
passage(-49, 2, -45, 12, 71, 5); passage(-28, -50, -24, 12, 71, 5); passage(53, -6, 57, 12, 71, 5)
for i in range(6): carve(-50 - i, 71 - i, 2, -50 - i, 75 - i if i < 5 else 70, 6); box(-50 - i, 70 - i, 2, -50 - i, 70 - i, 6, DF); box(-50 - i, 76 - i, 1, -50 - i, 76 - i, 7, DW) ; box(-50 - i, 70 - i, 1, -50 - i, 75 - i, 1, DW); box(-50 - i, 70 - i, 7, -50 - i, 75 - i, 7, DW)
carve(-57, 66, 3, -55, 69, 5); box(-57, 65, 3, -55, 65, 5, DF)
carve(-29, 71, -28, -29, 74, -25); carve(-29, 71, -47, -29, 75, -43); box(-29, 70, -28, -29, 70, -25, DF); box(-29, 70, -47, -29, 70, -43, DF)      # potions, undercroft
carve(-42, 71, -57, -38, 74, -56); box(-42, 70, -57, -38, 70, -56, DF); carve(-52, 71, -46, -52, 73, -43); box(-52, 71, -46, -52, 73, -43, 'iron_bars'); 
carve(-54, 71, -57, -54, 73, -48); box(-54, 70, -57, -54, 70, -48, DF)      # she can only be reached by the long passage
carve(38, 71, 5, 42, 74, 7); box(38, 70, 5, 42, 70, 7, DF); carve(58, 71, -5, 60, 73, -3); box(58, 70, -5, 60, 70, -3, DF); carve(69, 71, 9, 71, 73, 13); box(69, 70, 9, 71, 70, 13, 'poplar_planks')
carve(-74, 66, 11, -72, 69, 12); box(-74, 65, 11, -72, 65, 12, 'dark_oak_planks')
# two stairs down from the entrance hall
for x0 in (-19, 15):
    for i in range(10):
        z = 27 - i; carve(x0, 81 - i, z, x0 + 4, 85 - i if i > 4 else 85, z); 
        for x in range(x0, x0 + 5): put(x, 80 - i, z, stairs('polished_tuff', 'south')); put(x, 79 - i, z, DW)
        for x in (x0 - 1, x0 + 5): box(x, 70, z, x, 80, z, DW)
    passage(x0, 12, x0 + 4, 17, 71, 5)
# the drowned stair: from the bathhouse to the hall under the hill
SX, SZ = 20, -48
fillm(disc(SX, SZ, 6), 27, 79, 'deepslate_tiles'); fillm(disc(SX, SZ, 5), 31, 79, 'air'); fillm(disc(SX, SZ, 1), 31, 79, 'air')
fillm(disc(SX, SZ, 5), 30, 30, 'dark_prismarine'); fillm(ring(SX, SZ, 1, 2), 31, 80, 'prismarine_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
fillm(ring(SX, SZ, 1, 2) & (((GX + GZ) % 2) == 0), 31, 80, 'air')
spiral(SX, SZ, 2, 5, 31, 5, P2, 1, 10, 'prismarine_bricks', 'prismarine_brick', clear=5)
fillm(disc(SX, SZ, 1), 28, 30, 'water[level=0]'); fillm(disc(SX, SZ, 1), 27, 27, 'sea_lantern')

# ============================== 7. the hall under the hill
def under():
    c = disc(0, -20, 30); fillm(c, 28, 56, 'deepslate_tiles'); hall = disc(0, -20, 28); fillm(hall, 30, 46, 'air')
    d = dist(0, -20)
    for y in range(47, 56): fillm(d <= 28.3 * (1 - ((y - 46) / 9.6) ** 2) ** .5, y, y, 'air')
    f = np.where(((d / 4).astype(int) + ((ang(0, -20) / (2 * pi) * 16).astype(int))) % 2 == 0, S('polished_blackstone_bricks'), S('deepslate_tiles')).astype(np.uint16); fillm(hall, 29, 29, f)
    fillm(ring(0, -20, 14, 15), 29, 29, 'polished_deepslate'); fillm(ring(0, -20, 4, 5), 29, 29, 'polished_deepslate')
    for i in range(16):                                         # columns with stone serpents wound round them
        a = (i + .5) / 16 * 2 * pi; x, z = round(24 * cos(a)), round(-20 + 24 * sin(a))
        if abs(a + P2 - 2 * pi) < .55 or abs(a - P2) < .3: continue
        for y in range(30, 50):
            r = 1.6 if y < 32 or y > 45 else 1.0; m = disc(x, z, r) & hall; fillm(m & (A[:, y - Y0, :] < 2), y, y, 'mossy_stone_bricks' if (y + i) % 5 else 'polished_deepslate')
        for q in range(15 * 9):                                    # one unbroken serpent, two thick, from the floor to its open jaws
            y = 30 + q / 9; b_ = a + pi - (44.5 - y) * .44
            for r_ in (1.9, 2.7) if q > 20 else (1.9,):
                X, Z = round(x + r_ * cos(b_)), round(z + r_ * sin(b_)); Y = int(y); put(X, Y, Z, 'prismarine_bricks' if (Y * 3 + q // 5) % 7 == 0 else 'dark_prismarine') if get(X, Y, Z) != 'mossy_stone_bricks' else None
        hx, hz = round(x - 3 * cos(a)), round(z - 3 * sin(a)); box(min(x, hx), 45, min(z, hz), max(x, hx), 45, max(z, hz), 'dark_prismarine') if abs(cos(a)) > .92 or abs(sin(a)) > .92 else box(hx, 45, hz, hx + 1, 45, hz + 1, 'dark_prismarine'); prop(round(x - 4 * cos(a)), 45, round(z - 4 * sin(a)), 'serpent_head', min(DIRS, key=lambda k: DIRS[k][0] * cos(a) + DIRS[k][1] * sin(a)))
        for j, (dx, dz) in enumerate(((2, 0), (-2, 0), (0, 2), (0, -2))):
            if empty(x + dx, 30, z + dz) and noise(5, i, j) > .35: put(x + dx, 30, z + dz, 'mossy_cobblestone')
        pass
    pipes = []
    for i in range(6):                                          # six flood gates, five wide
        a = (-22.5, 22.5, 45, 135, 157.5, 202.5)[i] * pi / 180; x, z = 29 * cos(a), -20 + 29 * sin(a); dx, dz = GX - 0, GZ + 20; al, pe = dx * cos(a) + dz * sin(a), -dx * sin(a) + dz * cos(a)
        for y in range(30, 36):
            w = 2.4 if y < 34 else 2.4 - (y - 33) * .8; mm = (al > 27) & (al < 34) & (np.abs(pe) <= w); fillm(mm & (al < 33), y, y, 'air'); fillm((al > 27.5) & (al < 29.2) & (np.abs(pe) > w) & (np.abs(pe) <= w + 1.2), y, y, 'tuff_bricks'); fillm(mm & (al >= 33), y, y, 'black_concrete')
        fillm((al > 27) & (al < 34) & (np.abs(pe) <= 2.4), 29, 29, 'tuff_bricks'); pipes.append((round(26 * cos(a)), 30, round(-20 + 26 * sin(a))))
    pools = []
    for sx in (-1, 1):
        for z in (-32, -8):
            x = sx * 12; box(x - 3, 29, z - 3, x + 3, 29, z + 3, 'polished_deepslate'); box(x - 2, 28, z - 2, x + 2, 28, z + 2, 'black_concrete'); box(x - 2, 29, z - 2, x + 2, 29, z + 2, 'water[level=0]'); pools.append((x, 29, z))
    # the great stone face, twenty high; the mouth is a gate
    for x in range(-11, 12):
        for y in range(30, 52):
            q = ((x / 10.0) ** 2 + ((y - 41) / 10.6) ** 2)
            if q > 1: continue
            dep = int(round(5 * (1 - q) ** .5)); zz = -46
            for k in range(-3, dep + 1): put(x, y, zz + k, ('andesite', 'stone', 'polished_andesite')[int(float(noise(71, x // 2, y // 2, k)) * 3)])
    def face_front(x, y): return max([k for k in range(-49, -38) if get(x, y, k) in ('andesite', 'stone', 'polished_andesite')] or [-46])
    for x in range(-9, 10):                                      # deep eyes under a heavy brow, long nose, hollow cheeks
        for y in range(30, 52):
            f = face_front(x, y); ax = abs(x)
            if y in (43, 44) and 2 <= ax <= 5: put(x, y, f, 'black_concrete'); put(x, y, f - 1, 'verdant_froglight[axis=y]' if y == 43 and ax == 4 else 'black_concrete')
            if y == 46 - (ax > 5) and 1 <= ax <= 7: put(x, y, f + 1, 'stone_bricks'); put(x, y - 1 + (ax < 3), f + 1, 'cobblestone')
            if ax <= (1 if y < 41 else 0) and 38 <= y <= 46: put(x, y, f + 1, 'polished_andesite'); (put(x, y, f + 2, 'polished_andesite') if y < 41 else None)
            if ax in (6, 7) and 37 <= y <= 40: put(x, y, f, 'deepslate_tiles')
    for x in range(-3, 4):                                       # the mouth: a gate that is always open a little too far
        for y in range(30, 35):
            if abs(x) + max(0, y - 32) <= 4:
                for k in range(-49, -39): put(x, y, k, 'air')
                put(x, y, -49, 'black_concrete')
    for x in range(-10, 11):                                     # beard and moustache in stone strands, falling to the floor on both sides of the mouth
        ax = abs(x)
        for y in range(30, 38):
            if ax < 4 and y < 36 or y > 37 - max(0, ax - 7) or (ax < 4 and y == 36 and ax > 2): continue
            for q in range(1, 2 + (x % 3 == 0) + (y < 33)): put(x, y, -41 + q - max(0, ax - 6), ('tuff', 'andesite', 'cobblestone')[(x + (y + int(noise(72, x) * 4)) // 4) % 3])
    for x in range(-11, 12):                                     # hair over the forehead
        for y in range(46, 54):
            if (x / 11.5) ** 2 + ((y - 41) / 12.4) ** 2 <= 1 and (abs(x) > 6 or y > 50): put(x, y, face_front(x, y) + 1 if abs(x) < 9 else -45, 'cobblestone' if (x + y) % 3 else 'tuff')
    # one shaft of green light
    fillm(disc(0, -20, 2), 54, 59, 'air'); fillm(disc(0, -20, 2), 59, 59, 'verdant_froglight[axis=y]'); fillm(disc(0, -20, 2), 56, 56, 'lime_stained_glass')
    # a second one falls on the face: a slit in the vault in front of it, and light all the way down its forehead, nose and beard
    for x in range(-3, 4):
        for z in (-38, -37):
            for y in range(50, 60):
                if not empty(x, y, z): put(x, y, z, 'air')
            put(x, 59, z, 'verdant_froglight[axis=y]'); put(x, 57, z, 'lime_stained_glass')
    for x, y, z, v in ((0, 54, -38, 15), (0, 49, -37, 15), (-5, 47, -38, 14), (5, 47, -38, 14), (0, 43, -37, 15), (-6, 41, -38, 13), (6, 41, -38, 13), (0, 37, -36, 14), (-6, 35, -36, 12), (6, 35, -36, 12)): put(x, y, z, f'light[level={v},waterlogged=false]') if empty(x, y, z) else None
    for x in range(-24, 25, 6):                                  # a dim light in the whole hall, so that the serpents stand out from the dark behind them
        for z in range(-44, 5, 6):
            for y, v in ((34, 12), (42, 11)):
                if x * x + (z + 20) ** 2 < 26 ** 2 and empty(x, y, z): put(x, y, z, f'light[level={v},waterlogged=false]')
    for sx in (-1, 1):                                           # the four pools glow from below, and so do the corners of their rims
        for z in (-32, -8):
            x = sx * 12; put(x, 28, z, 'verdant_froglight[axis=y]'); [put(x + a_ * 2, 28, z + b_ * 2, 'sea_lantern') for a_ in (-1, 1) for b_ in (-1, 1)]; [put(x + a_ * 3, 29, z + b_ * 3, 'verdant_froglight[axis=y]') for a_ in (-1, 1) for b_ in (-1, 1)]
    for i in range(0, 16, 3): a = i / 16 * 2 * pi; x, z = round(27.6 * cos(a)), round(-20 + 27.6 * sin(a)); (put(x, 37, z, 'verdant_froglight[axis=y]'), put(x, 38, z, 'mossy_stone_bricks')) if z > -40 else None
    for s in (-1, 1):                                             # long channels beside the way to the face, lit from below; stone slabs cross them
        for z in range(-37, 3):
            x = s * 7; put(x, 28, z, 'verdant_froglight[axis=y]' if z % 7 == 3 else 'black_concrete'); put(x, 29, z, 'water[level=0]' if z % 7 else 'polished_deepslate')
            for q in (-1, 1): put(x + q, 29, z, 'polished_deepslate')
    for x, z, v in ((-17, -27, 0), (15, -14, 1), (-9, 1, 2), (19, -30, 0), (4, -36, 1), (-20, -12, 2), (10, -25, 0)): prop(x, 30, z, 'bone_pile', 'north', v) if empty(x, 30, z) else None
    for i in range(7): x, z = 11 + i, -3 + round(1.4 * sin(i * .9)); prop(x, 30, z, 'shed_skin', 'east', i % 2) if empty(x, 30, z) else None
    # the hall of shells: long gallery from the drowned stair, east and south of the hall
    def gal(x0, z0, x1, z1, h=8):
        box(x0 - 1, 29, z0 - 1, x1 + 1, 30 + h, z1 + 1, 'deepslate_tiles')
        GAL.append((x0, z0, x1, z1, h))
    GAL = []; gal(24, -50, 38, -46, 6); gal(32, -46, 38, 14); gal(-3, 10, 38, 17)
    for g in GAL: carve(g[0], 30, g[1], g[2], 29 + g[4], g[3]); slabfloor(g[0], g[1], g[2], g[3], 29, 'deepslate_tiles', 'mossy_stone_bricks', 2)
    carve(-2, 30, 5, 2, 34, 10); box(-2, 29, 5, 2, 29, 10, 'polished_deepslate')
    pass
    for z in range(-42, 12, 8):                                  # stone serpents rear up along both sides
        for x, s in ((33, 1), (37, -1)):
            for j, (dx, k) in enumerate(((0, 'mossy_stone_bricks'), (0, 'deepslate_tiles'), (0, 'mossy_stone_bricks'), (s, 'deepslate_tiles'))): put(x + dx if j == 3 else x, 30 + j, z, k)
            if (z + 42) % 16 == 0: put(x, 30, z, 'verdant_froglight[axis=y]'); put(x + 2 * s, 34, z, 'light[level=13,waterlogged=false]')     # every second pair is lit from its foot
            put(x, 33, z, 'mossy_stone_bricks'); put(x + s, 33, z, stairs('mossy_stone_brick', 'west' if s > 0 else 'east')) ; prop(x, 34, z, 'serpent_head', 'east' if s > 0 else 'west')
    for x in range(2, 32, 7):
        for z, s in ((11, 1), (16, -1)): box(x, 30, z, x, 36, z, 'mossy_stone_bricks'); put(x, 34, z, 'verdant_froglight[axis=y]' if x % 2 else 'chiseled_tuff')
    return pipes, pools
PIPES, POOLS = under()
# link between the drowned stair and the gallery: the floor of the well is one higher
door_r(SX, SZ, 0, 3, 8, 3, 31, 4, 'air'); carve(25, 30, -49, 27, 34, -47)
for z in range(-49, -46): put(25, 30, z, stairs('prismarine_brick', 'west')); put(25, 29, z, 'dark_prismarine'); put(24, 30, z, 'dark_prismarine')

exec(open(HERE / 'inside.py', encoding='utf-8').read())
exec(open(HERE / 'outside.py', encoding='utf-8').read())
exec(open(HERE / 'marks.py', encoding='utf-8').read())
exec(open(HERE / 'routes.py', encoding='utf-8').read())
exec(open(HERE / 'dressing.py', encoding='utf-8').read())
exec(open(HERE / 'finishing.py', encoding='utf-8').read())
exec(open(HERE / 'mend.py', encoding='utf-8').read())
standins(); pictures(); glazing(); curtains(); calm()
exec(open(HERE / 'finale.py', encoding='utf-8').read())
from light import fill_dark
weather(); finish(); fill_dark(); slim()
if len(sys.argv) > 1: snapshot(sys.argv[1])
if '--export' in sys.argv: export('castle')
