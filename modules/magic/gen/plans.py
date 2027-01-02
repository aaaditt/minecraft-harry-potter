#!/usr/bin/env python3
"""The seven sheets of the Marauder's Map, drawn from the real blocks of castle, grounds and forest. Run again when the builders change something. Needs Pillow and numpy."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent; REPO = ROOT.parent.parent; sys.path.insert(0, str(REPO / 'tools'))
from nbt import load
X0, Y0, Z0, NX, NY, NZ = -400, 50, -224, 768, 150, 592
FREE = re.compile(r'^(air|cave_air|void_air|structure_void|light|ladder|short_grass|tall_grass|fern|large_fern|cobweb|.*vine.*|.*torch|.*_sapling|.*carpet|.*rail|.*lantern|.*candle.*|.*chain|.*banner|.*sign|.*button|lever|.*_door|.*trapdoor|flower_pot|potted.*|.*tulip|poppy|dandelion|snow|kelp.*|.*seagrass|portrait|.*fence|.*bars|.*pane|.*roots|.*mushroom|lily.*|.*glow_lichen|enchanted_ceiling)$')
def world():
    c = np.zeros((NY, NZ, NX), np.uint8); c[:64 - Y0] = 1                            # 0 free, 1 solid, 2 water, 3 leaves, 4 path or floor of wood, 5 half blocks and furniture
    for m in ('grounds', 'forest', 'castle'):
        for t in json.loads((REPO / f'modules/{m}/data/hogwarts_saga/saga_map/{m}.json').read_text('utf-8'))['templates']:
            n = load(REPO / f"modules/{m}/data/hogwarts_saga/structure/{t['template'].split(':')[1]}.nbt"); n = n.get('', n) if 'blocks' not in n else n; k = []
            for p in n['palette']: b = p.get('id', '').split(':')[-1]; k.append(2 if b in ('water', 'bubble_column') else 3 if b.endswith('leaves') else 0 if FREE.match(b) else 4 if 'path' in b or b in ('gravel', 'coarse_dirt') else 5 if b.endswith(('_slab', '_stairs', '_wall')) or b in ('lectern', 'chest', 'barrel', 'bookshelf', 'cauldron') else 1)
            for b in n['blocks']:
                x, y, z = b['pos']; x += t['x'] - X0; y += t['y'] - Y0; z += t['z'] - Z0
                if 0 <= x < NX and 0 <= y < NY and 0 <= z < NZ: c[y, z, x] = k[b['state']]
    return c
INK, SOFT, PAPER = np.array([74, 50, 32]), np.array([150, 116, 78]), np.array([233, 219, 184])
def big(m, least=40):
    """Without the small patches: ledges, tree tops, lamp posts."""
    left = set(zip(*np.nonzero(m))); out = np.zeros_like(m)
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            z, x = todo.pop()
            for q in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
                if q in left: left.remove(q); todo.append(q); part.append(q)
        if len(part) >= least: out[tuple(np.array(part).T)] = True
    return out
def storey(c, low, high):
    s = c[low - Y0:high + 1 - Y0, -112 - Z0:112 - Z0, -112 - X0:112 - X0]; hard = np.isin(s, (1, 3, 5)); n = len(s)
    above = c[high + 1 - Y0:, -112 - Z0:112 - Z0, -112 - X0:112 - X0]; roof = np.isin(above, (1, 5)).any(0); walk = np.zeros(s.shape[1:], bool)
    for y in range(n - 2): walk |= hard[y] & ~hard[y + 1] & ~hard[y + 2] & (hard[y + 3:].any(0) | roof)
    walk |= (~hard[0] & ~hard[1] & np.isin(c[low - 1 - Y0, -112 - Z0:112 - Z0, -112 - X0:112 - X0], (1, 4, 5)) & (hard[2:].any(0) | roof)); solid = hard[:14].mean(0) > .55; walk = big(walk); wall = np.zeros_like(solid)
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): wall |= np.roll(walk, (dz, dx), (0, 1))
    wall &= ~walk; steps = (s == 5).any(0) & walk; out = np.zeros((*walk.shape, 4), np.uint8); out[walk] = [*(PAPER * .93).astype(int), 120]; out[steps] = [*SOFT, 90]; out[wall & solid] = [*INK, 235]; out[wall & ~solid] = [*INK, 130]; return out, walk.sum()
def outside(c):
    top = np.zeros((NZ, NX), int); kind = np.zeros((NZ, NX), int)
    for y in range(NY): m = c[y] > 0; top[m] = y; kind[m] = c[y][m]
    out = np.zeros((NZ, NX, 4), np.uint8); edge = lambda h: (np.abs(top - np.roll(top, 1, 0)) >= h) | (np.abs(top - np.roll(top, 1, 1)) >= h); zz, xx = np.mgrid[0:NZ, 0:NX]
    out[kind == 3] = [*SOFT, 70]; out[(kind == 3) & ((xx * 3 + zz * 5) % 7 < 2)] = [*INK, 120]; wet = kind == 2; out[wet] = [96, 120, 130, 80]; out[wet & (zz % 7 == 0) & ((xx + zz // 7 * 5) % 13 < 7)] = [70, 92, 104, 170]; shore = wet & ~(np.roll(wet, 1, 0) & np.roll(wet, -1, 0) & np.roll(wet, 1, 1) & np.roll(wet, -1, 1)); out[shore] = [*INK, 200]; out[kind == 4] = [*SOFT, 170]
    b = (top > 66 - Y0 + 1) & np.isin(kind, (1, 5)); out[b] = [*SOFT, 110]; out[edge(4) & np.isin(kind, (1, 5))] = [*INK, 220]; hill = edge(1) & ~edge(4) & np.isin(kind, (1,)) & ((xx + zz) % 3 == 0); out[hill] = [*SOFT, 120]; return out
def main():
    c = world(); D = ROOT / 'assets/hogwarts_saga/textures/gui/map'; D.mkdir(parents=True, exist_ok=True)
    src = (ROOT / 'java/dev/saga/magic/map/Footprints.java').read_text('utf-8')
    for n, a, b in re.findall(r'([A-Z]+)\((\d+), (\d+)\)', src[src.index('enum Storey'):].split(';')[0]):
        if n == 'OUTSIDE': im = outside(c); Image.fromarray(im).save(D / 'outside.png'); print('outside', im.shape); continue
        im, k = storey(c, int(a), int(b)); Image.fromarray(im).resize((448, 448), 0).save(D / f'{n.lower()}.png'); print(n.lower(), k, 'cells to walk on')
main()
