"""Where everything is: rings, paths, clearings, the brook, and the shape of the ground."""
import numpy as np
from world import X0, Z0, NX, NZ, GROUND, value_noise, spline, smooth

# name: (points, half width, lit). Lit paths carry the pale mushrooms: they are the safe way.
PATHS = {
    'main': ([(-164, 42), (-180, 36), (-192, 24), (-206, 20), (-222, 14), (-238, 8), (-260, 0)], 1.6, True),
    'walk': ([(-192, 24), (-195, 12), (-200, 0), (-214, -5), (-230, 3), (-242, -2), (-260, 0)], 1.4, True),
    'doe': ([(-192, 24), (-210, 35), (-228, 30), (-246, 40), (-264, 34), (-282, 46), (-300, 50)], 1.0, False),
    'thestral': ([(-260, 0), (-254, -20), (-240, -40)], 1.4, True),
    'bow': ([(-240, -40), (-220, -42), (-200, -30), (-196, -14), (-200, 0)], 1.2, True),
    'centaur': ([(-240, -40), (-248, -62), (-230, -90)], 1.4, True),
    'willow': ([(-230, -90), (-208, -104), (-186, -98), (-168, -92), (-150, -92), (-135, -100), (-128, -92)], 1.4, True),
    'hollow': ([(-260, 0), (-282, -14), (-298, -36), (-314, -50), (-330, -60)], 1.4, True),
    'nest': ([(-320, -54), (-332, -82), (-348, -108), (-350, -121)], 1.1, False),
    'north': ([(-350, -121), (-340, -127), (-337, -146), (-328, -156), (-310, -150), (-280, -132), (-254, -112), (-230, -90)], 1.2, True),
    'pool': ([(-260, 0), (-276, 16), (-288, 30), (-292, 46)], 1.4, True),
    'gate': ([(-292, 46), (-300, 53), (-322, 50), (-344, 34), (-352, 24)], 1.1, False),
    'hermit': ([(-300, 53), (-318, 68), (-330, 88), (-346, 114)], 1.1, False),
    'glade': ([(-292, 46), (-296, 64), (-280, 80)], 1.4, True),
    'car': ([(-272, 92), (-256, 84), (-236, 70), (-219, 62), (-204, 42), (-192, 24)], 1.4, True),
    'oak': ([(-219, 62), (-206, 88), (-198, 108), (-190, 124)], 1.2, True),
    'ring': ([(-190, 124), (-204, 142), (-228, 146), (-240, 150)], 1.2, True),
    'abbey': ([(-240, 150), (-262, 162), (-284, 155)], 1.2, True),
    'south': ([(-300, 155), (-322, 148), (-346, 122)], 1.1, False),
    'tower': ([(-230, -90), (-224, -120), (-210, -142), (-200, -152)], 1.2, True),
    'back': ([(-200, -152), (-182, -146), (-174, -122), (-168, -92)], 1.1, False),
    'edge': ([(-180, 36), (-174, 16), (-181, -6), (-173, -28), (-179, -50), (-185, -72), (-186, -98)], 1.1, False)}
BROOK = [(-262, -199), (-257, -170), (-268, -142), (-273, -106), (-262, -76), (-277, -50), (-279, -28), (-291, -12), (-300, 6), (-318, 8), (-338, 14), (-352, 18)]
# name: (x, z, radius without trees, open to the sky)
PLACES = {'clearing': (-260, 0, 18, True), 'centaur': (-230, -90, 15, True), 'glade': (-280, 90, 13, True), 'thestral': (-240, -40, 12, True), 'pool': (-300, 40, 12, True),
          'car': (-215, 60, 8, True), 'bow': (-201, -33, 7, False), 'hollow': (-330, -60, 8, False), 'aragog': (-354, -66, 17, False), 'nest': (-360, -140, 16, True), 'hermit': (-350, 120, 8, False),
          'oak': (-190, 130, 7, False), 'ring': (-240, 150, 12, False), 'abbey': (-300, 155, 15, True), 'tower': (-200, -160, 8, True), 'gate': (-360, 20, 11, True), 'willow': (-150, -120, 18, True), 'stand': (-135, -100, 9, True),
          'view': (-303, 20, 4, False), 'view2': (-313, 20, 3, False), 'view3': (-322, 21, 3, False)}

xs, zs = np.arange(X0, X0 + NX), np.arange(Z0, Z0 + NZ)
GX, GZ = np.meshgrid(xs, zs, indexing='ij')

def owned(x, z):
    """Our cells: x -380..-151 without Hagrid's plot, and the willow's ground in front of the castle lawn."""
    main = (x >= -380) & (x <= -151) & (z >= -200) & (z <= 200) & ~((x >= -170) & (z >= 35) & (z <= 85))
    return main | ((x >= -168) & (x <= -124) & (z >= -139) & (z <= -88))

def dist_field(pts, reach=20):
    d = np.full((NX, NZ), 99., np.float32)
    for px, pz in pts:
        a, b = int(px) - X0, int(pz) - Z0; i0, i1, k0, k1 = max(0, a - reach), min(NX, a + reach + 1), max(0, b - reach), min(NZ, b + reach + 1)
        if i0 < i1 and k0 < k1: d[i0:i1, k0:k1] = np.minimum(d[i0:i1, k0:k1], np.hypot(GX[i0:i1, k0:k1] + .5 - px, GZ[i0:i1, k0:k1] + .5 - pz))
    return d

class Layout:
    def __init__(self):
        self.lines = {n: spline(p[0]) for n, p in PATHS.items()}
        self.dp = {n: dist_field(l) - PATHS[n][1] for n, l in self.lines.items()}
        self.path = np.min(list(self.dp.values()), 0)                     # <= 0 on a path
        self.lit = np.min([d for n, d in self.dp.items() if PATHS[n][2]], 0)
        self.brook = dist_field(spline(BROOK))
        self.place = np.min([np.hypot(GX - x, GZ - z) - r for x, z, r, _ in PLACES.values()], 0)
        own = owned(GX, GZ); border = np.minimum.reduce([GX + 380, 200 - np.abs(GZ), np.where(GZ < -140, -151 - GX, 99), np.maximum(-151 - GX, 0)])
        hag = np.maximum(np.maximum(-170 - GX, GX + 125), np.maximum(35 - GZ, GZ - 85))
        n = .55 * value_noise(11, 38) + .3 * value_noise(12, 15) + .15 * value_noise(13, 6)
        deep = smooth(-190, -300, GX.astype(float))
        rise = (n * .9 + .42) * (5 + 4 * deep)
        mask = smooth(.5, 9, self.path) * smooth(0, 9, self.place) * smooth(1, 14, border) * smooth(0, 10, hag) * smooth(2.5, 8, self.brook) * own
        h = GROUND + np.clip(rise, 0, 10) * mask
        ax, az, ar, _ = PLACES['aragog']; h -= 5.99 * smooth(15.5, 7.5, np.hypot(GX - ax, GZ - az))
        gx, gz, _, _ = PLACES['gate']; h -= 3.2 * smooth(8.5, 5, np.hypot(GX - gx, GZ - gz) + value_noise(5, 5))
        h -= np.where(own, 3.0 * smooth(3.2, 1.0, self.brook + .5 * value_noise(6, 4)), 0)
        self.h = np.rint(h).astype(np.int16); self.own = own
        e = GX + 9 * value_noise(41, 14) + 4 * value_noise(42, 5)                         # the rings run into each other
        self.ring = np.where(e > -190, 0, np.where(e >= -280, 1, 2)); self.rim = -151 - GX - np.maximum(0, 9 * value_noise(43, 12) + 3)
        self.water = own & (self.h <= 62) & ((self.brook < 5) | (np.hypot(GX - gx, GZ - gz) < 10.5)) & (np.hypot(GX - ax, GZ - az) > 17)
