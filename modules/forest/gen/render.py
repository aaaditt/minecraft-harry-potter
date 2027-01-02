"""Pictures of the voxel canvas with the game's own textures and block models, for review only.
Needs numba and Pillow; reads the 26.3 jar of the local game (SAGA_MC or the default folder). Nothing from the jar is stored."""
import json, math, os, zipfile
from pathlib import Path
import numpy as np
from numba import njit, prange
from PIL import Image
import io
from world import MODULE, X0, Y0, Z0, NX, NY, NZ, GROUND, opaque

JAR = Path(os.environ.get('SAGA_MC') or Path(os.environ.get('APPDATA', '')) / '.minecraft') / 'versions/26.3/26.3.jar'
FACES = {'west': (0, -1), 'east': (0, 1), 'down': (1, -1), 'up': (1, 1), 'north': (2, -1), 'south': (2, 1)}
SHADE = {'west': .6, 'east': .6, 'down': .5, 'up': 1., 'north': .8, 'south': .8}
FIXED = {'spruce_leaves': 0x619961, 'birch_leaves': 0x80A755}

class Assets:
    def __init__(self):
        self.z = zipfile.ZipFile(JAR); self.tex, self.imgs = {}, []
    def read(self, kind, ref, ext):
        ns, _, p = ref.rpartition(':'); ns = ns or 'minecraft'
        if ns == 'hogwarts_saga':
            f = MODULE / f'assets/{ns}/{kind}/{p}{ext}'; return f.read_bytes() if f.exists() else None
        try: return self.z.read(f'assets/{ns}/{kind}/{p}{ext}')
        except KeyError: return None
    def js(self, kind, ref):
        b = self.read(kind, ref, '.json'); return json.loads(b) if b else None
    def model(self, ref):
        tx, el = {}, None
        while ref:
            m = self.js('models', ref)
            if m is None: break
            tx = {**m.get('textures', {}), **tx}
            if el is None: el = m.get('elements')
            ref = m.get('parent')
            if ref and ref.startswith('builtin'): break
        return tx, el or []
    def texture(self, ref):
        if isinstance(ref, dict): ref = ref.get('sprite')
        if ref not in self.tex:
            b = self.read('textures', ref, '.png')
            im = Image.open(io.BytesIO(b)).convert('RGBA') if b else Image.new('RGBA', (16, 16), (255, 0, 255, 255))
            if im.height > im.width: im = im.crop((0, 0, im.width, im.width))
            if im.width != 16: im = im.resize((16, 16), Image.NEAREST)
            self.tex[ref] = len(self.imgs); self.imgs.append(np.asarray(im, np.float32) / 255)
        return self.tex[ref]

def rot(ax, deg):
    a = math.radians(deg); c, s = round(math.cos(a), 6), round(math.sin(a), 6)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)

def quads_of(A, name, props, pick=0):
    """[(origin, du, dv, u0, v0, u1, v1, tex, tint, shade)] for a block state, in 0..1 block space."""
    ns, n = name.split(':')
    if n == 'water': t = A.texture('minecraft:block/water_still'); return [(np.array([0, .88, 0.]), np.array([1., 0, 0]), np.array([0, 0, 1.]), 0, 0, 1, 1, t, 3, 1., 0)]
    bs = A.js('blockstates', f'{ns}:{n}'); d = dict(props); use = []
    if bs is None: return []
    if 'variants' in bs:
        for k, v in bs['variants'].items():
            if all(d.get(q.split('=')[0], q.split('=')[1]) == q.split('=')[1] for q in k.split(',') if q): use.append(v); break
    def ok(w):
        if 'OR' in w: return any(ok(x) for x in w['OR'])
        if 'AND' in w: return all(ok(x) for x in w['AND'])
        return all(d.get(k, 'false') in str(v).lower().split('|') for k, v in w.items())
    for part in bs.get('multipart', []):
        if 'when' not in part or ok(part['when']): use.append(part['apply'])
    out = []
    for v in use:
        if isinstance(v, list): v = v[pick % len(v)]
        tx, els = A.model(v['model'])
        R = rot('y', -v.get('y', 0)) @ rot('x', -v.get('x', 0))
        for e in els:
            f, t = np.array(e['from'], float) / 16, np.array(e['to'], float) / 16
            r = e.get('rotation')
            for face, q in e.get('faces', {}).items():
                ax, sg = FACES[face]; ref = q['texture']
                while isinstance(ref, str) and ref.startswith('#'): ref = tx.get(ref[1:], 'missing')
                p = {'down': [(f[0], f[1], t[2]), (t[0], f[1], t[2]), (f[0], f[1], f[2])], 'up': [(f[0], t[1], f[2]), (t[0], t[1], f[2]), (f[0], t[1], t[2])],
                     'north': [(t[0], t[1], f[2]), (f[0], t[1], f[2]), (t[0], f[1], f[2])], 'south': [(f[0], t[1], t[2]), (t[0], t[1], t[2]), (f[0], f[1], t[2])],
                     'west': [(f[0], t[1], f[2]), (f[0], t[1], t[2]), (f[0], f[1], f[2])], 'east': [(t[0], t[1], t[2]), (t[0], t[1], f[2]), (t[0], f[1], t[2])]}[face]
                p = [np.array(x) for x in p]
                uv = q.get('uv') or {'down': [f[0], 1 - t[2], t[0], 1 - f[2]], 'up': [f[0], f[2], t[0], t[2]], 'north': [1 - t[0], 1 - t[1], 1 - f[0], 1 - f[1]], 'south': [f[0], 1 - t[1], t[0], 1 - f[1]],
                                     'west': [f[2], 1 - t[1], t[2], 1 - f[1]], 'east': [1 - t[2], 1 - t[1], 1 - f[2], 1 - f[1]]}[face]
                uv = [c / 16 for c in uv] if q.get('uv') else uv
                if r:
                    o = np.array(r['origin'], float) / 16; s = np.ones(3); M = rot(r['axis'], r['angle']) if 'axis' in r else rot('z', r['z']) @ rot('y', r['y']) @ rot('x', r['x'])
                    if r.get('rescale') and 'axis' in r:
                        s[:] = 1 / math.cos(math.radians(r['angle'])); s['xyz'.index(r['axis'])] = 1
                    p = [M @ ((x - o) * s) + o for x in p]
                p = [R @ (x - .5) + .5 for x in p]
                tint = 0
                if q.get('tintindex', -1) >= 0: tint = 4 + list(FIXED).index(n) if n in FIXED else 0 if any(k in n for k in ('pale_oak', 'azalea', 'cherry')) else 1 if any(k in n for k in ('leaves', 'vine', 'leaf_litter')) else 2
                o, du, dv = p[0], p[1] - p[0], p[2] - p[0]
                if q.get('rotation') == 90: o, du, dv = p[1], dv, -du
                nrm = np.cross(dv, du); k = int(np.argmax(np.abs(nrm)))
                sh = 1. if not e.get('shade', True) else (.6 if k == 0 else .8 if k == 2 else 1. if nrm[1] > 0 else .5)
                out.append((o, du, dv, *uv, A.texture(ref), tint, sh, e.get('light_emission', 0)))
    return out

@njit(cache=True)
def curve(l, amb): f = l / 15.; return amb + (1 - amb) * f / (4 - 3 * f)

@njit(parallel=True, cache=True)
def trace(W, H, cam, fwd, right, up, vox, qs, qn, Q, QT, tex, bl, sl, emi, tints, fogs, skyc, sunk, suncol, amb, blockcol, maxd, zb, img0):
    img = np.zeros((H, W, 3), np.float32)
    for py in prange(H):
        for px in range(W):
            d0 = fwd + right * ((px + .5) / W * 2 - 1) + up * (1 - (py + .5) / H * 2); L = math.sqrt((d0 ** 2).sum()); d = d0 / L
            ent = zb[py, px] * L                       # entity depth along the ray
            o = cam.copy(); c = np.floor(o).astype(np.int64)
            st = np.array([1 if v > 0 else -1 for v in d]); dd = np.array([abs(1 / v) if abs(v) > 1e-9 else 1e9 for v in d])
            tm = np.array([((c[i] + (d[i] > 0)) - o[i]) / d[i] if abs(d[i]) > 1e-9 else 1e9 for i in range(3)])
            t = 0.; col = np.zeros(3); a = 1.; fog = 1.; ce = 1; done = False
            while t < maxd:
                tn = min(tm[0], tm[1], tm[2])
                x, y, z = c[0] - X0, c[1] - Y0, c[2] - Z0
                inn = 0 <= x < NX and 0 <= y < NY and 0 <= z < NZ
                ring = 0 if c[0] > -190 else 1 if c[0] >= -280 else 2; tr = ring; ring = 0 if cam[0] > -190 else 1 if cam[0] >= -280 else 2
                v = vox[x, y, z] if inn else (1 if c[1] <= GROUND else 0)
                if ent < tn and ent >= t:
                    f = min(1., max(0., (ent - fogs[ring, 3]) / (fogs[ring, 4] - fogs[ring, 3])))
                    for i in range(3): col[i] += a * (img0[py, px, i] * (1 - f) + fogs[ring, i] * f)
                    done = True; break
                if v and qn[v]:
                    hits = 0; last = t - 1e-4
                    while hits < 16:
                        best = tn + 1e-4; bi = -1; bu = 0.; bv = 0.
                        for k in range(qs[v], qs[v] + qn[v]):
                            q0, q1, q2 = Q[k, 0], Q[k, 1], Q[k, 2]
                            n0 = q1[1] * q2[2] - q1[2] * q2[1]; n1 = q1[2] * q2[0] - q1[0] * q2[2]; n2 = q1[0] * q2[1] - q1[1] * q2[0]
                            den = n0 * d[0] + n1 * d[1] + n2 * d[2]
                            if abs(den) < 1e-9: continue
                            w0 = c[0] + q0[0] - o[0]; w1 = c[1] + q0[1] - o[1]; w2 = c[2] + q0[2] - o[2]
                            tt = (n0 * w0 + n1 * w1 + n2 * w2) / den
                            if tt <= last or tt >= best: continue
                            h0 = d[0] * tt - w0; h1 = d[1] * tt - w1; h2 = d[2] * tt - w2
                            uu = (h0 * q1[0] + h1 * q1[1] + h2 * q1[2]) / (q1[0] ** 2 + q1[1] ** 2 + q1[2] ** 2 + 1e-12)
                            vv = (h0 * q2[0] + h1 * q2[1] + h2 * q2[2]) / (q2[0] ** 2 + q2[1] ** 2 + q2[2] ** 2 + 1e-12)
                            if -1e-4 <= uu <= 1.0001 and -1e-4 <= vv <= 1.0001: best = tt; bi = k; bu = uu; bv = vv
                        if bi < 0: break
                        hits += 1; last = best + 1e-5
                        T = QT[bi]
                        tu = T[0] + (T[2] - T[0]) * bu; tv = T[1] + (T[3] - T[1]) * bv
                        p = tex[int(T[4]), min(15, max(0, int(tv * 16))), min(15, max(0, int(tu * 16)))]
                        al = p[3]
                        if al < .03: continue
                        tint = tints[tr, int(T[5])]
                        # light: from the cell in front of the face for full blocks, else the cell itself
                        hx, hy, hz = o[0] + d[0] * (best - .02), o[1] + d[1] * (best - .02), o[2] + d[2] * (best - .02)
                        lx, ly, lz = int(math.floor(hx)) - X0, int(math.floor(hy)) - Y0, int(math.floor(hz)) - Z0
                        if 0 <= lx < NX and 0 <= ly < NY and 0 <= lz < NZ: b, s = bl[lx, ly, lz], sl[lx, ly, lz]
                        else: b, s = 0, 15
                        if 0 <= lx < NX and 0 <= ly < NY - 1 and 0 <= lz < NZ and b == 0 and bl[lx, ly + 1, lz] > 0: b = bl[lx, ly + 1, lz]
                        if emi[v] > b: b = emi[v]
                        if T[7] > b: b = int(T[7])
                        kb = curve(float(b), 0.); ks = curve(float(s), 0.) * sunk
                        f = min(1., max(0., (best - fogs[ring, 3]) / (fogs[ring, 4] - fogs[ring, 3])))
                        if al > .9: al = 1.
                        for i in range(3):
                            li = min(1., amb[i] + kb * blockcol[i] + ks * suncol[i]); li = .5 * li + .5 * (1 - (1 - li) ** 4); li *= T[6]
                            col[i] += a * al * (p[i] * tint[i] * li * (1 - f) + fogs[ring, i] * f)
                        a *= 1 - al
                        if a < .02: done = True; break
                    if done: break
                t = tn; i = 0 if tm[0] <= tm[1] and tm[0] <= tm[2] else 1 if tm[1] <= tm[2] else 2
                tm[i] += dd[i]; c[i] += st[i]
                if c[1] > Y0 + NY and d[1] > 0: break
                if c[1] < Y0: done = True; break
            if not done:
                g = max(0., d[1]) if t < maxd or d[1] > .3 else 0.; ring = 0 if cam[0] > -190 else 1 if cam[0] >= -280 else 2
                k = min(1., g * 2.2)
                for i in range(3): col[i] += a * (skyc[i] * k + fogs[ring, i] * (1 - k))
            for i in range(3): img[py, px, i] = col[i]
    return img

class Renderer:
    def __init__(self, w):
        self.w, A = w, Assets(); qs, qn, Q, QT = [0], [0], [], []
        gt = quads_of(A, 'minecraft:grass_block', (('snowy', 'false'),))
        for i, (n, p) in enumerate(w.pal):
            if i == 0: q = gt
            elif n.endswith(':air') or n.endswith('barrier') or n.endswith('unseen_bridge'): q = []
            else: q = quads_of(A, n, p)
            if i: qs.append(len(Q)); qn.append(len(q))
            else: qn[0] = 0
            if i == 0: base = q
            else:
                for o, du, dv, u0, v0, u1, v1, t, tint, sh, gl in q: Q.append([o, du, dv]); QT.append([u0, v0, u1, v1, t, tint, sh, gl])
        self.vox = w.a.astype(np.int32); wet = np.array(['water' == n.split(':')[-1] or dict(p).get('waterlogged') == 'true' for n, p in w.pal])[w.a]; pure = np.array([n.endswith(':water') for n, _ in w.pal])[w.a]
        self.vox[:, :-1][pure[:, :-1] & wet[:, 1:]] = 1      # only the surface of water is drawn
        g = len(qs); qs.append(len(Q)); qn.append(len(base))
        for o, du, dv, u0, v0, u1, v1, t, tint, sh, gl in base: Q.append([o, du, dv]); QT.append([u0, v0, u1, v1, t, tint, sh, gl])
        low = self.vox[:, :GROUND - Y0 + 1]; low[low == 0] = g
        soil = w.index.get(('minecraft:dirt', ()))
        if soil: low[:, :-1][low[:, :-1] == g] = soil       # the flat world has grass on top only
        self.variants(A, w, qs, qn, Q, QT); self.reach(w, qs, qn, Q, QT)
        self.qs, self.qn, self.Q, self.QT = np.array(qs), np.array(qn), np.array(Q, float), np.array(QT, float)
        self.tex = np.stack(A.imgs); self.bl, self.sl = w.light(); _, _, em = w.masks()
        self.emi = np.zeros(len(qs), np.int16)
        from world import EMIT
        for i, (n, p) in enumerate(w.pal): self.emi[i] = 0 if n.endswith('light') else EMIT.get(n, EMIT.get(n.replace('minecraft:', ''), 0))
        for i, j in self.alias.items(): self.emi[i] = self.emi[j] if j < len(w.pal) else 0
        ref = MODULE.parent.parent / 'design/reference/data/hogwarts_saga/worldgen/biome'
        hexc = lambda s: [int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        self.fog, self.tints = [], []
        for b in ('edge', 'middle', 'deep'):
            j = json.loads((ref / f'forest_{b}.json').read_text()); at, e = j['attributes'], j['effects']
            self.fog.append(hexc(at['minecraft:visual/fog_color']) + [at['minecraft:visual/fog_start_distance'], at['minecraft:visual/fog_end_distance']])
            self.tints.append([[1, 1, 1], hexc(e['foliage_color']), hexc(e['grass_color']), hexc(e['water_color'])] + [[(c >> s & 255) / 255 for s in (16, 8, 0)] for c in FIXED.values()])
        self.fog, self.tints = np.array(self.fog), np.array(self.tints)
    def variants(self, A, w, qs, qn, Q, QT):
        """Blocks with several looks get one per cell, as in the game."""
        self.alias = {}
        for i, (n, p) in enumerate(w.pal):
            if not n.startswith('hogwarts_saga:') or not qn[i] or n.endswith('unseen_bridge'): continue
            v = list(A.js('blockstates', n).get('variants', {}).values()); m = max((len(x) if isinstance(x, list) else 1) for x in v)
            if m < 2: continue
            at = np.argwhere(self.vox == i); pick = (at[:, 0] * 7 + at[:, 1] * 13 + at[:, 2] * 5 + at[:, 0] * at[:, 2]) % m
            for k in range(1, m):
                c = at[pick == k]
                if not len(c): continue
                q = quads_of(A, n, p, k); self.alias[len(qs)] = i; self.vox[c[:, 0], c[:, 1], c[:, 2]] = len(qs); qs.append(len(Q)); qn.append(len(q))
                for o, du, dv, *t in q: Q.append([o, du, dv]); QT.append(t)
    def reach(self, w, qs, qn, Q, QT):
        """Models may stick out of their cell; the cells around them get a copy of those faces."""
        big = {}
        for i in range(len(qs)):
            if not qn[i]: continue
            c = np.array([[o, o + a, o + b, o + a + b] for o, a, b in Q[qs[i]:qs[i] + qn[i]]]); lo, hi = c.min(1), c.max(1)
            if lo.min() < -.02 or hi.max() > 1.02: big[i] = (lo, hi)
        more = {}
        for i, (lo, hi) in big.items():
            D = [(x, y, z) for x in range(-2, 3) for y in range(-2, 3) for z in range(-2, 3) if (x, y, z) != (0, 0, 0)]; at = np.argwhere(self.vox == i)
            for d in D:
                k = np.nonzero(((lo < np.array(d) + .999) & (hi > np.array(d) + .001)).all(1))[0]
                if len(k):
                    for c in at: more.setdefault(tuple(c + d), []).append((i, d, k))
        seen = {}
        for c, l in more.items():
            if not (0 <= c[0] < NX and 0 <= c[1] < NY and 0 <= c[2] < NZ): continue
            own = int(self.vox[c]); key = (own, tuple(sorted((i, d) for i, d, _ in l))); j = seen.get(key)
            if j is None:
                j = seen[key] = len(qs); s = len(Q); Q.extend(Q[qs[own]:qs[own] + qn[own]]); QT.extend(QT[qs[own]:qs[own] + qn[own]])
                for i, d, k in l:
                    for f in k: o, a, b = Q[qs[i] + f]; Q.append([o - np.array(d), a, b]); QT.append(QT[qs[i] + f])
                qs.append(s); qn.append(len(Q) - s); self.alias[j] = self.alias.get(own, own)
            self.vox[c] = j
    def shot(self, path, pos, yaw, pitch, fov=70, size=(960, 540), time='night', fog=True, layer=None, maxd=260):
        """yaw and pitch as in the game. layer: (depth, rgb) of an entity picture from the same camera."""
        W, H = size; a, b = math.radians(yaw), math.radians(pitch)
        f = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        k = math.tan(math.radians(fov) / 2)
        sun = {'night': (.16, [.75, .85, 1.25], [.028, .032, .045], [.02, .03, .06]), 'dusk': (.5, [1.05, .9, .85], [.03, .03, .035], [.45, .38, .42]), 'day': (1., [1, 1, 1], [.03, .03, .03], [.47, .65, 1.])}[time]
        fo = self.fog.copy(); fo[:, :3] *= {'night': .22, 'dusk': .55, 'day': 1.}[time]
        if not fog: fo[:, 3:] = 1e5, 2e5
        z = np.full((H, W), 1e9, np.float64) if layer is None else layer[0]; c = np.zeros((H, W, 3)) if layer is None else layer[1]
        img = trace(W, H, np.array(pos, float), f, r * k * W / H, u * k, self.vox, self.qs, self.qn, self.Q, self.QT, self.tex, self.bl, self.sl, self.emi, self.tints, fo,
                    np.array(sun[3]), sun[0], np.array(sun[1]), np.array(sun[2]), np.array([1.5, 1.25, .95]), float(maxd), z, c)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); im.save(path); return im
    def top(self, path, box=None, y=200, time='day', scale=3):
        """Map from above, cut at height y."""
        x0, x1, z0, z1 = box or (X0, X0 + NX, Z0, Z0 + NZ); a = self.vox[:, :min(NY, y - Y0 + 1)]
        img = np.zeros((z1 - z0, x1 - x0, 3)); avg = np.zeros((len(self.qn), 3))
        for i in range(len(self.qn)):
            if self.qn[i]:
                k = max(range(self.qs[i], self.qs[i] + self.qn[i]), key=lambda k: self.QT[k, 6]); t = self.tex[int(self.QT[k, 4])]; m = t[..., 3] > .1
                if m.any(): avg[i] = t[m][:, :3].mean(0) * self.tints[1][int(self.QT[k, 5])]
        has = self.qn[a] > 0; topy = a.shape[1] - 1 - np.argmax(has[:, ::-1], 1)
        for x in range(x0, x1):
            for z in range(z0, z1):
                i, k = x - X0, z - Z0; yy = topy[i, k]; c = avg[a[i, yy, k]] * (.45 + .55 * min(1, max(0, (yy + Y0 - 58) / 45)))
                b = self.bl[i, min(yy + 1, NY - 1), k] / 15
                img[z - z0, x - x0] = c + np.array([.5, .42, .2]) * b * b
        Image.fromarray((np.clip(img * 1.5, 0, 1) * 255).astype(np.uint8)).resize(((x1 - x0) * scale, (z1 - z0) * scale), Image.NEAREST).save(path)

def gui(A, name, px=96):
    """An item as the inventory shows it: straight view, its own gui settings."""
    tx, el = A.model(f'hogwarts_saga:item/{name}'); m = A.js('models', f'hogwarts_saga:item/{name}'); g = m['display']['gui']
    class One:
        js = lambda s, k, r: {'variants': {'': {'model': 'x'}}}; model = lambda s, r: (tx, el); texture = A.texture
    q = quads_of(One(), 'hogwarts_saga:x', ()); M = rot('x', g['rotation'][0]) @ rot('y', g['rotation'][1]) @ rot('z', g['rotation'][2]); k = g['scale'][0]; off = np.array(g['translation']) / 16
    im, zb = np.zeros((px, px, 4)), np.full((px, px), -1e9); L = np.array([.35, .8, .48]); L /= np.linalg.norm(L); gx, gy = np.meshgrid((np.arange(px) + .5) / px - .5, .5 - (np.arange(px) + .5) / px)
    for o, a, b, u0, v0, u1, v1, t, _, _, gl in q:
        o, a, b = M @ ((o - .5) * k) + off, M @ a * k, M @ b * k; n = np.cross(b, a); n /= np.linalg.norm(n) + 1e-9; det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-9 or n[2] <= 0: continue
        dx, dy = gx - o[0], gy - o[1]; u = (dx * b[1] - dy * b[0]) / det; v = (a[0] * dy - a[1] * dx) / det; ok = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1); z = o[2] + a[2] * u + b[2] * v; ok &= z > zb
        T = A.imgs[t][np.clip(((v0 + (v1 - v0) * v) * 16).astype(int), 0, 15), np.clip(((u0 + (u1 - u0) * u) * 16).astype(int), 0, 15)]; ok &= T[..., 3] > .1; li = 1 if gl else .45 + .55 * max(0, n @ L); im[ok, :3] = T[ok, :3] * li; im[ok, 3] = 1; zb[ok] = z[ok]
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
def sheet(out, time='day'):
    """All blocks of the module side by side, and all items below."""
    from world import World
    w = World(); w.fill((-250, 62, -200), (-225, 63, 206), 'smooth_stone'); S = 'hogwarts_saga:'; rows = [[('pale_mushroom', {})] * 7, [('moon_bloom', {})] * 7, [('gloom_fern', {})] * 7, [('bracken', {})] * 5, [('burnt_rune', dict(facing='south', rune=i)) for i in range(6)], [('lantern_moss', {})] * 5,
        [('web_lamp', dict(hanging='false')), ('web_lamp', dict(hanging='true')), ('star_stone', dict(facing='north', fixed='false', lit='false', star=0, turning='false')), ('star_stone', dict(facing='north', fixed='false', lit='true', star=1, turning='true')), ('star_stone', dict(facing='north', fixed='true', lit='true', star=2, turning='false')), ('willow_knot', dict(facing='north', lit='false')), ('willow_knot', dict(facing='north', lit='true'))]]
    rows += [[(n, dict(facing='north', kind=i)) for i in range(6)] for n in ('root_tangle', 'shelf_fungus', 'broken_broom', 'egg_sac', 'cocoon', 'old_bones', 'giant_marble', 'hermit_scraps', 'forest_trace')] + [[('star_line', dict(facing='north', kind=i, lit=l)) for l in ('false', 'true') for i in (0, 1, 3)]]; cams = []
    z = -198
    for r, row in enumerate(rows):
        g = 4 if r > 6 else 2; x0 = -230; L = (len(row) - 1) * g
        for i, (n, p) in enumerate(row):
            zz = z + i * g
            if n == 'lantern_moss': w.set(x0, 67, zz, 'stone'); w.set(x0, 66, zz, S + n, tip='false'); w.set(x0, 65, zz, S + n, tip='true')
            else:
                w.set(x0, 64, zz, S + n, **({**p, 'facing': 'west'} if 'facing' in p else p))
                if n == 'shelf_fungus' or n == 'hermit_scraps' and i in (1, 2, 4) or n == 'forest_trace' and i == 1: w.set(x0 + 1, 64, zz, 'dark_oak_log')
        d = L * .5 + 2; cams.append(((x0 - d + .5, 65.4 + d * .38, z + L / 2 + .5), -90, 20)); z += L + 6
    R = Renderer(w); ims = []; tmp = str(out) + '.tmp.png'
    for c, y, p in cams: ims.append(R.shot(tmp, c, y, p, 40, (760, 330), time, fog=False).copy())
    os.remove(tmp); A = Assets(); names = sorted(f.stem for f in (MODULE / 'assets/hogwarts_saga/items').glob('*.json')); H = (len(ims) + 1) // 2 * 330; s = Image.new('RGB', (1520, H + 230), (90, 96, 104))
    for i, im in enumerate(ims): s.paste(im, (i % 2 * 760, i // 2 * 330))
    for i, n in enumerate(names): im = gui(A, n); s.paste(im, (8 + i % 14 * 106, H + 8 + i // 14 * 110), im)
    s.save(out); return names
