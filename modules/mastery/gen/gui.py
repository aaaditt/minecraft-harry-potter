#!/usr/bin/env python3
"""The sprites of the skill screen and of the lesson strip, drawn twice as large as they are shown. All original. Called by art.py; needs Pillow and numpy."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from symbols import SYMBOL
from itemkit import turn, FACE
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; OUT = A / 'textures/gui/sprites/mastery'
INK = dict(charms='7A5200', defence='8F2F18', flying='1C5A78', potions='6B2F68', herbology='4E5A10', creatures='5E3A1C', astronomy='343C94', transfiguration='1A5F59', duelling='55497A')
def rgb(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
def ramp(s): return np.array([rgb(c) for c in s.split()])
BRASS = ramp('3A2208 5A3A12 7A5218 9A6C22 B98B3E D2A650 EBCB74 F8E6A8'); PAPER = ramp('8A6E40 B49A68 CDB98C DBCAA0 E9DBB8 EFE3C4 F4EAD0')
def save(a, name):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)); OUT.mkdir(parents=True, exist_ok=True)
    if im.width > 200: al = np.array(im)[..., 3]; q = im.convert('RGB').quantize(64, dither=0).convert('RGBA'); q.putalpha(Image.fromarray(np.where(al > 127, 255, 0).astype(np.uint8))) if name.startswith('page') else q.putalpha(Image.fromarray(al)); im = q
    im.save(OUT / f'{name}.png', optimize=True)
def smooth(W, H, cell, seed):
    R = np.random.default_rng(seed); g = R.random((H // cell + 3, W // cell + 3)).astype(np.float32); return np.array(Image.fromarray(g).resize((W + 2 * cell, H + 2 * cell), Image.Resampling.BICUBIC))[cell:cell + H, cell:cell + W]
def tone(r, v): return r[np.clip(np.round(v * (len(r) - 1)), 0, len(r) - 1).astype(int)]

# ---------------------------------------------------------------- parchment
def page(name, w, h):
    W, H = w * 2, h * 2; y, x = np.mgrid[0:H, 0:W]; n = smooth(W, H, 64, 3) * .6 + smooth(W, H, 22, 4) * .4; worn = smooth(W, H, 14, 5) * 5 + smooth(W, H, 5, 6) * 2; e = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) - worn + 1
    v = .68 + .16 * (n - .5); v = np.where(e < 26, v - .2 * (1 - e / 26) ** 2, v); c = tone(np.array([PAPER[0] + (PAPER[-1] - PAPER[0]) * t for t in np.linspace(0, 1, 26)]) * .3 + .7 * tone(PAPER, np.linspace(0, 1, 26)), v)
    c = np.where((e < 5)[..., None], rgb('A98C58'), c); c = np.where((e < 2.6)[..., None], rgb('6B4E2C'), c); im = Image.fromarray(np.dstack([c, np.where(e < 0, 0, 255)]).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
    for sx in (0, 1):                                                                       # brass corners, each held by a pin
        for sy in (0, 1):
            q = lambda px, py: (W - 1 - px if sx else px, H - 1 - py if sy else py)
            for py in range(30):
                for px in range(30):
                    if px + py < 30 and not (px > 9 and py > 9): im.putpixel(q(px, py), tuple(BRASS[1 if px + py > 27 or px in (0, 9) and py > 9 or py in (0, 9) and px > 9 else 6 if min(px, py) < 2 else 4 if min(px, py) < 6 else 3].astype(int)) + (255,))
            for k, (px, py) in enumerate(((5, 5), (5, 20), (20, 5))): a, b = q(px, py); d.ellipse((a - 2, b - 2, a + 2, b + 2), fill=tuple(BRASS[7 if not sy else 6].astype(int)) + (255,), outline=tuple(BRASS[1].astype(int)) + (255,))
    save(im, name)

# ---------------------------------------------------------------- the astrolabe. Radii are parts of the outer one; SkillView uses the same numbers
RINGS = (.685, .565, .445, .335)
def astrolabe(name, r):
    K = 3; S = r * 2 * 2 * K; y, x = (np.mgrid[0:S, 0:S] + .5 - S / 2) / (S / 2); d = np.hypot(x, y); a = np.arctan2(x, -y) % math.tau; lit = (-x * .55 - y * .83) / np.maximum(d, 1e-6); px = 1 / (r * 2)
    brushed = smooth(S, S, 4, 2)[:, :] * .03; v = .50 + .10 * np.sin(a * 2 - .9) * np.clip(d, .3, 1) + brushed                                        # turned metal: two soft fans of light
    def groove(c, w, k=1.): nonlocal v; q = np.abs(d - c) / (w * px); v = np.where(q < 1, v - .30 * k, v); v = np.where((d > c + w * px) & (d < c + w * px + 1.3 * px) | (d < c - w * px) & (d > c - w * px - 1.3 * px), v + .10 * k * np.where(d > c, lit, -lit), v)
    def raised(c0, c1, up=.16): nonlocal v; m = (d > c0) & (d < c1); v = np.where(m, v + .04, v); v = np.where(m & (d > c1 - 2 * px), v + up * lit, v); v = np.where(m & (d < c0 + 2 * px), v - up * lit, v)
    plate = (d > .19) & (d < .885); v = np.where(plate, v - .09 - .05 * ((d - .19) / .7), v)
    raised(.885, .995)
    for c in RINGS: raised(c - .046, c + .046, .2); groove(c, 1.0, .75)
    groove(.79, .8, .5)
    for i in range(72):                                                                      # degrees on the rim, a long one for every subject
        t = i * math.tau / 72; w = np.abs((a - t + math.pi) % math.tau - math.pi) * d; lo = .90 if i % 8 == 0 else .94 if i % 2 == 0 else .955; m = (w < (1.5 if i % 8 == 0 else .8) * px) & (d > lo) & (d < .975); v = np.where(m, v - .34, v)
    for i in range(9):
        t = i * math.tau / 9; w = np.abs((a - t + math.pi) % math.tau - math.pi) * d; v = np.where((w < 1.1 * px) & (d > .2) & (d < .885), v - .26, v); v = np.where((w >= 1.1 * px) & (w < 2.2 * px) & (d > .2) & (d < .885), v + .07, v)
        for c in RINGS: m = np.hypot(x - c * math.sin(t), y + c * math.cos(t)); v = np.where(m < 4.2 * px, v - .16, v); v = np.where((m >= 4.2 * px) & (m < 5.4 * px), v + .1, v)
        u = t + math.tau / 18                                                                # a small engraved star between two spokes
        for c, q in ((.79, 9), (.62, 5)): X, Y = x - c * math.sin(u), y + c * math.cos(u); s = (np.abs(X) ** .6 + np.abs(Y) ** .6) ** (1 / .6); v = np.where(s < q * px, v - .22, v)
    raised(.0, .19, .24); groove(.16, .8, .8); v = np.where(d < .15, v - .10, v)
    pin = lambda X, Y, q: np.hypot(x - X, y - Y) < q * px
    for i in range(9): t = (i + .5) * math.tau / 9; v = np.where(pin(.94 * math.sin(t), -.94 * math.cos(t), 2.4), .86, v)
    al = np.clip((1 - d) / px * .5, 0, 1); c = tone(np.array([BRASS[0] + (BRASS[-1] - BRASS[0]) * t for t in np.linspace(0, 1, 20)]) * .25 + .75 * tone(BRASS, np.linspace(0, 1, 20)), np.clip(v, .05, .97)); c = np.where((d > 1 - 2.2 * px)[..., None], BRASS[0], c)
    im = np.dstack([c * al[..., None], al * 255]).reshape(S // K, K, S // K, K, 4).mean((1, 3)); q = im[..., 3:] / 255; im[..., :3] = np.where(q > 0, im[..., :3] / np.maximum(q, 1e-3), 0); save(im, name)
def hand(name, r):
    """The brass pointer: turns about its middle, the long end up."""
    W, H = 15 * 2, r * 4; im = Image.new('RGBA', (W * 4, H * 4)); d = ImageDraw.Draw(im); m = W * 2; s = lambda q: tuple(BRASS[q].astype(int)) + (255,)
    def shape(pts, q): d.polygon([(m + X * 4, Y * 4) for X, Y in pts], fill=s(q))
    tip, mid, end = 3, H / 2, H / 2 + r * .62
    for k, (o, c) in enumerate(((2, 0), (0, 5))): shape([(0, tip - o * 2), (5 + o, tip + 18), (2.2 + o, tip + 26), (3.4 + o, mid), (2.2 + o, end - 8), (6 + o, end + 2), (0, end + 8 + o), (-6 - o, end + 2), (-2.2 - o, end - 8), (-3.4 - o, mid), (-2.2 - o, tip + 26), (-5 - o, tip + 18)], c)
    shape([(0, tip + 3), (4, tip + 17), (1.6, tip + 26), (2.4, mid), (0, end)], 3); shape([(0, tip + 6), (-3, tip + 17), (0, tip + 20)], 7)
    for q, c in ((11, 0), (9, 4), (6, 6), (3, 1)): d.ellipse((m - q * 4, mid * 4 - q * 4, m + q * 4, mid * 4 + q * 4), fill=s(c))
    save(im.resize((W, H), Image.Resampling.LANCZOS), name)

# ---------------------------------------------------------------- seals, stamps, medallions, small things
def blob(S, r, wob, seed):
    R = np.random.default_rng(seed); K = 4; y, x = (np.mgrid[0:S * K, 0:S * K] + .5) / K - S / 2; a = np.arctan2(y, x); p = R.random(4) * 6.28; return np.hypot(x, y) / (r + wob * (np.sin(a * 5 + p[0]) * .6 + np.sin(a * 8 + p[1]) * .4)), x, y, K
def down(c, al, K): S = c.shape[0] // K; q = np.dstack([c * al[..., None], al * 255]).reshape(S, K, S, K, 4).mean((1, 3)); a = q[..., 3:] / 255; q[..., :3] = np.where(a > 0, q[..., :3] / np.maximum(a, 1e-3), 0); q[..., 3] = np.where(q[..., 3] > 120, 255, 0); return q
def wax(col, S=44, seed=1, faded=False):
    d, x, y, K = blob(S, S / 2 - 2, 1.3, seed); b = rgb(col); lit = np.clip(-(x * .6 + y * .8) / (S / 2), -1, 1); hi = rgb('FFEED8'); lo = rgb('160812'); inner = d < .70; rim = (d >= .70) & (d < .78)
    k = np.where(inner, -.20, .10 * lit + .05) + np.where(rim, -.34 * lit - .06, 0) + np.where((d > .9), .34 * lit - .12, 0); k = np.round(k * 9) / 9; c = np.where(k[..., None] > 0, b + (hi - b) * np.clip(k, 0, 1)[..., None], b + (lo - b) * np.clip(-k, 0, 1)[..., None]); c = np.where((d > .955)[..., None], b * .42, c)
    if faded: g = rgb('B7A47C'); c = c * .32 + g * .68
    return down(c, (d < 1).astype(float), K)
def sign(im, rows, k, col, shade, soft, deep):
    rows = rows.split(); n = len(rows); o = (im.shape[0] - n * k) // 2
    for off, c in ((1, rgb(deep)), (0, None)):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == '.': continue
                q = c if c is not None else rgb(col) if ch == '#' else rgb(shade); im[o + j * k + off:o + j * k + k + off, o + i * k + off:o + i * k + k + off, :3] = q
    return im
def seals():
    for i, (n, c) in enumerate(INK.items()):
        d = '%02X%02X%02X' % tuple((rgb(c) * .35).astype(int)); save(sign(wax(c, seed=i), SYMBOL[n], 2, 'FBF1D8', 'D8C49A', 0, d), 'seal_' + n); save(sign(wax(c, seed=i, faded=True), SYMBOL[n], 2, c, '%02X%02X%02X' % tuple((rgb(c) * .6 + rgb('B7A47C') * .4).astype(int)), 0, 'D6C69E'), 'shut_' + n)
        rows = SYMBOL[n].split()                       # the same sign, large and faint, for the page of the subject: only its outline and a hatching
        soft = lambda keep: np.array(Image.fromarray(np.kron(np.array([[255. if ch in keep else 0 for ch in r] for r in rows], np.uint8), np.ones((16, 16), np.uint8))).filter(ImageFilter.GaussianBlur(9)), float) / 255       # blurred and cut again: the steps of the small sign become curves
        every, dark = soft('#' + ''.join(set(''.join(rows)) - set('.#'))), soft('#'); yy, xx = np.mgrid[0:every.shape[0], 0:every.shape[1]]; inside = every > .45; edge = inside & (every < .60) | inside & (np.abs(dark - .5) < .05); line = inside & ((xx + yy) % 7 < np.where(dark > .5, 2, 1)); g = np.dstack([np.full(every.shape + (3,), rgb(c)), np.where(edge, 84, np.where(line, 34, 0))])
        save(g, 'ghost_' + n)
LETTER = {'A': '.###. #...# ##### #...# #...#', 'E': '##### #.... ####. #.... #####', 'O': '.###. #...# #...# #...# .###.'}
def stamps():
    for i, (ch, c) in enumerate((('A', '6E6248'), ('E', '2F5E6E'), ('O', '9A6A14'))): save(sign(wax(c, 26, 20 + i), LETTER[ch], 2, 'FBF1D8', 'FBF1D8', 0, '2A1A10'), f'stamp_{i}')
    d, x, y, K = blob(26, 11, .3, 3); a = np.arctan2(y, x); c = np.zeros(d.shape + (3,)) + rgb('8A7452'); save(down(c, ((d < 1) & (d > .86) & ((a * 9 / math.pi) % 2 < 1.2)).astype(float), K), 'stamp_none')
def round_(S, name, face, rim, edge='3A2208', glow=None):
    d, x, y, K = blob(S, S / 2 - 1, 0, 1); lit = -(x * .6 + y * .8) / (S / 2); c = np.zeros(d.shape + (3,)) + rgb(face); c += np.where(d < .74, -lit * 10, 0)[..., None]; m = (d > .76) & (d < .94); c = np.where(m[..., None], tone(ramp(rim), np.clip(.5 + .5 * lit, 0, 1)), c); c = np.where(((d >= .94) | (d > .72) & (d <= .76))[..., None], rgb(edge), c)
    if glow: c = np.where(((d > .64) & (d < .70))[..., None], rgb(glow), c)
    save(down(c, (d < 1).astype(float), K), name)
GOLD, DULL = '7A5218 9A6C22 B98B3E D2A650 EBCB74 F8E6A8', '8A7452 A08A64 B49E76 C4B088'
def bead():
    d, x, y, K = blob(22, 10.5, 0, 1); c = np.zeros(d.shape + (3,)) + rgb('F8F0DA'); c = np.where((d > .84)[..., None], rgb('3A2208'), c); save(down(c, (d < 1).astype(float), K), 'bead')
def small():
    round_(52, 'node_full', 'F1E5C8', GOLD); round_(52, 'node_now', 'F8F0DA', GOLD, glow='B98B3E'); round_(52, 'node_empty', 'D2C196', DULL, '7A6646'); round_(14, 'pip_full', 'EBCB74', GOLD); round_(14, 'pip_now', 'F8F0DA', GOLD, glow='D2A650'); round_(14, 'pip_empty', 'D2C196', DULL, '7A6646'); bead()
    d, x, y, K = blob(64, 30, 0, 1); save(down(np.zeros(d.shape + (3,)) + np.where((d > .90)[..., None], rgb('F8E6A8'), rgb('B98B3E')), ((d < 1) & (d > .84)).astype(float), K), 'focus')      # a ring of light round what is chosen
    im = np.zeros((36, 36, 4)); yy, xx = np.mgrid[0:36, 0:36]; im[...] = (*rgb('D2C196'), 150); im[..., 3] = np.where(np.hypot(xx - 17.5, yy - 17.5) < 17.6, 150, 0); save(im, 'veil')
    for n in ('box', 'tick'):
        im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im); d.rectangle((1, 1, 14, 14), outline=(107, 85, 64, 255), fill=(244, 234, 205, 255)); d.line((2, 15, 14, 15), fill=(169, 140, 88, 255))
        if n == 'tick': [d.line((3, 7 + o, 6, 11 + o), fill=(74, 92, 32, 255), width=1) or d.line((6, 11 + o, 14, 1 + o), fill=(74, 92, 32, 255), width=1) for o in (0, 1, -1)]
        save(im, n)
    for n in ('on', 'off'):                                                                  # a life is a candle
        im = Image.new('RGBA', (14, 22)); d = ImageDraw.Draw(im); d.rectangle((4, 10, 9, 19), fill=(244, 234, 205, 255) if n == 'on' else (150, 136, 110, 255)); d.line((4, 10, 4, 19), fill=(214, 198, 158, 255)); d.rectangle((2, 20, 11, 21), fill=tuple(BRASS[3].astype(int)) + (255,)); d.line((3, 11, 3, 14), fill=(244, 234, 205, 255) if n == 'on' else (150, 136, 110, 255)); d.line((7, 8, 7, 10), fill=(46, 33, 24, 255))
        if n == 'on': d.polygon([(7, 0), (10, 5), (9, 8), (5, 8), (4, 5)], fill=(224, 122, 32, 255)); d.polygon([(7, 3), (8, 6), (6, 7), (6, 5)], fill=(255, 226, 138, 255))
        save(im, 'life_' + n)
    K = 3; W, H = 184 * 2 * K, 30 * 2 * K; y, x = np.mgrid[0:H, 0:W] / (2 * K); w, h = 184, 30; curl = np.minimum(x, w - x); body = (y > 3 + .4 * np.sin(x * .21)) & (y < h - 5 + .5 * np.sin(x * .17 + 2)) & (curl > 6); roll = (curl <= 9) & (curl > 1) & (y > .6) & (y < h - 2.5)      # a slip of parchment between two rolled ends
    v = .66 + .05 * np.sin(x * .05 + 1) - .22 * np.clip(1 - (curl - 9) / 9, 0, 1) * (curl > 9) - .10 * (y > h - 9); v = np.where(roll, .80 - .55 * np.abs((curl - 4.2) / 4.8) ** 1.4, v); c = tone(PAPER, np.clip(v, 0, 1)); out = ~(body | roll); im = np.dstack([c, np.where(out, 0, 255)]); small_ = im.reshape(h * 2, K, w * 2, K, 4).mean((1, 3)); small_[..., 3] = np.where(small_[..., 3] > 127, 255, 0); a = small_[..., 3] > 0; e = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1)); small_[e, :3] = rgb('5A3A1C'); save(small_, 'slip'); (OUT / 'slip.png.mcmeta').write_text(json.dumps({'gui': {'scaling': {'type': 'nine_slice', 'width': 184, 'height': 30, 'border': 14, 'stretch_inner': True}}}))

# ---------------------------------------------------------------- pictures of what a rank gives: our own models, photographed
PICS = dict(charms='feather lantern cushion book sign_sun bell', defence='wardrobe_door sign_swan mark_defence sign_crown sign_lion sign_moon', flying='mark_flying sign_ship bludger bell snitch_ball quill', potions='ladle goblet bottle cauldron jar puff', herbology='pot mandrake thorns snare_seed flower sunpetal', creatures='mark_creatures instrument3 track_fresh sign_lion cushion coin', astronomy='star_chart planet1 dial planet3 sign_ship planet2', transfiguration='goblet goblet_broken stone bird sign_key flame', duelling='dummy mark_duelling broken_piece knight rook king')
def photo(model, size, yaw=32, pitch=24, tint=(200, 120, 220)):
    f = A / f'models/item/lesson/{model}.json'; f = f if f.exists() else A / f'models/item/{model}.json'; m = json.loads(f.read_text()); T = {k: np.array(Image.open(A / 'textures' / ((v['sprite'] if isinstance(v, dict) else v).split(':')[1] + '.png')).convert('RGBA'), float) for k, v in m['textures'].items()}; flat = model.startswith(('sign', 'mark', 'dial', 'track')); R = turn((90 if model == 'dial' else 0, 0, 0)) if model == 'dial' else turn((62 if model == 'track_fresh' else 0 if flat else pitch, 0, 0)) @ turn((0, 0 if model.startswith('sign') else 180 if flat and model != 'track_fresh' else 180 + yaw, 0)); Q = []
    if model == 'coin': R = turn((70, 0, 0)) @ R
    for e in m['elements']:
        a, b = np.array(e['from'], float), np.array(e['to'], float); r = e.get('rotation'); E, o = np.eye(3), np.zeros(3)
        if r: o = np.array(r['origin'], float); E = turn([r['angle'] if r['axis'] == x else 0 for x in 'xyz'] if 'axis' in r else (r.get('x', 0), r.get('y', 0), r.get('z', 0)))
        for n, q in e['faces'].items():
            ax, ay, nn, corner = FACE[n]; c, du, dv = (np.array(v, float) for v in corner(a, b)); w, h = b[ax] - a[ax], b[ay] - a[ay]; N = R @ E @ np.array(nn, float)
            if N[2] > 1e-6: Q.append((R @ (E @ (c - o) + o), R @ E @ du * w, R @ E @ dv * h, N, q.get('uv', (0, 0, 16, 16)), T[q['texture'][1:]], 'tintindex' in q, e.get('light_emission', 0) / 15))
    P = np.array([p for c, u, v, *_ in Q for p in (c, c + u, c + v, c + u + v)])[:, :2]; lo, hi = P.min(0), P.max(0); K = 3; S = size * K; k = (S - 2) / max(hi - lo); mid = (lo + hi) / 2; out = np.zeros((S, S, 4)); Z = np.full((S, S), -1e9)
    for c, u, v, N, uv, t, ti, gl in sorted(Q, key=lambda q: q[5][..., 3].min()  < 250):
        M = np.array([[u[0], v[0]], [u[1], v[1]]]) * k; D = np.linalg.det(M)
        if abs(D) < 1e-9: continue
        o = np.array([(c[0] - mid[0]) * k, (c[1] - mid[1]) * k]); cs = np.array([o, o + M[:, 0], o + M[:, 1], o + M[:, 0] + M[:, 1]]); x0, y0 = np.floor(cs.min(0) + S / 2).astype(int); x1, y1 = np.ceil(cs.max(0) + S / 2).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S), min(y1, S)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5 - S / 2, np.arange(y0, y1) + .5 - S / 2); I = np.linalg.inv(M); s_ = I[0, 0] * (X - o[0]) + I[0, 1] * (Y - o[1]); t_ = I[1, 0] * (X - o[0]) + I[1, 1] * (Y - o[1]); z = c[2] + s_ * u[2] + t_ * v[2]; ok = (s_ >= 0) & (s_ <= 1) & (t_ >= 0) & (t_ <= 1) & (z > Z[y0:y1, x0:x1]); th, tw = t.shape[:2]
        col = t[np.clip(((uv[1] + (uv[3] - uv[1]) * t_) / 16 * th).astype(int), 0, th - 1), np.clip(((uv[0] + (uv[2] - uv[0]) * s_) / 16 * tw).astype(int), 0, tw - 1)]; ok &= col[..., 3] > 25; l = max(gl, min(1, .62 + .5 * max(0, N @ np.array([-.35, .75, .55])))); al = col[..., 3:] / 255; cc = col[..., :3] * l * (np.array(tint) / 255 if ti else 1); w = out[y0:y1, x0:x1]; w[ok] = np.dstack([w[..., :3] * (1 - al) + cc * al, np.maximum(w[..., 3:], col[..., 3:])])[ok]; zz = Z[y0:y1, x0:x1]; zz[ok & (al[..., 0] > .9)] = z[ok & (al[..., 0] > .9)]
    out = out[::-1]; q = out.copy(); q[..., :3] *= q[..., 3:] / 255; q = q.reshape(size, K, size, K, 4).mean((1, 3)); al = q[..., 3:] / 255; q[..., :3] = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-3), 0); q[..., 3] = np.where(q[..., 3] > 100, 255, 0); im = np.zeros((size + 2, size + 2, 4)); im[1:-1, 1:-1] = q; a = im[..., 3] > 0; e = ~a & (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)); im[e] = (46, 33, 24, 255); return im
def pics():
    for s, l in PICS.items():
        for i, n in enumerate(l.split()): save(photo(n, 32, tint=(190, 110, 210) if n in ('puff', 'bottle') else (255, 255, 255)), f'pic_{s}_{i}')

def main():
    page('page_s', 308, 226); page('page_l', 420, 262); astrolabe('astrolabe_s', 86); astrolabe('astrolabe_l', 110); hand('hand_s', 86); hand('hand_l', 110); seals(); stamps(); small(); pics()
if __name__ == '__main__': main(); print(len(list(OUT.glob('*.png'))), 'sprites,', sum(f.stat().st_size for f in OUT.glob('*.png')) // 1024, 'KB')
