"""What the creature scripts share: paint, eyes, legs, wings and the shapes of movement.
Signs of a rotation in these files: x+ tips the top forward and swings a hanging leg back; y+ turns the tail end (+z) to the left (+x); z+ tips the top to the left (+x)."""
import math
import numpy as np
from sculpt import Sculpt, Mat, cells, fbm, noise, view, sheet, save_anims
S = (('_r', -1), ('_l', 1))
TAU = 2 * math.pi

# ---------- paint
def fur(k=.22, size=(2.5, 5, 2.5), seed=1, top=0.): return lambda c: k * (fbm(c.P, size, seed) - .5) + top * np.clip(c.n[1], 0, 1)
def skin(k=.16, size=5, seed=2): return lambda c: k * (fbm(c.P, size, seed) - .5)
def folds(k=.12, step=2.4, seed=3): return lambda c: k * np.sin(c.P[:, 0] * TAU / step + 2 * noise(c.P, 6, seed)) + .14 * (fbm(c.P, 5, seed) - .5)
def scales(k=.16, size=2.2, seed=4): return lambda c: k * (np.minimum(cells(c.P, size, seed)[1], .35) / .35 - .7) + .16 * (fbm(c.P, 9, seed) - .5)
def plain(v=0.): return lambda c: np.full(len(c.u), float(v))
def ragged(amount=.3, k=.12, step=2.4, seed=5, down=.12):
    """Cloth or hair whose lower edge is torn."""
    def f(c):
        cut = c.v > 1 - amount * noise(np.stack([c.x + c.P[:, 0] * .3, c.x * 0, c.x * 0 + c.P[:, 2] * .3], 1), 1.6, seed)
        return k * np.sin(c.x * TAU / step) - down * c.v + .1 * (noise(c.P, 3, seed) - .5), np.where(cut, 0, 1)
    return f
def hairs(k=.16, step=2.2, seed=6, axis=0): return lambda c: k * np.sin((c.x if axis == 0 else c.y) * TAU / step + 1.6 * noise(c.P, (3, 8, 3), seed)) + .14 * (noise(c.P, (1, 5, 1), seed) - .5)
def leather(seed=7):
    """Wing skin: veins, thin places, a scalloped rear edge (v runs from the arm to the rear edge)."""
    def f(c):
        d, e, k = cells(np.stack([c.x, c.y, c.x * 0], 1), 4.6, seed); edge = c.v > 1 - .16 * np.sin(np.pi * c.u) ** .6 - .03; hole = (noise(np.stack([c.x, c.y, c.x * 0], 1), 3.2, seed + 1) > .93) & (c.v > .5)
        return -.16 * (e < .09) + .18 * (k - .5) + .16 * c.v, np.where(edge | hole, 0, 1)
    return f
def feather(seed=8, tip=.25):
    """One feather or a row of them: a shaft and a round tip at the end of v."""
    def f(c): r = np.abs(c.u - .5) * 2; return .10 * np.sin((c.y * 1.6 + r * 2.4) * 1.7) - .1 * c.v + np.where(r < .18, .13, 0), np.where((c.v > 1 - tip * r ** 2 - .001) & (r > .3), 0, 1)
    return f
EYE = Mat('0a0a0c 15151a 24242c', plain(-.2), ao=0); SHINE = Mat('e8eef4 ffffff', plain(.3), ao=0)
def glowing(ramp, g=.9): return Mat(ramp, plain(.3), glow=g, ao=0)

# ---------- parts
def eyes(m, bone, x, y, z, s=(1.6, 1.8, .5), mat='eye', side=False, shine=True):
    """A pair of eyes. side: on the cheeks instead of the front."""
    for _, q in S:
        size = (s[2], s[1], s[0]) if side else s; m.mid(bone, (x * q, y, z), size, mat)
        if shine: d = (s[2] * .4 * q, s[1] * .22, -s[0] * .22) if side else (-s[0] * .2, s[1] * .22, -s[2] * .4); m.mid(bone, (x * q + d[0], y + d[1], z + d[2]), (.5, .55, .55), 'shine')
def leg(m, parent, name, top, knee, ankle, w, mat, foot=None, rng=None, shin=None):
    """thigh, shin and foot bones. w: thickness at hip, knee, ankle. foot(m, bone, (x, z)) draws what stands on the ground."""
    a = m.bone('thigh' + name, parent, top); m.limb(a, top, knee, w[0], w[1], mat, 2, 2 if rng is not None else 0, rng, 1); b = m.bone('shin' + name, a, knee); m.limb(b, knee, ankle, w[1], w[2], shin or mat, 2, 0, None, .6)
    f = m.bone('foot' + name, b, ankle)
    if foot: foot(m, f, (ankle[0], ankle[2]))
    return a, b, f
def hoof(size=(3.6, 3, 4.2), mat='hoof', feather_=None):
    def f(m, b, p):
        m.mid(b, (p[0], size[1] / 2, p[1] - .4), size, mat)
        if feather_: m.mid(b, (p[0], size[1] + .6, p[1] + .2), (size[0] + .7, 2.2, size[2] + .4), feather_)
    return f
def paw(size=(4, 3, 5), mat='fur', claw='claw', toes=3):
    def f(m, b, p):
        m.mid(b, (p[0], size[1] / 2, p[1] - size[2] * .14), size, mat); w = size[0] / toes
        for i in range(toes): x = p[0] + (i - (toes - 1) / 2) * w; z = p[1] - size[2] * .64; m.mid(b, (x, size[1] * .4, z), (w * .86, size[1] * .8, size[2] * .3), mat); m.mid(b, (x, size[1] * .2, z - size[2] * .17), (w * .35, size[1] * .3, size[2] * .14), claw)
    return f
def tail(m, parent, at, step, n, w0, w1, mat, name='tail', **k):
    """A chain of bones; step: the vector of one link."""
    b, p, at, step = parent, [], np.array(at, float), np.array(step, float)
    for i in range(n): a, e = at + step * i, at + step * (i + 1); b = m.bone(f'{name}{i}', b, a); t0, t1 = i / n, (i + 1) / n; m.limb(b, a, e, w0 + (w1 - w0) * t0, w0 + (w1 - w0) * t1, mat, 1, over=.6, **k); p.append(b)
    return p

def loft(m, bone, pts, mat, over=.8, round_=.74, cross=True, belly=None):
    """A round body out of slices from front to back. pts: [(x, y, z, width, height)]; every slice is two crossed boxes, turned along the line. belly: another paint for the lowest part."""
    for i in range(len(pts) - 1):
        (x0, y0, z0, w0, h0), (x1, y1, z1, w1, h1) = pts[i], pts[i + 1]; d = np.array((x1 - x0, y1 - y0, z1 - z0)); L = np.linalg.norm(d); c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); w, h = (w0 + w1) / 2, (h0 + h1) / 2
        r = (math.degrees(math.asin(d[1] / L)), math.degrees(math.atan2(d[0], d[2])), 0); e = .05 * (i % 2)
        if not cross: m.mid(bone, c, (w, h, L + over), mat, r); continue
        m.mid(bone, c, (w - e, h * round_ - e, L + over), mat, r); m.mid(bone, c, (w * round_ - e, h - e, L + over - .06), mat, r)
        if belly: m.mid(bone, (c[0], c[1] - h * .43, c[2]), (w * round_ * .86, h * .18, L + over - .1), belly, r)
def shag(m, bone, pts, L, w, mat, rng, rot=(0, 0, 0), jit=9, th=1.2):
    """Overlapping locks of fur. pts: [(x, y, z)] or [(x, y, z, turn about y)]."""
    for p in pts: k = rng.uniform(.78, 1.25); strip(m, bone, p[:3], L * k, w * rng.uniform(.85, 1.15), mat, (rot[0] + rng.uniform(-jit, jit), rot[1] + (p[3] if len(p) > 3 else 0) + rng.uniform(-jit, jit), rot[2] + rng.uniform(-jit, jit)), th)
def strip(m, bone, p, L, w, mat, rot=(0, 0, 0), th=1., tip=.55, up=False):
    """A lock, blade or leaf with a body: a wide piece and a narrower end, hanging from p (up: standing on it) and turned about it. x- swings a hanging end to the front."""
    p = tuple(float(v) for v in p)
    for a, b, k, t in ((0, .62, 1, 1), (.54, 1, tip, .8)): y0 = p[1] + a * L if up else p[1] - b * L; m.box(bone, (p[0] - w * k / 2, y0, p[2] - th * t / 2), (w * k, (b - a) * L, th * t), mat, rot, p)
def quill(m, bone, p, L, w, mat, yaw=0., pitch=0., roll=0., th=.7, tip=.62, tipmat=None):
    """A feather that lies flat: from p back (+z), turned to the left by yaw and up by pitch."""
    p = tuple(float(v) for v in p)
    for a, b, k, t, mt in ((0, .64, 1, 1, mat), (.58, 1, tip, .8, tipmat or mat)): m.box(bone, (p[0] - w * k / 2, p[1] - th * t / 2, p[2] + a * L), (w * k, th * t, (b - a) * L), mt, (pitch, yaw, roll), p)
def fan(m, bone, p, rays, mat, web=None, plane='x', w=.9, th=.45, n=2, cut=.86):
    """A fin: rays of [(degrees, length)] from p, with webs between them that are a little shorter. plane 'x': stands along the body (0 = back, 90 = up); 'z': spread to the sides (0 = left, 90 = up); 'y': lies flat (0 = back, 90 = left)."""
    p = np.array(p, float); D = {'x': lambda a: (0, math.sin(a), math.cos(a)), 'z': lambda a: (math.cos(a), math.sin(a), 0), 'y': lambda a: (math.sin(a), 0, math.cos(a))}[plane]
    for i, (a, L) in enumerate(rays):
        d = np.array(D(math.radians(a))); m.limb(bone, p, p + d * L, w, w * .5, mat, n)
        if web and i + 1 < len(rays):
            b, L2 = rays[i + 1]; mid, gap = (a + b) / 2, abs(b - a); K = min(L, L2) * cut
            for r0, r1 in ((.12, .55), (.5, 1.)):
                wide = 2 * K * (r0 + r1) / 2 * math.tan(math.radians(gap / 2)) * 1.04; c = p + np.array(D(math.radians(mid))) * K * (r0 + r1) / 2; l = K * (r1 - r0)
                m.mid(bone, c, *{'x': ((th, wide, l), web, (-mid, 0, 0)), 'z': ((l, wide, th), web, (0, 0, -mid)), 'y': ((wide, th, l), web, (0, mid, 0))}[plane])
def lids(m, bone, x, y, z, s, mat='lid', side=False, rest=.24, tilt=0., tag='', both=True):
    """Upper lids that hang a little and can shut (see blink): a pair at +x and -x, or one eye."""
    if not hasattr(m, 'lid'): m.lid = {}
    for q, k in (S if both else (('', 1),)):
        n = f'lid{tag}{q}'; w, h, d = (s[2], s[1], s[0]) if side else s; b = m.bone(n, bone, (x * k, y + h / 2 + .12, z)); m.box(b, (x * k - w / 2 - .12, y + h / 2 + .12 - h * rest, z - d / 2 - .12), (w + .24, h * rest, d + .24), mat, (0, 0, tilt * k) if tilt else None, (x * k, y + h / 2, z)); m.lid[n] = (1, round(1.12 / rest, 2), 1)
def blink(m, slow=1.):
    """One blink of every lid the model has; the game plays it at moments of its own for each creature."""
    return anim(.24 * slow, {n: {'scale': {0: (1, 1, 1), .07 * slow: v, .15 * slow: v, .24 * slow: (1, 1, 1)}} for n, v in m.lid.items()}, loop=False)
def shut(m): return {n: {'scale': {0.: v}} for n, v in getattr(m, 'lid', {}).items()}

def bat_wing(m, parent, root, arm, fore, fingers, mat='web', bone='bone', thick=1.6):
    """Spread flat to the side in the rest pose. fingers: [(degrees back from straight out, length)], the last one lies nearest to the body."""
    for q, s in S:
        x, y, z = root[0] * s, root[1], root[2]; a = m.bone('wing' + q, parent, (x, y, z)); m.limb(a, (x, y, z), (x + arm * s, y, z), thick * 1.3, thick, bone, 2)
        m.box(a, (min(x, x + arm * s), y, z), (arm, 0, fingers[-1][1] * .8), mat, faces='ud')
        w = m.bone('fore' + q, a, (x + arm * s, y, z)); hx = x + (arm + fore) * s; m.limb(w, (x + arm * s, y, z), (hx, y, z), thick, thick * .8, bone, 2)
        m.box(w, (min(x + arm * s, hx), y - .02, z), (fore, 0, fingers[-1][1] * .92), mat, faces='ud'); m.mid(w, (hx, y + .2, z - .8), (.9, .9, 2.4), 'claw')
        for i, (deg, L) in enumerate(fingers):
            f = m.bone(f'finger{i}' + q, w, (hx, y, z)); r = math.radians(deg); d = (math.cos(r) * s, math.sin(r)); m.limb(f, (hx, y, z), (hx + d[0] * L, y, z + d[1] * L), thick * .6, thick * .35, bone, 2)
            gap = (fingers[i + 1][0] - deg) if i + 1 < len(fingers) else 0
            if gap: wide = 2 * L * math.sin(math.radians(gap / 2)) * 1.02; mid = deg + gap / 2; m.box(f, (hx - wide / 2, y - .03 * (i + 1), z), (wide, 0, L * .97), mat, (0, (90 - mid) * s, 0), (hx, y - .03 * (i + 1), z), faces='ud')
def fold(degs, arm=(0, 62, 74), fore=128, close=None):
    """Joint angles that shut a bat_wing against the body. degs: the finger angles of the wing."""
    out = {}
    for q, s in S:
        out['wing' + q] = (arm[0], -arm[1] * s, arm[2] * s); out['fore' + q] = (0, fore * s, 0) if fore < 0 else (0, -fore * s, 0) if close is None else (0, close * s, 0)
        for i, d in enumerate(degs): out[f'finger{i}' + q] = (0, (d - 100 - 3 * i) * -s * .92, 0)
    return out

# ---------- movement
def wave(n, L, f, cycles=1):
    """n + 1 keys of f(phase 0..tau) over L seconds; loops when cycles is whole."""
    return {i * L / n: tuple(f(TAU * cycles * i / n)) for i in range(n + 1)}
def swing(ax=0, ay=0, az=0, ph=0., mid=(0, 0, 0), L=1., n=8, cycles=1): return wave(n, L, lambda p: (mid[0] + ax * math.sin(p + ph), mid[1] + ay * math.sin(p + ph), mid[2] + az * math.sin(p + ph)), cycles)
def rot(k): return {'rotation': k}
def still(v): return {'rotation': {0.: tuple(v)}}
def anim(L, bones, loop=True, hold=False, base=None):
    """base: {bone: rotation} held where the animation says nothing, added where it does."""
    out = {b: dict(ch) for b, ch in bones.items()}
    for b, v in (base or {}).items():
        if b not in out: out[b] = still(v)
        elif 'rotation' in out[b]: out[b]['rotation'] = {t: (k[0] + v[0], k[1] + v[1], k[2] + v[2], *k[3:]) for t, k in out[b]['rotation'].items()}
        else: out[b]['rotation'] = {0.: tuple(v)}
    return {'loop': loop, 'hold': hold, 'length': L, 'bones': out}
def step(L, reach, bend, ph, n=8, front=False, ankle=0.):
    """Rotation of thigh, shin and foot of one leg over a stride of L seconds. The knee bends while the leg swings forward."""
    k = 1 if front else -1
    return (wave(n, L, lambda p: (reach * math.sin(p + ph), 0, 0)), wave(n, L, lambda p: (k * bend * max(0, -math.cos(p + ph)) ** 1.3, 0, 0)), wave(n, L, lambda p: (-k * ankle * max(0, -math.cos(p + ph)), 0, 0)))
def gait(L, legs, reach, bend, ankle=0., n=8):
    """legs: {name: (phase in turns, is a front leg)}"""
    out = {}
    for q, (ph, front) in legs.items(): a, b, c = step(L, reach, bend, ph * TAU, n, front, ankle); out['thigh' + q] = rot(a); out['shin' + q] = rot(b); out['foot' + q] = rot(c)
    return out
WALK4 = {'_fr': (0, True), '_bl': (.25, False), '_fl': (.5, True), '_br': (.75, False)}
TROT4 = {'_fr': (0, True), '_bl': (.04, False), '_fl': (.5, True), '_br': (.54, False)}
RUN4 = {'_fr': (0, True), '_fl': (.1, True), '_br': (.48, False), '_bl': (.6, False)}
def pose_at(m, anims, name, t): return dict(anim=anims[name], t=t)
