"""Which towers of the castle can be seen from the boat? Uses design/massing.json. Run: python sight.py [DUMP.npy]; with a dump of the built land it tells the truth, without one it looks for the best place for the stack."""
import json, sys
import numpy as np
from kit import *
import land as LAND
T = []
for m in json.loads((ROOT / 'design/massing.json').read_text('utf-8')):
    x, z = map(int, m['centre'].split()); T.append((m['id'], x, z, int(m['wall']), int(m['tip'])))
PTS = LAND.CROSSING


def rays(eye):
    """One ray for each tower, half way up its roof and at its wall top."""
    return [(n, np.array([(x, (w + t) / 2, z), (x, w - 12, z)], float)) for n, x, z, w, t in T]


def blocked(eye, tgt, solid):
    d = tgt - eye; L = np.hypot(d[0], d[2]); t = np.arange(2, min(L - 30, 140), .5) / L; p = eye + d * t[:, None]; return bool(solid(p).any())


def table(solid):
    for k, (x, z) in enumerate(PTS):
        e = np.array((x + .5, 65.2, z + .5)); hid = [n for n, q in rays(e) if all(blocked(e, t, solid) for t in q)]; print(f'{k:2} {x:4} {z:4}  hidden {len(hid)}/{len(T)}', ', '.join(hid))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        a = np.load(sys.argv[1], mmap_mode='r'); names = json.load(open(sys.argv[1] + '.json')); ok = np.array([bool(n) and n.split('[')[0] not in SOFT for n in names])
        def solid(p): q = np.floor(p).astype(int); m = (q[:, 1] > 63) & (q[:, 1] < 160); q = q[m]; return ok[a[q[:, 1], q[:, 2] - Z0, q[:, 0] - X0]]
        table(solid)
        for n, e in (('110 66 200', (110, 66, 200)), ('150 66 185', (150, 66, 185))): e = np.array(e, float); print(n, 'sees', [m for m, q in rays(e) if not all(blocked(e, t, solid) for t in q)])
    else:
        best = []
        path = LAND.spline(PTS)
        for sx in range(84, 126, 2):
            for sz in range(140, 176, 2):
                if np.hypot(path[:, 0] - sx, path[:, 1] - sz).min() < 8.5: continue
                f = lambda p: (np.hypot(p[:, 0] - sx, p[:, 2] - sz) < 5 - (p[:, 1] - 63) * .13) & (p[:, 1] < 78); s = [sum(all(blocked(np.array((x, 65.2, z)), t, f) for t in q) for _, q in rays(0)) for x, z in PTS[6:12]]; best.append((sum(s), s, sx, sz))
        for b in sorted(best, reverse=True)[:12]: print(b)
