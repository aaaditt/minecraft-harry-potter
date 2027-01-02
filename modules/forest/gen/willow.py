"""The Whomping Willow: model, texture and animations. Nine branches; branch i points at 40 * i + 10 degrees (east = 0, south = 90)."""
import math, random
from PIL import Image
from geo import Model, save_anims, A
N, SEG = 9, (60, 58, 52, 42)
ANGLE = [40 * i + 10 for i in range(N)]
REST = (-60, 32, 44, 42)                          # joint bend of a resting branch, in degrees; plus is down
WEIGHT = [21, 13, 9, 13, 21, 9, 13, 21, 9]         # three heavy branches, three middle ones, three thin ones
CROOK = [(0, 0, 0, 0), (0, 14, -22, 8), (0, -16, 24, -8), (0, 10, -15, 5), (0, 0, 0, 0), (0, 18, -26, 8), (0, -10, 14, -4), (0, 0, 0, 0), (0, 12, -18, 6)]     # elbows to the side; the fist stays in line
DOWN = (54, -5, -27, -20)                         # the same joints when the branch lies on the ground; ground() settles the first one

def rgb(h, a=255): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
def texture():
    """0..127: bark, grain upright. 128..255 x 0..127: bark, grain along x. Below: rings, knuckles, leaf strands."""
    r = random.Random(12); im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); T = ['26241F', '3B3834', '5B5750', '716C63', '8B8578']
    g = [[0] * 128 for _ in range(128)]
    ridge = [r.choice((0, 1, 1, 2, 2, 3)) for _ in range(128)]
    for y in range(128):
        for x in range(128):
            s = int(1.7 * math.sin(y * 2 * math.pi / 64 + x * .3) + 1.2 * math.sin(y * 2 * math.pi / 32 + 1)); c = ridge[(x + s) % 128]; n = ridge[(x + s + 1) % 128]
            if c > n and c >= 2: c += 1                       # light catches one side of each ridge
            if c == 0 and (y * 7 + x * 3) % 29 < 3: c = 1
            g[y][x] = min(4, c)
    for _ in range(46):                                      # scars and lichen
        x, y, h = r.randrange(124), r.randrange(118), r.randint(2, 6)
        for k in range(h): g[y + k][x + k % 2] = 0; g[y + k][x + 1 + k % 2] = 4
    for y in range(128):
        for x in range(128): im.putpixel((x, y), rgb(T[g[y][x]])); im.putpixel((128 + y, x), rgb(T[g[y][x]]))
    for _ in range(60):
        x, y = r.randrange(122), r.randrange(122); c = r.choice(['6E7A45', '7C8A4A', '5C683A'])
        for a in range(r.randint(2, 5)):
            for b in range(r.randint(1, 3)):
                if r.random() < .8: im.putpixel((x + a, y + b), rgb(c)); im.putpixel((128 + y + b, x + a), rgb(c))
    for y in range(32):                                      # cut end: rings (0..31, 128..159)
        for x in range(32): d = math.hypot(x - 15.5, y - 15.5); im.putpixel((x, 128 + y), rgb(T[1] if d > 14 else ['A08C6C', '8A7556', 'B39E7C'][int(d * .9 + .4 * math.sin(3 * math.atan2(y - 15, x - 15))) % 3]))
    for y in range(64):                                      # knuckles (32..95, 128..191): scuffed, pale on the ridges
        for x in range(64):
            v = math.sin(x * .55 + 2 * math.sin(y * .21)) + math.sin(y * .47 + 1.5 * math.sin(x * .3)); c = 0 if v < -1.2 else 1 if v < -.4 else 2 if v < .5 else 3 if v < 1.2 else 4; im.putpixel((32 + x, 128 + y), rgb((T + ['A79F8E'])[c + (1 if c > 1 and r.random() < .12 else 0)]))
    L = ['4E5F2C', '65793A', '7C8A4A', '9AA85C', 'B5BE74']
    for s in range(8):                                       # strands of narrow leaves (96..223 x 128..191), each 16 wide, 64 long
        X = 96 + 16 * s; n = r.choice((48, 56, 63))
        for y in range(n):
            x = X + 7 + int(1.5 * math.sin(y * .13 + s)); im.putpixel((x, 128 + y), rgb('5B4E30'))
            if y % 5 == s % 3 and y > 2:
                for q in (-1, 1):
                    for k in range(1, r.randint(4, 6)):
                        a, b = x + q * k, 128 + y + k
                        if X <= a < X + 16 and b < 128 + 64: im.putpixel((a, b), rgb(L[min(4, max(0, 4 - k + r.randint(-1, 1)))])); 
                        if X <= a < X + 16 and b + 1 < 128 + 64 and k < 4: im.putpixel((a, b + 1), rgb(L[max(0, 3 - k)]))
    for y in range(192, 224):                                # single leaves (0..31, 192..223)
        for x in range(32): im.putpixel((x, y), rgb(L[(1, 2, 3, 2)[(x // 2 + y // 5) % 4] if x % 8 else 1]))
    p = A / 'textures/entity/whomping_willow.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, optimize=True); return im

def build():
    r = random.Random(3); m = Model('whomping_willow', (256, 256))
    def bark(grain):
        def f(face, w, h):
            if grain == 'y' and face in ('up', 'down') or grain == 'x' and face in ('east', 'west'): return (0, 128, min(32, w), min(32, h))
            return (r.uniform(0, 127 - min(w, 126)) + (128 if grain == 'x' else 0), r.uniform(0, 127 - min(h, 126)))
        return f
    knuck = lambda face, w, h: (32 + r.uniform(0, 63 - min(w, 62)), 128 + r.uniform(0, 63 - min(h, 62)))
    def strand(bone, x, y, z, n, turn, bend=0, hang=None, near=False):
        """Hangs from its own bone; WillowRenderer keeps those bones upright. bend: how far the resting branch leans there. near: with leaves of its own shape, for the ones a player walks past."""
        s = r.randrange(8); h = n; bone = m.bone(hang[0], bone, (x, y, z), (0, 0, -bend)) if hang else bone; bend = 0 if hang else bend
        g = r.uniform(-1, 1); m.cube(bone, (x - .8, y - h * .55, z - .8), (1.6, h * .55, 1.6), {f: (100 + 16 * s, 130, 1.6, h * .5) for f in ('north', 'south', 'east', 'west')}, (0, turn, 0), (x, y, z)); m.cube(bone, (x - .5 + g, y - h, z - .5), (1, h * .47, 1), {f: (100 + 16 * s, 130, 1, h * .4) for f in ('north', 'south', 'east', 'west')}, (0, turn, 0), (x, y, z))
        if near:
            for k in range(8):
                a = k * 137.5; u = math.radians(a); d = 2.6; Y = y - h * (.2 + .76 * k / 8); m.cube(bone, (x + math.cos(u) * d - 1, Y - 6.5, z + math.sin(u) * d - .4), (2.2, 7, .9), {f: (4 + (k % 3) * 8, 196 + (k % 2) * 10, 2.2, 7) for f in ('north', 'south', 'east', 'west', 'up', 'down')}, (0, -a + 90, r.uniform(16, 30)))
            return
        for k in (0, 90): m.cube(bone, (x - 8, y - h, z), (16, h, 0), {'north': (96 + 16 * s, 128, 16, h), 'south': (96 + 16 * s, 128, 16, h)}, (0, turn + k, -bend), (x, y, z))
    def limb(bone, p, q, w0, w1=None, tex=None, roll=0, over=.12):
        """A bar from p to q, given in the model's own axes; turned by bones' rules: x, then y, then z."""
        d = [b - a for a, b in zip(p, q)]; L = math.sqrt(sum(c * c for c in d)); ry = math.degrees(math.asin(max(-1, min(1, -d[2] / L)))); rz = -math.degrees(math.atan2(d[1], d[0])); c = [(a + b) / 2 for a, b in zip(p, q)]; w1 = w1 or w0; l = L * (1 + 2 * over)
        m.cube(bone, (c[0] - l / 2, c[1] - w1 / 2, c[2] - w0 / 2), (l, w1, w0), tex or bark('x'), (roll, ry, rz), c)
    def root(a, pts, w0, w1, twist=0.):
        """A root from the trunk into the soil. pts: (distance, height) in blocks; a: degrees as seen from above, east 0, south 90."""
        q = None
        for i, (d, h) in enumerate(pts):
            t = i / (len(pts) - 1); b = math.radians(a + twist * math.sin(t * 4.5)); p = (math.cos(b) * d * 16, h * 16, math.sin(b) * d * 16 * -1)
            if q: w = w0 + (w1 - w0) * t; limb('root', q, p, w, w * .92, roll=r.uniform(-20, 20)); limb('root', q, p, w * .8, w * 1.12, roll=45 + r.uniform(-9, 9)); (m.cube('root', [c - w * .55 for c in q], [w * 1.1] * 3, knuck, (r.uniform(0, 45), r.uniform(0, 45), 0)) if i > 1 else None)
            q = p
    m.bone('root', None, (0, 0, 0)); prev = 'root'; y = 0
    for a, h, l in ((-149, 3.4, 1.05), (-109, 2.8, .9), (-63, 3.5, 1.1), (-20, 2.9, .95), (17, 2.6, .85), (157, 3.3, 1.)):
        root(a, [(1.2, h + .8), (2.1, h * .82), (3.0 * l, h * .56), (4.1 * l, h * .34 + .25), (5.3 * l, .62), (6.6 * l, .1), (7.4 * l, -.7)], 26, 9, r.choice((-1, 1)) * r.uniform(7, 13))
    root(45, [(1.2, 3.1), (2.2, 2.2), (3.2, 1.15), (4.2, .45), (5.1, .3), (6.0, -.5)], 24, 10, 4)                                  # carries the knot; ends below it
    w2 = lambda *p: [(x * 16, h * 16, -z * 16) for x, h, z in p]
    for pts, a, b in ((w2((-1.2, 4, .8), (-2.2, 3.4, 2.4), (-2.6, 2.4, 4.2), (-2.4, 1.3, 6), (-2.5, .7, 7.8), (-3.1, .1, 9.4), (-3.9, -.6, 10.4)), 23, 9), (w2((1.2, 3.8, .8), (1.9, 3.5, 2), (2.2, 3.1, 2.9), (2.25, 3.2, 4.4), (2.2, 2.2, 5.9), (2.3, 1, 7.3), (2.9, .1, 8.8), (3.7, -.6, 9.8)), 19, 8),
                      (w2((-2.5, 2.6, 4), (-1.2, 3.5, 4.5), (.4, 3.75, 4.6), (2.2, 3.2, 4.4)), 13, 10), (w2((-2.4, 1.9, 5.2), (-1.3, 3.2, 5.7), (.2, 3.5, 5.9), (1.4, 3.3, 5.5), (2.2, 2.4, 5.6)), 9, 6)):       # two roots arch over the way down
        for i, (p, q) in enumerate(zip(pts, pts[1:])): w = a + (b - a) * i / (len(pts) - 2); limb('root', p, q, w, w * .92, roll=r.uniform(-20, 20)); limb('root', p, q, w * .78, w * 1.1, roll=45)
    for i in range(9): x = r.uniform(-1.4, 1.5) * 16; z = -r.choice((4.4, 4.7, 5.6)) * 16; h = r.uniform(12, 30); m.cube('root', (x - 1, 54 - h, z - 1), (2, h, 2), bark('y'), (r.uniform(-9, 9), 0, r.uniform(-9, 9)))      # root ends hang into the dark
    rad = lambda t: 42 - 13 * math.sin(min(1, t * 1.15) * math.pi * .72) + (9 if t > .8 else 0) + 10 * max(0, 1 - t * 5)
    for s in range(5):
        b = m.bone(f'trunk{s + 1}', prev, (0, y, 0)); prev = b
        for k in range(3):
            t = (s * 3 + k) / 14; R = rad(t); ox, oz = 5.5 * math.sin(t * 6), 5 * math.cos(t * 5) - 5; h = 9.6
            for a, q in ((0, 1.), (45, .97), (22, .8)): m.cube(b, (ox - R * q * .92, y + k * 8.4, oz - R * q * .92 * .82), (R * q * 1.84, h + r.uniform(0, 4), R * q * 1.84 * .82), bark('y'), (r.uniform(-4, 4), a + t * 70 + r.uniform(-6, 6), r.uniform(-4, 4)))
        for _ in range(3): a = r.uniform(0, 6.28); R = rad((s * 3 + 1) / 14); m.cube(b, (math.cos(a) * R - 5, y + r.uniform(2, 14), math.sin(a) * R * .85 - 5), (10, r.uniform(7, 12), 10), knuck, (r.uniform(-20, 20), r.uniform(0, 90), r.uniform(-20, 20)))
        y += 25.2
    for a, h, L in ((200, 78, 26), (300, 62, 20)): b = math.radians(a); p = (math.cos(b) * 30, h, -math.sin(b) * 26); q = (math.cos(b) * (30 + L), h + 9, -math.sin(b) * (26 + L)); limb('trunk4', p, q, 17); limb('trunk4', p, q, 13, roll=45); m.cube('trunk4', [c - 7 for c in q], (14, 14, 14), knuck, (30, 20, 40))       # sawn and torn off
    for a, h in ((95, 70), (250, 96), (20, 50)):                                                   # long scars, pale inside
        b = math.radians(a); R = rad(h / 126) * .93; x, z = math.cos(b) * R, -math.sin(b) * R * .85
        for k in range(4): m.cube('trunk3', (x - 2 + k * 1.2 - 2, h - 13 + k * 5, z - 2), (4, 9, 4), {f: (4 + k * 6, 134 + k, 4, 9) for f in ('north', 'south', 'east', 'west')}, (0, a, 12))
    limb('trunk4', (10, 84, -30), (22, 97, -52), 2.6, tex=lambda f, w, h: (6, 134)); limb('trunk4', (22, 97, -52), (24, 101, -56), 1.6, tex=lambda f, w, h: (6, 140))                       # the splinter of somebody's broom
    crown = m.bone('crown', prev, (0, 128, 0))                                                    # a clenched head, cut back many times
    wood = lambda f, w, h: (6, 134); limb(crown, (-16, 196, 40), (30, 214, 24), 3, tex=wood); limb(crown, (-16, 196, 40), (-27, 192, 44), 6, tex=wood)      # a whole broom, caught high up between the withies
    for k in range(7): limb(crown, (-25, 192.5, 43.5), (-44 - k % 3 * 3, 186 + (k * 5 % 7) * 1.6 - 3, 50 + (k * 3 % 7) * 1.4 - 4), 2.4, tex=lambda f, w, h: (4 + k * 3, 134))
    for i in range(14): a = i * 2.4; R = 10 + 14 * (i % 3) / 2; s = r.uniform(21, 31); m.cube(crown, (math.cos(a) * R - s / 2, 136 + r.uniform(0, 26), math.sin(a) * R - s / 2), (s, s * r.uniform(.8, 1.1), s), knuck if i % 2 else bark('y'), (r.uniform(-25, 25), r.uniform(0, 90), r.uniform(-25, 25)))
    m.cube(crown, (-23, 130, -22), (46, 42, 44), bark('y'), (4, 38, -5)); m.cube(crown, (-17, 130, -20), (34, 44, 34), bark('y'), (-5, 80, 4))
    for i in range(13): a = i * 2.4; R = 17 + 8 * (i % 3) / 2; s = r.uniform(19, 28); m.cube(crown, (math.cos(a) * R - s / 2, 112 + r.uniform(0, 16), math.sin(a) * R - s / 2), (s, s * r.uniform(.75, 1), s), knuck if i % 2 else bark('y'), (r.uniform(-25, 25), r.uniform(0, 90), r.uniform(-25, 25)))
    m.cube(crown, (-20, 114, -20), (40, 22, 40), bark('y'), (0, 20, 0))
    for i in range(16):                                                                           # upright poles, the older ones thick
        a = i * 2.4 + .7; R = 7 + 17 * ((i * 7) % 16) / 16; h = r.uniform(92, 122) if i % 3 == 0 else r.uniform(56, 88); w = m.bone(f'withy{i}', crown, (math.cos(a) * R, 158, math.sin(a) * R), (math.sin(a) * R * .85 * -1, 0, math.cos(a) * R * .85)); t = 10.5 if i % 3 == 0 else 6.6
        x, z = math.cos(a) * R, math.sin(a) * R; m.cube(w, (x - t / 2, 154, z - t / 2), (t, h * .5, t), bark('y'), (0, 20, 0)); m.cube(w, (x - t * .36, 152 + h * .46, z - t * .36), (t * .72, h * .34, t * .72), bark('y'), (0, 50, 0)); m.cube(w, (x - t * .22, 152 + h * .76, z - t * .22), (t * .44, h * .26, t * .44), bark('y')); m.cube(w, (x - t * .8, 150 + h * .44, z - t * .8), (t * 1.6, t * 1.5, t * 1.6), knuck, (15, 30, 10))
        for k in (.5, .78): strand(w, x, 152 + h * k + 3, z, r.uniform(22, 38), r.uniform(0, 90), hang=(f'hang_w{i}_{int(k * 10)}', x))
    for i in range(N):
        a = math.radians(ANGLE[i]); hx, hz = math.cos(a) * 20, -math.sin(a) * 20; hy = 108 + (i * 4 % 9) * 2.6          # json z is minus world z
        q = m.bone(f'aim{i}', crown, (hx, hy, hz), (0, ANGLE[i], 0)); q = m.bone(f'yaw{i}', q, (hx, hy, hz)); x = hx; th = WEIGHT[i]; e = th * 1.3; crook = CROOK[i]
        m.cube(q, (hx - e / 2, hy - e / 2, hz - e / 2), (e, e, e), knuck, (20, 30, 15))
        for s, L in enumerate(SEG):
            q = m.bone(f'b{i}_{s}', q, (x, hy, hz), (0, crook[s], REST[s])); t0 = th * (1 - .17 * s)
            for k in range(3):
                l = L / 3; t = t0 * (1 - .055 * k); oy, oz = r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2)
                m.cube(q, (x + k * l - 1.5, hy - t / 2 + oy, hz - t / 2 + oz), (l + 3, t, t), bark('x'), (r.choice((0, 45, 22)) + r.uniform(-8, 8), r.uniform(-4, 4), r.uniform(-4, 4)))
            m.cube(q, (x - t0 * .45, hy - t0 * .62, hz - t0 * .62), (t0 * 1.15, t0 * 1.24, t0 * 1.24), knuck, (r.uniform(0, 45), 0, 0))
            if s:
                for k in range(4 if s < 3 else 3): px = x + L * (k + r.uniform(.1, .9)) / (4 if s < 3 else 3); strand(q, px, hy - t0 * .2, hz + r.uniform(-4, 4), r.uniform(30, 52) if s < 3 else r.uniform(22, 38), r.uniform(0, 90), sum(REST[:s + 1]), (f'hang_b{i}_{s}_{k}', px), s == 3)
                a1 = r.uniform(-60, 60); px = x + L * .5; m.cube(q, (px, hy, hz - 1.5), (20, 3, 3), bark('x'), (0, a1, r.uniform(-40, -10)), (px, hy, hz))
            x += L
        g = th / 15; f = m.bone(f'fist{i}', q, (x, hy, hz)); m.cube(f, (x - 4, hy - 8.5 * g, hz - 9.5 * g), (15, 17 * g, 19 * g), knuck, (6, 4, 3)); m.cube(f, (x - 7, hy - 7 * g, hz - 7 * g), (8, 14 * g, 14 * g), bark('x'), (45, 0, 0))      # palm
        for k in range(4):                                                                        # four knuckles, and fingers that close before a blow
            z0 = hz + (k - 1.5) * 5.6 * g; y0 = hy + (5.5 - abs(k - 1.5) * 1.6) * g; m.cube(f, (x + 5, y0 - 4.5 * g, z0 - 3.2 * g), (9.5 * g, 9 * g, 6.4 * g), knuck, (r.uniform(-8, 8), (k - 1.5) * -7, 8))
            c = m.bone(f'claw{i}_{k}', f, (x + 12 * g, y0, z0), (0, (k - 1.5) * -12, 0)); m.cube(c, (x + 11 * g, y0 - 2 * g, z0 - 2 * g), (12, 4 * g, 4 * g), bark('x'), (r.uniform(0, 45), 0, 24), (x + 12 * g, y0, z0)); m.cube(c, (x + 21, y0 - 7 * g, z0 - 1.3 * g), (9, 2.6 * g, 2.6 * g), bark('x'), (0, 0, 62), (x + 22, y0 - 5 * g, z0))
        for k in range(2): strand(f, x + 2 + k * 6, hy - 6, hz + (k * 8 - 4), r.uniform(16, 26), r.uniform(0, 90), sum(REST), (f'hang_f{i}_{k}', x), True)
    b = math.radians(70); p = [(math.cos(b) * 26, 128, -math.sin(b) * 26), (math.cos(b) * 58, 146, -math.sin(b) * 58), (math.cos(b) * 74, 168, -math.sin(b) * 66)]          # the stump of a tenth branch, split at the end
    for u, v, w in ((p[0], p[1], 15), (p[1], p[2], 12)): limb(crown, u, v, w, roll=10); limb(crown, u, v, w * .85, roll=52)
    for k in range(4): limb(crown, p[2], (p[2][0] + (k - 1.5) * 4, p[2][1] + 12 + k % 2 * 8, p[2][2] - k % 3 * 4), 3.6, tex=lambda f, w, h: (4 + k * 5, 134))
    return m

def ground(m, i, joints, want):
    """Bends the first joint until the fist of branch i is `want` pixels above the ground, crown lean included."""
    from geo import pose
    lo, hi = joints[0] - 30, joints[0] + 30; cubes = {b: len(m.bones[b]['cubes']) for b in m.order}; at = 0
    for b in m.order:
        n = sum(len(c['uv']) for c in m.bones[b]['cubes'])
        if b == f'fist{i}': first, last = at, at + sum(len(c['uv']) for c in m.bones[b]['cubes'])
        at += n
    for _ in range(14):
        mid = (lo + hi) / 2; e = {f'b{i}_{s}': (0, 0, v - REST[s]) for s, v in enumerate((mid, *joints[1:]))}; e['crown'] = lean(i, 3) if want < 4 else (0, 0, 0)
        y = min(q[:, 1].min() for q, _ in pose(m, extra=e)[first:last]) * 16
        if y > want: lo = mid
        else: hi = mid
    return (round(mid, 1), *joints[1:])

def anims(m):
    out = {}; S = 'easeInOutSine'
    def wave(amp, ph, T, ax, n=4): return {T * k / n: tuple(amp * math.sin(2 * math.pi * k / n + ph) if i == ax else 0 for i in range(3)) + (S,) for k in range(n + 1)}
    def both(a, b): return {t: tuple(x + y for x, y in zip(a[t][:3], b[t][:3])) + (S,) for t in a}
    T = 8.; idle = {f'trunk{s + 1}': {'rotation': both(wave(.7, s * .5, T, 0), wave(.8, s * .5 + 1, T, 2))} for s in range(5)}
    for i in range(N):                                       # one loop per branch: its own controller plays it, so an attack blends in and out
        sway = {f'yaw{i}': {'rotation': wave(3.5, i * 1.3, T, 1)}}; out[f'sway{i}'] = {'loop': True, 'length': T, 'bones': sway}
        for s in range(4): sway[f'b{i}_{s}'] = {'rotation': wave(2.2 + 1.3 * s, i * 1.1 - s * .8, T, 2)}
        sway[f'fist{i}'] = {'rotation': wave(7, i * .9 - 3, T, 2)}
    for i in range(16): idle[f'withy{i}'] = {'rotation': both(wave(3.5, i * 2.1, T, 0), wave(4, i * 1.7, T, 2))}
    out['idle'] = {'loop': True, 'length': T, 'bones': idle}
    # everything hangs: the knot has been pressed
    out['frozen'] = {'loop': True, 'length': 1., 'bones': {'crown': {'rotation': {0.: (3, 0, 0)}}}}
    for i in range(N): out[f'droop{i}'] = {'loop': True, 'length': 1., 'bones': {f'b{i}_{s}': {'rotation': {0.: (0, 0, v)}} for s, v in enumerate((14, 6, 4, 2))}}
    d = lambda pose: [p - q for p, q in zip(pose, REST)]
    for i in range(N):
        up, down = d((-88, -28, -20, -24)), d(ground(m, i, DOWN, 0))
        b = {f'b{i}_{s}': {'rotation': {0.: (0, 0, 0), .6 + .04 * s: (0, 0, up[s], 'easeOutCubic'), .84: (0, 0, up[s] - 4), 1.: (0, 0, down[s], 'easeInQuad'), 1.12: (0, 0, down[s] + (-3 if s < 2 else 2), 'easeOutQuad'), 1.25: (0, 0, down[s], S), 3.: (0, 0, down[s]), 3.9: (0, 0, 0, S)}} for s in range(4)}
        b[f'fist{i}'] = {'rotation': {0.: (0, 0, 0), .84: (0, 0, -38, 'easeOutCubic'), 1.: (0, 0, 8, 'easeInQuad'), 3.: (0, 0, 4), 3.9: (0, 0, 0, S)}}
        for k in range(4): b[f'claw{i}_{k}'] = {'rotation': {0.: (0, 0, 0), .5: (0, 0, -18, 'easeOutCubic'), .84: (0, 0, 74, 'easeInOutCubic'), 1.: (0, 0, 66), 3.: (0, 0, 50), 3.6: (0, 0, -14, S), 3.9: (0, 0, 0, S)}}
        b[f'yaw{i}'] = {'rotation': {0.: (0, 0, 0), 3.9: (0, 0, 0)}}; b['crown'] = {'rotation': {0.: (0, 0, 0), .84: lean(i, -5) + ('easeOutCubic',), 1.: lean(i, 3) + ('easeInQuad',), 3.: lean(i, 3), 3.9: (0, 0, 0, S)}}
        out[f'slam{i}'] = {'length': 3.9, 'bones': b}
        low = d(ground(m, i, (50, -7, -24, -17), 5)); b = {f'b{i}_{s}': {'rotation': {0.: (0, 0, 0), .75: (0, 0, low[s] - (6 if s == 0 else 0), 'easeInOutCubic'), .9: (0, 0, low[s]), 1.3: (0, 0, low[s]), 2.2: (0, 0, 0, S)}} for s in range(4)}
        for s in range(1, 4): b[f'b{i}_{s}']['rotation'] = {t: (0, (-9 * s if .74 < t < .91 else 7 * s if 1.29 < t < 1.31 else 0)) + k[2:] for t, k in b[f'b{i}_{s}']['rotation'].items()}
        b[f'yaw{i}'] = {'rotation': {0.: (0, 0, 0), .75: (0, -80, 0, 'easeInOutCubic'), .9: (0, -80, 0), 1.3: (0, 80, 0, 'linear'), 1.45: (0, 88, 0, 'easeOutQuad'), 2.2: (0, 0, 0, S)}}
        out[f'sweep{i}'] = {'length': 2.2, 'bones': b}
        hi = d((-24, 8, 6, 4)); b = {f'b{i}_{s}': {'rotation': {0.: (0, 0, 0), .3: (0, 0, up[s], 'easeOutCubic'), .5: (0, 0, hi[s], 'easeInQuad'), .7: (0, 0, hi[s] + 6), 1.4: (0, 0, 0, S)}} for s in range(4)}
        out[f'swat{i}'] = {'length': 1.4, 'bones': b}
    sh = lambda amp, n, L, ax, k0=0: {round(L * k / n, 3): tuple((amp * (k / n) * (1 if (k + k0) % 2 else -1) if k < n else 0) if a == ax else 0 for a in range(3)) for k in range(n + 1)}
    b = {'trunk1': {'rotation': sh(1.6, 24, 1.2, 0)}, 'trunk3': {'rotation': sh(2.4, 24, 1.2, 2)}, 'crown': {'rotation': sh(3, 24, 1.2, 0, 1)}}
    for i in range(N): b[f'b{i}_0'] = {'rotation': {0.: (0, 0, 0), .9: (0, 0, -16, 'easeOutCubic'), 1.2: (0, 0, 14, 'easeInQuad'), 1.7: (0, 0, 0, S)}}; b[f'b{i}_2'] = {'rotation': sh(9, 24, 1.2, 2, i)}
    out['tremble'] = {'length': 1.7, 'bones': b}
    b = {'crown': {'rotation': sh(4, 12, .8, 2)}}
    for i in range(N): b[f'b{i}_2'] = {'rotation': sh(12, 12, .8, 2, i)}; b[f'fist{i}'] = {'rotation': sh(16, 12, .8, 0, i)}
    for i in range(16): b[f'withy{i}'] = {'rotation': sh(10, 12, .8, 2, i)}
    out['shiver'] = {'length': .8, 'bones': b}
    return out
def lean(i, deg): a = math.radians(ANGLE[i]); return (-deg * math.sin(a), 0, deg * math.cos(a))

def main(): texture(); m = build(); m.save((30, 18, 7)); a = anims(m); save_anims('whomping_willow', a); return m, a
if __name__ == '__main__': m, a = main(); print(len(m.order), 'bones', sum(len(b['cubes']) for b in m.bones.values()), 'cubes', len(a), 'animations')
