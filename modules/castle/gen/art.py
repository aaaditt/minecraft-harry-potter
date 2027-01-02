"""Draws every texture and writes the models, block states and items of the castle's own blocks. All art is original, drawn here from simple shapes. Run: python art.py"""
from pathlib import Path
from modelkit import *
VAN.update(spruce='spruce_planks', dark='dark_oak_planks', darklog='stripped_dark_oak_log', bricks='stone_bricks', walnut_='dark_oak_planks')
# ---- floating candle: wax with runs down its side, a flame that needs no draught
w = flat('efe6cf', n=5)
for x in range(16): w[:, x, :3] *= .84 + .16 * math.sin((x + .5) / 16 * math.pi); w[2 + (x * 5) % 7:, x, :3] *= .95
png('candle_wax', w); f = Pad(16, 16); f.p([(8, 0), (11, 6), (10.6, 10), (8, 13), (5.4, 10), (5, 6)], 'f7a23c'); f.p([(8, 3.4), (9.8, 7.4), (9.4, 10.4), (8, 12), (6.6, 10.4), (6.2, 7.4)], 'fff0a8'); f.r(7.5, 11, 8.5, 16, '3a2a20'); png('candle_flame', f.out())
for i, L_ in enumerate((5.4, 7.6, 10)):                               # three lengths; tapered, with runs of wax, a bent wick and a small solid flame
    m = M(f'floating_candle_{i}'); y = 10 - L_; m.b(7.2, y, 7.2, 8.8, y + 1, 8.8, 'wax'); m.b(7.05, y + 1, 7.05, 8.95, 8, 8.95, 'wax'); m.b(6.9, 8, 6.9, 9.1, 10, 9.1, 'wax', glow=9)
    for x, z, a_, b_ in ((6.7, 7.4, 6.8, 9.8), (8.9, 8, 5 - i, 9.6), (7.6, 6.7, 7.4, 9.9), (8.1, 9, 6, 9.7)): m.b(x, a_, z, x + .5, b_, z + .5, 'wax')
    m.b(7.9, 10, 7.9, 8.1, 10.8, 8.1, 'ink'); m.b(7.35, 10.6, 7.35, 8.65, 11.9, 8.65, 'fire', glow=15); m.b(7.55, 11.8, 7.55, 8.45, 13, 8.45, 'ember', glow=15); m.b(7.78, 12.9, 7.78, 8.22, 14, 8.22, 'ember', glow=15); m.save(gui=1.05)
js('blockstates/floating_candle.json', {'variants': {f'length={i}': {'model': T(f'floating_candle_{i}')} for i in range(3)}}); item('floating_candle', T('floating_candle_2'))

# ---- pensieve: a wide stone bowl with carved signs round the rim, on a foot; silver light turns slowly inside
s = flat('8d8f90', n=9, seed=3); s[0] *= 1.12; s[15] *= .75; png('pensieve_stone', s); r = flat('7c7e82', n=7, seed=4)
for x, m in ((1, 0b11101), (4, 0b10111), (7, 0b11011), (10, 0b01110), (13, 0b10101)):
    for i in range(5): r[5 + i, x:x + (2 if m >> i & 1 else 1), :3] = (72, 78, 92)
r[3] = r[12] = C('5c5e64'); png('pensieve_rim', r); fr = []
for k in range(16):
    a = np.zeros((16, 16, 4))
    for x in range(16):
        for y in range(16): d, t = math.hypot(x - 7.5, y - 7.5), math.atan2(y - 7.5, x - 7.5); q = .5 + .5 * math.sin(2 * t + d * .9 - k / 16 * 2 * math.pi); a[y, x] = C('5a6e9c') * (1 - q) + C('eef4ff') * q
    fr.append(a)
png('pensieve_light', np.concatenate(fr)); js('textures/block/pensieve_light.png.mcmeta', {'animation': {'frametime': 4, 'interpolate': True}})
R = {'*': '#r', 'up': '#s', 'down': '#s'}
model('pensieve', {'s': T('pensieve_stone'), 'r': T('pensieve_rim'), 'w': T('pensieve_light'), 'particle': T('pensieve_stone')}, [
    el([4, 0, 4], [12, 2, 12], '#s'), el([6, 2, 6], [10, 5, 10], '#s'), el([4, 5, 4], [12, 7, 12], '#s'), el([2, 7, 2], [14, 8, 14], '#s'), el([1, 8, 1], [15, 13, 3], R), el([1, 8, 13], [15, 13, 15], R), el([1, 8, 3], [3, 13, 13], R), el([13, 8, 3], [15, 13, 13], R),
    el([3, 11, 3], [13, 11.5, 13], '#w', ['up'], light_emission=10)])
js('blockstates/pensieve.json', {'variants': {'': {'model': T('pensieve')}}}); item('pensieve')

# ---- the four crests, 32 x 32, on banners 32 x 64: lion, badger, eagle, serpent
def lion(p, o, c, d):
    m = 'b9781f'
    for i in range(16):                                             # ragged mane, longer below
        a = i / 16 * 2 * math.pi; R_ = (15 if i % 2 else 12) + 1.6 * max(0, math.sin(a)); p.p([(16 + R_ * math.cos(a), 15.4 + R_ * math.sin(a)), (16 + 8 * math.cos(a + .42), 15.4 + 8 * math.sin(a + .42)), (16 + 8 * math.cos(a - .42), 15.4 + 8 * math.sin(a - .42))], m)
    p.e(16, 15.4, 10.8, 10.8, m)
    for x in (9, 23): p.e(x, 8, 2.9, 2.9, c); p.e(x, 8.3, 1.4, 1.4, d)
    p.p([(8.6, 12), (11, 7.6), (16, 6.6), (21, 7.6), (23.4, 12), (22, 18), (19.6, 24), (12.4, 24), (10, 18)], 'f3cd78'); p.p([(13.9, 9), (18.1, 9), (18.9, 18), (13.1, 18)], c); p.e(16, 21, 4.6, 3.6, 'fff0c8')
    for x in (11.8, 20.2): p.p([(x - 1.9, 12.4 + (x > 16) * 1), (x + 1.9, 12.4 + (x < 16) * 1), (x + 1.2, 14.6), (x - 1.2, 14.6)], d)
    p.p([(13.2, 17.4), (18.8, 17.4), (16, 20.4)], d); p.l([(16, 20), (16, 21.8), (13.4, 23)], d, .8); p.l([(16, 21.8), (18.6, 23)], d, .8)
def badger(p, o, c, d):
    p.e(7.6, 9.4, 3, 3, c); p.e(24.4, 9.4, 3, 3, c); p.e(7.6, 9.6, 1.5, 1.5, d); p.e(24.4, 9.6, 1.5, 1.5, d); p.p([(5.5, 13), (10, 6.6), (16, 5), (22, 6.6), (26.5, 13), (24, 20), (19.4, 27.4), (12.6, 27.4), (8, 20)], c)
    p.p([(8.4, 11), (12.4, 6.4), (14, 7), (14, 20), (12, 24.5), (9.6, 19)], d); p.p([(23.6, 11), (19.6, 6.4), (18, 7), (18, 20), (20, 24.5), (22.4, 19)], d); p.e(11.8, 14.6, 1.5, 1.5, 'fff6df'); p.e(20.2, 14.6, 1.5, 1.5, 'fff6df'); p.e(11.9, 14.8, .8, .8, '000000'); p.e(20.1, 14.8, .8, .8, '000000'); p.e(16, 25.4, 2.9, 2, d)
def eagle(p, o, c, d):
    for sx in (-1, 1):
        X = lambda x: 16 + sx * x
        for i in range(6): a = -.95 + i * .36; p.l([(X(3), 14), (X(3 + 12.6 * math.cos(a)), 14 + 11.4 * math.sin(a))], c if i % 2 == 0 else c, 2.5); p.l([(X(5), 14 + .4 * i), (X(3 + 11 * math.cos(a)), 14 + 10 * math.sin(a))], o, .45)
        p.l([(X(1.6), 25), (X(3.4), 28.6)], c, 1); p.l([(X(3.4), 28.6), (X(5.2), 28)], c, .8)
    p.e(16, 17, 4.2, 7, c); p.p([(12.6, 22), (19.4, 22), (21, 29.4), (18, 27.6), (16, 30.4), (14, 27.6), (11, 29.4)], c); p.e(16.4, 7.4, 3.3, 3.2, c); p.p([(13.4, 6), (9.8, 8.4), (13.4, 9.4)], d); p.e(15, 6.8, .8, .8, d); [p.l([(14, y), (16, y + 1.2), (18, y)], d, .5) for y in (14, 16.6, 19.2)]
def serpent(p, o, c, d):
    pts = [(16 + 7.4 * math.sin(t * 2 * math.pi * 1.28 + .5) * (1 - .1 * t), 7 + t * 20.4) for t in np.linspace(0, 1, 40)]; p.l(pts, d, 6.2); p.l(pts, c, 4.6)
    for x, y in pts[5::3]: p.e(x, y, .8, .8, d)
    x, y = pts[-1]; p.l([(x, y), (x - 5, y + 1.4), (x - 9, y - .6)], c, 2.2); x, y = pts[0]; p.p([(x + 3.4, y + 1), (x + 1.6, y - 3.4), (x - 4.6, y - 3.8), (x - 7.4, y - .8), (x - 4, y + 2.6)], c); p.e(x - 2.6, y - 1.2, .9, .9, d); p.l([(x - 7.2, y - .4), (x - 10, y + .4)], 'b3202c', .7); p.l([(x - 10, y + .4), (x - 11.4, y - .4)], 'b3202c', .5); p.l([(x - 10, y + .4), (x - 11.2, y + 1.6)], 'b3202c', .5)
HOUSE = {'gryffindor': (lion, 'a01c28', '7a121c', 'e6b44c', '3a1008'), 'hufflepuff': (badger, 'e0ae34', 'b98a20', 'f5efe0', '1f1b18'), 'ravenclaw': (eagle, '23478c', '18305f', 'c39561', '101c38'), 'slytherin': (serpent, '1c6340', '11432a', 'd3dade', '12261c')}
for h, (draw, base, dark, metal, ink) in HOUSE.items():
    p = Pad(32, 64, base); p.r(16, 0, 32, 64, dark) if h in ('gryffindor', 'ravenclaw') else None
    for x in (0, 30): p.r(x, 0, x + 2, 64, metal if h != 'hufflepuff' else ink)
    p.r(0, 0, 32, 3, metal if h != 'hufflepuff' else ink); p.r(3.5, 0, 4.4, 64, metal if h != 'hufflepuff' else ink); p.r(27.6, 0, 28.5, 64, metal if h != 'hufflepuff' else ink)
    q = Pad(32, 32); draw(q, base, metal, ink); im = p.im; im.alpha_composite(q.im, (0, 14 * Q)); p.d = ImageDraw.Draw(im)
    for i in range(3): p.e(9 + 7 * i, 50, 1.5, 1.5, metal if h != 'hufflepuff' else ink)
    a = np.array(p.out(), float); n_ = np.random.default_rng(5).integers(-6, 7, (64, 32, 1)); a[..., :3] = a[..., :3] * (1.04 - .24 * np.linspace(0, 1, 64)[:, None, None]) + n_
    for x in range(32): a[int(56 + abs(x - 15.5) * .5) - 2:, x, :3] = C(metal if h != 'hufflepuff' else ink)[:3]
    a[..., 3] = 255; png('banner_' + h, a); q = np.array(q.out())[..., 3] > 120; mt = {'gryffindor': 'gold', 'hufflepuff': 'ink', 'ravenclaw': 'bronze', 'slytherin': 'silver'}[h]
    mask = np.zeros((64, 32), bool); mask[14:46] = q
    def cloth(m, x0, x1, y1, y0, wave, base_, cut0=0, cut1=64, n=7, tail=True, lift=.9):
        """Folded strips of one cloth (picture rows cut0..cut1), swallow-tailed below, crest raised."""
        W, H = x1 - x0, y1 - y0
        for i in range(n):
            a_, b_ = x0 + W * i / n, x0 + W * (i + 1) / n; u = (16 - 16 * (i + 1) / n, 16 - 16 * i / n); mid = abs((i + .5) / n - .5) * 2; end = cut1 if not tail else 56 + 8 * mid; z = base_ - wave * (1 + math.sin(i * 2.1)) / 2
            lo = y1 - (end - cut0) / (cut1 - cut0) * H; m.b(a_ - .03, lo, z, b_ + .03, y1, z + .7, '@banner_' + h, uv={'north': [u[0], cut0 / 4, u[1], end / 4], 'south': [u[0], cut0 / 4, u[1], end / 4], 'east': [u[0], cut0 / 4, u[0] + .5, end / 4], 'west': [u[1] - .5, cut0 / 4, u[1], end / 4], 'up': [u[0], 0, u[1], .5], 'down': [u[0], 15.5, u[1], 16]})
        k = mask[cut0:cut1].copy(); (relief(m, '@banner_' + h, np.vstack([np.zeros((cut0, 32), bool), k]), x1, y1 + cut0 / (cut1 - cut0) * H, W / 32, H / (cut1 - cut0), base_ - wave - lift, base_ - wave * .2, 2, 32, 64) if k.any() else None)
    m = M('house_banner_' + h); m.b(-.6, 14.2, 13.4, 16.6, 15.4, 14.6, 'darklog'); [(m.ball(x, 14.8, 14, 1.1, mt), m.b(x - .3, 11, 13.7, x + .3, 14.6, 14.3, mt), m.b(x - .6, 9.6, 13.4, x + .6, 11, 14.6, mt)) for x in (-.6, 16.6)]; [m.b(x, 14, 13.2, x + 1, 15.7, 14.9, mt) for x in (1.4, 7.5, 13.6)]
    cloth(m, 1, 15, 14.4, -14, .9, 14.9); m.save(gui=.42); facing('house_banner_' + h); item('house_banner_' + h)
    # the great cloths of the halls: three blocks wide, nearly seven high, two blocks one above the other (part 0 above, part 1 three blocks below)
    m = M(f'great_banner_{h}_0'); m.b(-15, 29.4, 11.4, 31, 31, 13, 'darklog'); [(m.ball(x, 30.2, 12.2, 1.8, mt), m.b(x - .4, 20, 11.8, x + .4, 29.6, 12.6, mt), m.b(x - 1, 17, 11.2, x + 1, 20, 13.2, mt)) for x in (-14, 30)]; [m.b(x, 29, 11, x + 1.4, 31.4, 13.4, mt) for x in (-10, -2, 7.3, 16.6, 25)]
    cloth(m, -12, 28, 30, -16, 2.2, 14.6, 0, 29, 9, False, 1.4); m.save(gui=.2); m = M(f'great_banner_{h}_1'); cloth(m, -12, 28, 32, -16 - 0, 2.2, 14.6, 29, 64, 9, True, 1.4); m.save(gui=.2)
    js(f'blockstates/great_banner_{h}.json', {'variants': {f'facing={f},variant={i}': {'model': T(f'great_banner_{h}_{i}'), **({'y': r} if r else {})} for f, r in ROT.items() for i in (0, 1)}}); item('great_banner_' + h, T(f'great_banner_{h}_0'))

# ---- enchanted ceiling: slate from outside; from inside there is nothing, because only the two outward faces exist
t = flat('3c3e46', n=6, seed=8)
for y in range(16):
    for x in range(16):
        if y % 4 == 3: t[y, x, :3] *= .60
        elif (x + (y // 4 % 2) * 4) % 8 == 0: t[y, x, :3] *= .74
        if y % 4 == 0: t[y, x, :3] += 10
        t[y, x, :3] += ((x + (y // 4 % 2) * 4) // 8 * 5 + y // 4 * 3) % 7 - 3
png('ceiling_slate', t)
model('enchanted_ceiling', {'t': T('ceiling_slate'), 'particle': T('ceiling_slate')}, [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': {f: {'texture': '#t', 'cullface': f} for f in ('up', 'north')}}], ambientocclusion=False)
facing('enchanted_ceiling'); js('models/item/enchanted_ceiling.json', {'parent': 'block/cube_all', 'textures': {'all': T('ceiling_slate')}}); item('enchanted_ceiling', 'hogwarts_saga:item/enchanted_ceiling')      # in the hand it is a whole block

# ---- sixteen portraits. Each has a sitter whose head can look ahead, left, right or sleep; blinking is a texture animation
SKIN = ['e8b894', 'c98d62', '8a5a3c', 'f0cdb0', '6e4630']
WHO = [  # background top, bottom, skin, hair, robe, extras
 ('3a4a3a', '1e281e', 0, 'c9ced2', '5a2430', 'beard hat'), ('5a3a28', '2e1c14', 3, '7a3018', '28406a', 'long'), ('3a3448', '1c1826', 1, '2a2020', '7a5a20', 'ruff'), ('4a5a6a', '242e3a', 2, '15100e', '8a2a30', 'turban'),
 ('6a5030', '32240f', 3, 'd8b050', '4a2a5a', 'long crown'), ('2a3a4a', '141c26', 0, '4a3020', '3a5a3a', 'moustache'), ('4a2a2a', '241414', 4, '101010', 'c0a050', 'long ruff'), ('40484a', '1e2224', 0, 'e8e4da', '30303a', 'beard glasses'),
 ('54603a', '282e18', 1, '5a3a1c', '9a4a2a', 'hat moustache'), ('30304a', '161624', 3, 'a0a4aa', '6a2a4a', 'long veil'), ('5a4a3a', '2a2018', 2, '1a1410', '2a5a6a', 'beard'), ('2e4438', '14201a', 0, 'b04a20', '1e3a2a', 'hat long'),
 ('504038', '261e1a', 0, '9aa0a6', '6a7078', 'knight'), ('3e3e58', '1c1c2a', 1, 'e0dcd0', '484858', 'beard hat glasses'), ('26402e', '101c14', 3, '161616', '1c5a3a', 'moustache ruff'), ('584028', '2a1c10', 4, 'c8c4bc', '803038', 'veil')]
SIZE = {0: ([-3, -5, 15], [19, 21, 16]), 1: ([0, -1, 15], [16, 17, 16]), 2: ([1, 0, 15], [15, 16, 16]), 3: ([3, 2, 15], [13, 14, 16])}      # large, normal, normal, small
def sitter(i, pose, closed, bare=False):
    top, bot, sk, hair, robe, ex = WHO[i]; skin = SKIN[sk]; p = Pad(32, 32); (p.grad(top, bot), p.p([(3, 3), (9, 3), (7, 16), (3, 20)], bot), p.p([(29, 3), (24, 3), (26, 15), (29, 19)], bot)) if not bare else None
    dx = {'ahead': 0, 'left': -2.2, 'right': 2.2, 'asleep': 1.2}[pose]; dy = 1.6 if pose == 'asleep' else 0; ey = {'ahead': 0, 'left': -1, 'right': 1, 'asleep': 0}[pose]; cx, cy = 16 + dx, 14 + dy; dk = '%02x%02x%02x' % tuple(int(v * .66) for v in C(skin)[:3]); rd = '%02x%02x%02x' % tuple(int(v * .7) for v in C(robe)[:3])
    if 'long' in ex or 'veil' in ex: p.e(cx, cy + 3, 8, 10.5, hair if 'veil' not in ex else 'cfd2da')
    p.p([(4, 32), (6.5, 25), (12, 22), (20, 22), (25.5, 25), (28, 32)], robe); p.p([(13, 22), (19, 22), (16, 30)], rd); p.r(14, 19, 18, 23.5, dk)
    if 'ruff' in ex: p.e(16, 22.6, 7, 2.5, 'ece6d6'); [p.l([(10 + k * 2, 21), (10 + k * 2, 24.2)], 'b8b2a0', .4) for k in range(7)]
    if 'knight' in ex:
        p.e(cx, cy, 6.6, 8, 'a8aeb4'); p.r(cx - 6, cy - 1.6, cx + 6, cy + .4, '14161a'); p.r(cx - .7, cy - 7, cx + .7, cy + 7.4, '7c838a'); [p.e(cx + a, cy + 4, .5, .5, '3a3e44') for a in (-3.4, -2, 2, 3.4)]; p.l([(cx, cy - 8), (cx + 4, cy - 11), (cx + 8, cy - 9)], 'b3202c', 2.4)
        if not closed: [p.e(cx + a + ey, cy - .6, .8, .8, 'ffe9a0') for a in (-2.8, 2.8)]
    else:
        p.e(cx, cy - 1.6, 6.8, 7.4, hair); p.e(cx, cy + .4, 5.3, 6.6, skin); p.e(cx - 5.3 + ey * .2, cy + .8, .9, 1.5, skin); p.e(cx + 5.3 + ey * .2, cy + .8, .9, 1.5, skin); p.p([(cx - 5.4, cy - 2.6), (cx - 3, cy - 6.4), (cx + 4, cy - 6.4), (cx + 5.4, cy - 2.6), (cx + 1, cy - 4.4)], hair)
        for a in (-2.3, 2.3):
            X = cx + a + ey * .5
            if closed: p.l([(X - 1.1, cy + .2), (X, cy + .7), (X + 1.1, cy + .2)], dk, .6)
            else: p.e(X, cy + .1, 1.35, 1.1, 'f6f2ea'); p.e(X + ey * .55, cy + .1, .8, .95, '20242c')
            p.l([(X - 1.4, cy - 1.8), (X + 1.4, cy - 1.8)], hair if hair[0] in '0123456789' else dk, .6)
        p.l([(cx + ey * .8, cy + .6), (cx + .6 + ey * 1.3, cy + 2.9), (cx - .4 + ey, cy + 3)], dk, .6); p.l([(cx - 1.5 + ey, cy + 4.8), (cx + 1.5 + ey, cy + 4.8)], '7a3a34', .7)
        if 'beard' in ex: p.p([(cx - 5.2, cy + 2.6), (cx - 2, cy + 3.8), (cx + 2, cy + 3.8), (cx + 5.2, cy + 2.6), (cx + 4, cy + 9), (cx, cy + 14), (cx - 4, cy + 9)], hair); p.l([(cx - 1.4 + ey, cy + 5.2), (cx + 1.4 + ey, cy + 5.2)], '7a3a34', .7)
        if 'moustache' in ex: p.p([(cx + ey, cy + 3.2), (cx + 3.6 + ey, cy + 5), (cx + ey, cy + 4.6), (cx - 3.6 + ey, cy + 5)], hair)
        if 'glasses' in ex: [p.d.ellipse([(cx + a + ey * .5 - 1.9) * Q, (cy - 1.6) * Q, (cx + a + ey * .5 + 1.9) * Q, (cy + 2) * Q], outline='#caa24a', width=4) for a in (-2.3, 2.3)]
        if 'hat' in ex: p.p([(cx - 8, cy - 4), (cx + 8, cy - 4), (cx + 4.4, cy - 6.4), (cx + 2, cy - 14), (cx - 3.6, cy - 6.4)], robe); p.l([(cx - 4, cy - 5.8), (cx + 4.4, cy - 5.8)], 'c9a04a', 1)
        if 'crown' in ex: p.p([(cx - 5, cy - 5), (cx - 5, cy - 9), (cx - 2.5, cy - 6.8), (cx, cy - 10), (cx + 2.5, cy - 6.8), (cx + 5, cy - 9), (cx + 5, cy - 5)], 'e0b04a')
        if 'turban' in ex: p.e(cx, cy - 5.4, 7, 4, 'd8c8a0'); p.l([(cx - 6, cy - 4), (cx + 5, cy - 7.4)], 'a8986c', .7); p.e(cx, cy - 5, 1, 1.2, 'b3202c')
    a = np.array(p.out(), float)
    if bare: return a[..., 3] > 120, int(cy + 8)
    fr_ = ('8a6428', 'd3a64c', '5c4018') if i % 3 else ('4a3020', '7a5434', '2c1a10')
    a[:3] = a[:, :3] = C(fr_[1]); a[-3:] = a[:, -3:] = C(fr_[2]); a[0] = a[:, 0] = a[-1] = a[:, -1] = C(fr_[0]); a[2, 2:-2] = a[2:-2, 2] = a[-3, 2:-2] = a[2:-2, -3] = C(fr_[0]); a[..., 3] = 255
    if pose == 'asleep': a[3:-3, 3:-3, :3] *= .8
    return a
exec(open(Path(__file__).parent / 'art_pictures.py', encoding='utf-8').read())

# ---- the doors of the common rooms, 48 x 64
def door_gryffindor(bare=False, eyes=False, mouth=False):                                              # a stout lady in rose silk under an arbour
    p = Pad(48, 64); bare or (p.grad('5a6a48', '2a3020'), p.e(24, 20, 15, 16, '6e7c54')); [p.e(9 + (i * 11) % 32, 8 + (i * 7) % 12, 2.2, 1.8, c) for i, c in enumerate(['a8485a', '7d8c5c', 'c8707c', '8a9a64'] * (0 if bare else 3))]
    p.p([(6, 64), (8, 44), (16, 36), (32, 36), (40, 44), (42, 64)], 'd88a9c'); p.p([(16, 36), (32, 36), (28, 46), (20, 46)], 'efc2a4'); p.p([(18, 46), (30, 46), (34, 64), (14, 64)], 'e8a4b2'); [p.l([(12 + i * 6, 48), (10 + i * 7, 64)], 'b4687c', .8) for i in range(5)]
    p.e(9.5, 45, 5, 5.5, 'e8a4b2'); p.e(38.5, 45, 5, 5.5, 'e8a4b2'); p.e(24, 23.6, 13, 12.4, '4a2a1c'); p.e(24, 13, 6.5, 5, '4a2a1c'); p.e(24, 27.5, 11, 10, 'f0c4a8'); p.e(24, 36.4, 8, 3, 'e6b698')
    for x in (20, 28): p.e(x, 25, 1.7, 1.4, 'fbf7ee'); p.e(x, 25.1, .9, 1.2, '3a2a20'); p.l([(x - 2, 22.4), (x + 2, 22.4)], '4a2a1c', .7); p.e(x + (-2 if x < 24 else 2), 28.6, 1.8, 1.2, 'e89a8c')
    p.l([(24, 26), (24.8, 28.6), (23.6, 28.8)], 'c08a70', .7); p.p([(21, 31), (24, 30.4), (27, 31), (24, 32.8)], 'a83a44'); [p.e(17 + i * 2, 38.6 + (1.6 - abs(i - 3.5) * .4), .8, .8, 'fff6e4') for i in range(8)]; p.e(24, 9.6, 2, 1.6, 'd88a9c')
    a = np.array(p.out(), float)
    if bare: return a[..., 3] > 120
    if eyes: a[24:26, 18:22, :3] = a[24:26, 26:30, :3] = C('d8a88c')[:3]
    if mouth: a[31:33, 22:26, :3] = C('5a1a22')[:3]; a[33, 22:26, :3] = C('b8404c')[:3]
    for k, c in enumerate(('6a4a1c', 'd8a848', 'e8c068', 'a87c30', '5a3c14')): a[k] = a[:, k] = a[-1 - k] = a[:, -1 - k] = C(c)
    return a
def door_ravenclaw():                                               # aged wood without a handle; a bronze eagle holds the knocker
    p = Pad(48, 64, '4a3626')
    for i in range(6): p.r(i * 8, 0, i * 8 + .8, 64, '2a1c12'); p.r(i * 8 + 4, 0, i * 8 + 4.5, 64, '40301f')
    for y in (8, 54): p.r(0, y, 48, y + 4, '6a5a48'); [p.e(4 + i * 8, y + 2, 1.1, 1.1, 'b98f5a') for i in range(6)]
    q = Pad(32, 32); eagle(q, '4a3626', 'c39561', '4a3014'); p.im.alpha_composite(q.im, (8 * Q, 15 * Q)); p.d = ImageDraw.Draw(p.im); p.d.ellipse([18 * Q, 40 * Q, 30 * Q, 52 * Q], outline='#d8ac74', width=12); p.e(24, 51.4, 1.8, 1.8, 'd8ac74'); return np.array(p.out(), float)
def door_hufflepuff():                                              # nine great barrels in a stack
    p = Pad(48, 64, '1c140e')
    for y, off in ((56, 0), (40, 8), (24, 0), (8, 8)):
        for i in range(-1, 4):
            x = 8 + i * 16 + off; p.e(x, y, 8.2, 8.2, '6a4526'); p.e(x, y, 7, 7, '3c3a38'); p.e(x, y, 6.2, 6.2, '8a5e34'); [p.r(x + k - .25, y - 5.8, x + k + .25, y + 5.8, '5c3c1e') for k in (-4, -1.4, 1.4, 4)]; p.e(x, y, 1.2, 1.2, '2c1c10')
    p.e(24, 40, 6.2, 6.2, 'a8743f'); q = Pad(32, 32); badger(q, 'a8743f', '3a2412', 'a8743f'); s_ = q.im.resize((10 * Q, 10 * Q), Image.LANCZOS); p.im.alpha_composite(s_, (19 * Q, 35 * Q)); return np.array(p.out(), float)
def door_slytherin():                                               # damp stone, nothing to see; only the joints look a little like a snake
    r = np.random.default_rng(9); a = np.zeros((64, 48, 4)); a[..., 3] = 255
    for y in range(64):
        for x in range(48):
            row = y // 8; X = (x + (row % 2) * 8) % 48; k = (row * 7 + X // 16 * 3) % 5; c = C(['4c5250', '535956', '474d4b', '505a52', '4a5450'][k])[:3] + r.integers(-5, 6)
            if y % 8 == 7 or X % 16 == 15: c = c * .62
            elif y % 8 == 0 or X % 16 == 0: c = c * 1.12
            a[y, x, :3] = c
    for i in range(30): t = i / 29; x, y = int(24 + 9 * math.sin(t * 9)), int(8 + t * 48); a[y, x, :3] = a[y, x, :3] * .5 + np.array([30, 74, 50]) * .5
    for i in range(12): x, y = r.integers(0, 48), r.integers(20, 64); a[y:, x, :3] = a[y:, x, :3] * .8 + np.array([40, 70, 44]) * .2
    return a
exec(open(Path(__file__).parent / 'art_doors.py', encoding='utf-8').read())

# ---- school trunk: leather lid, iron corners, a brass lock
b = flat('6b4a34', n=7, seed=11); b[:, ::5] -= 14; b[0] = b[15] = C('4a4c50')
for x in (0, 1, 14, 15): b[:, x] = C('54565a')
f = b.copy(); f[4:10, 6:10] = C('c79a48'); f[6:9, 7:9] = C('2a1c10'); png('trunk_side', b); png('trunk_front', f); l = flat('7d583e', n=6, seed=12); l[[2, 3, 12, 13]] = C('54565a'); png('trunk_lid', l)
m = M('school_trunk'); [m.b(x, 0, z, x + 2, 1, z + 2, 'iron') for x in (1, 13) for z in (3, 12)]; m.b(1, 1, 3, 15, 9, 14, 'hide_y'); m.b(.6, 8.6, 2.6, 15.4, 10, 14.4, 'walnut'); m.b(1, 10, 3, 15, 12, 14, 'hide_y'); m.b(1.2, 12, 4, 14.8, 13.4, 13, 'hide_y')
for x in (3, 11.4): m.b(x, .8, 2.5, x + 1.6, 12.2, 14.5, 'walnut'); m.b(x, 12, 3.6, x + 1.6, 13.8, 13.4, 'walnut'); m.b(x - .2, 7, 2, x + 1.8, 8.6, 2.8, 'brass')
for x in (.7, 13.9): [m.b(x, y, z, x + 1.4, y + 1.6, z + 1.6, 'iron') for y in (.9, 7.2, 10.6) for z in (2.7, 12.7)]
m.b(6.8, 7, 2, 9.2, 10.6, 3, 'brass'); m.b(7.7, 8, 1.7, 8.3, 9.4, 2.2, 'ink'); [m.b(x, 5, 7, x + .8, 6, 10, 'iron') for x in (.3, 14.9)]; m.save()
facing('school_trunk'); item('school_trunk')
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:                                          # contact sheet for review
        S_ = Image.new('RGBA', (1300, 900), '#808890'); g = lambda n, w, h: Image.open(AS / f'textures/block/{n}.png').convert('RGBA')
        for i, h in enumerate(HOUSE): S_.alpha_composite(g('banner_' + h, 0, 0).resize((128, 256), 0), (10 + i * 140, 10))
        for i, fn in enumerate((door_gryffindor, door_hufflepuff, door_ravenclaw, door_slytherin)): S_.alpha_composite(Image.fromarray(fn().clip(0, 255).astype(np.uint8), 'RGBA').resize((168, 224), 0), (580 + i * 178, 10))
        for i in range(16): S_.alpha_composite(g(f'portrait_{i}_ahead', 0, 0).crop((0, 0, 32, 32)).resize((128, 128), 0), (10 + i % 8 * 134, 290 + i // 8 * 134))
        for i, p_ in enumerate(('left', 'right', 'asleep')): S_.alpha_composite(g(f'portrait_0_{p_}', 0, 0).crop((0, 0, 32, 32)).resize((128, 128), 0), (10 + i * 134, 570)); S_.alpha_composite(g(f'portrait_5_{p_}', 0, 0).crop((0, 0, 32, 32)).resize((128, 128), 0), (430 + i * 134, 570))
        for i, n in enumerate(('candle_wax', 'candle_flame', 'pensieve_stone', 'pensieve_rim', 'ceiling_slate', 'trunk_front')): S_.alpha_composite(g(n, 0, 0).crop((0, 0, 16, 16)).resize((128, 128), 0), (10 + i * 134, 710))
        S_.save(sys.argv[1])
