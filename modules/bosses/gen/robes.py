"""The Dementor. Robes are rings of narrow panels, each with a knee, so that they can stream and settle."""
import math, sys
from forms import *
from forms import ring as hoop

BLACK = '08090c 0f1115 171a1f 20242a 2b3036 3a4047'
GREEN = '070b0a 0d1412 141f1b 1d2b26 283a33 374c43'
PALE = '6d6468 8f8584 b0a69f c8c0b4 d9d6cc ebe9e1'
BONE = '4f463a 77694f a08f6c c2b28b ddd0ad efe7cd'
def folds(freq, deep=.2, seed=1):
    def f(c): return deep * np.sin(c.x * freq + 1.2 * np.sin(c.y * .13 + seed) + 3 * noise(c.P, (5, 22, 5), seed)) + .14 * (fbm(c.P, (3, 9, 3), seed + 3) - .5) - .05 * c.v
    return f
def torn(freq, deep, seed, start=.6, keep=.3):
    g = folds(freq, deep, seed)
    def f(c):
        q = np.stack([c.x, c.x * 0, c.x * 0 + c.P[:, 0].mean() * 3], 1); edge = c.v > start + (1 - start) * 1.15 * noise(q, 1.6, seed); hole = (noise(c.P, (2, 5, 2), seed + 9) > .8) & (c.v > keep); return g(c) - .05 * c.v, np.where(edge | hole, 0, 1)
    return f
def skin(c): return .16 * (fbm(c.P, (3, 4, 3), 2) - .5) + np.where(noise(c.P, (1.2, 5, 1.2), 5) > .83, -.1, 0)

def ring(m, parent, y, rx, rz, n, w, l1, l2, lean, mat, mat2, name='robe', turn=0, bend=0, y2=None):
    """n panels around the body at height y; bones <name>0..n-1 and their knees <name>0b... x of the bone rotation swings the panel outwards when negative."""
    for i in range(n):
        a = turn + 360 * i / n; ra = math.radians(a); px, pz = -rx * math.sin(ra), -rz * math.cos(ra); b = m.bone(f'{name}{i}', parent, (px, y, pz), (-lean, a, 0)); jw = w + (.6 if i % 2 else 0)
        m.box(b, (px - jw / 2, y - l1, pz - .5 - .3 * (i % 2)), (jw, l1 + .6, 1), mat); k = m.bone(f'{name}{i}b', b, (px, y - l1, pz), (bend, 0, 0)); ll = l2 + (i * 7 % 5 - 2) * .5
        m.box(k, (px - jw / 2 - .4, y - l1 - ll, pz - .5 - .3 * (i % 2)), (jw + .8, ll + .4, 0 if 'torn' in mat2 else 1), mat2, faces='ns' if 'torn' in mat2 else 'nsewd')

def dementor():
    ASH = '040507 07090c 0b0e12 10141a 161b22 1e262e 2c3843 4e6070'
    rim = lambda f: (lambda c: (lambda r: (r[0] + .20 * (c.u * c.w < .9) * (noise(c.P, (2, 5, 2), 51) > .55), *r[1:]) if isinstance(r, tuple) else r + .20 * (c.u * c.w < .9) * (noise(c.P, (2, 5, 2), 51) > .55))(f(c)))
    M = {'robe': Mat(ASH, folds(1.0, .22, 3)), 'cowl': Mat(ASH, rim(folds(.7, .10, 8))), 'rag': Mat(ASH, rim(torn(1.3, .18, 24, .25, .2))), 'torn': Mat(ASH, torn(1.0, .24, 4, .45, .25)), 'torn2': Mat(ASH, torn(1.2, .2, 14, .2, .1)), 'void': Mat('010102 020204', lambda c: 0, ao=0, light=0), 'skin': Mat('1b2328 2c383f 41505a 5a6b76 788b96 9db0ba c2d0d6', lambda c: .24 * (fbm(c.P, (1.6, 3, 1.6), 2) - .5) - np.where(noise(c.P, 1.3, 7) > .78, .16, 0)),
         'lip': Mat('050607 0c1013 161d21 242e34 37454d 52646d', lambda c: .2 * np.sin(c.P[:, 0] * 5 + c.P[:, 1] * 4) + .1 * (c.P[:, 1] > 37))}
    m = Sculpt('dementor', (512, 256), M); m.bone('root', None, (0, 0, 0)); body = m.bone('body', 'root', (0, 26, 0)); tube(m, body, [(0, 5, .4), (0, 14, .2), (0, 21, 0), (0, 28, 0)], [3.6, 5.4, 6.4, 7.6], 'robe', flat=.72)
    ring(m, body, 25, 3.8, 2.6, 12, 3.2, 11, 13, 7, 'robe', 'torn', bend=4); ring(m, body, 15, 2.6, 1.8, 8, 3, 7, 12, 3, 'torn', 'torn2', 'tail', 20, 6)
    chest = m.bone('chest', body, (0, 26, 0)); tube(m, chest, [(0, 25, 0), (0, 30, -.4), (0, 34, -.4), (0, 36.4, -.6)], [8.4, 9.6, 10.4, 7], 'robe', flat=.62)
    for s in (-1, 1): [m.mid(chest, (x * s, y, .2), (4.2, 3.2, w), 'robe', (0, 0, -r * s)) for x, y, w, r in ((3.6, 35, 5.6, 16), (6, 33.6, 5.2, 34), (7.3, 31.6, 4.4, 62))]
    ring(m, chest, 35, 4.2, 2.9, 9, 3.6, 7, 8, 14, 'robe', 'torn', 'cowl', 20, 2)
    head = m.bone('head', chest, (0, 35, -1.4)); tube(m, head, [(0, 34.4, -1.2), (0, 37.6, -1.6), (0, 41, -1.2)], [5.6, 6, 4.4], 'void', sides=8)
    # the cowl: strips of cloth from a point behind the head over the brow and down, one over the other; it sags, and its ends are rags
    peak = V(.4, 46.6, 2.6)
    for k, i in enumerate((7, 0, 14, 1, 13, 2, 12, 3, 11, 4, 10, 5, 9, 6, 8)):
        a = math.radians(-168 + 24 * i); sx, cz = math.sin(a), math.cos(a); front = max(0, cz); brow = front > .75; r1 = 3.7 + .25 * (i % 2); j_ = (.5, -.3, .2, -.5, .35)[i % 5]
        P = [peak + (sx * .5, 0, -cz * .5), V(.2 + sx * 2.3, 44.2 + .2 * j_, .5 - cz * 2.6), V(sx * r1, 41.6 + .3 * j_, -.9 - cz * (3.9 + 1.5 * front)), V(sx * (r1 + .7), (39.9 + .5 * j_) if brow else 37.6, -1.2 - cz * (4.2 + 2.3 * front)), V(sx * (r1 + 1.1), 33.6 + j_, -1.0 - cz * (4.2 + 2.0 * front))]
        for j in range(3 if brow else 4):
            o = unit((sx, (.9, .7, .2, .02)[j], -cz)); w = (1.5, 2.3, 2.6, 2.7)[j]; bar(m, head, P[j], P[j + 1], (w, .55 + .06 * (k % 3)), 'cowl', up=o, over=.35)
        e = P[3] if brow else P[4]; l = 1.9 if brow else 4.6; i in (6, 7, 9) or put(m, head, e + (0, -l / 2 + .5, 0), (2.5, l, 0), 'torn2' if brow else 'rag', frame((sx * -.12, 1, cz * .12), (sx, 0, -cz)))
    tip = [peak + (0, -1.6, -.8), peak + (.3, -.1, 1.6), peak + (.8, -1.6, 3.8), peak + (1.1, -4.4, 5.0)]; tube(m, head, tip, [3.6, 3.0, 2.0, .7], 'cowl', up=(0, 1, 0), sides=6)
    # no face: only a mouth, a hole with a puckered rim
    c = V(0, 36.9, -4.75)
    for i in range(11): a = 2 * math.pi * i / 11; o = V(math.cos(a), math.sin(a) * 1.12, 0); bar(m, head, c + o * 1.15 + (0, 0, -.1), c + o * (2.35 + .25 * (i % 2)) + (0, 0, .9), (.95, .8), 'lip', up=(0, 0, -1), over=.12)
    put(m, head, c + (0, 0, .45), (2.6, 2.8, .5), 'void', frame((0, 1, 0))); [bar(m, head, c + (x, s * 1.5, .1), c + (x * .8, s * .75, .5), .3, 'skin') for s in (-1, 1) for x in (-.5, .1, .6)]
    for q, s in (('_r', -1), ('_l', 1)):
        X = 6.2 * s; a = m.bone('arm' + q, chest, (6 * s, 33, 0)); tube(m, a, [(X, 34, 0), (X, 28, 0), (X, 22.4, 0)], [4.4, 3.8, 3.4], 'robe', sides=6); f = m.bone('fore' + q, a, (X, 22.6, 0)); tube(m, f, [(X, 23, 0), (X, 17, .1), (X, 11.4, 0)], [1.9, 1.5, 1.2], 'skin', sides=6); tube(m, f, [(X, 23.4, 0), (X, 19.5, 0), (X, 16, 0)], [3.4, 4.2, 5.2], 'robe', sides=6)
        sl = m.bone('sleeve' + q, f, (X, 17, .8)); [m.mid(sl, (X + 2.3 * math.sin(t), 13 - 1.2 * (k % 2) - (1.6 if math.cos(t) < 0 else 0), -2.3 * math.cos(t)), (2.9, 8.6, 0), 'torn', (-7, math.degrees(-t), 0)) for k, t in enumerate(2 * math.pi * k / 6 for k in range(6))]
        h = m.bone('hand' + q, f, (X, 11.6, 0)); m.mid(h, (X, 10.2, 0), (1.3, 3.2, 2.7), 'skin')
        for k in range(4):
            g = m.bone(f'claw{k}' + q, h, (X, 9, -1.2 + k * .8)); z = -1.2 + k * .8; l = (.94, 1.06, 1, .86)[k]; bar(m, g, (X, 9.1, z), (X + .2 * s, 9 - 2.8 * l, z * 1.15), .66, 'skin'); put(m, g, (X + .2 * s, 9 - 2.8 * l, z * 1.15), (.85, .7, .8), 'skin', frame((0, 1, 0))); g2 = m.bone(f'claw{k}b' + q, g, (X + .2 * s, 9 - 2.8 * l, z * 1.15)); bar(m, g2, (X + .2 * s, 9 - 2.8 * l, z * 1.15), (X - .2 * s, 9 - 5.4 * l, z * 1.3), .52, 'skin'); bar(m, g2, (X - .2 * s, 9 - 5.3 * l, z * 1.3), (X - .9 * s, 9 - 7.2 * l, z * 1.3), .3, 'void')
        bar(m, h, (X, 10.6, -1.3), (X - .6 * s, 8, -2.9), .6, 'skin'); bar(m, h, (X - .6 * s, 8, -2.9), (X - 1.1 * s, 6, -2.8), .42, 'skin')
    return m.bake((6, 5, 1.4))
Z = (0, 0, 0)
def key(*k): return dict(rot=[(t, v, *e) for t, v, *e in k])
def cast(L, wind, hit, up=(-150, 0, 10), out=(-52, 0, 0), side=0, elbow=-50):
    """The wand arm: raised until `wind`, thrown forward at `hit`, back by L."""
    return {'arm_r': key((0, Z), (wind, up, 'easeOutCubic'), (hit, out, 'easeInExpo'), (hit + .25, out), (L, Z)), 'fore_r': key((0, Z), (wind, (elbow, 0, 0), 'easeOutCubic'), (hit, (28, 0, 0), 'easeInExpo'), (hit + .25, (28, 0, 0)), (L, Z)), 'wand': key((0, Z), (wind, (-10, 0, 0)), (hit, (34, 0, 0), 'easeInExpo'), (hit + .25, (34, 0, 0)), (L, Z)), 'chest': key((0, Z), (wind, (-7, -14 + side, 0), 'easeOutCubic'), (hit, (9, 16 + side, 0), 'easeInExpo'), (L, Z)), 'head': key((0, Z), (wind, (4, 12, 0)), (hit, (-6, -12, 0)), (L, Z)), 'arm_l': key((0, Z), (wind, (-24, 0, -26), 'easeOutCubic'), (hit, (28, 0, -20)), (L, Z))}
def wizard_anims(name, robe, float_=0, rest=None):
    a = Anim(rest); C = lambda L, amp, base=0: cloth(L, robe, amp, base); hover = lambda L, h=.7: {'root': dict(pos=[(0, (0, float_, 0)), (L / 2, (0, float_ + h, 0)), (L, (0, float_, 0))])} if float_ else {}
    a.loop('idle', 4, {**C(4, 3.5), **hover(4), 'chest': key((0, Z), (2, (-2, 0, 0)), (4, Z)), 'head': key((0, (0, -3, 0)), (2, (2, 3, 4)), (4, (0, -3, 0))), 'arm_l': key((0, Z), (2, (-3, 0, -3)), (4, Z)), 'arm_r': key((0, Z), (2, (-4, 0, 2)), (4, Z)), 'sleeve_l': key((0, Z), (2, (5, 0, 0)), (4, Z)), 'sleeve_r': key((0, Z), (2, (5, 0, 0)), (4, Z))})
    a.loop('walk', 1.2, {**C(1.2, 6, -4), **hover(1.2, .4), 'chest': key((0, (5, 3, 0)), (.6, (5, -3, 0)), (1.2, (5, 3, 0))), 'arm_l': key((0, (12, 0, -4)), (.6, (-10, 0, -4)), (1.2, (12, 0, -4))), 'arm_r': key((0, (-14, 0, 3)), (.6, (-6, 0, 3)), (1.2, (-14, 0, 3))), **{b + q: key((0, (22 * s, 0, 0)), (.6, (-22 * s, 0, 0)), (1.2, (22 * s, 0, 0))) for b in ('leg',) for q, s in (('_r', 1), ('_l', -1)) if name.startswith('death')}})
    for n, L, w, h, up, side, el in (('cast', 1.3, .75, .85, (-140, 0, 12), 0, -56), ('cast2', 1.3, .75, .85, (-60, 60, 30), 30, -70), ('heavy', 1.9, 1.2, 1.3, (-172, 0, 6), 0, -30), ('quick', .8, .35, .42, (-110, 24, 10), 0, -60)): a.once(n, L, {**cast(L, w, h, up, side=side, elbow=el), **C(L, 7, -5)})
    a.once('pain', .7, {'chest': key((0, Z), (.12, (-14, 12, 0), 'easeOutCubic'), (.7, Z)), 'head': key((0, Z), (.12, (-18, -16, 8), 'easeOutCubic'), (.7, Z)), 'arm_l': key((0, Z), (.12, (-30, 0, -40), 'easeOutCubic'), (.7, Z)), **C(.7, 8, -8)})
    a.loop('stagger', 1, {'chest': key((0, (24, 0, 5)), (.5, (28, 0, -5)), (1, (24, 0, 5))), 'head': key((0, (14, 0, -8)), (.5, (20, 0, 8)), (1, (14, 0, -8))), 'arm_r': key((0, (-10, 0, 14)), (.5, (-16, 0, 20)), (1, (-10, 0, 14))), 'arm_l': key((0, (-56, 0, 24)), (1, (-56, 0, 24))), 'fore_l': key((0, (-70, 0, 0)), (1, (-70, 0, 0))), **C(1, 4)})
    return a, C, hover
def dementor_anims():
    robe = [f'robe{i}' for i in range(12)]; tail = [f'tail{i}' for i in range(8)]; cowl = [f'cowl{i}' for i in range(9)]; a = Anim({'arm_r': (-28, 0, 8), 'arm_l': (-28, 0, -8), 'fore_r': (-44, 0, 0), 'fore_l': (-44, 0, 0), 'hand_r': (30, 0, 0), 'hand_l': (30, 0, 0), 'head': (12, 0, 0), 'body': (6, 0, 0)})
    C = lambda L, amp, base: {**cloth(L, robe, amp, base), **cloth(L, tail, amp * 1.4, base * 1.3, seed=.3), **cloth(L, cowl, amp * .6, base * .4, seed=.6)}; claws = lambda L, c, deep=12: {f'claw{k}{b}{q}': key((0, (0, 0, 0)), (L * (.10 + .14 * k), (0, 0, 0)), (L * (.32 + .14 * k), (0, 0, s * (deep + (deep * .6 if b else 0))), 'easeInOutSine'), (L * (.52 + .14 * k) if k < 3 else L * .95, (0, 0, s * deep * .5)), (L, (0, 0, 0))) for k in range(4) for b in ('', 'b') for q, s in (('_r', 1), ('_l', -1))}; H = lambda L, h: {'root': dict(pos=[(0, (0, 5, 0)), (L / 2, (0, 5 + h, 0)), (L, (0, 5, 0))])}
    a.loop('idle', 4, {**C(4, 7, -5), **claws(4, 0), **H(4, 2.5), 'head': key((0, (0, -10, 0)), (2, (4, 10, 6)), (4, (0, -10, 0))), 'body': key((0, Z), (2, (3, 0, 0)), (4, Z)), 'arm_r': key((0, Z), (2, (-8, 0, 3)), (4, Z)), 'arm_l': key((0, (-8, 0, -3)), (2, Z), (4, (-8, 0, -3)))})
    # glide: leaning into it, cloth streaming behind
    st = lambda names, b: {n: key((0, (b(i), 0, 0)), (.5, (b(i) - 9, 0, 0)), (1, (b(i), 0, 0))) for i, n in enumerate(names)}; back = lambda n, f, r: (lambda i: f + (r - f) * (1 - math.cos(2 * math.pi * i / n)) / 2)
    a.loop('walk', 1, {**H(1, 1.5), **st(robe, back(12, 14, -44)), **st(tail, back(8, 20, -58)), **st(cowl, back(9, 4, -30)), 'body': key((0, (26, 0, 0)), (.5, (29, 0, 0)), (1, (26, 0, 0))), 'head': key((0, (-26, 0, 0)), (1, (-26, 0, 0))), 'arm_r': key((0, (-40, 0, 6)), (.5, (-46, 0, 2)), (1, (-40, 0, 6))), 'arm_l': key((0, (-44, 0, -4)), (.5, (-38, 0, -8)), (1, (-44, 0, -4)))})
    a.loop('drain', 1.6, {**C(1.6, 10, -16), **claws(1.6, -20, 34), **H(1.6, 1), 'body': key((0, (18, 0, 0)), (.8, (22, 0, 0)), (1.6, (18, 0, 0))), 'head': key((0, (-14, -6, 0)), (.4, (-18, 0, 5)), (.8, (-14, 6, 0)), (1.6, (-14, -6, 0))), 'arm_r': key((0, (-50, 42, 20)), (.8, (-56, 46, 24)), (1.6, (-50, 42, 20))), 'arm_l': key((0, (-56, -46, -24)), (.8, (-50, -42, -20)), (1.6, (-56, -46, -24))), 'fore_r': key((0, (24, 0, 0)), (1.6, (24, 0, 0))), 'fore_l': key((0, (24, 0, 0)), (1.6, (24, 0, 0)))})
    a.hold('flee', 1.4, {**C(1.4, 14, -40), 'root': dict(pos=[(0, (0, 5, 0)), (1.4, (0, 60, 30), 'easeInQuad')], scale=[(0, (1, 1, 1)), (.9, (1, 1.1, 1)), (1.4, (.1, .6, .1), 'easeInQuad')]), 'body': key((0, Z), (.3, (-40, 0, 0), 'easeOutCubic'), (1.4, (-50, 60, 0))), 'arm_r': key((0, Z), (.3, (-90, 0, 40), 'easeOutCubic'), (1.4, (-90, 0, 40))), 'arm_l': key((0, Z), (.3, (-90, 0, -40), 'easeOutCubic'), (1.4, (-90, 0, -40)))})
    a.once('pain', .8, {**C(.8, 14, -20), 'body': key((0, Z), (.15, (-26, 12, 0), 'easeOutCubic'), (.8, Z)), 'head': key((0, Z), (.15, (-24, 0, 14), 'easeOutCubic'), (.8, Z))}); a.save('dementor'); return a
if __name__ == '__main__':
    d = sys.argv[1]
    for n, f, g, shots in (('dementor', dementor, dementor_anims, (('idle', 1), ('walk', .2), ('drain', 0), ('flee', .5), ('pain', .15))),):
        m = f(); A = g(); hy = max(m.bones['head']['pivot'][1] + 3, 1) / 16; k = dict(size=(420, 420)); sheet(f'{d}/{n}.png', [('front', view(m, A.a['idle'], 0, yaw=0, **k)), ('head', view(m, yaw=20, pitch=3, at=(0, hy, 0), dist=1.6, **k))] + [(f'{b} {t}', view(m, A.a[b], t, yaw=35, **k)) for b, t in shots], 4)
