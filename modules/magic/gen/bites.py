"""Bite marks: writes two eaten versions of every dish beside its model and lets the item show them while somebody eats. Run after items3d.py.

Every box of a model is cut into pieces along its longest side; the pieces under a round bite fall out. Plates and dishes stay whole.
"""
import json, math
from pathlib import Path
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'
FOOD = {'treacle_tart': (32, .22), 'shepherds_pie': (32, .30), 'sunday_roast': (32, .22), 'sherry_trifle': (32, .25), 'porridge': (32, .45), 'pumpkin_pasty': (32, 0)}     # ticks it takes, share of the height that is plate

def turn(p, r):
    """A point after the rotation of its box; the game knows one axis with an angle, or an angle for each axis."""
    if not r: return p
    o, q = r['origin'], list(p)
    for ax, deg in ([(r['axis'], r['angle'])] if 'axis' in r else [(k, r.get(k, 0)) for k in 'xyz']):
        a = math.radians(deg); i, k = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; u, v = q[i] - o[i], q[k] - o[k]; q[i], q[k] = o[i] + u * math.cos(a) - v * math.sin(a), o[k] + u * math.sin(a) + v * math.cos(a)
    return q
def pieces(e, n=5):
    a, b = e['from'], e['to']; ax = max((0, 2), key=lambda i: b[i] - a[i]); L = b[ax] - a[ax]; n = max(1, min(n, round(L / .9)))
    for i in range(n):
        lo, hi = a[ax] + L * i / n, a[ax] + L * (i + 1) / n; q = json.loads(json.dumps(e)); q['from'][ax], q['to'][ax] = round(lo, 3), round(hi, 3); t0, t1 = i / n, (i + 1) / n
        low, high = ('west', 'east') if ax == 0 else ('north', 'south'); side = e['faces'].get(low) or e['faces'].get(high) or next(iter(e['faces'].values()))
        for f, d in list(q['faces'].items()):
            if f in (low, high): continue
            u0, v0, u1, v1 = d['uv']; s0, s1 = t0, t1
            if ax == 0 and f == 'north' or ax == 2 and f == 'east': s0, s1 = 1 - t1, 1 - t0
            if ax == 2 and f == 'down': s0, s1 = 1 - t1, 1 - t0
            d['uv'] = [round(v, 4) for v in ((u0, v0 + (v1 - v0) * s0, u1, v0 + (v1 - v0) * s1) if ax == 2 and f in ('up', 'down') else (u0 + (u1 - u0) * s0, v0, u0 + (u1 - u0) * s1, v1))]
        for f in (low, high): q['faces'].setdefault(f, json.loads(json.dumps(side)))
        yield q
def main():
    for name, (ticks, plate) in FOOD.items():
        m = json.loads((A / f'models/item/{name}.json').read_text('utf-8')); E = m['elements']; C = [turn([(p + q) / 2 for p, q in zip(e['from'], e['to'])], e.get('rotation')) for e in E]
        y0, y1 = min(e['from'][1] for e in E), max(e['to'][1] for e in E); xs = [c[0] for e, c in zip(E, C) if c[1] > y0 + (y1 - y0) * plate] or [8]; base = y0 + (y1 - y0) * plate
        R = max(max(abs(v - 8) for p in (e['from'], e['to']) for v in (p[0], p[2])) for e in E); counts = []
        for k, holes in ((1, [(8 - R * .95, 8 - R * .35, R * .62)]), (2, [(8 - R * .95, 8 - R * .35, R * .8), (8 + R * .15, 8 - R * .95, R * .72), (8 - R * .2, 8 + R * .1, R * .5)])):
            out = []
            for e in E:
                if e['to'][1] <= base: out.append(e); continue
                ps = list(pieces(e)); keep = [q for q in ps if not any(math.hypot(c[0] - x, c[2] - z) < r for c in [turn([(a + b) / 2 for a, b in zip(q['from'], q['to'])], q.get('rotation'))] for x, z, r in holes)]
                out += [e] if len(keep) == len(ps) else keep
            counts.append(len(out)); (A / f'models/item/{name}_bite{k}.json').write_text(json.dumps({**m, 'elements': out}, separators=(',', ':')), 'utf-8')
        ref = lambda s: {'type': 'minecraft:model', 'model': f'hogwarts_saga:item/{name}{s}'}
        (A / f'items/{name}.json').write_text(json.dumps({'model': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:use_duration', 'remaining': False, 'entries': [{'threshold': ticks // 3, 'model': ref('_bite1')}, {'threshold': ticks * 2 // 3, 'model': ref('_bite2')}], 'fallback': ref('')}}, separators=(',', ':')) + '\n', 'utf-8')
        print(name, len(E), counts)
if __name__ == '__main__': main()
