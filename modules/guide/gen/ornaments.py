#!/usr/bin/env python3
"""Draws the frame of every screen: album pictures, house crests, menu icons, portrait ovals, title logo, tree background and the finer panels.
Run: python modules/guide/gen/ornaments.py [part ...]"""
import json, random, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from plates import DEEP, FADED, GOLD, GOLD_L, INK, K, MOD, PARCH, Pad, SHADE, SILVER, SILVER_D, SILVER_L, WAX, art, castle, cos, curve, h, mix, rad, script, sin, star, tau, tower
from portraits import Bust, bird, flame
from sprites import CRACKS, OUT

FONT = MOD / 'assets/hogwarts_saga/font/im_fell_english.ttf'
HOUSES = {'gryffindor': ('a5232c', 'e8b84a'), 'hufflepuff': ('e2b23c', '2a221c'), 'ravenclaw': ('2b4e96', 'c39561'), 'slytherin': ('1f6a44', 'd3dade')}
def nine(name, p, border, tile=True):
    """A nine-slice sprite with two file pixels per GUI pixel; the .mcmeta counts GUI pixels."""
    im = p.out(); im.save(OUT / f'{name}.png', optimize=True)
    (OUT / f'{name}.png.mcmeta').write_text(json.dumps({'gui': {'scaling': {'type': 'nine_slice', 'width': round(p.w), 'height': round(p.h), 'border': border, **({} if tile else {'stretch_inner': True})}}}) + '\n')

# ---- album, 128 x 80. Two real faces and their scarves are drawn on top in the game, at the places listed in JournalPage

def person(p, x, chin, robe='22202a', s=1.0, arm=0, base=79):
    """A pupil without a head: robe with folds, sleeves, a hand. arm: -1 or 1 raises one."""
    y = chin + 3 * s; b = curve([(x - 11 * s, base), (x - 9.4 * s, y + 14 * s), (x - 8.4 * s, y + 4 * s), (x - 3 * s, y)], 5) + curve([(x + 3 * s, y), (x + 8.4 * s, y + 4 * s), (x + 9.4 * s, y + 14 * s), (x + 11 * s, base)], 5)
    p.p(b, '0c0a10'); q = [(x + (a - x) * .94, y + (c - y) * .985 + .5) for a, c in b]; p.p(q, robe); p.p([(x, y + 1), (x + 3 * s, y + .8), *[(x + (a - x) * .92, c) for a, c in b[len(b) // 2 + 1:]], (x + 4 * s, base)], mix(h(robe), h('0a0a12'), .35))
    p.p([(x - 2.4 * s, y), (x + 2.4 * s, y), (x, y + 7 * s)], 'e8e4dc'); p.l([(x, y + 6 * s), (x, base)], mix(h(robe), h('ffffff'), .16), .5)
    for k in (-1, 1):
        if arm == k: e = [(x + k * 7 * s, y + 4 * s), (x + k * 13 * s, y + 7 * s), (x + k * 14 * s, y - 1 * s)]; p.taper(e, 5.4 * s, 4.4 * s, '0c0a10'); p.taper(e, 4.6 * s, 3.6 * s, robe); p.e(x + k * 14 * s, y - 2.6 * s, 1.7 * s, 1.7 * s, 'e8c2a0')
        else: p.l(curve([(x + k * 6.6 * s, y + 6 * s), (x + k * 7 * s, y + 14 * s), (x + k * 6.4 * s, y + 22 * s)], 5), mix(h(robe), h('0a0a12'), .5), .6)
def plate(p, name):
    for m, c, w in ((.6, '120f18', 1.2), (1.6, SILVER_L, .9), (2.5, SILVER_D, .9), (3.1, '120f18', .4)): p.l([(m, m), (128 - m, m), (128 - m, 80 - m), (m, 80 - m), (m, m)], c, w)
    for x in (2, 126):
        for y in (2, 78): p.e(x, y, 2.2, 2.2, '120f18'); p.e(x, y, 1.7, 1.7, SILVER_L); p.e(x - .3, y - .3, .6, .6, 'ffffff')
    art(name, p.out(), 160)
def night_window(p, x, y, w, hh):
    a = [(x - w, y + hh), (x - w, y + w), (x - w * .7, y + w * .35), (x, y), (x + w * .7, y + w * .35), (x + w, y + w), (x + w, y + hh)]; p.p([(x + (q - x) * 1.18, r_ + (-1.4 if r_ < y + hh else 1.4)) for q, r_ in a], '2a1c18'); p.p(a, '28386e'); [p.e(x + u * w, y + v * hh, .45, .45, 'fff3c8') for u, v in ((-.5, .4), (.3, .3), (.6, .7), (-.2, .75))]; p.l([(x, y), (x, y + hh)], '2a1c18', .8); [p.l([(x - w, y + hh * t), (x + w, y + hh * t)], '2a1c18', .7) for t in (.45, .72)]

def fireside():
    p = Pad(128, 80, 4); p.grad((0, '2a1418'), (.6, '5a2620'), (1, '3a1a16')); [p.r(x, 0, x + .8, 80, '3a1a1a') for x in range(4, 128, 8)]; r = random.Random(3)
    night_window(p, 17, 9, 7, 24); night_window(p, 111, 9, 7, 24); p.r(43, 14, 85, 80, '6a5a52')
    for y in range(9): [p.r(43.4 + x * 7 + (y % 2) * 3.5 - 3, 14.4 + y * 7.4, 49.6 + x * 7 + (y % 2) * 3.5 - 3, 21 + y * 7.4, r.choice(('7a6a60', '6e5e56', '85746a'))) for x in range(1, 6)]
    p.r(39, 26, 89, 30, '4a2c1e'); p.r(39, 26, 89, 27, '7a4c30'); a = [(50, 80), (50, 44), (54, 38), (64, 35), (74, 38), (78, 44), (78, 80)]; p.p([(64 + (x - 64) * 1.16, y - 2) for x, y in a], '4a3e3a'); p.p(a, '140808')
    p.p([(53, 20), (75, 20), (75, 24), (53, 24)], 0) if False else None; p.r(56, 15.6, 72, 25.4, 'a5232c'); p.l([(56, 15.6), (72, 15.6), (72, 25.4), (56, 25.4), (56, 15.6)], GOLD_L, .7); script(p, 'G', 64, 20.4, 10, GOLD_L)
    for x in (56, 64, 72): p.l([(x - 5, 77), (x + 5, 74)], '4a2c1a', 3)
    for x, s in ((57, 2.6), (71, 2.7), (64, 4.2)): flame(p, x, 77, s, 'd8481c', 'ff9c34', 'fff0a8')
    p.glow(64, 66, 58, 'ff7a28', 120, 46)
    for x in (44, 84): p.r(x - 1, 20, x + 1, 26, 'f4ecd8'); flame(p, x, 20.4, .5, 'ff9c34', 'ffe08a', 'ffffff')
    person(p, 34, 41, '2a2230'); person(p, 94, 41, '2a2230'); p.glow(50, 60, 20, 'ff7a28', 60); p.glow(78, 60, 20, 'ff7a28', 60); plate(p, 'pic_1')
def flight():
    p = Pad(128, 80, 4); p.grad((0, '3a4a94'), (.45, '9a7ab0'), (.72, 'f0a468'), (1, 'f8cc88')); p.glow(103, 50, 34, 'ffd890', 200); p.e(103, 50, 8, 8, 'fff0c4'); r = random.Random(2)
    for y, c in ((13, 'b89ac0'), (22, 'd8a8b0'), (31, 'f0b898')):
        for i in range(3): x = r.uniform(44, 118); [p.e(x + j * 4 - 8, y + r.uniform(-1, 1), 5.4, 1.5, c) for j in range(5)]
    castle(p, 24, 80, .42, '2c2448', True); [p.e(24 + x, y, .5, .7, 'ffd070') for x, y in ((-28, 60), (-28, 66), (0, 48), (0, 56), (29, 58), (12, 72), (18, 72), (-10, 74), (30, 66))]
    p.p(curve([(0, 74), (20, 71), (48, 75), (80, 72), (128, 76)], 5) + [(128, 80), (0, 80)], '3a2c50')
    for x, y in ((61, 34), (97, 46)):
        p.taper(curve([(x - 16, y + 17), (x, y + 14.6), (x + 17, y + 12)], 5), 1.8, 1.3, '5a3418'); p.p(curve([(x - 14, y + 15), (x - 20, y + 13), (x - 29, y + 15.4), (x - 30, y + 22), (x - 21, y + 21.6), (x - 14, y + 18.6)], 5), 'b07c34'); [p.l([(x - 15, y + 17), (x - 29, y + 16 + i * 1.6)], '7a5220', .4) for i in range(4)]; p.r(x - 16, y + 14.6, x - 14, y + 19, '6a2a24')
        p.p(curve([(x - 3, y + 4), (x - 10, y + 7), (x - 18, y + 4), (x - 15, y + 10), (x - 8, y + 15)], 5), '1c1a26'); p.p(curve([(x - 4, y + 3.4), (x + 3.4, y + 3.4), (x + 5, y + 9), (x + 5, y + 14), (x - 7, y + 16), (x - 6, y + 8)], 5), '2a2838'); p.taper([(x + 1, y + 6), (x + 6, y + 9), (x + 10, y + 12.4)], 3, 2.2, '2a2838'); p.e(x + 10.6, y + 12.6, 1.3, 1.3, 'e8c2a0'); p.taper([(x - 2, y + 14), (x + 4, y + 18), (x - 4, y + 22)], 3.2, 2.4, '14121c')
    plate(p, 'pic_2')
def snow():
    p = Pad(128, 80, 4); p.grad((0, '18244a'), (.55, '48618e'), (1, '8aa4c4')); r = random.Random(7); p.p(curve([(0, 44), (24, 36), (50, 42), (84, 34), (128, 42)], 5) + [(128, 80), (0, 80)], '38507a')
    def house(x, w, t, c, lean=0):
        p.r(x, t, x + w, 66, c); p.p([(x - 3, t + 1), (x + w * .5 + lean, t - w * .75), (x + w + 3, t + 1)], '3a2a30'); p.p(curve([(x - 3.6, t + 1), (x + w * .5 + lean, t - w * .75 - 2.6), (x + w + 3.6, t + 1), (x + w * .5 + lean, t - w * .6)], 3), 'eaf2fa'); [p.l([(x + w * u, t), (x + w * u, 66)], '2c1c18', .8) for u in (0, .5, 1)]; p.l([(x, t + 12), (x + w, t + 12)], '2c1c18', .8)
        for u in (.25, .75):
            for v in (4, 16): p.r(x + w * u - 2.2, t + v, x + w * u + 2.2, t + v + 5.4, 'ffc860'); p.l([(x + w * u, t + v), (x + w * u, t + v + 5.4)], '5a3a20', .4); p.l([(x + w * u - 2.2, t + v + 2.7), (x + w * u + 2.2, t + v + 2.7)], '5a3a20', .4); p.glow(x + w * u, t + v + 3, 7, 'ffb040', 60)
    house(4, 24, 36, '8a6a54', 2); house(30, 16, 42, '7a5c50', -1); house(84, 16, 40, '86684e', 1); house(102, 23, 34, '7c5a4a', -2)
    p.p(curve([(0, 64), (30, 61), (64, 64), (100, 61), (128, 64)], 6) + [(128, 80), (0, 80)], 'e4edf7'); p.p([(56, 64), (72, 64), (92, 80), (36, 80)], 'cad8e8'); p.l([(64, 24), (64, 62)], '20181c', 1); p.p([(61.4, 24), (66.6, 24), (65.6, 18), (62.4, 18)], 'ffd070'); p.l([(61, 24.2), (67, 24.2)], '20181c', .8); p.p([(61.6, 18), (64, 15), (66.4, 18)], '20181c'); p.glow(64, 21, 20, 'ffb040', 130)
    person(p, 48, 41, '2a2838', arm=1); person(p, 80, 41, '2a2838', arm=-1)
    for x in (61.6, 66.4): p.r(x - 2.3, 40.6, x + 2.3, 46.6, 'c8862c'); p.r(x - 2.3, 40.6, x - 1.2, 46.6, 'e8a848'); [p.e(x + d, 40.4, 1.2, 1, 'fff8e8') for d in (-1.6, 0, 1.6)]
    [p.e(r.uniform(4, 124), r.uniform(4, 76), *(2 * [r.choice((.35, .5, .8))]), 'ffffff') for _ in range(120)]; plate(p, 'pic_3')
def shore():
    p = Pad(128, 80, 4); p.grad((0, '050a18'), (.55, '16294a'), (.56, '0c1c34'), (1, '060e1c')); r = random.Random(5); [p.e(r.uniform(4, 124), r.uniform(4, 30), .3, .3, 'dce8ff') for _ in range(60)]
    for i in range(26): x = i * 5.2; t = 44 - r.uniform(8, 18); p.p([(x - 3.4, 45), (x, t), (x + 3.4, 45)], '08111f')
    p.glow(92, 34, 44, '9ac4ff', 190); p.glow(92, 34, 16, 'e8f4ff', 150); s = 'f4faff'
    body = curve([(80, 34), (84, 31.4), (92, 31.6), (99, 30.6), (102.6, 25), (105, 20.4), (109.4, 19.6), (112.6, 22.6), (110, 24.6), (107, 25.4), (105.6, 31), (102, 37.4), (93, 38), (84, 38.4), (80, 34)], 6); p.p(body, s)
    for pts in ([(82, 36), (79.4, 42), (81.4, 48)], [(85, 37), (85.4, 43), (83.6, 49)], [(98, 37), (100, 43), (98, 49)], [(101.6, 36), (106, 40), (104.4, 46)]): p.taper(pts, 2.4, .9, s)
    for k in (-1, 1): m = curve([(106.6, 20), (106.6 + k * 4, 15.6), (106.6 + k * 6.4, 9), (106.6 + k * 5.4, 5)], 5); p.taper(m, 1.1, .6, s); [p.l([(106.6 + k * a, b), (106.6 + k * c, d)], s, .7) for a, b, c, d in ((4, 15.4, 7.6, 13.6), (5.6, 11.6, 9.4, 9), (4.8, 13.4, 2.6, 9.4))]
    p.p([(104.6, 21), (101.6, 18.6), (105.4, 19.4)], s); p.taper([(80.4, 33), (78.6, 35.6)], 1.4, .6, s); p.e(109, 21.5, .4, .4, '6a9ad8')
    for y, w in ((50, 26), (54, 30), (58, 22), (63, 17), (69, 12), (74, 7)): p.l([(92 - w + r.uniform(-3, 3), y), (92 + w + r.uniform(-3, 3), y)], '7fa8d8', .7); p.l([(92 - w * .4, y + 1.4), (92 + w * .5, y + 1.4)], 'c8e0ff', .5)
    p.p(curve([(0, 66), (24, 63), (56, 68), (76, 76), (84, 80)], 5) + [(0, 80)], '05080f'); person(p, 26, 41, '141826', .9, arm=1); person(p, 50, 45, '141826', .86); p.l([(38.6, 40), (43, 34)], '7a5230', .8); p.glow(43, 34, 7, 'cfe6ff', 230); plate(p, 'pic_4')
def ball():
    p = Pad(128, 80, 4); p.grad((0, '14204a'), (.5, '3a5a94'), (.8, '86a8d4'), (1, 'c4d8ee')); r = random.Random(8)
    for x in (30, 64, 98): night_window(p, x, 14, 8, 40)
    for i, x in enumerate((10, 118)):
        for j in range(5): t = 60 - j * 11; w = 15 - j * 2.4; p.p([(x - w, t + 6), (x, t - 9), (x + w, t + 6)], '234e48' if j % 2 else '2c5c52'); p.l([(x - w, t + 6), (x, t - 9)], 'dcebf6', .8); [p.e(x + u * w, t + 4, .8, .8, ('ffd070', 'e8f0f8', 'd84a50')[(j + int(u * 3)) % 3]) for u in (-.6, 0, .5)]
        star(p, x, 5.6, 3, 'fff0b0'); p.glow(x, 6, 10, 'ffe08a', 130)
    for i in range(13): x = 22 + i * 7; y = 8 + (i * 5 % 9); p.r(x - .7, y, x + .7, y + 5, 'f8f0dc'); flame(p, x, y + .3, .42, 'ff9c34', 'ffe08a', 'ffffff'); p.glow(x, y - 1, 5, 'ffc860', 90)
    p.p([(0, 66), (128, 66), (128, 80), (0, 80)], '9ab8d8'); [p.l([(64 + (x - 64) * .5, 66), (64 + (x - 64) * 1.5, 80)], 'c4d8ec', .5) for x in range(-20, 150, 12)]; p.l([(0, 66), (128, 66)], 'f0f6fc', .7)
    person(p, 52, 41, '7a2444', arm=1); person(p, 76, 41, '26486e', arm=-1); p.e(64.4, 41.6, 2.4, 1.8, 'e8c2a0'); [p.e(r.uniform(4, 124), r.uniform(4, 64), *(2 * [r.choice((.35, .5, .7))]), 'ffffff') for _ in range(70)]; plate(p, 'pic_5')
def club():
    p = Pad(128, 80, 4); p.grad((0, '2c2234'), (.7, '5a4438'), (1, '3c2a22')); [p.p([(x - 5, 70), (x - 5, 18), (x, 8), (x + 5, 18), (x + 5, 70)], '3a2c38') for x in range(8, 128, 16)]; p.glow(64, 30, 60, 'ffb868', 90)
    for x in (12, 116): [p.r(x - 9, 24 + i * 9, x + 9, 25 + i * 9, '7a5434') for i in range(5)]; [p.r(x - 8.4 + j * 2.1, 26 + i * 9 + (i * j) % 3, x - 6.8 + j * 2.1, 33 + i * 9, ('8e2f2a', '3c5a78', '4e6b3a', 'b98b3e', '5a3a66')[(i * 3 + j) % 5]) for i in range(4) for j in range(8)]
    p.p([(0, 66), (128, 66), (128, 80), (0, 80)], '4a3424'); [p.l([(64 + (x - 64) * .6, 66), (64 + (x - 64) * 1.4, 80)], '3a281c', .5) for x in range(-20, 150, 9)]
    for x, hh, c in ((26, 52, 'c86a30'), (36, 55, '3a2a20'), (92, 55, 'e0c070'), (102, 52, '5a3a24')): p.p(curve([(x - 6, 78), (x - 5, hh + 8), (x, hh + 4), (x + 5, hh + 8), (x + 6, 78)], 4), '1c1a24'); p.e(x, hh, 4, 4.6, 'd8b090'); p.p(curve([(x - 4.4, hh), (x - 3.6, hh - 4.6), (x + 3.6, hh - 4.6), (x + 4.4, hh), (x, hh - 2.4)], 4), c); k = 1 if x < 64 else -1; p.l([(x + k * 4, hh + 9), (x + k * 9, hh + 1)], '6a4a2c', .8); star(p, x + k * 9.6, hh, 1.8, 'fff0b8')
    person(p, 50, 41, '2a2838', arm=1); person(p, 78, 41, '2a2838', arm=-1); p.l([(64, 40), (63, 26)], '7a5230', .9); p.l([(64.4, 40), (66, 26)], '5a3a20', .9); p.glow(64.4, 23, 22, 'ffe8a8', 230); star(p, 64.4, 23, 7, 'fffbe8'); plate(p, 'pic_6')
def empty():
    p = Pad(128, 80, 4); p.grad((0, '2c2738'), (1, '14111b')); [p.wash([(x, 80), (x + 26, 0), (x + 26 + w, 0), (x + w, 80)], 'a8a4c0', a, .6) for x, w, a in ((14, 12, 26), (32, 5, 20), (76, 18, 16))]; plate(p, 'pic_0')
def pictures(): [f() for f in (fireside, flight, snow, shore, ball, club, empty)]

# ---- crests, 24 x 28

def crest(house, p, x=12, y=14, s=1.0):
    a, b = HOUSES[house]; P = lambda pts: [(x + u * s, y + v * s) for u, v in pts]; sh = lambda k: P(curve([(-10.4 * k, -11.6 * k), (0, -10.6 * k), (10.4 * k, -11.6 * k), (10 * k, 1 * k), (6.4 * k, 8 * k), (0, 12.8 * k), (-6.4 * k, 8 * k), (-10 * k, 1 * k), (-10.4 * k, -11.6 * k)], 5))
    p.p(sh(1.1), '1c1418'); p.p(sh(1.02), b if house != 'hufflepuff' else 'f0d078'); p.p(sh(.9), a); half = [q for q in sh(.9) if q[0] >= x]; p.p([(x, y - 9.6 * s), *half, (x, y + 11.5 * s)], mix(h(a), h('140c14'), .25))
    if house == 'gryffindor':                             # lion, head on
        p.p(P([(cos(i * tau / 26) * (7.9 if i % 2 else 6.5), -.6 + sin(i * tau / 26) * (8.6 if i % 2 else 7)) for i in range(26)]), b); p.p(P(curve([(-3.9, -3.6), (0, -4.8), (3.9, -3.6), (3.4, 1), (2, 4.4), (0, 5.4), (-2, 4.4), (-3.4, 1), (-3.9, -3.6)], 5)), 'f8dc90'); [p.e(x + k * 3.6 * s, y - 4.8 * s, 1.5 * s, 1.5 * s, 'f8dc90') for k in (-1, 1)]
        [p.p(P([(k * .9, -1.4), (k * 2.9, -2.3), (k * 2.5, -.6)]), '3a1414') for k in (-1, 1)]; p.p(P([(-1.4, 1.5), (1.4, 1.5), (0, 3)]), '3a1414'); p.l(P([(0, 3), (0, 3.8), (-1.4, 4.4)]), '3a1414', .5 * s); p.l(P([(0, 3.8), (1.4, 4.4)]), '3a1414', .5 * s)
    elif house == 'hufflepuff':                           # badger, head on
        [p.e(x + k * 4.6 * s, y - 5.2 * s, 1.9 * s, 1.9 * s, b) for k in (-1, 1)]; p.p(P(curve([(0, -7.4), (5.4, -4.6), (5.6, 0), (2.6, 5.6), (0, 7.4), (-2.6, 5.6), (-5.6, 0), (-5.4, -4.6), (0, -7.4)], 5)), 'f8f0dc'); [p.p(P(curve([(k * 1.3, -7), (k * 4.2, -5.6), (k * 4.4, -.6), (k * 1.7, 5), (k * 1.1, 1), (k * 1.3, -7)], 5)), b) for k in (-1, 1)]; [p.e(x + k * 2.7 * s, y - 1.6 * s, .75 * s, .75 * s, 'f8f0dc') for k in (-1, 1)]; p.e(x, y + 6 * s, 1.5 * s, 1.1 * s, b)
    elif house == 'ravenclaw':                            # eagle, wings up
        for k in (-1, 1): [p.p(P([(k * 1.2, -2 + i * 1.5), (k * (8.6 - i * .7), -8 + i * 2.7), (k * (7.9 - i * .5), -5.4 + i * 2.6), (k * 1.6, 1 + i * 1.3)]), b if i % 2 else 'e0b888') for i in range(5)]
        p.p(P(curve([(0, -5), (2.2, -1), (1.8, 4), (0, 6), (-1.8, 4), (-2.2, -1), (0, -5)], 5)), b); p.p(P([(-2, 5), (2, 5), (3.2, 9.4), (0, 8.4), (-3.2, 9.4)]), b); p.e(x + .3 * s, y - 5.6 * s, 2 * s, 1.9 * s, 'f4ead8'); p.p(P([(1.8, -6.4), (4.4, -5.2), (2, -4.6)]), 'e8c050'); p.e(x + .9 * s, y - 6 * s, .4 * s, .4 * s, '1c1418')
    else:                                                 # serpent
        c = P(curve([(-5.4, 7), (-1, 8.6), (4.4, 6.4), (3.4, 2.4), (-2.6, .6), (-4.6, -2.8), (-1.4, -6), (3, -6)], 8)); p.taper(c, 1.3 * s, 3.4 * s, '10241a'); p.taper(c, .8 * s, 2.7 * s, b); p.p(P(curve([(2, -8), (6.4, -6.6), (7.4, -5.2), (5.6, -4), (2, -4), (1, -6), (2, -8)], 4)), b); p.e(x + 4.4 * s, y - 6.2 * s, .5 * s, .5 * s, 'c03038'); p.l(P([(7.2, -5.2), (9, -4.6), (9.8, -5.4)]), 'c03038', .45 * s)
def crests():
    for q in HOUSES: p = Pad(24, 28, 4); crest(q, p); art(f'crest_{q}', p.out(), 64)

# ---- menu icons, 16 x 16, engraved gold and silver

def ico(name, f): p = Pad(16, 16, 4); f(p); im = p.out(); sh = Image.new('RGBA', im.size, (8, 6, 12, 0)); a = im.getchannel('A'); sh.putalpha(ImageChops.offset(a, 2, 2).point(lambda v: v * 3 // 4)); sh.alpha_composite(im); art(f'icon_{name}', sh, 64)
def icons():
    G, D, S, W, O = 'e8c878', 'a87c34', 'c8c6d4', 'fbf0d0', '241c1c'
    ico('travel', lambda p: (p.p([(1.5, 4), (5.6, 2.4), (10.2, 4), (14.5, 2.4), (14.5, 12.2), (10.2, 13.8), (5.6, 12.2), (1.5, 13.8)], 'ead9ac'), p.p([(5.6, 2.4), (10.2, 4), (10.2, 13.8), (5.6, 12.2)], 'cdb67e'), p.l(curve([(3, 11.4), (5, 8.6), (8, 9.6), (10.6, 6.6)], 5), 'a5232c', .7), p.l([(10.6, 4.6), (13, 7)], 'a5232c', .9), p.l([(13, 4.6), (10.6, 7)], 'a5232c', .9)))
    ico('skills', lambda p: (p.o(8, 8, 6.4, 6.4, G, .9), p.o(8, 8, 4.2, 4.2, D, .5), [p.l([(8, 8), (8 + cos(rad(a)) * 6.2, 8 + sin(rad(a)) * 6.2)], D, .5) for a in range(-90, 270, 40)], [p.e(8 + cos(rad(a)) * 6.2, 8 + sin(rad(a)) * 6.2, 1.1, 1.1, S if a > 60 else W) for a in range(-90, 270, 40)], star(p, 8, 8, 3.8, W)))
    ico('journal', lambda p: (p.p([(2, 3.4), (8, 4.8), (14, 3.4), (14, 12.6), (8, 14), (2, 12.6)], '7a2a26'), p.p(curve([(2.8, 2.6), (5.6, 2.4), (8, 4)], 4) + [(8, 13), (5.6, 11.6), (2.8, 11.8)], 'f4e8c4'), p.p(curve([(13.2, 2.6), (10.4, 2.4), (8, 4)], 4) + [(8, 13), (10.4, 11.6), (13.2, 11.8)], 'dcc894'), [p.l([(3.8, 4.8 + i * 1.7), (6.8, 5.4 + i * 1.7)], '7a6448', .45) for i in range(4)], [p.l([(9.2, 5.4 + i * 1.7), (12.2, 4.8 + i * 1.7)], '7a6448', .45) for i in range(3)]))
    ico('album', lambda p: (p.r(1.4, 2.6, 14.6, 13.4, D), p.r(2, 3.2, 14, 12.8, G), p.r(3, 4.2, 13, 11.8, '34508a'), p.p([(3, 11.8), (6, 7.4), (8.4, 10), (10.4, 8), (13, 11.8)], '1e2c4e'), p.e(10.6, 6.2, 1.2, 1.2, W)))
    ico('spellbook', lambda p: (p.taper([(2.4, 13.8), (10.4, 5.8)], 1.9, 1, O), p.taper([(2.4, 13.8), (10.4, 5.8)], 1.4, .7, 'b07a40'), p.taper([(2.4, 13.8), (4.4, 11.8)], 2, 1.8, G), star(p, 11.6, 4.4, 4, W), star(p, 4.6, 4.4, 1.7, G), star(p, 13.4, 10.8, 1.5, G)))
    ico('tree', lambda p: (p.p(curve([(3.4, 2.4), (12, 2.4), (13.6, 3.6), (12.2, 5), (12.2, 11.6), (13, 13.4), (4.4, 13.6), (3, 12.2), (4.4, 11), (4.4, 4.4), (3.4, 2.4)], 4), 'ead9ac'), p.p([(3.2, 11.4), (11.4, 11.4), (12.6, 13.5), (4.4, 13.6)], 'c4ac74'), p.l([(8.2, 5), (8.2, 7), (6.4, 7), (6.4, 9)], '7a6448', .55), p.l([(8.2, 7), (10.2, 7), (10.2, 9)], '7a6448', .55), p.e(8.2, 4.8, 1, 1, 'a5232c'), p.e(6.4, 9.2, 1, 1, '3c5a78'), p.e(10.2, 9.2, 1, 1, '4e6b3a')))
    ico('settings', lambda p: (p.p([(8 + cos(rad(i * 360 / 32)) * (6.6 if i // 2 % 2 == 0 else 5), 8 + sin(rad(i * 360 / 32)) * (6.6 if i // 2 % 2 == 0 else 5)) for i in range(32)], S), p.e(8, 8, 3.8, 3.8, '8c8a9a'), p.e(8, 8, 2.1, 2.1, '1d1a24')))
    ico('home', lambda p: (p.p([(3, 14), (3, 6.6), (5, 3.4), (8, 2), (11, 3.4), (13, 6.6), (13, 14)], '8a8696'), p.p([(4.6, 14), (4.6, 7), (6, 4.8), (8, 3.8), (10, 4.8), (11.4, 7), (11.4, 14)], 'fbe0a0'), p.p([(8.4, 14), (8.4, 4.4), (11.4, 6.4), (11.4, 14)], '7a4c28'), p.e(9.3, 9.6, .5, .5, G)))
    ico('hogwarts', lambda p: ([(p.r(x - w, t, x + w, 13, G), p.r(x, t, x + w, 13, 'c89c4c'), p.p([(x - w - .7, t), (x, t - c), (x + w + .7, t)], '4c5a78'), p.p([(x, t), (x, t - c), (x + w + .7, t)], '36425e')) for x, w, t, c in ((3, 1.3, 7.4, 3.6), (13, 1.3, 6.8, 3.8), (8, 1.9, 5.6, 4.6))], p.r(1.2, 10, 14.8, 14.2, G), p.r(8, 10, 14.8, 14.2, 'c89c4c'), p.p([(6.4, 14.2), (6.4, 12), (8, 10.4), (9.6, 12), (9.6, 14.2)], O), [p.r(x - .4, y, x + .4, y + 1.3, O) for x, y in ((3, 11.4), (13, 11.4), (8, 7), (3, 8.4), (13, 8))]))
    ico('explore', lambda p: (p.o(8, 8, 6.4, 6.4, G, 1), p.e(8, 8, 5.4, 5.4, '26334e'), p.p([(11.6, 4.4), (9.2, 9.2), (6.8, 6.8)], 'd84040'), p.p([(4.4, 11.6), (9.2, 9.2), (6.8, 6.8)], 'eef0f6'), p.e(8, 8, .7, .7, O)))
    ico('follow', lambda p: (p.p(curve([(13.8, 1.8), (8, 3.6), (4.6, 8.4), (4, 12), (8.4, 10.6), (12, 7), (13.8, 1.8)], 5), W), p.l(curve([(12.6, 3), (7.6, 7.6), (2.4, 14.4)], 5), D, .7), [p.l([(6 + i * 1.7, 9 - i * 1.7), (8.6 + i * 1.5, 9.2 - i * 1.9)], 'c0b080', .4) for i in range(4)]))
    ico('company', lambda p: [(p.p(curve([(x - 3.4 * s, 14), (x - 3 * s, y + 4 * s), (x, y + 2.4 * s), (x + 3 * s, y + 4 * s), (x + 3.4 * s, 14)], 4), O), p.p(curve([(x - 3 * s, 14), (x - 2.6 * s, y + 4.3 * s), (x, y + 2.8 * s), (x + 2.6 * s, y + 4.3 * s), (x + 3 * s, 14)], 4), c), p.e(x, y, 2.4 * s, 2.6 * s, O), p.e(x, y, 2 * s, 2.2 * s, 'f0d0a8')) for x, y, s, c in ((4, 6.2, .9, '2b4e96'), (12, 6.2, .9, '1f6a44'), (8, 6.4, 1.1, 'a5232c'))])
    ico('after', lambda p: (p.p([(4.4, 2), (11.6, 2), (11, 7), (9, 9), (7, 9), (5, 7)], G), p.a(4.4, 4.6, 2.2, 2.2, 90, 270, G, .8), p.a(11.6, 4.6, 2.2, 2.2, -90, 90, G, .8), p.r(7.3, 9, 8.7, 11.6, G), p.r(5, 11.6, 11, 13.8, D), star(p, 8, 5, 2.2, W)))
    ico('pin', lambda p: (p.p([(8, 1.6), (13, 8), (8, 14.4), (3, 8)], O), p.p([(8, 2.8), (12, 8), (8, 13.2), (4, 8)], G), p.p([(8, 2.8), (12, 8), (8, 8)], W)))
    ico('quill', lambda p: (p.p(curve([(13.8, 1.8), (8, 3.6), (4.6, 8.4), (4, 12), (8.4, 10.6), (12, 7), (13.8, 1.8)], 5), W), p.l(curve([(12.6, 3), (7.6, 7.6), (2.4, 14.4)], 5), D, .7)))

# ---- portrait oval, 56 x 68: paper round the hole, so that the living face behind looks framed

def ovals():
    for name, paper, a, b, c in (('oval', PARCH, '6a4614', GOLD, 'f4dc98'), ('oval_cold', '0e1612', '141c1a', '5a6e6a', 'a8bcb8')):
        p = Pad(56, 68, 4, paper); r = random.Random(4)
        for i in range(44):                               # leaves round the frame
            t = i * tau / 44; x, y = 28 + cos(t) * 25.4, 34 + sin(t) * 31.2; q = t + (.9 if i % 2 else -.9); p.p(curve([(x, y), (x + cos(q) * 1.2 - sin(q) * .9, y + sin(q) * 1.2 + cos(q) * .9), (x + cos(q) * 2.7, y + sin(q) * 2.7), (x + cos(q) * 1.2 + sin(q) * .9, y + sin(q) * 1.2 - cos(q) * .9), (x, y)], 3), a)
        for rx, ry, c_ in ((26, 32, a), (25.3, 31.3, b), (24.2, 30.2, c), (23.4, 29.4, a)): p.e(28, 34, rx, ry, c_)
        for i in range(36): t = i * tau / 36; p.e(28 + cos(t) * 24.7, 34 + sin(t) * 30.7, .55, .55, c)
        m = Image.new('L', p.im.size, 255); ImageDraw.Draw(m).ellipse([(28 - 22.8) * p.q, (34 - 28.8) * p.q, (28 + 22.8) * p.q, (34 + 28.8) * p.q], fill=0); p.im.putalpha(m); art(name, p.out())
    p = Pad(48, 60, 4); p.grad((0, '4a3a48'), (.6, '6a4e50'), (1, '3a2a34')); p.glow(20, 20, 34, 'ffcf90', 70, 40); art('portrait_back', p.out(), 64)
    p = Pad(48, 60, 4); p.grad((0, '1a2430'), (1, '06090c')); r = random.Random(6)      # glass that clouds from inside
    for _ in range(16): p.glow(r.uniform(4, 44), r.uniform(6, 56), r.uniform(8, 18), '9ab8b4', r.randint(20, 46), r.uniform(5, 11))
    p.wash([(8, 60), (30, 0), (38, 0), (16, 60)], 'ffffff', 16, .8); p.wash([(20, 60), (42, 0), (44, 0), (22, 60)], 'ffffff', 14, .5); [p.l(q, 'c8d8d8', .5) for q in ([(48, 12), (37, 17), (31, 13), (24, 21), (15, 19), (0, 27)], [(24, 21), (27, 33), (20, 41), (23, 60)], [(27, 33), (38, 38), (48, 36)])]; art('glass', p.out(), 64)

# ---- panels, two file pixels to the GUI pixel

def aged(p, seed, deep=7, frame=()):
    """Plain in the middle (so that it can repeat), darker and stained towards the rim."""
    n = p.q; H_, W0 = p.im.size[1], p.im.size[0]; yy, xx = np.mgrid[0:H_, 0:W0]; e = np.minimum(np.minimum(xx, W0 - 1 - xx), np.minimum(yy, H_ - 1 - yy)) / n; r = np.random.default_rng(seed)
    g = np.asarray(Image.fromarray(r.random((14, 14)).astype(np.float32)).resize((W0, H_), Image.BICUBIC)); t = np.clip(1 - e / deep, 0, 1) ** 1.7 * (.55 + .7 * g); c = np.array(PARCH[:3]) * (1 - t[..., None]) + np.array(h('b08c54')[:3]) * t[..., None]; c -= (np.clip(1 - e / .9, 0, 1) * 60)[..., None]
    p.im.paste(Image.fromarray(np.dstack([np.clip(c, 0, 255), np.full(e.shape, 255)]).astype(np.uint8), 'RGBA')); p.d = ImageDraw.Draw(p.im)
def bite(p, seed, sides=(0, 1, 2, 3), big=1.0):
    """Tears along the edges. They start and end at the same depth in the repeating part, so tiles meet."""
    r = random.Random(seed); a = p.im.getchannel('A'); d = ImageDraw.Draw(a)
    for s in sides:
        L = p.w if s % 2 == 0 else p.h; x = 0; pts = []
        while x < L: pts.append((x, .5 * big if abs(x - 14) < 2.5 or abs(L - 14 - x) < 2.5 else r.uniform(.05, 1.1) * big if r.random() < .9 else r.uniform(1.4, 2.2) * big)); x += r.uniform(1.2, 3.6)
        pts.append((L, .5)); q = {0: lambda u, v: (u, v), 1: lambda u, v: (p.w - v, u), 2: lambda u, v: (u, p.h - v), 3: lambda u, v: (v, u)}[s]; d.polygon([tuple(k * p.q for k in q(u, v)) for u, v in [(0, -1), *pts, (L, -1)]], fill=0)
    p.im.putalpha(a); p.d = ImageDraw.Draw(p.im)
def panels():
    p = Pad(96, 96, 2); aged(p, 1); w = 96
    for m, q in ((5, .5), (6.4, .3)): p.l([(m, m), (w - m, m), (w - m, w - m), (m, w - m), (m, m)], FADED, q)
    for sx in (0, 1):
        for sy in (0, 1): X = lambda u: w - u if sx else u; Y = lambda v: w - v if sy else v; p.p([(X(4), Y(4)), (X(10), Y(4)), (X(10), Y(6.8)), (X(6.8), Y(6.8)), (X(6.8), Y(10)), (X(4), Y(10))], PARCH); p.l(curve([(X(5), Y(12)), (X(4.4), Y(7)), (X(7), Y(4.4)), (X(12), Y(5))], 5), INK, .5); p.l(curve([(X(6.4), Y(12)), (X(8.6), Y(9.6)), (X(6.6), Y(7.4)), (X(8), Y(6.2)), (X(9.8), Y(8.4)), (X(12), Y(6.4))], 5), INK, .45); p.e(X(5.2), Y(5.2), .8, .8, WAX)
    bite(p, 2); nine('panel', p, 14)
    p = Pad(120, 80, 2, '3e241a'); p.l([(.4, .4), (119.6, .4), (119.6, 79.6), (.4, 79.6), (.4, .4)], '1e100c', 1); p.l([(1.4, 1.4), (118.6, 1.4), (118.6, 78.6), (1.4, 78.6), (1.4, 1.4)], '7a4e34', .5)       # leather, brass corners, a stack of pages
    for i, c in enumerate(('a88c5c', 'e0cda0', 'b89c6a', 'e8d8ae')): q = 3 + i * .6; p.r(q, q, 120 - q, 80 - q + .2, c)
    im = Pad(120 - 10.8, 80 - 10.8, 2); aged(im, 5, 8); p.im.paste(im.im, (round(5.4 * p.q), round(5.4 * p.q))); p.d = ImageDraw.Draw(p.im)
    for sx in (0, 1):
        for sy in (0, 1): X = lambda u: 120 - u if sx else u; Y = lambda v: 80 - v if sy else v; p.p([(X(0), Y(0)), (X(8), Y(0)), (X(6.4), Y(2.4)), (X(2.4), Y(6.4)), (X(0), Y(8))], '5a3a10'); p.p([(X(.5), Y(.5)), (X(6.8), Y(.5)), (X(5.6), Y(1.9)), (X(1.9), Y(5.6)), (X(.5), Y(6.8))], GOLD); p.e(X(1.9), Y(1.9), .7, .7, 'f4dc98')
    nine('book', p, 12, False)
    p = Pad(16, 32, 2); im = Image.new('RGBA', p.im.size); x = (np.arange(im.width) + .5) / im.width * 2 - 1; a = np.where(np.abs(x) < .07, 200, 150 * (1 - np.abs(x)) ** 2.4); arr = np.zeros((im.height, im.width, 4), np.uint8); arr[..., :3] = h('4a3018')[:3]; arr[..., 3] = a[None]; p.im = Image.fromarray(arr, 'RGBA'); p.out().save(OUT / 'spine.png', optimize=True)
    p = Pad(128, 80, 2); aged(p, 7); p.l([(5.4, 8), (5.4, 74.6), (122.6, 74.6), (122.6, 8)], FADED, .4); bite(p, 9, (0,), 2.2); bite(p, 10, (1, 2, 3)); nine('dialogue', p, {'left': 14, 'right': 14, 'top': 12, 'bottom': 12})
    # cold: black glass, frost growing from the corners
    p = Pad(144, 88, 2, h('0c1412', 240)); r = random.Random(11); p.l([(.4, .4), (143.6, .4), (143.6, 87.6), (.4, 87.6), (.4, .4)], h('6f8884', 210), .8); p.l([(1.6, 1.6), (142.4, 1.6), (142.4, 86.4), (1.6, 86.4), (1.6, 1.6)], h('2c3a38', 230), .5)
    def fern(x, y, a, L, w, d=0):
        x1, y1 = x + cos(a) * L, y + sin(a) * L; p.l([(x, y), (x1, y1)], h('b4ccc8', 200 - d * 45), w); n = int(L / 1.7)
        if d < 2: [fern(x + cos(a) * L * i / n, y + sin(a) * L * i / n, a + k * rad(56), L * .36 * (1 - .75 * i / n), w * .7, d + 1) for i in range(1, n) for k in (-1, 1)]
    for sx in (0, 1):
        for sy in (0, 1):
            for t, L in ((8, 23), (30, 17), (56, 15), (81, 19)): a = rad(t); fern(144 * sx, 88 * sy, rad(180) - a if sx and not sy else rad(180) + a if sx else -a if sy else a, L * r.uniform(.85, 1.1), .5)
    nine('dialogue_cold', p, 26)
    # menu: silver plate with an engraved double line and leaf corners
    p = Pad(96, 64, 2); g = [mix(h('46434f'), h('25232d'), y / 63) for y in range(64)]; [p.r(0, y, 96, y + 1, (*c[:3], 246)) for y, c in enumerate(g)]; b = lambda m, c, q: p.l([(m, m), (96 - m, m), (96 - m, 64 - m), (m, 64 - m), (m, m)], c, q); b(.5, '100e14', 1); b(1.5, SILVER_L, .7); b(4.6, '17151d', .8); b(5.2, '6a6776', .4)
    for sx in (0, 1):
        for sy in (0, 1):
            X = lambda u: 96 - u if sx else u; Y = lambda v: 64 - v if sy else v; p.p([(X(1.8), Y(1.8)), (X(12), Y(1.8)), (X(9), Y(5.6)), (X(5.6), Y(9)), (X(1.8), Y(12))], '3a3743')
            for t, L in ((45, 10), (20, 9), (70, 9)): x1, y1 = 2.4 + cos(rad(t)) * L, 2.4 + sin(rad(t)) * L; mx, my = (2.4 + x1) / 2, (2.4 + y1) / 2; n = (-sin(rad(t)) * 1.5, cos(rad(t)) * 1.5); q = curve([(2.4, 2.4), (mx + n[0], my + n[1]), (x1, y1), (mx - n[0], my - n[1]), (2.4, 2.4)], 4); p.p([(X(u), Y(v)) for u, v in q], '8f8c9c'); p.l([(X(2.4), Y(2.4)), (X(x1), Y(y1))], '2a2833', .35)
    nine('silver', p, 15, False)
    for name, top, low, line, glow in (('plate', '413e4c', '2a2832', '121016', '6b6878'), ('plate_hover', '63596e', '453c50', 'f0d490', 'c9a24a'), ('plate_off', '2e2c35', '26242c', '17151d', '3a3842')):
        p = Pad(48, 22, 2); [p.r(0, y, 48, y + 1, mix(h(top), h(low), y / 21)) for y in range(22)]; p.l([(.5, .5), (47.5, .5), (47.5, 21.5), (.5, 21.5), (.5, .5)], line, 1); p.l([(2, 2), (46, 2), (46, 20), (2, 20), (2, 2)], glow, .5); p.l([(2, 1.4), (46, 1.4)], mix(h(glow), h('ffffff'), .25), .35)
        for x in (2, 46):
            for y in (2, 20): p.p([(x - 1.6, y), (x, y - 1.6), (x + 1.6, y), (x, y + 1.6)], line); p.p([(x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)], glow)
        nine(name, p, 6, False)
    # ribbons of the journal
    for name, c, st in (('tab', 'b89a62', '8a6e3e'), ('tab_on', '9a2f2c', 'e0a060')):
        p = Pad(40, 18, 2); [p.r(0, y, 40, y + 1, mix(mix(h(c), h('fff0d0'), .28), mix(h(c), h('1c0c0c'), .22), y / 17)) for y in range(18)]; p.l([(.4, 18), (.4, 2), (2, .4), (38, .4), (39.6, 2), (39.6, 18)], mix(h(c), h('1c0c0c'), .65), .8)
        [p.l([(x, 2.4), (x + 1.4, 2.4)], st, .5) for x in np.arange(4, 36, 2.67)]; a = p.im.getchannel('A'); d = ImageDraw.Draw(a); [d.polygon([(x * p.q, 0), ((x + k * 1.8) * p.q, 0), (x * p.q, 1.8 * p.q)], fill=0) for x, k in ((0, 1), (40, -1))]; p.im.putalpha(a); nine(name, p, 5)
    for name, c, line, low in (('button', 'e2d2a8', FADED, 'a98f5f'), ('button_hover', 'f8eecf', INK, 'c9962f'), ('button_off', 'd3c49e', 'a8977a', 'bcab84'), ('button_on', 'f2e4bf', WAX, WAX)):
        p = Pad(48, 20, 2); [p.r(0, y, 48, y + 1, mix(mix(h(c), h('ffffff'), .25), mix(h(c), h('a07c40'), .18), y / 19)) for y in range(20)]; p.r(1, 18, 47, 19.4, low); p.p([(0, 0), (48, 0), (48, 20), (0, 20)], 0) if False else None; n_ = 2.4
        o = [(n_, .4), (48 - n_, .4), (47.6, n_), (47.6, 20 - n_), (48 - n_, 19.6), (n_, 19.6), (.4, 20 - n_), (.4, n_), (n_, .4)]; p.l(o, line, .8); m = Image.new('L', p.im.size, 0); ImageDraw.Draw(m).polygon(p.at([(n_, 0), (48 - n_, 0), (48, n_), (48, 20 - n_), (48 - n_, 20), (n_, 20), (0, 20 - n_), (0, n_)]), fill=255); p.im.putalpha(m); p.d = ImageDraw.Draw(p.im)
        if name == 'button_on': p.r(1, 2.4, 3, 17.6, WAX)
        nine(name, p, 5, False)
    # over the world: soft dark strips instead of hard boxes
    def soft(name, w_, hh, fade, a, line=None, border=10):
        n = 2; yy, xx = np.mgrid[0:hh * n, 0:w_ * n]; e = np.minimum(np.minimum(xx + .5, w_ * n - xx - .5) / n / fade[0], np.minimum(yy + .5, hh * n - yy - .5) / n / fade[1]); q = np.clip(np.minimum(e, 1), 0, 1); q = q * q * (3 - 2 * q); arr = np.zeros((hh * n, w_ * n, 4), np.uint8); arr[..., :3] = h('100c0c')[:3]; arr[..., 3] = q * a; im = Image.fromarray(arr, 'RGBA')
        if line: d = ImageDraw.Draw(im); line(d, n)
        im.save(OUT / f'{name}.png', optimize=True); (OUT / f'{name}.png.mcmeta').write_text(json.dumps({'gui': {'scaling': {'type': 'nine_slice', 'width': w_, 'height': hh, 'border': border}}}) + '\n')
    soft('strip', 40, 32, (5, 4), 128, border=8)
    soft('toast', 40, 32, (4, 3), 205, lambda d, n: (d.rectangle((2 * n, 3 * n, 2 * n + 1, 29 * n - 1), fill=GOLD_L), [d.polygon([(2.5 * n - 3, y * n), (2.5 * n, y * n - 3), (2.5 * n + 3, y * n), (2.5 * n, y * n + 3)], fill=GOLD_L) for y in (3, 29)]), 8)
def shade():
    """The band behind the name of a chapter: dark, with ends that cannot be seen."""
    y = np.linspace(-1, 1, 256); a = np.clip(1 - np.abs(y) ** 2.2, 0, 1) ** 1.3 * 200; arr = np.zeros((256, 8, 4), np.uint8); arr[..., :3] = (10, 8, 14); arr[..., 3] = a[:, None]; art('band', Image.fromarray(arr, 'RGBA'))

# ---- the back of the mirror, 200 x 200, and its six cracks

def mirror():
    p = Pad(200, 200, 4); c = 100; P = lambda r_, t: (c + cos(t) * r_, c + sin(t) * r_)
    p.e(c, c, 98.6, 98.6, '0e0c12')
    for i in range(97, 0, -1): t = i / 97; p.e(c, c, i, i, mix(h('3e3b48'), h('26232e'), abs(t - .5) * 1.6 if t < .74 else (t - .74) * 2.6))
    for r_, col, w in ((96.6, SILVER_L, 1.3), (94.6, '14121a', 1.2), (92.8, SILVER_D, .7), (72, '14121a', 1.6), (70.4, SILVER_L, .9), (68.6, '14121a', .6), (67.4, '6a6776', .5)): p.o(c, c, r_, r_, col, w)
    for i in range(72): t = i * tau / 72; p.e(*P(93.7, t), .55, .55, SILVER_L if i % 3 == 0 else '8f8c9c')       # beads
    wave = lambda t: 82.4 + 4.2 * sin(t * 12)               # a vine that winds round the rim
    vine = [P(wave(i * tau / 480), i * tau / 480) for i in range(481)]; p.l([(x + .5, y + .6) for x, y in vine], '100e15', 1.3); p.l(vine, 'a9a6b8', .75)
    def leaf(t, side, L=8.4):
        a = P(wave(t), t); d = t + tau / 4 + side * .95; e = (a[0] + cos(d) * L, a[1] + sin(d) * L); n = (-sin(d), cos(d)); m = [(a[0] + (e[0] - a[0]) * q + n[0] * w, a[1] + (e[1] - a[1]) * q + n[1] * w) for q, w in ((.35, 1.9), (.7, 1.5))]; m2 = [(a[0] + (e[0] - a[0]) * q - n[0] * w, a[1] + (e[1] - a[1]) * q - n[1] * w) for q, w in ((.7, 1.5), (.35, 1.9))]
        o = curve([a, *m, e, *m2, a], 5); p.p([(x + .5, y + .7) for x, y in o], '100e15'); p.p(o, '8d8a9b'); p.p([a, *m, e], 'b8b5c6'); p.l([a, e], '34313d', .35)
    for i in range(24): t = i * tau / 24 + .07; leaf(t, 1 if sin(t * 12) < 0 else -1); leaf(t + .075, 1 if sin(t * 12) < 0 else -1, 5.6)
    for i in range(12): q = i * tau / 12 + tau / 16 / 3; x, y = P(82.4 - 7 * sin(q * 12), q); p.e(x, y, 1.5, 1.5, '100e15'); p.e(x, y, 1.1, 1.1, SILVER_L)
    for i in range(4):                                    # four shields with a star where the vine rests
        t = i * tau / 4 + tau / 8; x, y = P(82.4, t); p.e(x, y, 7.6, 7.6, '100e15'); p.e(x, y, 6.9, 6.9, 'a9a6b8'); p.e(x, y, 6, 6, '2a2733'); star(p, x, y, 5, 'dcd9e8')
    for t in (tau / 2 - .06, tau / 2 + .06): x, y = P(98, t); p.r(x - 3, y - 4, x + 2.4, y + 4, '0e0c12'); p.r(x - 2.3, y - 3.3, x + 1.7, y + 3.3, SILVER_D); p.l([(x - 1.8, y - 2.8), (x + 1.2, y - 2.8)], SILVER_L, .5)        # broken hinge
    art('mirror', p.out(), 128)
    for i, line in enumerate(CRACKS, 1):
        p = Pad(200, 200, 4); r = random.Random(i); pts = [(c + x * 96, c + y * 96) for x, y in line]; fine = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for s in range(1, 6): j = 0 if s == 5 else r.uniform(-1.9, 1.9); fine.append((x0 + (x1 - x0) * s / 5 + j, y0 + (y1 - y0) * s / 5 - j))
        for q in fine[2:-2:3]: t = r.uniform(0, tau); L = r.uniform(4, 11); e = (q[0] + cos(t) * L, q[1] + sin(t) * L); p.l([(q[0] + .6, q[1] + .6), (e[0] + .6, e[1] + .6)], h('08060c', 200), .7); p.l([q, e], 'c4c0d4', .45)
        p.l([(x + .8, y + .8) for x, y in fine], h('08060c', 230), 1.7); p.l(fine, 'e4e0f0', .95); art(f'crack_{i}', p.out(), 32)

# ---- advancement tree: castle wall at night, one tile is 16 x 16

def tree():
    r = random.Random(14); im = Image.new('RGB', (64, 64), h('14151f')[:3]); d = ImageDraw.Draw(im)
    for y in range(4):
        for x in range(-1, 3): x0 = x * 32 + (y % 2) * 16; k = random.Random((x % 2) * 7 + y).uniform(-3, 4); c = tuple(round(v + k) for v in (38, 40, 56)); d.rectangle((x0 + 1, y * 16 + 1, x0 + 30, y * 16 + 14), fill=c); d.line((x0 + 1, y * 16 + 1, x0 + 30, y * 16 + 1), fill=tuple(v + 9 for v in c)); d.line((x0 + 1, y * 16 + 14, x0 + 30, y * 16 + 14), fill=tuple(v - 8 for v in c))
    f = MOD / 'assets/hogwarts_saga/textures/gui/advancements/backgrounds'; f.mkdir(parents=True, exist_ok=True); im.save(f / 'castle.png', optimize=True)

# ---- title screen: the game's logo is drawn 256 x 44 from a 256 x 64 picture, the line under it 128 x 14 from 128 x 16

def text_mask(t, size, k, spread=0):
    f = ImageFont.truetype(str(FONT), round(size * k)); b = f.getbbox(t); w = sum(f.getlength(c) + spread * k for c in t); m = Image.new('L', (round(w) + 40, b[3] + 40), 0); d = ImageDraw.Draw(m); x = 20
    for c in t: d.text((x, 20), c, font=f, fill=255); x += f.getlength(c) + spread * k
    return m.crop(m.getbbox())
def logo():
    k = 8; W, H = 256 * k, 64 * k; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = text_mask('Hogwarts Saga', 38, k, .3); s = min(1, 236 * k / m.width, 33 * k / m.height); m = m.resize((round(m.width * s), round(m.height * s)), Image.LANCZOS); full = Image.new('L', (W, H), 0); full.paste(m, ((W - m.width) // 2, 3 * k))
    grow = lambda q, n: q.filter(ImageFilter.GaussianBlur(n * k / 2)).point(lambda v: min(255, v * 5)); yy = np.linspace(0, 1, H)[:, None].repeat(W, 1); t = np.clip((yy * 64 - 3) / 33, 0, 1); stops = [(0, 'fff6d8'), (.42, 'f2cf7c'), (.5, 'b07c2c'), (.62, 'e4b85c'), (1, '8a5a1c')]; gold = np.stack([np.interp(t, [a for a, _ in stops], [h(c)[i] for _, c in stops]) for i in range(3)], -1).astype(np.uint8)
    halo = full.filter(ImageFilter.GaussianBlur(5 * k)).point(lambda v: min(150, int(v * 1.5))); im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), v) for v in (8, 10, 34)] + [halo])); im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), v) for v in (30, 16, 10)] + [ImageChops.offset(grow(full, 1.5), 0, k // 2)]))
    im.alpha_composite(Image.merge('RGBA', [*Image.fromarray(gold, 'RGB').split(), full])); top = ImageChops.subtract(full, ImageChops.offset(full, 0, round(.45 * k))); im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), v) for v in (255, 252, 236)] + [top.point(lambda v: v * 3 // 4)]))
    p = Pad(256, 64, 2); p.im = im; p.q = k; p.d = ImageDraw.Draw(im)
    for sx in (-1, 1):                                    # a thin flourish left and right of the line below
        c = curve([(128 + sx * 66, 40.4), (128 + sx * 84, 38.6), (128 + sx * 102, 41), (128 + sx * 116, 38.8), (128 + sx * 120, 36.6), (128 + sx * 116.6, 36)], 8); p.l(c, '2a1608', 1.7); p.l(c, 'e4b85c', .7); star(p, 128 + sx * 66, 40.4, 2.6, 'fff0c0')
    f = MOD / 'assets/minecraft/textures/gui/title'; f.mkdir(parents=True, exist_ok=True); big = im.resize((1024, 256), Image.LANCZOS)
    for n in ('minecraft', 'minceraft'): big.save(f / f'{n}.png', optimize=True); (f / f'{n}.png.mcmeta').write_text('{"texture":{"blur":true,"clamp":true}}\n')
    m = text_mask('Minecraft: Java Edition', 9.4, k, .55); full = Image.new('L', (128 * k, 16 * k), 0); s = min(1, 118 * k / m.width); m = m.resize((round(m.width * s), round(m.height * s)), Image.LANCZOS); full.paste(m, ((full.width - m.width) // 2, 3 * k)); im = Image.new('RGBA', full.size, (0, 0, 0, 0)); im.alpha_composite(Image.merge('RGBA', [Image.new('L', full.size, v) for v in (14, 12, 28)] + [grow(full, 1.2)])); im.alpha_composite(Image.merge('RGBA', [Image.new('L', full.size, v) for v in (236, 228, 206)] + [full])); im.resize((512, 64), Image.LANCZOS).save(f / 'edition.png', optimize=True); (f / 'edition.png.mcmeta').write_text('{"texture":{"blur":true,"clamp":true}}\n')

if __name__ == '__main__':
    parts = {k: globals()[k] for k in ('pictures', 'crests', 'icons', 'ovals', 'panels', 'shade', 'mirror', 'tree', 'logo')}
    for n in sys.argv[1:] or parts: parts[n](); print(n)
