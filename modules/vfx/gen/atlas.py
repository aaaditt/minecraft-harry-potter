#!/usr/bin/env python3
"""Draws textures/fx/atlas.png (512 px, white and grey on transparent; colour comes from the vertices) and engine/Sprites.java.
Upper half: 16 x 8 small cells of 32 px. Lower half: 8 x 4 big cells of 64 px, numbered from 128 on.
One rule for all: light is soft, matter is pixel art with three tones and 16 pixels to the block. Needs numpy and Pillow. Deterministic. All drawings are original."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
M = Path(__file__).resolve().parents[1]; S = 32
yy, xx = np.mgrid[0:S, 0:S]; X = (xx + .5) / S * 2 - 1; Y = (yy + .5) / S * 2 - 1; R = np.hypot(X, Y); A = np.arctan2(Y, X)
rng = np.random.default_rng(7)
cells = []; large = []
B = 64; YB, XB = np.mgrid[0:B, 0:B]; BX = (XB + .5) / B * 2 - 1; BY = (YB + .5) / B * 2 - 1; BR = np.hypot(BX, BY); BA = np.arctan2(BY, BX)
def cell(name, alpha, light=1.0, to=None, S=32):
    a = np.clip(np.broadcast_to(alpha, (S, S)), 0, 1); l = np.clip(np.broadcast_to(light, (S, S)), 0, 1)
    (cells if to is None else to).append((name, np.dstack([l * 255, l * 255, l * 255, a * 255]).round().astype(np.uint8)))
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def big(name, alpha, light=1.0): cell(name, alpha, light, large, B)
def noise(n, freq, seed):
    """Smooth value noise, n x n, -1..1, four octaves."""
    out = np.zeros((n, n)); g = np.random.default_rng(seed)
    for o in range(4):
        k = freq * 2 ** o; m = g.uniform(-1, 1, (k + 2, k + 2)); t = np.arange(n) / n * k; i = t.astype(int); q = t - i; q = q * q * (3 - 2 * q); a = m[np.ix_(i, i)]; b = m[np.ix_(i, i + 1)]; c = m[np.ix_(i + 1, i)]; d = m[np.ix_(i + 1, i + 1)]
        out += ((a * (1 - q) + b * q) * (1 - q[:, None]) + (c * (1 - q) + d * q) * q[:, None]) / 2 ** o
    return out / 1.5
def draw(f, size=16):
    """Pixel art: drawn at 16 x 16, doubled, so it matches the game's pixel size."""
    im = Image.new('LA', (size, size), (255, 0)); f(ImageDraw.Draw(im)); a = np.asarray(im.resize((S, S), Image.NEAREST)).astype(float) / 255
    return a[..., 1], a[..., 0]
def px(name, f, size=16): a, l = draw(f, size); cell(name, a, l)
W, G, D = (255, 255), (190, 255), (120, 255)

cell('WHITE', 1.0)
cell('SPARK', np.maximum(1 - smooth(0, .3, R), np.maximum((np.abs(X) < .07) * (1 - np.abs(Y)), (np.abs(Y) < .07) * (1 - np.abs(X)))))
cell('STAR', np.clip(.05 / (np.abs(X * Y) * 6 + .05) * (1 - smooth(.3, 1, R)) + (1 - smooth(0, .35, R)), 0, 1))
cell('STREAK', np.exp(-(Y / .42) ** 2 * 2.2) * (1 - smooth(.85, 1, np.abs(Y))))
cell('TAIL', np.exp(-(Y / np.maximum(.03, .42 * (X + 1) / 2)) ** 2 * 2.2) * smooth(-1, .7, X) * (1 - smooth(.85, 1, np.abs(Y))))
cell('RING', np.exp(-((R - .82) / .07) ** 2))
for i in range(6):
    # one tongue of fire in six moments: it leans, splits and lets go of its tip. Three tones, hottest at the foot
    a = np.zeros((16, 16)); l = np.zeros((16, 16))
    for y in range(16):
        h = (15.5 - y) / 15.5; bend = math.sin(h * 3.6 - i * math.pi / 3) * 1.9 * h; w = 6.3 * (1 - h) ** .7 * (.85 + .24 * math.sin(h * 7 - i * math.pi / 3 * 2)) * (1 if h > .12 else .72)
        for x in range(16):
            d = abs(x - 7.5 - bend); two = abs(x - 7.5 - bend - 3.4 * math.sin(i * 1.05 + 1)) if .35 < h < .78 else 9
            if d < w or two < 1.1 * (1 - abs(h - .56) / .22): a[y, x] = 1; l[y, x] = 1 if d < w * .42 and h < .62 else .8 if d < w * .75 else .55
    if i % 2: a[1:3, 7 + i // 2] = 1; l[1:3, 7 + i // 2] = .55
    cell('FLAME' if i == 0 else f'FLAME{i}', np.kron(a, np.ones((2, 2))), np.kron(l, np.ones((2, 2))))
cell('DOT', (R < .55) * 1.0, np.where(R < .3, 1, .75))
def petal(d): d.polygon([(8, 1), (12, 5), (12, 10), (8, 15), (4, 10), (4, 5)], W); d.line([(8, 3), (8, 14)], G); d.point([(7, 1), (4, 6)], G)
px('PETAL', petal)
def feather(d):
    d.polygon([(12, 1), (14, 4), (12, 9), (7, 13), (4, 13), (4, 9), (8, 4)], W); d.line([(13, 2), (1, 15)], D)
    for q in ((9, 9, 12, 9), (7, 11, 9, 12), (6, 7, 9, 6)): d.line(q, G)
px('FEATHER', feather)
def leaf(d): d.polygon([(2, 14), (3, 7), (9, 2), (14, 2), (13, 8), (8, 13)], W); d.line([(2, 14), (13, 3)], G); d.line([(6, 10), (6, 6)], G); d.line([(8, 8), (12, 8)], G)
px('LEAF', leaf)
def shard(d): d.polygon([(8, 0), (13, 12), (6, 15), (3, 9)], G); d.polygon([(8, 0), (9, 9), (3, 9)], W); d.polygon([(9, 9), (6, 15), (3, 9)], D)
px('SHARD', shard)
def ice(d): d.polygon([(8, 0), (11, 8), (8, 15), (5, 8)], W); d.polygon([(8, 0), (11, 8), (8, 15)], G); d.line([(8, 2), (8, 13)], W)
px('ICE', ice)
def rock(d): d.polygon([(4, 2), (11, 1), (15, 7), (12, 14), (4, 14), (1, 8)], G); d.polygon([(4, 2), (11, 1), (9, 6), (3, 8)], W); d.polygon([(12, 14), (15, 7), (10, 9), (6, 14)], D)
px('ROCK', rock)
def note1(d): d.ellipse([2, 10, 7, 14], W); d.line([(7, 12), (7, 2)], W, 1); d.line([(7, 2), (11, 5), (11, 8)], W, 1)
px('NOTE1', note1)
def note2(d): d.ellipse([1, 10, 5, 14], W); d.ellipse([9, 9, 13, 13], W); d.line([(5, 12), (5, 3)], W); d.line([(13, 11), (13, 2)], W); d.line([(5, 3), (13, 2)], W); d.line([(5, 4), (13, 3)], W)
px('NOTE2', note2)
for i, ls in enumerate([[(8, 1, 8, 14), (8, 4, 12, 1), (8, 8, 12, 5)], [(4, 1, 4, 14), (4, 1, 11, 6), (11, 6, 4, 9), (8, 9, 12, 14)], [(3, 3, 12, 12), (12, 3, 3, 12), (8, 1, 8, 14)], [(3, 14, 8, 1), (8, 1, 13, 14), (5, 9, 11, 9)]]):
    px(f'RUNE{i}', lambda d, ls=ls: [d.line(q, W, 1) for q in ls])
def key(d): d.ellipse([4, 0, 11, 7], None, W, 2); d.line([(7, 7), (7, 15)], W, 2); d.rectangle([9, 11, 11, 12], W); d.rectangle([9, 14, 12, 15], W)
px('KEY', key)
def hexd(p, q): return np.maximum(np.abs(p) * .866 + np.abs(q) * .5, np.abs(q))
h = hexd(X, Y); cell('HEX', np.where(h < .86, np.where(h > .72, 1, .16 + .22 * (h / .72) ** 2), 0))
def crack(d):
    for p in ([(8, 8), (6, 4), (8, 0)], [(8, 8), (12, 6), (15, 8)], [(8, 8), (9, 12), (6, 15)], [(8, 8), (3, 9), (0, 6)], [(12, 6), (13, 2)], [(3, 9), (2, 13)], [(9, 12), (13, 14)]): d.line(p, W, 1)
px('CRACK', crack)
cell('CUT', np.clip((1 - np.abs(X) ** 2.2) * .22 - np.abs(Y + .25 * X * X - .1), 0, .1) * 10)
cell('BUBBLE', np.clip(np.exp(-((R - .82) / .08) ** 2) + .08 * (R < .8) + (1 - smooth(.08, .2, np.hypot(X + .35, Y + .38))) * .95, 0, 1))
def drop(d): d.polygon([(8, 0), (12, 8), (11, 13), (8, 15), (5, 13), (4, 8)], G); d.rectangle([6, 9, 7, 11], W)
px('DROP', drop)
px('CONFETTI', lambda d: (d.rectangle([3, 5, 12, 10], W), d.rectangle([3, 9, 12, 10], G)))
ticks = np.zeros((S, S))
for k in range(12):
    t = k * math.pi / 6; c, s = math.cos(t), math.sin(t); u, v = X * c + Y * s, -X * s + Y * c; ticks = np.maximum(ticks, (np.abs(v) < (.06 if k % 3 == 0 else .035)) * (u > (.55 if k % 3 == 0 else .66)) * (u < .8))
cell('DIAL', np.maximum(np.exp(-((R - .9) / .045) ** 2), ticks))
cell('HAND', (np.abs(X) < .09 * (1 - (Y + 1) / 2 * -.2)) * (Y < .1) * (Y > -.85) * 1.0 + (np.abs(X) + np.abs(Y + .72) < .2))
px('CHEVRON', lambda d: d.polygon([(8, 1), (15, 9), (15, 14), (8, 7), (1, 14), (1, 9)], W))
def hook(d): d.arc([3, 5, 13, 15], 0, 200, W, 2); d.line([(12, 10), (12, 0)], W, 2); d.polygon([(3, 7), (1, 11), (6, 11)], W)
px('HOOK', hook)
px('BIRD_UP', lambda d: (d.polygon([(8, 9), (1, 1), (4, 9)], G), d.polygon([(8, 9), (15, 1), (12, 9)], G), d.ellipse([6, 7, 10, 12], W), d.polygon([(7, 11), (9, 11), (8, 15)], W)))
px('BIRD_DOWN', lambda d: (d.polygon([(8, 7), (1, 13), (5, 6)], G), d.polygon([(8, 7), (15, 13), (11, 6)], G), d.ellipse([6, 5, 10, 10], W), d.polygon([(7, 9), (9, 9), (8, 14)], W)))
e = np.abs(Y) < .55 * (1 - X * X); cell('EYE', e * np.where(np.abs(X) < .1 * (1 + np.cos(Y * 5)), 0, np.where(R < .42, 1, .55)))
t = np.linspace(0, 1, 500); coil = np.zeros((S, S))
for q in t: r0, a0 = .85 * (1 - q * .8), q * 13; coil = np.maximum(coil, np.hypot(X - r0 * math.cos(a0), Y - r0 * math.sin(a0)) < .11 - .04 * q)
cell('COIL', coil)
def flake(d):
    for a in range(6):
        c, s = math.cos(a * math.pi / 3), math.sin(a * math.pi / 3); d.line([(7.5, 7.5), (7.5 + 7 * c, 7.5 + 7 * s)], W)
        for b in (-.6, .6): d.line([(7.5 + 4 * c, 7.5 + 4 * s), (7.5 + 4 * c + 3 * math.cos(a * math.pi / 3 + b), 7.5 + 4 * s + 3 * math.sin(a * math.pi / 3 + b))], G)
px('SNOW', flake)
sq = np.maximum(np.abs(X), np.abs(Y)); cell('FRAME', np.where(sq > .82, 1, .12) * (sq < .97))
cell('HOLES', ((sq < .95) * (((xx // 4) % 2 == 0) & ((yy // 4) % 2 == 0) | (sq > .84))) * 1.0)
web = np.zeros((S, S))
for k in range(8): web = np.maximum(web, np.abs(np.sin((A - k * math.pi / 4) / 1)) * R < .04)
for r0 in (.35, .6, .85): web = np.maximum(web, np.abs(R * (1 + .08 * np.cos(A * 8)) - r0) < .035)
cell('WEB', web * (R < .97))
cell('ROPE', (np.abs(Y) < .55) * 1.0, .55 + .45 * (((xx + yy) // 4) % 2) * (1 - np.abs(Y)))
cell('WINDOW', (np.abs(X) < .5) * ((Y > -.35) * (Y < .9) | (np.hypot(X, Y + .35) < .5)) * 1.0, np.where((np.abs(X) < .07) | (np.abs(Y - .2) < .06), .35, 1))
def script(d):
    for y in (3, 7, 11): d.line([(1 + (x // 1), y + [0, 1, 0, -1, 1, 0, 2, 0, -1, 0, 1, 0, 0, 1][x]) for x in range(14)], W)
px('SCRIPT', script)
cell('NEEDLE', np.where(np.abs(X) < .22 * (1 - np.abs(Y)), 1, 0), np.where(Y < 0, 1, .45))
fr = np.zeros((S, S))
for k in range(26):
    a0, l0 = rng.uniform(0, 6.28), rng.uniform(.4, 1); u, v = X * math.cos(a0) + Y * math.sin(a0), -X * math.sin(a0) + Y * math.cos(a0); fr = np.maximum(fr, (np.abs(v) < .035) * (u > 0) * (u < l0) * (1 - u * .6))
cell('FROST', fr)
cell('MIST', (1 - smooth(.1, 1, np.hypot(X, Y * 1.6))) * (.62 + .2 * np.sin(X * 7 + np.sin(Y * 9) * 2) * np.cos(Y * 6 + X * 3)))
cell('STITCH', (np.abs(np.abs(X) - .35 * (np.abs(Y) < .2)) < .09) * (np.abs(Y) < .8) * 1.0)
cell('LATTICE', np.maximum((np.abs((X + Y) * 2 % 1 - .5) > .43), (np.abs((X - Y) * 2 % 1 - .5) > .43)) * (sq < .97) * 1.0)
def head(d): d.polygon([(8, 0), (13, 5), (12, 11), (9, 15), (7, 15), (4, 11), (3, 5)], G); d.polygon([(8, 1), (10, 5), (8, 13), (6, 5)], W); d.point([(5, 6), (6, 7), (11, 6), (10, 7)], (0, 0))
px('SNAKE_HEAD', head)
def heart(d): d.ellipse([1, 2, 8, 9], W); d.ellipse([7, 2, 14, 9], W); d.polygon([(1, 7), (14, 7), (8, 14), (7, 14)], W)
px('HEART', heart)
px('QUILL', lambda d: (d.polygon([(14, 0), (15, 3), (10, 9), (6, 10), (7, 6)], W), d.line([(13, 2), (3, 13)], G), d.line([(3, 13), (1, 15)], D)))
def skull_eye(d): d.ellipse([2, 3, 13, 13], (40, 255)); d.ellipse([5, 6, 10, 11], (90, 255))
px('SOCKET', skull_eye)
cell('SHADOW', (1 - smooth(0, 1, R)) ** .8, 0.0)
cell('BRICKS', 1.0, .72 + .28 * (((yy // 4) + (xx // 8 + (yy // 4 % 2) * 1) % 2) % 2) * .6 + rng.uniform(-.06, .06, (S, S)))
cell('RAY', np.exp(-(X / np.maximum(.04, .5 * (Y + 1) / 2)) ** 2 * 2) * (1 - smooth(-.6, 1, Y)) * smooth(-1, -.9, Y))
cell('GROUND_GLYPH', np.maximum.reduce([np.exp(-((R - .9) / .04) ** 2), np.exp(-((R - .7) / .03) ** 2), (R < .9) * (R > .7) * (np.sin(A * 14) > .72) * 1.0, (np.abs(np.maximum(np.abs(X), np.abs(Y)) - .47) < .03) * 1.0, (np.abs(np.abs(X) + np.abs(Y) - .66) < .04) * 1.0]))
# matter for solid shapes: 16 pixels are one block, so a cell holds two blocks
def tones(v, steps=(.62, .8, 1.0)): q = np.clip(((v - v.min()) / (np.ptp(v) + 1e-9) * len(steps)).astype(int), 0, len(steps) - 1); return np.asarray(steps)[q]
def matter(name, v): cell(name, 1.0, v)
matter('STONE', tones(noise(32, 7, 3) + .25 * noise(32, 16, 4)))
g = np.zeros((32, 32)) + .82; g += .12 * np.sin(np.arange(32)[:, None] * 1.9 + noise(32, 4, 5) * 2); g[::8] = .5; g[:, :] += rng.choice([0, 0, -.1], (32, 32)); matter('WOOD', g)
g = np.zeros((32, 32)) + .78; g[::8] = 1; g[7::8] = .55; g[3::8, 3::8] = 1; g[4::8, 4::8] = .5; matter('IRON', g)
matter('CRYSTAL', np.where((xx + yy) % 16 < 3, 1, np.where((xx + yy) % 16 < 7, .86, .74)))
matter('BARK', tones(noise(32, 3, 8) + .8 * np.sin(xx * 1.3 + 2 * noise(32, 5, 9)), (.55, .75, 1)))
matter('PLUMAGE', np.where(yy % 6 == 0, .7, np.where((xx + yy // 6 * 3) % 6 == 0, .8, 1)))
matter('SCALES', np.where(((xx + (yy // 4 % 2) * 2) % 4 == 0) | (yy % 4 == 0), .55, np.where((xx + (yy // 4 % 2) * 2) % 4 == 1, 1, .82)))
# ---- big cells
big('GLOW', (1 - smooth(0, 1, BR)) ** 1.6)
big('RING_WIDE', np.where(BR < .9, smooth(.35, .9, BR) ** 2, 1 - smooth(.9, .97, BR)))
big('SCORCH', np.floor(np.clip((1 - smooth(.25, .98, BR * (1 + .28 * noise(64, 5, 21)))) * 1.1, 0, 1) * 5) / 5, .35 + .3 * (noise(64, 9, 22) > .1))
f2 = np.zeros((B, B))
def stroke(img, x, y, t, l, w, depth):
    for q in np.linspace(0, l, int(l * 60) + 2):
        px_, py_ = x + math.cos(t) * q, y + math.sin(t) * q; img[:] = np.maximum(img, np.hypot(BX - px_, BY - py_) < w * (1 - q / l * .6)); 
        if depth and q > .08 and int(q * 60) % 6 == 0:
            for e in (-1, 1): stroke(img, px_, py_, t + e * .95, (l - q) * .5, w * .7, depth - 1)
for k in range(6): stroke(f2, 0, 0, k * math.pi / 3 + .2, .95, .028, 1)
big('FERN', f2)
f3 = np.zeros((B, B)); g = np.random.default_rng(33)
def split(img, x, y, t, l, w):
    n = int(l * 9) + 1
    for _ in range(n):
        t += g.uniform(-.45, .45); x2, y2 = x + math.cos(t) * l / n, y + math.sin(t) * l / n
        for q in np.linspace(0, 1, 9): img[:] = np.maximum(img, np.hypot(BX - x - (x2 - x) * q, BY - y - (y2 - y) * q) < w)
        x, y = x2, y2; w *= .88
        if g.random() < .38 and l > .3: split(img, x, y, t + g.choice([-1, 1]) * g.uniform(.5, 1), l * .4, w * .8)
for k in range(7): split(f3, 0, 0, k * 2 * math.pi / 7 + g.uniform(-.2, .2), g.uniform(.6, .92), .045)
big('CRACKS', f3 * (BR < .97))
big('CLOUD', np.clip((1 - smooth(.3, 1, BR * (1 + .35 * noise(64, 4, 41)))) * 1.05, 0, 1), .6 + .4 * smooth(-.9, .7, -BY * .8 + .5 * noise(64, 6, 42)))
big('SPLAT', (BR * (1 + .5 * noise(64, 4, 51)) < .62) | (np.hypot(BX - .6, BY + .5) < .1) | (np.hypot(BX + .62, BY - .45) < .13), np.where(np.hypot(BX + .2, BY + .2) < .18, 1, .8))
# smoke: four puffs, each in four moments. It is eaten away from holes and edges, it does not only get paler
for step in range(4):
    for i in range(4):
        w1, w2, n0 = noise(64, 3, 60 + i), noise(64, 3, 70 + i), noise(64, 5, 80 + i); xa, ya = BX + .22 * w1, BY + .22 * w2; r0 = np.hypot(xa, ya * (1 + .12 * (i % 2)))
        body = .97 - r0 + .36 * n0 * (.4 + r0) - step * (.1 + .09 * (n0 < 0)) - .12 * step * np.abs(np.sin(5 * xa + 3 * w2 + i) * np.cos(4 * ya + 2 * w1)); a = np.clip(body * (3.2 - step * .3), 0, 1) * (1 - smooth(.84, .99, BR)); a = np.floor(a * 6 + .35) / 6
        l = .62 + .38 * smooth(-.7, .8, -BY * .7 - BX * .35 + .6 * n0); big(f'SMOKE{step * 4 + i}', a * (.92 - .08 * step), np.floor(l * 7) / 7)
assert len(cells) <= 128 and len(large) <= 32, (len(cells), len(large))
im = np.zeros((512, 512, 4), np.uint8); im[..., :3] = 255
for i, (n, c) in enumerate(cells): y, x = i // 16 * 32, i % 16 * 32; im[y:y + 32, x:x + 32] = c
for i, (n, c) in enumerate(large): y, x = 256 + i // 8 * 64, i % 8 * 64; im[y:y + 64, x:x + 64] = c
out = M / 'assets/hogwarts_saga/textures/fx/atlas.png'; out.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(im).save(out, optimize=True)
names = [(n, i) for i, (n, _) in enumerate(cells)] + [(n, 128 + i) for i, (n, _) in enumerate(large)]
(M / 'java/dev/saga/vfx/engine/Sprites.java').write_text('package dev.saga.vfx.engine;\n\n/** Cells of textures/fx/atlas.png: below 128 small ones of 32 px, from 128 on big ones of 64 px. GENERATED by gen/atlas.py: do not edit. */\npublic final class Sprites {\n    private Sprites() {}\n    public static final int %s;\n}\n' % ', '.join(f'{n} = {i}' for n, i in names), 'utf-8')
print(len(cells), 'small and', len(large), 'big sprites,', out.stat().st_size, 'bytes')
