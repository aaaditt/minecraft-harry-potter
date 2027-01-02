"""Sculpting on top of geo.py: every face of every cube gets its own patch of texture, which is painted in 3D (noise, light from above, soft
shadows where parts meet) and then reduced to a short colour ramp, so that a model reads as one body and not as boxes."""
import math
import numpy as np
from numba import njit
from PIL import Image
import geo
from geo import A, Model, save_anims

def hexes(s): return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], float)

# ---------- noise
@njit(cache=True)
def _hash(x, y, z, s):
    h = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.
@njit(cache=True)
def _noise(P, s):
    out = np.zeros(P.shape[0])
    for i in range(P.shape[0]):
        x, y, z = P[i]; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); a, b, c = x - X, y - Y, z - Z
        a, b, c = a * a * (3 - 2 * a), b * b * (3 - 2 * b), c * c * (3 - 2 * c); v = 0.
        for dx in range(2):
            for dy in range(2):
                for dz in range(2): v += (a if dx else 1 - a) * (b if dy else 1 - b) * (c if dz else 1 - c) * _hash(X + dx, Y + dy, Z + dz, s)
        out[i] = v
    return out
def noise(P, size, seed=0):
    """0 to 1, blobs of about `size` pixels; size may be one number or three."""
    return _noise(np.asarray(P, float) / np.asarray(size, float) + 1000, seed)
def fbm(P, size, seed=0): size = np.asarray(size, float); return .6 * noise(P, size, seed) + .28 * noise(P, size / 2, seed + 1) + .12 * noise(P, size / 4, seed + 2)
@njit(cache=True)
def _cells(P, s):
    out = np.zeros((P.shape[0], 3))
    for i in range(P.shape[0]):
        x, y, z = P[i]; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); d1 = d2 = 9.; k = 0.
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for dz in range(-1, 2):
                    a, b, c = X + dx, Y + dy, Z + dz; d = math.sqrt((a + .2 + .6 * _hash(a, b, c, s) - x) ** 2 + (b + .2 + .6 * _hash(a, b, c, s + 7) - y) ** 2 + (c + .2 + .6 * _hash(a, b, c, s + 13) - z) ** 2)
                    if d < d1: d2 = d1; d1 = d; k = _hash(a, b, c, s + 21)
                    elif d < d2: d2 = d
        out[i, 0] = d1; out[i, 1] = d2 - d1; out[i, 2] = k
    return out
def cells(P, size, seed=0): """distance to the centre, distance to the edge, a number per cell"""; q = _cells(np.asarray(P, float) / np.asarray(size, float) + 1000, seed); return q[:, 0], q[:, 1], q[:, 2]

# ---------- soft shadows
@njit(cache=True)
def _mul(M, v, q, move):
    for k in range(3): q[k] = M[k, 0] * v[0] + M[k, 1] * v[1] + M[k, 2] * v[2] + (M[k, 3] if move else 0.)
@njit(cache=True)
def _shade(P, N, own, inv, half, rays, reach):
    out = np.ones(P.shape[0]); nb = inv.shape[0]; q = np.zeros(3); v = np.zeros(3); o = np.zeros(3)
    for i in range(P.shape[0]):
        hit = 0.; tot = 0.
        for k in range(3): o[k] = P[i, k] + N[i, k] * .35
        near = np.zeros(nb, np.int64); m = 0
        for b in range(nb):
            if b == own[i]: continue
            _mul(inv[b], o, q, True); d = 0.
            for k in range(3): e = abs(q[k]) - half[b, k]; d += max(e, 0.) ** 2
            if d < reach * reach: near[m] = b; m += 1
        for r in range(rays.shape[0]):
            d = rays[r]; c = d[0] * N[i, 0] + d[1] * N[i, 1] + d[2] * N[i, 2]
            if c < .15: continue
            tot += c; best = reach
            for j in range(m):
                b = near[j]; _mul(inv[b], o, q, True); _mul(inv[b], d, v, False); t0 = 0.; t1 = best; ok = True
                for k in range(3):
                    if abs(v[k]) < 1e-9:
                        if abs(q[k]) > half[b, k]: ok = False; break
                        continue
                    a = (-half[b, k] - q[k]) / v[k]; e = (half[b, k] - q[k]) / v[k]
                    if a > e: a, e = e, a
                    t0 = max(t0, a); t1 = min(t1, e)
                    if t0 > t1: ok = False; break
                if ok: best = min(best, t0)
            hit += c * (1 - best / reach)
        if tot > 0: out[i] = 1 - hit / tot
    return out
def _rays(n):
    k = np.arange(n) + .5; y = 1 - 2 * k / n; r = np.sqrt(1 - y * y); a = k * 2.399963; return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)

class Mat:
    """ramp: colours from dark to light. f(c) -> value 0..1 added to the light, or (value, alpha) or (value, alpha, ramp index). c has P (pixels, rest pose), n, u, v, w, h."""
    def __init__(self, ramp, f=None, glow=0, light=1., ao=1., extra=(), grain=1., soft=False): self.grain, self.soft = grain, soft; self.ramps = [hexes(ramp), *[hexes(e) for e in extra]]; self.f, self.glow, self.light, self.ao = f or (lambda c: 0), glow, light, ao

class Face: pass
class Sculpt(Model):
    ghosts = ('spark', 'hot', 'tongue', 'smoke', 'halo', 'lick')        # bones that are only there at times: they throw no shade on the rest
    def __init__(self, name, tex, mats): super().__init__(name, tex); self.mats, self.jobs, self.shared = mats, [], {}
    def box(self, bone, o, s, mat, rot=None, pivot=None, faces='nsewud', share=None, off=None):
        """One cube with its own texture. mat: name, or {face letter: name}. share: cubes with the same key use the same patches. off: moves the noise."""
        if min(s) <= 0: faces = {0: 'e', 1: 'u', 2: 'n'}[list(s).index(min(s))]       # flat cloth: one face, drawn from both sides
        names = {'n': 'north', 's': 'south', 'e': 'east', 'w': 'west', 'u': 'up', 'd': 'down'}; self.cube(bone, o, s, {names[f]: (0, 0) for f in faces}, rot, pivot); c = self.bones[bone]['cubes'][-1]
        self.jobs.append((bone, c, {names[f]: (mat if isinstance(mat, str) else mat.get(f, mat.get('*'))) for f in faces}, share, off)); return c
    def mid(self, bone, c, s, mat, rot=None, **k): """The same, given by its middle."""; return self.box(bone, [a - b / 2 for a, b in zip(c, s)], s, mat, rot, **k)
    def limb(self, bone, a, b, wa, wb, mat, n=3, jitter=0., rng=None, over=1., faces='nsewud'):
        """A tapered limb from a to b out of n turned boxes. wa, wb: thickness at both ends, a number or (x, z)."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); rx = math.degrees(math.atan2(math.hypot(d[0], d[2]), d[1])); ry = math.degrees(math.atan2(d[0], d[2]))
        pair = lambda w: np.array(w if isinstance(w, (tuple, list)) else (w, w), float)
        for k in range(n):
            t = (k + .5) / n; m = a + d * t; w = pair(wa) * (1 - t) + pair(wb) * t; j = rng.uniform(-jitter, jitter, 3) if rng is not None and jitter else (0, 0, 0)
            # json rotation order is x, then y, then z in GeckoLib's signs: turn about x by -rx leans +y towards +z, about y by ry turns it to d
            self.mid(bone, m, (w[0], L / n + over, w[1]), mat, (-rx + j[0], ry + j[1], j[2]) if abs(rx) > .01 or any(j) else None, faces=faces)
    def mirror(self, name): return name[:-2] + ('_l' if name.endswith('_r') else '_r')

    def _frames(self):
        M = {}
        for n in self.order:
            b = self.bones[n]; p = np.array([-b['pivot'][0], b['pivot'][1], b['pivot'][2]]); r = b['rotation']; m = np.eye(4); m[:3, :3] = geo._R(geo.rad(-r[0]), geo.rad(-r[1]), geo.rad(r[2])); m[:3, 3] = p - m[:3, :3] @ p; M[n] = (M[b['parent']] if b['parent'] else np.eye(4)) @ m
        return M
    def bake(self, bounds, reach=9., quiet=False):
        W, H = self.tex; M = self._frames(); boxes, inv, half = [], [], []
        for bone, c, *_ in self.jobs:
            o, s = np.array(c['origin']), np.array(c['size']); cm = np.eye(4)
            if 'rotation' in c: q = c['rotation']; pv = np.array([-c['pivot'][0], c['pivot'][1], c['pivot'][2]]); cm[:3, :3] = geo._R(geo.rad(-q[0]), geo.rad(-q[1]), geo.rad(q[2])); cm[:3, 3] = pv - cm[:3, :3] @ pv
            T = M[bone] @ cm; mid = np.array([-(o[0] + s[0] / 2), o[1] + s[1] / 2, o[2] + s[2] / 2]); Q = T.copy(); Q[:3, 3] = T[:3, :3] @ mid + T[:3, 3]; boxes.append((T, o, s)); inv.append(np.linalg.inv(Q)); half.append(s / 2)
        self._hidden(boxes, np.array(inv), np.array(half)); patches, seen = [], {}
        for j, (bone, c, mats, share, off) in enumerate(self.jobs):
            for f in c['uv']:
                w, h = c['uv'][f]['uv_size']; key = (share, f) if share is not None else None
                if key and key in seen: seen[key].append((c, f)); continue
                p = Face(); p.job, p.c, p.f, p.fw, p.fh, p.w, p.h, p.mat, p.off = j, c, f, w, h, max(1, math.ceil(w - .01)), max(1, math.ceil(h - .01)), mats[f], off; patches.append(p)
                if key: seen[key] = [(c, f)]; p.also = seen[key]
        self._pack(patches, W, H, quiet); self.places, self.mask = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.uint8); img = np.zeros((H, W, 4), np.uint8); glow = np.zeros((H, W, 4), np.uint8); inv, half = np.array(inv), np.array(half); half[[j for j, q in enumerate(self.jobs) if q[0].startswith(self.ghosts)]] = 1e-6; rays = _rays(96)
        for p in patches:
            T, o, s = boxes[p.job]; x0, x1, y0, y1, z0, z1 = -(o[0] + s[0]), -o[0], o[1], o[1] + s[1], o[2], o[2] + s[2]
            V = {'west': [(x1, y1, z0), (x1, y1, z1), (x1, y0, z0)], 'east': [(x0, y1, z1), (x0, y1, z0), (x0, y0, z1)], 'north': [(x0, y1, z0), (x1, y1, z0), (x0, y0, z0)], 'south': [(x1, y1, z1), (x0, y1, z1), (x1, y0, z1)], 'up': [(x0, y1, z1), (x1, y1, z1), (x0, y1, z0)], 'down': [(x0, y0, z0), (x1, y0, z0), (x0, y0, z1)]}[p.f]
            V = [np.array(v, float) for v in V]; u, v = np.meshgrid((np.arange(p.w) + .5) / p.w, (np.arange(p.h) + .5) / p.h); u, v = u.ravel(), v.ravel(); L = V[0] + u[:, None] * (V[1] - V[0]) + v[:, None] * (V[2] - V[0]); P = L @ T[:3, :3].T + T[:3, 3]
            nl = {'west': (1, 0, 0), 'east': (-1, 0, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'up': (0, 1, 0), 'down': (0, -1, 0)}[p.f]; n = T[:3, :3] @ np.array(nl, float); m = self.mats[p.mat]
            c = Face(); c.P = P * [-1, 1, 1] + (np.array(p.off, float) if p.off is not None else 0); c.L = L * [-1, 1, 1]; c.n = n * [-1, 1, 1]; c.u, c.v, c.w, c.h, c.f, c.x, c.y = u, v, p.w, p.h, p.f, u * p.w, v * p.h
            r = m.f(c); r = r if isinstance(r, tuple) else (r,); val = np.broadcast_to(np.asarray(r[0], float), u.shape); al = np.broadcast_to(np.asarray(r[1] if len(r) > 1 else 1, float), u.shape); pick = np.broadcast_to(np.asarray(r[2] if len(r) > 2 else 0), u.shape).astype(int)
            flat = min(p.fw, p.fh) <= 0 or min(s) <= 0; sh = _shade(P, np.repeat(n[None], len(P), 0), np.full(len(P), p.job), inv, half, rays, reach) if m.ao and not flat else np.ones(len(P))
            lit = .5 + m.light * (.17 * n[1] + .05 * abs(n[2])) + m.ao * .62 * (sh - .82) + val; col = np.zeros((len(P), 3))
            for k, ramp in enumerate(m.ramps):
                q = pick == k
                if q.any(): col[q] = ramp[np.clip(np.floor(lit[q] * len(ramp) + .5 * (((c.x[q].astype(int) + c.y[q].astype(int)) % 2) - .5) * .5 * m.grain), 0, len(ramp) - 1).astype(int)]
            q = np.concatenate([col, (255 * al if m.soft else 255 * (al > .5))[:, None]], 1).reshape(p.h, p.w, 4).round().astype(np.uint8); img[p.y:p.y + p.h, p.x:p.x + p.w] = q; self.places[p.y:p.y + p.h, p.x:p.x + p.w] = c.P.reshape(p.h, p.w, 3); self.mask[p.y:p.y + p.h, p.x:p.x + p.w] = 1 if p.mat in ('face', 'skin', 'rib', 'lid', 'ear') else 2 if p.mat == 'eye' else 0
            if m.glow: g = q.copy(); g[..., 3] = np.where(q[..., 3] > 0, int(255 * m.glow), 0); glow[p.y:p.y + p.h, p.x:p.x + p.w] = g
            for c2, f2 in getattr(p, 'also', [(p.c, p.f)]): c2['uv'][f2] = {'uv': [p.x, p.y], 'uv_size': [p.fw if p.fw < p.w else p.w, p.fh if p.fh < p.h else p.h]}
        self.img, self.glow = Image.fromarray(img), Image.fromarray(glow) if glow[..., 3].any() else None; d = A / 'textures/entity'; d.mkdir(parents=True, exist_ok=True); self.img.save(d / f'{self.name}.png', optimize=True)
        g = d / f'{self.name}_glowmask.png'
        if self.glow: self.glow.save(g, optimize=True)
        elif g.exists(): g.unlink()
        self.save(bounds); return self
    def _hidden(self, boxes, inv, half):
        """Leaves out faces that lie wholly inside other boxes of the same bone: nobody can ever see them."""
        by = {}; g = np.linspace(.02, .98, 6); U, V = (q.ravel() for q in np.meshgrid(g, g))
        for j, (bone, c, *_ ) in enumerate(self.jobs):
            if min(c['size']) > 0: by.setdefault(bone, []).append(j)
        for js in by.values():
            I, H = inv[js], half[js]
            for k, j in enumerate(js):
                bone, c, mats, share, off = self.jobs[j]; T, o, s = boxes[j]
                if share is not None: continue
                mid = np.array([-(o[0] + s[0] / 2), o[1] + s[1] / 2, o[2] + s[2] / 2]); h = s / 2
                for f in list(c['uv']):
                    n = np.array({'west': (1, 0, 0), 'east': (-1, 0, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'up': (0, 1, 0), 'down': (0, -1, 0)}[f], float); a = int(np.argmax(np.abs(n))); b1, b2 = [x for x in range(3) if x != a]; P = np.zeros((len(U), 3)); P[:, b1] = (2 * U - 1) * h[b1]; P[:, b2] = (2 * V - 1) * h[b2]; P += n * (h[a] + .03) + mid
                    P = P @ T[:3, :3].T + T[:3, 3]; q = np.abs(np.einsum('bij,pj->bpi', I[:, :3, :3], P) + I[:, None, :3, 3]) < H[:, None, :] - 1e-4; q = q.all(-1); q[k] = False
                    if q.any(0).all(): c['uv'].pop(f); self.gone = getattr(self, 'gone', 0) + 1
    def _pack(self, ps, W, H, quiet):
        """Rows of similar height, tallest first."""
        sky = [0] * W
        for p in sorted(ps, key=lambda q: (-q.h, -q.w)):
            best = None; w = p.w
            # lowest place along the skyline
            i = 0
            while i + w <= W:
                y = max(sky[i:i + w])
                if best is None or y < best[0]: best = (y, i)
                j = i; top = sky[i]
                while j < W and sky[j] == top: j += 1
                i = max(i + 1, min(j, i + 1 if y > top else j))
            if best is None or best[0] + p.h > H: raise SystemExit(f'{self.name}: texture {W}x{H} is full ({sum(q.w * q.h for q in ps)} pixels wanted)')
            p.x, p.y = best[1], best[0]
            for i in range(p.x, p.x + w): sky[i] = p.y + p.h
        if not quiet: print(f'{self.name}: {len(self.order)} bones, {len(self.jobs)} cubes, {len(ps)} patches, texture used {100 * max(sky) / H:.0f}%')

# ---------- animations
class Anim:
    """Short way to write animations. Tracks: {bone: dict(rot=[(t, (x, y, z), easing)], pos=[..], scale=[..])}, added to a standing pose. +x swings an arm back, -x lifts it to the front."""
    def __init__(self, rest=None): self.rest, self.a = rest or {}, {}
    def _make(self, length, tracks, raw, loop, hold):
        o = {'length': length, 'loop': loop, 'hold': hold, 'bones': {}}
        for b in dict.fromkeys([*self.rest, *tracks]):
            r = np.array(self.rest.get(b, (0, 0, 0)), float); t = tracks.get(b, {}); e = o['bones'].setdefault(b, {}); ks = t.get('rot') or [(0, (0, 0, 0)), (length, (0, 0, 0))]; ks = ks if ks[-1][0] >= length or loop else [*ks, (length, ks[-1][1])]
            if t.get('rot') or np.any(r): e['rotation'] = {k[0]: (*(r + k[1]), *([k[2]] if len(k) > 2 else ['easeInOutSine'] if k[0] else [])) for k in ks}
            for ch, n in (('pos', 'position'), ('scale', 'scale')):
                if t.get(ch): e[n] = {k[0]: (*k[1], *([k[2]] if len(k) > 2 else ['easeInOutSine'] if k[0] else [])) for k in t[ch]}
            if not e: del o['bones'][b]
        for b, ch in (raw or {}).items(): o['bones'].setdefault(b, {}).update(ch)
        return o
    def loop(self, n, length, tracks, raw=None): self.a[n] = self._make(length, tracks, raw, True, False)
    def once(self, n, length, tracks, raw=None): self.a[n] = self._make(length, tracks, raw, False, False)
    def hold(self, n, length, tracks, raw=None): self.a[n] = self._make(length, tracks, raw, False, True)
    def save(self, name): save_anims(name, self.a)
def wave(length, amp, phase=0, base=(0, 0, 0), n=4, axis=0):
    """A sine as keys for a loop."""
    out = []
    for k in range(n + 1): v = list(base); v[axis] += amp * math.sin(2 * math.pi * (k / n + phase)); out.append((length * k / n, tuple(v)))
    return out
def cloth(length, names, amp, base=0, knee=1.6, seed=0):
    """Panels of a robe swinging one after the other. base: negative lifts them outwards."""
    t = {}
    for i, n in enumerate(names): t[n] = dict(rot=wave(length, amp, i * .37 + seed, (base, 0, 0))); t[n + 'b'] = dict(rot=wave(length, amp * knee, i * .37 + seed - .18, (base * .5, 0, 0)))
    return t

# ---------- pictures
def view(m, anim=None, t=0, yaw=30, pitch=8, fov=35, size=(520, 520), at=None, dist=None, extra=None, bg=(.40, .45, .52), light=1.25, ground=True):
    """yaw 0 looks at the front, 90 at its left side."""
    q = geo.pose(m, anim, t, extra); pts = np.concatenate([c for c, _ in q]); lo, hi = pts.min(0), pts.max(0); at = np.array(at if at is not None else (lo + hi) / 2, float); dist = dist or np.linalg.norm(hi - lo) * .52 / math.tan(math.radians(fov) / 2)
    a, b = math.radians(yaw), math.radians(pitch); cam = at + dist * np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
    z, img = geo.draw(q, m.img, cam, 180 - yaw, pitch, fov, size, light=light, glow=m.glow)
    back = np.ones((*z.shape, 3)) * np.array(bg) * np.linspace(1.15, .8, z.shape[0])[:, None, None]
    if ground:
        k = math.tan(math.radians(fov) / 2); W, H = size; ys, xs = np.mgrid[0:H, 0:W]; f = -np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        D = f + ((xs + .5) / W * 2 - 1)[..., None] * k * W / H * r + (1 - (ys + .5) / H * 2)[..., None] * k * u; t0 = np.where(D[..., 1] < -1e-4, -cam[1] / np.minimum(D[..., 1], -1e-4), 1e9); g = cam + D * t0[..., None]; ch = ((np.floor(g[..., 0]) + np.floor(g[..., 2])) % 2) * .05 + .30
        on = (t0 < 200) & (t0 < z); fade = np.clip(1 - t0 / 60, 0, 1)[..., None]; back = np.where(on[..., None], back * (1 - fade) + ch[..., None] * np.array([1, 1.02, 1.05]) * fade, back); img = np.where((on & (z < 1e8))[..., None], back, img)
    return Image.fromarray((np.clip(np.where(z[..., None] < 1e8, img, back), 0, 1) * 255).astype(np.uint8))
def sheet(path, shots, cols=4):
    from PIL import ImageDraw
    w, h = shots[0][1].size; out = Image.new('RGB', (cols * w, math.ceil(len(shots) / cols) * h))
    for i, (n, im) in enumerate(shots): ImageDraw.Draw(im).text((8, 6), n, fill=(255, 240, 160)); out.paste(im, (i % cols * w, i // cols * h))
    type(A)(path).parent.mkdir(parents=True, exist_ok=True); out.save(path); print(path, out.size)
