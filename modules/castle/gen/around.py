"""The castle in its landscape: reads the EXPORTED templates of all map modules back, so the pictures show what the game will place.

  python around.py out_dir [view ...]     day and dusk pictures from the lake, the viaduct, Hogsmeade and the air
"""
import json, sys, time
import numpy as np
from kit import ROOT
import nbt as N
import render
LO, HI = (-190, 48, -170), (210, 200, 330)
def world():
    A = np.zeros([b - a for a, b in zip(LO, HI)], np.uint16); st, ids = ['void', 'air'], {'air': 1}
    for m in ('grounds', 'forest', 'castle'):
        f = ROOT / f'modules/{m}/data/hogwarts_saga/saga_map/{m}.json'
        if not f.exists(): continue
        for t in json.loads(f.read_text('utf-8'))['templates']:
            p = (t['x'], t['y'], t['z'])
            if any(p[i] >= HI[i] or p[i] + (16, 48, 16)[i] <= LO[i] for i in range(3)): continue
            d = N.load(ROOT / f"modules/{m}/data/hogwarts_saga/structure/{t['template'].split(':')[1]}.nbt"); pal = []
            for q in d['palette']:
                pr = q.get('properties') or q.get('Properties') or {}; s = (q.get('id') or q.get('Name')).replace('minecraft:', '') + ('[' + ','.join(f'{k}={v}' for k, v in sorted(pr.items())) + ']' if pr else '')
                if s not in ids: ids[s] = len(st); st.append(s)
                pal.append(ids[s])
            c = np.array([b['pos'] + [pal[b['state']]] for b in d['blocks']]); c[:, :3] += np.array(p) - LO; k = ((c[:, :3] >= 0) & (c[:, :3] < A.shape)).all(1); c = c[k]; A[c[:, 0], c[:, 1], c[:, 2]] = c[:, 3]
    return A, st
V = {'lake_dusk': ((84, 66, 175), 157, -14, dict(fov=66, mode='dusk')), 'headland': ((84, 66, 150), 157, -14, dict(fov=60, mode='night')), 'viaduct': ((-34, 67, 150), 192, -16, dict(fov=66)), 'hogsmeade': ((6, 90, 262), 180, -4, dict(fov=60)),
     'air': ((190, 205, 260), 142, 27, dict(fov=62)), 'west': ((-180, 84, 60), 256, -5, dict(fov=62, mode='dusk')), 'lake_day': ((110, 66, 200), 152, -10, dict(fov=60))}
if __name__ == '__main__':
    A, st = world(); f = sys.argv[1] + '/around.npz'; np.savez_compressed(f, A=A, states=np.array(st), marks='{}'); render.X0, render.Y0, render.Z0 = LO; s = render.Scene(f); print('scene ready', flush=True)
    for n in sys.argv[2:] or V: t = time.time(); e, y, p, o = V[n]; s.shoot(e, y, p, size=(1200, 700), **o).save(f'{sys.argv[1]}/{n}.png'); print(n, round(time.time() - t, 1), flush=True)
