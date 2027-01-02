#!/usr/bin/env python3
"""Last step of art.py for the items: the burnt rune as a stone of its own, and a first person grip that holds every item inside the picture. python items3d.py does it again. The kit is tools/itemkit.py."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parents[3] / 'tools'))
from itemkit import *
A = HERE.parent.parent / 'assets/hogwarts_saga'

def burnt_rune():
    """A flat stone with a rune burnt into it; the glow lies in the grooves."""
    m = Item('burnt_rune', mats=dict(st=Mat('1A1614 2C2622 443A34 5E5048 7E6C60 A08C7C', crust(.2), .16), fire=Mat('A83A10 E8702A FFB04A FFF0B0', crust(.24), 0, 0, glow=13), ash=Mat('0C0A0A 1A1514 2A211E', crust(.2), 0)))
    for i, (y, w, z) in enumerate(((1.4, 7, 1), (3.6, 9.6, 1.35), (6, 11.2, 1.5), (8.4, 11.4, 1.5), (10.8, 10.4, 1.4), (13, 8.2, 1.1))): m.mid((8 + .3 * math.sin(i * 2), y, 8), (w, 2.7, z * 2), 'st', (0, 0, 3 * math.sin(i * 1.7)))
    for a, b in (((8, 2.6), (8, 13)), ((8, 12.6), (11.4, 9.8)), ((11.4, 9.8), (8, 7.4)), ((8, 7.6), (4.6, 5)), ((4.6, 5), (5.6, 3.4))): m.limb((*a, 6.5), (*b, 6.5), 1.5, 'ash', over=.4, flat=.3); m.limb((*a, 6.35), (*b, 6.35), .75, 'fire', over=.2, flat=.5)
    for x, y in ((4.4, 10.2), (11.6, 5)): m.mid((x, y, 6.4), (.9, .9, .4), 'fire', (0, 0, 45))
    m.path([(11.8, 12.4, 6.7), (12.4, 10.6, 6.5), (11.6, 8.6, 6.4)], .35, 'ash'); m.path([(4, 7.6, 6.4), (3.2, 5.8, 6.5)], .35, 'ash')
    return m.pose((14, 152, 0), 5.4).save(A)
def corners(model):
    out = []
    for e in model['elements']:
        a, b = np.array(e['from'], float), np.array(e['to'], float); p = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); r = e.get('rotation')
        if r: o = np.array(r['origin'], float); R = turn((r['x'], r['y'], r['z']) if 'axis' not in r else [r['angle'] if r['axis'] == x else 0 for x in 'xyz']); p = (p - o) @ R.T + o
        out.append(p)
    return np.concatenate(out)
def hold(f):
    d = json.loads(f.read_text('utf-8')); p = corners(d); lo, hi = p.min(0), p.max(0); c = (lo + hi) / 2; k = 7 / (hi - lo).max()
    d['display']['firstperson_righthand'] = Item('x').grip((6, 205, 0), k, np.array([c[0], lo[1], c[2]]), (-1.6, 3.3, .6)); d['display'].pop('firstperson_lefthand', None)      # the game mirrors it for the left hand
    f.write_text(json.dumps(d, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
def main():
    burnt_rune(); fs = [f for f in sorted((A / 'models/item').glob('*.json')) if f.stem != 'burnt_rune' and 'elements' in json.loads(f.read_text('utf-8'))]
    for f in fs: hold(f)
    print('items3d forest: burnt_rune and', len(fs), 'grips')
if __name__ == '__main__': main()
