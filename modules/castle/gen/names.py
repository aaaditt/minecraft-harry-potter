"""Checks every block of a snapshot against the game's own block list and our registry, with property names. python names.py snapshot.npz"""
import sys, json, re, zipfile, numpy as np
from render import JAR
from kit import MODULE
d = np.load(sys.argv[1], allow_pickle=True); A, st = d['A'], [str(s) for s in d['states']]; used = set(np.unique(A).tolist()); bad = 0
z = zipfile.ZipFile(JAR); van = {n.split('/')[-1][:-5] for n in z.namelist() if n.startswith('assets/minecraft/blockstates/')}
roots = list(MODULE.parent.glob('*/assets/*/blockstates/*.json')); own = {p.parts[-3] + ':' + p.stem for p in roots}
def props(n):
    f = json.loads(z.read(f'assets/minecraft/blockstates/{n}.json')); out = set()
    for k in f.get('variants', {}): out |= {q.split('=')[0] for q in k.split(',') if '=' in q}
    return out
for i in sorted(used):
    s = st[i]; n = s.split('[')[0].replace('minecraft:', '')
    if ':' in n: ok = n in own or not n.startswith('hogwarts_saga')
    else: ok = n in van or n in ('air', 'void') or s.startswith('#')
    if ok and ':' not in n and '[' not in s and n in van and (need := props(n)): print('no state given:', s, sorted(need))
    if not ok: bad += 1; print('UNKNOWN', s, int((A == i).sum()))
print('block names', 'OK' if not bad else 'WRONG', len(used), 'states')
