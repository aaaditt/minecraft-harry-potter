#!/usr/bin/env python3
"""Draws the large art of the guide: chapter engravings, both maps, card portraits, album pictures, menu plate and icons, tree background, title logo.
Sizes are in GUI pixels; the files hold two to four times as many, so lines stay fine on every GUI scale. Needs Pillow and numpy.
Run: python modules/guide/gen/plates.py [part ...]   (sprites.py draws the small parts)"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from sprites import DEEP, FADED, GOLD, GOLD_L, INK, MOD, NIGHT, PARCH, SHADE, SILVER, SILVER_D, SILVER_L, WAX, h, mix, save

K = 4                                                     # drawn this much larger, then averaged
sin, cos, tau, rad = math.sin, math.cos, math.tau, math.radians

class Pad:
    """A canvas in GUI pixels, n file pixels each. Colours: hex text, tuple, or 0 to cut a hole."""
    def __init__(s, w, hh, n=2, bg=None):
        s.w, s.h, s.n, s.q = w, hh, n, n * K; s.im = Image.new('RGBA', (round(w * s.q), round(hh * s.q)), s.c(bg) if bg else (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    @staticmethod
    def c(c, a=255): return (0, 0, 0, 0) if c == 0 else (h(c, a) if isinstance(c, str) else c)
    def at(s, pts): return [(x * s.q, y * s.q) for x, y in pts]
    def p(s, pts, c): s.d.polygon(s.at(pts), fill=s.c(c))
    def e(s, x, y, rx, ry, c): s.d.ellipse([(x - rx) * s.q, (y - ry) * s.q, (x + rx) * s.q, (y + ry) * s.q], fill=s.c(c))
    def o(s, x, y, rx, ry, c, w=.5): s.d.ellipse([(x - rx) * s.q, (y - ry) * s.q, (x + rx) * s.q, (y + ry) * s.q], outline=s.c(c), width=max(1, round(w * s.q)))
    def r(s, x0, y0, x1, y1, c): s.d.rectangle([x0 * s.q, y0 * s.q, x1 * s.q - 1, y1 * s.q - 1], fill=s.c(c))
    def l(s, pts, c, w=.6):
        s.d.line(s.at(pts), fill=s.c(c), width=max(1, round(w * s.q)), joint='curve')
        if w >= 1: [s.e(x, y, w / 2, w / 2, c) for x, y in (pts[0], pts[-1])]
    def a(s, x, y, rx, ry, a0, a1, c, w=.6): s.l([(x + cos(rad(a0 + (a1 - a0) * i / 24)) * rx, y + sin(rad(a0 + (a1 - a0) * i / 24)) * ry) for i in range(25)], c, w)
    def taper(s, pts, w0, w1, c):
        """A line whose width changes from w0 to w1."""
        n = len(pts) - 1
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            m = max(1, int(np.hypot(x1 - x0, y1 - y0) / max(.12, min(w0, w1) * .18)) + 1)
            for j in range(m + 1): t = j / m; q = (w0 + (w1 - w0) * (i + t) / n) / 2; s.e(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, q, q, c)
    def grad(s, *stops):
        """Vertical: (position 0 to 1, colour) ..."""
        y = np.linspace(0, 1, s.im.height); col = np.stack([np.interp(y, [t for t, _ in stops], [s.c(c)[i] for _, c in stops]) for i in range(4)], -1); s.im.paste(Image.fromarray(np.repeat(col[:, None], s.im.width, 1).astype(np.uint8), 'RGBA')); s.d = ImageDraw.Draw(s.im)
    def glow(s, x, y, r, c, a=160, ry=None):
        """Soft light, added to what is there."""
        yy, xx = np.mgrid[0:s.im.height:4, 0:s.im.width:4]; d = np.hypot((xx / s.q - x) / r, (yy / s.q - y) / (ry or r)); m = np.clip(1 - d, 0, 1) ** 2 * a / 255
        g = Image.fromarray(np.stack([m * v for v in s.c(c)[:3]], -1).astype(np.uint8), 'RGB').resize(s.im.size, Image.BILINEAR); al = s.im.getchannel('A'); s.im = ImageChops.add(s.im.convert('RGB'), g).convert('RGBA'); s.im.putalpha(al); s.d = ImageDraw.Draw(s.im)
    def wash(s, pts, c, a, blur=0):
        t = Image.new('RGBA', s.im.size, (*s.c(c)[:3], 0)); ImageDraw.Draw(t).polygon(s.at(pts), fill=s.c(c, a)); s.im.alpha_composite(t.filter(ImageFilter.GaussianBlur(blur * s.q)) if blur else t); s.d = ImageDraw.Draw(s.im)
    def out(s, colours=0):
        im = s.im.resize((round(s.w * s.n), round(s.h * s.n)), Image.BOX)
        return im.quantize(colours, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGBA') if colours else im

ART = MOD / 'assets/hogwarts_saga/textures/gui/art'
def art(name, im, colours=0):
    """Large pictures are textures of their own, not sprites, because only those can be smoothed at every GUI scale (.mcmeta blur)."""
    ART.mkdir(parents=True, exist_ok=True)
    if colours and im.getextrema()[3][0] == 255: im = im.convert('RGB'); im = im.quantize(palette=im.quantize(colours, method=Image.Quantize.MEDIANCUT), dither=Image.Dither.FLOYDSTEINBERG)
    elif colours: im = im.quantize(colours, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    im.save(ART / f'{name}.png', optimize=True); (ART / f'{name}.png.mcmeta').write_text('{"texture":{"blur":true,"clamp":true}}\n')

def curve(pts, n=8):
    """Smooth line through the points."""
    p = [pts[0], *pts, pts[-1]]; out = []
    for i in range(1, len(p) - 2):
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2 * p[i][k] + (p[i + 1][k] - p[i - 1][k]) * t + (2 * p[i - 1][k] - 5 * p[i][k] + 4 * p[i + 1][k] - p[i + 2][k]) * t * t + (3 * p[i][k] - p[i - 1][k] - 3 * p[i + 1][k] + p[i + 2][k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]

# ---- eight engravings, 120 x 72, white: tinted ink in the journal, gold on the chapter card, silver on the menu

W_ = 'ffffff'
def star(p, x, y, r, c=W_): p.p([(x + cos(i * tau / 8) * (r if i % 2 == 0 else r * .28), y + sin(i * tau / 8) * (r if i % 2 == 0 else r * .28)) for i in range(8)], c)
def tower(p, x, w, top, base, cone, c=W_, lit=True, seed=1):
    r = random.Random(seed); p.r(x - w / 2, top, x + w / 2, base, c); p.p([(x - w / 2 - .9, top), (x, top - cone), (x + w / 2 + .9, top)], c); p.l([(x, top - cone), (x, top - cone - 2.5)], c, .5); p.r(x - w / 2, top + .5, x + w / 2, top + 1, 0)
    if lit:
        for y in np.arange(top + 3, base - 3, 4.2):
            if r.random() < .75: q = x + (r.choice((-.2, .2)) * w if w > 4 else 0); p.p([(q - .5, y + 2), (q - .5, y + .7), (q, y), (q + .5, y + .7), (q + .5, y + 2)], 0)
def castle(p, cx, base, s=1.0, c=W_, lit=True):
    """The outline of DESIGN.md 5.3 seen from the south."""
    for x, w, top, cone in ((-70, 17, 134, 24), (70, 19, 128, 26), (0, 20, 146, 36), (-95, 11, 122, 12), (90, 17, 141, 5), (0, 13, 120, 20), (-26, 6, 112, 18), (30, 6, 118, 20), (-48, 6, 108, 16), (55, 7, 112, 20), (15, 5, 134, 16), (-15, 5, 138, 14)): tower(p, cx + x * s, w * s, base - (top - 78) * s, base, cone * s, c, lit, int(x))
    if s > .3:                                            # iron crown of the Astronomy Tower
        for d in (-7, -2.4, 2.4, 7): p.l([(cx + (90 + d) * s, base - 64 * s), (cx + 90 * s, base - 90 * s)], c, .45)
    p.r(cx - 100 * s, base - 22 * s, cx + 100 * s, base, c); p.p([(cx - 58 * s, base - 21 * s), (cx - 45 * s, base - 34 * s), (cx - 32 * s, base - 21 * s)], c)
    p.p([(cx + 22 * s, base - 20 * s), (cx + 24 * s, base - 27 * s), (cx + 34 * s, base - 38 * s), (cx + 50 * s, base - 38 * s), (cx + 60 * s, base - 27 * s), (cx + 62 * s, base - 20 * s)], c)
    if lit:
        for i in range(9): x = cx + (26 + i * 4) * s; p.r(x, base - 19 * s, x + 1.6 * s, base - 8 * s, 0)
        for i in range(12): x = cx + (-92 + i * 9) * s; p.r(x, base - 12 * s, x + 1.4 * s, base - 7 * s, 0)
def ground(p, y, seed=3):
    r = random.Random(seed); x = 14
    while x < 106: w = r.uniform(5, 16); p.l([(x, y), (min(106, x + w), y)], W_, .5); x += w + r.uniform(1, 4)
    for i in range(5): x = r.uniform(26, 82); p.l([(x, y + 2.2), (x + r.uniform(6, 16), y + 2.2)], W_, .4)

def owl(p):
    p.e(103, 16, 8, 8, W_); p.e(106.4, 14, 7, 7, 0)
    for x, y, q in ((20, 14, 2.6), (36, 8, 1.6), (104, 44, 2), (14, 42, 1.4), (62, 7, 1.3), (92, 34, 1.4)): star(p, x, y, q)
    for sx in (-1, 1):                                    # wings: rows of long feathers
        for i in range(9):
            a = rad(-62 + i * 13); L = 34 - i * 1.9; x0, y0 = 58 + sx * 6, 31 + i * .9; x1, y1 = x0 + sx * cos(a) * L, y0 + sin(a) * L * .8; px, py = -sin(a) * 2.1, cos(a) * 1.8
            p.p([(x0, y0 - 1.5), (x1 + sx * px * .2, y1 - 1.4), (x1 + sx * 1.6, y1 + .6), (x1 - sx * .6, y1 + 1.8), (x0, y0 + 2.6)], W_); p.l([(x0 + sx * 7, y0 + (y1 - y0) * .22), (x1 - sx * 2, y1)], 0, .35)
        for i in range(5): a = rad(-50 + i * 20); p.e(58 + sx * (7 + cos(a) * 7), 32 + sin(a) * 7, 2.6, 2, W_); p.a(58 + sx * (7 + cos(a) * 7), 32 + sin(a) * 7, 2.6, 2, 20, 160, 0, .35)
    p.e(58, 37, 8.6, 12, W_); p.e(58, 25.5, 9, 8.2, W_); p.p([(50, 21), (49.5, 14.5), (55, 18.5)], W_); p.p([(66, 21), (66.5, 14.5), (61, 18.5)], W_)
    for sx in (-1, 1): p.e(58 + sx * 3.9, 25, 3.5, 3.5, 0); p.e(58 + sx * 3.9, 25, 2.6, 2.6, W_); p.e(58 + sx * 3.7, 25, 1.35, 1.35, 0)
    p.p([(56.7, 26.8), (59.3, 26.8), (58, 30.6)], 0)
    for y in range(4):
        for x in range(4 - y % 2): p.a(58 + (x - (3 - y % 2) / 2) * 3.7, 34 + y * 3, 1.5, 1.7, 10, 170, 0, .45)
    p.p([(50, 47), (66, 47), (62, 55), (54, 55)], W_)
    p.r(45, 52, 71, 67, 0); p.r(46, 53, 70, 66, W_); p.l([(46, 53), (58, 61), (70, 53)], 0, .8); p.l([(46, 66), (55, 59)], 0, .5); p.l([(70, 66), (61, 59)], 0, .5); p.e(58, 60.6, 3.2, 3.2, 0); p.e(58, 60.6, 2.4, 2.4, W_)
    for x in (54, 62): p.l([(x, 49), (x - 1, 53.5)], W_, 1.1); p.l([(x, 49), (x + 1.2, 53.5)], W_, 1.1)

def serpent(p):
    for x in (22, 98):                                    # two columns with cut stones
        p.r(x - 6, 12, x + 6, 62, W_); p.r(x - 8.5, 8, x + 8.5, 11.4, W_); p.r(x - 8.5, 62.6, x + 8.5, 66, W_)
        for i in range(3): p.l([(x - 3 + i * 3, 14), (x - 3 + i * 3, 60)], 0, .5)
    body = curve([(104, 55), (92, 60), (76, 56), (80, 46), (70, 40), (46, 44), (34, 54), (22, 50), (26, 38), (44, 32), (62, 32), (74, 26), (68, 15), (57, 15)], 10); p.taper(body, 3.4, 12.6, 0); p.taper(body, 2, 10.5, W_)
    for i in range(6, len(body) - 12, 3):                 # scales across the back
        (x0, y0), (x1, y1) = body[i], body[i + 1]; d = math.hypot(x1 - x0, y1 - y0) or 1; q = (2 + 8.5 * i / len(body)) / 2 * .72; nx, ny = -(y1 - y0) / d * q, (x1 - x0) / d * q; p.l([(x0 + nx, y0 + ny), (x0 + (x1 - x0) / d * 1.3, y0 + (y1 - y0) / d * 1.3), (x0 - nx, y0 - ny)], 0, .4)
    p.p([(62, 8.5), (52, 9), (40, 15.5), (41, 18.4), (52, 21.5), (63, 21)], W_); p.p([(60, 9), (67, 4.4), (65, 12)], W_); p.p([(66, 11), (73, 8), (69, 15)], W_); p.l([(41, 17.8), (53, 18.6)], 0, .6)
    p.e(53.4, 13.6, 2, 1.5, 0); p.e(53.6, 13.5, .55, 1.1, W_); p.p([(44, 18.2), (45.6, 18.4), (44.4, 22)], W_); p.p([(48, 18.6), (49.4, 18.6), (48.4, 21.6)], W_); p.l(curve([(40.5, 17.4), (36, 18.6), (33, 17), (30.6, 17.4)]), W_, .5); p.l([(33, 17), (31, 15.4)], W_, .5)
    ground(p, 67)

def cold(p):
    r = random.Random(6)
    def rag(x, y, s, m=1):                                # a hooded figure in rags, one hand out
        hem = [(x + (q - .5) * 26 * s, y + (46 + r.uniform(-2, 11)) * s) for q in np.linspace(0, 1, 15)]
        p.p(curve([(x - m * 1 * s, y - 5 * s), (x - 7.5 * s, y + 2 * s), (x - 8 * s, y + 12 * s), (x - 12.5 * s, y + 20 * s), (x - 12 * s, y + 40 * s)], 5) + hem + curve([(x + 12 * s, y + 40 * s), (x + 12.5 * s, y + 20 * s), (x + 8 * s, y + 12 * s), (x + 7.5 * s, y + 2 * s), (x - m * 1 * s, y - 5 * s)], 5), W_)
        p.e(x + m * 1.2 * s, y + 5.4 * s, 4.9 * s, 6.9 * s, 0); [p.l([(x + m * (1.2 - 3.4 + i * 1.7) * s, y + (3 + abs(i - 2)) * s), (x + m * (1.2 - 3.4 + i * 1.7) * s, y + (8.4 - abs(i - 2) * .9) * s)], W_, .28) for i in range(5)]; p.p(curve([(x + m * 7 * s, y + 15 * s), (x + m * 18 * s, y + 13 * s), (x + m * 24 * s, y + 17 * s), (x + m * 20 * s, y + 26 * s), (x + m * 9 * s, y + 25 * s)], 4), W_)
        for i in range(4): p.l([(x + m * 23 * s, y + 15.6 * s), (x + m * (29 - i * .8) * s, y + (12.5 + i * 2.6) * s), (x + m * (31.5 - i) * s, y + (15 + i * 2.8) * s)], W_, .8 * s)
        for i in range(6): q = -8 + i * 3.2; p.l(curve([(x + q * .7 * s, y + (16 + i % 2 * 3) * s), (x + q * s, y + 30 * s), (x + (q + r.uniform(-1.5, 1.5)) * s, y + 44 * s)], 4), 0, .5)
    rag(22, 16, .62); rag(100, 14, .55, -1); rag(56, 8, 1)
    for sx in (0, 1):                                     # frost flowers in the lower corners
        for i in range(6):
            a = rad(-8 - i * 16) if not sx else rad(188 + i * 16); L = r.uniform(12, 24); x, y = 4 + sx * 112, 70; p.l([(x, y), (x + cos(a) * L, y + sin(a) * L)], W_, .5)
            for t in (.4, .6, .8):
                for b in (-.7, .7): p.l([(x + cos(a) * L * t, y + sin(a) * L * t), (x + cos(a) * L * t + cos(a + b) * 3.5, y + sin(a) * L * t + sin(a + b) * 3.5)], W_, .4)

def goblet(p):
    for i, (x, w, t, s) in enumerate(((60, 11, 1, 1), (51, 7, 9, -1), (69, 7, 8, 1), (45, 4, 17, -1), (75, 4, 16, 1))): p.p(curve([(x - w * .9, 30), (x - w, 22), (x - w * .3, (t + 30) / 2 - 2), (x + s * 2, t), (x + w * .5, (t + 30) / 2 - 1), (x + w, 23), (x + w * .9, 30)], 6), W_)
    for x, t in ((60, 12), (53, 18), (67, 17)): p.p(curve([(x - 3, 30), (x - 2.6, 24), (x + .8, t), (x + 2.8, 24), (x + 3, 30)], 5), 0); p.p(curve([(x - 1.4, 30), (x - 1.2, 27), (x + .4, t + 7), (x + 1.4, 27), (x + 1.4, 30)], 5), W_)
    p.p([(38, 29), (82, 29), (81, 33), (39, 33)], W_); p.p(curve([(40.5, 34), (43, 44), (52, 51), (57, 53)], 6) + curve([(63, 53), (68, 51), (77, 44), (79.5, 34)], 6), W_); p.r(57.2, 52, 62.8, 60, W_); p.e(60, 55.5, 5, 1.9, W_); p.p(curve([(56, 59), (50, 62), (43, 64), (42, 67)], 4) + curve([(78, 67), (77, 64), (70, 62), (64, 59)], 4), W_)
    p.l([(42, 36.5), (78, 36.5)], 0, .5); p.l([(43.6, 64.8), (76.4, 64.8)], 0, .5)
    for i in range(7): x = 45 + i * 5; p.l([(x - 2.2, 39.4), (x, 42), (x + 2.2, 39.4)], 0, .55)
    for i in range(5): x = 50 + i * 5; p.e(x, 45.4, .8, .8, 0)
    for sx in (-1, 1): p.a(60 + sx * 21, 41, 6, 7, -80 if sx > 0 else 100, 90 if sx > 0 else 260, W_, 1.4)
    r = random.Random(4)
    for _ in range(16): x, y = r.uniform(22, 98), r.uniform(4, 32); (abs(x - 60) > 18) and p.e(x, y, *(2 * [r.uniform(.3, .8)]), W_)
    for x, y, a in ((26, 26, -20), (96, 21, 25), (31, 10, 15)):          # names on burnt paper
        c_, s_ = cos(rad(a)), sin(rad(a)); q = lambda u, v: (x + u * c_ - v * s_, y + u * s_ + v * c_); p.p([q(-7, -3), q(6, -3.6), q(7.4, 1), q(5, 3.4), q(-6.4, 3)], W_); p.l([q(-4.6, -.8), q(3.6, -1.2)], 0, .5); p.l([q(-4.6, 1.2), q(1.6, 1)], 0, .5)
    ground(p, 69)

def door(p):
    r = random.Random(9)
    for y in range(9):                                    # a wall that is not sure of itself
        for x in range(-1, 9):
            x0 = 6 + x * 14 + (y % 2) * 7; d = abs(x0 + 6.5 - 60)
            if 4 < x0 and x0 + 13 < 117 and d > 23 and r.random() < 1.2 - d / 70: [p.l(e, W_, .5) for e in ([(x0, 4 + y * 7), (x0 + 13, 4 + y * 7)], [(x0 + 13, 4 + y * 7), (x0 + 13, 10 + y * 7)]) if r.random() < .9]
    arch = lambda w, t, b: [(60 - w, b), (60 - w, t + w)] + [(60 - w + 2 * w * (1 - cos(rad(a))) / 2, t + w - sin(rad(a)) * w * 1.25) for a in range(0, 181, 10)] + [(60 + w, t + w), (60 + w, b)]
    p.p(arch(21, 9, 66), W_); p.p(arch(18.6, 11.4, 66), 0); p.p(arch(17.6, 12.4, 66), W_); p.l([(60, 6), (60, 66)], 0, .7)
    for x in (48.6, 54.3, 65.7, 71.4): p.l([(x, 16), (x, 66)], 0, .4)
    for y in (26, 54): p.r(42, y - 1.4, 78, y + 1.4, 0); p.r(42.6, y - .8, 77.4, y + .8, W_); [p.e(x, y, .5, .5, 0) for x in range(45, 77, 4)]
    for sx in (-1, 1): p.o(60 + sx * 3.6, 41, 2.5, 2.5, 0, .7); p.e(60 + sx * 3.6, 38.4, .9, .9, 0)
    for a in range(-160, -19, 14): p.l([(60 + cos(rad(a)) * 25, 28 + sin(rad(a)) * 28), (60 + cos(rad(a)) * 28, 28 + sin(rad(a)) * 31)], W_, .6)
    for i, (x, hh) in enumerate(((9, 22), (18, 26), (27, 23), (93, 23), (102, 27), (111, 22))):      # friends, wands up
        y = 68 - hh; s = 1 if x < 60 else -1; p.p(curve([(x - 5.8, 68), (x - 5.2, y + 12), (x - 3.8, y + 6), (x + 3.8, y + 6), (x + 5.2, y + 12), (x + 5.8, 68)], 4), 0); p.p(curve([(x - 5, 68), (x - 4.4, y + 12), (x - 3, y + 7), (x + 3, y + 7), (x + 4.4, y + 12), (x + 5, 68)], 4), W_); p.e(x, y + 3.4, 3.8, 4.3, 0); p.e(x, y + 3.4, 3.1, 3.6, W_); p.l([(x + s * 3, y + 10), (x + s * 7, y + 3)], W_, 1.7); p.l([(x + s * 7, y + 3), (x + s * 9.5, y - 5)], W_, .7); star(p, x + s * 9.7, y - 6, 2.2); p.l([(x, y + 9), (x, 67)], 0, .4)

def pieces(p):
    p.l(curve([(50, 21), (38, 10), (44, 3), (60, 2), (76, 3), (82, 10), (70, 21)], 10), W_, .7)                                              # locket on its chain
    for x, y in curve([(50, 21), (38, 10), (44, 3), (60, 2), (76, 3), (82, 10), (70, 21)], 4): p.o(x, y, 1.1, .8, W_, .4)
    p.p([(60 + cos(i * tau / 8 + tau / 16) * 15, 37 + sin(i * tau / 8 + tau / 16) * 17) for i in range(8)], W_); p.p([(60 + cos(i * tau / 8 + tau / 16) * 12.6, 37 + sin(i * tau / 8 + tau / 16) * 14.4) for i in range(8)], 0); p.p([(60 + cos(i * tau / 8 + tau / 16) * 11.6, 37 + sin(i * tau / 8 + tau / 16) * 13.4) for i in range(8)], W_)
    p.taper(curve([(65.4, 30.4), (59, 27.4), (54.6, 31), (57.6, 35.8), (63, 38), (65, 42.6), (60.4, 46.4), (54.6, 44)], 6), 2.7, .8, 0); p.l([(74, 19), (69, 29), (71.6, 34), (65, 43), (68, 48), (63, 57)], 0, .9)
    p.p([(13, 23), (31, 23), (29, 36), (24, 40), (20, 40), (15, 36)], W_); p.r(20.6, 40, 23.4, 47, W_); p.p([(15, 50), (18, 46.5), (26, 46.5), (29, 50)], W_); p.a(12.6, 29, 4.6, 5.5, 90, 270, W_, 1.1); p.a(31.4, 29, 4.6, 5.5, -90, 90, W_, 1.1); p.l([(15, 27), (29, 27)], 0, .5); p.e(22, 32, 3, 2.6, 0); p.e(22, 32, 2, 1.7, W_)          # cup
    p.l(curve([(86, 40), (88, 33), (98, 30), (108, 33), (110, 40)], 8), W_, 1.3); p.p(curve([(89, 33), (92, 25), (95, 29), (98, 18), (101, 29), (104, 25), (107, 33)], 4), W_); p.p([(98, 21), (100, 26), (98, 30), (96, 26)], 0); p.p([(98, 22.6), (99, 26), (98, 28.6), (97, 26)], W_); [p.e(x, 30.6, .8, .8, 0) for x in (92.6, 103.4)]          # diadem
    p.p([(12, 58), (24, 54.6), (35, 58), (35, 68), (23.5, 65), (12, 68)], W_); p.l([(23.6, 55), (23.6, 65)], 0, .7); [p.l([(14.6, y), (21.4, y - 1.6)], 0, .4) or p.l([(25.6, y - 1.6), (32.4, y)], 0, .4) for y in (60, 62.4, 64.8)]                                    # diary
    p.o(98, 58, 7, 7, W_, 1.7); p.p([(98, 46), (103, 50), (98, 55), (93, 50)], W_); p.l([(93.6, 50), (102.4, 50)], 0, .4)                       # ring
    for a in range(0, 360, 20): p.l([(60 + cos(rad(a)) * 18.4, 37 + sin(rad(a)) * 21), (60 + cos(rad(a)) * (20.5 + a // 20 % 2 * 2.5), 37 + sin(rad(a)) * (23.5 + a // 20 % 2 * 2.5))], W_, .5) if not 230 < a < 310 else None
    star(p, 44, 63, 2); star(p, 78, 62, 1.6)

def battle(p):
    r = random.Random(5); castle(p, 58, 58, .5)
    p.p(curve([(4, 62), (14, 57), (30, 59), (58, 57), (88, 59), (104, 56), (116, 62)], 5) + [(116, 65), (4, 65)], W_)
    for i in range(12): x = 8 + i * 9.4; p.p([(x, 65), (x + 3, 65), (x + 2 + r.uniform(-2, 2), 65 + r.uniform(2, 6))], W_)
    for (x0, y0), (x1, y1) in (((2, 28), (30, 40)), ((118, 20), (92, 34)), ((6, 8), (40, 26)), ((116, 48), (104, 42))):   # spells that strike the walls
        p.taper([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sin(t * 9) * .8) for t in np.linspace(0, 1, 16)], .3, 1.5, W_); star(p, x1, y1, 3.4)
    for x, y, q in ((97, 9, 5), (104, 11, 6), (90, 12, 4), (100, 15, 6), (111, 14, 4), (17, 22, 3.5), (12, 24, 3), (21, 25, 3)): p.e(x, y, q * 1.3, q * .7, W_)
    for x, y, q in ((95, 10, 3), (103, 12, 3.6), (99, 16, 3), (16, 23, 2)): p.a(x, y, q * 1.2, q * .6, 190, 330, 0, .45)
    ground(p, 71)

def train(p):
    for a in range(-170, -9, 10): p.l([(98 + cos(rad(a)) * 15, 33 + sin(rad(a)) * 15), (98 + cos(rad(a)) * (19 + a % 20 / 2.6), 33 + sin(rad(a)) * (19 + a % 20 / 2.6))], W_, .6)
    p.p([(98 + cos(rad(a)) * 12.5, 34 + sin(rad(a)) * 12.5) for a in range(-180, 1, 8)], W_); [p.l([(84, y), (112, y)], 0, .6) for y in (26, 29.4, 32)]
    p.l(curve([(2, 50), (10, 46), (20, 49), (26, 45)], 6), W_, .6); p.l([(3, 55), (24, 55)], W_, .4)
    p.e(34, 52, 8.2, 8.2, W_); p.r(34, 43.8, 66, 60.2, W_); p.r(66, 38, 82, 61, W_); p.r(64, 36, 84, 38.6, W_); p.r(69, 41.4, 78, 49, 0); p.p([(38, 44), (37, 36), (35.6, 34), (43.4, 34), (42, 36), (41, 44)], W_); p.p(curve([(48, 44), (48, 40), (51.5, 38.6), (55, 40), (55, 44)], 4), W_); p.r(59, 40.6, 61, 44, W_)
    for x in (45, 53, 61): p.l([(x, 44), (x, 60)], 0, .5)
    p.e(34, 52, 5.4, 5.4, 0); p.e(34, 52, 4.6, 4.6, W_); star(p, 34, 52, 3.4, 0); p.p([(26, 60), (20, 66.5), (32, 66.5)], W_); p.r(27, 59.4, 80, 61.4, W_)
    for x, q in ((44, 5.4), (57, 5.4), (70, 5.4), (32, 2.8)): p.e(x, 68 - q, q + .7, q + .7, 0); p.e(x, 68 - q, q, q, W_); p.e(x, 68 - q, q - 1.2, q - 1.2, 0); [p.l([(x - cos(rad(a)) * (q - 1), 68 - q - sin(rad(a)) * (q - 1)), (x + cos(rad(a)) * (q - 1), 68 - q + sin(rad(a)) * (q - 1))], W_, .5) for a in (0, 60, 120)]
    p.l([(44, 64), (70, 64)], W_, 1.1)
    p.r(85, 41, 118, 61, W_); p.r(84, 39, 119, 41.6, W_); [p.r(x, 44.4, x + 6, 52, 0) for x in (88, 97, 106)]; [(p.e(x, 64.6, 3.6, 3.6, W_), p.e(x, 64.6, 2.2, 2.2, 0)) for x in (92, 111)]
    for x, y, q in ((39, 28, 3), (36, 23, 4), (30, 18, 5), (22, 14, 6), (12, 11, 6.4), (27, 11, 4.4)): p.e(x, y, q * 1.25, q * .85, W_); p.a(x, y, q * .9, q * .5, 200, 330, 0, .5)
    p.r(6, 68.2, 118, 69, W_); [p.r(x, 69.4, x + 3, 71, W_) for x in range(8, 116, 6)]

SCENES = [owl, serpent, cold, goblet, door, pieces, battle, train]
def scenes():
    for i, f in enumerate(SCENES, 1):
        p = Pad(120, 72, 3); f(p); a = p.out().getchannel('A'); art(f'scene_{i}', Image.merge('RGBA', [Image.new('L', a.size, 255)] * 3 + [a.point(lambda v: v // 8 * 255 // 31)]))


# ---- maps, 190 x 150. grounds: 4 blocks a pixel, x -380 to 380, z -200 to 400. castle: seen from the south, 1.3 blocks a pixel, x -123 to 123, y 195 down to 0

def parchment(p, seed, stain=9):
    r = np.random.default_rng(seed); H_, W0 = p.im.height, p.im.width; yy, xx = np.mgrid[0:H_:4, 0:W0:4]; e = np.minimum(np.minimum(xx, W0 - xx), np.minimum(yy, H_ - yy)) / p.q
    noise = sum(np.asarray(Image.fromarray(r.random((3 * 2 ** k, 4 * 2 ** k)).astype(np.float32)).resize((xx.shape[1], xx.shape[0]), Image.BICUBIC)) / 2 ** k for k in range(5)) / 1.94
    t = np.clip((noise - .35) * .9, 0, .5) + np.clip(1 - e / stain, 0, 1) ** 2 * .9; c = np.array(PARCH[:3]) * (1 - t[..., None]) + np.array(SHADE[:3]) * .96 * t[..., None]; c -= np.clip(1 - e / 2.4, 0, 1)[..., None] * 45
    p.im.paste(Image.fromarray(np.dstack([np.clip(c, 0, 255), np.full(e.shape, 255)]).astype(np.uint8), 'RGBA').resize(p.im.size, Image.BILINEAR)); p.d = ImageDraw.Draw(p.im)
def torn(p, seed):
    r = random.Random(seed); a = p.im.getchannel('A'); d = ImageDraw.Draw(a); w, hh = p.w, p.h
    for side in range(4):
        L = w if side % 2 == 0 else hh; x = 0; pts = []
        while x < L: pts.append((x, r.uniform(.1, 1.5) if r.random() < .93 else r.uniform(2, 3.4))); x += r.uniform(1.4, 5)
        pts.append((L, .8)); q = {0: lambda a, b: (a, b), 1: lambda a, b: (w - b, a), 2: lambda a, b: (a, hh - b), 3: lambda a, b: (b, a)}[side]; d.polygon([tuple(v * p.q for v in q(a_, b_)) for a_, b_ in [(0, -1), *pts, (L, -1)]], fill=0)
    p.im.putalpha(a); p.d = ImageDraw.Draw(p.im)
def frame_ink(p):
    for m, w in ((4.4, .45), (5.6, .25)): p.l([(m, m), (p.w - m, m), (p.w - m, p.h - m), (m, p.h - m), (m, m)], FADED, w)
def dashes(p, pts, c=FADED, w=.55, on=2.1, off=1.5):
    pts = curve(pts, 10); d = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = 0
        while t < L: s = min(L - t, .3); (d % (on + off) < on) and p.l([(x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L), (x0 + (x1 - x0) * (t + s) / L, y0 + (y1 - y0) * (t + s) / L)], c, w); d += s; t += s
def script(p, text, x, y, size, c=INK, turn=0, mid=True):
    f = ImageFont.truetype(str(MOD / 'assets/hogwarts_saga/font/im_fell_english.ttf'), round(size * p.q)); b = f.getbbox(text); t = Image.new('RGBA', (b[2] + 8, b[3] + 8), (*p.c(c)[:3], 0)); ImageDraw.Draw(t).text((4, 4), text, font=f, fill=p.c(c))
    if turn: t = t.rotate(turn, expand=True, resample=Image.BICUBIC)
    p.im.alpha_composite(t, (max(0, round(x * p.q - (t.width / 2 if mid else 0))), max(0, round(y * p.q - t.height / 2)))); p.d = ImageDraw.Draw(p.im)
def compass(p, x, y, q):
    p.o(x, y, q * .62, q * .62, FADED, .3)
    for i in range(8):
        a = i * tau / 8 - tau / 4; L = q if i % 2 == 0 else q * .55; b = L * .2; tip = (x + cos(a) * L, y + sin(a) * L)
        for s_, c in ((1, INK), (-1, PARCH)): p.p([(x, y), tip, (x + cos(a + s_ * .78) * b * 1.4, y + sin(a + s_ * .78) * b * 1.4)], c)
        p.l([(x, y), tip], INK, .2)
    p.p([(x - 1.6, y - q * .5), (x, y - q), (x + 1.6, y - q * .5)], WAX); script(p, 'N', x, y - q - 3, 5)
def pine(p, x, y, s, c='43543a'):
    p.l([(x, y), (x, y + s * .3)], INK, .35)
    for i in range(3): w = s * (.42 - i * .1); t = y - i * s * .27; p.p([(x - w, t), (x, t - s * .5), (x + w, t)], c); p.p([(x, t), (x, t - s * .5), (x + w, t)], '2f3d2b')
def cone_tower(p, x, w, top, base, cone, r, body='d9c8a0', roof='4c5a70', dark='37435a', win=5):
    p.r(x - w / 2, top, x + w / 2, base, body); p.r(x + w * .14, top, x + w / 2, base, 'b9a47a'); p.l([(x - w / 2, base), (x - w / 2, top), (x + w / 2, top), (x + w / 2, base)], INK, .35)
    p.p([(x - w / 2 - 1, top), (x, top - cone), (x + w / 2 + 1, top)], roof); p.p([(x + w * .1, top), (x, top - cone), (x + w / 2 + 1, top)], dark); p.l([(x - w / 2 - 1, top), (x, top - cone), (x + w / 2 + 1, top), (x - w / 2 - 1, top)], INK, .35); p.l([(x, top - cone), (x, top - cone - 1.8)], INK, .35)
    y = top + 2.6
    while win and y < base - 2.4: q = x + r.choice((-.18, .18)) * w; p.r(q - .45, y, q + .45, y + 1.7, 'e0a03c' if r.random() < .6 else '5a4a36'); y += win

def grounds():
    p = Pad(190, 150, 3); parchment(p, 21); r = random.Random(8); P = lambda x, z: ((x + 380) / 4, (z + 200) / 4)
    blob = lambda x, z, rx, rz, n=26, j=.14: curve([P(x + cos(i / n * tau) * rx * r.uniform(1 - j, 1 + j), z + sin(i / n * tau) * rz * r.uniform(1 - j, 1 + j)) for i in range(n)], 4)
    p.wash(blob(-268, 0, 108, 182, j=.07), '5e7350', 95, 1.2)
    lake = blob(176, 146, 76, 46); p.wash([(x, y) for x, y in lake], '4f7a8c', 150); p.p(lake, 0) if False else None
    for k, w in ((1, .5), (.9, .28), (.8, .22)): cx, cy = P(176, 146); q = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in lake]; p.l(q + q[:1], '35525f', w)
    for x, z in ((150, 134), (196, 152), (170, 166), (206, 132)): a, b = P(x, z); p.l(curve([(a - 4, b), (a - 2, b - .8), (a, b), (a + 2, b - .8), (a + 4, b)], 4), '35525f', .3)
    a, b = P(188, 142); p.taper(curve([(a - 5, b + 1), (a - 4, b - 3), (a - 2, b + .6), (a, b - 2.4), (a + 2, b + .6)], 5), .9, .3, INK)            # something in the lake
    for pts in ([(0, 125), (0, 210), (0, 300)], [(0, 128), (-90, 100), (-145, 70), (-250, 5)], [(0, 128), (90, 78), (200, 5)], [(0, 180), (60, 184), (104, 170)], [(0, 300), (90, 330)], [(0, 290), (150, 272)], [(150, 272), (250, 225), (310, 204)], [(0, 280), (-130, 262), (-240, 260)], [(-100, 104), (-138, 0), (-135, -84)]): dashes(p, [P(*q) for q in pts])
    trees = [(-268 + cos(a) * 98 * q, sin(a) * 172 * q) for a, q in ((r.uniform(0, tau), math.sqrt(r.random())) for _ in range(150))]
    for x, z in sorted(trees, key=lambda t: t[1]):
        if math.hypot(x + 260, z) < 26 or math.hypot(x + 145, z - 60) < 30: continue
        a, b = P(x, z); a > 7 and b > 10 and pine(p, a, b, r.uniform(4.6, 7.4), r.choice(('43543a', '4d6044', '3b4c36')))
    x0, y0 = P(0, 104)                                    # the school on its rock
    p.p(curve([(x0 - 33, y0 + 1), (x0 - 28, y0 - 9), (x0, y0 - 12), (x0 + 28, y0 - 9), (x0 + 33, y0 + 1), (x0 + 24, y0 + 6), (x0, y0 + 7), (x0 - 22, y0 + 6)], 5), 'b3a077')
    for i in range(24): x = x0 - 30 + i * 2.6; p.l([(x, y0 - r.uniform(0, 3)), (x + r.uniform(-1, 1), y0 + r.uniform(2, 6))], INK, .32)
    B = y0 - 4
    for x, w, top, cone in ((-17.5, 8, 38, 12), (17.5, 8.6, 37, 13), (0, 9, 48, 19)): cone_tower(p, x0 + x, w, B - top * .8, B, cone, r)
    for x, w, top, cone in ((-25, 5.4, 26, 6), (24.5, 8, 40, 3), (-10, 4, 26, 9), (9.5, 4, 30, 10), (-20.5, 3.4, 22, 8), (0, 6, 25, 10)): cone_tower(p, x0 + x, w, B - top * .8, B, cone, r)
    for d in (-3, -1, 1, 3): p.l([(x0 + 24.5 + d, B - 32), (x0 + 24.5, B - 42)], INK, .3)
    p.r(x0 - 28, B - 10, x0 + 28, B, 'd9c8a0'); p.l([(x0 - 28, B), (x0 - 28, B - 10), (x0 + 28, B - 10), (x0 + 28, B)], INK, .35); [p.r(x0 - 26 + i * 4, B - 6.6, x0 - 25 + i * 4, B - 3.4, 'e0a03c' if i % 3 else '5a4a36') for i in range(14)]
    p.p([(x0 + 4, B - 9.6), (x0 + 6.4, B - 17), (x0 + 16.6, B - 17), (x0 + 19, B - 9.6)], '4c5a70'); p.l([(x0 + 4, B - 9.6), (x0 + 6.4, B - 17), (x0 + 16.6, B - 17), (x0 + 19, B - 9.6), (x0 + 4, B - 9.6)], INK, .35); [p.l([(x0 + 6.4 + i * 3.4, B - 17), (x0 + 6.4 + i * 3.4, B - 20)], INK, .3) for i in range(4)]
    for i in range(3): p.r(x0 - 1.4, y0 + 1 + i * 2, x0 + 1.4, y0 + 2 + i * 2, PARCH)
    def house(x, z, w=5, hh=4, roof=WAX, big=0):
        a, b = P(x, z); p.r(a - w / 2, b - hh + 1, a + w / 2, b + 1, 'e6d6ae'); p.l([(a - w / 2, b - hh + 1), (a - w / 2, b + 1), (a + w / 2, b + 1), (a + w / 2, b - hh + 1)], INK, .35); p.p([(a - w / 2 - .8, b - hh + 1), (a - w * .12, b - hh - w * .7), (a + w / 2 + .8, b - hh + 1)], roof); p.l([(a - w / 2 - .8, b - hh + 1), (a - w * .12, b - hh - w * .7), (a + w / 2 + .8, b - hh + 1), (a - w / 2 - .8, b - hh + 1)], INK, .35); p.r(a - .5, b - 1.2, a + .6, b + 1, '4a3626'); p.r(a + w * .2, b - hh + 1.8, a + w * .2 + 1, b - hh + 3, 'e0a03c'); p.r(a + w * .25, b - hh - w * .5, a + w * .25 + .9, b - hh, '6b4a3a')
    for x, z, w in ((-56, 288, 5), (-34, 284, 6), (-10, 286, 5), (14, 284, 6.4), (38, 286, 5), (58, 289, 5), (-46, 314, 5), (-22, 317, 6), (4, 316, 5), (28, 318, 5.6), (52, 314, 5)): house(x, z, w, roof=r.choice((WAX, '7a4a34', '5c4a5e', WAX)))
    a, b = P(230, 0); p.wash([(a + cos(t * tau / 40) * 10, b + sin(t * tau / 40) * 14) for t in range(40)], '7f9a5e', 120); p.o(a, b, 10, 14, INK, .4); p.o(a, b, 12, 16.4, FADED, .3)                               # pitch
    for yy, s in ((b - 10, 1), (b + 10, 1)):
        for dx, t in ((-3.4, 4), (0, 6), (3.4, 4)): p.l([(a + dx, yy + 1), (a + dx, yy + 1 - t)], INK, .35); p.o(a + dx, yy - t, 1.3, 1.3, 'b07c28', .6)
    for i in range(8): t = i * tau / 8 + .4; x, y = a + cos(t) * 14.4, b + sin(t) * 19; p.r(x - 1.4, y - 3, x + 1.4, y + 1.4, ('a5232c', 'dcb03a', '2b4e96', '2c6b48')[i % 4]); p.p([(x - 1.9, y - 3), (x, y - 5.6), (x + 1.9, y - 3)], INK)
    a, b = P(330, 200); p.o(a, b, 9, 7.4, INK, .5); p.o(a, b, 7, 5.6, FADED, .3); [p.l([(a + cos(rad(t)) * 7.2, b + sin(rad(t)) * 5.8), (a + cos(rad(t)) * 9, b + sin(rad(t)) * 7.4)], INK, .35) for t in range(0, 360, 20)]       # dragon ring
    p.p(curve([(a - 5, b + 2), (a - 2, b - 1), (a - 3.6, b - 4.4), (a, b - 2), (a + 3.6, b - 4.6), (a + 2.4, b - 1), (a + 5, b - .4), (a + 2, b + 1.4), (a, b + 2.6)], 4), WAX)
    for gx, gz in ((-270, 248), (-252, 250), (-234, 252), (-262, 266), (-244, 268), (-226, 268)): a, b = P(gx, gz); p.p([(a - 1.3, b + 1), (a - 1.3, b - 1.6), (a, b - 2.8), (a + 1.3, b - 1.6), (a + 1.3, b + 1)], 'b0a07c'); p.l([(a - 1.3, b + 1), (a - 1.3, b - 1.6), (a, b - 2.8), (a + 1.3, b - 1.6), (a + 1.3, b + 1)], INK, .3)
    a, b = P(-216, 258); p.l([(a, b + 1), (a + .4, b - 5)], INK, .7); [p.l([(a + .3, b - 3.4), (a + cos(rad(t)) * 4, b - 4 + sin(rad(t)) * 4)], INK, .35) for t in (-150, -115, -70, -35)]
    house(150, 268, 6.4, 6, '4a4038'); a, b = P(150, 268); [p.l([(a - 2.6 + i * 2, b - 4.6), (a - 1 + i * 2, b - 1)], INK, .3) for i in range(3)]
    a, b = P(-145, 60); p.e(a, b, 3.6, 2.8, 'c9b183'); p.o(a, b, 3.6, 2.8, INK, .35); p.p([(a - 4.6, b - .8), (a, b - 7), (a + 4.6, b - .8)], '7a5a34'); p.l([(a - 4.6, b - .8), (a, b - 7), (a + 4.6, b - .8), (a - 4.6, b - .8)], INK, .35); p.r(a - .7, b - .2, a + .7, b + 2.6, '3a2a1c'); p.r(a + 2, b - 6.6, a + 3, b - 3.6, '6b5a4a'); p.l(curve([(a + 2.5, b - 7), (a + 3.4, b - 8.6), (a + 2.4, b - 10)], 4), FADED, .4)        # Hagrid
    a, b = P(-135, -104)                                  # the willow: a thick bent trunk, knuckles, hanging whips
    p.p(curve([(a - 3, b + 5), (a - 1.6, b + 1), (a - 2.4, b - 2.6), (a - .8, b - 4.6), (a + 1.6, b - 4), (a + 1.7, b), (a + 3.2, b + 5)], 5), INK); p.l([(a - .4, b + 4), (a + .1, b - 2)], '8a7450', .35)
    for t, L in ((-172, 7), (-146, 8), (-118, 8), (-90, 7.4), (-62, 8), (-34, 8), (-8, 7)):
        kx, ky = a + cos(rad(t)) * 3.4, b - 4 + sin(rad(t)) * 3.4; x1, y1 = a + cos(rad(t)) * L, b - 4 + sin(rad(t)) * L * .72; p.taper([(a, b - 3.4), (kx, ky)], 1.5, 1, INK); p.e(kx, ky, .8, .8, INK); p.taper([(kx, ky), (x1, y1)], .9, .4, INK)
        for q in (.55, 1): x, y = kx + (x1 - kx) * q, ky + (y1 - ky) * q; k = 1 if cos(rad(t)) > 0 else -1; p.l(curve([(x, y), (x + k * 1.1, y + 1.6), (x + k * .7, y + 4 + q * 1.6)], 5), '4d5c38', .32)
    a, b = P(90, 332); p.l([(a - 16, b + 3), (a + 22, b + 3)], INK, .4); [p.l([(a - 15 + i * 2.4, b + 2.4), (a - 15 + i * 2.4, b + 3.7)], INK, .3) for i in range(15)]; p.r(a - 5, b - 1.4, a + 1, b + 1.8, WAX); p.r(a + 1, b - 3, a + 4, b + 1.8, WAX); p.e(a - 5, b + .2, 1.6, 1.6, INK); [p.e(a - 4 + i * 2.6, b + 2.2, 1, 1, INK) for i in range(4)]; p.r(a - 4.6, b - 3.4, a - 3.6, b - 1, INK); p.r(a + 5, b - 2, a + 11, b + 1.8, '7a2a26'); [p.r(a + 5.8 + i * 1.8, b - 1.2, a + 6.8 + i * 1.8, b + .2, 'e8c878') for i in range(3)]        # the train
    [p.e(a - 4 - i * 1.7, b - 5 - i * 1.1, 1 + i * .35, .7 + i * .25, 'cbbd98') for i in range(4)]
    for t, x, y, s, k in (('Forbidden Forest', 29, 137, 6.4, 0), ('Black Lake', 139, 98.5, 5.4, 0), ('Hogwarts', 76, 86.6, 7, 0), ('Hogsmeade', 86, 138, 6, 0), ('Pitch', 152.6, 73, 5, 0)): script(p, t, x, y, s)
    compass(p, 171, 24, 9.4); frame_ink(p); torn(p, 5); art('map', p.out(), 128)

CX = lambda x: 95 + x / 1.3
CY = lambda y: (195 - y) / 1.3
def castle_plan():
    """Hogwarts cut open: every place of Anchors.java stands at its own x and height."""
    p = Pad(190, 150, 3); parchment(p, 33); r = random.Random(12)
    def T(x, half, top, tip, base, roof=1, **k): cone_tower(p, CX(x), half * 2 / 1.3, CY(top), CY(base), (tip - top) / 1.3 if roof else 0, r, win=6, **k)
    lake = [(5.8, 112), *[(5.8 + i * 4.47, 112 + (i % 2) * .5) for i in range(41)], (184.2, 144.2), (5.8, 144.2)]; p.wash(lake, '4f7a8c', 105); [p.l(curve([(x, y), (x + 3, y - .8), (x + 6, y), (x + 9, y - .8), (x + 12, y)], 4), '35525f', .3) for x, y in ((12, 118), (164, 120), (24, 128), (158, 134), (10, 138), (170, 142))]
    rock = curve([(17, 88), (24, 87.6), (95, 87.2), (166, 87.6), (174, 90), (170, 99), (175, 108), (166, 118), (168, 130), (158, 144), (30, 144), (26, 132), (18, 122), (22, 110), (13, 102)], 6); p.p(rock, 'b3a68c'); p.l(rock + rock[:1], INK, .5)
    for _ in range(150):
        x, y = r.uniform(18, 170), r.uniform(90, 142)
        if 27 < x < 160 and 92 < y < 106: continue
        p.l([(x, y), (x + r.uniform(-2, 2), y + r.uniform(2, 5))], r.choice(('6b5a3e', '7d6a49')), .35)
    T(0, 15, 146, 180, 81); T(-70, 11, 134, 154, 81); T(70, 12.5, 128, 150, 81); T(90, 11, 141, 141, 81, 0); T(-95, 7.5, 122, 134, 81)
    for d in (-8, -3, 3, 8): p.l([(CX(90 + d), CY(141)), (CX(90), CY(168))], INK, .4)
    T(-22, 4, 118, 138, 81); T(24, 4, 124, 146, 81); T(-48, 3.4, 110, 126, 81); T(52, 3.6, 114, 132, 81); T(14, 3.4, 138, 158, 100); T(-14, 3.4, 142, 160, 104)
    def hall(x0, x1, y1, tip, y0=81): a, b, c_, d = CX(x0), CX(x1), CY(y1), CY(y0); p.r(a, c_, b, d, 'd9c8a0'); p.l([(a, d), (a, c_), (b, c_), (b, d)], INK, .4); p.p([(a - 1, c_), (a + 2.4, CY(tip)), (b - 2.4, CY(tip)), (b + 1, c_)], '4c5a70'); p.l([(a - 1, c_), (a + 2.4, CY(tip)), (b - 2.4, CY(tip)), (b + 1, c_), (a - 1, c_)], INK, .4)
    hall(-60, -30, 103, 113); hall(26, 60, 101, 114); [p.l([(CX(30 + i * 6.4), CY(114)), (CX(30 + i * 6.4), CY(119))], INK, .35) for i in range(5)]
    p.r(CX(-104), CY(90), CX(104), CY(81), 'd9c8a0'); p.l([(CX(-104), CY(81)), (CX(-104), CY(90)), (CX(104), CY(90)), (CX(104), CY(81))], INK, .4)
    # cut open: rooms with light in them, at the heights of their floors
    def room(x, y, w, hh, c, art=None):
        a, b = CX(x), CY(y); w /= 1.3; hh /= 1.3; p.p([(a - w / 2, b), (a - w / 2, b - hh * .6), (a - w * .3, b - hh * .92), (a, b - hh), (a + w * .3, b - hh * .92), (a + w / 2, b - hh * .6), (a + w / 2, b)], c); p.l([(a - w / 2, b), (a - w / 2, b - hh * .6), (a - w * .3, b - hh * .92), (a, b - hh), (a + w * .3, b - hh * .92), (a + w / 2, b - hh * .6), (a + w / 2, b), (a - w / 2, b)], INK, .4)
        if art: art(a, b)
    lamp = lambda a, b, c='fff0b0': (p.e(a, b, .9, 1.1, c),)
    bed = lambda a, b, c: (p.r(a - 5, b - 2.4, a - 1, b, c), p.r(a - 5, b - 3.4, a - 4.4, b, INK), p.r(a + 1.6, b - 3, a + 4.6, b, '3a2418'), p.p([(a + 2, b), (a + 3.1, b - 2.4), (a + 4.2, b)], 'f0a030'))
    room(40, 81, 30, 17, 'f0d48c', lambda a, b: ([p.r(a - 9 + i * 5, b - 2, a - 5.4 + i * 5, b - 1.4, INK) for i in range(4)], [p.e(a - 9 + i * 2.6, b - 7 - (i * 7 % 4), .5, .8, 'fff8d8') for i in range(8)]))
    room(-45, 81, 20, 9, 'e8b84c', lambda a, b: p.l(curve([(a - 3, b - 1), (a, b - 4), (a + 3, b - 5)], 5), INK, .6)); room(-45, 91, 20, 10, 'c98050', lambda a, b: (p.p([(a - 2, b - 5.4), (a + 2, b - 5.4), (a + 1.6, b - 2.4), (a, b - .8), (a - 1.6, b - 2.4)], INK),))
    room(65, 81, 13, 9, '9cc4b8', lambda a, b: p.r(a - 1.6, b - 3.6, a + 1.6, b - .6, INK)); room(45, 91, 20, 9, 'c9a06a', lambda a, b: [p.r(a - 6 + i * 1.6, b - 4.4 + (i % 3) * .6, a - 5 + i * 1.6, b - .4, ('8e2f2a', '3c5a78', '4e6b3a', '5a4326')[i % 4]) for i in range(8)])
    room(0, 91, 17, 9, 'ece6d2', lambda a, b: (p.r(a - .7, b - 5, a + .7, b - 1, WAX), p.r(a - 2.2, b - 3.7, a + 2.2, b - 2.3, WAX))); room(-20, 101, 15, 10, 'b8a4d0', lambda a, b: p.p([(a - 1.8, b), (a - 1.8, b - 3), (a, b - 5), (a + 1.8, b - 3), (a + 1.8, b)], INK))
    room(0, 121, 20, 12, 'e4c070', lambda a, b: (p.r(a - 3.4, b - 2.4, a + 3.4, b - 1.8, INK), p.r(a - 2.8, b - 2, a - 2.2, b, INK), p.r(a + 2.2, b - 2, a + 2.8, b, INK), p.e(a, b - 4.4, 1.5, 1.5, WAX)))
    room(70, 111, 19, 11, 'b83038', lambda a, b: bed(a, b, 'f0c050')); room(-70, 111, 17, 11, '2f569c', lambda a, b: bed(a, b, 'c39561')); room(90, 137, 15, 7, '3c3a74', lambda a, b: ([p.e(a - 4 + i * 2, b - 3 + (i % 3) * -.7, .35, .35, 'fff3c8') for i in range(5)],))
    room(-95, 111, 11, 8, '8a7650', lambda a, b: (p.e(a, b - 2.4, 1.6, 2.1, 'f0e6d0'), p.e(a - .6, b - 3, .4, .4, INK), p.e(a + .6, b - 3, .4, .4, INK)))
    room(-40, 71, 18, 7.5, '7a5aa0', lambda a, b: (p.e(a, b - 1.7, 2.4, 1.7, INK), p.r(a - 2.8, b - 3, a + 2.8, b - 2.4, INK), p.e(a - .8, b - 4.2, .8, .7, '9ce07a'), p.e(a + 1, b - 4.6, .5, .5, '9ce07a'))); room(-72, 66, 20, 9, '2c7a50', lambda a, b: bed(a, b, 'd3dade')); room(72, 71, 20, 8, 'e2b23c', lambda a, b: bed(a, b, '3a3024')); room(40, 71, 16, 7.5, 'd89850', lambda a, b: [p.e(a - 4 + i * 2.6, b - 1.2, 1.1, 1.1, '7a3a1c') for i in range(4)])
    a, b = CX(-90), CY(81); p.p([(a - 7, b), (a - 7, b - 4), (a, b - 8), (a + 7, b - 4), (a + 7, b)], 'a9cdb0'); [p.l([(a - 7 + i * 3.5, b), (a - 7 + i * 3.5, b - (4 + (3.9 if i == 2 else 1.9 if i in (1, 3) else 0)))], INK, .3) for i in range(5)]; p.l([(a - 7, b - 4), (a, b - 8), (a + 7, b - 4), (a - 7, b - 4)], INK, .4); [p.l([(a + d, b), (a + d + .4, b - 3)], '3f6b34', .9) for d in (-4, -1.4, 1.6, 4.4)]
    a, b = CX(0), CY(90); p.p([(a - 5, CY(81)), (a - 5, b - 1), (a, b - 6), (a + 5, b - 1), (a + 5, CY(81))], 'd9c8a0'); p.l([(a - 5, CY(81)), (a - 5, b - 1), (a, b - 6), (a + 5, b - 1), (a + 5, CY(81))], INK, .4); p.p([(a - 2.4, CY(81)), (a - 2.4, b + 2), (a, b - .6), (a + 2.4, b + 2), (a + 2.4, CY(81))], '3a2a1c')            # the front door
    p.o(a, CY(110), 3.6, 3.6, INK, .5); p.e(a, CY(110), 3.2, 3.2, 'f3e6c0'); p.l([(a, CY(110)), (a, CY(110) - 2.4)], INK, .4); p.l([(a, CY(110)), (a + 1.8, CY(110) + .6)], INK, .4)
    for x0, y0, x1, y1 in ((-60, 71, -52, 66), (-28, 71, -8, 81), (30, 71, 14, 81)): p.taper([(CX(x0), CY(y0) - 1.4), (CX((x0 + x1) / 2), CY((y0 + y1) / 2) - 1), (CX(x1), CY(y1))], 1.7, 1.7, '5a4a36')
    p.l(curve([(CX(-2), 119), (CX(0), 124), (CX(-3), 129)], 5), '4a3c28', .5); script(p, '?', CX(0), 134, 9, '4a3c28')
    script(p, 'Hogwarts', 30, 15, 9.4); script(p, 'seen from the lake', 30.6, 22.4, 4.8, FADED)
    for x, y, q in ((150, 14, 1.5), (166, 24, 1.1), (128, 22, 1), (60, 26, 1), (175, 42, 1.2), (16, 40, 1.1)): star(p, x, y, q, FADED)
    frame_ink(p); torn(p, 9); art('map_castle', p.out(), 128)
def maps(): grounds(); castle_plan()

PARTS = {}
def main():
    PARTS.update({k: v for k, v in globals().items() if k in ('scenes', 'maps', 'cards', 'pictures', 'menu', 'tree', 'logo')})
    for n in sys.argv[1:] or PARTS: PARTS[n](); print(n)
if __name__ == '__main__': main()
