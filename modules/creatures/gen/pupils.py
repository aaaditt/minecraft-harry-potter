"""The twelve students who walk about: each a body of its own (build, height, hair, one odd thing) out of the kit for people, figure.py and folk.py, on the bones that our animations move."""
import math
import numpy as np
from kit import *
import figure, folk
import people as ours
solid, cloth, strand = figure.solid, figure.cloth, figure.strand
SKIN = ('EFC7A8', 'C4895C', '8E5B3C', '5E3A26'); HAIR = ('2C201A', '8A4420', 'C8A254', 'B4481E', '1A1A20', '6A4228'); CUT = ('messy', 'long', 'tied', 'spiky', 'plaits', 'curls')
# build, height, nose, skirt, face
BODY = [('plain', 27, 'long', 0, {}), ('slim', 26, 'snub', 1, {}), ('curvy', 27.4, 'flat', 1, {}), ('child', 24.4, 'button', 0, dict(eye=1.15)), ('slim', 25.4, 'flat', 1, dict(eye=1.1)), ('stout', 26.4, 'bulb', 0, {}), ('broad', 28.6, 'crooked', 0, {}), ('slim', 27.6, 'plain', 1, dict(lid=.1)), ('plain', 28.2, 'sharp', 1, {}), ('child', 24.8, 'snub', 0, dict(lid=.35)), ('matron', 25.6, 'button', 1, {}), ('slim', 29.2, 'hook', 0, dict(lid=.4))]
def odd(i, m, h):
    y = m.y; H, w, d, c, top = 'head', y['w'], y['d'], y['c'], y['H']; b = m.mid; M = m.mats
    if i == 0: m.glasses('round', 'dark', r=1.35)
    elif i == 1:
        o, p = m.prop('_l', (0, 0, 0)); [(b(o, (p[0] - .4 - .3 * (k % 2), p[1] + .4, p[2] + 1.6 - 1.7 * k), (5, 6, 1.4), mt, (0, 6 * k - 6, 0)), b(o, (p[0] - .6 - .3 * (k % 2), p[1] + .5, p[2] + 1.6 - 1.7 * k), (4.9, 5.4, .9), 'paper', (0, 6 * k - 6, 0))) for k, mt in enumerate(('leather', 'lining', 'cover'))]; M['cover'] = cloth('2E5A6A'); h |= dict(arm_l=(-16, 0, -4), fore_l=(-66, 26, 0))
    elif i == 2: m.hat(brim=3.4, tall=10.5, bend=(2, 3.4), n=6, droop=8, mat='robe', band='lining')
    elif i == 3: M['toad'] = solid('6A7E34', .02, k=.22); X = y['W'] * .52; b('chest', (X, y['sh'] + 1, -.2), (2.8, 1.8, 3), 'toad'); [b('chest', (X + .8 * s, y['sh'] + 2.1, -1.1), (.9, .9, .9), 'toad') for s in (-1, 1)]; [b('chest', (X + .8 * s, y['sh'] + 2.2, -1.6), (.45, .45, .1), 'pupil') for s in (-1, 1)]; [b('chest', (X + 1.3 * s, y['sh'] + .6, -1.2), (.7, .8, 1.6), 'toad') for s in (-1, 1)]
    elif i == 4:
        o, p = m.prop('_r', (0, 0, 0)); b(o, (p[0], p[1], p[2] - 2), (.8, .8, 6), 'wood'); M['spark'] = Mat('e88ad0 ffd0f4 ffffff', plain(.3), glow=.9, ao=0); [b(o, (p[0], p[1], p[2] - 5.6), (1.5, 1.5, 1.5), 'spark', r) for r in ((0, 0, 0), (45, 45, 0))]; h |= dict(arm_r=(-14, 0, 6), fore_r=(-58, 0, 0))
    elif i == 5: z = y['D'] / 2 + 2; M['bag'] = cloth('7A5A34', k=.1); b('chest', (0, y['wy'] + 2, z), (6.4, 7.6, 3.4), 'bag'); b('chest', (0, y['wy'] + 5.4, z + .4), (6.7, 2.4, 3.6), 'leather'); b('chest', (0, y['wy'] + 4.2, z + 2.2), (1, 1, .4), 'gold'); [m.limb('chest', (x, y['wy'] + 5, z), (x * 1.4, y['wy'] + 11, z + .3), 1.3, 1.2, 'paper', 1) for x in (-1.8, .2, 1.9)]; [m.limb('chest', (y['W'] * .3 * s, y['wy'] + 1, -y['D'] / 2 - .7), (y['W'] * .32 * s, y['sh'] + .4, -y['D'] / 2 - .5), (1.1, .4), (1.1, .4), 'leather', 1) for s in (-1, 1)]
    elif i == 6: M['tape'] = solid('F4E2BC', .15); [b(H, (1.7, c + 2.7 + k, -d / 2 - .55), (1.6, .55, .3), 'tape', (0, 0, 20)) for k in (0,)]; b(H, (-1.8, top - 1.6, -d / 2 - .6), (2, .72, .3), 'tape', (0, 0, -20)); b(H, (-1.8, top - 1.6, -d / 2 - .65), (.72, 1.75, .3), 'tape', (0, 0, -20)); m.mid('fore_l', (y['X'], y['p'] - y['A'] * .7, 0), (y['armw'] * 1.2, 2.6, y['armw'] * 1.2), 'tape')
    elif i == 7:
        M['leaf'] = solid('4C8A38', .05); M['bloom'] = solid('E88AB4', .12); M['bloom2'] = solid('F0D070', .12)
        for k in range(10): a = 2 * math.pi * k / 10; x, z = (w / 2 + .9) * math.sin(a), (d / 2 + .9) * math.cos(a); b(H, (x, top - .7, z), (2.6, .8, 1), 'leaf', (0, math.degrees(a), 12 * (-1) ** k)); k % 2 or [b(H, (x * 1.06, top - .1, z * 1.06), (1.9, 1.9, 1.1), f'bloom{"2" * (k % 4 == 0)}', (0, math.degrees(a), r)) for r in (0, 45)]
    elif i == 8: z = y['D'] / 2 + 1.4; M['twig'] = strand('8A6A3A', 'B8904E', .4); X, sh = y['W'] / 2, y['sh']; m.limb('chest', (-X - 1.6, y['wy'] - 3, z), (X + 1.4, sh + 4, z), 1, .9, 'wood', 1); [m.limb('chest', (-X - 1 + e, y['wy'] - 2.4, z + f), (-X - 5 + e * 2.2, y['wy'] - 8, z + f * 2), 1.2, .9, 'twig', 1) for e, f in ((-.5, 0), (.5, 0), (0, .5), (0, -.5), (0, 0))]; m.limb('chest', (-y['W'] * .3, y['wy'] + 1.5, -y['D'] / 2 - .5), (y['W'] * .3, sh + .2, -y['D'] / 2 - .5), (1.1, .4), (1.1, .4), 'leather', 1)
    elif i == 9: M['tape'] = cloth('E8E2D2', k=.1); a = y['armw'] * 1.22; X, e, r = y['X'], y['p'] - y['A'] * .43, y['p'] - y['A'] * .78; [b('fore_l', (X, e + (r - e) * (k + .5) / 4, 0), (a - .1 * (k % 2), (e - r) / 4 + .3, a - .1 * (k % 2)), 'tape', (5 * (-1) ** k, 0, 4 * (-1) ** k)) for k in range(4)]; M['ink'] = solid('1A2A5A'); b('hand_l', (X, r - 1.2, -.3), (1.3, 1.2, 2), 'ink'); h |= dict(arm_l=(-12, 0, -2), fore_l=(-70, 40, 0))
    elif i == 10: M['muff'] = strand('C87AA0', k=.26, step=1.4); [[b(H, ((w / 2 + 1.1) * s, c + y['h'] * .42, .3), (1.8 - r / 300, 3.4, 3.4), 'muff', (r, 0, 0)) for r in (0, 45)] for s in (-1, 1)]; b(H, (0, top + 1.9, .3), (w * .7, .8, 1.2), 'dark'); [m.limb(H, ((w / 2 + 1) * s, c + y['h'] * .5, .3), (w * .32 * s, top + 2, .3), (.7, 1.2), (.7, 1.2), 'dark', 2) for s in (-1, 1)]
    elif i == 11: M['rat'] = strand('7A726C', k=.24, step=1.3); M['tailskin'] = solid('D8A090'); X = -y['W'] * .56; b('chest', (X, y['sh'] + 1.2, .4), (1.9, 1.9, 3.4), 'rat'); b('chest', (X, y['sh'] + 1.5, -1.8), (1.4, 1.4, 1.8), 'rat'); b('chest', (X, y['sh'] + 1.3, -2.8), (.6, .6, .6), 'tailskin'); [b('chest', (X + .6 * s, y['sh'] + 2.4, -1.2), (.8, .9, .3), 'tailskin') for s in (-1, 1)]; m.limb('chest', (X, y['sh'] + .8, 2), (X - 1, y['sh'] - 4.6, y['D'] / 2 + 1.4), .5, .3, 'tailskin', 2)
def pupil(i):
    name = 'student' if i == 0 else f'student_{i + 1}'; house, sk, hair, cut = ours.LOOKS[i]; build, tall, nose, skirt, f = BODY[i]; look = dict(skin=SKIN[sk], hair=HAIR[hair], cut=CUT[cut], robe='22222A', trim='8A8A96', accent='C9A24A', skirt=skirt)
    if i % 3 != 2 and i != 3: look['scarf'] = 'C9A24A'
    m = folk.folk(name, look, tall, build, 'school', nose=nose, house=house, face=dict(brow=(.75 + .1 * (i % 3), (6, -8, 14, 0)[i % 4], .3), mouth=(.32 + .03 * (i % 3), (12, 2, 18, 6)[i % 4]), eye=1.05, lid=.18) | f, blush=.4); h = dict(arm_r=(0, 0, 0), arm_l=(0, 0, 0), fore_r=(-6, 0, 0), fore_l=(-6, 0, 0)); odd(i, m, h); y = m.y; lid = m.meta['lid']
    # what the story's renderer does while drawing is built in here: how arms are held, how far lids hang; and the robe hangs from two halves, one to each leg
    folk.settle(m, h)
    for q in ('_r', '_l'):
        m.bones['skirt' + q] = {'parent': 'body', 'pivot': [0, y['hip'], 0], 'rotation': [0, 0, 0], 'cubes': []}; m.order.insert(m.order.index('body') + 1, 'skirt' + q)
    for n in m.order:
        if m.bones[n]['parent'] == 'skirt': m.bones[n]['parent'] = 'skirt_r' if m.bones[n]['pivot'][0] < 0 else 'skirt_l'
    hang = [n for n, *_ in m.soft if n[-1].isdigit() and not n.startswith('skirt') and not n.startswith('pleat')]; m.meta.pop('hold', None); return m, y, lid, hang
def make(i):
    m, y, lid, hang = pupil(i); A = {n: {**a, 'bones': {b: v for b, v in a['bones'].items() if b in m.bones}} for n, a in ours.student_moves().items()}
    for n, a in A.items():
        B = a['bones']
        for q in ('_r', '_l'): B.pop('lid' + q, None)
        if n == 'sit': B['body'] = {'position': {0.: (0, 1.4 - y['hip'], 0)}}
        for k, b in enumerate(hang):      # hair, scarf and tie ends
            L = a['length']; t = {'walk': 5, 'run': 9}.get(n, 2); B[b] = rot(swing(t * .5, 0, t * .6 * (-1) ** k, L=L, mid=({'walk': 4, 'run': 22}.get(n, 0) * (1 if m.bones[b]['pivot'][2] > 0 else -.4), 0, 0)))
    A['blink'] = blink(m); return m, A, (2, 2.4, 1)
MODELS = {('student' if i == 0 else f'student_{i + 1}'): (lambda i=i: make(i)) for i in range(12)}
SHOTS = {n: [('idle', 0, 25, 6), ('walk', .2, 40, 6), ('sit', 0, 40, 8), ('read', 0, 25, 6), ('wave', .6, 20, 6), ('idle', 0, 200, 6), ('run', .1, 80, 6)] for n in MODELS}
