#!/usr/bin/env python3
"""The 24 chocolate frog cards of the journal: a face of its own for every witch and wizard. card_<n> is the small one in the grid, bigcard_<n> the one that is read.
Run: python modules/guide/gen/portraits.py        Units: the card is 28 x 34."""
import math, random
from PIL import Image
from plates import GOLD, GOLD_L, INK, Pad, art, cos, curve, h, mix, rad, sin, star, tau

LINE = '1c1420'; SKIN = {'pale': 'f0d3b8', 'fair': 'e8bf9c', 'tan': 'd3a176', 'brown': 'a8744c', 'grey': 'd8c8b8', 'rosy': 'efbfa2'}
dark = lambda c, t=.3: mix(h(c) if isinstance(c, str) else c, h('241a30'), t)
light = lambda c, t=.3: mix(h(c) if isinstance(c, str) else c, h('fff2d8'), t)
def shape(p, pts, c, w=.32, line=LINE): p.p(pts, c); p.l([*pts, pts[0]], line, w)

class Bust:
    """One head and shoulders. Every part has an outline, a shadow on its right side and a light on its left."""
    def __init__(s, p, skin='fair', x=14, y=15.4, w=4.5, hh=5.6, look=0, old=False): s.p, s.skin, s.x, s.y, s.w, s.h, s.look, s.old = p, SKIN.get(skin, skin), x, y, w, hh, look, old
    def back(s, c, L=12, wide=2.4, wave=0, n=5):              # hair that falls behind the shoulders
        x, y, w = s.x, s.y, s.w; side = lambda k: [(x + k * (w + .6), y - 4), *[(x + k * (w + wide * (.5 + .5 * i / n) + wave * (i % 2)), y - 2 + L * i / n) for i in range(1, n + 1)]]
        shape(s.p, curve([(x, y - s.h - 1.6), *side(1)], 5) + curve([*reversed(side(-1)), (x, y - s.h - 1.6)], 5), c)
        for k in (-1, 1): [s.p.l(curve([(x + k * (w + .2 + j), y - 1), (x + k * (w + .5 + j + wave * .6), y + L * .4), (x + k * (w + .3 + j), y + L * .9)], 5), dark(c, .35), .3) for j in (.5, 1.4)]
    def robe(s, c, trim=None, wide=10.5, collar='v', y=23.4):
        p, x = s.p, s.x; p.r(x - 1.9, s.y + 3, x + 1.9, y + 1.5, dark(s.skin, .28)); b = curve([(x - wide, 33.5), (x - wide + .6, y + 3.4), (x - wide * .55, y + .6), (x - 2.2, y - .6)], 5) + curve([(x + 2.2, y - .6), (x + wide * .55, y + .6), (x + wide - .6, y + 3.4), (x + wide, 33.5)], 5)
        shape(p, b, c); p.p(curve([(x + 3, y), (x + wide * .6, y + 1), (x + wide - .8, y + 3.8), (x + wide - .3, 33.4)], 5) + [(x + 4.6, 33.4)], dark(c, .28)); t = trim or light(c, .35)
        if collar == 'v': shape(p, [(x - 3.4, y - .9), (x - .1, y + 5.4), (x + .1, y + 5.4), (x + 3.4, y - .9), (x + 4.6, y + .3), (x, y + 8.4), (x - 4.6, y + .3)], t); p.l([(x, y + 8), (x, 33)], dark(c, .5), .35)
        elif collar == 'high': shape(p, [(x - 4, y - 2.6), (x - 2, y + 1.6), (x, y + 2.6), (x + 2, y + 1.6), (x + 4, y - 2.6), (x + 5, y + 1), (x, y + 5), (x - 5, y + 1)], t); p.l([(x, y + 4), (x, 33)], dark(c, .5), .35)
        elif collar == 'round': p.a(x, y - 1, 4.4, 4.4, 10, 170, LINE, 1.9); p.a(x, y - 1, 4.4, 4.4, 10, 170, t, 1.3)
    def face(s, eye='5a4030', brow=None, mouth='calm', nose=1.0, cheeks=False):
        p, x, y, w, H, sk = s.p, s.x, s.y, s.w, s.h, s.skin
        for k in (-1, 1): p.e(x + k * (w + .1), y + .2, .95, 1.4, LINE); p.e(x + k * (w + .05), y + .2, .68, 1.1, sk if k < 0 else dark(sk, .2))
        f = curve([(x, y - H), (x + w * .8, y - H * .72), (x + w, y - .4), (x + w * .8, y + H * .48), (x + w * .28, y + H), (x - w * .28, y + H), (x - w * .8, y + H * .48), (x - w, y - .4), (x - w * .8, y - H * .72), (x, y - H)], 5); shape(p, f, sk)
        p.p(curve([(x + w * .5, y - H * .84), (x + w * .96, y - .4), (x + w * .78, y + H * .48), (x + w * .28, y + H * .97), (x + w * .5, y + H * .3), (x + w * .62, y - H * .3)], 5), dark(sk, .17)); q = s.look
        for k in (-1, 1):
            ex = x + k * w * .43; p.e(ex, y - .2, 1.12, .78, dark(sk, .3)); p.e(ex, y - .15, .98, .62, 'fbf6ec'); p.e(ex + q * .35, y - .15, .58, .6, eye); p.e(ex + q * .35, y - .15, .27, .32, LINE); p.e(ex + q * .35 - .2, y - .36, .14, .14, 'ffffff'); p.l([(ex - 1.05, y - .5), (ex, y - .92), (ex + 1.05, y - .5)], LINE, .28)
            p.l(curve([(ex - k * 1.1, y - 1.75 + (.35 if mouth == 'stern' else 0)), (ex, y - 2.05), (ex + k * 1.2, y - 1.6)], 4), brow or dark(sk, .6), .5)
            if cheeks: p.e(x + k * w * .56, y + 1.7, 1.05, .7, mix(h(sk), h('e07a68'), .45))
            if s.old: p.l([(ex - .8, y + .95), (ex + .7, y + 1)], dark(sk, .28), .22); p.l([(x + k * w * .34, y + 2.1), (x + k * w * .52, y + 3.2)], dark(sk, .28), .25)
        if s.old: [p.l([(x - 1.6, y - 3.1 - i), (x + 1.6, y - 3.1 - i)], dark(sk, .2), .22) for i in (0, .8)]
        p.l(curve([(x + .1, y - .5), (x + .75 * nose, y + 1.5), (x - .2, y + 1.9)], 4), dark(sk, .42), .34); m = y + H * .56
        if mouth == 'smile': p.l(curve([(x - 1.5, m - .2), (x, m + .6), (x + 1.5, m - .3)], 5), '7a2f30', .42)
        elif mouth == 'grin': p.p(curve([(x - 1.7, m - .4), (x, m), (x + 1.7, m - .4), (x + .9, m + 1), (x - .9, m + 1), (x - 1.7, m - .4)], 4), '6a2428'); p.l([(x - 1.3, m), (x + 1.3, m)], 'fbf6ec', .36)
        elif mouth == 'stern': p.l([(x - 1.2, m + .2), (x, m), (x + 1.2, m + .3)], '7a3a34', .4)
        elif mouth == 'lips': p.p(curve([(x - 1.3, m), (x - .3, m - .4), (x, m - .25), (x + .3, m - .4), (x + 1.3, m), (x, m + .7), (x - 1.3, m)], 4), 'a83a40')
        else: p.l([(x - 1.2, m), (x + 1.2, m)], '7a3a34', .4)
    def top(s, c, part=0, low=.36, puff=0):                   # hair over the forehead
        p, x, y, w, H = s.p, s.x, s.y, s.w, s.h; a = curve([(x - w - .4, y + .4), (x - w - .7 - puff, y - H * .55), (x - w * .4, y - H - 1.3 - puff), (x + w * .4, y - H - 1.3 - puff), (x + w + .7 + puff, y - H * .55), (x + w + .4, y + .4)], 6); b = curve([(x + w - .3, y - 1.6), (x + w * .55, y - H * (low + .2)), (x + part, y - H * (low + .42)), (x - w * .55, y - H * (low + .2)), (x - w + .3, y - 1.6)], 5); shape(p, a + b, c)
        for i in range(-2, 3): p.l(curve([(x + part, y - H * .8), (x + i * 1.3, y - H * .96 - puff * .6), (x + i * 2.1, y - H * .7)], 4), dark(c, .3) if i % 2 else light(c, .25), .26)
    def beard(s, c, L=9, wide=1.0, tip=1.2, lip=True, wave=0):
        p, x, y, w, H = s.p, s.x, s.y, s.w * wide, s.h; e = y + H * .55 + L; m = y + H * .4
        pts = curve([(x - w - .1, y + .5), (x - w * .86, y + H * .7), (x - w * .72 - wave, y + H * .55 + L * .5), (x - tip * .5, e), (x + tip * .5, e), (x + w * .72 + wave, y + H * .55 + L * .5), (x + w * .86, y + H * .7), (x + w + .1, y + .5)], 6) + curve([(x + w * .72, y + 1.9), (x + w * .4, m), (x, m - .2), (x - w * .4, m), (x - w * .72, y + 1.9)], 5)
        shape(p, pts, c); p.p(curve([(x + w * .8, y + 1.6), (x + w * .8, y + H * .7), (x + w * .6 + wave, y + H * .55 + L * .5), (x + tip * .4, e - .3), (x + w * .3, y + H + L * .2)], 5), dark(c, .16))
        for i in range(-3, 4): p.l(curve([(x + i * w * .22, m + 1.6), (x + i * w * .2 + wave * .4 * (-1) ** i, y + H * .5 + L * .5), (x + i * tip * .14, e - 1 - abs(i) * .5)], 5), dark(c, .3) if i % 2 else light(c, .4), .24)
        if lip: p.l(curve([(x - 1.1, m + 1), (x, m + 1.25), (x + 1.1, m + 1)], 4), '7a2f30', .42); s.tache(c, .9)
    def tache(s, c, k=1.0, curl=0): x, m = s.x, s.y + s.h * .37; [shape(s.p, curve([(x, m), (x + q * 1.6 * k, m - .3), (x + q * 3.1 * k, m + 1.1 - curl), (x + q * 1.5 * k, m + 1), (x, m + .7)], 5), c, .22) for q in (-1, 1)]
    def cone(s, c, band=GOLD, hh=11, lean=0, brim=7.6, y=None):
        p, x = s.p, s.x; y = s.y - s.h * .58 if y is None else y; k = curve([(x - 4.7, y), (x - 3.2, y - hh * .45), (x - .8 + lean, y - hh), (x + .9 + lean, y - hh + .4), (x + 3.5, y - hh * .45), (x + 4.7, y)], 6); shape(p, k, c)
        p.p(curve([(x + 1.4, y), (x + 1.6, y - hh * .5), (x + .5 + lean, y - hh + .5), (x + 3.3, y - hh * .45), (x + 4.5, y)], 5), dark(c, .28)); p.p([(x - 4.7, y), (x - 4.2, y - 1.9), (x + 4.3, y - 1.9), (x + 4.7, y)], band); p.l([(x - 4.2, y - 1.9), (x + 4.3, y - 1.9)], LINE, .25)
        shape(p, curve([(x - brim, y + .5), (x - 4, y - .5), (x, y - .1), (x + 4, y - .5), (x + brim, y + .5), (x + 4, y + 1.3), (x, y + 1.5), (x - 4, y + 1.3), (x - brim, y + .5)], 5), light(c, .12))
    def glasses(s, c=GOLD_L, half=False, r=1.45):
        for k in (-1, 1):
            ex = s.x + k * s.w * .43
            if half: s.p.a(ex, s.y - .1, r, r * .9, 0, 180, c, .36); s.p.l([(ex - r, s.y - .1), (ex + r, s.y - .1)], c, .36)
            else: s.p.o(ex, s.y - .1, r, r, c, .36)
        s.p.l([(s.x - .5, s.y - .1), (s.x + .5, s.y - .1)], c, .32)

def field(p, a, b, seed=0):
    """Background: light behind the head, dark at the rim."""
    p.r(0, 0, 28, 34, b)
    for i in range(16, 0, -1): p.e(14, 14, i * 1.25, i * 1.35, mix(h(a), h(b), i / 16))
def frame(p):
    for m, c, w in ((.5, '3a2408', 1.1), (.75, GOLD, 1.0), (1.7, '3a2408', .3), (2.0, GOLD_L, .3)): p.l([(m, m), (28 - m, m), (28 - m, 34 - m), (m, 34 - m), (m, m)], c, w)
    for x in (0, 28):
        for y in (0, 34): k, q = (1 if x == 0 else -1), (1 if y == 0 else -1); p.p([(x, y), (x + k * 4.2, y), (x, y + q * 4.2)], '3a2408'); p.p([(x + k * .6, y + q * .6), (x + k * 3.2, y + q * .6), (x + k * .6, y + q * 3.2)], GOLD_L)
def flame(p, x, y, s, a, b, c): p.p(curve([(x - 2 * s, y), (x - 2.2 * s, y - 2.4 * s), (x - .3 * s, y - 6 * s), (x + 1 * s, y - 3.6 * s), (x + 2.1 * s, y - 2.6 * s), (x + 1.9 * s, y)], 5), a); p.p(curve([(x - 1.2 * s, y), (x - 1.2 * s, y - 1.8 * s), (x, y - 4 * s), (x + 1.2 * s, y - 1.8 * s), (x + 1.1 * s, y)], 5), b); p.e(x, y - 1 * s, .6 * s, 1 * s, c)
def bird(p, x, y, s, c, k=1): shape(p, curve([(x - k * 2.6 * s, y + .6 * s), (x - k * .6 * s, y - .8 * s), (x + k * .8 * s, y - 1.5 * s), (x + k * 1.7 * s, y - .8 * s), (x + k * .8 * s, y + .8 * s), (x - k * .8 * s, y + 1.1 * s)], 4), c, .24); p.p([(x + k * 1.6 * s, y - 1 * s), (x + k * 2.6 * s, y - .6 * s), (x + k * 1.5 * s, y - .4 * s)], 'e0a03c'); p.e(x + k * 1.05 * s, y - .9 * s, .2 * s, .2 * s, 'fff0c0'); p.l([(x - k * 1.4 * s, y + .3 * s), (x + k * .2 * s, y + .2 * s)], LINE, .25)

def merlin(p):
    field(p, '4a62b0', '141a3c'); [star(p, *q, 'fff3c8') for q in ((5, 6, 1), (23, 9, .8), (22.6, 4.6, .5), (5, 13, .6))]; b = Bust(p, 'fair', old=True); b.back('dfe2ea', 12, 2.4, .4); b.robe('34509e', 'c9a24a'); b.face('3f78c0', 'eef0f6'); b.beard('eceef4', 14, 1.1, 1.6, wave=.5); b.cone('2c4590', GOLD_L, 10.4, 1.4); [star(p, *q, 'ffe08a') for q in ((13, 8.4, .8), (15.4, 5.6, .6), (11.6, 9.8, .4))]
def morgan(p):
    field(p, '7a5a9a', '221632'); b = Bust(p, 'pale'); b.back('1e1822', 15, 2.6, .3); b.robe('2e6a4c', 'c9a24a', 9.6); b.face('4aa06c', '1e1822', 'lips'); b.top('241c2a', 0, .3); p.l(curve([(9.6, 12.2), (14, 11.2), (18.4, 12.2)], 5), GOLD_L, .5); p.e(14, 11.7, .8, 1, LINE); p.e(14, 11.7, .55, .75, '4ad08a'); bird(p, 22.4, 21.4, 1.35, '17131c', -1)
def godric(p):
    field(p, 'd8923a', '5a1414'); b = Bust(p, 'fair', w=4.8); b.back('8a3c1c', 10, 3.2, .8); b.robe('a5232c', GOLD_L, 11, 'high'); b.face('6a4a26', '6e2e14', 'stern', 1.2); b.beard('9a461f', 4, 1.08, 3, wave=.3); b.top('9a461f', 0, .3, .8); p.r(22.4, 17.5, 23.6, 33, 'dfe4ea'); p.l([(22.4, 21), (22.4, 33)], LINE, .25); p.r(20, 19.6, 26, 20.8, GOLD_L); p.l([(20, 20.9), (26, 20.9)], LINE, .25); p.r(22.4, 15.4, 23.6, 19.6, '7a2a26'); p.e(23, 14.6, 1.15, 1.15, LINE); p.e(23, 14.6, .85, .85, 'd8202c')
def helga(p):
    field(p, 'f0cc6a', '6a4410'); b = Bust(p, 'rosy', w=5, hh=5.4); b.robe('d9a52a', '3a2a1c', 11.4, 'round'); b.face('6a7a3a', '9a5a26', 'smile', .8, True); b.top('c8783a', 0, .34, .2); [([p.e(14 + k * (5.6 + .3 * (i % 2)), 14.6 + i * 1.75, 1.35, 1.2, LINE), p.e(14 + k * (5.6 + .3 * (i % 2)), 14.6 + i * 1.75, 1.08, .95, 'c8783a' if i < 6 else '7a2a26')]) for i in range(7) for k in (-1, 1)]
    shape(p, [(11.6, 27), (16.4, 27), (15.6, 30), (12.4, 30)], GOLD_L); p.r(13.6, 30, 14.4, 32, GOLD_L); p.a(11.4, 28.2, 1.2, 1.1, 90, 270, GOLD_L, .45); p.a(16.6, 28.2, 1.2, 1.1, -90, 90, GOLD_L, .45); p.e(14, 28.4, .5, .5, '3a2a1c')
def rowena(p):
    field(p, '6a90c8', '14224a'); b = Bust(p, 'pale', w=4.2, hh=5.8); b.back('2a1e1c', 16, 1.9); b.robe('2b4e96', 'c39561', 9.6, 'high'); b.face('4a6ab0', '2a1e1c', 'stern', .9); b.top('2f221e', 0, .3); p.l(curve([(9.7, 11.8), (14, 9.9), (18.3, 11.8)], 5), 'd8dfe8', .55); [p.p([(14 + k - .6, 10.6 + abs(k) * .16), (14 + k, 8.2 + abs(k) * .5), (14 + k + .6, 10.6 + abs(k) * .16)], 'eef2f8') for k in (-2.6, 0, 2.6)]; p.e(14, 10.7, .6, .8, '3a78e0'); p.l(curve([(3.6, 30), (4.4, 26), (6.4, 23.6), (5, 27), (6.6, 25.8), (5, 29)], 4), 'c39561', .4)
def salazar(p):
    field(p, '4a8a68', '0c2018'); b = Bust(p, 'grey', w=4.2, hh=6, old=True); b.robe('1f5a3c', 'd3dade', 10, 'high'); b.face('7a9a3a', 'c8ccd0', 'stern', 1.3); b.beard('c4c8cc', 13, .62, .5); p.a(14, 14.4, 4.6, 5.4, 200, 235, 'c4c8cc', 1.1); p.a(14, 14.4, 4.6, 5.4, 305, 340, 'c4c8cc', 1.1); s = curve([(22.8, 33), (24.8, 29.6), (21.2, 26.6), (24.4, 23.4), (21.8, 20.4), (23.2, 18)], 8); p.taper(s, 2, 1.7, LINE); p.taper(s, 1.5, 1.2, '7ad09a'); p.e(23.1, 17.6, 1.5, 1.15, LINE); p.e(23.1, 17.6, 1.2, .85, '7ad09a'); p.e(22.6, 17.4, .22, .3, 'd8202c')
def albus(p):
    field(p, '9a7ac8', '2a1a46'); [star(p, *q, 'ffe8b0') for q in ((5, 7, .8), (23.4, 8, .7), (23, 14, .5))]; b = Bust(p, 'fair', w=4.2, hh=6, old=True); b.back('dcdfe8', 14, 2, .4); b.robe('6a3a8a', 'd8b45a', 10); b.face('4a9ae0', 'eceef4', nose=1.5); b.beard('e6e8f0', 15, 1, 2.2, wave=.3); b.glasses(half=True); p.r(12.2, 27.2, 15.8, 28.1, 'b98b3e')
    shape(p, curve([(8.6, 12.4), (8.8, 8.2), (12, 5.2), (17, 5.4), (19.4, 8.4), (19.4, 12.4)], 5), '7a4a9e'); p.r(8.3, 10.8, 19.7, 12.7, GOLD_L); p.l([(8.3, 10.8), (19.7, 10.8), (19.7, 12.7), (8.3, 12.7), (8.3, 10.8)], LINE, .25); p.l(curve([(17, 5.6), (21, 6.8), (21.4, 10)], 4), GOLD_L, .4); p.e(21.4, 10.6, .7, 1, GOLD_L)
def flamel(p):
    field(p, 'e0a878', '4a1c1c'); b = Bust(p, 'pale', w=4, hh=5.8, old=True); b.back('f0eee8', 7, 1.7, .5); b.robe('6b4a3a', 'c9a24a', 9.6); b.face('8aa0b0', 'f4f2ec', 'smile', 1.1); b.top('f4f2ec', 0, .62); p.glow(14, 28.6, 7, 'ff5a3a', 170); shape(p, [(14, 25.6), (16.4, 27.4), (15.8, 30.8), (12.4, 31), (11.6, 27.8)], 'd8242c'); p.p([(14, 25.8), (12, 27.8), (13.8, 28.6)], 'ff9a80')
def circe(p):
    field(p, 'f0c890', '20506a'); b = Bust(p, 'tan', w=4.3); b.back('7a2f1c', 12, 3, 1.2, 6); b.robe('f2ead8', GOLD_L, 9.6, 'round'); b.face('3a6a4a', '5a2414', 'lips'); b.top('8a3820', .6, .3, .6); p.l(curve([(9.4, 11.6), (14, 10.6), (18.6, 11.6)], 5), GOLD_L, .6)
    for x, k in ((5.4, 1), (22.8, -1)): p.e(x, 29.6, 2.9, 2.3, LINE); p.e(x, 29.6, 2.6, 2, 'eaa09a'); p.e(x + k * 1.6, 29.8, 1.1, .9, 'd8807c'); p.e(x + k * 1.3, 29.8, .2, .3, LINE); p.e(x + k * 1.9, 29.8, .2, .3, LINE); p.e(x + k * .5, 28.8, .25, .25, LINE); p.p([(x - k * .9, 28.2), (x - k * .3, 26.6), (x + k * .4, 28)], 'd8807c')
def paracelsus(p):
    field(p, 'a8b070', '2a3018'); b = Bust(p, 'rosy', w=5, hh=5.4); b.back('5a4030', 6, 1.6); b.robe('4a4030', 'e8dcc0', 11, 'round'); b.face('4a3a2a', '4a3426', 'calm', 1.3, True); shape(p, curve([(6.6, 11.6), (6.4, 8), (10.6, 5.6), (18, 5.4), (22, 8.4), (20.6, 11.8), (14, 11)], 5), '8a2430'); p.l(curve([(8, 11.4), (14, 10.6), (20.4, 11.6)], 5), '5a141c', .9)
    shape(p, [(21.6, 21), (23.6, 21), (23.6, 24.4), (25.4, 28.6), (24.8, 30), (20.4, 30), (19.8, 28.6), (21.6, 24.4)], 'dbe8e4'); p.p([(21, 26.4), (24.2, 26.4), (25.1, 28.6), (24.6, 29.7), (20.6, 29.7), (20.1, 28.6)], '8ad04a'); [p.e(*q, .35, .35, 'd8f0a8') for q in ((22, 27.6), (23.4, 28.6), (22.6, 24.6))]
def cliodna(p):
    field(p, 'a8d8e0', '1c4a66'); [p.a(x, 29 + i * 1.4, 3, 1.2, 180, 360, 'd8f0f4', .4) for i in range(3) for x in (3 + i % 2 * 3, 9 + i % 2 * 3, 15 + i % 2 * 3, 21 + i % 2 * 3, 26)]; b = Bust(p, 'pale', w=4.2); b.back('e0913a', 15, 3, .7, 6); b.robe('3f8a9a', 'f2ead8', 9.4); b.face('3a90a0', 'a8602a', 'smile'); b.top('eba048', -.6, .3, .2); bird(p, 5.4, 9, 1, 'd84a3a'); bird(p, 23, 7.6, 1, '3a78c8', -1); bird(p, 22.6, 22.4, 1.1, 'e8c040', -1)
def agrippa(p):
    field(p, '9a9aa8', '1e1e2a'); b = Bust(p, 'fair', w=4.6); b.back('4a3424', 6, 1.4); b.robe('30303e', '8a6a4a', 11, 'high'); b.face('5a4a3a', '3a2a1c', 'stern', 1.2); b.beard('543a28', 5, .95, 3); shape(p, curve([(8, 11.8), (7.8, 8), (13, 6.6), (20, 7.4), (20.4, 11.8), (14, 11.2)], 5), '1e1a26')
    [(p.r(x, 2, x + .9, 32, LINE), p.r(x + .15, 2, x + .7, 32, '8a8a98')) for x in (4, 23.2)]; shape(p, [(9.4, 26.4), (14, 27.6), (18.6, 26.4), (18.6, 31.4), (14, 32.6), (9.4, 31.4)], '7a2a26'); p.l([(14, 27.6), (14, 32.4)], LINE, .3); p.r(12.6, 28.6, 15.4, 30.6, GOLD_L); p.e(14, 29.6, .5, .5, LINE)
def ptolemy(p):
    field(p, '7a8ad0', '1a1a40'); p.o(14, 14, 11, 11, 'c9a24a', .5); p.o(14, 14, 11, 4.2, 'c9a24a', .4); p.o(14, 14, 4.4, 11, 'c9a24a', .4); b = Bust(p, 'brown', w=4.5); b.robe('e6dcc4', '3a5aa0', 10, 'round'); b.face('3a2a1c', '2a1c14', 'calm', 1.2); b.beard('33241c', 4.4, 1, 3.4); b.top('33241c', 0, .34, .4); [p.e(x, 10.8 + abs(x - 14) * .16, .9, .9, '45322a') for x in (10, 12, 14, 16, 18)]; p.e(4.4, 9.4, 1.2, 1.2, 'f0c050'); p.e(24.2, 18.4, .9, .9, 'd87a4a'); p.e(21.6, 5.8, .8, .8, 'a8d0f0')
def hengist(p):
    field(p, 'c0c8a0', '2c3a24'); [(p.p([(x - 2.6, 24), (x, 20.4), (x + 2.6, 24)], '4a3426'), p.r(x - 2, 24, x + 2, 29, '6b4f36'), p.r(x - .6, 25, x + .5, 26.4, 'ffd070')) for x in (4.4, 23.8)]; b = Bust(p, 'fair', w=4.9); b.back('d0a050', 8, 1.8, .4); b.robe('6a5a3a', 'a08a60', 10.4, 'round'); b.face('4a7090', 'a87830', 'calm', 1.3); b.beard('d8aa58', 8, 1, 1.4); p.r(13, 27, 15, 27.9, '7a2a26')
    shape(p, curve([(9, 11.8), (9.2, 7.6), (14, 5), (18.8, 7.6), (19, 11.8)], 6), 'a8a8a4'); p.r(8.6, 10.4, 19.4, 12, 'b98b3e'); p.r(13.5, 5.2, 14.5, 12, 'b98b3e'); p.l([(8.6, 12), (19.4, 12)], LINE, .3)
def bowman(p):
    field(p, 'd0a060', '3a2414'); b = Bust(p, 'tan', w=4.7); b.robe('7a5230', '3a2a1c', 11, 'round'); b.face('4a3a26', '3a2a1c', 'calm', 1.3); b.top('4a3424', 0, .4); b.tache('4a3424', 1.15, .7); shape(p, curve([(9, 11), (9.4, 7.2), (14, 5.6), (18.6, 7.2), (19, 11)], 5), '5a3e28'); p.l([(8.8, 11.2), (19.2, 11.2)], '2c1c12', 1)
    for k in (-1, 1): shape(p, curve([(22 + k * .8, 22), (22 + k * 2.8, 18.6), (22 + k * 4.6, 18), (22 + k * 3.8, 20.6), (22 + k * 1, 22.8)], 4), 'f6f0e0', .22)
    p.e(22, 22.4, 1.9, 1.9, LINE); p.e(22, 22.4, 1.6, 1.6, 'f0c040'); p.e(21.5, 21.8, .5, .5, 'fff6d0'); p.a(22, 22.4, 1.1, 1.1, 20, 150, 'a87820', .3)
def newt(p):
    field(p, '9ac0b0', '1e3a3a'); b = Bust(p, 'fair', w=4.3, look=.8); b.robe('2f5a7a', '1f3a52', 10); b.face('4a8a6a', '8a4a24', 'smile'); b.top('b06a34', 1.4, .22, .9); [p.p(curve([(10 + i * 2, 10.4), (9.6 + i * 2.2, 8), (11.4 + i * 2.2, 6.4), (12 + i * 2, 9.6)], 4), 'b8723a' if i % 2 else 'a05e2c') for i in range(4)]; [p.e(14 + x, 16.6 + y, .2, .2, 'b06a48') for x, y in ((-2.4, 0), (-1.6, .5), (-2.9, .7), (2.4, 0), (1.7, .5), (2.9, .6))]
    [p.p([(9.4 + i * 1.5, 21.6 + abs(2.5 - i) * -.3), (11 + i * 1.5, 21.6 + abs(1.5 - i) * -.3), (11 + i * 1.5, 24.4), (9.4 + i * 1.5, 24.4)], 'e2b23c' if i % 2 else '3a3024') for i in range(6)]; p.r(15.4, 24, 17.8, 30, 'e2b23c'); [p.r(15.4, y, 17.8, y + 1, '3a3024') for y in (25.4, 27.6)]
    p.l([(21.6, 24.4), (22, 20)], '4a7a2a', .9); p.l([(22, 21), (23.8, 19)], '4a7a2a', .5); p.l([(21.9, 22), (20.2, 20.4)], '4a7a2a', .5); p.e(22.1, 19, .9, 1.1, '6aa03a'); p.e(21.8, 18.9, .22, .22, LINE); p.e(22.5, 18.9, .22, .22, LINE); p.p([(22, 18), (21, 16.2), (22.6, 17)], '8ac850'); p.p([(22.3, 18), (23.8, 16.4), (23, 17.8)], '8ac850')
def bertie(p):
    field(p, 'f0b8b0', '6a2036'); b = Bust(p, 'rosy', w=5.2, hh=5.2); b.robe('f4eee4', 'c83a48', 11.6, 'none'); [p.p([(4.4 + i * 3.2, 26.6 - (3 - abs(3 - i)) * .7), (5.9 + i * 3.2, 26.4 - (3 - abs(3 - i)) * .8), (5.6 + i * 3.3, 33.4), (4 + i * 3.3, 33.4)], 'c83a48') for i in range(7)]; b.face('4a3a2a', '6a4a2a', 'grin', 1, True); b.tache('7a5230', 1.05, .9); p.p([(14, 24.4), (11, 22.8), (11, 26)], '2b4e96'); p.p([(14, 24.4), (17, 22.8), (17, 26)], '2b4e96'); p.e(14, 24.4, .7, .8, '4a72c0')
    shape(p, curve([(9.4, 11), (9.4, 6.6), (14, 4.8), (18.6, 6.6), (18.6, 11)], 6), '3a3040'); p.r(9.2, 9, 18.8, 10.6, 'c83a48'); shape(p, curve([(6.8, 10.6), (14, 10.8), (21.2, 10.6), (19, 12), (14, 12.2), (9, 12), (6.8, 10.6)], 5), '453a4e'); [(p.e(x, y, 1.05, .78, LINE), p.e(x, y, .82, .56, c)) for x, y, c in ((4.4, 7, '6ac04a'), (23.6, 6, 'f0c040'), (24, 17, '4a8ae0'), (4, 18, 'e87a3a'), (4.4, 12.6, '9a5ac8'))]
def wendelin(p):
    field(p, 'ffb04a', '5a1408'); [flame(p, x, 34, s, 'd8401c', 'ff9a30', 'fff0a0') for x, s in ((4, 2.6), (24, 2.7), (8.6, 1.5), (20, 1.6))]; b = Bust(p, 'fair', w=4.5, old=True); b.back('9a8a90', 9, 2.8, 1.1, 6); b.robe('5a4a6a', 'b0a0c0', 9.4, 'round'); b.face('7a5a9a', '8a7a80', 'grin', 1.2, True); b.top('a89aa0', -1, .3, 1); b.cone('4a3a5c', 'd8401c', 8.6, -2.4, 7); [flame(p, x, 34, s, 'e85a20', 'ffb848', 'fff6c0') for x, s in ((6.4, 1.2), (12, 1), (17, 1.1), (22, 1.3))]
def uric(p):
    field(p, 'a8c8e8', '2a2a5a'); b = Bust(p, 'fair', w=4.5, look=-.8); b.robe('d87a3a', '4a9a8a', 10.4, 'none'); [p.e(6 + i * 3.2, 28 + (i % 2) * 2.4, .9, .9, '4a9a8a') for i in range(6)]; b.face('8a5a9a', 'b0703a', 'grin', 1.5, True); b.tache('c8803a', .8, .5)
    for i in range(7): x = 8 + i * 2; p.l(curve([(x, 9.6), (x + (-1) ** i * 1, 13), (x - (-1) ** i * .8, 16.6 if i in (0, 1, 5, 6) else 12.4), (x + (-1) ** i * .4, 21 if i in (0, 6) else 13.2)], 6), 'e8a0c8', .6)
    shape(p, curve([(6.6, 10), (6.8, 5.4), (14, 2.4), (21.2, 5.4), (21.4, 10), (19, 9.2), (16.6, 10.4), (14, 9.2), (11.4, 10.4), (9, 9.2), (6.6, 10)], 6), 'f0b8d8'); p.p(curve([(8.4, 7.6), (9.4, 5.2), (13, 3.8), (10.8, 6)], 4), 'fbe2f0'); [p.e(x, y, .8, .6, 'd880b4') for x, y in ((12.6, 6.8), (16, 6), (18.6, 7.8))]
def gunhilda(p):
    field(p, 'a8a890', '26261e'); p.e(20.6, 24, 6.4, 6.4, LINE); p.e(20.6, 24, 6.1, 6.1, '5a6a5a'); b = Bust(p, 'grey', x=12.6, y=16, w=4.5, old=True); b.robe('66786a', 'c8c0a8', 9.6, 'round'); b.face('5a6a3a', '8a8a88', 'smile', 1.6); b.top('b8b8b4', 0, .36, .3); p.e(12.6, 7.6, 2.8, 2.3, LINE); p.e(12.6, 7.6, 2.5, 2, 'b8b8b4'); p.a(12.6, 7.6, 1.5, 1.1, 0, 300, '80807c', .3); p.e(14.55, 15.85, 1.7, 1.5, LINE); p.l([(8.2, 12.6), (14.4, 15.8), (17.2, 15)], LINE, .45); p.l([(23.4, 20), (24, 33)], '5a3e26', 1); p.e(23.3, 19.4, 1.1, 1.1, '7a5636')
def bridget(p):
    field(p, 'd8b0d8', '3a2050'); [p.l([(x - .9, y - 1.3), (x + .9, y - 1.3), (x - .2, y + 1.5)], 'f4e0f4', .4) for x, y in ((4.8, 8), (23.4, 7), (24, 15), (4.4, 16), (4.6, 24), (23.6, 23))]; b = Bust(p, 'fair', w=4.4); b.back('5a3422', 7, 2, .3); b.robe('8a4a8a', 'e8d8ec', 9.8); b.face('6a4a2a', '4a2a1a', 'smile', .9); b.top('643c28', 0, .34); b.glasses('d8dfe8'); b.cone('6a2e74', 'e8c878', 9.4, .8); p.l([(12.9, 6), (15, 6), (13.6, 9)], 'fff3c8', .55)
def ignatia(p):
    field(p, '9af0a0', '0e3a26'); [flame(p, x, 34, s, '1f9a4a', '5ae07a', 'e0ffd0') for x, s in ((4.4, 3), (23.8, 3.1))]; b = Bust(p, 'fair', w=4.4); b.back('d86a28', 9, 1.8, .3); b.robe('2a5a40', 'e8c878', 9.6); b.face('3a8a4a', 'a04a1c', 'smile'); b.top('e07a30', 1, .32); b.cone('235038', 'e8c878', 9.6, 1.6, 7.4); [flame(p, x, 34, s, '2fb85a', '8af09a', 'f0ffe0') for x, s in ((8, 1), (20.4, 1.1))]
def glanmore(p):
    field(p, '8ab0c8', '10283c'); s = curve([(1, 27), (5, 20), (3.6, 12), (8, 5.4), (16, 4), (23, 7), (25.4, 13), (22.8, 17)], 9); p.taper(s, 1.6, 4.4, LINE); p.taper(s, 1.1, 3.8, '3f8a7a'); [p.p([(s[i][0], s[i][1] - 1.6), (s[i][0] + .9, s[i][1] - 3), (s[i][0] + 1.4, s[i][1] - 1.4)], 'c8e070') for i in range(14, len(s) - 14, 7)]; shape(p, curve([(24.8, 15), (21.8, 15.6), (19.8, 19), (20.8, 20.4), (23.6, 19.6), (25.6, 17)], 4), '3f8a7a'); p.e(22.8, 17, .5, .5, 'ffe060'); p.e(22.8, 17, .18, .4, LINE)
    b = Bust(p, 'tan', w=4.8, y=16); b.robe('24405a', GOLD_L, 11, 'high'); b.face('3a5a7a', '2a2420', 'grin', 1.3); b.beard('3a302a', 3, 1.02, 4, False); b.top('3a302a', -1.4, .3, .6); p.l([(16, 12.2), (17.4, 17.6)], 'f0c8a8', .45)
def mirabella(p):
    field(p, '7ae0d8', '0e3a5a'); [(p.o(x, y, r_, r_, 'd8fbff', .3), p.e(x - r_ * .3, y - r_ * .3, r_ * .25, r_ * .25, 'ffffff')) for x, y, r_ in ((5, 8, 1.2), (6.6, 4.8, .7), (23, 11, 1), (24.2, 6.4, 1.5), (4.4, 21, .8))]; b = Bust(p, 'pale', w=4.2); b.back('c85a78', 14, 3.6, 1.3, 6); b.robe('3aa0a0', 'f0d0e0', 9.2, 'round'); [p.a(8.6 + (i % 5) * 2.8 + (i // 5 % 2) * 1.4, 27.4 + i // 5 * 1.9, 1.4, 1.3, 0, 180, '1f6a74', .3) for i in range(15)]; b.face('2a90a0', '8a3a50', 'smile', .8, True); b.top('d86a88', .8, .3, .5); [p.p([(10.6 + math.cos(rad(a)) * 1.7, 10.6 + math.sin(rad(a)) * 1.7), (10.6 + math.cos(rad(a + 40)) * .7, 10.6 + math.sin(rad(a + 40)) * .7), (10.6, 10.6), (10.6 + math.cos(rad(a - 40)) * .7, 10.6 + math.sin(rad(a - 40)) * .7)], 'ffd070') for a in range(-90, 270, 72)]
    shape(p, curve([(20, 30), (22.6, 27.6), (25, 28.4), (26.4, 26.4), (26.2, 31.6), (24.8, 30.4), (22.4, 31.6), (20, 30)], 4), 'f0a040'); p.e(21.6, 29.6, .32, .32, LINE)

ALL = [merlin, morgan, godric, helga, rowena, salazar, albus, flamel, circe, paracelsus, cliodna, agrippa, ptolemy, hengist, bowman, newt, bertie, wendelin, uric, gunhilda, bridget, ignatia, glanmore, mirabella]
def cards():
    for i, f in enumerate(ALL, 1):
        p = Pad(28, 34, 6); f(p); frame(p); big = p.out(); art(f'bigcard_{i}', big, 72); art(f'card_{i}', big.resize((84, 102), Image.LANCZOS), 72)
if __name__ == '__main__': cards(); print(len(ALL), 'cards')
