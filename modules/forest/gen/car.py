"""The runaway car: a small old saloon, gone wild. Front is -z (south at yaw 0). Texture and shape are our own."""
import math, random, sys
from PIL import Image
from geo import Model, save_anims, A

def rgb(h, a=255): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
P = {'blue': (0, 0), 'cream': (64, 0), 'glass': (0, 64), 'tyre': (32, 64), 'hub': (64, 64), 'chrome': (80, 64), 'lamp': (96, 64), 'red': (112, 64), 'moss': (64, 80), 'dark': (96, 80), 'grille': (0, 96), 'seat': (32, 96)}
def texture():
    r = random.Random(8); im = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); gl = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    def paint(x0, y0, w, h, tones, blobs, low=None):
        for y in range(h):
            for x in range(w): im.putpixel((x0 + x, y0 + y), rgb(tones[1]))
        for _ in range(blobs):
            x, y, c = r.randrange(w), r.randrange(h), r.choice(tones)
            for a in range(r.randint(2, 6)):
                for b in range(r.randint(1, 2)): im.putpixel((x0 + (x + a) % w, y0 + (y + b) % h), rgb(c))
    paint(0, 0, 64, 64, ['6FA3A8', '7FB4B6', '8CC0C0', '78AAAD'], 60); paint(64, 0, 64, 64, ['D8CFB4', 'E4DCC4', 'EDE6D2', 'CFC5A8'], 50)
    for ox in (0, 64):                                       # rust and scratches
        for _ in range(26):
            x, y = r.randrange(60), r.randrange(58)
            for a in range(r.randint(1, 4)):
                for b in range(r.randint(1, 5)):
                    if r.random() < .75: im.putpixel((ox + x + a, y + b), rgb(r.choice(['7A4226', '94532C', '5E321E'])))
        for _ in range(7):
            x, y = r.randrange(40), r.randrange(62)
            for a in range(r.randint(6, 18)): im.putpixel((ox + x + a, y + a // 7), rgb('B9D3D2' if ox == 0 else 'B7AD92'))
    for y in range(32):                                      # glass, cracked
        for x in range(32): im.putpixel((x, 64 + y), rgb('2C3B40' if (x + y) % 11 > 2 else '43565B'))
    for k in range(7):
        a = k * .9; 
        for d in range(1, 13): x, y = int(20 + d * math.cos(a)), int(11 + d * math.sin(a) * .8); im.putpixel((max(0, min(31, x)), 64 + max(0, min(31, y))), rgb('C9DADB'))
    paint(32, 64, 32, 32, ['1B1A1C', '242326', '2E2C30'], 30)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5); im.putpixel((64 + x, 64 + y), rgb('9A9EA0' if d < 3 else 'C4C8C8' if d < 6 else '6B6E70')); im.putpixel((80 + x, 64 + y), rgb(['8F9496', 'B9BEBF', 'DDE1E0'][min(2, y // 3 % 3)]))
            c = 'FFF6D0' if d < 4 else 'FFE08A' if d < 6.5 else 'B9BEBF'; im.putpixel((96 + x, 64 + y), rgb(c)); im.putpixel((112 + x, 64 + y), rgb('8E2F2A' if (x + y) % 5 else 'B5463C'))
            if d < 6.5: gl.putpixel((96 + x, 64 + y), rgb(c))
    paint(64, 80, 32, 16, ['56682F', '677B3A', '7C8E48', '46562A'], 40); paint(96, 80, 32, 16, ['1C1B1E', '232226', '161518'], 10); paint(32, 96, 32, 16, ['5A3426', '6B4030', '4A2A1E'], 12)
    for y in range(16):
        for x in range(32): im.putpixel((x, 96 + y), rgb('1E1F22' if y % 3 else 'A9AEB0'))
    for x in range(128):                                     # the light of a lamp: only in the glow mask, so the body pass leaves it out
        for y in range(16):
            far = x / 127; half = 1.6 + 6.2 * far; e = max(0, 1 - abs(y - 7.5) / half); v = int(105 * (1 - far) ** 1.3 * e ** 1.2)
            if v > 1: gl.putpixel((x, 112 + y), rgb('FFE9A8', v))
    d = A / 'textures/entity'; d.mkdir(parents=True, exist_ok=True); im.save(d / 'flying_car.png', optimize=True); gl.save(d / 'flying_car_glowmask.png', optimize=True); return im, gl

def build():
    r = random.Random(2); m = Model('flying_car', (128, 128)); size = {'blue': (64, 64), 'cream': (64, 64), 'glass': (32, 32), 'tyre': (32, 32), 'hub': (16, 16), 'chrome': (16, 16), 'lamp': (16, 16), 'red': (16, 16), 'moss': (32, 16), 'dark': (32, 16), 'grille': (32, 16), 'seat': (32, 16)}
    def t(n, fit=False):
        X, Y = P[n]; W, H = size[n]
        return (lambda f, w, h: (X, Y, W, H)) if fit else (lambda f, w, h: (X + r.uniform(0, max(0, W - w)), Y + r.uniform(0, max(0, H - h)), min(w, W), min(h, H)))
    m.bone('root', None, (0, 0, 0)); m.bone('body', 'root', (0, 8, 0), (0, 0, 0))
    q = lambda b, o, s, n, rot=None, fit=False: m.cube(b, o, s, t(n, fit), rot)
    q('body', (-13, 6, -31), (26, 9, 62), 'blue'); q('body', (-12, 15, -31), (24, 3, 23), 'blue', (-4, 0, 0)); q('body', (-12, 15, 17), (24, 3, 14), 'blue', (3, 0, 0))
    q('body', (-9, 4.5, -29), (18, 2, 58), 'dark')
    for x in (-14, 9.5): q('body', (x, 11, -32), (4.5, 6, 64), 'blue')                     # wings
    for x in (-14, 10): q('body', (x, 16, 22), (4, 3.5, 10), 'blue', (6, 0, 0))            # small fins
    q('body', (-11.5, 15, -9), (23, 1.5, 28), 'seat'); q('body', (-10, 16, -1), (8, 7, 3), 'seat', (-10, 0, 0)); q('body', (2, 16, -1), (8, 7, 3), 'seat', (-10, 0, 0)); q('body', (-10, 15, 11), (20, 7, 3), 'seat', (-10, 0, 0))
    q('body', (-11, 16.5, -9.2), (22, 11, 1), 'glass', (-24, 0, 0), True); q('body', (-10.5, 17, 16), (21, 9, 1), 'glass', (18, 0, 0), True)
    for x in (-11.8, 10.8): q('body', (x, 17, -5.5), (1, 8.5, 10), 'glass'); q('body', (x, 17, 6), (1, 8.5, 9), 'glass'); q('body', (x - .2, 16, 4.6), (1.4, 10.5, 1.6), 'blue')
    for x in (-12, 10.4): q('body', (x, 16, -8.6), (1.6, 12, 1.6), 'blue', (-24, 0, 0)); q('body', (x, 16, 15.6), (1.6, 10.5, 1.8), 'blue', (18, 0, 0))
    q('body', (-12, 25.4, -6), (24, 2, 20), 'cream'); q('body', (-10.5, 27.2, -4.5), (21, 1, 17), 'cream')
    q('body', (-8, 8, -31.8), (16, 5, 1), 'grille', None, True); q('body', (-15, 6, -34), (30, 3, 2), 'chrome', (0, 0, -3)); q('body', (-15, 6, 32), (30, 3, 2), 'chrome', (0, 0, 4))
    for x in (-13.8, 9.8): q('body', (x, 11.5, 31.6), (4, 4, 1), 'red')
    m.bone('lamps', 'body', (0, 14, -30))
    for x in (-14.2, 8.2): q('lamps', (x, 11, -33.4), (6, 6, 2), 'chrome'); m.cube('lamps', (x + .5, 11.5, -33.9), (5, 5, 1), {'north': (96, 64, 16, 16)})
    m.bone('beam', 'lamps', (0, 14, -34))
    for x in (-11.2, 11.2):
        for a in (0, 60, 120): m.cube('beam', (x, -4, -130), (.01, 36, 96), {'east': (0, 112, 128, 16)}, (0, 0, a), (x, 14, -34))
    m.bone('door', 'body', (13, 14, -8), (0, 34, 0)); q('door', (12.8, 7, -8), (1.2, 9.5, 13), 'blue'); q('door', (12.6, 16.5, -7), (.8, 8, 11), 'glass'); q('door', (13.9, 13.5, 1), (.8, 1, 2.5), 'chrome')
    m.bone('bonnet', 'body', (0, 18, -9), (0, 0, 0)); q('bonnet', (-11, 17.6, -30), (22, 1.2, 21), 'blue', (-3, 0, 2))
    for n, x, z in (('fl', 11, -20), ('fr', -14.5, -20), ('bl', 11, 19), ('br', -14.5, 19)):
        b = m.bone('wheel_' + n, 'root', (x + 1.75, 6, z), (0, 0, 14 if n == 'fr' else 0))
        for a in (0, 45, 90, 135): m.cube(b, (x + a / 1500, 1.3, z - 1.95), (3.5, 9.4, 3.9), t('tyre'), (a, 0, 0), (x + 1.75, 6, z))
        m.cube(b, (x - .3 if x < 0 else x + 2.8, 3.5, z - 2.5), (1, 5, 5), t('hub', True), (22, 0, 0), (x + 1.75, 6, z))
    for x, y, z, s in ((-8, 28, 2, 9), (2, 28, 6, 6), (-13.5, 17, -24, 5), (5, 18, -26, 7), (9, 19, 24, 5), (-5, 18, 22, 8)): q('body', (x, y, z), (s, 1, s * .8), 'moss', (0, r.uniform(0, 60), 0))
    for x in (-9.5, 8.3): q('body', (x, 29, -5), (1.2, 1.2, 17), 'chrome', (0, 0, 0))                   # the roof rack, bent by a branch
    for k, z in enumerate((-4, 0, 4, 8, 11)): q('body', (-10.5, 29.6 + (k % 2) * .3, z), (21, .9, 1.1), 'chrome', (0, (0, 4, -14, 9, 0)[k], (0, 2, -8, 5, 0)[k]))
    for x in (-9, 8.4): q('body', (x, 27.6, -4), (.9, 2, .9), 'dark'); q('body', (x, 27.6, 10), (.9, 2, .9), 'dark')
    for k in range(8):                                                                                  # steering wheel, lever and a seat that lost its stuffing
        a = k * math.pi / 4; c = (-5.5 + 3.3 * math.cos(a), 20.2 + 3.3 * math.sin(a), -5.4); m.cube('body', (c[0] - 1.4, c[1] - .35, c[2] - .35), (2.8, .7, .7), t('dark'), (0, 0, -math.degrees(a) + 90))
    q('body', (-5.9, 19.8, -8.6), (.8, .8, 3.4), 'chrome', (18, 0, 0)); q('body', (-8.5, 19.9, -5.6), (6, .6, .5), 'chrome'); q('body', (-.4, 16, -3.6), (.7, 5, .7), 'chrome', (-14, 0, 8)); q('body', (-.9, 20.4, -4.4), (1.7, 1.7, 1.7), 'dark')
    for o, s_, a in (((-8, 20, -2), (3, 2, 1.4), 20), ((4, 17, -2.2), (4, 1.6, 1.6), -14), ((-3, 20, 10.2), (5, 1.8, 1.4), 8)): q('body', o, s_, 'cream', (0, 0, a))
    for x0, x1, y, z0, z1 in ((-12.6, -11.2, 24.9, -5, 12), (11.2, 12.6, 24.9, 1, 13), (-14.4, -13.4, 15.6, 14, 31), (13.2, 14.6, 15.6, 4, 30), (-10, 9, 26.6, 13, 14.8)):    # moss in the gutters and along the edges
        for k in range(5): u, v = k / 5, (k + 1) / 5; q('body', (x0, y + r.uniform(-.3, .3), z0 + (z1 - z0) * u) if z1 - z0 > 4 else (x0 + (x1 - x0) * u, y, z0), (x1 - x0, r.uniform(1.2, 2.4), (z1 - z0) / 5) if z1 - z0 > 4 else ((x1 - x0) / 5, r.uniform(1, 2.2), z1 - z0), 'moss')
    for k in range(6):                                                                                  # brambles have closed over the back
        x = -13 + 5.2 * k + r.uniform(-2, 2); u = lambda a: r.uniform(-a, a); p = [(x + u(4), 1, 37 + u(2)), (x + u(4), 11 + u(2), 35.5 + u(1)), (x + u(5), 20.5, 30 + u(2)), (x + u(6), 27.5 + u(1), 20 + u(4)), (x + u(7), 29, 12 + u(8))][:(5, 3, 4, 5, 3, 4)[k]]
        for a, b in zip(p, p[1:]):
            d = [v - u for u, v in zip(a, b)]; L = math.sqrt(sum(v * v for v in d)); c = [(u + v) / 2 for u, v in zip(a, b)]; m.cube('body', (c[0] - L / 2 - .3, c[1] - .7, c[2] - .7), (L + .6, (1.8, 1.1)[k % 2], (1.8, 1.1)[k % 2]), t('seat'), (0, math.degrees(math.asin(max(-1, min(1, -d[2] / L)))), -math.degrees(math.atan2(d[1], d[0]))), c)
            for g in range(2): u = r.random(); w = [s + v * u for s, v in zip(a, d)]; q('body', (w[0] - 1.6, w[1] - .3, w[2] - 1.2), (3.2, .7, 2.6), 'moss', (r.uniform(-40, 40), r.uniform(0, 90), r.uniform(-40, 40)))
    return m
def anims():
    S = 'easeInOutSine'; sh = lambda a, n, L, ax: {round(L * k / n, 3): tuple((a * (1 if k % 2 else -1) if 0 < k < n else 0) if i == ax else 0 for i in range(3)) for k in range(n + 1)}
    pos = lambda a, n, L: {round(L * k / n, 3): (0, a * (k % 2), 0) for k in range(n + 1)}
    return {'sleep': {'loop': True, 'length': 6., 'bones': {'root': {'rotation': {0.: (-3, 0, 4)}}, 'body': {'position': {0.: (0, 0, 0), 3.: (0, -.25, 0, S), 6.: (0, 0, 0, S)}}}},
            'awake': {'loop': True, 'length': 1., 'bones': {'body': {'position': pos(.35, 10, 1.), 'rotation': {0.: (0, 0, 0), .5: (.5, 0, .4, S), 1.: (0, 0, 0, S)}}, 'bonnet': {'rotation': {0.: (0, 0, 0), .5: (-1.5, 0, 0, S), 1.: (0, 0, 0, S)}}}},
            'wake': {'length': 1.6, 'bones': {'root': {'rotation': {0.: (-3, 0, 4), .3: (-7, 0, 6, 'easeOutCubic'), .55: (3, 0, -3, 'easeInOutCubic'), .8: (0, 0, 0, S)}}, 'body': {'rotation': sh(2.2, 20, 1.6, 2)}, 'bonnet': {'rotation': {0.: (0, 0, 0), .4: (-24, 0, 0, 'easeOutCubic'), .7: (0, 0, 0, 'easeInQuad'), .85: (-8, 0, 0, 'easeOutQuad'), 1.: (0, 0, 0, 'easeInQuad')}}, 'door': {'rotation': {0.: (0, 0, 0), .5: (0, 30, 0, S), .8: (0, -34, 0, 'easeInQuad'), 1.6: (0, 0, 0, S)}}}},
            'cough': {'length': .9, 'bones': {'body': {'rotation': sh(1.6, 12, .9, 0)}, 'bonnet': {'rotation': {0.: (0, 0, 0), .2: (-10, 0, 0, 'easeOutQuad'), .4: (0, 0, 0, 'easeInQuad')}}}}}
def main(): t, g = texture(); m = build(); m.save((6, 4, 1)); a = anims(); save_anims('flying_car', a); return m, a, t, g
if __name__ == '__main__':
    import numpy as np, geo
    m, a, t, g = main(); W, H = 700, 420; out = Image.new('RGB', (2 * W, 2 * H))
    for i, (cam, yaw, pitch, an, tt) in enumerate((((4, 2.6, 4.5), 138, 14, None, 0), ((-6, 1.6, 0), 270, 4, 'sleep', 0), ((-4, 3, -4.5), 318, 18, None, 0), ((0, 1.8, 6), 180, 4, 'wake', .4))):
        z, img = geo.draw(geo.pose(m, a.get(an), tt), t, cam, yaw, pitch, 50, (W, H), glow=g); bg = np.where(z[..., None] < 1e8, img * 1.3, .5); out.paste(Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)), (i % 2 * W, i // 2 * H))
    out.save(sys.argv[1])
