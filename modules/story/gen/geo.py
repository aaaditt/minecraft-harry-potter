"""Small writer for GeckoLib models and animations, with a preview that follows GeckoLib's own maths. Same file as in the forest module, which checked it against GeckoLib."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
MODULE = Path(__file__).resolve().parents[1]
A = MODULE / 'assets/hogwarts_saga'

class Model:
    """Bones with cubes. Units are pixels, 16 to a block; +x east, +y up, -z is the front."""
    def __init__(self, name, tex): self.name, self.tex, self.bones, self.order = name, tex, {}, []
    def bone(self, name, parent, pivot, rot=(0, 0, 0)): self.bones[name] = {'parent': parent, 'pivot': [round(float(c), 3) for c in pivot], 'rotation': [round(float(c), 3) for c in rot], 'cubes': []}; self.order.append(name); return name
    def cube(self, bone, o, s, uv, rot=None, pivot=None):
        """uv: {face: (u, v, w, h)} with w or h negative for a flipped face; or one function (face, w, h) -> (u, v)."""
        o, s = [round(float(c), 3) for c in o], [round(float(c), 3) for c in s]; f = {}
        for n, (w, h) in {'north': (s[0], s[1]), 'south': (s[0], s[1]), 'east': (s[2], s[1]), 'west': (s[2], s[1]), 'up': (s[0], s[2]), 'down': (s[0], s[2])}.items():
            if min(w, h) <= 0: continue
            q = uv(n, w, h) if callable(uv) else uv.get(n)
            if q is not None: f[n] = {'uv': [round(float(q[0]), 2), round(float(q[1]), 2)], 'uv_size': [round(float(q[2] if len(q) > 2 else w), 2), round(float(q[3] if len(q) > 3 else h), 2)]}
        c = {'origin': o, 'size': s, 'uv': f}
        if rot and any(rot): c['rotation'] = [round(float(v), 2) for v in rot]; c['pivot'] = [round(float(v), 3) for v in (pivot or [a + b / 2 for a, b in zip(o, s)])]
        self.bones[bone]['cubes'].append(c)
    def save(self, bounds, kind='entity'):      # into story/figures, not under geckolib/: story reads these files itself
        b = [{'name': n, **({'parent': self.bones[n]['parent']} if self.bones[n]['parent'] else {}), 'pivot': self.bones[n]['pivot'], **({'rotation': self.bones[n]['rotation']} if any(self.bones[n]['rotation']) else {}), **({'cubes': self.bones[n]['cubes']} if self.bones[n]['cubes'] else {})} for n in self.order]
        w, h, off = bounds
        o = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.' + self.name, 'texture_width': self.tex[0], 'texture_height': self.tex[1], 'visible_bounds_width': w, 'visible_bounds_height': h, 'visible_bounds_offset': [0, off, 0]}, 'bones': b}]}
        p = A / f'story/figures/{self.name}.geo.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, separators=(',', ':')) + '\n', 'utf-8', newline='\n')

def save_anims(name, anims, kind='entity'):
    """anims: {name: {'loop': bool, 'length': s, 'bones': {bone: {channel: {time: (x, y, z, easing)}}}}}"""
    out = {}
    for n, a in anims.items():
        e = {**({'loop': True} if a.get('loop') else {'loop': 'hold_on_last_frame'} if a.get('hold') else {}), 'animation_length': a['length'], 'bones': {}}
        for b, ch in a['bones'].items(): e['bones'][b] = {c: {f'{t:.3f}': ({'vector': [round(float(v), 3) for v in k[:3]], 'easing': k[3]} if len(k) > 3 else [round(float(v), 3) for v in k]) for t, k in sorted(ks.items())} for c, ks in ch.items()}
        out[n] = e
    p = A / f'geckolib/animations/{kind}/{name}.animation.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps({'format_version': '1.8.0', 'animations': out}, separators=(',', ':')) + '\n', 'utf-8', newline='\n')

EASE = {'linear': lambda t: t, 'easeInOutSine': lambda t: -(math.cos(math.pi * t) - 1) / 2, 'easeOutCubic': lambda t: 1 - (1 - t) ** 3, 'easeInExpo': lambda t: 0 if t <= 0 else 2 ** (10 * t - 10), 'easeInOutCubic': lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2,
        'easeInQuad': lambda t: t * t, 'easeOutBack': lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2, 'easeOutQuad': lambda t: 1 - (1 - t) ** 2, 'easeInCubic': lambda t: t ** 3}
def sample(ks, t):
    ts = sorted(ks)
    if t <= ts[0]: return ks[ts[0]][:3]
    for a, b in zip(ts, ts[1:]):
        if t <= b: k = ks[b]; f = EASE[k[3] if len(k) > 3 else 'linear']((t - a) / (b - a)); return [x + (y - x) * f for x, y in zip(ks[a][:3], k[:3])]
    return ks[ts[-1]][:3]
def _R(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
rad = math.radians

def pose(model, anim=None, t=0, extra=None):
    """World-space quads for an entity at the origin with yaw 0: list of (4 corners, 4 uv). extra: {bone: json degrees, or None to leave the bone out}."""
    out, M = [], {}
    for n in model.order:
        b = model.bones[n]; p = np.array([-b['pivot'][0], b['pivot'][1], b['pivot'][2]]) / 16; r = np.array(b['rotation'], float); tr = np.zeros(3); sc = np.ones(3)
        ch = (anim or {}).get('bones', {}).get(n, {})
        if 'rotation' in ch: r = r + np.array(sample(ch['rotation'], t))
        if 'position' in ch: q = sample(ch['position'], t); tr = np.array([-q[0], q[1], q[2]]) / 16
        if 'scale' in ch: sc = np.array(sample(ch['scale'], t))
        if extra and n in extra: r, sc = (r, np.zeros(3)) if extra[n] is None else (r + np.array(extra[n]), sc)
        R = _R(rad(-r[0]), rad(-r[1]), rad(r[2])) @ np.diag(sc); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p + tr - R @ p
        M[n] = (M[b['parent']] if b['parent'] else np.eye(4)) @ m
        for c in b['cubes']:
            o, s = np.array(c['origin'], float) / 16, np.array(c['size'], float) / 16; x0, x1 = -(o[0] + s[0]), -o[0]; y0, y1, z0, z1 = o[1], o[1] + s[1], o[2], o[2] + s[2]; cm = np.eye(4)
            if 'rotation' in c: q = c['rotation']; pv = np.array([-c['pivot'][0], c['pivot'][1], c['pivot'][2]]) / 16; cm[:3, :3] = _R(rad(-q[0]), rad(-q[1]), rad(q[2])); cm[:3, 3] = pv - cm[:3, :3] @ pv
            T = M[n] @ cm
            V = {'west': [(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)], 'east': [(x0, y1, z1), (x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], 'north': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
                 'south': [(x1, y1, z1), (x0, y1, z1), (x0, y0, z1), (x1, y0, z1)], 'up': [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 'down': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
            for f, q in c['uv'].items():
                w = [T @ np.array([*v, 1]) for v in V[f]]; u, v = q['uv']; du, dv = q['uv_size']
                out.append((np.array([[-k[0], k[1], -k[2]] for k in w]), np.array([(u, v), (u + du, v), (u + du, v + dv), (u, v + dv)], float)))
    return out

from numba import njit
@njit(cache=True)
def _raster(P, U, tex, light, zb, img, glow):
    H, W = zb.shape; th, tw = tex.shape[:2]
    for q in range(P.shape[0]):
        for tri in range(2):
            a, b, c = (0, 1, 2) if tri == 0 else (0, 2, 3)
            if P[q, a, 2] <= .05 or P[q, b, 2] <= .05 or P[q, c, 2] <= .05: continue
            x0, y0, x1, y1, x2, y2 = P[q, a, 0], P[q, a, 1], P[q, b, 0], P[q, b, 1], P[q, c, 0], P[q, c, 1]; D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(D) < 1e-9: continue
            for y in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
                for x in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                    px, py = x + .5, y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / D; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / D; w0 = 1 - w1 - w2
                    if w0 < 0 or w1 < 0 or w2 < 0: continue
                    iz = w0 / P[q, a, 2] + w1 / P[q, b, 2] + w2 / P[q, c, 2]; z = 1 / iz
                    if z >= zb[y, x]: continue
                    u = z * (w0 * U[q, a, 0] / P[q, a, 2] + w1 * U[q, b, 0] / P[q, b, 2] + w2 * U[q, c, 0] / P[q, c, 2]); v = z * (w0 * U[q, a, 1] / P[q, a, 2] + w1 * U[q, b, 1] / P[q, b, 2] + w2 * U[q, c, 1] / P[q, c, 2])
                    t = tex[min(th - 1, max(0, int(v))), min(tw - 1, max(0, int(u)))]
                    if t[3] < .1: continue
                    zb[y, x] = z; g = glow[min(th - 1, max(0, int(v))), min(tw - 1, max(0, int(u)))]
                    for i in range(3): img[y, x, i] = max(t[i] * light[q], g[i] * g[3])
def draw(quads, tex, cam, yaw, pitch, fov, size, at=(0, 0, 0), light=1., zb=None, img=None, glow=None):
    """Depth and colour of an entity seen by the same camera as Renderer.shot."""
    W, H = size; a, b = rad(yaw), rad(pitch); f = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); k = math.tan(rad(fov) / 2)
    P, U, L = [], [], []
    for c, uv in quads:
        v = c + np.array(at) - np.array(cam); z = v @ f; zz = np.where(np.abs(z) < 1e-6, 1e-6, z); P.append(np.stack([(v @ r / zz / (k * W / H) + 1) * W / 2, (1 - v @ u / zz / k) * H / 2, z], 1)); U.append(uv)
        n = np.cross(c[1] - c[0], c[3] - c[0]); n = n / (np.linalg.norm(n) + 1e-9); L.append(light * (.62 + .25 * n[1] + .16 * abs(n[2])) if True else 1)
    zb = np.full((H, W), 1e9) if zb is None else zb; img = np.zeros((H, W, 3)) if img is None else img; t = np.asarray(tex, np.float64) / 255
    _raster(np.array(P), np.array(U), t, np.array(L), zb, img, np.zeros_like(t) if glow is None else np.asarray(glow, np.float64) / 255); return zb, img
