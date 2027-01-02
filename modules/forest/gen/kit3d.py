"""Small sculpting kit for block and item models: boxes that may be turned freely, and limbs that run from one point to another. Units are pixels, 16 to a block."""
import json, math, random
from world import MODULE
A = MODULE / 'assets/hogwarts_saga'
NS = 'hogwarts_saga:'
SIDE = {'n': 'north', 's': 'south', 'e': 'east', 'w': 'west', 'u': 'up', 'd': 'down'}
def rgb(h, a=255): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
def r3(v): return [round(float(c), 3) + 0. for c in v]

class Sculpt:
    """One model. Textures are named by the file in textures/block; every box takes a window of its texture, so the pixels keep their size."""
    def __init__(self, seed=1): self.r, self.el, self.tx, self.move = random.Random(seed), [], {}, None
    def tex(self, name):
        full = name if ':' in name else NS + 'block/' + name; k = full.split('/')[-1]; self.tx[k] = full; return '#' + k
    def _uv(self, w, h, uv):
        if uv: return [float(c) for c in uv]
        w, h = max(.5, min(16, w)), max(.5, min(16, h)); u, v = self.r.randint(0, int(16 - math.ceil(w))), self.r.randint(0, int(16 - math.ceil(h))); return [u, v, round(u + w, 3), round(v + h, 3)]
    def box(self, f, t, tex, rot=None, origin=None, glow=0, faces='nsewud', uv=None, up=None, down=None, grain=False):
        """rot: degrees (x, y, z), applied in that order. uv: one window for all faces, or {face letter: window}. grain: the texture's vertical runs along z."""
        f, t = [min(a, b) for a, b in zip(f, t)], [max(a, b) for a, b in zip(f, t)]; d = [b - a for a, b in zip(f, t)]
        bad = [c for c in f + t if c < -16.001 or c > 32.001]; assert not bad, f'outside the 3 x 3 x 3 cells a model may use: {f} {t}'
        e = {'from': r3(f), 'to': r3(t), 'faces': {}}
        if rot and any(abs(a) > .01 for a in rot):
            o = r3(origin or [(a + b) / 2 for a, b in zip(f, t)]); n = [i for i in range(3) if abs(rot[i]) > .01]
            e['rotation'] = {'origin': o, 'axis': 'xyz'[n[0]], 'angle': round(rot[n[0]], 2)} if len(n) == 1 else {'origin': o, **{a: round(v, 2) for a, v in zip('xyz', rot)}}
        if glow: e['light_emission'] = int(glow)
        for k in faces:
            w, h = {'n': (d[0], d[1]), 's': (d[0], d[1]), 'e': (d[2], d[1]), 'w': (d[2], d[1]), 'u': (d[0], d[2]), 'd': (d[0], d[2])}[k]
            if min(w, h) <= 0: continue
            q = {'texture': self.tex(up if k == 'u' and up else (down or up or tex) if k == 'd' and (down or up) else tex)}; win = uv.get(k) if isinstance(uv, dict) else uv
            if grain and k in 'ew': q['uv'] = self._uv(h, w, win); q['rotation'] = 90
            else: q['uv'] = self._uv(w, h, win)
            e['faces'][SIDE[k]] = q
        self.el.append(e); return e
    def limb(self, p, q, w, h, tex, roll=0, over=0., **k):
        """A bar from p to q: w wide, h thick. over: how far it reaches past both ends."""
        d = [b - a for a, b in zip(p, q)]; L = math.sqrt(sum(c * c for c in d)); m = [(a + b) / 2 for a, b in zip(p, q)]
        if L < 1e-6: return
        if abs(d[0]) < 1e-3 and abs(d[2]) < 1e-3 and not roll: return self.box((m[0] - w / 2, m[1] - L / 2 - over, m[2] - h / 2), (m[0] + w / 2, m[1] + L / 2 + over, m[2] + h / 2), tex, **k)
        yaw, pit = math.degrees(math.atan2(d[0], d[2])), -math.degrees(math.asin(max(-1, min(1, d[1] / L))))
        return self.box((m[0] - w / 2, m[1] - h / 2, m[2] - L / 2 - over), (m[0] + w / 2, m[1] + h / 2, m[2] + L / 2 + over), tex, (pit, yaw, 0), m, grain=True, **k)
    def path(self, pts, w0, w1, tex, **k):
        """Bars through several points, thinning from w0 to w1."""
        n = len(pts) - 1
        for i, (a, b) in enumerate(zip(pts, pts[1:])): w = w0 + (w1 - w0) * i / max(1, n - 1); self.limb(a, b, w, w, tex, over=w * .25, **k)
    def ball(self, c, r, tex, squash=1., n=3, glow=0, **k):
        """Rounded lump from nested boxes, n steps."""
        rx, ry, rz = (r, r * squash, r) if not isinstance(r, tuple) else r
        S = {2: [(1, .62, .62), (.62, 1, .62), (.62, .62, 1)], 3: [(1, .5, .5), (.5, 1, .5), (.5, .5, 1), (.84, .84, .48), (.84, .48, .84), (.48, .84, .84), (.72, .72, .72)]}[n]
        for a, b, g in S: self.box((c[0] - rx * a, c[1] - ry * b, c[2] - rz * g), (c[0] + rx * a, c[1] + ry * b, c[2] + rz * g), tex, glow=glow, **k)
    def model(self, particle=None, parent=None, display=None, ao=True, scale=None):
        o = {}
        if parent: o['parent'] = parent
        if not ao: o['ambientocclusion'] = False
        o['textures'] = {**self.tx, 'particle': (particle if particle and ':' in particle else NS + 'block/' + particle) if particle else next(iter(self.tx.values()))}
        if display: o['display'] = display
        o['elements'] = self.el; return o
    def save(self, name, kind='block', **k): js(self.model(**k), f'models/{kind}/{name}.json'); return len(self.el)

def js(o, path):
    p = A / path; p.parent.mkdir(parents=True, exist_ok=True); s = json.dumps(o, separators=(', ', ': '))
    s = s.replace('"elements": [{', '"elements": [\n  {').replace('}, {"from"', '},\n  {"from"').replace('"elements"', '\n "elements"').replace('"display"', '\n "display"'); p.write_text(s + '\n', 'utf-8', newline='\n')

def shown(gui=(30, 225, 0), size=.625, hold=.4, at=(0, 0, 0), ground=.3, fixed=.6, tilt=(0, 45, 0), third=.4, lift=0):
    """Display settings of an item: every view shows the same solid model."""
    v = lambda r, t, s: {'rotation': list(r), 'translation': list(t), 'scale': [s] * 3}
    return {'gui': v(gui, at, size), 'ground': v((0, 0, 0), (0, 3 + lift, 0), ground), 'fixed': v((0, 180, 0), at, fixed), 'on_shelf': v((0, 180, 0), at, 1),
            'thirdperson_righthand': v((70, tilt[1], 0), (0, 3, 1), third), 'thirdperson_lefthand': v((70, tilt[1], 0), (0, 3, 1), third),
            'firstperson_righthand': v(tilt, (1, 2 + lift, 0), hold), 'firstperson_lefthand': v((tilt[0], tilt[1] + 180, tilt[2]), (1, 2 + lift, 0), hold)}
