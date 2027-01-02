"""The kit for people: a skeleton of any size, a face that can blink and talk, hair, hats, robes and props out of many small turned boxes. cast.py puts the persons together.
Units are pixels, 16 to a block; +x is the person's left, +y up, -z the front. Everything that hangs is a chain of bones listed in `soft`, which client/FigureModel swings.
Bones the game moves by name: body chest head jaw lid_ brow_ eye_ arm_ fore_ hand_ fing_ hold_ thigh_ shin_ skirt (each with r and l)."""
import math
import numpy as np
from sculpt import Sculpt, Mat, cells, fbm, noise
S = (('_r', -1), ('_l', 1)); TAU = 2 * math.pi; rad = math.radians

# ================================================================ colour and paint
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def hx(c): return ''.join(f'{int(round(min(255, max(0, v)))):02x}' for v in c)
def mix(a, b, k): return hx(rgb(a) * (1 - k) + rgb(b) * k)
def ramp(h, n=6, lo=.36, hi=1.32):
    """Dark to light through h, shadows a little colder, lights a little warmer."""
    c = rgb(h); out = []
    for i in range(n):
        k = lo + (hi - lo) * i / (n - 1)
        v = c * k + np.array([10, 7, 20]) * max(0, 1 - k) if k <= 1 else c + (np.array([255, 246, 226]) - c) * (k - 1) * .62
        out.append(hx(v))
    return ' '.join(out)
def plain(v=0.): return lambda c: np.full(len(c.u), float(v))
def grain(k=.1, size=3, seed=2): return lambda c: k * (fbm(c.P, size, seed) - .5)
def wave_(c, step, k, seed): return k * np.sin(c.x * TAU / step + 1.3 * np.sin(c.y * .16 + seed) + 2.4 * noise(c.P, (5, 16, 5), seed))
def weave(k=.13, step=2.6, seed=3, down=.1): return lambda c: wave_(c, step, k, seed) + .1 * (fbm(c.P, (3, 7, 3), seed) - .5) - (down * (c.v - .3) if c.f not in ('up', 'down') else 0)
def hairs(k=.2, step=2.1, seed=6): return lambda c: k * np.sin((c.x + 1.7 * c.P[:, 2]) * TAU / step + 1.7 * noise(c.P, (3, 7, 3), seed)) + .2 * (noise(c.P, (1, 5, 1), seed) - .5) + .07 * (1 - 2 * c.v)
def cloth(h, trim=None, edge=0., seed=3, k=.13, step=2.6, pat=None, second=None, torn=0., down=.1, n=6):
    """Folded cloth. trim: colour of the last `edge` pixels at the lower end. pat: stars, tartan, check, patch, pin, knit, dots in the colour `second`."""
    g = weave(k, step, seed, down); extra = [ramp(trim or h, 5), ramp(second or h, 5)]
    def f(c):
        v = g(c); pick = np.zeros(len(c.u), int); side = c.f not in ('up', 'down'); al = np.ones(len(c.u)); Q = c.P
        if pat == 'stars':
            d, _, q = cells(np.stack([Q[:, 0], Q[:, 1], Q[:, 2]], 1), 5.2, seed); on = (d < .13); v = np.where(on, .3 + .3 * (q > .5), v); pick = np.where(on, 2, pick)
        elif pat == 'tartan':
            a, b = np.mod(c.x + 9, 5), np.mod(c.y + 9, 5); on = (a < 1) | (b < 1); v = np.where(on, .02 + .12 * ((a < 1) & (b < 1)), v); pick = np.where(on, 2, pick)
        elif pat == 'check': on = (np.floor(c.x / 2) + np.floor(c.y / 2)) % 2 == 0; pick = np.where(on, 2, pick)
        elif pat == 'patch':
            _, e, q = cells(Q, (5, 5, 5), seed + 5); on = q > .8; v = np.where(on, .1 * ((np.floor(c.x) + np.floor(c.y)) % 2) - .22 * (e < .1), v); pick = np.where(on, 2, pick)
        elif pat == 'pin': on = np.mod(np.floor(c.x), 3) == 0; pick = np.where(on, 2, pick)
        elif pat == 'stripe': on = np.mod(np.floor(c.x), 4) < 2; pick = np.where(on, 2, pick)
        elif pat == 'rings': on = np.mod(np.floor(c.y + (0 if side else c.x)), 4) < 2; pick = np.where(on, 2, pick)
        elif pat == 'knit': v = v * .4 + .1 * ((np.floor(c.x) + np.floor(c.y)) % 2)
        elif pat == 'dots': d, _, q = cells(Q, 2.6, seed); on = d < .2; pick = np.where(on, 2, pick); v = np.where(on, .14, v)
        if edge and side: on = c.y > c.h - edge; pick = np.where(on, 1, pick); v = np.where(on, .1 * np.sin(c.x * 2) + .06, v)
        if torn and side: al = np.where(c.v > 1 - torn * noise(np.stack([c.x + 7 * Q[:, 0].mean(), c.x * 0, c.x * 0 + Q[:, 2].mean()], 1), 1.5, seed), 0, 1)
        return v, al, pick
    return Mat(ramp(h, n), f, extra=extra)
def strand(h, second=None, share=.0, seed=6, k=.2, step=2.1, torn=0., n=6, light=1.):
    """Hair; `share` of the locks have the second colour."""
    g = hairs(k, step, seed)
    def f(c):
        pick = np.where(noise(c.P * [1, .12, 1], 1.5, seed + 9) < share, 1, 0) if second else np.zeros(len(c.u), int); al = np.ones(len(c.u))
        if torn and c.f not in ('up', 'down'): al = np.where(c.v > 1 - torn * noise(np.stack([c.x * 1.3 + 5 * c.P[:, 0].mean(), c.x * 0, c.x * 0 + c.P[:, 2].mean()], 1), 1., seed), 0, 1)
        return g(c), al, pick
    return Mat(ramp(h, n, .42, 1.4), f, extra=[ramp(second or h, n, .42, 1.4)], light=light)
def flesh(h, y=None, blush=.22, old=0, dark=0., scar=False):
    """Skin. y: chin height and head height; paints red cheeks and nose, lines of age, shadows round the eyes."""
    red = ramp(mix(h, 'c8503c', blush * .42), 6, .5, 1.28)
    def f(c):
        v = .09 * (fbm(c.P, (3, 4, 3), 2) - .5); pick = np.zeros(len(c.u), int)
        if y:
            x, q = np.abs(c.P[:, 0]), (c.P[:, 1] - y[0]) / y[1]; front = c.P[:, 2] < -1.5
            pick = np.where(front & (((q > .24) & (q < .42) & (x > 1.3) & (x < 3)) | ((x < 1) & (c.P[:, 2] < -y[2] / 2 - .7) & (q < .42))), 1, 0)
            if dark: v = v - dark * (front & (q > .36) & (q < .5) & (x > .6) & (x < 2.8))
            if old: v = v - .1 * old * (front & (((np.abs(q - .74) < .03) | (np.abs(q - .83) < .03)) & (x < 2.4) | (np.abs(q - .3) < .035) & (x > 1.2) & (x < 2)))
            if scar: v = v - .2 * (front & (np.abs(c.P[:, 0] * .8 + (q - .45) * 6 - 1.2) < .35) & (q > .1) & (q < .72))
        return v, np.ones(len(c.u)), pick
    return Mat(ramp(h, 6, .5, 1.28), f, extra=[red], light=.9, ao=.85)
def solid(h, v=0., glow=0, ao=1., k=.08, n=4, lo=.5, hi=1.3): return Mat(ramp(h, n, lo, hi), lambda c: v + k * (noise(c.P, 1.6, 4) - .5), glow=glow, ao=ao)
def common(skin='E8BE9E', hair='5A3A22', eye='5A6E7A', y=None, blush=.22, old=0, dark=0., scar=False, lip=None, white='f4f1ea'):
    lip = lip or mix(skin, '9a3a3c', .42)
    return {'skin': flesh(skin, y, blush, old, dark, scar), 'skin_': Mat(ramp(skin, 6, .5, 1.28), lambda c: -.17 + .06 * (fbm(c.P, (3, 4, 3), 2) - .5), light=.9, ao=.6), 'lip': solid(lip), 'maw': Mat('240c10 3a1418', plain(), ao=0), 'tooth': Mat('d8d2c0 f2eee0', plain(.2), ao=0), 'white': Mat(mix(white, '8a8a96', .3) + ' ' + white, plain(.3), ao=.25, light=.4), 'iris': Mat(mix(eye, '000000', .35) + ' ' + eye, lambda c: .45 * (c.v > .5), ao=0, light=0), 'pupil': Mat('08080c 141418', plain(), ao=0),
            'shine': Mat('e8eef4 ffffff', plain(.3), ao=0), 'hair': strand(hair), 'brow': strand(mix(hair, '000000', .2), k=.1), 'lid': solid(mix(skin, '7a4a40', .16), .06, ao=.3), 'legs': cloth('2c2e38'), 'shoe': solid('2a201a', k=.14), 'sole': solid('14100e'), 'shirt': cloth('e6e4dc', k=.07), 'metal': solid('c9a24a', .1, k=.2), 'silver': solid('b8c0c8', .1, k=.2), 'wood': Mat(ramp('6e4a2c', 5), lambda c: .16 * np.sin(c.y * 2.1 + c.x)), 'dark': solid('15131a'), 'leather': solid('6e4a30', k=.18), 'glass': Mat('8fa8b4 c8dce4 eef6fa', plain(.1), ao=.2), 'paper': solid('e6dab8', .1), 'glow': Mat('e0902a ffc85a fff0b0', plain(.25), glow=.9, ao=0)}

# ================================================================ the body
class Fig(Sculpt):
    def __init__(s, name, mats, tex=(128, 128), scale=1.): super().__init__(name, tex, mats); s.soft, s.meta, s.sc = [], {}, scale; s.rng = np.random.default_rng(sum(map(ord, name)))
    def hang(s, bone, kind, a=0., gain=1., link=0): s.soft.append([bone, kind, round(rad(a), 3), round(gain, 3), link])

    # ---- skeleton and limbs
    def rig(m, H=30, hip=None, W=8., D=4.4, waist=None, hips=None, head=(6.6, 7.2, 6.4), neck=1., arm=None, armw=2.7, hunch=0, belly=0., top='top', low='top', sleeve=None, legs='legs', shoe='shoe', legw=2.8, hand='skin', slope=13, bust=0., bare=False, fit=1.):
        """H: height of the crown without hair. hunch: degrees. Everything else in pixels."""
        w, h, d = head; hip = hip or H * .43; waist = waist or W * .82; hips = hips or W * .9; c = H - h; sh = c - neck; sleeve = sleeve or top; A = arm or (sh - hip) + H * .13; wy = hip + (sh - hip) * .2; r = sh - wy
        y = m.y = dict(H=H, hip=hip, wy=wy, sh=sh, c=c, top=H, W=W, D=D, w=w, h=h, d=d, A=A, X=W / 2 + armw * .36, armw=armw, waist=waist, hips=hips, hunch=hunch, legw=legw, belly=belly, p=sh - .3 - armw * .45)
        m.bone('root', None, (0, 0, 0)); b = m.bone('body', 'root', (0, hip, 0)); m.mid(b, (0, hip + .4, 0), (hips, 3.4, D * .95), low)
        k = m.bone('chest', b, (0, wy, 0), (hunch, 0, 0)); m.mid(k, (0, wy + r * .16, 0), (waist, r * .42, D * .9), top); m.box(k, (-W * .47, wy + r * .3, -D / 2), (W * .94, r * .58, D), top)
        for q, s in S: m.mid(k, (W * .26 * s, sh - 1.1, 0), (W * .54, 2.3, D * .92), top, (0, 0, slope * s))
        if belly: m.mid(k, (0, wy + r * .22, -D * .32 - belly * .28), (waist * .92, r * .6, belly + 1), top, (4, 0, 0)); m.mid(k, (0, wy + r * .1, -D * .3 - belly * .2), (waist * .7, r * .52, belly * 1.5), top); m.mid(b, (0, hip + 1.2, -belly * .3), (hips * .96, 3, D * .95 + belly * .5), low)
        if bust: m.mid(k, (0, wy + r * .6, -D / 2 - bust * .3), (W * .78, r * .3, bust * 1.3), top, (14, 0, 0))
        m.bone('neck', k, (0, sh - .4, .2)); m.mid('neck', (0, sh + neck * .4 - .2, .2), (w * .44, neck + 1.8, d * .44), 'skin'); m.bone('head', 'neck', (0, c + .2, .3), (-hunch * .85, 0, 0))
        for q, s in S:
            X = y['X'] * s; p = y['p']; e = p - A * .43; wr = p - A * .78; a = m.bone('arm' + q, k, (X - .3 * s, p, 0), (-hunch * .7, 0, 0)); m.mid(a, (X, p - .1, 0), (armw * 1.1, armw * .95, armw * 1.12), sleeve, (0, 0, 12 * s)); m.limb(a, (X, p - .6, 0), (X, e, 0), (armw, armw * 1.06), armw * .92, sleeve, 2)
            f = m.bone('fore' + q, a, (X, e, 0)); m.limb(f, (X, e + .3, 0), (X, wr, 0), armw * .94, armw * .8 * fit, sleeve, 2); m.hand(q, s, f, X, wr, A * .22, armw, hand)
            g = m.bone('thigh' + q, b, (hips * .25 * s, hip - .4, 0)); x = hips * .25 * s; kn = hip * .52; m.limb(g, (x, hip, 0), (x, kn, 0), legw * 1.08, legw * .95, legs, 2); n = m.bone('shin' + q, g, (x, kn, 0)); m.limb(n, (x, kn + .2, 0), (x, 1.2, .2), legw * .95, legw * .82, legs, 2)
            if bare: m.mid(n, (x, .7, -.5), (legw * .8, 1.2, legw * 1.5), 'skin'); [m.mid(n, (x + (i - 1) * legw * .26, .5, -legw * .75 - .6), (legw * .22, .7, .8), 'skin') for i in range(3)]
            else: m.mid(n, (x, 1.05, -.35), (legw * 1.02, 1.5, legw * 1.55), shoe); m.mid(n, (x, .8, -legw * .9 - .3), (legw * .84, 1, legw * .5), shoe); m.mid(n, (x, .2, -.6), (legw * 1.08, .4, legw * 1.95), 'sole')
        return y
    def hand(m, q, s, parent, X, wr, L, aw, mat):
        """The palm looks at the body. fing_ curls round what hold_ carries."""
        h = m.bone('hand' + q, parent, (X, wr, 0)); t, d = aw * .4, aw * .74; m.mid(h, (X, wr - L * .26, 0), (t * 1.1, L * .62, d), mat); f = m.bone('fing' + q, h, (X - t * .3 * s, wr - L * .55, 0))
        for i in range(4): m.mid(f, (X, wr - L * (.76 - .05 * abs(i - 1.4)), (i - 1.5) * d * .27), (t * .8, L * .5, d * .22), mat, ((i - 1.5) * 4, 0, 4 * s))
        m.mid(h, (X - t * .5 * s, wr - L * .42, -d * .56), (t * .75, L * .5, d * .28), mat, (-24, 0, 14 * -s)); m.bone('hold' + q, h, (X - t * .9 * s, wr - L * .62, 0)); m.y['hold' + q] = (X - t * .9 * s, wr - L * .62, 0.)
    def palm(m, q): return np.array(m.y['hold' + q])

    # ---- face
    def face(m, nose='plain', eye=1., eyey=.5, apart=.235, lid=.22, brow=(1., 0., 0.), jaw=.76, chin=0., mouth=(.36, 0), ears=1., cheek=.5, pout=0., mat='skin', browmat='brow', teeth=True, broww=1., wide=1.):
        """nose: a shape name. eye: size. lid: how far the upper lid hangs. brow: thickness, tilt (minus is stern), lift. chin: how far it stands out. mouth: width of the head, smile in degrees."""
        y = m.y; w, h, d, c = y['w'], y['h'], y['d'], y['c']; H, F = 'head', -d / 2; ey = c + h * eyey; my = c + h * .2; b = m.mid
        m.box(H, (-w / 2, c + h * .4, F), (w, h * .5, d), mat); m.mid(H, (0, c + h * .93, .1), (w * .84, h * .14, d * .84), mat); m.box(H, (-w * .47 * wide, c + h * .22, F + .12), (w * .94 * wide, h * .24, d * .8), mat); m.box(H, (-w * .4, c + h * .05, F + 1.2), (w * .8, h * .3, d * .6), mat)
        j = m.bone('jaw', H, (0, c + h * .22, d * .1)); jw = w * jaw; m.box(j, (-jw / 2, c + .1, F + .2), (jw, h * .2 - .1, d * .62), mat); m.mid(j, (0, c + h * .075, F + .1 - chin * .4), (jw * .5, h * .13, .6 + chin), mat, (-4, 0, 0))
        for q, s in S:
            if cheek: b(H, (w * .33 * s, c + h * .33, F + .12), (w * .27, h * .17, .3 + cheek * .3), mat, (5, -7 * s, 4 * s))
            b(j, (jw * .47 * s, c + h * .15, F + 1.4), (.7, h * .2, d * .36), mat, (0, 8 * s, 8 * s))
            if ears: b(H, ((w / 2 + .25 * ears) * s, ey - .5, .5), (.6 * ears, 1.9 * ears, 1.2 * ears), mat, (0, -16 * s * ears, 6 * s)); b(H, ((w / 2 + .1) * s, ey - 1.4 * ears, .3), (.5, .7, .7), mat)
            x = w * apart * s; ew, eh = 1.75 * eye, 1.45 * eye; b(H, (x, ey, F - .02), (ew, eh, .2), 'white'); e = m.bone('eye' + q, H, (x, ey, F)); b(e, (x - .08 * s, ey - .02, F - .1), (ew * .56, eh * .92, .16), 'iris'); b(e, (x - .08 * s, ey - .02, F - .16), (ew * .3, eh * .56, .12), 'pupil'); b(e, (x + .22 * eye, ey + eh * .22, F - .2), (.36 * eye, .36 * eye, .1), 'shine')
            l = m.bone('lid' + q, H, (x, ey + eh * .56, F)); m.box(l, (x - ew * .57, ey - eh * .56, F - .3), (ew * 1.14, eh * 1.12, .4), 'lid'); b(H, (x, ey - eh * .62, F - .02), (ew * 1.05, .4, .4), mat, (0, 0, 4 * s))
            t, tilt, lift = brow; o = m.bone('brow' + q, H, (x, ey + eh * .56 + .5 + lift, F)); b(o, (x + .1 * s, ey + eh * .56 + .62 + lift, F - .3), (ew * 1.35 * broww, .62 * t, .75 * max(.8, t * .8)), browmat, (0, -5 * s, tilt * s)); b(H, (x, ey + eh * .56 + .5, F - .05), (ew * 1.3, .8, .5), mat, (0, 0, tilt * .5 * s))
        # the mouth: a dark hollow behind two lips; the lower one belongs to the jaw
        mw, sm = w * mouth[0], mouth[1]; b(H, (0, my - .25, F + .34), (mw * .92, 1., .5), 'maw'); teeth and b(H, (0, my + .02, F + .16), (mw * .74, .36, .3), 'tooth'); b(H, (0, my + .28, F + .02), (mw, .34, .4), 'lip'); b(j, (0, my - .16, F + .05 - pout), (mw * .86, .36, .5), 'lip')
        for q, s in S: b(H, (mw * .56 * s, my + .2 + sm * .018, F + .1), (.9, .36, .34), 'lip', (0, 0, -sm * s))
        m.nose(nose, 0, c + h * .37, F, mat); m.meta['lid'] = lid
    def nose(m, kind, x, y, z, mat='skin'):
        H, b = 'head', m.mid; P = dict(
            plain=[((0, .5, -.35), (.9, 1.9, .9), (-14, 0, 0)), ((0, -.35, -.65), (1.3, .8, 1.1), (0, 0, 0))],
            button=[((0, -.1, -.4), (1.1, .95, .9), (-8, 0, 0))],
            snub=[((0, .3, -.3), (.8, 1.3, .7), (-10, 0, 0)), ((0, -.25, -.6), (1.1, .7, 1), (-16, 0, 0))],
            hook=[((0, 1.5, -.35), (.95, 1.3, 1.1), (-34, 0, 0)), ((0, .55, -1.05), (1.05, 1.7, 1.2), (-6, 0, 0)), ((0, -.45, -1.05), (.85, 1., 1.), (24, 0, 0)), ((0, -.5, -.45), (1.7, .7, .9), (0, 0, 0))],
            crooked=[((.1, 1.6, -.4), (1., 1.4, 1.1), (-24, 0, 10)), ((.3, .5, -1.1), (1.1, 1.4, 1.3), (-4, 0, -14)), ((-.1, -.5, -1.2), (1.1, 1.1, 1.5), (0, 0, 8)), ((0, -.5, -.4), (1.7, .7, .9), (0, 0, 0))],
            long=[((0, .8, -.5), (.9, 2.4, 1.1), (-20, 0, 0)), ((0, -.4, -1.05), (1.2, .9, 1.5), (4, 0, 0)), ((0, -.45, -.4), (1.6, .7, .8), (0, 0, 0))],
            sharp=[((0, .7, -.45), (.75, 2.2, 1.), (-22, 0, 0)), ((0, -.35, -.95), (.8, .7, 1.3), (-8, 0, 0))],
            bulb=[((0, .7, -.4), (1.2, 1.6, .9), (-16, 0, 0)), ((0, -.35, -.95), (2., 1.6, 1.7), (0, 0, 0))],
            flat=[((0, .2, -.2), (1.5, 1.2, .7), (0, 0, 0)), ((0, -.3, -.35), (2.1, .8, .8), (0, 0, 0))],
            goblin=[((0, .8, -.7), (1., 2., 1.4), (-34, 0, 0)), ((0, -.1, -1.9), (.9, 1.1, 2.4), (14, 0, 0)), ((0, -.5, -3), (.7, .8, 1.), (34, 0, 0))])
        for p, s, r in P[kind]: under = 'skin_' if mat == 'skin' else mat; b(H, (x + p[0], y + p[1], z + p[2]), s, {'u': under, 'n': under if r[0] <= -10 else mat, '*': mat}, r)      # a bridge that leans back catches the light from above: darker paint keeps it the colour of the face

    # ---- things that hang: robes, cloaks, long hair, beards
    def drape(m, parent, name, y, rx, rz, angles, w, segs, lean, mats, thick=.7, kind=0, gain=1., bend=0., grow=.0, z0=0., x0=0., alt=.22, uneven=0., ragged=0.):
        """One chain of panels per angle (0 front, 90 the person's right, 180 back), hanging from an ellipse at height y. grow: how much wider each link is than the one above."""
        for i, a in enumerate(angles):
            r = rad(a); px, pz = x0 - rx * math.sin(r), z0 - rz * math.cos(r); p, at = parent, y; ln = lean(a) if callable(lean) else lean; long = 1 + uneven * ((i * 7 % 5) - 2) / 2
            for k, l in enumerate(segs):
                l = l * long; b = m.bone(f'{name}{i}' + 'bcde'[k - 1] * (k > 0), p, (px, at, pz), (-ln, a, 0) if k == 0 else ((bend[k - 1] if isinstance(bend, (tuple, list)) else bend), 0, 0)); ww = w * (1 + grow * k); mt = mats[min(k, len(mats) - 1)]; o = alt * (i % 2)
                m.box(b, (px - ww / 2, at - l, pz - thick / 2 - o), (ww, l + (.5 if k or True else 0), thick), mt); m.hang(b, kind, a, gain, k); p, at = b, at - l
    def robe(m, l1=.5, flare=2.6, n=10, mat='robe', hem='hem', lining=None, low=.7, rx=None, rz=None, open_=0, y=None, thick=.8, gain=1., extra=1.):
        """A skirt to the floor (low: height of the hem). open_: degrees left free in front."""
        q = m.y; y0 = y or q['wy'] + .6; L = y0 - low; rx, rz = rx or q['waist'] / 2 - .1, rz or q['D'] * .46 + q['belly'] * .3; b = m.bone('skirt', 'body', (0, q['hip'], 0)); m.meta['tube'] = 1
        ang = [open_ + (360 - 2 * open_) * (i + .5) / n for i in range(n)] if open_ else [360 * i / n for i in range(n)]; per = TAU * ((rx + flare) + (rz + flare)) / 2 * (1 - open_ / 180); w = per / n * 1.08
        mt = (lambda k: {'s': lining, '*': k}) if lining else (lambda k: k); wt = TAU * (rx + rz) / 2 * (1 - open_ / 180) / n
        ln = math.degrees(math.atan2(flare, L)); m.drape(b, 'skirt', y0, rx, rz, ang, (w * .72 + wt * .28), [L * l1, L * (1 - l1)], ln, [mt(mat), mt(hem)], thick, 0, gain, 0, .24, z0=-q['belly'] * .3)
    def cape(m, l=(7, 7, 7), n=6, arc=130, w=None, flare=6, mat='cloak', hem='cloak', lining=None, y=None, gain=1., rx=None, thick=.6, grow=.16):
        q = m.y; rx = rx or q['W'] * .46; rz = q['D'] / 2 + .5; top = y or q['sh'] - .2; fit = min(1, (top - .7) / (sum(l) * math.cos(rad(flare)))); l = [v * fit for v in l]; ang = [180 - arc / 2 + arc * (i + .5) / n for i in range(n)]; w = w or (rad(arc) * (rx + rz) / 2 / n * 1.5); mt = (lambda k: {'s': lining, '*': k}) if lining else (lambda k: k)
        m.drape('chest', 'cape', y or q['sh'] - .2, rx, rz, ang, w, list(l), flare, [mt(mat), mt(mat), mt(hem)], thick, 1, gain, 0, grow); m.mid('chest', (0, (y or q['sh']) - .1, .6), (rx * 2 + 1, 1.3, rz * 1.6), mat)
    def bell(m, l=5., r=1.9, mat='robe', hem='hem', lining='dark', back=1.5):
        """A wide sleeve that hangs from the lower arm, longer at the back."""
        y = m.y; e = y['p'] - y['A'] * .43; wr = y['p'] - y['A'] * .78; a = y['armw']
        for q, s in S:
            X = y['X'] * s; f = 'fore' + q; m.mid(f, (X, (e + wr) / 2 - .4, .1), (a * 1.16, (e - wr) * .8, a * 1.2), mat); b = m.bone('sleeve' + q, f, (X, wr + l * .55, a * .2)); t = .5; L = l; z = a * .62
            m.box(b, (X - r, wr - L * .3, -z - .3), (2 * r, L * .85, t), {'s': lining, '*': hem}, (6, 0, 0)); m.box(b, (X - r, wr - L * .3 - back, z + .2), (2 * r, L * .85 + back, t), {'n': lining, '*': hem}, (-10, 0, 0))
            for k in (-1, 1): m.box(b, (X + r * k - t / 2, wr - L * .3 - back * .5, -z), (t, L * .85 + back * .5, 2 * z + .8), {'w' if k > 0 else 'e': lining, '*': hem}, (0, 0, -4 * k))
            m.hang(b, 3, 180, .9)
    def cuff(m, mat='trim', l=1.1, k=1.12):
        y = m.y; wr = y['p'] - y['A'] * .78; [m.mid('fore' + q, (y['X'] * s, wr + l * .5, 0), (y['armw'] * k, l, y['armw'] * k), mat) for q, s in S]
    def collar(m, h=1.6, mat='trim', open_=1.2, high=0., lining=None):
        """Two wings round the neck; high ones stand up behind the head."""
        y = m.y; k, t, w = 'chest', y['sh'], y['w']; mt = {'n': lining, '*': mat} if lining else mat
        m.mid(k, (0, t + h * .3 + high * .4, y['d'] * .34 + high * .2), (w * .9 + high * .5, h + high, .6), mt, (-12 - high * 3, 0, 0))
        for q, s in S: m.mid(k, (w * (.42 + high * .03) * s, t + h * .25 + high * .3, .2), (.6, h + high * .8, y['d'] * .62), mat, (0, 0, -(10 + high * 4) * s)); m.mid(k, ((open_ * .5 + w * .17) * s, t - h * .1, -y['D'] / 2 - .25), (w * .3, h, .6), mat, (12, 14 * s, 26 * s))
    def buttons(m, n=5, mat='metal', x=0., y0=None, y1=None, z=None, s=.6):
        y = m.y; a, b = y0 or y['sh'] - 2, y1 or y['wy'] + .5
        for i in range(n): t = i / max(1, n - 1); m.mid('chest', (x, a + (b - a) * t, (z or -y['D'] / 2) - .15 - y['belly'] * .85 * max(0, math.sin(min(1, t * 1.15) * 2.4))), (s, s, .4), mat)
    def belt(m, mat='leather', h=1.2, buckle='metal', k=1.06, dy=.4):
        y = m.y; m.mid('chest', (0, y['wy'] + dy, -y['belly'] * .32), (y['waist'] * k + .5, h, y['D'] * k + .5 + y['belly'] * .9), mat); buckle and m.mid('chest', (0, y['wy'] + dy, -y['D'] * k / 2 - .4 - y['belly'] * .8), (h * 1.2, h * 1.15, .4), buckle)
    def front(m, w, mat, y0=None, y1=None, out=.18, t=.4):
        """A flat strip on the chest: shirt front, waistcoat, jumper."""
        y = m.y; a, b = y0 if y0 is not None else y['wy'] - .6, y1 if y1 is not None else y['sh'] - .3; m.box('chest', (-w / 2, a, -y['D'] / 2 - out), (w, b - a, t), mat)
    def lapels(m, mat='trim', w=1.5, x=1.6, l=.75):
        y = m.y; r = y['sh'] - y['wy']
        for q, s in S: m.mid('chest', (x * s, y['sh'] - r * l / 2, -y['D'] / 2 - .35 - y['belly'] * .45), (w, r * l, .5), mat, (3 + y['belly'] * 3, 0, 10 * s))
    def tie(m, mat='tie', l=None, loose=0):
        y = m.y; l = l or (y['sh'] - y['wy']) * .72; z = -y['D'] / 2 - .5; m.mid('chest', (loose * .2, y['sh'] - .7 - loose * .5, z), (1.3, 1., .5), mat); m.mid('chest', (loose * .3, y['sh'] - .9 - l / 2, z + .05), (1.1, l, .35), mat, (0, 0, loose * 5)); m.mid('chest', (loose * .5, y['sh'] - .9 - l, z + .05), (1., 1., .34), mat, (0, 0, 45))
    def scarf(m, mat='scarf', l=8., both=False, fr='fringe', r=1.2):
        y = m.y; t = y['sh'] + .3; w = y['w'] * .96
        for i, (dy, k, a) in enumerate(((0, 1., 4), (1., .9, -5))): m.mid('neck', (0, t + dy, 0), (w * k + .9, r, y['d'] * k + .4), mat, (4, 3 * a, a))
        for i, s in enumerate((1, -1) if both else (1,)):
            b = m.bone(f'scarf{i}', 'chest', (1.8 * s, t, -y['D'] / 2 - .7)); m.box(b, (1.8 * s - 1.1, t - l * .55, -y['D'] / 2 - 1), (2.2, l * .6, .7), mat); m.hang(b, 3, 0, .5); e = m.bone(f'scarf{i}b', b, (1.8 * s, t - l * .55, -y['D'] / 2 - .7)); m.box(e, (1.8 * s - 1.1, t - l, -y['D'] / 2 - 1), (2.2, l * .47, .7), mat); m.hang(e, 3, 0, .7, 1); [m.box(e, (1.8 * s - 1.05 + k * .8, t - l - .9, -y['D'] / 2 - .8), (.5, 1, .4), mat) for k in range(3)]
    def shoulders(m, l=5, mat='robe', hem=None, n=9, flare=2.4, k=1.):
        """A short cape all round."""
        y = m.y; m.drape('chest', 'mantle', y['sh'] + .1, y['W'] * .4 * k, y['D'] * .42, [360 * (i + .5) / n for i in range(n)], TAU * (y['W'] * .5 * k + y['D'] * .5 + flare) / 2 / n * 1.1, [l], lambda a: 14 + 24 * abs(math.sin(rad(a))), [hem or mat], .6, 3, .25)

    # ---- hair
    def cap(m, v=.6, side=.5, back=.62, front_=.18, mat='hair', part=None, over=0., dome=None):
        """A close shell. side, back and front_: how far down the head, as a share of its height. part: x of a parting."""
        y = m.y; w, h, d, t = y['w'], y['h'], y['d'], y['H']; H = 'head'; dome or m.mid(H, (0, t + v * .1, .15), (w + v * 1.2, v + .9, d + v * 1.1), mat); m.dome(dome or mat, -.5 if dome else v); m.box(H, (-w / 2 - v * .6, t - h * back, d / 2 - .5), (w + v * 1.2, h * back + .3, v + .5), mat); m.box(H, (-w * .4, t - h * back * .8, d / 2 - .3), (w * .8, h * back * .8, v + .9), mat)
        for q, s in S: m.box(H, (w / 2 * s - (v if s < 0 else 0), t - h * side, -d * .28), (v, h * side + .2, d * .72), mat); m.box(H, (w / 2 * s - (v * .8 if s < 0 else 0), t - h * side * .62, -d / 2 - .1), (v * .8, h * side * .62, d * .3), mat)
        if front_:
            z = -d / 2 - v * .5 - over
            if part is None: m.box(H, (-w * .48, t - h * front_, z), (w * .96, h * front_ + .3, v + .2), mat)
            else:
                for s, x0, x1 in ((-1, -w * .52, part), (1, part, w * .52)): m.mid(H, ((x0 + x1) / 2, t - h * front_ * .35, z + .3), (abs(x1 - x0) + .5, h * front_ + .5, v + .3), mat, (0, 0, 10 * s))
    def dome(m, mat='hair', v=.6, dy=0.):
        """Rounds the crown off: two layers and slanted edges."""
        y = m.y; w, d, t = y['w'], y['d'], y['H'] + v * .5 + dy; H = 'head'; k = .8 if mat == 'skin' else 1.; m.mid(H, (0, t + .45 * k, .2), (w * .84, 1.1 * k, d * .82), mat); m.mid(H, (0, t + 1.1 * k, .3), (w * .64, 1.1 * k, d * .62), mat); m.mid(H, (0, t + 1.65 * k, .4), (w * .38, .7 * k, d * .38), mat)
        for s in (-1, 1): m.mid(H, ((w * .42 + v * .5) * s, t + .02, .2), (2.3, 1.3, d * .88), mat, (0, 0, 40 * s)); m.mid(H, (0, t + .02, .2 + (d * .42 + v * .45) * s), (w * .84, 1.3, 2.3), mat, (-40 * s, 0, 0))
    def lock(m, bone, a, b, w0, w1, mat='hair', n=2, flat=.8): m.limb(bone, a, b, (w0, w0 * flat), (w1, w1 * flat), mat, n, over=.5)
    def tufts(m, pts, l=2., w=1.9, mat='hair', bone='head', spread=.35, up=1.):
        """Locks that stand off the head; pts: (angle, height share, length)."""
        y = m.y; w_, d = y['w'] / 2, y['d'] / 2
        for a, k, q in pts:
            r = rad(a); e = math.sqrt(max(0, 1 - max(0, k - .7) ** 2 * 6)); p = np.array((-w_ * math.sin(r) * e, y['c'] + y['h'] * k, -d * math.cos(r) * e)); o = np.array((-math.sin(r), up, -math.cos(r))); o = o / np.linalg.norm(o); m.lock(bone, p, p + o * l * q, w, w * spread, mat)
    def mane(m, l=(6, 5), n=9, arc=230, w=2.6, y=None, lean=8, mat='hair', end=None, thick=1.1, gain=1., rx=None, rz=None, uneven=.3, grow=-.12, name='mane', bend=-4, mid=180):
        """Long hair in separate falling locks."""
        q = m.y; m.drape('head', name, y or q['H'] - q['h'] * .3, rx or q['w'] / 2 + .3, rz or q['d'] / 2 + .3, [mid - arc / 2 + arc * (i + .5) / n for i in range(n)], w, list(l), lean, [mat, end or mat], thick, 2, gain, bend, grow, uneven=uneven, alt=.35)
    def curls(m, pts, r=2.2, mat='hair', bone='head', jitter=28):
        for p in pts: s = r * m.rng.uniform(.82, 1.15); m.mid(bone, p, (s, s, s), mat, tuple(m.rng.uniform(-jitter, jitter, 3)))
    def cloud(m, n=40, r=2.4, out=.6, low=.35, face_=62, mat='hair', bone='head', jitter=30, stretch=1.):
        """Curls all over the head, the face left free."""
        y = m.y; g = math.pi * (3 - math.sqrt(5)); made = 0; i = 0
        while made < n and i < 6 * n:
            t = 1 - 2 * (i + .5) / (1.5 * n); i += 1
            if t < -1: break
            a = i * g; rr = math.sqrt(1 - t * t); x, z = rr * math.sin(a), rr * math.cos(a); yy = y['c'] + y['h'] * (.52 + .52 * t)
            if yy < y['c'] + y['h'] * low or (abs(math.degrees(math.atan2(x, -z))) < face_ and yy < y['c'] + y['h'] * .84): continue
            s = r * m.rng.uniform(.85, 1.2); m.mid(bone, (x * (y['w'] / 2 + out), yy + out * .5 * t, z * (y['d'] / 2 + out)), (s, s * stretch, s), mat, tuple(m.rng.uniform(-jitter, jitter, 3))); made += 1
    def bun(m, p, r=2.4, mat='hair'): m.mid('head', p, (r, r * .86, r * .8), mat); m.mid('head', p, (r * .9, r * .8, r * .9), mat, (0, 0, 45)); m.mid('head', p, (r * .8, r * .9, r * .8), mat, (45, 0, 0))
    def tail(m, at, l=(3, 3, 2.6), w=(2.4, 2, 1.4, .7), mat='hair', name='tail', out=18, gain=1.2, side=0.):
        p, a = 'head', np.array(at, float); d = np.array((math.sin(rad(side)), -math.cos(rad(out)), math.sin(rad(out))))
        for i, k in enumerate(l): b = m.bone(f'{name}{i}', p, a); e = a + d * k; m.limb(b, a, e, w[i], w[i + 1], mat, 1, over=.9); m.hang(b, 2, 180, gain, i); p, a = b, e; d = d * [1, 1, .55]; d = d / np.linalg.norm(d)
    def beard(m, l=(4, 4, 3), w=(6, 5, 3.4, 1.4), t=(2.2, 1.9, 1.5, .9), mat='beard', mous=True, side=True, y=None, z=None, whisk=1., sideh=.42):
        """Hangs from the jaw in links; moustache and side whiskers belong to the head."""
        q = m.y; H = 'head'; F = -q['d'] / 2; c, h = q['c'], q['h']; yy = (y if y is not None else c + h * .14); zz = (z if z is not None else F + .1); p = 'jaw'; m.mid('jaw', (0, c + h * .05, F + .7), (q['w'] * .8, h * .18, 2.2), mat)
        for i, k in enumerate(l):
            b = m.bone(f'beard{i}', p, (0, yy, zz)); a0, a1 = w[i], w[i + 1]; n = 3 if a0 > 3 else 2 if a0 > 1.8 else 1
            for j in range(n):
                f = (j - (n - 1) / 2); jw = (a0 + a1) / 2 / n * 1.35; o = .3 * (abs(f) < .4); m.mid(b, (f * (a0 + a1) / 2 / n * .98, yy - k / 2 + .3 * abs(f), zz - o - i * .1), (jw, k + .9 - .3 * abs(f), (t[i] + t[i + 1]) / 2), mat, (0, 0, f * math.degrees(math.atan2(a0 - a1, 2 * k)) * .8))
            m.hang(b, 4, 0, 1, i); p = b; yy -= k; zz -= .05
        if side: [m.box(H, (q['w'] / 2 * s - (.9 if s < 0 else 0) + .1 * s, c + h * .02, F + .3), (.8, h * sideh, q['d'] * .55), mat) for _, s in S]
        if mous: m.mous(whisk, mat)
    def mous(m, k=1., mat='beard', drop=16, w=1., h=1.): q = m.y; F = -q['d'] / 2; [m.mid('head', (q['w'] * .15 * k * s, q['c'] + q['h'] * .265, F - .3), (q['w'] * .32 * k * w, 1.05 * h, 1.), mat, (0, -8 * s, drop * s)) for _, s in S]; [m.mid('head', (q['w'] * .34 * k * s, q['c'] + q['h'] * .2 - k * .3, F - .1), (q['w'] * .17 * k, 1.5 * k * h, .8), mat, (0, -14 * s, drop * 1.6 * s)) for _, s in S]

    # ---- hats
    def hat(m, r=None, brim=3.4, tall=11., bend=(1.2, 2.2), n=5, mat='hat', band='band', droop=6., tilt=(-5, 0, 0), y=None, wave=5., under=None, tip=.7, belly=0.):
        """A real witch hat: eight brim leaves and a cone of octagons that leans over to a point. bend: how far the tip ends to the side and back."""
        q = m.y; r = r or max(q['w'], q['d']) / 2 + .5; y = y or q['H'] - q['h'] * .17; b = m.bone('hat', 'head', (0, y, .2), tilt); R = r + brim; z = .2
        for i in range(8): a = 45 * i; w = 2 * R * math.tan(rad(22.5)) * .97; e = R - r * .5; dr = droop + (wave if i % 4 == 0 else -wave if i % 4 == 2 else 0); m.box(b, (-w / 2, y - .25 + .05 * (i % 2), z - R), (w, .55, e), {'d': under or mat, '*': mat}, (-dr, a, 0), (0, y + .2, z))
        p = np.array((0, y, z)); par = b; made = 0
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n; r0 = r * (1 - t0) ** .92 + tip * .5; r1 = r * (1 - t1) ** .92 + tip * .4; rr = (r0 * .62 + r1 * .38) + belly * math.sin(math.pi * t0); h = tall / n; e = p + np.array((bend[0] * (t1 ** 2 - t0 ** 2), h, bend[1] * (t1 ** 2 - t0 ** 2))); d = e - p; rx, rz = math.degrees(math.atan2(d[2], d[1])), math.degrees(math.atan2(d[0], d[1]))
            if k in (n // 2, n - 1) and n > 3: made += 1; par = m.bone(f'hat{made}', par, p); m.hang(par, 5, 180, .5 + .4 * made, made)
            mid = (p + e) / 2
            for a in (0, 45): s = 2 * rr * .94; m.mid(par, mid, (s, h + .5, s), mat, (-rx, a, rz) if a == 0 else (-rx, a, rz))
            if k == 0 and band: [m.mid(b, (0, y + .75, z), (2 * r0 * .97, 1.3, 2 * r0 * .97), band, (0, a, 0)) for a in (0, 45)]
            p = e
        m.mid(par, p + np.array((bend[0] * .08, .5, bend[1] * .1)), (tip, 1.5, tip), mat, (-rx, 20, rz)); m.meta['tall'] = max(m.meta.get('tall', 0), y + tall + 1)
        return b

    # ---- glasses, props
    def glasses(m, kind='round', mat='metal', eyey=.5, apart=.235, r=1.25, low=0.):
        q = m.y; F = -q['d'] / 2 - .55; y = q['c'] + q['h'] * eyey - low; H = 'head'
        for _, s in S:
            x = q['w'] * apart * s
            if kind == 'round': [m.mid(H, (x + dx, y + dy, F), sz, mat, (0, 0, rz)) for dx, dy, sz, rz in ((0, r, (r * 1.3, .3, .3), 0), (0, -r, (r * 1.3, .3, .3), 0), (r, 0, (.3, r * 1.3, .3), 0), (-r, 0, (.3, r * 1.3, .3), 0), (r * .75, r * .75, (r * .8, .3, .3), 45), (-r * .75, r * .75, (r * .8, .3, .3), -45), (r * .75, -r * .75, (r * .8, .3, .3), -45), (-r * .75, -r * .75, (r * .8, .3, .3), 45))]
            elif kind == 'square': [m.mid(H, (x + dx, y + dy, F), sz, mat) for dx, dy, sz in ((0, r, (r * 2.2, .3, .3)), (0, -r, (r * 2.2, .3, .3)), (r, 0, (.3, r * 2.2, .3)), (-r, 0, (.3, r * 2.2, .3)))]
            elif kind == 'half': [m.mid(H, (x + dx, y + dy, F - .5), sz, mat, (0, 0, rz)) for dx, dy, sz, rz in ((0, 0, (r * 2.4, .32, .32), 0), (0, -r, (r * 1.2, .32, .32), 0), (r * .85, -r * .55, (.32, r * 1.1, .32), 38), (-r * .85, -r * .55, (.32, r * 1.1, .32), -38))]
            m.box(H, ((q['w'] / 2 + .15) * s - .15, y + r * .4 * (kind != 'half'), F), (.3, .3, q['d'] * .55 + .5), mat)
        m.mid(H, (0, y + (r * .3 if kind != 'half' else 0), F - (.5 if kind == 'half' else 0)), (q['w'] * apart * 2 - r * 1.7, .3, .3), mat)
    def wand(m, q='_r', mat='wood', l=9.):
        b = m.bone('wand' + q, 'hold' + q, m.palm(q)); x, y, z = m.palm(q)
        for i in range(4): w = .95 - .19 * i; m.mid(b, (x, y, z + 1.4 - i * l / 3.7), (w, w, l / 3.7 + .2), mat, (0, 0, 22 * i))
        m.mid(b, (x, y, z + .4), (1.2, 1.2, .5), mat, (0, 0, 45))
    def prop(m, q='_r', turn=None, up=None):
        """turn: how it lies in the hand. up: instead, how it stands in the world while the arms are in their usual pose."""
        if turn is None: m.up = getattr(m, 'up', {}) | {'prop' + q: up or (0, 0, 0)}
        return m.bone('prop' + q, 'hold' + q, m.palm(q), turn or (0, 0, 0)), m.palm(q)
    def upright(m):
        import geo
        G = lambda r: geo._R(rad(-r[0]), rad(-r[1]), rad(r[2]))
        for b, want in getattr(m, 'up', {}).items():
            chain, p = [], m.bones[b]['parent']
            while p: chain.insert(0, p); p = m.bones[p]['parent']
            T = np.eye(3); s = -1 if b.endswith('r') else 1
            for n in chain: h = m.meta.get('hold', {}).get(n, (0, 0, 0)); T = T @ G([u + v for u, v in zip(m.bones[n]['rotation'], h if not isinstance(h, (int, float)) else (0, 0, -h * s))])
            r = T.T @ G(want); ry = math.asin(max(-1, min(1, -r[2, 0]))); rx = math.atan2(r[2, 1], r[2, 2]); rz = math.atan2(r[1, 0], r[0, 0]); m.meta['hold'][b] = tuple(round(math.degrees(v), 1) for v in (-rx, -ry, rz))
    def pose(m, **k): """How the arms are held when nothing else is going on: arm_r=(x, y, z), fore_r=(..), fing_r=curl"""; m.meta.setdefault('hold', {}).update(k)
    def finish(m, ghost=False):
        """Measures the game needs, then paint."""
        y = m.y; ('hold_r' in y) and (m.wand('_r'), m.upright())
        m.meta['shine'] = [[b, i] for b in m.order for i, c in enumerate(m.bones[b]['cubes']) for j in m.jobs if j[1] is c and all(m.mats[k] and m.mats[k].glow > .5 for k in j[2].values())]
        m.meta |= {'scale': round(m.sc, 4), 'crown': round(y['H'], 2), 'hip': round(y['hip'], 2), 'chin': round(y['c'], 2), 'thick': round(y['D'] / 2 + .6, 2), 'soft': m.soft}; return m
    def robe_over(m, mat='over', open_=30, flare=3., low=1.4, l1=.5, n=8, lining=None, hem=None):
        """A second, open robe over the first one."""
        q = m.y; y0 = q['wy'] + 1.2; L = y0 - low; rx, rz = q['waist'] / 2 + .5, q['D'] * .5 + .5; ang = [open_ + (360 - 2 * open_) * (i + .5) / n for i in range(n)]; per = TAU * (rx + rz + 2 * flare) / 2 * (1 - open_ / 180); w = per / n; mt = {'s': lining, '*': mat} if lining else mat; m.drape('skirt', 'over', y0, rx, rz, ang, w * .82, [L * l1, L * (1 - l1)], math.degrees(math.atan2(flare, L)), [mt, hem or mt], .7, 0, 1.1, 0, .22)
    # ---- things in the hand, given by the point they are held at
    def lantern(m, b, x, y, z, big=1.):
        k = big; t = m.bone(b + 'l', b, (x, y, z)); m.hang(t, 3, 0, 1); M = lambda c, s, mt, r=None: m.mid(t, (x + c[0] * k, y + c[1] * k, z + c[2] * k), [v * k for v in s], mt, r); M((0, -.6, 0), (2.6, .35, .35), 'iron'); [M((1.2 * s, -1.4, 0), (.35, 1.8, .35), 'iron') for s in (-1, 1)]; M((0, -2.5, 0), (2, .8, 2), 'iron', (0, 45, 0)); M((0, -3.2, 0), (3.2, .5, 3.2), 'iron'); M((0, -5, 0), (1.5, 2.4, 1.5), 'glow'); [M((1.3 * i, -5, 1.3 * j), (.4, 3.4, .4), 'iron') for i in (-1, 1) for j in (-1, 1)]; M((0, -6.8, 0), (3.2, .6, 3.2), 'iron')
    def potted(m, b, x, y, z, k=1.):
        M = lambda c, s, mt, r=None: m.mid(b, (x + c[0] * k, y + c[1] * k, z + c[2] * k), [v * k for v in s], mt, r); M((0, 0, 0), (3, 2.8, 3), 'pot'); M((0, 1.5, 0), (3.6, .9, 3.6), 'pot'); M((0, 1.9, 0), (3, .4, 3), 'soil'); [M((1.2 * math.sin(a), 3.6, 1.2 * math.cos(a)), (1.2, 3.6, .4), 'leaf', (math.cos(a) * -26, math.degrees(a), 0)) for a in (0, 1.25, 2.5, 3.75, 5)]; M((0, 4.4, 0), (.5, 4, .5), 'leaf'); M((0, 6.6, 0), (1.7, 1.4, 1.7), 'bloom', (0, 45, 0)); M((0, 6.7, 0), (.8, 1.9, .8), 'metal')
    def broom(m, b, x, y, z, l=26, wood='wood', twig='wood', at=.6):
        a = z - l * at; m.limb(b, (x, y, a), (x, y, a + l * .72), .8, .95, wood, 3); e = a + l * .7; m.mid(b, (x, y, e), (1.5, 1.5, 1.2), 'metal', (0, 0, 45)); [m.mid(b, (x + .75 * math.cos(q), y + .75 * math.sin(q), e + l * .16), (1.1, 1.1, l * .3), twig, (-5 * math.sin(q), 5 * math.cos(q), 20)) for q in np.linspace(0, TAU, 7)[:-1]]; m.mid(b, (x, y, e + l * .32), (1.6, 1.6, l * .08), twig, (0, 0, 45))
    def book(m, b, x, y, z, mat='leather', s=(1.4, 5.4, 4.4), rot=None): m.mid(b, (x, y, z), s, mat, rot); m.mid(b, (x, y, z - .25), (s[0] * .66, s[1] - .5, s[2]), 'paper', rot)
    def letter(m, ch, mat='gold', x=0., y=None, k=.75):
        q = m.y; y = y or (q['sh'] + q['wy']) / 2 - .3; G = {'F': ('111', '100', '110', '100', '100'), 'G': ('111', '100', '101', '101', '111')}[ch]
        for j, r in enumerate(G):
            for i, c in enumerate(r):
                if c == '1': m.mid('chest', (x - (i - 1) * k * 1.05, y + (2 - j) * k * 1.05, -q['D'] / 2 - .45), (k * 1.08, k * 1.08, .35), mat)
    # ---- school clothes
    def school(m, skirt=False, open_=26, low=5.2, robe='robe', hem='robehem', lining='lining', jumper='jumper', tie=True, loose=0, flare=2., belt=False):
        """Open black robe with the house colour inside, jumper, shirt, tie."""
        y = m.y; m.front(y['waist'] * .74, jumper, y1=y['sh'] - 1.4, out=.22); m.front(2.3, 'shirt', y['sh'] - 2.8, out=.34); tie and m.tie('tie', 3., loose); m.collar(1.3, 'shirt', 1.)
        m.box('chest', (-y['W'] * .52, y['wy'] - .6, y['D'] * .1), (y['W'] * 1.04, y['sh'] - y['wy'] + .1, y['D'] * .5), robe)
        for q, s in S: m.box('chest', (y['W'] * .42 * s - 1, y['wy'] - .6, -y['D'] / 2 - .45), (2, y['sh'] - y['wy'] - .7, y['D'] * .9), robe); m.mid('chest', (y['W'] * .28 * s, (y['sh'] + y['wy']) / 2 - .3, -y['D'] / 2 - .55), (.9, (y['sh'] - y['wy']) * .95, .5), lining, (0, 0, 9 * s))
        m.robe(flare=flare, n=9, l1=.5, low=low, open_=open_, lining=lining, mat=robe, hem=hem, rx=y['waist'] / 2 + .3, rz=y['D'] / 2 + .3); m.cuff(lining, .7, 1.08); m.mid('chest', (y['W'] * .33, y['sh'] - 2.7, -y['D'] / 2 - .75), (1.3, 1.5, .35), 'tie'); m.mid('chest', (y['W'] * .33, y['sh'] - 2.6, -y['D'] / 2 - .95), (.6, .7, .3), 'gold')
        if skirt: m.pleats()
    def pleats(m, mat='pleat', low=None, n=8, flare=1.6):
        y = m.y; b = m.bones.get('skirt') and 'skirt' or m.bone('skirt', 'body', (0, y['hip'], 0)); L = y['hip'] * .52; m.meta['tube'] = 1; m.drape(b, 'pleat', y['wy'] + .3, y['waist'] / 2 - .3, y['D'] / 2 - .3, [360 * i / n for i in range(n)], 3.2 * y['waist'] / 6.4, [L * .5, L * .5], math.degrees(math.atan2(flare, L)), [mat], .6, 0, .8)
    # ---- heads of hair by name, for everybody who has no function of their own
    def hairdo(m, cut, acc='trim'):
        y = m.y; c, h, H, w = y['c'], y['h'], y['H'], y['w']; T = m.tufts
        if cut == 'short': m.cap(.55, .45, .6, .17); T([(a, .97, .7) for a in (15, -20, 50, -55, 160, -150)], 1.5, 2., spread=.6, up=.3)
        elif cut == 'neat': m.cap(.5, .46, .62, .17, part=1.3); m.mid('head', (-1.4, H + .75, -1.8), (3.8, 1.1, 3.4), 'hair', (12, 0, -9))
        elif cut == 'round': m.cap(.85, .56, .66, .3); T([(a, .5, .5) for a in range(70, 300, 28)], 1.4, 2.2, spread=.7, up=-1)
        elif cut == 'messy': m.cap(.6, .5, .64, .16); T([(a, .98, 1 + .3 * ((i * 5) % 3 - 1)) for i, a in enumerate(range(0, 360, 36))] + [(a, .78, .8) for a in (50, -50, 85, -85, 125, -125, 160, -165)] + [(10, 1.04, 1.1), (190, 1.06, 1.1), (100, 1.05, .9)] + [(a, .5, .6) for a in (130, 160, 190, 220)], 2.4, 2.2, spread=.35, up=.45)
        elif cut == 'spiky': m.cap(.5, .42, .58, .14); T([(a, 1, 1.1) for a in range(0, 360, 40)] + [(a, 1.05, 1.2) for a in (20, 140, 260)] + [(a, .8, .7) for a in (110, 150, 190, 230)], 2.6, 1.8, spread=.2, up=1.3)
        elif cut == 'bun': m.cap(.6, .5, .66, .2, part=-.8); m.bun((.3, H + 1.2, 2.2), 3.3); T([(75, .5, .8), (-75, .5, .9), (150, .35, .8), (-160, .35, .8), (170, 1.2, .7), (-120, 1.15, .7)], 1.7, 1.2, spread=.3, up=-.4)
        elif cut == 'lowbun': m.cap(.5, .52, .7, .2, part=0.); m.bun((0, c + 2.4, y['d'] / 2 + 1.6), 3.2)
        elif cut == 'tied': m.cap(.5, .5, .62, .17, part=.6); m.mid('head', (0, c + h * .72, y['d'] / 2 + 1.2), (2.2, 2, 1.2), acc); m.tail((0, c + h * .72, y['d'] / 2 + 1.6), (3.4, 3.4, 2.6), (2.6, 2.7, 2, .8), out=24)
        elif cut == 'long': m.cap(.6, .6, .8, .19, part=.7); m.mane((5.4, 4.8), n=9, arc=236, w=2.5, lean=6, uneven=.25, gain=.8)
        elif cut == 'curtain': m.cap(.6, .55, .8, .15, part=0.); m.mane((4.4, 3), n=10, arc=278, w=2.1, lean=4, uneven=.12, gain=.6, thick=1.)
        elif cut == 'bob': m.cap(.8, .62, .74, .3); m.mane((4.6,), n=9, arc=250, w=2.6, lean=9, uneven=.06, gain=.4, thick=1.2, y=c + h * .62)
        elif cut == 'locks': m.cap(.6, .4, .55, .12); m.mane((4.6, 3.8), n=13, arc=262, w=1.25, lean=9, uneven=.4, gain=1., thick=1.2, grow=0, y=H - .6); m.mane((3.6,), n=7, arc=200, w=1.25, lean=20, uneven=.3, gain=1., thick=1.2, y=H + .5, rx=w * .36, rz=w * .36, name='upper')
        elif cut == 'curls': m.cap(.6, .5, .66, .1); m.cloud(40, 2.5, .8, .3, 66)
        elif cut == 'afro': m.cap(.8, .5, .66, .1); m.cloud(46, 3.1, 1.5, .34, 64, stretch=.95)
        elif cut == 'plaits':
            m.cap(.55, .52, .66, .2, part=0.)
            for q, s in S: m.mid('head', ((w / 2 + 1) * s, c + h * .4, .8), (1.7, 1.5, 1.7), acc); m.tail(((w / 2 + 1.2) * s, c + h * .32, .8), (2.4, 2.4, 2.2), (2.1, 2, 1.6, .7), name='plait' + q, out=6, side=8 * s)
        elif cut == 'thin': m.cap(.4, .44, .6, 0, dome='skin'); T([(a, .42, .7) for a in (85, -85, 120, -120, 155, -155, 180)], 1.4, 1.9, spread=.6, up=-.6); [m.lock('head', (x, H + .5, -2.4), (x * 1.5 + .3, H + .2, 2.4), .8, .5, n=1) for x in (-1.4, 0, 1.4)]
        elif cut == 'wild': m.cap(.8, .5, .7, .1); m.cloud(52, 2.4, 1.3, .22, 62, jitter=40); T([(a, k, 1.2) for a in range(70, 300, 26) for k in (.45, .8)] + [(a, 1, 1.2) for a in range(0, 360, 45)], 3., 2., spread=.3, up=.5)
        elif cut == 'bald': m.dome('skin', 0)
