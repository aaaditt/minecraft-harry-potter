"""Writes the map as chunk column templates, much faster than one Python object per block. Same format as tools/nbt.py."""
import json, shutil
import numpy as np
from kit import *
from nbt import _pay, _str, _tag, DATA_VERSION
import gzip

CELL = np.dtype([('a', 'S11'), ('p', '>i4', 3), ('b', 'S8'), ('s', '>i4'), ('e', 'u1')])


def column(path, size, pal, pos, st, nbts, ents):
    n = len(st); r = np.zeros(n, CELL)
    r['a'] = b'\x09\x00\x03pos\x03\x00\x00\x00\x03'; r['b'] = b'\x03\x00\x05state'; r['p'], r['s'] = pos, st
    body = r.tobytes()                                                  # the last byte of each record is TAG_End
    extra = b''.join(_pay({'pos': list(p), 'state': s, 'nbt': t}) for p, s, t in nbts)
    blocks = b'\x0a' + (n + len(nbts)).to_bytes(4, 'big') + body + extra
    def entry(s):
        nm, _, pr = s.partition('[')
        d = {'id': nm if ':' in nm else 'minecraft:' + nm}
        if pr: d['properties'] = dict(p.split('=') for p in pr[:-1].split(','))
        return d
    root = b'\x0a\0\0'
    for k, v in (('DataVersion', DATA_VERSION), ('size', list(size)), ('palette', [entry(s) for s in pal]), ('entities', ents)): root += bytes([_tag(v)]) + _str(k) + _pay(v)
    root += b'\x09' + _str('blocks') + blocks + b'\0'
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0, compresslevel=9) as g: g.write(root)
    return path.stat().st_size


def export(w, first=()):
    out = HERE.parent / 'data/hogwarts_saga/structure/grounds'
    shutil.rmtree(out, ignore_errors=True)
    lst, total, cells = [], 0, 0
    nb, en = {}, {}
    for (x, y, z), t in w.nbt.items(): nb.setdefault(((x - X0) // 16, (y - Y0) // 48, (z - Z0) // 16), []).append((x, y, z, t))
    for x, y, z, t in w.ents: en.setdefault((int((x - X0) // 16), int((y - Y0) // 48), int((z - Z0) // 16)), []).append((x, y, z, t))
    for cz in range(NZ // 16):
        for cx in range(NX // 16):
            for cy in range((NY + 47) // 48):
                s = w.a[cy * 48:(cy + 1) * 48, cz * 16:cz * 16 + 16, cx * 16:cx * 16 + 16]
                if not s.any(): continue
                ys = np.nonzero(s.any(axis=(1, 2)))[0]; y0, y1 = int(ys[0]), int(ys[-1]); s = s[y0:y1 + 1]
                yy, zz, xx = np.nonzero(s); st = s[yy, zz, xx]
                u, inv = np.unique(st, return_inverse=True); pos = np.stack([xx, yy, zz], 1)
                ox, oy, oz = cx * 16 + X0, cy * 48 + Y0 + y0, cz * 16 + Z0
                keep = np.ones(len(st), bool); nbts = []
                for x, y, z, t in nb.get((cx, cy, cz), []):
                    k = np.nonzero((pos == (x - ox, y - oy, z - oz)).all(1))[0]
                    if len(k): keep[k[0]] = False; nbts.append(((int(x - ox), int(y - oy), int(z - oz)), int(inv[k[0]]), t))
                ents = [{'pos': [float(x - ox), float(y - oy), float(z - oz)], 'blockPos': [int((x - ox) // 1), int((y - oy) // 1), int((z - oz) // 1)], 'nbt': t} for x, y, z, t in en.get((cx, cy, cz), [])]
                name = f'c{cx:02d}_{cz:02d}_{cy}'
                total += column(out / f'{name}.nbt', (16, y1 - y0 + 1, 16), [w.names[i] for i in u], pos[keep], inv[keep], nbts, ents)
                cells += len(st); lst.append({'template': f'hogwarts_saga:grounds/{name}', 'x': ox, 'y': oy, 'z': oz})
    def rank(t):
        for i, (x0, y0, z0, x1, y1, z1) in enumerate(first):
            if x0 <= t['x'] + 15 and t['x'] <= x1 and z0 <= t['z'] + 15 and t['z'] <= z1 and y0 <= t['y'] + 47 and t['y'] <= y1: return (i, 0)
        return (len(first), (t['x'] ** 2 + (t['z'] - 125) ** 2))
    lst.sort(key=lambda t: (rank(t), t['y'], t['z'], t['x']))
    print(f'{len(lst)} columns, {cells} blocks, {total / 1e6:.2f} MB, {len(w.names)} states, {len(w.nbt)} block entities, {len(w.ents)} entities')
    return lst, total
