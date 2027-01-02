"""The troll of the undercroft: a hill of grey-green hide on short legs, small head, one tusk broken; its club is a bone of its own so that it can be lifted away."""
import math, random, sys
from forms import *
import geo

HIDE = '1f2420 2f372f 434d41 586352 6d7965 838e77 9aa28a b3b69e'
BELLY = '3b3428 564c3a 71654d 8b7e61 a39a7c b9b194 cdc6ab'
CLOTH = '1d1511 2e221a 41312400'[:20] + ' 543f2e 6a5139 7f6446 957a57'
WOOD = '1c130d 2e2016 43301f 5a422b 725638 8b6c48 a4855c'
BONE = '5a4f3c 7f7258 a39573 c4b793 ded4b4 efe8cf'
MOSS = '161d12 26321a 3a4a24 526432 6f8044 8f9c5c'
def scars(P):
    """A few long marks, old and pale, each with a dark side."""
    v = np.zeros(len(P)); m = v.copy()
    for a, b, w in ((( -17, 43, -9), (-6, 35, -12), .8), ((13, 46, -8), (19, 36, -6), .7), ((4, 57, -20), (9, 48, -19), .6), ((-22, 40, -6), (-25, 30, -5), .7), ((8, 50, 16), (-7, 40, 15), .9), ((20, 24, -9), (25, 17, -10), .7)):
        a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = P - a - t[:, None] * d + .5 * (noise(P, 2, 7) - .5)[:, None]; r = np.linalg.norm(q * (1, 1, .35), axis=1); m = np.maximum(m, r < w); v = np.where(r < w, .24, np.where(r < w * 1.9, -.12, v))
    return v
def hide(c):
    """Calm skin, and places where everything has gathered: warts in clumps, cracks in the folds, moss where rain lies."""
    d, e, k = cells(c.P, (4.6, 4.6, 4.6), 3); clump = fbm(c.P, 17, 40) > .56; warts = np.where(clump & (k > .5) & (d < .40), .20 - .36 * d, 0); crack = np.where((cells(c.P, (10, 8, 10), 12)[1] < .055) & (fbm(c.P, 15, 9) > .53), -.13, 0)
    moss = (c.n[1] > .25) & (c.P[:, 1] > 44) & (fbm(c.P, 8, 21) + .1 * c.n[1] > .57) | (c.P[:, 2] > 6) & (c.P[:, 1] > 38) & (fbm(c.P, 7, 22) > .6)
    return .22 * (fbm(c.P, (13, 11, 13), 1) - .5) - .22 * moss + warts + crack + scars(c.P) + .05 * (noise(c.P, 2, 4) - .5) + np.clip((c.P[:, 1] - 20) / 260, -.05, .1), 1, moss * 1
def belly(c):
    """Tan in the middle, going over into the green of the sides."""
    x, y = np.abs(c.P[:, 0]), c.P[:, 1]; green = x + 5 * (fbm(c.P, 4, 31) - .5) + 1.4 * ((c.x.astype(int) + c.y.astype(int)) % 2) > 10.5 - .10 * np.abs(y - 28); f = np.where(np.abs((y + 1.2 * np.sin(c.P[:, 0] * .3)) % 7) < .6, -.10, 0); return .22 * (fbm(c.P, 9, 11) - .5) + f * (x < 9) - .05 * green, 1, green * 1
def sclera(c):
    """Yellow and bloodshot, with a small pupil that looks down its nose."""
    q = np.hypot((c.u - .5) * c.w / 2 * 1.1, (c.v - .52) * c.h / 2); return .22 - .3 * (noise(c.P, .7, 3) > .74), 1, np.where(q < .62, 1, 0)
def cloth(c): return .14 * np.sin(c.P[:, 0] * 1.7 + 2 * noise(c.P, 6, 5)) + .2 * (fbm(c.P, 5, 6) - .5)
def rag(c):
    edge = c.v > .72 + .28 * noise(np.stack([c.x, c.x * 0, c.x * 0 + 3], 1), 1.7, 8); hole = noise(np.stack([c.x, c.y, c.x * 0], 1), 2.6, 12) > .86
    return .16 * np.sin(c.x * 1.5) - .22 * c.v + .12 * (noise(c.P, 3, 2) - .5), np.where(edge | hole, 0, 1)
def wood(c): a = np.arctan2(c.L[:, 2], c.L[:, 0]); return .22 * np.sin(a * 7 + 2.5 * noise(c.L, (4, 14, 4), 3)) + .2 * (fbm(c.L, (3, 12, 3), 4) - .5)
def cut(c): r = np.hypot(c.x - c.w / 2, c.y - c.h / 2); return .16 * np.sin(r * 2.6) + .12
MATS = {'hide': Mat(HIDE, hide, extra=(MOSS,), grain=.3), 'belly': Mat(BELLY, belly, extra=(HIDE,), grain=.3), 'sclera': Mat('7a5a14 b88f22 e4c24e f6e6a0', sclera, extra=('050403 0a0806',), glow=.45, ao=.3), 'cloth': Mat(CLOTH, cloth), 'rag': Mat(CLOTH, rag), 'wood': Mat(WOOD, wood), 'cut': Mat(WOOD, cut), 'bone': Mat(BONE, lambda c: .2 * (fbm(c.P, (2, 5, 2), 2) - .5) - .12 * (c.v > .8)),
        'nail': Mat('2a221a 453829 64533c 857152 a38f6c', lambda c: .1 * (noise(c.P, 2, 1) - .5)), 'eye': Mat('6b5b14 c9a21e ffd94a fff2a8', lambda c: .28, glow=.9, ao=0), 'dark': Mat('0c0907 17100c 241812 33231a', lambda c: 0), 'gum': Mat('2c1512 46221c 65332a 854a3c', lambda c: .1 * (noise(c.P, 2, 3) - .5)),
        'iron': Mat('17181a 26282b 3a3d41 53575c 70757b 959a9f', lambda c: .3 * (fbm(c.P, 3, 6) - .5)), 'hair': Mat('100d0b 1d1814 2b241d 3b3228 4d4234', lambda c: .25 * np.sin(c.x * 2.3) * .5 + .15 * (noise(c.P, (1, 6, 1), 2) - .5))}

def tuft(m, bone, at, d, l, w):
    """A lock of hair: three tapering pieces that bend down under their own weight."""
    p = V(*at); d = unit(d)
    for k in range(3): q = p + d * l / 3; bar(m, bone, p, q, (w * (1, .72, .4)[k], w * (.62, .5, .3)[k]), 'hair', (0, .3, 1), roll=12 * k, over=.25); p = q; d = unit(d + V(0, -.42, 0))
def build():
    r = random.Random(5); m = Sculpt('troll', (512, 256), MATS); jr = np.random.default_rng(4)
    m.bone('root', None, (0, 0, 0)); hips = m.bone('hips', 'root', (0, 19, 1))
    # legs: short pillars, big feet
    for q, s in (('_r', -1), ('_l', 1)):
        x = 8.5 * s; t = m.bone('thigh' + q, 'root', (x, 19, 1)); m.limb(t, (x, 20, 1), (x + 1.2 * s, 9, -1), (13, 14), (11, 12), 'hide', 3, 3, jr)
        k = m.bone('shin' + q, t, (x + s, 10, -1)); m.limb(k, (x + s, 11, -1), (x + 1.4 * s, 2, 1), (10.5, 11), (11, 11), 'hide', 2, 3, jr); m.mid(k, (x + 1.2 * s, 9, -5.4), (7, 5, 3), 'hide', (12, 0, 5 * s))
        f = m.bone('foot' + q, k, (x + 1.4 * s, 3, 1)); m.box(f, (x + 1.4 * s - 6, 0, -7), (12, 5, 13), 'hide', (0, 8 * s, 0))
        for i in range(3): m.mid(f, (x + 1.4 * s + (i - 1) * 4.1 + s, 1.9, -8.3 - (i != (0 if s < 0 else 2)) * .6), (3.8, 3.8, 4.5), 'hide', (0, 8 * s, 0)); m.mid(f, (x + 1.4 * s + (i - 1) * 4.1 + s * 1.3, 2.4, -10.8 - (i != (0 if s < 0 else 2)) * .6), (2.6, 2, 1.6), 'nail', (0, 8 * s, 0))
    # hips with a hide skirt, belt of rope and a skull
    m.box(hips, (-13, 16, -8), (26, 9, 18), 'hide', (3, 0, 0)); m.box(hips, (-14, 21.5, -9.6), (28, 3, 20.5), 'cloth', (3, 0, 2))
    for i in range(9): x = -12.5 + i * 3.1; m.box(m.bone(f'rag_f{i}', hips, (x, 22, -9.7)), (x - 2.2, 22 - 13 - (i % 3) * 1.6, -9.9 - (i % 2) * .5), (5, 13 + (i % 3) * 1.6, 0), 'rag', (-3, 0, 0), (x, 22, -9.9), faces='ns')
    for i in range(8): x = -11.5 + i * 3.3; m.box(m.bone(f'rag_b{i}', hips, (x, 22, 11)), (x - 2.4, 9 - (i % 3) * 1.4, 11 + (i % 2) * .5), (5.2, 13 + (i % 3) * 1.4, 0), 'rag', (4, 0, 0), (x, 22, 11), faces='ns')
    for s in (-1, 1): m.box(hips, (14.3 * s, 9, -8), (0, 13, 17), 'rag', (0, 0, 4 * s), (14.3 * s, 22, 0), faces='ew')
    m.mid(hips, (10.5, 13.8, -13.4), (5, 5, 4), 'bone', (8, 12, -6)); m.mid(hips, (10.5, 11.1, -13.6), (3.4, 1.6, 3), 'bone', (8, 12, -6)); bar(m, hips, (10.5, 21, -12), (10.5, 15, -13), .7, 'cloth'); [m.mid(hips, (10.5 + d, 13.9, -15.5), (1.4, 1.6, .5), 'dark', (8, 12, -6)) for d in (-1.2, 1.2)]
    # trunk: belly in front, hunched back behind
    torso = m.bone('torso', hips, (0, 24, 2)); m.box(torso, (-12.5, 22, -8), (25, 15, 18), 'hide')
    for i, (y, h, rx, rz, lean) in enumerate(((17.6, 4.6, 12.6, 14.6, 34), (21.4, 6.2, 14.6, 17.4, 15), (25.8, 6.2, 15.4, 18.8, 3), (30, 6, 15.2, 18, -8), (33.8, 5.4, 14.6, 15.8, -20), (37, 4.4, 14, 13.4, -30))):      # folds of the belly, each hanging a little over the next; the lowest over the belt
        n = 7; az = np.radians(np.linspace(-104, 104, n + 1)); at = lambda q: V(rx * math.sin(q), y, 1 - rz * math.cos(q))
        for k in range(n):
            p, q = at(az[k]), at(az[k + 1]); X = unit(q - p); o = unit(np.cross(X, (0, 1, 0))); o = o if o[2] < 0 or abs(k - 3) == 3 and o[0] * (k - 3) > 0 else -o; a = math.radians(lean); y_ = V(0, math.cos(a), 0) - o * math.sin(a) * -1; put(m, torso, (p + q) / 2 - o * 2.6 + (0, .25 * ((k + i) % 2), 0), (np.linalg.norm(q - p) + 1.6, h, 5.4), 'belly', (X, unit(y_), np.cross(X, unit(y_))))
    put(m, torso, (0, 26.2, -17.9), (2.6, 2.8, .7), 'dark', frame((0, 1, 0))); ring(m, torso, (0, 26.2, -17.2), 1.9, (1.3, 1.9), 'belly', 8, axis=(0, .05, -1))        # the navel, a hole with a rim
    for s in (-1, 1):
        for y, q in ((24, 12), (28.5, 5), (33, -6)): m.mid(torso, (13.4 * s, y, 1.5), (4.6, 5.4, 15), 'hide', (0, 0, -q * s))
    chest = m.bone('chest', torso, (0, 36, 3)); m.box(chest, (-16, 34, -9.5), (32, 14, 21), 'hide', (-4, 0, 0)); m.box(chest, (-13, 45, -3), (26, 8, 17), 'hide', (-14, 0, 0)); m.mid(chest, (0, 51, 6), (17, 6, 13), 'hide', (-24, 0, 0))
    for s in (-1, 1): m.mid(chest, (6.8 * s, 40.5, -10), (12.6, 7.4, 5), 'belly', (-12, 12 * s, 4 * s)); m.mid(chest, (6.8 * s, 37.2, -10.6), (11.6, 3.6, 4.6), 'belly', (16, 12 * s, 7 * s)); m.mid(chest, (15 * s, 46, 1.5), (12, 11, 15), 'hide', (0, 0, -14 * s)); m.mid(chest, (8 * s, 50, 9), (9, 7, 8), 'hide', (-30, 14 * s, 8 * s))
    for i in range(7): m.mid(chest, (r.uniform(-9, 9), 51 + r.uniform(-1, 2.5), 8 + r.uniform(-2, 5)), (r.uniform(2, 4), r.uniform(2, 4), r.uniform(2, 4)), 'hide', (r.uniform(-30, 30), r.uniform(0, 90), 20))      # humps
    for i in range(10): x = -9 + i * 2; tuft(m, chest, (x + .6 + .7 * (i * 3 % 4), 55.2 - .07 * (i - 4.5) ** 2 - 1.6 * (i % 2), 10.4 + .8 * (i % 3)), (.13 * (i - 4.5), -.55 - .25 * (i % 3), .8), 8 + 2.3 * (i * 5 % 4), 2.1 + .4 * (i % 2))
    # head: low between the shoulders
    neck = m.bone('neck', chest, (0, 47, -6)); m.mid(neck, (0, 47, -9), (13, 10, 9), 'hide', (20, 0, 0)); head = m.bone('head', neck, (0, 48, -10))
    m.box(head, (-6.5, 46.5, -20), (13, 10, 12), 'hide'); m.mid(head, (0, 57, -13), (9.6, 4, 9), 'hide', (-8, 0, 0)); m.mid(head, (0, 57.6, -17.4), (8, 3, 4), 'hide', (24, 0, 0))
    m.mid(head, (0, 53.6, -21), (4.6, 3.4, 4.4), 'hide', (14, 0, 0))                    # a brow like a shelf, knotted in the middle
    for s in (-1, 1): m.mid(head, (4.6 * s, 54, -20.8), (6.8, 3, 4.6), 'hide', (16, 8 * s, 15 * s)); m.mid(head, (4.6 * s, 55.8, -20), (5.4, 1.4, 3), 'hide', (24, 8 * s, 20 * s))
    m.mid(head, (0, 49.8, -22), (4.4, 6, 4), 'hide', (14, 0, 0)); m.mid(head, (0, 47.7, -23.6), (5, 3.8, 3.8), 'hide', (10, 0, 12)); [m.mid(head, (2.9 * d, 47.3, -23), (2.8, 3, 3), 'hide', (0, 0, 14 * d)) for d in (-1, 1)]; [m.mid(head, (1.5 * d, 46.2, -24.9), (1.7, 1.5, .9), 'dark', (14, 0, 20 * d)) for d in (-1, 1)]; m.mid(head, (1.6, 50.2, -24.2), (1.6, 1.6, 1.4), 'hide', (20, 30, 10))
    for s in (-1, 1):
        m.mid(head, (3.9 * s, 51.2, -20.1), (4.2, 3.2, .9), 'dark'); put(m, head, (3.8 * s, 51, -20.55), (3, 2.3, .8), 'sclera', frame((0, 1, 0), (0, 0, 1)), dens=2); m.mid(head, (3.9 * s, 49.4, -20.6), (4.2, 1.3, 1.8), 'hide', (-12, 0, 8 * s)); m.mid(head, (5.6 * s, 47.8, -18.8), (3.4, 5.4, 4.6), 'hide', (0, 14 * s, 8 * s)); m.mid(head, (4.8 * s, 45.6, -20.6), (4.4, 1.8, 2.4), 'hide', (0, 10 * s, 24 * s))
        e = m.bone('ear' + ('_r' if s < 0 else '_l'), head, (6.4 * s, 51.5, -13)); m.mid(e, (9.4 * s, 51.8, -12), (7.6, 5.4, 1.6), 'hide', (0, 22 * s, 14 * s)); m.mid(e, (13.4 * s, 52.6, -10.4), (4, 3, 1.2), 'hide', (0, 28 * s, 24 * s)); m.mid(e, (9.4 * s, 51.6, -13), (4.6, 2.8, .6), 'gum', (0, 22 * s, 14 * s))
        m.mid(e, (12 * s, 48.6, -11.4), (.7, 3.4, 2.4), 'iron') if s < 0 else None
    for i in range(6): tuft(m, head, (-3.8 + i * 1.5, 57.8 + .3 * (i % 2), -13 + 1.6 * (i % 3)), ((i - 2.5) * .22, 1, .35 + .2 * (i % 3)), 6, 1.5)
    jaw = m.bone('jaw', head, (0, 48, -12)); m.box(jaw, (-6.8, 42.4, -20.6), (13.6, 4.4, 10), 'hide', (5, 0, 0)); m.box(jaw, (-5.6, 46.2, -20.6), (11.2, 1, 9), 'gum', (5, 0, 0)); m.mid(jaw, (0, 41.4, -20), (8, 3.2, 4.4), 'hide', (22, 0, 0)); m.mid(jaw, (0, 41.2, -16), (10.6, 3.6, 8), 'hide', (-10, 0, 0))
    m.mid(jaw, (0, 45.4, -21.9), (8, 2.6, 2.4), 'gum', (-14, 0, 0)); [m.mid(jaw, (5 * s, 45.2, -20.9), (4.6, 2.5, 2.4), 'gum', (-14, 30 * s, 10 * s)) for s in (-1, 1)]; m.mid(jaw, (2.4, 41.8, -22.4), (1.6, 1.6, 1.3), 'hide', (10, 40, 20))      # a wet lower lip that hangs
    tube(m, jaw, [(-4.9, 45.6, -21.4), (-5.3, 48.4, -22.6), (-5.2, 51, -22.7), (-4.8, 53, -22.1)], [2.7, 2.3, 1.7, .7], 'bone', sides=4); tube(m, jaw, [(5, 45.6, -21.4), (5.4, 47.6, -22.4), (5.4, 49, -22.5)], [2.7, 2.4, 2], 'bone', sides=4); [m.mid(jaw, (x, 47 + .2 * (k % 2), -21), (1.5, 1.8 - .4 * (k % 2), 1.2), 'bone', (6, 0, 7 * (k - 1.5))) for k, x in enumerate((-2.6, -.7, 1.4, 3.1))]
    # arms reach the knees
    for q, s in (('_r', -1), ('_l', 1)):
        a = m.bone('arm' + q, chest, (18 * s, 46, 1)); m.mid(a, (19.5 * s, 45.5, 1), (12, 13, 13), 'hide', (0, 0, -10 * s)); m.limb(a, (21 * s, 43, 1), (23 * s, 27, 0), (11, 12), (9, 10), 'hide', 3, 4, jr)
        f = m.bone('fore' + q, a, (23 * s, 28, 0)); m.limb(f, (23 * s, 29, 0), (24 * s, 13, -4), (10.5, 11), (12, 12), 'hide', 3, 4, jr); m.mid(f, (24 * s, 27, 5), (6, 6, 4), 'hide', (20, 0, 0)); m.mid(f, (23.9 * s, 14.4, -3.7), (13, 3, 13), 'cloth', (-14, 0, 3)) if s < 0 else m.mid(f, (23.7 * s, 17, -2.8), (13.4, 2.4, 13.4), 'iron', (-14, 0, 0))
        h = m.bone('hand' + q, f, (24 * s, 12, -4)); m.mid(h, (24 * s, 9, -5), (10, 8, 11), 'hide', (-12, 0, 0))
        for i in range(3): g = m.bone(f'finger{i}' + q, h, (24 * s + 4 * s, 7.5, -9 + i * 3.8)); m.mid(g, (27.2 * s, 5.6, -8.6 + i * 3.9), (4, 6, 3.7), 'hide', (0, 0, 10 * s)); m.mid(g, (25.6 * s, 2.4, -8.6 + i * 3.9), (3.6, 4, 3.4), 'hide', (0, 0, -28 * s)); m.mid(g, (24.2 * s, .8, -8.6 + i * 3.9), (1.6, 2, 2.4), 'nail', (0, 0, -40 * s))
        m.mid(h, (20.4 * s, 7, -9), (4, 7, 4), 'hide', (-14, 0, -14 * s))
    club(m, 'hand_r', (-24, 5.5, -5)); return m
def club(m, parent, at):
    """The root end of a young oak, torn out and not much improved; held near its thin end, pointing forward."""
    x, y, z = at; b = m.bone('club', parent, at); R = np.random.default_rng(8); P = curve([V(x, y, z + 9), V(x + .5, y + .2, z), V(x - .9, y + .8, z - 11), V(x + 1.1, y - .5, z - 22), V(x - .4, y + .9, z - 32), V(x + .4, y + .4, z - 39)], 11); W = [4.4, 4.2, 4.3, 5, 6.2, 7.6, 9.4, 11.4, 13.4, 15, 15.4, 12.8]
    tube(m, b, P, W, 'wood', up=(0, 1, 0), over=.05, off=(-x, 0, 0)); disc(m, b, P[0] + (0, 0, .3), 2.6, 1, 'cut', (0, 0, 1), (0, 1, 0)); disc(m, b, P[-1] + (0, 0, .4), 6.2, 1.4, 'cut', (0, 0, 1), (0, 1, 0))
    for i in range(4): c = P[1] * (1 - i / 4) + P[2] * (i / 4) + (0, 0, 1.5); disc(m, b, c, 2.75, 1.2, 'cloth', (.12 * (-1) ** i, .1, 1), (0, 1, 0))      # rags round the grip
    for k, (a, i, r) in enumerate(((.5, 5, 2.4), (2.6, 6, 3), (4.4, 7, 3.6), (1.4, 8, 3.2), (3.5, 9, 4), (5.6, 9, 3.4), (5.2, 6, 2.2))): o = V(math.cos(a), math.sin(a), 0); c = P[i] + o * (W[i] / 2 - .4); shell(m, b, c, [(r, -.4), (r * .8, .9), (r * .45, 1.5)], 'wood', 6, 1.6, axis=o, up=(0, 0, 1)); put(m, b, c + o * 1.2, (r * .8, 1, r * .8), 'cut', frame(o, (0, 0, 1), 20 * k))                     # knots where roots were
    for k, (a, l, w) in enumerate(((.2, 6.5, 6), (1.7, 4.4, 5), (2.9, 7.6, 5.6), (4.2, 5, 6.2), (5.3, 3.4, 4.6))): o = V(math.cos(a), math.sin(a), 0); c = P[-1] + o * 3.8; tube(m, b, [c + (0, 0, 2), c + o * 1.1 + (0, 0, -l * .6), c + o * 1.8 + (0, 0, -l)], [w, w * .72, w * .2], 'wood', up=o, sides=4, over=.02)      # split end
    for i, r in ((6, 5.6), (9, 8.2)): ring(m, b, P[i], r, (1.1, 2.4), 'iron', 8, axis=(.06, .1, 1), up=(0, 1, 0))
    for k in range(13): a = 2.4 * k; i = 7 + k % 4; o = V(math.cos(a), math.sin(a), R.uniform(-.35, .35)); c = P[i] * (1 - .4) + P[min(i + 1, 11)] * .4 + o * (W[i] / 2 - .6); bar(m, b, c, c + o * R.uniform(2.4, 4), .75, 'iron', roll=30 * k); put(m, b, c + o * 1.1, (1.6, .5, 1.6), 'iron', frame(o, (0, 0, 1), 15 * k)) if k % 3 == 0 else None       # nails, driven through

REST = {'arm_r': (-8, 0, 6), 'fore_r': (-22, 0, 0), 'arm_l': (4, 0, -7), 'fore_l': (-16, 0, 0), 'hand_r': (0, 0, 0), 'club': (16, 0, 0), 'torso': (6, 0, 0), 'head': (-6, 0, 0)}
Z = (0, 0, 0)
def anims():
    a = Anim(REST); rags = lambda L, amp: {**{f'rag_f{i}': dict(rot=wave(L, amp, i * .21)) for i in range(9)}, **{f'rag_b{i}': dict(rot=wave(L, amp, i * .23 + .4)) for i in range(8)}}
    a.loop('idle', 3.2, {**rags(3.2, 3), 'torso': dict(rot=[(0, Z), (1.6, (2.5, 0, 0)), (3.2, Z)]), 'chest': dict(rot=[(0, Z), (1.6, (-3, 0, 0)), (3.2, Z)], scale=[(0, (1, 1, 1)), (1.6, (1.02, 1.015, 1.03)), (3.2, (1, 1, 1))]), 'head': dict(rot=[(0, (0, -9, 0)), (1.1, (3, 6, 3)), (2.2, (0, 10, -3)), (3.2, (0, -9, 0))]), 'jaw': dict(rot=[(0, (4, 0, 0)), (1.6, (12, 0, 0)), (3.2, (4, 0, 0))]), 'arm_r': dict(rot=[(0, Z), (1.6, (3, 0, 2)), (3.2, Z)]), 'arm_l': dict(rot=[(0, Z), (1.6, (-3, 0, -3)), (3.2, Z)]), 'ear_l': dict(rot=[(0, Z), (2, Z), (2.1, (0, 18, 0)), (2.25, Z), (3.2, Z)])})
    def go(L, k, lean): return {**rags(L, 10 * k), 'hips': dict(pos=[(0, Z), (L * .25, (0, 1.6 * k, 0)), (L * .5, Z), (L * .75, (0, 1.6 * k, 0)), (L, Z)], rot=[(0, (0, 7, 4)), (L / 2, (0, -7, -4)), (L, (0, 7, 4))]), 'torso': dict(rot=[(0, (lean, -9, -3)), (L / 2, (lean, 9, 3)), (L, (lean, -9, -3))]), 'head': dict(rot=[(0, (-lean, 6, 0)), (L / 2, (-lean, -6, 0)), (L, (-lean, 6, 0))]),
        **{'thigh' + q: dict(rot=[(0, (30 * k * s, 0, 0)), (L / 2, (-30 * k * s, 0, 0)), (L, (30 * k * s, 0, 0))]) for q, s in (('_r', 1), ('_l', -1))}, 'shin_r': dict(rot=[(0, (8, 0, 0)), (L * .25, (38 * k, 0, 0)), (L * .5, (2, 0, 0)), (L, (8, 0, 0))]), 'shin_l': dict(rot=[(0, (2, 0, 0)), (L * .5, (8, 0, 0)), (L * .75, (38 * k, 0, 0)), (L, (2, 0, 0))]), 'arm_r': dict(rot=[(0, (-14 * k, 0, 0)), (L / 2, (12 * k, 0, 3)), (L, (-14 * k, 0, 0))]), 'arm_l': dict(rot=[(0, (24 * k, 0, 0)), (L / 2, (-24 * k, 0, 0)), (L, (24 * k, 0, 0))])}
    a.loop('walk', 1.4, go(1.4, .8, 3)); a.loop('charge', .7, {**go(.7, 1.25, 26), 'club': dict(rot=[(0, (-24, 0, 0)), (.7, (-24, 0, 0))]), 'jaw': dict(rot=[(0, (26, 0, 0)), (.7, (26, 0, 0))])})
    # slam: on tick 10 the club stands high over the right shoulder, its head tilted forward; it hangs there, shakes, and is down on tick 25
    a.once('slam', 2.8, {'torso': dict(rot=[(0, Z), (.5, (-14, 0, 0), 'easeOutCubic'), (1.15, (-17, 0, 0)), (1.25, (34, 0, 0), 'easeInExpo'), (1.8, (32, 0, 0)), (2.8, Z)]), 'chest': dict(rot=[(0, Z), (.5, (-6, 0, 0), 'easeOutCubic'), (1.15, (-8, 0, 0)), (1.25, (18, 0, 0), 'easeInExpo'), (1.8, (17, 0, 0)), (2.8, Z)]), 'arm_r': dict(rot=[(0, Z), (.5, (-52, 39, -5), 'easeOutCubic'), (.75, (-54, 39, -5)), (.95, (-52, 39, -5)), (1.0, (-54.8, 39.0, -5.0)), (1.05, (-52, 39, -5)), (1.1, (-54.8, 39.0, -5.0)), (1.15, (-56, 39, -5)), (1.25, (-62, 0, -14), 'easeInExpo'), (1.8, (-60, 0, -12)), (2.8, Z)]), 'fore_r': dict(rot=[(0, Z), (.5, (-22, 0, 0), 'easeOutCubic'), (1.15, (-25, 0, 0)), (1.25, (18, 0, 0), 'easeInExpo'), (1.8, (18, 0, 0)), (2.8, Z)]), 'arm_l': dict(rot=[(0, Z), (.5, (-12, 0, -4), 'easeOutCubic'), (1.15, (-16, 0, -5)), (1.25, (34, 0, -18), 'easeInExpo'), (1.8, (30, 0, -16)), (2.8, Z)]), 'fore_l': dict(rot=[(0, Z), (.5, (-16, 0, 0)), (1.15, (-20, 0, 0)), (1.8, Z), (2.8, Z)]), 'club': dict(rot=[(0, Z), (.5, (1, -25, 0), 'easeOutCubic'), (.75, (3, -25, 3)), (.95, (1, -25, 0)), (1.0, (3.8, -25.0, 4.199999999999999)), (1.05, (1, -25, 0)), (1.1, (3.8, -25.0, 4.199999999999999)), (1.15, (5, -25, 6)), (1.25, (0, 0, 0), 'easeInExpo'), (1.8, (0, 0, 0)), (2.8, Z)]), 'head': dict(rot=[(0, Z), (.5, (14, 0, 0)), (1.15, (18, 0, 0)), (1.25, (-30, 0, 0)), (1.8, (-26, 0, 0)), (2.8, Z)]), 'jaw': dict(rot=[(0, (4, 0, 0)), (.5, (24, 0, 0)), (1.1, (34, 0, 0)), (1.8, (18, 0, 0)), (2.8, (4, 0, 0))]), 'thigh_l': dict(rot=[(0, Z), (.5, (-14, 0, 0)), (1.1, (-14, 0, 0)), (1.25, (-20, 0, 0), 'easeInExpo'), (1.8, (-20, 0, 0)), (2.8, Z)]), 'shin_l': dict(rot=[(0, Z), (.5, (12, 0, 0)), (1.1, (12, 0, 0)), (1.25, (18, 0, 0)), (1.8, (18, 0, 0)), (2.8, Z)])})
    # sweep: the club far behind it and low for 20 ticks, a half circle on ticks 21 to 27
    a.once('sweep', 2.4, {'torso': dict(rot=[(0, Z), (.6, (6, 58, 0), 'easeOutCubic'), (1.02, (8, 62, 0)), (1.35, (14, -64, 0), 'easeInQuad'), (1.7, (12, -58, 0)), (2.4, Z)]), 'chest': dict(rot=[(0, Z), (.6, (0, 24, 0), 'easeOutCubic'), (1.02, (0, 26, 0)), (1.35, (0, -24, 0), 'easeInQuad'), (2.4, Z)]), 'arm_r': dict(rot=[(0, Z), (.6, (-38, 12, -86), 'easeOutCubic'), (1.02, (-38, 12, -86)), (1.35, (-70, -22, 0), 'easeInQuad'), (1.7, (-62, -18, 0)), (2.4, Z)]), 'fore_r': dict(rot=[(0, Z), (.6, (-16, 0, 0)), (1.02, (-16, 0, 0)), (1.35, (18, 0, 0)), (2.4, Z)]), 'club': dict(rot=[(0, Z), (.6, (-1, 23, 0), 'easeOutCubic'), (1.02, (-1, 23, 0)), (1.35, (62, 0, 0)), (1.7, (58, 0, 0)), (2.4, Z)]), 'head': dict(rot=[(0, Z), (.6, (0, -58, 0)), (1.02, (0, -62, 0)), (1.35, (0, 50, 0)), (2.4, Z)]), 'arm_l': dict(rot=[(0, Z), (.6, (26, 0, -34)), (1.02, (30, 0, -38)), (1.35, (36, 0, -30)), (2.4, Z)]), 'jaw': dict(rot=[(0, (4, 0, 0)), (.9, (26, 0, 0)), (2.4, (4, 0, 0))]), 'thigh_l': dict(rot=[(0, Z), (.6, (-16, 0, 0)), (1.35, (6, 0, 0)), (2.4, Z)]), 'shin_l': dict(rot=[(0, Z), (.6, (14, 0, 0)), (1.35, Z), (2.4, Z)])})
    # throw: the left hand picks up a barrel; it leaves the hand on tick 22
    a.once('throw', 2, {'torso': dict(rot=[(0, Z), (.35, (30, 0, 0), 'easeOutCubic'), (.95, (-18, -24, 0), 'easeOutCubic'), (1.1, (22, 18, 0), 'easeInExpo'), (2, Z)]), 'arm_l': dict(rot=[(0, Z), (.35, (-40, 0, 0), 'easeOutCubic'), (.95, (-176, 0, 10), 'easeOutCubic'), (1.1, (-70, 0, 6), 'easeInExpo'), (1.4, (-50, 0, 0)), (2, Z)]), 'arm_r': dict(rot=[(0, Z), (.35, (10, 0, 8)), (.95, (30, 0, 26), 'easeOutCubic'), (1.1, (4, 0, 12)), (2, Z)]), 'club': dict(rot=[(0, Z), (.95, (34, 0, 0)), (1.1, (20, 0, 0)), (2, Z)]), 'fore_l': dict(rot=[(0, Z), (.35, (10, 0, 0)), (.95, (-36, 0, 0)), (1.1, (12, 0, 0), 'easeInExpo'), (2, Z)]), 'head': dict(rot=[(0, Z), (.95, (10, 20, 0)), (1.1, (-18, 0, 0)), (2, Z)])})
    a.once('roar', 2.4, {'torso': dict(rot=[(0, Z), (.5, (16, 0, 0), 'easeOutCubic'), (.9, (-18, 0, 0), 'easeOutCubic'), (1.9, (-16, 0, 0)), (2.4, Z)]), 'head': dict(rot=[(0, Z), (.9, (-26, 0, 0), 'easeOutCubic'), (1.1, (-28, 7, 5)), (1.3, (-28, -7, -5)), (1.5, (-28, 7, 5)), (1.9, (-24, 0, 0)), (2.4, Z)]), 'jaw': dict(rot=[(0, (4, 0, 0)), (.9, (42, 0, 0), 'easeOutBack'), (1.9, (40, 0, 0)), (2.4, (4, 0, 0))]), 'arm_r': dict(rot=[(0, Z), (.9, (-18, 0, 34), 'easeOutCubic'), (1.9, (-16, 0, 30)), (2.4, Z)]), 'arm_l': dict(rot=[(0, Z), (.9, (-18, 0, -44), 'easeOutCubic'), (1.9, (-16, 0, -40)), (2.4, Z)])})
    a.loop('stuck', 1.2, {'torso': dict(rot=[(0, (28, 0, -3)), (.6, (31, 0, 3)), (1.2, (28, 0, -3))]), 'head': dict(rot=[(0, (6, -16, -8)), (.3, (10, 0, 0)), (.6, (6, 16, 8)), (.9, (10, 0, 0)), (1.2, (6, -16, -8))]), 'jaw': dict(rot=[(0, (22, 0, 0)), (.6, (28, 0, 0)), (1.2, (22, 0, 0))]), 'arm_r': dict(rot=[(0, (-34, 0, 4)), (1.2, (-34, 0, 4))]), 'arm_l': dict(rot=[(0, (-30, 0, -4)), (.6, (-26, 0, -9)), (1.2, (-30, 0, -4))]), 'club': dict(rot=[(0, (4, 0, 0)), (1.2, (4, 0, 0))])})
    # the club is gone: it looks up after it, both hands reaching
    a.loop('reach', 1, {'torso': dict(rot=[(0, (-12, 0, -3)), (.5, (-14, 0, 3)), (1, (-12, 0, -3))]), 'head': dict(rot=[(0, (-38, -6, 0)), (.5, (-42, 6, 0)), (1, (-38, -6, 0))]), 'jaw': dict(rot=[(0, (20, 0, 0)), (1, (20, 0, 0))]), 'arm_r': dict(rot=[(0, (-160, 0, 10)), (.25, (-170, 0, 0)), (.5, (-150, 0, 14)), (1, (-160, 0, 10))]), 'arm_l': dict(rot=[(0, (-150, 0, -12)), (.5, (-172, 0, 0)), (1, (-150, 0, -12))])})
    a.once('pain', .7, {'torso': dict(rot=[(0, Z), (.12, (-9, 7, 0), 'easeOutCubic'), (.7, Z)]), 'head': dict(rot=[(0, Z), (.12, (-14, -12, 10), 'easeOutCubic'), (.7, Z)]), 'jaw': dict(rot=[(0, (4, 0, 0)), (.12, (26, 0, 0)), (.7, (4, 0, 0))])})
    # it falls like a tower: sways, knees go, face down on tick 50
    a.hold('death', 3.6, {'hips': dict(pos=[(0, Z), (1.1, (0, 0, 0)), (1.7, (0, -9, -2), 'easeInQuad'), (2, (0, -9, -2)), (2.5, (0, -11, -10), 'easeInExpo'), (3.6, (0, -11, -10))], rot=[(0, Z), (.6, (-6, 0, 8)), (1.2, (4, 0, -8)), (1.7, (6, 0, 0)), (2, (10, 0, 0)), (2.5, (80, 0, 4), 'easeInExpo'), (2.65, (74, 0, 4)), (2.8, (80, 0, 4)), (3.6, (80, 0, 4))]), 'thigh_r': dict(rot=[(0, Z), (1.1, Z), (1.7, (-30, 0, 0), 'easeInQuad'), (2.5, (30, 0, 0)), (3.6, (30, 0, 0))]), 'thigh_l': dict(rot=[(0, Z), (1.1, Z), (1.7, (-26, 0, 0), 'easeInQuad'), (2.5, (34, 0, 0)), (3.6, (34, 0, 0))]), 'shin_r': dict(rot=[(0, Z), (1.1, Z), (1.7, (92, 0, 0), 'easeInQuad'), (2.5, (50, 0, 0)), (3.6, (50, 0, 0))]), 'shin_l': dict(rot=[(0, Z), (1.1, Z), (1.7, (90, 0, 0), 'easeInQuad'), (2.5, (46, 0, 0)), (3.6, (46, 0, 0))]), 'arm_r': dict(rot=[(0, Z), (.6, (-40, 0, 30)), (1.7, (10, 0, 12)), (2.5, (-130, 0, 30), 'easeInQuad'), (3.6, (-130, 0, 30))]), 'arm_l': dict(rot=[(0, Z), (.6, (-60, 0, -30)), (1.7, (10, 0, -12)), (2.5, (-120, 0, -34), 'easeInQuad'), (3.6, (-120, 0, -34))]), 'head': dict(rot=[(0, Z), (.6, (-20, 0, 16)), (1.2, (-10, 0, -16)), (2.5, (-40, 20, 0)), (3.6, (-40, 20, 0))]), 'jaw': dict(rot=[(0, (4, 0, 0)), (.6, (30, 0, 0)), (3.6, (18, 0, 0))])})
    a.save('troll'); return a
if __name__ == '__main__':
    m = build().bake((8, 7, 2)); A = anims(); sheet(sys.argv[1] + '/troll.png', [(str(a), view(m, yaw=a, extra=REST)) for a in (0, 40, 90)] + [(f'{n} {t}', view(m, A.a[n], t, yaw=y, pitch=10)) for n, t, y in (('walk', .35, 60), ('charge', .2, 60), ('slam', 1.1, 50), ('slam', 1.3, 60), ('sweep', 1, 20), ('sweep', 1.3, 20), ('throw', .9, -40), ('roar', 1.2, 30), ('reach', 0, 30), ('stuck', 0, 40), ('death', 1.7, 60), ('death', 3, 60), ('idle', 1, 30))], 4)
