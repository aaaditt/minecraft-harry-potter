"""Paints the textures and sculpts the models of the forest's own blocks and items, all of them solid. All pictures and shapes are original. `python art.py sheet out.png` draws them."""
import math, random, shutil, sys
from PIL import Image
from kit3d import *
TAU = 2 * math.pi
def cs(a): return math.cos(math.radians(a)), math.sin(math.radians(a))

# ---------------------------------------------------------------- textures
def field(cols, seed, blob=3, grain=0, n=18):
    """Quiet surface in a few tones, tileable. The second tone is the common one. grain: how long the spots are drawn out downwards."""
    r = random.Random(seed); im = Image.new('RGBA', (16, 16), rgb(cols[1 % len(cols)]))
    for _ in range(n):
        x, y, c = r.randrange(16), r.randrange(16), rgb(r.choice(cols)); k = r.randint(1, blob)
        for i in range(max(1, k - (1 if grain else 0))):
            for j in range(max(1, k - 1) + (r.randint(1, grain) if grain else 0)): im.putpixel(((x + i) % 16, (y + j) % 16), c)
    return im
def save(im, name): p = A / f'textures/block/{name}.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, optimize=True)
def bands(rows, seed=1, jitter=.25):
    """rows: (first row, tone); from top to bottom, with ragged borders."""
    r = random.Random(seed); im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            q = y + (r.choice((-1, 1)) if r.random() < jitter else 0); c = [c for f, c in rows if f <= max(0, q)][-1]; im.putpixel((x, y), rgb(c))
    return im
def frond(im, x0, w, tones, rib, n0=0, step=2, seed=0, full=16):
    """A feathered leaf: row 0 is the foot, row `full` the tip. Gaps between the leaflets are clear."""
    r = random.Random(seed); c = x0 + w // 2
    for y in range(n0, full):
        t = y / (full - 1); half = (w / 2) * math.sin(math.pi * min(1, .28 + .72 * t)) ** .8
        for k in range(-w // 2, w // 2 + 1):
            x = c + k
            if not x0 <= x < x0 + w or abs(k) > half: continue
            if k == 0: im.putpixel((x, y), rgb(rib)); continue
            if (y + abs(k) // 2) % step == 0: im.putpixel((x, y), rgb(tones[min(len(tones) - 1, int(abs(k) / max(1, w / 2) * len(tones)))] if r.random() > .15 else tones[0]))
def pulse(name, lo, hi, n=8, time=7):
    """Slow breath of light: a strip of frames between two pictures."""
    a, b = lo, hi; s = Image.new('RGBA', (16, 16 * n))
    for i in range(n): s.paste(Image.blend(a, b, .5 - .5 * math.cos(TAU * i / n)), (0, 16 * i))
    save(s, name); js({'animation': {'frametime': time, 'interpolate': True}}, f'textures/block/{name}.png.mcmeta')

BARK = ['3B3834', '5B5750', '6F6A61', '868074']            # the willow's cool grey; gen/willow.py uses the same
def textures():
    old = A / 'textures/block'; shutil.rmtree(old, ignore_errors=True)
    # pale mushroom
    save(field(['EFE6CC', 'DDD2B6', 'CFC3A6', 'E8DEC4'], 1), 'pale_mushroom_cap'); save(field(['FFFAE6', 'F6EDD2'], 3, 2), 'pale_mushroom_spot')
    im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16): im.putpixel((x, y), rgb(('FFF0C4', 'F3D898', 'E2BE74')[(x % 3) if x % 3 < 3 else 0]))
    save(im, 'pale_mushroom_gill'); save(field(['CFC6B0', 'BAB09A', 'A49A85', 'C4BAA4'], 2, 2, 3), 'pale_mushroom_stem')
    # moon bloom
    save(bands([(0, 'F3F8FF'), (5, 'D3E2FA'), (10, '9DB9E6')], 4), 'moon_petal'); save(field(['FFF3B8', 'FFE48A', 'F0C65A'], 5, 2), 'moon_heart'); save(field(['4E7466', '3F6458', '32524A', '5C8474'], 6, 2, 3), 'moon_stem')
    # gloom fern and bracken
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); frond(im, 0, 7, ['22443F', '1D3B3A', '2C5550'], '16302F', seed=1); frond(im, 8, 7, ['1F403E', '27504A', '1B3837'], '142B2B', seed=2); save(im, 'gloom_frond')
    save(field(['17302F', '1C3A38', '122625'], 9, 2, 3), 'gloom_stem'); save(field(['8CEBD8', '5FCBBB', 'BDF7EA'], 10, 2), 'gloom_tip')
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); frond(im, 0, 15, ['4E5A34', '5E6A3C', '707A48'], '3C3A24', step=2, seed=3); save(im, 'bracken_frond')
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); frond(im, 0, 15, ['6E5530', '80663A', '5C4628'], '40301C', step=2, seed=4); save(im, 'bracken_dry'); save(field(['4A4128', '3C3521', '5A5032'], 11, 2, 3), 'bracken_stem')
    # lantern moss
    save(field(['3C5A3A', '2F4A33', '26402E', '4A6A42'], 12, 2, 4), 'lantern_moss'); save(field(['EDFFC4', 'C8F09A', 'A2DB7C'], 13, 2), 'lantern_bead')
    # burnt rune
    save(field(['2A2420', '1D1916', '131010', '342C26'], 14), 'rune_char'); save(field(['4A3A2C', '3A2E24', '2C241D', '53432F'], 15), 'rune_soil')
    lo, hi = field(['C2501C', 'D9651F', 'A83E14', 'E8842E'], 16, 2), field(['FFB347', 'FFC766', 'F08A2C', 'FFD98A'], 16, 2); pulse('rune_ember', lo, hi, 8, 9)
    # spiders
    save(field(['B7C98A', 'A2B676', '8CA263', 'C9D8A0'], 21), 'web_lamp'); save(field(['E9ECE2', 'D6DBCE', 'C2C8BA', 'F4F6EE'], 22, 2, 3), 'silk'); save(field(['C9CABA', 'B4B6A5', '9FA191', 'D8D9CB'], 23, 3, 2), 'silk_old')
    pulse('egg', field(['CFCDB4', 'BFBDA2', 'DAD8C2'], 24, 2), field(['DDE8AE', 'C6D88E', 'EAF2C4'], 24, 2), 8, 8); save(field(['4A4632', '35321F', '2A2818'], 25), 'egg_inside')
    # stars
    save(field(['5A636C', '4C545C', '40474F', '68727A'], 26), 'star_drum'); save(field(['6E7680', '7C858E', '5E666F'], 27, 2), 'star_rim'); save(field(['8FA6C2', 'A9BCD2', '7B92B0'], 28, 2), 'star_dull'); save(field(['D9EEFF', 'A9D6FF', '7FB8FF', 'FFFFFF'], 29, 2), 'star_lit'); save(field(['31373E', '2A2F35', '3A4149'], 30, 2), 'star_groove')
    # willow
    save(field(BARK, 31, 3, 4, 26), 'willow_bark'); save(field(['A79F8E', '978F7F', 'B8B09E', '8A8272'], 32, 2, 3), 'willow_worn'); save(field(['26231F', '1C1A17', '302C27'], 33, 2), 'willow_hollow')
    pulse('willow_heart', field(['5A3E1C', '6A4A22', '4A3216'], 34, 2), field(['E8A83C', 'FFC860', 'D08E2C'], 34, 2), 10, 8); save(field(['FFD98A', 'FFC45A', 'FFEDB8'], 35, 2), 'willow_heart_lit')
    # wood, bone, paper and the like
    save(field(['5C4630', '4A3826', '3C2D1F', '6B5238'], 36, 2, 4), 'root_wood'); save(field(['8A6A42', '7A5C38', '9A7A50', '684E30'], 37, 2, 5), 'broom_handle'); save(field(['A08850', '8C7644', '766238', 'B49A60'], 38, 2, 5), 'broom_twig'); save(field(['6E2C28', '5A2320', '7E3832'], 39, 2), 'broom_strap'); save(field(['D8C49A', 'C8B286', 'E6D6B0'], 40, 2, 3), 'split_wood')
    save(field(['A9A691', '98957F', '85836E', 'B8B5A2'], 41, 3, 2), 'old_bone'); save(field(['6F7A52', '5F6A46', '7F8A60', '98957F'], 42), 'bone_moss'); save(field(['2A2823', '1F1D1A'], 43, 2), 'bone_dark')
    save(field(['B98A54', 'A8784A', 'C99C66', '8C6038'], 44, 3), 'fungus_top'); save(field(['E6D8B8', 'D8C8A4'], 45, 2), 'fungus_rim')
    save(field(['E2D6B4', 'D6C8A2', 'EDE3C8'], 46, 3), 'paper'); save(field(['3A2C22', '2E221A'], 47, 1), 'ink'); save(field(['8C9490', '7A827E', '9AA29E'], 48, 2), 'pebble'); save(field(['7A6A4E', '6C5E44', '8A7A5C', '5E523A'], 49, 3, 2), 'canvas'); save(field(['C9D8D2', 'B4C6C0', 'DDE8E4'], 50, 2, 3), 'jar_glass'); save(field(['F0E2C0', 'E2D0A8'], 51, 2, 2), 'wax'); save(field(['FFD27A', 'FFB84A', 'FFE9B0'], 52, 2), 'flame'); save(field(['6A5A44', '584A38', '7A6A52'], 53, 2, 4), 'plain_bark'); save(field(['C8B08A', 'B89E78', 'D6C09C'], 54, 2, 3), 'fresh_cut'); save(field(['8A9096', '6C7278', 'A2A8AE'], 55, 2), 'nail')
    for n, (a, b, c) in {'blue': ('4E6E86', '40607A', 'A9C4CC'), 'red': ('7E3A34', '6C2E2A', 'D0A088'), 'amber': ('94703A', '80602E', 'DCC48C'), 'violet': ('5C4A6E', '4E3E60', 'B4A0BE'), 'green': ('4A6A50', '3C5A44', 'AFC6A4')}.items():
        save(field([a, b, a, b], 60, 4), f'marble_{n}'); save(field([c, c, a, c], 61, 3), f'marble_{n}_swirl')
    save(field(['F4F6F2', 'E6EAE6'], 62, 2), 'marble_gleam')
    im = Image.new('RGBA', (16, 16))                      # light, thin and even; the edges of the block's nested prisms make it soft
    for y in range(16):
        for x in range(16): im.putpixel((x, y), rgb('CFE0FF', 15 + (3 if (x * 5 + 3) % 7 < 2 else 0)))
    save(im, 'moonbeam')

# ---------------------------------------------------------------- plants
SHROOMS = {'a': [((7, 7), 9.5, 5.2, (.6, .2)), ((12.6, 11.6), 5, 3, (.8, .6)), ((3.4, 12.8), 3, 2, (-.3, .5))], 'b': [((9, 8), 12, 4.4, (-2.6, .8)), ((4, 4.6), 6.5, 3.2, (-1.2, -.8)), ((12.8, 12.6), 3.4, 2.2, (.6, .4))],
           'c': [((8, 8), 7, 6.4, (.3, -.4)), ((13.2, 4), 3.6, 2.2, (.8, -.6))], 'd': [((6.4, 9), 14, 5, (4.2, -1.4)), ((11.6, 13), 5, 2.8, (1.2, .6)), ((3.2, 4.4), 2.6, 1.8, (-.4, -.4))]}
def mushroom(m, at, h, R, lean):
    """Bent stem, domed cap in steps with a skirt of gills below it. Only gills and lower rim shine."""
    x, z = at; q = [(x, 0, z), (x + lean[0] * .25, h * .4, z + lean[1] * .25), (x + lean[0], h, z + lean[1])]; w = max(1.1, R * .42); m.limb(q[0], q[1], w * 1.25, w * 1.25, 'pale_mushroom_stem', over=.3); m.limb(q[1], q[2], w, w, 'pale_mushroom_stem', over=.5)
    X, Z = q[2][0], q[2][2]; tilt = (lean[1] * 3, 0, -lean[0] * 3); o = (X, h, Z); cut = lambda r, y0, y1, t, **k: [m.box((X - a, y0, Z - b), (X + a, y1, Z + b), t, tilt, o, **k) for a, b in ((r, r * .66), (r * .66, r), (r * .87, r * .87))[:3 if r > 2.6 else 2]]
    cut(R, h - .2, h + .5, 'pale_mushroom_gill', glow=13)                                       # the shining rim
    for k in range(4 if R > 3.5 else 2 if R > 2.1 else 0): m.box((X - R * .86, h - R * .24, Z - .3), (X + R * .86, h, Z + .3), 'pale_mushroom_gill', (0, 45 * k + 11 if R > 3.5 else 90 * k + 20, 0), o, glow=14, faces='nsewd')
    s = R * .62; cut(R * 1.03, h + .5, h + .5 + s * .3, 'pale_mushroom_cap'); cut(R * .86, h + .5 + s * .3, h + .5 + s * .62, 'pale_mushroom_cap'); r = R * .58; m.box((X - r, h + .5 + s * .62, Z - r), (X + r, h + .5 + s * .88, Z + r), 'pale_mushroom_cap', tilt, o); r = R * .3
    m.box((X - r, h + .5 + s * .88, Z - r), (X + r, h + .5 + s, Z + r), 'pale_mushroom_cap', tilt, o)
    for a, d in ((20, .74), (150, .7), (265, .76)) if R > 2.6 else (): c, n = cs(a); m.box((X + c * R * d - .55, h + .5 + s * .3, Z + n * R * d - .55), (X + c * R * d + .55, h + .5 + s * .74, Z + n * R * d + .55), 'pale_mushroom_spot', tilt, o)
def bloom(m, c, yaw, tilt, R=3.6, open_=.62, petals=5, glow=10):
    """Cup of petals round a yellow heart. tilt: how far the flower nods, open_: 0 closed, 1 flat."""
    cy, sy = cs(yaw); ct, st = cs(tilt); ax = (sy * st, ct, cy * st)                              # where the flower looks
    u = (cy, 0, -sy); v = (ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]); P = lambda r, a, h: tuple(c[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * r + ax[i] * h for i in range(3))
    for k in range(petals):
        a = TAU * k / petals; w = R * .86; h = R * (1 - open_)
        m.limb(P(R * .12, a, 0), P(R * (.35 + .4 * open_), a, h * .7), w * .8, .55, 'moon_petal', roll=0, glow=glow, uv={'u': [3, 7, 3 + w * .8, 14], 'd': [3, 9, 3 + w * .8, 16], 'n': [0, 12, 3, 13], 's': [0, 0, 3, 1], 'e': [0, 8, 1, 12], 'w': [0, 8, 1, 12]})
        m.limb(P(R * (.33 + .38 * open_), a, h * .64), P(R * (.5 + .52 * open_), a, h * 1.35), w * .62, .5, 'moon_petal', glow=glow, uv={'u': [3, 0, 3 + w * .62, 5], 'd': [3, 2, 3 + w * .62, 7], 'n': [0, 5, 3, 6], 's': [0, 0, 3, 1], 'e': [0, 0, 1, 4], 'w': [0, 0, 1, 4]})
    b = P(0, 0, R * .3); m.box([q - R * .22 for q in b], [q + R * .22 for q in b], 'moon_heart', (tilt * cy, 0, -tilt * sy), glow=14)
def leaf(m, p, yaw, L, w, tex, rise=50, uv=None):
    c, s = cs(yaw); q = (p[0] + s * L * .5, p[1] + L * .5 * math.sin(math.radians(rise)), p[2] + c * L * .5); m.limb(p, q, w, .5, tex, over=.1); m.limb(q, (q[0] + s * L * .5, q[1] - L * .12, q[2] + c * L * .5), w * .7, .45, tex, over=.1)
def moon(kind):
    m = Sculpt(40 + 'abc'.index(kind))
    if kind == 'a':                                                                             # one open flower and a bud
        m.path([(8, 0, 8), (7.4, 5, 8.2), (8, 10.6, 7.6)], .9, .8, 'moon_stem'); bloom(m, (8, 10.8, 7.6), 20, 24, 4.2, .66); m.path([(7.6, 5, 8.2), (10.6, 8, 10)], .7, .6, 'moon_stem'); m.box((9.9, 7.8, 9.3), (11.3, 10.2, 10.7), 'moon_petal', (14, 0, -12), glow=6)
        leaf(m, (8, .4, 8), 200, 6, 1.8, 'moon_stem'); leaf(m, (8, .4, 8), 80, 5, 1.6, 'moon_stem', 40)
    if kind == 'b':                                                                             # buds, not yet open
        for x, z, h, a in ((7, 7, 7.5, 0), (10, 9.4, 5.4, 130)): m.path([(x, 0, z), (x + .5, h, z + .4)], .85, .7, 'moon_stem'); bloom(m, (x + .5, h, z + .4), a, 12, 2.6, .16, 4, 6); leaf(m, (x, .3, z), a + 160, 5, 1.6, 'moon_stem', 45)
        leaf(m, (8, .3, 8), 60, 5, 1.6, 'moon_stem', 30)
    if kind == 'c':                                                                             # three heads
        for x, z, X, Z, h, y, t, R in ((7.6, 8, 6, 5.4, 11.5, 210, 30, 3.4), (8.4, 8, 11.4, 7.8, 8.4, 95, 34, 3.1)): m.path([(x, 0, z), ((x + X) / 2 + .3, h * .55, (z + Z) / 2), (X, h, Z)], .85, .75, 'moon_stem'); bloom(m, (X, h, Z), y, t, R, .6, 4 if R < 3.2 else 5)
        leaf(m, (8, .3, 8), 330, 5.4, 1.7, 'moon_stem'); leaf(m, (8, .3, 8), 190, 5, 1.6, 'moon_stem', 35)
    return m
def fern(m, c, n, L, H, w, tex, half, tip=None, stem=None, a0=0, segs=3, wide=16, glow=9, spread=1.):
    """n arched fronds from one point: up, over and down. half: which columns of the texture belong to a frond."""
    r = m.r
    for i in range(n):
        a = a0 + 360 * i / n + r.uniform(-14, 14); k = r.uniform(.8, 1.12); s, cc = math.sin(math.radians(a)), math.cos(math.radians(a)); pts = []
        for t in [j / segs for j in range(segs + 1)]: d = L * k * spread * (t ** 1.15); y = H * k * math.sin(math.pi * (.06 + .66 * t)) ** .9; pts.append((c[0] + s * (d + .5), c[1] + y, c[2] + cc * (d + .5)))
        pts[0] = (c[0] + s * .4, c[1], c[2] + cc * .4); u = half[i % len(half)]
        for j, (p, q) in enumerate(zip(pts, pts[1:])): m.limb(p, q, w, .35, tex, over=.12, faces='ud', uv=[u, 16 * j / segs, u + wide, 16 * (j + 1) / segs]); (m.limb(p, q, .7, .8, stem, over=.1, faces='nsewd') if stem and j < 2 else None)
        if tip:
            e, b = pts[-1], pts[-2]; d = [(x - y) for x, y in zip(e, b)]; g = math.sqrt(sum(x * x for x in d)); q = [x / g for x in d]
            m.box((e[0] - .75, e[1] - .55, e[2] - .75), (e[0] + .75, e[1] + .95, e[2] + .75), tip, (0, a, 0), glow=glow)
def strands(m, n, tip, rnd=5.4):
    """Hanging moss. body: strands run through from top to bottom; tip: they end at different heights with small lights."""
    r = m.r
    for i in range(n):
        a = 360 * i / n + r.uniform(-20, 20); c, s = cs(a); d = r.uniform(1.4, rnd); x, z = 8 + c * d, 8 + s * d; w = r.choice((.8, 1, 1.2)); low = 0 if not tip else r.uniform(1.5, 11); y = 16.; X, Z = x, z
        while y > low + .1:
            L = min(y - low, r.uniform(5, 7)); nx, nz = (x + r.uniform(-.7, .7), z + r.uniform(-.7, .7)) if y - L > .1 or tip else (x, z); m.limb((X, y, Z), (nx, y - L, nz), w, w, 'lantern_moss', over=.1); X, Z, y = nx, nz, y - L
            if r.random() < .55: b = r.uniform(0, 360); q, t = cs(b); m.limb((X, y + 1.5, Z), (X + q * 1.7, y + .3, Z + t * 1.7), .7, .7, 'lantern_moss')
        if tip and i % 3 != 2: e = r.choice((.9, 1.1)); m.box((X - e, y - 1.6, Z - e), (X + e, y + .3, Z + e), 'lantern_bead', (0, r.uniform(0, 90), 0), glow=14)
        elif not tip and i == 0 and r.random() < .7: m.box((X - .8, 6, Z - .8), (X + .8, 7.4, Z + .8), 'lantern_bead', (0, 30, 0), glow=10)

# ---------------------------------------------------------------- the burnt signs: every one points forwards (north)
SIGNS = [['...#...', '..###..', '.#.#.#.', '...#...', '...#...', '...#...', '.......'], ['...#...', '..#.#..', '.#...#.', '...#...', '..#.#..', '.#...#.', '.......'], ['#..#..#', '.#.#.#.', '..###..', '...#...', '...#...', '...#...', '.......'],
         ['...#...', '..#.#..', '.#...#.', '..#.#..', '...#...', '..#.#..', '.#...#.'], ['...#...', '...##..', '...#.#.', '...#..#', '...#...', '...#...', '...#...'], ['...#...', '..#.#..', '.#...#.', '.#...#.', '..#.#..', '...#...', '...#...']]
def rects(want, n=7):
    """Few rectangles that cover all cells for which want(x, y) holds."""
    left = {(x, y) for x in range(n) for y in range(n) if want(x, y)}; out = []
    while left:
        x, y = min(left, key=lambda c: (c[1], c[0])); w = 1
        while (x + w, y) in left: w += 1
        h = 1
        while all((x + i, y + h) in left for i in range(w)): h += 1
        out.append((x, y, w, h)); left -= {(x + i, y + j) for i in range(w) for j in range(h)}
    return out
def rune(i, m=None):
    m = m or Sculpt(70 + i); g = SIGNS[i]; r = m.r; hot = lambda x, y: g[y][x] == '#'; S = 2.1; O = 8 - 3.5 * S
    m.box((1.2, 0, .2), (14.8, .6, 15.8), 'rune_soil', faces='nsewu'); m.box((.2, 0, 1.6), (15.8, .5, 14.2), 'rune_soil', faces='nsewu')
    for x, y, w, h in rects(hot): m.box((O + x * S, .3, O + y * S), (O + (x + w) * S, .95, O + (y + h) * S), 'rune_ember', glow=13, faces='u')
    corner = {(0, 0), (6, 0), (0, 6), (6, 6)}
    for x, y, w, h in rects(lambda x, y: not hot(x, y) and (x, y) not in corner): m.box((O + x * S, .3, O + y * S), (O + (x + w) * S, r.uniform(1.5, 2.3), O + (y + h) * S), 'rune_char', faces='nsewu')
    for k in range(5): a = r.uniform(0, 360); c, s = cs(a); x, z = 8 + c * 7.2, 8 + s * 7.2; e = r.uniform(.6, 1.1); m.box((x - e, 0, z - e), (x + e, e * 1.5, z + e), 'rune_char', (0, r.uniform(0, 90), 0), faces='nsewu')
    return m

# ---------------------------------------------------------------- spiders
def wraps(m, c, r, h, n, tex='silk', w=.7):
    """Raised threads wound round an egg-shaped body of radius r and half height h."""
    for i in range(n):
        a, t = m.r.uniform(0, 360), m.r.uniform(-32, 32); q = []
        for k in range(9):
            b = math.radians(a + 45 * k); y = math.sin(math.radians(t)) * math.sin(b - math.radians(a)) * h * 1.1 + (i / max(1, n - 1) - .5) * h * .8; e = r * math.sqrt(max(.12, 1 - (y / (h * 1.12)) ** 2)) * 1.05; q.append((c[0] + math.cos(b) * e, c[1] + y, c[2] + math.sin(b) * e))
        for p, s in zip(q, q[1:]): m.limb(p, s, w, w, tex, over=.15, faces='nsewud')
def lamp(hang, m=None):
    m = m or Sculpt(80); c = (8, 6.6 if hang else 5.4, 8)
    for y, r in ((-4.4, 1.8), (-3, 3.1), (-.8, 4.1), (1.6, 3.5), (3.4, 2.2)): h = 1.3; [m.box((c[0] - a, c[1] + y - h, c[2] - b), (c[0] + a, c[1] + y + h, c[2] + b), 'web_lamp', glow=9 + (y > -2)) for a, b in ((r, r * .68), (r * .68, r))]
    wraps(m, c, 4.2, 4.8, 3)
    if hang: m.path([(8, 11, 8), (8.3, 13.5, 7.8), (8, 16, 8)], 1, .8, 'silk'); [m.limb((8, 13.4, 8), (8 + 2.6 * cs(a)[0], 11, 8 + 2.6 * cs(a)[1]), .55, .55, 'silk') for a in (30, 150, 270)]
    else:
        for i in range(8): a = i * 45 + m.r.uniform(-12, 12); s, t = cs(a); L = m.r.uniform(6, 8.4); m.limb((8 + s * 2.4, 3.2, 8 + t * 2.4), (8 + s * L, .2, 8 + t * L), .8, .6, 'silk'); b = cs(a + 45); m.limb((8 + s * 5, 1.4, 8 + t * 5), (8 + b[0] * 5.2, 1.2, 8 + b[1] * 5.2), .5, .5, 'silk')
    return m
def eggs(kind):
    """0 to 2: clusters, small to large. 3: large and torn open. 4: a single one. 5: small and torn."""
    m = Sculpt(90 + kind); r = m.r; n, R, up = ((5, 2.3, 0), (8, 3.1, 1), (11, 4, 2), (6, 4, 0), (1, 5, 0), (3, 2.6, 0))[kind]
    for i in range(n):
        a = i * 137.5; d = 0 if n == 1 else (2.2 + R * .62 * math.sqrt(i)) * (1 if i else 0); c, s = cs(a); y = R * .8 + (up * R * .62 * max(0, 1.6 - d / R)); q = R * r.uniform(.75, 1.05); m.ball((8 + c * d, y, 8 + s * d), (q, q * 1.18, q), 'egg', n=2, glow=5 if kind != 5 else 0)
    if kind in (3, 5):                                                                          # an open shell, split like a flower
        R *= 1.35; x = 8 if kind == 3 else 6
        m.box((x - R * .7, .1, 8 - R * .7), (x + R * .7, R * .5, 8 + R * .7), 'egg_inside', faces='nsewu')
        for i in range(6): a = i * 60 + r.uniform(-9, 9); c, s = cs(a); e = r.uniform(1.15, 1.6); m.limb((x + c * R * .6, 0, 8 + s * R * .6), (x + c * R * 1.05, R * .75, 8 + s * R * 1.05), R * .8, .7, 'silk_old', over=.2); m.limb((x + c * R * 1.02, R * .7, 8 + s * R * 1.02), (x + c * R * e, R * r.uniform(1.0, 1.5), 8 + s * R * e), R * .45, .6, 'silk_old', over=.2)
    for i in range(7): a = i * 51 + r.uniform(-12, 12); c, s = cs(a); L = min(11, 5 + R * 1.3) * r.uniform(.85, 1.1); m.limb((8 + c * R * .7, R * .9, 8 + s * R * .7), (8 + c * L, .15, 8 + s * L), .8, .5, 'silk')
    return m
def cocoon(kind):
    """0 to 2: somebody, lying. 3 to 5: a deer. Head to the north; wrapped tight, with threads to the ground."""
    m = Sculpt(100 + kind); r = m.r; lie = lambda z0, z1, w, h, y=0, x=8: [m.box((x - a, y, z0), (x + a, y + b, z1), 'silk_old') for a, b in ((w / 2, h * .8), (w * .36, h))]
    if kind < 3:
        m.ball((8, 3.6, -7.5), (3.1, 3.3, 3.5), 'silk_old', n=3); lie(-4.6, 0, 8.6, 5.6); lie(-1, 6, 9.4, 6.2); lie(5.5, 13, 7.6, 5.4); lie(12.5, 19, 6, 4.4); m.box((5.6, 0, 18.5), (10.4, 4.8, 21), 'silk_old', (-12, 0, 0))
        m.limb((4.4, 5.4, -1), (9.6, 6.3, 5), 2.2, 1.6, 'silk_old'); m.limb((11.6, 5.2, -.6), (6.8, 6.3, 6), 2.2, 1.6, 'silk_old'); span = (-4, 19); W, H = 9.4, 6.4        # arms crossed under the thread
        if kind == 1: m.limb((12, 1.2, 1), (17, .8, -2), 1.8, 1.4, 'canvas'); m.box((16.6, .1, -3.4), (18.4, 1.3, -1.6), 'split_wood', (0, 30, 0))                                    # a sleeve got free
        if kind == 2: m.box((9, 3, -11.4), (10.4, 4, -10.6), 'bone_dark')
    else:
        lie(-3, 13, 9.4, 9.4); lie(-5, -2, 7, 8.6); lie(12.5, 16, 7, 7.6); m.limb((8, 6.5, -4), (8.6, 8, -10), 4.4, 4.6, 'silk_old', over=.6); m.limb((8.6, 8, -10), (8.8, 4.6, -14.6), 3, 3.4, 'silk_old', over=.5); span = (-3, 15); W, H = 9.6, 9.6
        for s in (-1, 1):
            m.limb((8 + s * 3.4, 1.4, 0), (8 + s * 6.4, 1, 6), 1.9, 1.9, 'silk_old', over=.4); m.limb((8 + s * 6.4, 1, 6), (8 + s * 6, .8, 1), 1.4, 1.4, 'silk_old', over=.3); m.limb((8 + s * 3.6, 1.6, 13), (8 + s * 7, 1, 9), 2, 2, 'silk_old', over=.4)
            a = [(8.6 + s * 1.2, 9.6, -10.5), (8.6 + s * 4, 13, -9), (8.6 + s * 6.6, 16.5, -10.4)]; m.path(a, 1.1, .8, 'old_bone'); m.limb(a[1], (8.6 + s * 4.4, 16.4, -12), .8, .8, 'old_bone'); m.limb(a[1], (8.6 + s * 7, 13.4, -7), .7, .7, 'old_bone')
    z = span[0]
    while z < span[1]: t = r.uniform(-14, 14); m.box((8 - W / 2 - .3, 0, z), (8 + W / 2 + .3, H * .84, z + .7), 'silk', (0, t, 0), faces='nsewu'); m.box((8 - W * .38, H * .8, z), (8 + W * .38, H + .35, z + .7), 'silk', (0, t, 0), faces='nsewu'); z += r.uniform(2, 3.6)
    for i in range(8): a = r.uniform(-60, 60) + (180 if i % 2 else 0); c, s = cs(a); zz = r.uniform(*span); m.limb((8 + c * W * .4, H * .6, zz), (8 + c * r.uniform(9, 12), .2, zz + s * 5), .6, .5, 'silk')
    return m

# ---------------------------------------------------------------- stones that turn, and the willow's knot
STARS = [[(1, 6), (3, 7.4), (5.4, 5), (4, 2.4), (6.8, .8)], [(.8, 1.4), (2.4, 4), (4, 6.4), (6, 4.6), (7, 1)], [(4, 8), (4, 5), (1.2, 2.6), (6.8, 2.6), (4, .4)], [(1, 7.4), (3, 5), (7, 6.6), (5.4, 2.4), (1.4, .8)]]
def sign(m, i, side, y0, r0, lit, x0=-4, turn=0):
    """Raised stars and the thin lines between them, on the face that looks to `side` * 90 degrees (0 north). turn: the whole stone has moved on so far."""
    a = side * 90 + turn; c, s = cs(a); P = lambda u, v, d: (8 + (u * c + (r0 + d) * s), y0 + v, 8 + (u * s - (r0 + d) * c)); t = 'star_lit' if lit else 'star_dull'; q = STARS[i]
    for p, e in zip(q, q[1:]): m.limb(P(p[0] + x0, p[1], .12), P(e[0] + x0, e[1], .12), .45, .45, t, glow=12 if lit else 1)
    for k, (u, v) in enumerate(q):
        b = .85 if k % 2 else 1.05; o = P(u + x0, v, .35)
        for z in (0, 45): m.box([w - b * f for w, f in zip(o, (1, 1, .8))], [w + b * f for w, f in zip(o, (1, 1, .8))], t, (0, -a, 0) if not z else (0, -a, 45), glow=15 if lit else 2)
def drum(lit, half=False):
    """A round stone on a foot, four signs round it. State star=n turns it by n quarters, so the sign in front changes."""
    m = Sculpt(110); T = 45 if half else 0
    m.box((2, 0, 2), (14, 1.6, 14), 'star_rim'); m.box((3.4, 1.6, 3.4), (12.6, 2.6, 12.6), 'star_groove', (0, 22, 0))
    for y0, y1, k, t in ((2.6, 4, 7.2, 'star_rim'), (4, 13, 6.9, 'star_drum'), (13, 14.4, 7.2, 'star_rim')):
        for a, b in ((1, .6), (.6, 1), (.86, .86)): m.box((8 - k * a, y0, 8 - k * b), (8 + k * a, y1, 8 + k * b), t, (0, T, 0), (8, 8, 8))
    m.box((4, 14.4, 4), (12, 15.2, 12), 'star_drum', (0, T, 0), (8, 8, 8)); m.box((6.6, 15.2, 6.6), (9.4, 16, 9.4), 'star_rim', (0, T + 45, 0), (8, 8, 8))
    for a in (45, 135, 225, 315): c, s = cs(a + T); m.box((8 + c * 6.7 - 1, 6, 8 + s * 6.7 - 1), (8 + c * 6.7 + 1, 11, 8 + s * 6.7 + 1), 'star_rim', (0, 45 - T, 0)); m.box((8 + c * 7.5 - .7, 7.6, 8 + s * 7.5 - .7), (8 + c * 7.5 + .7, 9.4, 8 + s * 7.5 + .7), 'star_groove', (0, 45 - T, 0))     # worn grips
    for i in range(4): sign(m, i, -i % 4, 4.4, 6.95, lit, turn=T)
    return m
def carved(i):
    """The clue: a slab of the old stone with the sign cut into it, light in the cut."""
    m = Sculpt(120 + i); t = 'minecraft:block/tuff'; m.box((0, 0, .8), (16, 16, 16), t, uv=[0, 0, 16, 16])
    for f, b in (((0, 0, 0), (16, 2, .8)), ((0, 14, 0), (16, 16, .8)), ((0, 2, 0), (2, 14, .8)), ((14, 2, 0), (16, 14, .8))): m.box(f, b, t)
    m.box((2, 2, .7), (14, 14, .8), 'star_groove', faces='n'); sign(m, i, 0, 3.8, 7.3, True); return m
def knot(lit):
    """One great burl on the front of a root, with a deep spiral hollow that looks north."""
    m = Sculpt(130); r = m.r; m.ball((8, 7.4, 15.4), (11.5, 10.4, 9), 'willow_bark', n=3)
    for x, y, z, q in ((-1, 3, 12, 4.6), (17, 4, 13, 5), (2.6, 14.4, 12, 4), (14, 14, 14, 4.4)): m.ball((x, y, z), q, 'willow_bark', n=2)                                              # smaller burls
    lip = lambda a, R, z: (8 + math.cos(a) * R, 8 + math.sin(a) * R * .94, z); m.box((3.4, 3.4, 5.2), (12.6, 12.6, 6.2), 'willow_hollow', faces='n')
    n = 24; pts = [lip(math.radians(200) - i * TAU * 2.1 / n, 7.6 * (1 - i / n) ** .8 + 1.2, 2.2 + 3.2 * (i / n)) for i in range(n + 1)]                                             # the spiral runs inwards and gets deeper
    for i, (p, q) in enumerate(zip(pts, pts[1:])): w = 3 - 1.7 * i / n; m.limb(p, q, w, w, 'willow_worn' if i > 3 else 'willow_bark', over=w * .22)
    m.box((6.4, 6.4, 4.4), (9.6, 9.6, 5.4), 'willow_heart_lit' if lit else 'willow_heart', (0, 0, 20), glow=15 if lit else 11)
    for i in range(5, n, 3):                                                                    # light in the groove
        p = lip(math.radians(200) - (i + .5) * TAU * 2.1 / n, 7.6 * (1 - i / n) ** .8 - 1.1, 5); q = lip(math.radians(200) - (i + 2.6) * TAU * 2.1 / n, 7.6 * (1 - (i + 2) / n) ** .8 - 1, 5.1)
        if i < 15: m.limb(p, q, .8, .5, 'willow_heart_lit' if lit else 'willow_heart', glow=14 if lit else 7)
    for a, L in ((160, 13), (205, 12), (20, 13), (-30, 12), (95, 10)): c, s = cs(a); m.path([(8 + c * 7, 8 + s * 6.4, 6), (8 + c * L * .85, 8 + s * L * .7, 8), (8 + c * L * 1.15, max(-3, 8 + s * L), 13)], 3.2, 2.2, 'willow_bark')      # small roots bend towards it
    return m

# ---------------------------------------------------------------- things to find
def bones(kind):
    """0 to 2: a pair of ribs, large to small. 3: back bone. 4: long horned skull. 5: loose bones. The spine runs north and south."""
    m = Sculpt(140 + kind); r = m.r
    vert = lambda z, w=1.: (m.box((8 - 2.2 * w, 0, z - 2.2), (8 + 2.2 * w, 3.6 * w, z + 2.2), 'old_bone', (0, r.uniform(-5, 5), 0)), m.box((8 - .7, 3, z - 1.4), (8 + .7, 6.4 * w, z + .6), 'old_bone', (-18, 0, 0)), m.box((8 - 4.2 * w, 1, z - .9), (8 + 4.2 * w, 2.2, z + .9), 'bone_moss'))
    if kind < 3:
        k = (1, .8, .58)[kind]; vert(4); vert(12)
        for s in (-1, 1):
            q = [(8 + s * x * k, max(.8, y * k), 8 + z) for x, y, z in ((2, 2, 0), (10, 3.6, .6), (17, 10, 1.6), (19.4, 18, 2.6), (17.6, 25.6, 3.4), (12.4, 31, 4))]
            if s > 0 and kind == 1: q = q[:4]                                                   # broken
            for i, (a, b) in enumerate(zip(q, q[1:])): w = (2.6 - .32 * i) * (.8 + .2 * k); m.limb(a, b, w, w * .75, 'bone_moss' if i < 2 else 'old_bone', over=.35)
    if kind == 3: vert(0, .9); vert(8, .9); vert(15.4, .8)
    if kind == 4:
        m.limb((8, 5, 14), (8, 6, 4), 9, 8, 'old_bone', over=.5); m.limb((8, 5, 5), (8, 2.6, -11), 5.6, 4.6, 'old_bone', over=.4); m.limb((8, 7.6, 3), (8, 4.8, -10), 2.4, 1.6, 'old_bone'); m.box((5.6, .2, -13.4), (10.4, 4, -10.4), 'bone_moss', (8, 0, 0))
        for s in (-1, 1):
            m.box((8 + s * 4.1 - 1, 5.4, 4.4), (8 + s * 4.1 + 1, 8.6, 8), 'bone_dark', (0, s * 12, 0)); m.box((8 + s * 1.6 - .5, 3.9, -12.2), (8 + s * 1.6 + .5, 4.9, -9.6), 'bone_dark'); m.path([(8 + s * 3.4, 8.6, 11), (8 + s * 9, 12.6, 14), (8 + s * 13.4, 17.6, 12), (8 + s * 13.8, 22, 6.5), (8 + s * 11.4, 24.6, 2)], 3, 1, 'old_bone')
            m.limb((8 + s * 4, 1.4, 11), (8 + s * 2.2, .9, -8), 1.4, 2, 'bone_moss')
            for z in (-8, -5.6, -3.2, -.8): m.box((8 + s * 2.6 - .4, .2, z - .6), (8 + s * 2.6 + .4, 2, z + .6), 'old_bone')
    if kind == 5:
        for x, z, a, L in ((5, 5, 30, 12), (10, 10, 110, 9), (7, 12, 70, 7)):
            c, s = cs(a); p, q = (x - c * L / 2, 1, z - s * L / 2), (x + c * L / 2, 1.1, z + s * L / 2); m.limb(p, q, 1.3, 1.2, 'old_bone')
            for e in (p, q): m.box((e[0] - 1.1, .2, e[2] - 1.1), (e[0] + 1.1, 1.9, e[2] + 1.1), 'old_bone', (0, a, 0))
        for x, z, k in ((3, 11, 1.6), (12, 4, 2), (13, 13, 1.3)): m.box((x - k, 0, z - k * .7), (x + k, 1.3, z + k * .7), 'broom_strap', (0, r.uniform(0, 90), 0))     # scraps of meat
    return m
def broom(kind):
    """Thrown off and smashed. 0, 3: snapped in two. 1, 4: stuck in the ground. 2, 5: only the tail and a splinter."""
    m = Sculpt(150 + kind); r = m.r
    def tail(p, d, L=11, n=13):
        """Bent twigs behind a strap; d: unit direction in which they point."""
        m.ball([a + b * 1.5 for a, b in zip(p, d)], 1.7, 'broom_strap', n=2)
        for i in range(n):
            a = i * 137.5; e = .8 + 1.1 * math.sqrt(i / n) * 1.6; c, s = cs(a); o = [c * e, s * e * .8, 0]; yaw = math.atan2(d[0], d[2]); w = lambda v: (v[0] * math.cos(yaw) + v[2] * math.sin(yaw), v[1], -v[0] * math.sin(yaw) + v[2] * math.cos(yaw)); o = w(o) if abs(d[1]) < .8 else (o[0], 0, o[1])
            q0 = [a_ + b * 1.5 + c_ * .5 for a_, b, c_ in zip(p, d, o)]; l = L * r.uniform(.6, 1.1); bend = [r.uniform(-1.4, 1.4) for _ in range(3)]; q1 = [a_ + b * l * .55 + c_ * 1.2 for a_, b, c_ in zip(p, d, o)]; q2 = [a_ + b * l + c_ * 1.35 + g for a_, b, c_, g in zip(p, d, o, bend)]
            for q in (q0, q1, q2): q[1] = max(.3, q[1])
            m.limb(q0, q1, .8, .8, 'broom_twig', over=.1); m.limb(q1, q2, .65, .65, 'broom_twig', over=.1)
    k = kind % 3
    if k == 0:
        m.path([(3, .9, -8), (4.6, 1, 0), (6.4, 1.6, 6)], 1.5, 1.6, 'broom_handle'); m.limb((6.3, 1.5, 5.6), (7.2, 2.4, 8), .9, .5, 'split_wood'); m.limb((5.9, 1.4, 5.8), (6.3, 1.4, 8.6), .6, .8, 'split_wood')
        m.limb((12.4, .9, 8), (9.6, 1.4, 16), 1.6, 1.6, 'broom_handle'); m.limb((12.4, 1, 8.2), (13.6, 1.5, 5.8), .7, .7, 'split_wood'); tail((9.6, 1.9, 16), (-.33, 0, .94)); m.limb((9.5, 2.6, 17), (5.4, .4, 15.6), 1.2, .3, 'broom_strap')
        for x, z, a in ((9, 3, 20), (11, 5, 80), (2, 9, 130)): c, s = cs(a); m.limb((x, .3, z), (x + c * 2.6, .5, z + s * 2.6), .6, .5, 'split_wood')
    if k == 1:
        m.path([(8, -2, 8), (8.8, 9, 7), (10.4, 21, 5.6)], 1.6, 1.6, 'broom_handle'); tail((10.4, 20, 5.6), (.12, .985, -.12), 11); m.limb((10.6, 22, 5.6), (13.8, 17.6, 7), 1.2, .3, 'broom_strap'); m.box((5.4, 0, 5.4), (10.6, .9, 10.6), 'rune_soil', (0, 30, 0), faces='nsewu')
    if k == 2: tail((8, 1.8, 5), (.2, 0, .98), 12); m.limb((8, 1.8, 5.4), (7.4, 1.4, 1), 1.6, 1.6, 'broom_handle'); m.limb((7.3, 1.5, 1.4), (7, 2.2, -1.6), .8, .6, 'split_wood'); m.limb((13, .4, 3), (15, .5, 7), .8, .6, 'split_wood')
    return m
def tangle(kind):
    """Roots that come out of the soil, bend and go back in."""
    m = Sculpt(160 + kind); r = m.r
    for i in range(3 + kind % 3):
        a = i * 97 + r.uniform(-25, 25); c, s = cs(a); L, H, w = r.uniform(6, 9), r.uniform(2.5, 7.5), r.uniform(1.3, 2.4); o = (8 + r.uniform(-3, 3), 8 + r.uniform(-3, 3)); q = []
        for t in range(6): t /= 5; b = 1.6 * math.sin(t * 5 + i); q.append((o[0] + c * L * (2 * t - 1) - s * b, H * math.sin(math.pi * t) - .8, o[1] + s * L * (2 * t - 1) + c * b))
        for a_, b_ in zip(q, q[1:]): m.limb(a_, b_, w, w, 'root_wood', over=w * .25)
        for k in range(2): p = q[r.randint(1, 4)]; g = r.uniform(0, 360); m.limb(p, (p[0] + cs(g)[0] * 2.6, max(.2, p[1] - 1.6), p[2] + cs(g)[1] * 2.6), .6, .6, 'root_wood')
    return m
def shelf(kind):
    """Bracket fungus. Grows on a trunk that stands south of it."""
    m = Sculpt(170 + kind); r = m.r
    for i in range(3 + kind % 3):
        x, y, R = r.uniform(4, 12), 2 + i * r.uniform(3.2, 4.4), r.uniform(2.4, 5) * (1 - .1 * i); t = (r.uniform(-8, 4), r.uniform(-12, 12), r.uniform(-6, 6)); o = (x, y, 16)
        for a, b in ((R, R * .62), (R * .8, R * .9), (R * .45, R * 1.08)): m.box((x - a, y, 16 - b), (x + a, y + 1, 16.4), 'fungus_top', t, o); m.box((x - a - .25, y - .35, 16 - b - .3), (x + a + .25, y + .4, 16.3), 'fungus_rim', t, o)
        m.box((x - R * .5, y + 1, 16 - R * .5), (x + R * .5, y + 1.8, 16.4), 'fungus_top', t, o)
    return m
def scraps(kind):
    """What the hermit left: 0 papers under a stone, 1 page on a nail, 2 two half discs cut into bark, 3 candle in a jar, 4 days counted in bark, 5 bed roll. 1, 2 and 4 hang on the block south of them."""
    m = Sculpt(180 + kind); r = m.r
    if kind == 0:
        for i in range(7): m.box((3.4, .35 * i, 2.6), (12.4, .35 * i + .3, 14), 'paper', (0, r.uniform(-14, 14), 0))
        for z in (5, 7, 9, 11): m.box((5, 2.5, z), (r.uniform(8, 11), 2.6, z + .5), 'ink', faces='u')
        m.ball((9.4, 3.8, 10), (2.4, 1.5, 2), 'pebble', n=2); m.box((13, 0, 3), (15.4, .3, 6), 'paper', (0, 40, 0))
    if kind in (1, 2, 4):
        t = 'paper' if kind == 1 else 'plain_bark'; W = 5 if kind == 1 else 7
        if kind == 1: m.box((3, 2, 15.3), (13, 14.6, 15.7), t, (4, 0, 3)); m.box((3.4, 1.2, 14.6), (12.6, 3.4, 15), t, (-24, 0, 3)); m.box((7.4, 13, 13.8), (8.6, 14.2, 15.6), 'nail'); dep, ink = 15.2, 'ink'
        else: m.box((1, .6, 14.4), (15, 15.4, 16), t); m.box((0, 3, 15), (16, 13, 16), t); m.box((2.6, 2.4, 14.2), (13.4, 13.6, 14.6), 'fresh_cut'); dep, ink = 14.1, 'ink'
        if kind != 4:                                                                           # two halves that look at each other, and the gap between them
            for s in (-1, 1):
                q = [(8 + s * (1 + 3.4 * math.sin(math.pi * k / 6)), 8 + 3.7 * math.cos(math.pi * k / 6), dep) for k in range(7)]
                for a, b in zip(q, q[1:]): m.limb(a, b, .7, .5, ink, over=.15)
                m.limb(q[0], q[-1], .6, .5, ink)
        else:
            for i in range(3):
                y = 10.6 - 3.4 * i
                for k in range(4 if i < 2 else 2): m.box((4 + 1.6 * k, y - 1.2, dep), (4.6 + 1.6 * k, y + 1.3, dep + .4), ink)
                if i < 2: m.limb((3.4, y - 1, dep), (9.8, y + 1, dep - .1), .6, .4, ink)
    if kind == 3:
        for y0, y1, k in ((0, 1, 3.4), (8.2, 9.4, 2.8)): m.box((8 - k, y0, 8 - k), (8 + k, y1, 8 + k), 'jar_glass')
        for a in (45, 135, 225, 315): c, s = cs(a); m.box((8 + c * 4.2 - .5, 1, 8 + s * 4.2 - .5), (8 + c * 4.2 + .5, 8.2, 8 + s * 4.2 + .5), 'jar_glass', (0, 45, 0))
        m.box((6.6, 1, 6.6), (9.4, 4.4, 9.4), 'wax'); m.box((7.3, 4.8, 7.3), (8.7, 7, 8.7), 'flame', (0, 45, 0), glow=15); m.box((7.7, 4.4, 7.7), (8.3, 5, 8.3), 'ink'); m.path([(5, 9, 8), (6, 12, 8), (10, 12, 8), (11, 9, 8)], .5, .5, 'nail')
    if kind == 5:
        for i in range(10): a = r.uniform(0, 360); x, z = r.uniform(1, 15), r.uniform(-6, 22); m.box((x - 2, .1 + .1 * i, z - 1.5), (x + 2, .5 + .1 * i, z + 1.5), 'bracken_stem', (r.uniform(-8, 8), a, 0))
        m.box((1.4, .8, -6), (14.6, 2.4, 20), 'canvas', (0, 3, 0)); m.box((2, 2.4, 2), (14, 3.4, 19.4), 'canvas', (0, -4, 0)); m.box((1.8, 2.2, .6), (14.2, 3.8, 3), 'plain_bark', (0, -4, 0)); m.ball((8, 3.6, -3.4), (5, 1.8, 2.6), 'wax', n=2)
    return m
def trace(kind):
    """Signs that somebody passed. 0: hoof prints, 1: claws on the block south of it, 2: a lost glove and a sweet wrapper, 3: planks and nails, 4: the skin a spider has shed, 5: toes and splinters."""
    m = Sculpt(230 + kind); r = m.r
    if kind == 0:
        for x, z, a in ((4.4, 3.6, 8), (10.4, 7, -6), (5, 12.4, 4)):
            c, s = cs(a)
            for q in (-1, 1): m.limb((x + q * 1.3 * c, .2, z + 1.8), (x + q * .9 * c, .25, z - 1.4), 1.3, .5, 'rune_soil', faces='nsewu'); m.limb((x + q * 2.2, .1, z + 2), (x + q * 1.9, .3, z - 1.8), .6, .9, 'root_wood', faces='nsewu')
    if kind == 1:
        for i in range(4): x = 3 + 3 * i; m.path([(x + 1.6, 14.6 - i % 2, 15.7), (x + .6, 8.6, 15.4), (x - .8, 1.8 + i % 3, 15.7)], 1.3, .7, 'bone_dark'); m.path([(x + 2.3, 14 - i % 2, 15.8), (x + 1.3, 8.6, 15.7), (x, 2.4 + i % 3, 15.8)], .6, .5, 'fresh_cut')
    if kind == 2:
        m.box((3, 0, 5), (7.4, 1.6, 10), 'broom_strap', (0, 24, 0), (5, 0, 7)); m.box((3.2, 0, 10), (7.2, 2.1, 11.6), 'canvas', (0, 24, 0), (5, 0, 7))
        for k in range(4): m.box((3.1 + 1.1 * k, 0, 2.4 + abs(k - 1.5) * .7), (4 + 1.1 * k, 1.2, 5.2), 'broom_strap', (0, 24, 0), (5, 0, 7))
        m.box((7.2, 0, 6.4), (9.4, 1.1, 7.6), 'broom_strap', (0, 50, 0)); m.box((11, .2, 9.4), (13.6, .9, 11.4), 'marble_violet', (12, 30, 0)); m.box((10, .3, 9.8), (11, 1.3, 11), 'marble_amber', (0, 40, 30)); m.box((13.4, .3, 9.8), (14.4, 1.2, 11), 'marble_amber', (0, 10, -30))
    if kind == 3:
        for y, z, a in ((0, 3.4, 8), (0, 8, -5), (1.2, 6, 34)):
            m.box((-3, y, z - 1.7), (17, y + 1.2, z + 1.7), 'split_wood', (0, a, 0), grain=False)
            for x in (0, 13): m.box((x, y + 1.2, z - .4), (x + .8, y + 2 + r.random(), z + .4), 'nail', (0, a, 0), (7, y, z))
        for i in range(4): x, z = r.uniform(2, 14), r.uniform(11, 15); m.limb((x, .3, z), (x + 1.8, .4, z + r.uniform(-1, 1)), .4, .4, 'nail')
    if kind == 4:
        m.ball((8, 2.8, 12), (4.4, 2.8, 5), 'silk_old', n=3); m.box((6.4, 4.6, 8), (9.6, 5.9, 16), 'egg_inside', (0, 0, 0)); m.ball((8, 2.4, 4.6), (3, 2.2, 3), 'silk_old', n=2)
        for q in (-1, 1):
            for i, a in enumerate((-50, -18, 14, 46)): c, s = cs(a); m.path([(8 + q * 2.4, 2.4, 5 + i), (8 + q * (2.4 + 6 * c), 6.4 - i * .5, 5 + i + 6 * s), (8 + q * (2.4 + 11 * c), .3, 5 + i + 10 * s)], 1.1, .6, 'silk_old')
    if kind == 5:
        for i in range(5): x = 1.6 + 3.2 * i; m.box((x - 1.2, 0, 3 + abs(i - 1.6)), (x + 1.2, .7, 6 + abs(i - 1.6)), 'rune_soil', (0, (i - 2) * -8, 0), faces='nsewu')
        for i in range(6): x, z = r.uniform(2, 14), r.uniform(8, 15); m.limb((x, .5, z), (x + r.uniform(-4, 4), r.uniform(.4, 2.6), z + r.uniform(-4, 4)), .9, .7, 'split_wood')
    return m
def star_line(kind, lit):
    """A thin inlay in the floor, broken with age. 0 to 2 run north and south, 3 to 5 from corner to corner."""
    m = Sculpt(250 + kind); t = 'star_lit' if lit else 'star_dull'; D = 45 if kind > 2 else 0; L = 11.3 if D else 8; cut = ((-.3, .1), (.25, .5), (-.75, -.5))[kind % 3]
    for a, b in ((-1, cut[0]), (cut[1], 1)): m.box((7.3, 0, 8 + a * L), (8.7, .35, 8 + b * L), t, (0, D, 0), (8, 0, 8), glow=13 if lit else 0, faces='nsewu')
    if kind % 3 == 0:
        for q in (0, 45): m.box((6.6, 0, 6.6), (9.4, .5, 9.4), t, (0, q, 0), glow=14 if lit else 0, faces='nsewu')
    return m
MARBLES = [('blue', 22), ('red', 18), ('amber', 13), ('violet', 20), ('green', 10), ('blue', 8)]
def marble(kind):
    """A giant's marble: round, dull with age, one bright twist running round it, one gleam."""
    n, R = MARBLES[kind]; m = Sculpt(190 + kind); K = 9 if R > 12 else 7; Y = min(R, 31.9 - R); edges = [-math.cos(math.pi * i / K) for i in range(K + 1)]      # the largest lie deep in the soil
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        q = R * math.sqrt(max(.03, 1 - ((a + b) / 2) ** 2)); w = q * math.tan(math.pi / 8)
        for k in range(4): m.box((8 - w, Y + a * R, 8 - q), (8 + w, Y + b * R, 8 + q), f'marble_{n}_swirl' if (k + i) % 4 == 0 else f'marble_{n}', (0, 45 * k + 6 * i, 0), (8, 8, 8), faces='nsud')
    m.limb((8 - R * .34, Y + R * .62, 8 - R * .72), (8 + R * .06, Y + R * .74, 8 - R * .66), R * .2, .6, 'marble_gleam', glow=6); m.box((8 + R * .3, Y - R * .5, 8 - R * .87), (8 + R * .48, Y - R * .28, 8 - R * .7), 'bone_dark', (0, -20, 25)); return m
def beam():
    """One block of moonlight: nested open prisms, three blocks wide."""
    m = Sculpt(1)
    for R in (21, 15, 9):
        w = R * math.tan(math.pi / 8)
        for k in range(4): m.box((8 - w, 0, 8 - R), (8 + w, 16, 8 + R), 'moonbeam', (0, 45 * k, 0), (8, 8, 8), glow=15, faces='ns', uv=[2, 0, 14, 16])
    return m

# ---------------------------------------------------------------- in the hand
def twig(m): m.path([(1.5, 13.4, 8), (6, 14.4, 7.4), (11, 13.8, 8.4), (15, 14.8, 8)], 1.7, 1.2, 'root_wood'); m.limb((6, 14.4, 7.4), (7.4, 16, 5), .9, .9, 'root_wood')
def item_models():
    m = Sculpt(201); mushroom(m, (7, 7), 8, 5.6, (.5, .2)); mushroom(m, (12.4, 11.4), 4.4, 3, (.7, .4)); yield 'pale_mushroom', m, dict(size=.95, at=(0, 1, 0), hold=.55, ground=.5, fixed=.9)
    m = Sculpt(202); m.path([(8.6, -5, 8.2), (7.4, 1, 8.2), (8, 7.6, 7.6)], 1.1, .9, 'moon_stem'); m.box((8, -5.6, 7.6), (9.2, -4.8, 8.8), 'fresh_cut'); bloom(m, (8, 7.8, 7.6), 160, 28, 6, .6); leaf(m, (7.6, 0, 8.2), 60, 7, 2.2, 'moon_stem'); leaf(m, (7.6, 2, 8.2), 250, 6, 2, 'moon_stem'); yield 'moon_bloom', m, dict(gui=(12, 200, -18), size=.92, at=(0, 2, 0), hold=.6, ground=.5, fixed=.9, lift=2)
    m = Sculpt(203); r = m.r
    for i, (a, k) in enumerate(((0, 1.), (-24, .86), (26, .88), (-46, .66), (48, .7))):         # a bundle, tied at the foot
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); q = [(8 + s * 14 * k * t, 1 + 14.6 * k * t * c, 8 - 1.2 + i * .5 + 2.6 * t * t * (1 if i % 2 else -1)) for t in (0, .36, .7, 1)]; u = (0, 8)[i % 2]
        for j, (p, e) in enumerate(zip(q, q[1:])):                                              # these stand upright and show their face
            L = math.dist(p, e); mid = [(x + y) / 2 for x, y in zip(p, e)]; rz = -math.degrees(math.atan2(e[0] - p[0], e[1] - p[1])); rx = math.degrees(math.atan2(e[2] - p[2], e[1] - p[1])); m.box((mid[0] - 3.4, mid[1] - L / 2 - .1, mid[2] - .2), (mid[0] + 3.4, mid[1] + L / 2 + .1, mid[2] + .2), 'gloom_frond', (rx, 0, rz), faces='ns', uv=[u, 16 * (j + 1) / 3, u + 7, 16 * j / 3]); m.box((mid[0] - .4, mid[1] - L / 2, mid[2] - .5), (mid[0] + .4, mid[1] + L / 2, mid[2] + .5), 'gloom_stem', (rx, 0, rz))
        e = q[-1]; m.box([x - .9 for x in e], [x + .9 for x in e], 'gloom_tip', (0, 20, a), glow=10)
    m.box((6.6, 0, 6.2), (9.4, 2.4, 9.8), 'gloom_stem'); m.box((6.2, 1, 5.8), (9.8, 1.9, 10.2), 'split_wood'); yield 'gloom_fern', m, dict(gui=(10, 200, -10), size=.95, hold=.6, ground=.5, fixed=.9)
    m = Sculpt(204); twig(m); r = m.r
    for x, L in ((3.4, 6), (5.4, 10.5), (7.4, 8), (9.2, 12.4), (11.2, 7), (13, 9.4)):
        y = 14; X, Z = x, 8 + r.uniform(-1.2, 1.2)
        while y > 14 - L: q = (x + r.uniform(-.5, .5), y - 3, 8 + r.uniform(-1.2, 1.2)); m.limb((X, y, Z), q, 1.1, 1.1, 'lantern_moss', over=.1); X, y, Z = q
        m.box((X - 1.1, y - 1.9, Z - 1.1), (X + 1.1, y + .3, Z + 1.1), 'lantern_bead', (0, r.uniform(0, 90), 0), glow=14)
    yield 'lantern_moss', m, dict(gui=(10, 205, 0), size=.95, at=(0, 0, 0), hold=.6, ground=.5, fixed=.9)
    m = Sculpt(205); g = SIGNS[0]; S = 1.7; O = 8 - 3.5 * S; hot = lambda x, y: g[y][x] == '#'                                                                                  # a shard of charred bark, standing
    m.box((2, 1.6, 7), (14, 13.6, 9.4), 'plain_bark', (0, 0, 4)); m.box((3, .4, 7.2), (11.4, 15.4, 9.2), 'plain_bark', (0, 0, 4)); m.box((11, 3, 7.3), (15, 10, 9), 'rune_char', (0, 0, -14))
    for x, y, w, h in rects(hot): m.box((O + x * S, 16 - O - (y + h) * S, 6.4), (O + (x + w) * S, 16 - O - y * S, 7), 'rune_ember', glow=14, faces='n')
    for x, y, w, h in rects(lambda x, y: not hot(x, y) and (x, y) not in {(0, 0), (6, 0), (0, 6), (6, 6)}): m.box((O + x * S, 16 - O - (y + h) * S, m.r.uniform(5.2, 5.9)), (O + (x + w) * S, 16 - O - y * S, 7.1), 'rune_char')
    yield 'burnt_rune', m, dict(gui=(12, 200, 0), size=.98, hold=.55, ground=.45, fixed=.9)
    yield 'web_lamp', lamp(False), dict(size=.95, at=(0, 2.4, 0), hold=.55, ground=.5, fixed=.9)
    yield 'star_stone', drum(True), dict(size=.68, hold=.4, ground=.3, fixed=.6, gui=(24, 200, 0))
    m = Sculpt(206); fern(m, (8, 0, 8), 6, 11, 11, 10, 'bracken_frond', (0,), stem='bracken_stem'); yield 'bracken', m, dict(size=.75, at=(0, 1, 0), hold=.45, ground=.4, fixed=.8)
    yield 'root_tangle', tangle(1), dict(size=.85, at=(0, 2.6, 0), hold=.5, ground=.45, fixed=.8)
    yield 'shelf_fungus', shelf(1), dict(gui=(26, 205, 0), size=.85, at=(-1, -.6, 0), hold=.5, ground=.45, fixed=.85)
    yield 'broken_broom', broom(0), dict(gui=(38, 235, 0), size=.55, at=(0, 1.6, 0), hold=.45, ground=.35, fixed=.55)
    yield 'egg_sac', eggs(1), dict(size=.68, at=(0, 1.6, 0), hold=.42, ground=.35, fixed=.7)
    yield 'cocoon', cocoon(0), dict(gui=(36, 240, 0), size=.48, at=(0, .6, 0), hold=.3, ground=.25, fixed=.45)
    yield 'old_bones', bones(4), dict(gui=(20, 215, 0), size=.46, at=(0, -.8, 0), hold=.3, ground=.25, fixed=.45)
    yield 'giant_marble', marble(2), dict(gui=(18, 200, 0), size=.56, at=(0, -2.6, 0), hold=.36, ground=.3, fixed=.6)
    yield 'forest_trace', trace(2), dict(gui=(40, 215, 0), size=.95, at=(0, 2.6, 0), hold=.5, ground=.5, fixed=.8)
    yield 'hermit_scraps', scraps(3), dict(size=1.1, at=(0, 2.4, 0), hold=.6, ground=.55, fixed=1.)

# ---------------------------------------------------------------- files
FACE = (('north', 0), ('east', 90), ('south', 180), ('west', 270))
ref = lambda n, y=0: {'model': NS + 'block/' + n, **({'y': y} if y else {})}
def spin(names): return [ref(n, y) for n in names for y in (0, 90, 180, 270)]
KINDS = {'root_tangle': tangle, 'shelf_fungus': shelf, 'broken_broom': broom, 'egg_sac': eggs, 'cocoon': cocoon, 'old_bones': bones, 'giant_marble': marble, 'hermit_scraps': scraps, 'forest_trace': trace}      # each has six kinds
def models():
    for d in ('models', 'blockstates', 'items'): shutil.rmtree(A / d, ignore_errors=True)
    size = {}; put = lambda n, m, **k: size.__setitem__(n, m.save(n, **k))
    for n, l in SHROOMS.items():
        m = Sculpt(30 + ord(n)); [mushroom(m, *q) for q in l]; put('pale_mushroom_' + n, m, particle='pale_mushroom_cap')
    js({'variants': {'': spin([f'pale_mushroom_{n}' for n in SHROOMS])}}, 'blockstates/pale_mushroom.json')
    for n in 'abc': put('moon_bloom_' + n, moon(n), particle='moon_petal', ao=False)
    js({'variants': {'': spin([f'moon_bloom_{n}' for n in 'aacb'])}}, 'blockstates/moon_bloom.json')
    for n, k, L, H, w in (('a', 6, 7, 8.6, 6.4), ('b', 7, 8.6, 11, 7), ('c', 5, 5.6, 6, 5.4)): m = Sculpt(50 + ord(n)); fern(m, (8, 0, 8), k, L, H, w, 'gloom_frond', (0, 8), 'gloom_tip', 'gloom_stem', wide=7); put('gloom_fern_' + n, m, particle='gloom_stem', ao=False)
    js({'variants': {'': spin([f'gloom_fern_{n}' for n in 'abc'])}}, 'blockstates/gloom_fern.json')
    for n, k, L, H, w, t in (('a', 6, 13, 13, 11, 'bracken_frond'), ('b', 5, 15, 16, 12, 'bracken_frond'), ('c', 5, 12, 9, 10, 'bracken_dry')): m = Sculpt(55 + ord(n)); fern(m, (8, 0, 8), k, L, H, w, t, (0,), stem='bracken_stem'); put('bracken_' + n, m, particle='bracken_stem', ao=False)
    js({'variants': {'': spin([f'bracken_{n}' for n in 'abc'])}}, 'blockstates/bracken.json')
    for t in ('body', 'tip'):
        for n in 'abc': m = Sculpt(60 + ord(n) + 9 * (t == 'tip')); strands(m, (5, 4, 6)['abc'.index(n)], t == 'tip'); put(f'lantern_moss_{t}_{n}', m, particle='lantern_moss', ao=False)
    js({'variants': {f'tip={v}': spin([f'lantern_moss_{t}_{n}' for n in 'abc']) for t, v in (('body', 'false'), ('tip', 'true'))}}, 'blockstates/lantern_moss.json'); v = {}
    for i in range(6):
        put(f'burnt_rune_{i}', rune(i), particle='rune_char')
        for f, y in FACE: v[f'facing={f},rune={i}'] = ref(f'burnt_rune_{i}', y)
    js({'variants': v}, 'blockstates/burnt_rune.json'); put('web_lamp_hanging', lamp(True), particle='web_lamp'); put('web_lamp_ground', lamp(False), particle='web_lamp')
    js({'variants': {f'hanging={"true" if h else "false"}': spin(['web_lamp_hanging' if h else 'web_lamp_ground']) for h in (0, 1)}}, 'blockstates/web_lamp.json'); v = {}
    for l in (0, 1):
        for h in (0, 1): put('star_stone' + '_lit' * l + '_turning' * h, drum(l, h), particle='star_drum')
    for i in range(4): put(f'star_clue_{i}', carved(i), particle='minecraft:block/tuff')
    for f, y in FACE:
        for i in range(4):
            for l in ('false', 'true'):
                for h in ('false', 'true'):
                    v[f'facing={f},fixed=false,lit={l},star={i},turning={h}'] = ref('star_stone' + '_lit' * (l == 'true') + '_turning' * (h == 'true'), (y + 90 * i + (270 if h == 'true' else 0)) % 360); v[f'facing={f},fixed=true,lit={l},star={i},turning={h}'] = ref(f'star_clue_{i}', y)
    js({'variants': v}, 'blockstates/star_stone.json'); v = {}
    for l in (0, 1):
        put('willow_knot' + '_lit' * l, knot(l), particle='willow_bark')
        for f, y in FACE: v[f'facing={f},lit={"true" if l else "false"}'] = ref('willow_knot' + '_lit' * l, y)
    js({'variants': v}, 'blockstates/willow_knot.json')
    for n, make in KINDS.items():
        v = {}
        for i in range(6):
            put(f'{n}_{i}', make(i))
            for f, y in FACE: v[f'facing={f},kind={i}'] = ref(f'{n}_{i}', y)
        js({'variants': v}, f'blockstates/{n}.json')
    v = {}
    for i in range(6):
        for l in (0, 1):
            put(f'star_line_{i}' + '_lit' * l, star_line(i, l))
            for f, y in FACE: v[f'facing={f},kind={i},lit={"true" if l else "false"}'] = ref(f'star_line_{i}' + '_lit' * l, y)
    js({'variants': v}, 'blockstates/star_line.json'); put('moonbeam', beam(), ao=False); js({'variants': {'': ref('moonbeam')}}, 'blockstates/moonbeam.json')
    js({'textures': {'particle': 'minecraft:block/packed_ice'}}, 'models/block/unseen_bridge.json'); js({'variants': {'': ref('unseen_bridge')}}, 'blockstates/unseen_bridge.json')
    for n, m, k in item_models(): js({**m.model(display=shown(**k)), 'gui_light': 'side'}, f'models/item/{n}.json'); js({'model': {'type': 'minecraft:model', 'model': NS + 'item/' + n}}, f'items/{n}.json'); size['item ' + n] = len(m.el)
    return size

def main():
    textures(); s = models(); import items3d; items3d.main(); return s
if __name__ == '__main__':
    s = main(); print(', '.join(f'{k} {v}' for k, v in s.items()))
    if 'sheet' in sys.argv: import render; render.sheet(sys.argv[-1])
