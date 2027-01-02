"""Drawing and model helpers shared by art.py and props.py."""
import json, math
import numpy as np
from PIL import Image, ImageDraw
from kit import MODULE
AS = MODULE / 'assets/hogwarts_saga'
def js(p, o): f = AS / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text((json.dumps(o, separators=(',', ':'), ensure_ascii=False) if 'elements' in o else json.dumps(o, indent=1, ensure_ascii=False)) + '\n', 'utf-8')
def png(n, a):
    f = AS / f'textures/block/{n}.png'; f.parent.mkdir(parents=True, exist_ok=True); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA') if isinstance(a, np.ndarray) else a
    al = im.getchannel('A').point(lambda v: 255 if v > 127 else 0); im.putalpha(al); im.save(f, optimize=True)
def C(h, a=255): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a], float)
def flat(h, w=16, hh=16, n=8, seed=1, a=255): r = np.random.default_rng(seed); t = np.tile(C(h, a), (hh, w, 1)); t[..., :3] += r.integers(-n, n + 1, (hh, w, 1)); return t
ALL = ['up', 'down', 'north', 'south', 'east', 'west']
def el(a, b, t, faces=ALL, uv=None, **k): return {'from': a, 'to': b, 'faces': {f: {'texture': t if isinstance(t, str) else t.get(f, t['*']), **({'uv': uv[f]} if uv and f in uv else {})} for f in faces}, **k}
T = lambda n: f'hogwarts_saga:block/{n}'
def model(n, tex, els, parent='block/block', **k): js(f'models/block/{n}.json', {'parent': parent, **k, 'textures': tex, 'elements': els})
def item(n, m=None): js(f'items/{n}.json', {'model': {'type': 'minecraft:model', 'model': m or T(n)}})
ROT = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
def facing(n, m=None): js(f'blockstates/{n}.json', {'variants': {f'facing={f}': {'model': T(m or n), **({'y': r} if r else {})} for f, r in ROT.items()}})
Q = 8                                                               # every picture is drawn eight times too large and scaled down
class Pad:
    """A canvas in final pixels; shapes may use fractions."""
    def __init__(s, w, h, bg=None): s.w, s.h = w, h; s.im = Image.new('RGBA', (w * Q, h * Q), ('#' + bg) if bg else (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, pts, c): s.d.polygon([(x * Q, y * Q) for x, y in pts], fill='#' + c)
    def e(s, x, y, rx, ry, c): s.d.ellipse([(x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q], fill='#' + c)
    def r(s, x0, y0, x1, y1, c): s.d.rectangle([x0 * Q, y0 * Q, x1 * Q - 1, y1 * Q - 1], fill='#' + c)
    def l(s, pts, c, w=1.0): s.d.line([(x * Q, y * Q) for x, y in pts], fill='#' + c, width=max(1, round(w * Q)), joint='curve'); [s.e(x, y, w / 2, w / 2, c) for x, y in (pts[0], pts[-1])]
    def grad(s, a, b): t = np.linspace(0, 1, s.h * Q)[:, None, None]; s.im.paste(Image.fromarray(np.repeat(C(a) * (1 - t) + C(b) * t, s.w * Q, 1).astype(np.uint8), 'RGBA')); s.d = ImageDraw.Draw(s.im)
    def out(s): return s.im.resize((s.w, s.h), Image.BOX)

class M:
    """A model built from boxes in pixels; the front looks north (-z). Faces are textured at one texel per pixel wherever the box lies, also outside the block (-16 to 32)."""
    def __init__(s, name): s.n, s.e, s.t = name, [], {}
    def b(s, x0, y0, z0, x1, y1, z1, mat, rot=None, glow=0, faces=None, uv=None, **by_face):
        """rot = (axis, angle, (ox, oy, oz)) or {'x':, 'y':, 'z':, 'origin':}. by_face: north='gold' and so on."""
        a, b = [min(p, q) for p, q in ((x0, x1), (y0, y1), (z0, z1))], [max(p, q) for p, q in ((x0, x1), (y0, y1), (z0, z1))]; fs = {}
        if any(v < -17.5 or v > 33.5 for v in a + b): raise ValueError(f'{s.n}: box out of range {a} {b}')
        a, b = [max(-16, min(32, v)) for v in a], [max(-16, min(32, v)) for v in b]                  # the game allows no more
        w, h, d = (b[i] - a[i] for i in range(3))
        for f in faces or ALL:
            t = by_face.get(f, mat); fu, fv = {'north': (w, h), 'south': (w, h), 'east': (d, h), 'west': (d, h)}.get(f, (w, d)); su, sv = min(fu, 16), min(fv, 16)
            ou, ov = {'north': (-b[0], -b[1]), 'south': (a[0], -b[1]), 'east': (-b[2], -b[1]), 'west': (a[2], -b[1]), 'up': (a[0], a[2]), 'down': (a[0], -b[2])}[f]; ou, ov = min(ou % 16, 16 - su), min(ov % 16, 16 - sv)
            q = uv[f] if uv and f in uv else [round(v, 3) for v in (ou, ov, ou + su, ov + sv)]; k = t.strip('@'); s.t[k] = mat_ref(t); fs[f] = {'texture': '#' + k, 'uv': q}
        e = {'from': [round(v, 3) for v in a], 'to': [round(v, 3) for v in b], 'faces': fs}
        if rot: e['rotation'] = {'origin': [round(v, 3) for v in rot[2]], 'axis': rot[0], 'angle': rot[1]} if isinstance(rot, tuple) else rot
        if glow: e['light_emission'] = glow
        s.e.append(e); return s
    def cyl(s, x, z, r, y0, y1, mat, n=2, **k):
        """Round thing: a square and turned squares of the same height; n = 2 makes an octagon, 3 a twelve-sided one."""
        q = r * math.tan(math.pi / (2 * n) if n > 2 else math.pi / 8)
        if n == 2: s.b(x - r, y0, z - q, x + r, y1, z + q, mat, **k); s.b(x - q, y0 + .01, z - r, x + q, y1 - .01, z + r, mat, **k); g = r * .7071; s.b(x - g, y0 + .005, z - g, x + g, y1 - .005, z + g, mat, **k)
        else:
            for i in range(2 * n): s.b(x - r, y0 + .01 * (i % 3), z - q, x + r, y1 - .01 * (i % 3), z + q, mat, rot=('y', 180 / (2 * n) * i, (x, (y0 + y1) / 2, z)), **k)
        return s
    def ball(s, x, y, z, r, mat, **k):
        for a, b, c in ((1, .55, .55), (.55, 1, .55), (.55, .55, 1), (.8, .8, .45), (.45, .8, .8), (.8, .45, .8)): s.b(x - r * a, y - r * b, z - r * c, x + r * a, y + r * b, z + r * c, mat, **k)
        return s
    def save(s, particle=None, gui=None, ground=.4):
        t = {**s.t, 'particle': s.t.get(particle) or next(iter(s.t.values()))}; p = t['particle']; t['particle'] = p['sprite'] if isinstance(p, dict) else p
        lo, hi = [min(e['from'][i] for e in s.e) for i in range(3)], [max(e['to'][i] for e in s.e) for i in range(3)]; big = max(hi[i] - lo[i] for i in range(3)); c = [8 - (lo[i] + hi[i]) / 2 for i in range(3)]; g = round(min(.625, 10.5 / big), 3) if gui is None else gui
        fit = lambda k, r, y=0: {'rotation': r, 'translation': [round(v, 2) for v in shift(c, r, k, y)], 'scale': [round(k, 3)] * 3}
        js(f'models/block/{s.n}.json', {'parent': 'block/block', 'textures': t, 'elements': s.e, 'display': {'gui': fit(g, [30, 225, 0]), 'ground': fit(round(min(.4, 9 / big), 3), [0, 0, 0], 2), 'fixed': fit(round(min(.8, 14 / big), 3), [0, 180, 0]),
           'thirdperson_righthand': fit(round(min(.375, 8 / big), 3), [75, 45, 0], 2.5), 'firstperson_righthand': fit(round(min(.4, 8.5 / big), 3), [0, 225, 0]), 'firstperson_lefthand': fit(round(min(.4, 8.5 / big), 3), [0, 45, 0])}}); return s
def shift(c, r, k, y):
    """Moves the middle of a model that is larger than its block back to the middle of the picture."""
    v = [q * k for q in c]
    for ax, i, j in ((2, 0, 1), (1, 2, 0), (0, 1, 2)): a = math.radians(r[ax]); v[i], v[j] = v[i] * math.cos(a) - v[j] * math.sin(a), v[i] * math.sin(a) + v[j] * math.cos(a)
    v[1] += y; return [max(-80, min(80, q)) for q in v]
VAN = {}                                                            # short names of the game's own textures
SEE = set()                                                         # own textures that are translucent
def mat_ref(m): return T(m[1:]) if m[0] == '@' else 'minecraft:block/' + VAN[m] if m in VAN else {'sprite': T('p_' + m), 'force_translucent': True} if m in SEE else T('p_' + m)

def relief(m, tex, mask, x0, y1, sx, sy, z0, z1, step=2, tw=None, th=None):
    """Raises a drawn figure: boxes along the rows of `mask` (picture rows, top first) with the picture on their fronts. (x0, y1) is the picture's upper left corner seen from the front (so x falls to the right), sx and sy pixels of the model per picture pixel."""
    h, w = mask.shape; tw, th = tw or w, th or h; rows = []
    for r in range(0, h, step):
        q = np.flatnonzero(mask[r:r + step].any(0))
        if not len(q): continue
        for run in np.split(q, np.flatnonzero(np.diff(q) > 2) + 1):
            a, b = int(run[0]), int(run[-1]) + 1; last = next((t for t in rows if t[3] == r and abs(t[0] - a) <= 1 and abs(t[1] - b) <= 1), None)
            if last: last[0], last[1], last[3] = min(a, last[0]), max(b, last[1]), min(h, r + step)
            else: rows.append([a, b, r, min(h, r + step)])
    for a, b, r0, r1 in rows:
        U, V = 16 / tw, 16 / th; e = min(b - a, 1); m.b(x0 - b * sx, y1 - r1 * sy, z0, x0 - a * sx, y1 - r0 * sy, z1, tex, faces=['north', 'east', 'west', 'up', 'down'],
            uv={'north': [a * U, r0 * V, b * U, r1 * V], 'east': [a * U, r0 * V, (a + e) * U, r1 * V], 'west': [(b - e) * U, r0 * V, b * U, r1 * V], 'up': [a * U, r0 * V, b * U, (r0 + 1) * V], 'down': [a * U, (r1 - 1) * V, b * U, r1 * V]})
    return m
class Big(M):
    """A model larger than three blocks: boxes in pixels without a limit, handed out to block cells when saved."""
    def b(s, *a, **k): s.raw = getattr(s, 'raw', []); s.raw.append((a, k)); return s
    def part(s, name, cx, cy):
        """The boxes whose middle lies in the block at (cx, cy)."""
        m = M(name)
        for a, k in getattr(s, 'raw', []):
            x, y = (a[0] + a[3]) / 2, (a[1] + a[4]) / 2
            if (int(x // 16), int(y // 16)) != (cx, cy): continue
            k = dict(k); r = k.get('rot') or (a[7] if len(a) > 7 else None); o = (-16 * cx, -16 * cy, 0); q = [a[i] + o[i % 3] for i in range(6)]
            if isinstance(r, tuple): r = (r[0], r[1], tuple(r[2][i] + o[i] for i in range(3)))
            elif r: r = {**r, 'origin': [r['origin'][i] + o[i] for i in range(3)]}
            k['rot'] = r; m.b(*q, a[6], **k)
        return m
