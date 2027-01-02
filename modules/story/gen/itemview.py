#!/usr/bin/env python3
"""Draws item models as the game shows them: slot icon, large, in the first and third person hand, on the ground, in a frame. Needs Pillow and numpy.

  python modules/story/gen/itemview.py OUT.png [--mode gui|big|first|third|ground|fixed|prop|all] [--cols 8] [--size 256] name [name ...]      names: module/model, module/model*"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]; MODS = ROOT / 'modules'
sys.path.insert(0, str(Path(__file__).resolve().parent)); from itemkit import turn, view_turn, FACE

_files, _tex = {}, {}
def files():
    if not _files:
        for f in MODS.glob('*/assets/*/models/**/*.json'): p = f.as_posix().split('/assets/')[1]; ns, r = p.split('/models/'); _files[ns + ':' + r[:-5]] = f
    return _files
def model(id_):
    out = {}
    while id_ and id_ in files():
        d = json.loads(files()[id_].read_text('utf-8'))
        for k, v in d.items():
            if k == 'textures': out[k] = {**v, **out.get(k, {})}
            elif k == 'display': out[k] = {**v, **out.get(k, {})}
            else: out.setdefault(k, v)
        id_ = d.get('parent'); id_ = id_ if id_ is None or ':' in id_ else 'minecraft:' + id_
    return out
def texture(id_):
    if id_ not in _tex:
        ns, p = id_.split(':') if ':' in id_ else ('minecraft', id_); f = next(MODS.glob(f'*/assets/{ns}/textures/{p}.png')); _tex[id_] = np.array(Image.open(f).convert('RGBA'), float)
        meta = f.with_name(f.name + '.mcmeta'); an = json.loads(meta.read_text('utf-8')).get('animation') if meta.is_file() else None
        if an is not None: w = _tex[id_].shape[1]; _tex[id_] = _tex[id_][:an.get('height', w), :an.get('width', w)]          # a moving texture: its first picture
    return _tex[id_]
def quads(m, tint=(255, 255, 255)):
    """[(corner, along u, along v, normal, uv, texture, glow, tint)] in blocks, middle at 0."""
    out = []; T = m.get('textures', {})
    def tex(k):
        while isinstance(k, str) and k.startswith('#'): k = T[k[1:]]
        return k['sprite'] if isinstance(k, dict) else k
    for e in m.get('elements', []):
        a, b = np.array(e['from'], float), np.array(e['to'], float); r = e.get('rotation'); R, o = np.eye(3), np.zeros(3)
        if r: o = np.array(r['origin'], float); R = turn((r['x'], r['y'], r['z']) if 'axis' not in r else [r['angle'] if r['axis'] == x else 0 for x in 'xyz'])
        for f, d in e['faces'].items():
            ax, ay, n, corner = FACE[f]; c, du, dv = (np.array(v, float) for v in corner(a, b)); w, h = b[ax] - a[ax], b[ay] - a[ay]; uv = d.get('uv') or {'north': (16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]), 'south': (a[0], 16 - b[1], b[0], 16 - a[1]), 'west': (a[2], 16 - b[1], b[2], 16 - a[1]), 'east': (16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]), 'up': (a[0], a[2], b[0], b[2]), 'down': (a[0], 16 - b[2], b[0], 16 - a[2])}[f]
            out.append(((R @ (c - o) + o - 8) / 16, R @ du * w / 16, R @ dv * h / 16, R @ np.array(n, float), uv, texture(tex(d['texture'])), e.get('light_emission', 0) / 15, tint if 'tintindex' in d else None))
    return out
def display(d):
    d = d or {}; R = view_turn(d.get('rotation', (0, 0, 0))) @ np.diag(d.get('scale', (1, 1, 1))); return R, np.array(d.get('translation', (0, 0, 0)), float) / 16
L0, L1 = (np.array(v) / np.linalg.norm(v) for v in ((.2, 1, -.7), (-.2, 1, .7)))
_q = lambda y, x: turn((0, math.degrees(y), 0)) @ turn((math.degrees(x), 0, 0))
_G = np.diag([1., -1, 1]) @ _q(1.0821041, 3.2375858) @ _q(-.3926991, 2.3561945); GUI = [np.diag([1., -1, 1]) @ _G @ v for v in (L0, L1)]
_F = np.diag([1., -1, 1]) @ _q(-.3926991, 2.3561945); FRONT = [_F @ v for v in (L0, L1)]
def light(n, lights): n = n / np.linalg.norm(n); return min(1, .4 + .6 * sum(max(0, float(n @ l)) for l in lights))

def draw(qs, w, h, scale, lights=(L0, L1), persp=None, bg=None, ss=2):
    """qs in eye space: x right, y up, z to the viewer. scale: dots per unit without perspective; persp: focal length in dots."""
    W, H = w * ss, h * ss; col = np.zeros((H, W, 3)) if bg is None else np.array(bg.convert('RGB').resize((W, H)), float); al = np.zeros((H, W)) if bg is None else np.full((H, W), 255.); Z = np.full((H, W), -1e9); see = []
    for q in qs:
        c, u, v, n, uv, t, glow, tint = q; th, tw = t.shape[:2]; x0, y0, x1, y1 = uv; sub = t[int(min(y0, y1) / 16 * th):max(1, math.ceil(max(y0, y1) / 16 * th)), int(min(x0, x1) / 16 * tw):max(1, math.ceil(max(x0, x1) / 16 * tw)), 3]
        see.append((bool(((sub > 25) & (sub < 250)).any()), float((c + u / 2 + v / 2)[2]), q))
    order = [q for a, z, q in see if not a] + [q for a, z, q in sorted([x for x in see if x[0]], key=lambda x: x[1])]; solid = sum(1 for a in see if not a[0]); f = (persp or scale) * ss
    for k, (c, u, v, n, uv, t, glow, tint) in enumerate(order):
        P = np.array([c, c + u, c + u + v, c + v])
        if persp:
            if P[:, 2].max() > -.05: continue
            if n @ (c + u / 2 + v / 2) >= 0: continue
            S = P[:, :2] / -P[:, 2:] * f
        else:
            if n[2] <= 1e-6: continue
            S = P[:, :2] * f
        S = S * (1, -1) + (W / 2, H / 2); x0, y0 = np.floor(S.min(0)).astype(int); x1, y1 = np.ceil(S.max(0)).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.meshgrid((np.arange(x0, x1) + .5 - W / 2) / f, -(np.arange(y0, y1) + .5 - H / 2) / f)
        if persp:
            M = np.stack([u, v, c], 1)
            if abs(np.linalg.det(M)) < 1e-12: continue
            r = np.stack([X, Y, -np.ones_like(X)], -1) @ np.linalg.inv(M).T; kk = r[..., 2]; ok = kk > 1e-9; kk = np.where(ok, kk, 1); s_, t_ = r[..., 0] / kk, r[..., 1] / kk; z = -1 / kk
        else:
            M = np.stack([u[:2], v[:2]], 1); D = np.linalg.det(M)
            if abs(D) < 1e-12: continue
            r = np.stack([X - c[0], Y - c[1]], -1) @ np.linalg.inv(M).T; s_, t_ = r[..., 0], r[..., 1]; ok = True; z = c[2] + s_ * u[2] + t_ * v[2]
        ok = ok & (s_ >= 0) & (s_ < 1) & (t_ >= 0) & (t_ < 1) & (z > Z[y0:y1, x0:x1])
        if not ok.any(): continue
        th, tw = t.shape[:2]; ui = np.clip(((uv[0] + (uv[2] - uv[0]) * s_) / 16 * tw).astype(int), 0, tw - 1); vi = np.clip(((uv[1] + (uv[3] - uv[1]) * t_) / 16 * th).astype(int), 0, th - 1); px = t[vi, ui]; a = px[..., 3]; ok &= a > 25; q = np.where(a > 250, 1, a / 255) if k >= solid else np.ones_like(a); q = np.where(ok, q, 0)[..., None]
        li = max(light(n, lights), glow); cc = px[..., :3] * li * (1 if tint is None else np.array(tint) / 255); col[y0:y1, x0:x1] = col[y0:y1, x0:x1] * (1 - q) + cc * q; al[y0:y1, x0:x1] = np.maximum(al[y0:y1, x0:x1], 255 * q[..., 0] if bg is None else 255); Z[y0:y1, x0:x1] = np.where(ok, z, Z[y0:y1, x0:x1])
    im = np.dstack([col, al]); im[..., :3] *= im[..., 3:] / 255; im = im.reshape(h, ss, w, ss, 4).mean((1, 3)); a = im[..., 3:]; im[..., :3] = np.where(a > 0, im[..., :3] / np.maximum(a, 1e-6) * 255, 0); return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA')
def move(qs, R, t, k=1.): N = np.linalg.inv(R).T; return [(R @ c + t, R @ u, R @ v, N @ n / np.linalg.norm(N @ n), *r) for c, u, v, n, *r in qs]
def rx(a): return turn((a, 0, 0))
def ry(a): return turn((0, a, 0))
def cube(a, b, colour):
    t = np.zeros((1, 1, 4)); t[0, 0] = (*colour, 255); out = []
    for f, (ax, ay, n, corner) in FACE.items(): c, du, dv = (np.array(v, float) for v in corner(np.array(a, float), np.array(b, float))); w, h = b[ax] - a[ax], b[ay] - a[ay]; out.append((c / 16, du * w / 16, dv * h / 16, np.array(n, float), (0, 0, 16, 16), t, 0, None))
    return out
def slab(w, h, top=(92, 104, 128), low=(52, 60, 78)):
    y = np.linspace(0, 1, h)[:, None, None]; return Image.fromarray(np.broadcast_to(np.array(top) * (1 - y) + np.array(low) * y, (h, w, 3)).astype(np.uint8), 'RGB')
def shot(id_, mode='gui', size=256, tint=(255, 255, 255), bg=True):
    m = model(id_); d = m.get('display', {}); q = quads(m, tint); back = slab(size, size) if bg else None
    if mode in ('gui', 'big'): R, t = display(d.get('gui')); im = draw(move(q, R, t), size, size, size * (.94 if mode == 'big' else 1), FRONT if m.get('gui_light') == 'front' else GUI); return im if not bg else Image.alpha_composite(back.convert('RGBA'), im)
    if mode == 'first':
        R, t = display(d.get('firstperson_righthand')); q = move(q, R, t + np.array([.56, -.52, -.72])); return draw(q, size * 16 // 10, size, 0, persp=size / 2 / math.tan(math.radians(35)), bg=slab(size * 16 // 10, size))
    if mode == 'third':
        R, t = display(d.get('thirdperson_righthand')); q = move(q, R, t); A = rx(-18); q = move(q, rx(-90) @ ry(180), np.array([1 / 16, .125, -.625]) @ (rx(-90) @ ry(180)).T); skin, coat, leg = (198, 150, 116), (58, 56, 72), (44, 44, 60)
        arm = cube((-3, -2, -2), (1, 10, 2), coat)[:0] + cube((-3, -2, -2), (1, 7, 2), coat) + cube((-3, 7, -2), (1, 10, 2), skin); q = move(q + arm, A, np.array([-5, 2, 0]) / 16)
        q += cube((-4, -8, -4), (4, 0, 4), skin) + cube((-4.2, -8.3, -3.6), (4.2, -4, 4.3), (74, 50, 34)) + cube((-4, 0, -2), (4, 12, 2), coat) + move(cube((-1, -2, -2), (3, 10, 2), coat), rx(6), np.array([5, 2, 0]) / 16) + cube((-3.9, 12, -2), (.1, 24, 2), leg) + cube((-.1, 12, -2), (3.9, 24, 2), leg)
        q = move(q, np.diag([-1., -1, 1]), np.array([0, 1.501, 0])); q = move(q, np.eye(3), np.array([0, -1.02, 0])); q = move(q, rx(14) @ ry(180 + 32), np.zeros(3)); return draw(q, size, size, size / 1.55, bg=back)
    if mode == 'ground': R, t = display(d.get('ground')); q = move(q, R, t); lo = min(min((c + a * u + b * v)[1] for a in (0, 1) for b in (0, 1)) for c, u, v, *_ in q); q = move(q, np.eye(3), np.array([0, -lo, 0])); q += cube((-8, -1, -8), (8, 0, 8), (112, 108, 104)); q = move(q, rx(28) @ ry(205), np.array([0, -.12, 0])); return draw(q, size, size, size / 1.5, bg=back)
    if mode == 'prop':                                                                  # a thing of a scene, seen from a little above and to the side, as large as it fits
        q = move(q, rx(20) @ ry(180 + 28), np.zeros(3)); P = np.array([c + a * u + b * v for c, u, v, *_ in q for a in (0, 1) for b in (0, 1)]); lo, hi = P.min(0), P.max(0); return draw(move(q, np.eye(3), -(lo + hi) / 2), size, size, size * .92 / max(hi[0] - lo[0], hi[1] - lo[1]), bg=back)
    if mode == 'fixed': R, t = display(d.get('fixed')); q = move(move(q, R, t), np.eye(3) * .5, np.array([0, 0, -.06])); q = [(c, u, v, n, *r) for c, u, v, n, *r in q] + cube((-6, -6, 0), (6, 6, 1), (150, 116, 78)); q = move(q, rx(8) @ ry(180 + 18), np.zeros(3)); return draw(q, size, size, size / .95, bg=back)
def worn(kind, skin='', size=300, yaw=32, step=0, extra=()):
    """A figure that wears the parts worn/<kind>_<part><skin>, placed as Renderers.Clothes does it. step: how far the legs swing, in degrees. extra: more part names."""
    Z, skin_, leg = np.diag([-1., -1, 1]), (198, 150, 116), (44, 44, 60); q = cube((-4, -8, -4), (4, 0, 4), skin_) + cube((-4.2, -8.3, -3.6), (4.2, -4, 4.3), (74, 50, 34)) + cube((-4, 0, -2), (4, 12, 2), leg)
    J = {'body': ((0, 0, 0), 0), 'sleeve_right': ((-5, 2, 0), -step * .7), 'sleeve_left': ((5, 2, 0), step * .7), 'skirt_right': ((0, 12, 0), step * .55), 'skirt_left': ((0, 12, 0), -step * .55)}
    for x, a, s_ in ((-1, (-3, -2, -2), step), (1, (-1, -2, -2), -step)): q += move(cube(a, (a[0] + 4, 10, 2), skin_), rx(-s_ * .7), np.array([5 * x, 2, 0]) / 16) + move(cube((-2, 0, -2), (2, 12, 2), leg), rx(s_), np.array([1.9 * x, 12, 0]) / 16)
    for n in [f'{kind}_{p}{skin}' for p in J] + list(extra):
        p = next(p for p in J if p in n); at, a = J[p]; q += move(move(quads(model('hogwarts_saga:item/worn/' + n)), Z, np.zeros(3)), rx(a), np.array(at) / 16)
    q = move(q, np.diag([-1., -1, 1]), np.array([0, 1.501, 0])); q = move(q, np.eye(3), np.array([0, -1.02, 0])); return draw(move(q, rx(10) @ ry(180 + yaw), np.zeros(3)), size, size, size / 2.25, bg=slab(size, size))
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s) if Path('C:/Windows/Fonts/segoeui.ttf').exists() else ImageFont.load_default()
def names(args):
    out = []
    for a in args:
        mod, _, pat = a.partition('/'); base = f'{MODS.as_posix()}/{mod}/assets/hogwarts_saga/models/item/'
        got = [f.as_posix()[len(base):-5] for f in sorted(Path(base).glob(pat + '.json'))]; out += [(mod, g) for g in got]
        if not got: print('nothing for', a)
    return out
def main(a):
    o = {'--mode': 'big', '--cols': '8', '--size': '200'}; pos = []
    while a:
        x = a.pop(0)
        if x in o: o[x] = a.pop(0)
        else: pos.append(x)
    out, ns = pos[0], names(pos[1:]); size, cols = int(o['--size']), int(o['--cols']); modes = ['big', 'first', 'third', 'ground', 'fixed'] if o['--mode'] == 'all' else [o['--mode']]; tiles = []
    for mod, n in ns:
        for m in modes: tiles.append((n if m == modes[0] else m, shot('hogwarts_saga:item/' + n, m, size)))
    w = max(t.width for _, t in tiles) + 6; h = size + 22; im = Image.new('RGB', (cols * w, -(-len(tiles) // cols) * h), (28, 30, 38)); d = ImageDraw.Draw(im)
    for i, (n, t) in enumerate(tiles): x, y = i % cols * w, i // cols * h; im.paste(t.convert('RGB'), (x + 3, y + 3)); d.text((x + 6, y + size + 2), n, fill=(232, 224, 206), font=FONT(13))
    im.save(out); print(out, im.size)
if __name__ == '__main__': main(sys.argv[1:])
