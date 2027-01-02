"""Drawing and model helpers for props.py. The box and picture helpers are the castle module's; turning, joining and cutting up whole models is ours."""
import json, math
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
MODULE = Path(__file__).resolve().parent.parent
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
        for e in s.e:
            if 'rotation' in e and any(v < -16 or v > 32 for v in e['from'] + e['to']):                 # the same box, turned about its own middle: then it lies within the limits before the turn too
                c = centre(e); h = (np.array(e['to']) - np.array(e['from'])) / 2; r = e['rotation']; e['rotation'] = {**r, 'origin': [round(float(v), 3) for v in c]}; e['from'], e['to'] = [round(float(v), 3) for v in c - h], [round(float(v), 3) for v in c + h]
            if any(v < -18.6 or v > 34.6 for v in e['from'] + e['to']):
                if any(not -14 < v < 30 for v in centre(e)): raise ValueError(f"{s.n}: box out of range {e['from']} {e['to']}")
                print(f'{s.n}: a box loses its end,', e['from'], e['to'])
            e['from'], e['to'] = [max(-16, min(31.9, v)) for v in e['from']], [min(32, max(-15.9, v)) for v in e['to']]                  # the game allows no more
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
def mat_ref(m): return T(m[1:]) if m[0] == '@' else 'minecraft:block/' + VAN[m] if m in VAN else {'sprite': T('g_' + m), 'force_translucent': True} if m in SEE else T('g_' + m)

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

# ---------- whole models: turn, move, join, cut
def mat3(r):
    """Rotation matrix of an element's rotation, in the game's order (z, then y, then x from the left)."""
    R = np.eye(3)
    for ax in 'zyx':
        g = r.get(ax, 0) if 'axis' not in r else (r['angle'] if r['axis'] == ax else 0)
        if g: c, q = math.cos(math.radians(g)), math.sin(math.radians(g)); R = R @ np.array({'x': [[1, 0, 0], [0, c, -q], [0, q, c]], 'y': [[c, 0, q], [0, 1, 0], [-q, 0, c]], 'z': [[c, -q, 0], [q, c, 0], [0, 0, 1]]}[ax])
    return R
def angles(R):
    y = math.asin(max(-1, min(1, -R[2, 0])))
    if abs(R[2, 0]) < .9999: x, z = math.atan2(R[2, 1], R[2, 2]), math.atan2(R[1, 0], R[0, 0])
    else: x, z = 0, math.atan2(-R[0, 1], R[1, 1])
    return {k: round(math.degrees(v), 3) for k, v in zip('xyz', (x, y, z))}
def moved(m, d=(0, 0, 0), turn=None, about=(8, 8, 8), scale=1, name=None):
    """A copy of the model, scaled and turned about a point, then shifted. turn = ('y', 30) or {'x':, 'y':, 'z':}."""
    o = M(name or m.n); o.t = dict(m.t); S = mat3({turn[0]: turn[1]} if isinstance(turn, tuple) else turn) if turn else np.eye(3); c = np.array(about, float)
    for e in m.e:
        f, t = (c + (np.array(e[k], float) - c) * scale for k in ('from', 'to')); n = {**e}
        if turn is None and 'rotation' not in e: n['from'], n['to'] = [round(float(v), 3) for v in f + d], [round(float(v), 3) for v in t + d]
        else:
            r = e.get('rotation'); q = c + (np.array(r['origin'], float) - c) * scale if r else (f + t) / 2; R = S @ (mat3(r) if r else np.eye(3)); new = S @ (q - c) + c + np.array(d, float); k = new - q
            n['from'], n['to'] = [round(float(v), 3) for v in f + k], [round(float(v), 3) for v in t + k]; n['rotation'] = {'origin': [round(float(v), 3) for v in new], **angles(R)}
            if max(abs(v) for a, v in n['rotation'].items() if a != 'origin') < .01: del n['rotation']
        o.e.append(n)
    return o
def join(name, *ms):
    o = M(name)
    for m in ms: o.t.update(m.t); o.e += m.e
    return o
def centre(e):
    c = (np.array(e['from'], float) + np.array(e['to'], float)) / 2; r = e.get('rotation')
    return c if not r else mat3(r) @ (c - np.array(r['origin'], float)) + np.array(r['origin'], float)
def corners(e):
    f, t = np.array(e['from'], float), np.array(e['to'], float); p = np.array([[x, y, z] for x in (f[0], t[0]) for y in (f[1], t[1]) for z in (f[2], t[2])]); r = e.get('rotation')
    return p if not r else (p - np.array(r['origin'], float)) @ mat3(r).T + np.array(r['origin'], float)
def bounds(m): p = np.concatenate([corners(e) for e in m.e]); return p.min(0), p.max(0)
def middle(e):
    """The same element, turned about its own middle."""
    if 'rotation' not in e: return e
    c = centre(e); h = (np.array(e['to'], float) - np.array(e['from'], float)) / 2; return {**e, 'from': [round(float(v), 3) for v in c - h], 'to': [round(float(v), 3) for v in c + h], 'rotation': {**e['rotation'], 'origin': [round(float(v), 3) for v in c]}}
def pieces(es, most=32.2):
    """Boxes longer than two blocks become two or more."""
    out = []
    for e in es:
        d = np.array(e['to'], float) - np.array(e['from'], float); k = int(d.argmax()); n = math.ceil(d[k] / most)
        for i in range(n):
            q = {**e, 'from': list(e['from']), 'to': list(e['to'])}
            if n > 1: q['from'][k] = round(e['from'][k] + d[k] * i / n, 3); q['to'][k] = round(e['from'][k] + d[k] * (i + 1) / n, 3)
            out.append(middle(q))
    return out
def groups(m):
    """Hands a large model out to as few cells as the game's limits allow (a model may reach one block beyond its own block)."""
    from itertools import product
    es = pieces(m.e); host = {}
    for i, e in enumerate(es):
        lo, hi = np.array(e['from'], float), np.array(e['to'], float)
        for s in (0, 1, 2.5):
            r = [range(math.ceil((hi[a] - 32 - s) / 16), math.floor((lo[a] + 16 + s) / 16) + 1) for a in range(3)]
            if all(len(q) for q in r): break
        else: raise ValueError(f'{m.n}: no cell for {e["from"]} {e["to"]}')
        for c in product(*r): host.setdefault(c, set()).add(i)
    left, out = set(range(len(es))), {}
    while left:
        c = max(sorted(host), key=lambda q: len(host[q] & left)); take = host[c] & left; left -= take; k = np.array(c) * 16; p = out[c] = M(m.n)
        for i in sorted(take):
            e = es[i]; n = {**e, 'from': [round(float(v), 3) for v in np.array(e['from']) - k], 'to': [round(float(v), 3) for v in np.array(e['to']) - k]}
            if 'rotation' in e: n['rotation'] = {**e['rotation'], 'origin': [round(float(v), 3) for v in np.array(e['rotation']['origin']) - k]}
            p.e.append(n); [p.t.__setitem__(u['texture'][1:], m.t[u['texture'][1:]]) for u in e['faces'].values()]
    return dict(sorted(out.items()))
def cut(m):
    """Hands a large model out to block cells: {(cx, cy, cz): part}. Every box goes whole to the cell of its middle."""
    out = {}
    for e in pieces(m.e, 17):
        c = tuple(int(v) for v in np.floor(centre(e) / 16)); p = out.setdefault(c, M(m.n)); k = np.array(c) * 16; n = {**e, 'from': [round(float(v), 3) for v in np.array(e['from']) - k], 'to': [round(float(v), 3) for v in np.array(e['to']) - k]}
        if 'rotation' in e: n['rotation'] = {**e['rotation'], 'origin': [round(float(v), 3) for v in np.array(e['rotation']['origin']) - k]}
        p.e.append(n)
        for q in e['faces'].values(): p.t[q['texture'][1:]] = m.t[q['texture'][1:]]
    return dict(sorted(out.items()))
def octants(m, need=.16):
    """Which eighths of the block the model fills, as eight bits (x + 2y + 4z): its collision shape."""
    g = np.zeros((8, 8, 8), bool); q = np.arange(8) * 2 + 1.0
    P = np.stack(np.meshgrid(q, q, q, indexing='ij'), -1).reshape(-1, 3)
    for e in m.e:
        r = e.get('rotation'); p = P if not r else (P - np.array(r['origin'], float)) @ mat3(r) + np.array(r['origin'], float)
        g |= ((p >= np.array(e['from']) - 1) & (p <= np.array(e['to']) + 1)).all(1).reshape(8, 8, 8)
    b = 0
    for i in range(8):
        x, y, z = (i & 1) * 4, (i >> 1 & 1) * 4, (i >> 2) * 4
        if g[x:x + 4, y:y + 4, z:z + 4].mean() > need: b |= 1 << i
    return b
def spoke(m, x, y, z0, z1, r0, r1, w, mat, a): return m.b(x - w / 2, y + r0, z0, x + w / 2, y + r1, z1, mat, ('z', a, (x, y, (z0 + z1) / 2)))
def wheel(m, x, y, z0, z1, r, rim, spokes, mat, hub=None, tyre=None, n=16, sw=1.0, hubr=None):
    """A wheel in the x-y plane: n rim pieces, spokes, hub."""
    L = 2 * r * math.tan(math.pi / n) + .25; c = (x, y, (z0 + z1) / 2)
    for i in range(n):
        a = 360 / n * i; m.b(x - L / 2, y + r - rim, z0, x + L / 2, y + r, z1, mat, ('z', a, c))
        if tyre: m.b(x - L / 2, y + r - .35, z0 - .3, x + L / 2, y + r + .25, z1 + .3, tyre, ('z', a, c))
    for i in range(spokes): spoke(m, x, y, z0 + .3, z1 - .3, 0, r - rim / 2, sw, mat, 360 / spokes * i + .5)
    h = hubr or max(1.2, r * .2)
    for a in (0, 45): m.b(x - h, y - h, z0 - .6, x + h, y + h, z1 + .6, hub or mat, ('z', a, c))
    return m
def tube(m, p, q, w, mat, w2=None, **k):
    """A bar from point p to point q; w (and w2) thick."""
    p, q = np.array(p, float), np.array(q, float); v = q - p; L = float(np.linalg.norm(v)) or 1e-3; v /= L; c = (p + q) / 2; w2 = w2 or w
    a = np.cross(v, [0, 0, 1.0] if abs(v[2]) < .9 else [1.0, 0, 0]); a /= np.linalg.norm(a); R = np.stack([a, v, np.cross(a, v)], 1); g = angles(R); g['origin'] = [round(float(t), 3) for t in c]
    return m.b(c[0] - w / 2, c[1] - L / 2, c[2] - w2 / 2, c[0] + w / 2, c[1] + L / 2, c[2] + w2 / 2, mat, g, **k)
def disc(m, x, y, z0, z1, r, mat, n=8, **k):
    """A filled round plate facing north."""
    q = r * math.tan(math.pi / (2 * n))
    for i in range(n): m.b(x - r, y - q, z0 + .01 * (i % 3), x + r, y + q, z1 - .01 * (i % 3), mat, ('z', 180 / n * i, (x, y, (z0 + z1) / 2)), **k)
    return m
def ringz(m, x, y, z0, z1, r, w, mat, n=16, a0=0, a1=360, **k):
    """A ring (or an arc, counted from the top) in the x-y plane, outer radius r, w wide."""
    k_ = max(1, round(n * (a1 - a0) / 360)); L = 2 * r * math.tan(math.pi / n) + .1
    for i in range(k_): m.b(x - L / 2, y + r - w, z0, x + L / 2, y + r, z1, mat, ('z', a0 + (a1 - a0) / k_ * (i + .5), (x, y, (z0 + z1) / 2)), **k)
    return m
def ringy(m, x, z, y0, y1, r, w, mat, n=12, **k):
    L = 2 * r * math.tan(math.pi / n) + .1
    for i in range(n): m.b(x - L / 2, y0, z + r - w, x + L / 2, y1, z + r, mat, ('y', 360 / n * i, (x, (y0 + y1) / 2, z)), **k)
    return m
