"""One picture of all twelve students, standing, walking and sitting: python looks.py OUT.png"""
import sys
from concurrent.futures import ProcessPoolExecutor
import pupils
from kit import sheet, view
def one(n):
    m, a, b = pupils.MODELS[n](); m.save = lambda *k: None; m.bake(b, quiet=True)
    k = dict(size=(300, 380), at=(0, .95, 0), dist=5.2, fov=26); return [(n, view(m, a['idle'], 0, 25, 6, **k)), ('', view(m, a['idle'], 0, 205, 6, **k)), ('walk', view(m, a['walk'], .2, 50, 6, **k)), ('sit', view(m, a['sit'], 0, 35, 8, **k))]
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as p: sheet(sys.argv[1], [x for r in p.map(one, pupils.MODELS) for x in r], 8)
