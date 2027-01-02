#!/usr/bin/env python3
"""The sculpted items of this module: python items3d.py [name ...]. art.py calls main() after it has written the item definitions. The kit is tools/itemkit.py, tools/itemview.py shows the result."""
import math, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parents[3] / 'tools'))
from itemkit import *
A = HERE.parent.parent / 'assets/hogwarts_saga'
TAU = 2 * math.pi; ITEMS = {}
def thing(f): ITEMS[f.__name__] = f; return f

@thing
def acceptance_letter():
    """A thick folded letter of old parchment: address on the front side below, flaps and the red seal on the side one sees."""
    m = Item('acceptance_letter', mats=dict(back=Mat('8A6C42 B4966A D0B588 E0CBA0 EEDDB8', paper(.08), .08), flap=Mat('A88A58 D0B684 EAD8AC F8ECC8 FFF8E0', paper(.06), .06), line=Mat('6A4E2E 8A6C46', flatpaint(), 0)))
    address = lines(26, 16, (4, 7, 10, 13), 21, '2A5A3A', margin=4)
    m.box((.8, 2.6, 7.4), (15.2, 13.2, 8.8), 'back', art={'s': address})
    n = 9                                                                              # side flaps and the lower one, in steps
    for i in range(n):
        t = (i + .5) / n; h = 10.4 * (1 - t); y = 7.9
        for q in (-1, 1): m.box((8 + q * 7.2, y - h / 2 - .02, 7.05), (8 + q * (7.2 - (i + 1) * .74), y + h / 2, 7.42), 'back')
    for i in range(8): w = 14 * (1 - (i + .5) / 8) + 1; m.box((8 - w / 2, 2.7 + i * .72, 6.7), (8 + w / 2, 2.7 + (i + 1) * .72 + .02, 7.1), 'paper')
    with m.at((8, 13.2, 7), (7, 0, 0), about=(8, 13.2, 7)):                             # the upper flap stands off a little
        for i in range(9): w = 14.4 * (1 - (i + .3) / 9.4); m.box((8 - w / 2, 13.2 - (i + 1) * .8 - .02, 6.2), (8 + w / 2, 13.2 - i * .8, 6.7), 'flap')
        for q in (-1, 1): m.limb((8 + q * 7, 13, 6.15), (8 + q * .6, 6.1, 6.15), .3, 'line', flat=.5)
        m.box((.9, 12.6, 6.1), (15.1, 13.4, 8.7), 'flap')
    seal(m, (8, 6.9, 5.4), 2.5)
    for q in (-1, 1): m.limb((8 + q * .6, 5.4, 5.7), (8 + q * 1.8, 1.6, 6.2), 1.2, 'red', flat=.3)
    return m.pose((14, 155, -6), 6.6, held='sheet').save(A)

def main(only=()):
    done = []
    for n, f in ITEMS.items():
        if not only or n in only: done += f()
    print('items3d core:', len(done), 'models'); return done
if __name__ == '__main__': main(sys.argv[1:])
