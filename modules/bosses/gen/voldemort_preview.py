"""Pictures of Voldemort with everything round him. python voldemort_preview.py <work dir> <out dir> [draft]

What is real: model, textures, animations, the sums of client/Cloth.java and of VoldemortRenderer, and every smoke, wisp, shadow and burst: those quads come out of the game's own drawing code
(vfx/test/DreadScene.java) and are only filled in here. What is an approximation: the place, the light on it, the sort of the smoke against itself, and the numbers of the light, colour and edge effects,
which repeat Presence.tint, dread.fsh and Presence.draw by hand. No picture here was taken in the game."""
import math, os, subprocess, sys
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
import geo, sculpt, voldemort as V
from geo import rad
W_ = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); DRAFT = 'draft' in sys.argv; W_.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); MODULES = Path(__file__).resolve().parents[2]
ATLAS = np.asarray(Image.open(MODULES / 'vfx/assets/hogwarts_saga/textures/fx/atlas.png').convert('RGBA')).astype(np.float64) / 255
EDGE, FROST = (np.asarray(Image.open(MODULES / f'vfx/assets/hogwarts_saga/textures/fx/{n}.png').convert('RGBA'))[..., 3] / 255. for n in ('edge', 'frost'))

@njit(cache=True)
def fill(P, U, C, tex, zb, img, mode):
    """mode 0: solid, writes depth. 1: covers. 2: adds. 3: covers with the picture's own alpha, on the surface itself. C: light or colour per corner."""
    H, W = zb.shape; th, tw = tex.shape[:2]; eps = 1.0015 if mode == 3 else 1.0
    for q in range(P.shape[0]):
        for tri in range(2):
            a, b, c = (0, 1, 2) if tri == 0 else (0, 2, 3)
            if P[q, a, 2] <= .05 or P[q, b, 2] <= .05 or P[q, c, 2] <= .05: continue
            x0, y0, x1, y1, x2, y2 = P[q, a, 0], P[q, a, 1], P[q, b, 0], P[q, b, 1], P[q, c, 0], P[q, c, 1]; D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(D) < 1e-9: continue
            for y in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
                for x in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                    px, py = x + .5, y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / D; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / D; w0 = 1 - w1 - w2
                    if w0 < 0 or w1 < 0 or (w2 < 0 if tri == 0 else w2 <= 0): continue
                    k0, k1, k2 = w0 / P[q, a, 2], w1 / P[q, b, 2], w2 / P[q, c, 2]; z = 1 / (k0 + k1 + k2)
                    if z >= zb[y, x] * eps: continue
                    u = z * (k0 * U[q, a, 0] + k1 * U[q, b, 0] + k2 * U[q, c, 0]); v = z * (k0 * U[q, a, 1] + k1 * U[q, b, 1] + k2 * U[q, c, 1]); i, j = min(th - 1, max(0, int(v))), min(tw - 1, max(0, int(u)))
                    al = tex[i, j, 3]
                    if mode == 0:
                        if al < .1: continue
                        zb[y, x] = z
                        for m in range(3): img[y, x, m] = tex[i, j, m] * (k0 * C[q, a, m] + k1 * C[q, b, m] + k2 * C[q, c, m]) * z
                        continue
                    al *= z * (k0 * C[q, a, 3] + k1 * C[q, b, 3] + k2 * C[q, c, 3])
                    if al < .003: continue
                    for m in range(3): s = tex[i, j, m] * z * (k0 * C[q, a, m] + k1 * C[q, b, m] + k2 * C[q, c, m]) * al; img[y, x, m] = min(1., img[y, x, m] * (1. if mode == 2 else 1 - al) + s)
class Cam:
    def __init__(s, pos, yaw, pitch, fov, size): s.pos, s.yaw, s.pitch, s.fov, s.size = np.array(pos, float), yaw, pitch, fov, size; a, b = rad(yaw), rad(pitch); s.f = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); s.r = np.cross(s.f, [0, 1, 0]); s.r /= np.linalg.norm(s.r); s.u = np.cross(s.r, s.f)
    def see(s, Q): v = Q; z = v @ s.f; zz = np.where(np.abs(z) < 1e-6, 1e-6, z); k = math.tan(rad(s.fov) / 2); W, H = s.size; return np.stack([(v @ s.r / zz / (k * W / H) + 1) * W / 2, (1 - v @ s.u / zz / k) * H / 2, z], -1)
def look(pos, at): d = np.array(at, float) - pos; return math.degrees(math.atan2(-d[0], d[2])), math.degrees(-math.atan2(d[1], math.hypot(d[0], d[2])))

# ---------- a place: a dark cloister at dusk, made of plain stone. Light comes from the sky and from candles
def stone(seed, base=(98, 98, 104), n=16):
    r = np.random.default_rng(seed); a = np.zeros((n, n, 4)); a[..., 3] = 1; v = r.uniform(.84, 1.08, (n, n)); 
    for y in range(0, n, 8):
        v[y] *= .66; o = 4 if y else 0
        for x in range(o, n, 8): v[y:y + 8, x] *= .68
    a[..., :3] = np.array(base) / 255 * v[..., None]; return a
FLOOR, WALL = stone(5, (92, 93, 96)), stone(9, (104, 101, 104)); CANDLE = np.ones((4, 4, 4)); CANDLE[..., :3] = (.92, .87, .74)
SKY = np.array([.060, .070, .120]); HORIZON = np.array([.20, .165, .215])
def boxes(L):
    out = []
    for x0, y0, z0, x1, y1, z1, t in L:
        for (ax, bx, cx) in ((0, 1, 2), (2, 1, 0), (0, 2, 1)):
            lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float)
            for side in (0, 1):
                nu, nv = max(1, int(round(hi[ax] - lo[ax]))), max(1, int(round(hi[bx] - lo[bx])))
                for i in range(nu):
                    for j in range(nv):
                        q = np.zeros((4, 3)); u = [lo[ax] + (hi[ax] - lo[ax]) * (i + k) / nu for k in (0, 1)]; v = [hi[bx] - (hi[bx] - lo[bx]) * (j + k) / nv for k in (0, 1)]
                        for k, (a, b) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): q[k, ax], q[k, bx], q[k, cx] = u[a], v[b], (lo, hi)[side][cx]
                        n = np.zeros(3); n[cx] = 1 if side else -1; out.append((q, n, t))
    return out
def place(candles):
    L = [(-9, 0, -12, 9, 9, -11, 1)]
    for z in (-9, -4, 1, 6, 11, 17, 23, 29):
        for s in (-1, 1): L.append((s * 5 - .75, 0, z - .75, s * 5 + .75, 7, z + .75, 1))
    for s in (-1, 1): L.append((min(s * 5.75, s * 7), 5, -11, max(s * 5.75, s * 7), 7, 34, 1))
    q = boxes(L); q += [(np.array([(x, 0, z), (x + 1, 0, z), (x + 1, 0, z + 1), (x, 0, z + 1)], float), np.array([0, 1., 0]), 0) for x in range(-16, 16) for z in range(-12, 42)]
    q += [(k, n, 2) for c, _ in candles for k, n, _ in boxes([(c[0] - .06, c[1] - .35, c[2] - .06, c[0] + .06, c[1], c[2] + .06, 2)])]; return q
def paint(cam, m, skin, anim, t, dread, k, *, flare=None, candles=(), out=(), quads=None, at=(0, 0, 0), extra=None, body=True, speed=0., green=0., spent=False, near=8., gaze=None, sky=1., deep=0.):
    """k: Presence.shown. candles: places with a flame. out: burnt out ones."""
    W, H = cam.size; zb = np.full((H, W), 1e9); ys = np.linspace(1, -1, H)[:, None] * math.tan(rad(cam.fov) / 2) - math.tan(rad(cam.pitch)); h = np.clip(ys * 1.6 + .06, 0, 1)[..., None]; img = np.broadcast_to(HORIZON * (1 - h) + SKY * h, (H, W, 3)).copy() * sky; img = img * (1 - .45 * k) + np.array([.02, .02, .035]) * .45 * k; img = img * (1 - .6 * green) + np.array([.06, .5, .18]) * .6 * green
    block = np.array([1.0, .78, .52]) * [1 - .24 * k, 1 - .22 * k, 1 - .15 * k] * (1 - .45 * deep); block = block * (1 - .8 * green) + np.array([.35, 1, .5]) * .8 * green; air = np.array([.42, .45, .57]) * (1 - .08 * k) * [1 - .13 * k, 1 - .10 * k, 1 - .05 * k] * sky * (1 - .45 * deep); air = air * (1 - .85 * green) + np.array([.35, 1, .5]) * .75 * green
    def light(P, n):
        l = np.broadcast_to(air, P.shape).copy()
        for c, a in candles: d = np.linalg.norm(P - c, axis=-1); l += a * block * (np.clip(1 - d / 13, 0, 1) ** 2.2)[..., None] * .95
        return l * (.6 + .25 * n[..., 1:2] + .15 * np.abs(n[..., 2:3]))
    S = place([*candles, *[(c, 0) for c in out]])
    for i, tex in enumerate((FLOOR, WALL, CANDLE)):
        q = [s for s in S if s[2] == i]
        if not q: continue
        P = np.stack([s[0] for s in q]); N = np.stack([s[1] for s in q])[:, None].repeat(4, 1); n = tex.shape[0]; U = np.broadcast_to(np.array([(0, 0), (n, 0), (n, n), (0, n)], float), (len(q), 4, 2)).copy(); fill(cam.see(P - cam.pos), U, light(P, N), tex, zb, img, 0)
    fog = np.array([.10, .10, .145]) * sky; fog = fog * (1 - .4 * k) + np.array([.05, .055, .08]) * .4 * k; fog = fog * (1 - .6 * green) + np.array([.08, .55, .2]) * .6 * green; f = np.clip((zb - 8) / 60, 0, 1)[..., None] * (zb < 1e8)[..., None]; img = img * (1 - f) + fog * f
    if body:
        a = anim; fl = sample_flare(a, t) if flare is None else flare; ex = V.cloth(m, t * 20 + 31, (.1 if spent else 1 + fl / 40), fl, speed); 
        for b, r in (extra or {}).items(): ex[b] = tuple(np.add(ex.get(b, (0, 0, 0)), r))
        far = np.clip((near - 5) / 25, 0, 1); a2 = a if 'gaze' not in m.bones else {**a, 'bones': {**a['bones'], 'gaze': {'scale': {0: (.85 + far * .7, .85 + far * 1.5, 1)}}}}
        qs = geo.pose(m, a2, t, ex); P = np.stack([c for c, _ in qs]) + np.array(at); U = np.stack([u for _, u in qs]); n = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; dirs = np.abs(n @ np.array([.2, .8, -.55])) * .5 + np.clip(n @ np.array([.16, .72, .67]), 0, 1) * .5; mid = np.array(at) + [0, 1.6, 0]
        l = light(mid[None], np.array([[0, 1., 0]]))[0] / .85; l = np.maximum(l, block * (.14 if spent else .62)); C = (l * (.42 + .62 * dirs)[:, None])[:, None].repeat(4, 1); see = cam.see(P - cam.pos); base = np.asarray(skin.img, np.float64) / 255; fill(see, U, C, base, zb, img, 0)
        if not spent: g = np.asarray(skin.glow, np.float64) / 255; order = np.argsort(-see[..., 2].mean(1)); fill(see[order], U[order], np.ones((len(see), 4, 4)), g, zb, img, 3)
    if quads is not None and len(quads):
        q = quads; P = q[:, 1:].reshape(-1, 4, 9); n = ATLAS.shape[0]
        for mode, layer in ((1, 1), (2, 0)): s = q[:, 0] == layer; fill(cam.see(P[s][..., :3].astype(float)), P[s][..., 3:5].astype(float) * n, P[s][..., 5:9].astype(float) / 255, ATLAS, zb, img, mode)
    for c, a in candles: glow_dot(cam, zb, img, c, a)
    return post(img, k, green)
def sample_flare(a, t): p = a['bones'].get('flare', {}).get('position'); return abs(geo.sample(p, t)[0]) if p else 0
def glow_dot(cam, zb, img, c, a):
    x, y, z = cam.see(np.array(c, float) + [0, .07, 0] - cam.pos)
    if z < .1: return
    H, W = zb.shape; s = H / 2 / math.tan(rad(cam.fov) / 2) / z; Y, X = np.mgrid[0:H, 0:W]; d = np.hypot((X - x) / s, (Y - y) / s); free = zb > z - .2; img += (np.clip(1 - d / .055, 0, 1)[..., None] ** .5 * [1, .86, .5] + np.clip(1 - d / .5, 0, 1)[..., None] ** 3 * np.array([.55, .32, .12]) * .5) * a * free[..., None]
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def post(img, k, green):
    """dread.fsh and the edges of Presence.draw."""
    H, W = img.shape[:2]; img = np.clip(img, 0, 1); s = round(k * 6) / 6; hi, lo = img.max(2), img.min(2); l = img @ np.array([.299, .587, .114]); pure = smooth(.42, .72, hi) * smooth(.45, .75, (hi - lo) / np.maximum(hi, .001)); grey = l[..., None] * (1 + (np.array([.90, .97, 1.06]) - 1) * s); dead = img + (grey - img) * .70 * s; dead = dead + (dead * dead * (3 - 2 * dead) - dead) * .12 * s
    Y, X = np.mgrid[0:H, 0:W]; d = np.hypot((X + .5) / W - .5, (Y + .5) / H - .5) * 1.414; dead *= 1 - .16 * s * smooth(.4, 1.05, d)[..., None]; img = dead + (img - dead) * pure[..., None]
    e, f = (np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((W, H), Image.NEAREST)) / 255. for q in (EDGE, FROST))
    def over(a, c): nonlocal img; img = img * (1 - a[..., None]) + np.array(c) * a[..., None]
    over(e * k * .3, (.008, .008, .016)); 
    if k > .55: over(f * (k - .55) * .4, (.75, .83, .89))
    if green > 0: over(np.full((H, W), green * .16), (.17, 1, .42)); over(e * green * .5, (.1, .82, .31))
    return np.clip(img, 0, 1)
def picture(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 1.12) * 255).astype(np.uint8))

NOTE = 'PREVIEW, not taken in the game. Real: model, textures, animations, and every smoke, wisp, shadow and burst (quads from the mod\'s own engine). Approximated by hand: the place and its light, light dimming, loss of colour, frost and dark at the screen edge.'
def font(n, bold=False):
    for f in (('segoeuib.ttf' if bold else 'segoeui.ttf'), ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')):
        try: return ImageFont.truetype(f, n)
        except OSError: pass
    return ImageFont.load_default(n)
def poster(path, title, rows, width=3600, note=NOTE):
    """rows: (heading, [(picture, caption)]); every row fills the width."""
    g, parts = 14, []; big, head, cap = font(64, True), font(38, True), font(28)
    for h, l in rows: i = [Image.open(p).convert('RGB') if isinstance(p, (str, Path)) else p for p, _ in l]; H = int((width - g * (len(i) + 1)) / sum(x.width / x.height for x in i)); parts.append((h, [(x.resize((int(x.width * H / x.height), H), Image.LANCZOS), c) for x, (_, c) in zip(i, l)], H))
    o = Image.new('RGB', (width, 120 + sum(H + 120 for *_, H in parts) + 70), (13, 13, 16)); d = ImageDraw.Draw(o); d.text((g + 6, 22), title, (226, 226, 232), big); y = 120
    for h, l, H in parts:
        d.text((g + 6, y), h, (206, 72, 58), head); y += 56; x = g
        for i, c in l: o.paste(i, (x, y)); d.text((x + 6, y + H + 6), c, (186, 188, 198), cap); x += i.width + g
        y += H + 64
    d.text((g + 6, y + 10), note, (150, 152, 162), cap); o.save(path, optimize=True); print(path, o.size)
# ---------- the scenes
def plain():
    """Heads against grey, in even light."""
    f = dict(size=(900, 900), fov=30, light=1.15, ground=False, pitch=0, bg=(.36, .38, .42)); lids = {}
    def one(m, skin, act, t, yaw, at=(0, 2.42, .45), dist=1.25):
        keep = m.img, m.glow; m.img, m.glow = skin.img, skin.glow; r = sculpt.view(m, A.a[act], t, yaw=yaw, at=at, dist=dist, extra=V.moved(m, A.a[act], t), **f); m.img, m.glow = keep; return r
    return [(one(calm, calm, 'idle', 0, 4), 'Calm: skin, slit nose, closed mouth'), (one(calm, calm, 'idle', 0, 38), 'Calm, from the side'), (one(calm, calm, 'laugh', .15, 14), 'Laughing: only now there are teeth'), (one(torn, crack, 'idle', 0, 14), 'Phase 3'), (one(calm, man, 'still', 0, 14, (0, 2.27, .35), 1.4), 'Phase 4: an old man')]
if __name__ == '__main__':
    A = V.anims(); calm, torn, old = V.build(False), V.build(True), V.build(False, True); crack, man = V.cracked(torn), V.man(old); a = A.a; q = .5 if DRAFT else 1; jobs, later = [], []
    CANDLES = [np.array(c, float) for c in ((-4.0, 1.2, -4), (4.0, 1.2, 1), (-4.0, 1.2, 6), (4.0, 1.2, -9), (4.0, 1.2, 11), (-4, 1.2, 17), (4, 1.2, 23))]
    def shot(name, size, pos, at, fov, model, skin, act, t, level, k, burst='-', age=0, walk=0., eyes=None, body=True, green=0., spent=False, yaw=0, tilt=0, reach=9, far=None, off=(), **kw):
        pos = np.array(pos, float); y, p = look(pos, at); size = tuple(int(s * q) for s in size); cam = Cam(pos, y, p, fov, size); e = eyes if eyes is not None else [tuple(pos)]; f = W_ / f'{name}.bin'; jobs.append(f'{f.as_posix().replace(" ", "?")} {level} 240 {pos[0]} {pos[1]} {pos[2]} {y} {p} 2.6 {burst} {age} {walk} .5 | ' + ' '.join(f'{c:.3f}' for v in e for c in v))
        d = np.array(e[0]) - [0, 2.45, 0]; hy = 0 if spent and yaw is None else np.clip(math.degrees(math.atan2(-d[0], d[2])), -78, 78) if yaw == 0 else yaw; hp = np.clip(-math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), -30, 42); extra = {'neck': (hp * .35, hy * .38, 0), 'head': (hp * .65, hy * .62, tilt)}
        lit = [(c, 1.) for c in CANDLES if level == 0 or np.hypot(c[0], c[2]) > reach]; dead = [c for c in CANDLES if not (level == 0 or np.hypot(c[0], c[2]) > reach)]
        later.append((name, lambda: paint(cam, model, skin, a[act], t, None, k, candles=lit, out=dead, quads=np.fromfile(f, '<f4').reshape(-1, 37), extra=extra, body=body, green=green, spent=spent, speed=walk, near=np.linalg.norm(pos - [0, 2, 0]) if far is None else far, **kw)))
    eye = 1.62; E = lambda x, z: (x, eye, z)
    shot('d3', (900, 1000), E(.35, 3), (0, 1.75, 0), 70, calm, calm, 'idle', 4.6, 1, .76, tilt=8)
    shot('d10', (900, 1000), E(.9, 10), (0, 1.7, 0), 42, calm, calm, 'idle', 5, 1, .76, tilt=6)
    shot('d30', (900, 1000), E(.6, 30), (0, 2.0, 0), 34, calm, calm, 'idle', 0, 1, .02)
    shot('full', (900, 1300), E(1.5, 5.2), (0, 1.45, 0), 44, calm, calm, 'idle', 5.2, 1, .7, tilt=7)
    shot('face', (900, 900), (.42, 2.05, 1.75), (0, 2.42, .28), 40, calm, calm, 'idle', 5, 1, .6, tilt=9)
    shot('side', (900, 1300), E(3.7, -1.6), (0, 1.45, .2), 54, calm, calm, 'walk', .5, 1, .7, walk=.12, eyes=[(1, eye, 9)], yaw=8)
    shot('cast', (900, 1000), E(-2.6, 5.4), (0, 1.55, .5), 50, calm, calm, 'cast', .88, 1, .74, eyes=[(.4, eye, 9)], yaw=0)
    shot('laugh', (900, 900), (-.5, 2.0, 2.0), (0, 2.45, .2), 40, calm, calm, 'laugh', .15, 1, .6)
    shot('avada', (900, 1000), E(.8, 7), (0, 2.1, 0), 50, torn, crack, 'avada', 1.26, 3, .95, green=.32)
    shot('p1', (700, 1000), E(1.5, 6), (0, 1.65, 0), 52, calm, calm, 'idle', 5, 1, .74, tilt=6)
    shot('p2', (700, 1000), E(1.5, 6), (0, 1.65, 0), 52, torn, torn, 'idle', 5, 2, .86, tilt=6)
    shot('p3', (700, 1000), E(1.5, 6), (0, 1.65, 0), 52, torn, crack, 'idle', 5, 3, .98, tilt=6)
    shot('p4', (700, 1000), E(1.5, 6), (0, 1.55, 0), 52, calm, man, 'still', 0, 0, 0, spent=True)
    shot('crackface', (900, 900), (-.45, 2.05, 1.85), (0, 2.42, .28), 40, torn, crack, 'idle', 5, 3, .6, tilt=-8)
    I = dict(size=(640, 720), pos=E(.7, 6.2), at=(0, 1.55, 0), fov=52)
    for i, (age, lv, k, body, t) in enumerate(((10, 0, .0, False, 0), (22, 0, .05, False, 0), (28, 0, .1, False, 0), (40, 1, .2, True, .7), (62, 1, .45, True, 1.7), (92, 1, .7, True, 2.6))): shot(f'in{i}', model=calm, skin=calm, act='arrive', t=t, level=lv, k=k, burst='dark_arrival', age=age, body=body, deep=(1., .76, .52, .04, 0, 0)[i], **I)
    shot('step', (640, 720), E(.7, 6.2), (0, 1.55, 0), 52, calm, calm, 'idle', 0, 0, .7, burst='dark_step', age=6, body=False); shot('surge', (640, 720), E(.7, 6.2), (0, 1.55, 0), 52, torn, torn, 'change', 1.42, 2, .8, burst='dark_surge', age=5)
    shot('omen', (640, 720), E(1.4, 19), (0, 1.7, 0), 40, calm, calm, 'idle', 0, 0, 0, burst='figure', body=False)
    only = [x[5:] for x in sys.argv if x.startswith('only=')]; pick = set(only[0].split(',')) if only else None; cls = W_ / 'classes'; cls.mkdir(exist_ok=True); jdk = Path(os.environ.get('SAGA_JDK') or os.environ['JAVA_HOME']) / 'bin'
    (W_ / 'scenes.txt').write_text('\n'.join(j for j, (n, _) in zip(jobs, later) if not pick or n in pick), 'utf-8'); subprocess.run([str(jdk / 'javac'), '-encoding', 'UTF-8', '-d', str(cls), *map(str, (MODULES / 'vfx/java/dev/saga/vfx/engine').glob('*.java')), str(MODULES / 'vfx/test/DreadScene.java')], check=True); subprocess.run([str(jdk / 'java'), '-cp', str(cls), 'DreadScene', str(W_ / 'scenes.txt')], check=True)
    for n, f in later:
        if pick and n not in pick: continue
        picture(f()).save(W_ / f'{n}.png'); print(n)
    if not pick:
        faces = plain(); faces[0][0].save(W_ / 'plain0.png')
        w = lambda n, c: (W_ / f'{n}.png', c); poster(OUT / 'voldemort-new.png', 'Voldemort: new model, looks and aura', [
            ('From eye height at dusk', [w('d3', '3 blocks'), w('d10', '10 blocks'), w('d30', '30 blocks'), w('face', 'Face, close up')]),
            ('The face in plain light, no effects', faces),
            ('Body and movement', [w('full', 'Full body, standing'), w('side', 'Side, gliding forward'), w('cast', 'Casting'), w('laugh', 'Laughing'), w('avada', 'Avada Kedavra: the light turns green')]),
            ('Phases of the last fight', [w('p1', '1: calm'), w('p2', '2: robe torn open, wings'), w('p3', '3: fury, light under the skin'), w('p4', '4: the last duel, only a man'), w('crackface', 'Phase 3, close up')]),
            ('How he arrives', [w('in0', '0.5 s: smoke is drawn in'), w('in1', '1.1 s: it has a face'), w('in2', '1.4 s'), w('in3', '2 s: he unfolds'), w('in4', '3.1 s'), w('in5', '4.6 s: the head comes last')]),
            ('Other moments', [w('step', 'Between two places (teleport)'), w('surge', 'New phase: smoke bursts out'), w('omen', 'Omen: gone at the second look')])])
