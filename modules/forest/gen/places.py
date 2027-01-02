"""The hand-built places. Feet level is y 64 unless a place says otherwise."""
import math, random
from world import World, GROUND, EMIT
from trees import Wood, tree, dead, stroke, clump, branch, roots, hang, ball
S = 'hogwarts_saga:'

def disc(cx, cz, r):
    n = int(r + 1)
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            d = math.hypot(x, z)
            if d <= r: yield cx + x, cz + z, d
def pick(rng, *opts):
    """opts: (weight, name, props)"""
    t = rng.uniform(0, sum(o[0] for o in opts))
    for o in opts:
        t -= o[0]
        if t <= 0: return o
    return opts[-1]
def surface(w, x, z, name, **p): w.set(x, w.ground(x, z), z, name, **p)
def on(w, x, z, name, **p):
    y = w.ground(x, z) + 1
    if w.empty(x, y, z) and w.full(x, y - 1, z): w.set(x, y, z, name, **p); return True
def shroom(w, x, z): return on(w, x, z, S + 'pale_mushroom')
def tall(w, x, z, name):
    y = w.ground(x, z) + 1
    if w.empty(x, y, z) and w.empty(x, y + 1, z): w.set(x, y, z, name, half='lower'); w.set(x, y + 1, z, name, half='upper')
def carpet(w, x, y, z, name='moss_carpet'):
    if w.empty(x, y, z) and w.full(x, y - 1, z): w.set(x, y, z, name)
WALL = dict(up='true', north='none', south='none', east='none', west='none', waterlogged='false')
def stair(f, half='bottom', shape='straight'): return dict(facing=f, half=half, shape=shape, waterlogged='false')
def slab(t='bottom'): return dict(type=t, waterlogged='false')
def loot(table): return {'id': 'minecraft:barrel', 'LootTable': S + 'chests/' + table}
def lamp(w, x, y, z, soul=True): w.set(x, y, z, 'soul_lantern' if soul else 'lantern', hanging='true', waterlogged='false')

FACE = ('north', 'east', 'south', 'west')
def toward(dx, dz): return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else ('south' if dz > 0 else 'north')
def prop(w, x, y, z, name, kind=0, facing='north', **p): w.set(x, y, z, S + name, kind=kind, facing=facing, **p)
def lay(w, rng, x, z, name, kind=None, facing=None):
    """A prop on the ground, if there is room."""
    return on(w, x, z, S + name, kind=rng.randrange(6) if kind is None else kind, facing=facing or rng.choice(FACE))
def glow(w, x, y, z, level):
    if w.empty(x, y, z): w.set(x, y, z, 'light', level=level, waterlogged='false')
def shaft(w, x, z, y0, y1):
    """Moonlight that reaches the ground. The third piece from below gives the light."""
    for y in range(y0, y1):
        if w.empty(x, y, z): w.set(x, y, z, S + 'moonbeam', lit=y == y0 + 2)
def litter(w, rng, x, z): on(w, x, z, 'leaf_litter', facing=rng.choice(FACE), segment_amount=rng.randint(2, 4))
class Rock:
    """Stands in for Wood, so that stroke() can build stones."""
    def __init__(self, w, name): i = w.idx(name); self.bark = {a: i for a in 'xyz'}
def boxed(w, cx, cy, cz, r):
    """Unseen walls round a model that is larger than its cell."""
    for x, y, z in ball(int(r * 10)):
        if (x, y, z) != (0, 0, 0) and w.empty(cx + x, cy + y, cz + z): w.set(cx + x, cy + y, cz + z, 'barrier', waterlogged='false')

def clearing(w, rng):
    """A stage: bare earth, one shaft of moonlight in the middle, and the largest trunks of the forest leaning in."""
    cx, cz = -260, 0
    for x, z, d in disc(cx, cz, 20):
        v = d + 2.5 * w.mixes[1][x + 384, z + 208]; b = 'soul_soil' if v < 8 else 'coarse_dirt' if v < 12.5 else 'podzol'; surface(w, x, z, b, **(dict(snowy='false') if b == 'podzol' else {})); r = rng.random()
        if d > 5.6 and w.path[x + 384, z + 208] > .3:
            if r < .2: litter(w, rng, x, z)
            elif r < .24 and d > 12: lay(w, rng, x, z, 'root_tangle')
            elif r < .27 and d > 13: on(w, x, z, S + 'bracken')
        elif d > 3 and r < .06: litter(w, rng, x, z)
    shaft(w, cx, cz, 64, 96)
    black = Wood(w, 'dark_oak_wood', 'dark_oak_leaves', hang='pale_hanging_moss', hangs=.02)
    for i in range(11):                                     # they lean over the ring
        a = i * 6.283 / 11 + .2; R = rng.uniform(17.5, 19.5); x, z = round(cx + math.cos(a) * R), round(cz + math.sin(a) * R)
        if w.near_path(x, z, 4.2) or abs(math.atan2(math.sin(a - 3.14), math.cos(a - 3.14))) < .5: continue
        H = rng.randint(27, 34); q = (x + .5, 62, z + .5); tw = rng.uniform(0, 6)
        for s in range(1, 9):
            t = s / 8; p = (x + .5 - math.cos(a) * 5.5 * t * t + 1.3 * math.sin(tw + t * 6) * t, 63 + H * t, z + .5 - math.sin(a) * 5.5 * t * t + 1.3 * math.cos(tw + t * 6) * t); stroke(w, black, q, p, 3.7 - 2 * (t - .125), 3.7 - 2 * t); q = p
            if s > 4: branch(w, rng, black, p, a + rng.uniform(-1.9, 1.9), .35, 9, 1.4, 1, 4.6 if s > 5 else 0, .5)
        roots(w, rng, black, x + .5, 63, z + .5, 8, 7, 2, 7); clump(w, rng, black, q, 5, 3)
    for x in range(cx - 4, cx + 5):                        # the landing stays open to the sky
        for z in range(cz - 4, cz + 5):
            for y in range(64, 111): w.set(x, y, z, 'air') if w.get(x, y, z) and not w.name(x, y, z) in ('moonbeam', 'leaf_litter') else None
    log = Wood(w, 'dark_oak_wood')                         # a fallen giant is the backdrop in the west, its root plate torn out
    stroke(w, log, (cx - 15, 65.6, cz - 14), (cx - 17, 66, cz + 9), 3.3, 2)
    for k in range(9): a = k * .698; q = (cx - 15, 66, cz - 15); stroke(w, log, q, (q[0] + 5.5 * math.cos(a), max(63.5, 66.5 + 5 * math.sin(a)), q[2] - rng.uniform(.5, 3)), 1.5, .5)
    for z in range(-18, 13):
        for x in range(-21, -10):
            for y in range(71, 65, -1):
                if w.full(cx + x, y - 1, cz + z) and w.empty(cx + x, y, cz + z):
                    if rng.random() < .55: w.set(cx + x, y, cz + z, 'moss_carpet')
                    break
    for k in range(9): z = cz - 11 + 2 * k; lay_on_bark(w, rng, cx - 13, rng.randint(64, 66), z, 'east')

def lay_on_bark(w, rng, x, y, z, f):
    """Shelf fungus: looks for the bark behind it."""
    dx, dz = {'east': (-1, 0), 'west': (1, 0), 'south': (0, -1), 'north': (0, 1)}[f]
    for _ in range(4):
        if w.empty(x, y, z) and 'wood' in w.name(x + dx, y, z + dz): prop(w, x, y, z, 'shelf_fungus', rng.randrange(6), f); return True
        x += dx; z += dz
def centaur(w, rng):
    """Twelve leaning stones of one kind, a sunken floor, and the sky drawn in it."""
    cx, cz = -230, -90; tuff = Rock(w, 'tuff')
    for x, z, d in disc(cx, cz, 15):
        if d < 9.4:
            u, v = x - cx + (z - cz) // 3, z - cz; joint = u % 3 == 0 or v % 3 == 0; gone = w.mixes[2][x + 384, z + 208] > .45
            surface(w, x, z, 'moss_block' if joint and rng.random() < .55 or gone else 'polished_tuff' if (u // 3 + v // 3) % 3 else 'tuff_bricks')
            if gone and rng.random() < .3: on(w, x, z, 'short_grass')
        else:
            surface(w, x, z, w.mix(x, z, ['moss_block', 'moss_block', 'coarse_dirt']))
            if rng.random() < .14 and d > 12.6: on(w, x, z, rng.choice([S + 'bracken', 'fern', 'moss_carpet']))
            elif rng.random() < .1: on(w, x, z, 'moss_carpet')
    clues, stones, lines, want, tops = [], [], [], (2, 0, 3), {}
    for i in range(12):
        a = i * math.pi / 6; H = [8, 5, 6, 7, 5.5, 6, 8, 5, 6.5, 6, 5, 7][i]; R = 12.3; px, pz = cx + .5 + math.cos(a) * R, cz + .5 + math.sin(a) * R
        if w.near_path(int(px), int(pz), 1.4): continue
        ln = rng.uniform(-1.1, .9); top = (px - math.cos(a) * ln, 63 + H, pz - math.sin(a) * ln); stroke(w, tuff, (px, 62, pz), top, 2.1, .9); tops[i] = top
        for x, z, d in disc(round(px), round(pz), 2.4):
            if rng.random() < .55: on(w, x, z, 'moss_carpet')
        if i % 4 == 3:                                      # the clue is cut into the stone, at eye height
            s = i // 4; f = toward(-math.cos(a), -math.sin(a)); X, Z = round(cx + math.cos(a) * 11), round(cz + math.sin(a) * 11)
            w.set(X, 64, Z, 'tuff'); w.set(X, 65, Z, S + 'star_stone', star=want[s], lit='true', fixed='true', facing=f, turning='false'); w.set(X, 66, Z, 'tuff'); clues.append((X, 65, Z))
            qx, qz = round(cx + math.cos(a) * 6.4), round(cz + math.sin(a) * 6.4); w.set(qx, 64, qz, S + 'star_stone', star=(want[s] + 1 + s) % 4, lit='false', fixed='false', facing=f, turning='false'); stones.append((qx, 64, qz))
    for i, j in ((0, 1), (5, 6), (9, 10)):                  # three lintels, one of them crooked
        if i not in tops or j not in tops: continue
        p, q = tops[i], tops[j]; y = max(p[1], q[1]) + .6; stroke(w, tuff, (p[0], y, p[2]), (q[0], y + (.8 if i == 5 else 0), q[2]), 1.3, 1.3)
        for k, t in ((i, p), (j, q)): stroke(w, tuff, t, (t[0], y, t[2]), 1, 1)
    def line(x, z, dx, dz):
        y = w.ground(x, z) + 1
        if w.empty(x, y, z) and w.path[x + 384, z + 208] > -9: prop(w, x, y, z, 'star_line', (3 if dx and dz else 0) + rng.randrange(3), 'north' if not dx else 'east' if not dz else 'north' if dx * dz < 0 else 'east', lit='false'); lines.append((x, y, z))
    for k in range(1, 6):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): line(cx + dx * k, cz + dz * k, dx, dz)
        if k < 5:
            for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)): line(cx + dx * k, cz + dz * k, dx, dz)
    shaft(w, cx, cz, 64, 94)
    for a in range(6): glow(w, round(cx + 10 * math.cos(a * 1.047 + .5)), 66, round(cz + 10 * math.sin(a * 1.047 + .5)), 6)
    w.mark('exam.circle', (cx, 64, cz)); w.mark('secret.centaur_circle', (cx, 64, cz)); w.mark('forest.star_stones', *stones); w.mark('forest.star_clues', *clues); w.mark('forest.star_lines', *lines)
    w.mark('npc.orivane.1', (cx - 2, 64, cz - 8)); w.mark('npc.centaur.1', (cx + 8, 64, cz + 4)); w.mark('npc.centaur.2', (cx - 8, 64, cz + 4))
def glade(w, rng):
    cx, cz = -280, 90; sx, sz = cx + 4, cz - 4
    white = Wood(w, 'birch_wood', 'pale_oak_leaves', hang=S + 'lantern_moss', hangs=.012)
    for x, z, d in disc(cx, cz, 15):
        surface(w, x, z, w.mix(x, z, ['moss_block', 'moss_block', 'moss_block', 'grass_block']), **({'snowy': 'false'} if w.mix(x, z, [0, 0, 0, 1]) else {}))
        a = math.atan2(z - cz, x - cx); swirl = math.sin(2 * a + d * .5); gap = w.mixes[2][x + 384, z + 208]          # drifts along two arms: dense inside, loose at the rim, with gaps
        if d > 3.4 and w.ground(x, z) == 63 and w.path[x + 384, z + 208] > .2 and gap < .4:
            if swirl > .7 and rng.random() < .88 or swirl > .35 and rng.random() < .3: on(w, x, z, S + 'moon_bloom')
            elif rng.random() < .05: on(w, x, z, rng.choice(['short_grass', 'lily_of_the_valley', 'moss_carpet']))
    for x, z, d in disc(sx, sz, 3.7):                       # a shallow round spring, lit from below
        if d < 2.7: w.set(x, 61, z, 'calcite'); w.set(x, 62, z, 'light', level=11, waterlogged='true') if d < 1.2 else w.set(x, 62, z, 'water', level=0); w.set(x, 63, z, 'water', level=0); w.set(x, 64, z, 'air')
        elif w.path[x + 384, z + 208] > 0: surface(w, x, z, 'calcite' if rng.random() < .75 else 'moss_block'); w.set(x, 64, z, 'air' if rng.random() < .6 else 'moss_carpet')
    shaft(w, sx, sz, 64, 92)
    for i in range(9):
        a = i * 6.283 / 9 + .45; r = rng.uniform(13.5, 15.5); x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
        if w.near_path(x, z, 3.5): continue
        tree(w, rng, white, x, z, rng.randint(13, 18), 1.4, 9, 3, 6, lean=.12, twist=.7, L=5, nroots=4, rl=3, rup=2)
    w.mark('secret.unicorn_glade', (cx, 64, cz)); w.mark('npc.unicorn.1', (cx - 3, 64, cz + 3))
def thestral(w, rng):
    cx, cz = -240, -40
    black = Wood(w, 'dark_oak_wood', hang='pale_hanging_moss')
    for x, z, d in disc(cx, cz, 13):
        b = w.mix(x, z, ['podzol', 'podzol', 'coarse_dirt']); surface(w, x, z, b, **(dict(snowy='false') if b == 'podzol' else {}))
        if d > 3 and w.path[x + 384, z + 208] > .3:
            r = rng.random()
            if r < .12: litter(w, rng, x, z)
            elif r < .16 and d > 8: lay(w, rng, x, z, 'root_tangle')
            elif r < .18 and d > 9: on(w, x, z, S + 'bracken')
            elif r < .21: lay(w, rng, x, z, 'forest_trace', 0)                  # hoof prints
    for i in range(8):
        a = i * 6.283 / 8 + .3; r = rng.uniform(12.5, 14.5); x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
        if w.near_path(x, z, 2.5): continue
        dead(w, rng, black, x, z, rng.randint(12, 18), 1.6)
    for k, n in enumerate((3, 2, 1, 0, 0, 1, 2)): w.set(cx - 7 + k, 64, cz + 6, 'air'); surface(w, cx - 7 + k, cz + 6, 'moss_block'); prop(w, cx - 7 + k, 64, cz + 6, 'old_bones', n, 'east')     # something large lay down here long ago
    w.set(cx, 64, cz + 6, 'air'); w.set(cx + 2, 64, cz + 6, 'air'); prop(w, cx + 1, 64, cz + 6, 'old_bones', 4, 'east')
    w.set(cx + 5, 64, cz - 4, 'cauldron'); w.set(cx + 6, 64, cz - 4, 'barrel', facing='up', open='false', nbt=loot('forest_feed')); w.set(cx + 6, 64, cz - 3, 'air'); prop(w, cx + 6, 64, cz - 3, 'old_bones', 5, 'east')
    shaft(w, cx - 1, cz + 2, 64, 90)
    w.mark('secret.thestral_clearing', (cx, 64, cz)); w.mark('npc.luna.forest', (cx + 4, 64, cz - 3)); w.mark('npc.thestral.1', (cx - 4, 64, cz - 2)); w.mark('npc.thestral.2', (cx + 1, 64, cz - 6))
def pool(w, rng):
    cx, cz = -300, 40
    for x, z, d in disc(cx, cz, 13): surface(w, x, z, w.mix(x, z, ['moss_block', 'moss_block', 'coarse_dirt']))
    for x, z, _ in disc(cx, cz, 13):
        e = math.hypot((x - cx) / 7.6, (z - cz) / 6.6)
        if e < 1:
            dep = 4 if max(abs(x - cx), abs(z - cz)) <= 3 or e < .75 else 3 if e < .88 else 2
            for y in range(64 - dep, 64): w.set(x, y, z, 'water', level=0)
            w.set(x, 63 - dep, z, 'clay' if (x + z) % 5 else 'gravel'); w.h[x + 384, z + 208] = 63 - dep
            if dep == 2 and rng.random() < .3: w.set(x, 62, z, 'seagrass')
        elif e < 1.18 and rng.random() < .5: surface(w, x, z, rng.choice(['andesite', 'andesite', 'moss_block']))
    # The islet has no bridge. The water shows one: its mirror picture is really built, upside down, below the surface.
    ix, iz = cx - 4, cz - 2; grey = Wood(w, 'pale_oak_wood')
    for x, z, d in disc(ix, iz, 1.6):
        for y in range(59, 65): w.set(x, y, z, 'andesite' if y < 64 else 'moss_block')
        w.h[x + 384, z + 208] = 64
    q = (ix - .5, 64, iz - .5)                             # one bare tree, bent over the water
    for dx, y, dz, r in ((-.6, 66.5, -.3, .9), (-.2, 68.5, .4, .7), (1.2, 70, .8, .6), (3, 70.6, 1, .5)): p = (ix + dx, y, iz + dz); stroke(w, grey, q, p, r, r); q = p
    stroke(w, grey, (ix - .2, 68.5, iz + .4), (ix - 2.4, 70.6, iz - 1), .5, .5); w.set(ix, 65, iz, 'air'); w.set(ix, 66, iz, 'air')
    w.set(ix + 1, 65, iz - 1, 'white_candle', candles=3, lit='true', waterlogged='false')
    span = [(ix, z) for z in range(iz + 2, cz + 8) if w.name(ix, 62, z) == 'water']
    wet = lambda x, y, z: w.name(x, y, z) == 'water'; fence = dict(north='true', south='true', east='false', west='false', waterlogged='true')
    for k, (x, z) in enumerate(span):                      # deck, rails and lanterns, all the wrong way up
        t = (k + .5) / len(span); y = 61 if .2 < t < .8 else 62
        for a in (-1, 0, 1, 2):
            if wet(x + a, y, z): w.set(x + a, y, z, 'birch_slab' if abs(t - .2) < .07 or abs(t - .8) < .07 else 'birch_planks', **(dict(type='top', waterlogged='true') if abs(t - .2) < .07 or abs(t - .8) < .07 else {}))
            if a in (-1, 2) and wet(x + a, y - 1, z): w.set(x + a, y - 1, z, 'soul_lantern', hanging='true', waterlogged='true') if k % 3 == 1 else w.set(x + a, y - 1, z, 'birch_fence', **fence)
        for a in (0, 1): w.set(x + a, 64, z, S + 'unseen_bridge') if a == 0 or w.name(x + a, 63, z) == 'water' else None
    for i in range(20):                                    # stones, reeds and a rim of ice
        a = i * 6.283 / 20 + rng.uniform(-.1, .1); x, z = round(cx + 9.2 * math.cos(a)), round(cz + 8.2 * math.sin(a))
        if w.near_path(x, z, .6): continue
        if i % 3 == 0:
            for u, v, d in disc(x, z, 1.2):
                if rng.random() < .8 and not w.near_path(u, v, .3): on(w, u, v, 'andesite' if d < .5 else 'andesite_slab', **({} if d < .5 else slab()))
        elif i % 3 == 1: tall(w, x, z, 'tall_grass')
        else: on(w, x, z, S + 'gloom_fern')
    for x, z, _ in disc(cx, cz, 9):
        e = math.hypot((x - cx) / 7.6, (z - cz) / 6.6)
        if .8 < e < 1 and abs(x - ix) > 3 and w.mixes[2][x + 384, z + 208] > .3 and w.name(x, 63, z) == 'water': w.set(x, 63, z, 'ice')
    for x, z, d in disc(cx, cz, 13):
        if d > 9.5 and rng.random() < .1: on(w, x, z, rng.choice([S + 'bracken', 'moss_carpet', 'short_grass']))
    shaft(w, cx + 2, cz - 1, 64, 92); glow(w, ix, 66, iz + 5, 8)
    for z in (iz + 4, iz + 7): w.set(ix + 3, 61, z, 'light', level=11, waterlogged='true') if wet(ix + 3, 61, z) else None
    w.mark('story.still_pool', (cx, 60, cz)); w.mark('secret.still_pool', (ix, 65, iz)); w.mark('forest.pool_bridge', *[(x, 64, z) for x, z in span])

def car(w, rng):
    """It came down here and could not get out again: a trench, broken trees, and the forest growing over the back."""
    cx, cz = -215, 60; stump = Wood(w, 'oak_wood')
    for x, z, d in disc(cx, cz, 9.5): surface(w, x, z, w.mix(x, z, ['podzol', 'moss_block', 'moss_block']), **({'snowy': 'false'} if w.mix(x, z, [1, 0, 0]) else {}))
    for t in range(26):                                     # the trench it ploughed, one deep
        x, z = round(cx + 4 + t * .8), round(cz - 1 + t * .35)
        for u in (-2, -1, 0, 1, 2):
            if w.near_path(x, z + u, .8): continue
            if abs(u) < 2 and w.ground(x, z + u) == 63 and t < 20: w.set(x, 63, z + u, 'air'); w.set(x, 62, z + u, 'mud' if abs(u) == 1 else 'coarse_dirt'); w.h[x + 384, z + u + 208] = 62; w.set(x, 64, z + u, 'air')
            elif abs(u) == 2 and rng.random() < .6: surface(w, x, z + u, 'coarse_dirt'); on(w, x, z + u, 'coarse_dirt') if rng.random() < .3 else None
        if t % 5 == 2: lay(w, rng, x, z + rng.choice((-3, 3)), 'root_tangle')
    for x, z, l in ((cx + 11, cz + 8, 4), (cx + 17, cz + 3, 3), (cx - 7, cz - 5, 5)):   # broken off
        g = w.ground(x, z); stroke(w, stump, (x, g, z), (x + .6, g + l, z), 1.5, 1.2); roots(w, rng, stump, x + .5, g, z + .5, 5, 2.6, .9, 1.6)
        for k in range(4): a = k * 1.6; stroke(w, stump, (x, g + l, z), (x + math.cos(a) * 1.1, g + l + rng.uniform(.6, 2.4), z + math.sin(a) * 1.1), .5, .5)
        stroke(w, stump, (x + 1.5, g + 1.2, z - 2), (x + 6, g + 1, z - 3.4), 1.2, .6) if l > 2 else None
    stroke(w, stump, (cx - 6, 64.6, cz - 7), (cx + 5, 65.2, cz - 9), 1.3, .8)
    for x, z, d in disc(cx, cz, 9.5):
        r = rng.random()
        if d > 3.2 and w.path[x + 384, z + 208] > .5:
            if r < .1 and x > cx - 3: on(w, x, z, S + 'bracken')
            elif r < .17: lay(w, rng, x, z, 'root_tangle')
            elif r < .3: litter(w, rng, x, z)
            elif r < .34: on(w, x, z, 'moss_carpet')
    for x, z, l in ((cx - 4, cz + 2, 10), (cx - 7, cz + 3, 8), (cx - 4, cz - 1, 10), (cx - 7, cz - 2, 8)): glow(w, x, 65, z, l)
    w.mark('secret.flying_car', (cx - 4, 64, cz + 4)); w.mark('forest.car', (cx, 64, cz))
def bow(w, rng):
    """Pale and twisted; its knots look like eyes."""
    x, z = -203, -35; t = Wood(w, 'pale_oak_wood', 'azalea_leaves', 'flowering_azalea_leaves', .25, hang=S + 'lantern_moss', hangs=.05)
    for a, b, d in disc(x, z, 8): surface(w, a, b, 'moss_block') if d < 7 + w.mixes[0][a + 384, b + 208] else None
    tree(w, rng, t, x, z, 17, 2.6, 7, 3.4, 9, lean=.1, twist=1.1, L=7, depth=2, nroots=8, rl=5.5, rup=4, gnarl=.8)
    for y, k in ((67, -1), (67, 1), (71, 0), (74, 1)):
        for d in range(6, 0, -1):                           # the first bark seen from the path in the south-east
            q = (x + d + k, y, z + d - k)
            if 'wood' in w.name(*q): w.set(*q, 'stripped_dark_oak_wood', axis='y'); break
    for i in range(14):
        a = i * 6.283 / 14; q = (round(x + 6.4 * math.cos(a)), round(z + 6.4 * math.sin(a)))
        if i % 2: on(w, *q, 'moss_carpet')
        else: glow(w, q[0], w.ground(*q) + 1, q[1], 7)
    for a, b, d in disc(x, z, 8):
        if d > 3 and rng.random() < .1: on(w, a, b, rng.choice([S + 'bracken', 'azure_bluet', 'moss_carpet'])) if rng.random() < .7 else lay(w, rng, a, b, 'root_tangle')
    w.mark('secret.bowtruckle_tree', (-200, 64, -30)); w.mark('npc.bowtruckle.1', (-201, 64, -31))
def web(w, rng, p, q, sag=1.5):
    L = math.dist(p, q); n = int(L * 1.6)
    for k in range(n + 1):
        t = k / n; x, y, z = (a + (b - a) * t for a, b in zip(p, q)); w.plant(math.floor(x), math.floor(y - sag * 4 * t * (1 - t)), math.floor(z), w.idx('cobweb'))
def hollow(w, rng):
    cx, cz = -330, -60; bark = Wood(w, 'pale_oak_wood', hang='pale_hanging_moss', hangs=.2); H = 32
    for x, z, d in disc(cx, cz, 10): surface(w, x, z, w.mix(x, z, ['mud', 'rooted_dirt', 'pale_moss_block', 'pale_moss_block']))
    lim = w.limit.copy()
    for x, z, _ in disc(cx, cz, 9): w.limit[x + 384, z + 208] = 63
    roots(w, rng, bark, cx + .5, 63, cz + .5, 11, 8, 1.6, 7, avoid=lambda a: abs((a - .1 + 3.14) % 6.283 - 3.14) < .55)
    for y in range(63, 63 + H):                             # a shell you can stand in
        t = (y - 63) / H; R = 5.6 * (1 - .55 * t) + (1.2 if y < 66 else 0); ox, oz = 1.6 * math.sin(t * 5), 1.6 * (math.cos(t * 5) - 1)
        for x, z, d in disc(0, 0, R + .5):
            a = math.atan2(z, x); rim = R + .5 * math.sin(5 * a + t * 9)
            if d > rim: continue
            X, Z = round(cx + ox + x), round(cz + oz + z)
            if d < rim - 1.7 and 63 < y < 63 + H - 8: w.set(X, y, Z, 'air')
            elif y > 63: w.set(X, y, Z, 'pale_oak_wood', axis='y')
    for k in range(7):
        a = k * 2.4; branch(w, rng, bark, (cx + 1.5 * math.cos(a), 84 + k * 1.6, cz + 1.5 * math.sin(a)), a, .35, 10, 1.4, 1, 0, .7)
    for x in range(cx + 2, cx + 9):                         # the mouth, to the east, where the path comes in
        for z in range(cz - 2, cz + 3):
            for y in range(64, 69):
                if (z - cz) ** 2 / 4.5 + max(0, y - 66) ** 2 / 5 < 1.1: w.set(x, y, z, 'air')
    w.limit[:] = lim
    for k in range(9):                                      # ribs of twisted wood along the wall
        a = k * 6.283 / 9; q = None
        if abs(math.atan2(math.sin(a), math.cos(a))) < .6: continue
        for y in range(64, 86, 2):
            t = (y - 63) / H; R = 5.6 * (1 - .55 * t) - 1.5; ox, oz = 1.6 * math.sin(t * 5), 1.6 * (math.cos(t * 5) - 1); b = a + t * 1.7; p = (cx + .5 + ox + R * math.cos(b), y, cz + .5 + oz + R * math.sin(b))
            if q: stroke(w, Wood(w, 'dark_oak_wood'), q, p, .5, .5)
            q = p
    for x, z in ((cx, cz), (cx + 1, cz), (cx, cz + 1), (cx + 2, cz), (cx + 3, cz), (cx + 4, cz)):
        for y in (64, 65): w.set(x, y, z, 'air')
    for k, y in enumerate((68, 71, 74, 77, 80)):            # holes to the outside, a little light behind each
        a = 1.3 + k * 1.9; t = (y - 63) / H; R = 5.6 * (1 - .55 * t); ox, oz = 1.6 * math.sin(t * 5), 1.6 * (math.cos(t * 5) - 1)
        for r in (R + 1, R, R - 1): X, Z = round(cx + ox + r * math.cos(a)), round(cz + oz + r * math.sin(a)); [w.set(X, y + v, Z, 'air') for v in (0, 1)]
        glow(w, X, y, Z, 7)
    for x, z, d in disc(cx, cz, 3.6):
        surface(w, x, z, 'pale_moss_block' if w.mixes[1][x + 384, z + 208] > .1 else 'mud')
        if d > 2.6 and rng.random() < .4 and w.empty(x, 64, z): w.set(x, 64, z, 'cobweb')
    for x, z in ((cx - 1, cz), (cx - 1, cz - 1), (cx, cz - 1), (cx - 2, cz - 1), (cx - 1, cz + 1), (cx + 1, cz - 1), (cx + 1, cz + 1), (cx - 2, cz), (cx - 3, cz)):       # dark veins run from it
        if w.empty(x, 64, z) and w.full(x, 63, z): w.set(x, 64, z, 'sculk_vein', down='true', up='false', north='false', south='false', east='false', west='false', waterlogged='false')
    w.set(cx, 66, cz, S + 'web_lamp', hanging='true')        # the knot of web: everything leads to it
    for y in range(67, 80):
        if w.empty(cx, y, cz): w.set(cx, y, cz, 'cobweb')
    for y, r in ((67, 1), (68, 2), (70, 3), (72, 3)):
        for k in range(8 if y != 68 else 4):
            a = k * .785 + y; X, Z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            if w.empty(X, y, Z): w.set(X, y, Z, 'cobweb')
    glow(w, cx + 1, 65, cz - 1, 9)
    for f, x, z in (('east', cx - 5, cz), ('south', cx, cz - 5), ('north', cx + 1, cz + 5)):          # something wanted to get out
        dx, dz = {'east': (1, 0), 'south': (0, 1), 'north': (0, -1)}[f]
        for _ in range(6):
            if w.empty(x, 65, z) and w.full(x - dx, 65, z - dz): prop(w, x, 65, z, 'forest_trace', 1, f); break
            x += dx; z += dz
    for i in range(14):
        a = i * 2.4 + .7; r = rng.uniform(7, 17); x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
        for y in range(84, 68, -1):
            if w.full(x, y, z) or 'leaves' in w.name(x, y, z):
                n = rng.randint(2, 6)
                if all(w.empty(x, y - k, z) for k in range(1, n + 2)):
                    for k in range(1, n): w.set(x, y - k, z, 'cobweb')
                    w.set(x, y - n, z, S + 'web_lamp', hanging='true') if i % 2 else None
                break
    for a, n in ((.75, 1), (-.95, 2), (1.5, 3), (-1.6, 0), (2.6, 5), (3.7, 1)):      # eggs between the roots
        for r in (6.5, 7.5, 8.5, 9.5):
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            if not w.near_path(x, z, .5) and lay(w, rng, x, z, 'egg_sac', n): break
    for z in (-1, 1):
        for y in range(66, 72):
            if w.empty(cx + 5, y, cz + z) and w.full(cx + 5, y + 1, cz + z): w.set(cx + 5, y, cz + z, S + 'web_lamp', hanging='true'); break
    w.set(cx - 2, 64, cz + 2, 'skeleton_skull', rotation=4, powered='false'); w.set(cx + 2, 64, cz + 2, 'air'); prop(w, cx + 2, 64, cz + 2, 'old_bones', 5)
    w.mark('story.relic_locket', (cx, 64, cz)); w.mark('secret.webbed_hollow', (cx + 6, 64, cz)); w.mark('look.trail_web', (cx, 64, cz + 1))

def aragog(w, rng):
    cx, cz = -354, -66; black = Wood(w, 'dark_oak_wood', hang='pale_hanging_moss'); tips = []
    for x, z, d in disc(cx, cz, 22):
        if d < 18 or w.ground(x, z) <= 66 and w.path[x + 384, z + 208] > 0: surface(w, x, z, 'mud' if w.mixes[1][x + 384, z + 208] < .25 else 'soul_soil')
    for i in range(11):
        a = i * 6.283 / 11 + .28; x, z = round(cx + math.cos(a) * 16.5), round(cz + math.sin(a) * 16.5)
        if abs(math.atan2(math.sin(a), math.cos(a)) - .22) < .3: continue
        s = dead(w, rng, black, x, z, rng.randint(16, 24), 2.2, 5, 7); tips.append(s[len(s) * 2 // 3]); tips.append(s[-2])
    for i in range(len(tips) * 2):
        a, b = rng.sample(tips, 2); web(w, rng, a, b, rng.uniform(1, 3.5))
    for i in range(16):                                     # a hanging roof of web, thin in the middle
        a = i * 6.283 / 16
        web(w, rng, (cx + 15 * math.cos(a), 76, cz + 15 * math.sin(a)), (cx + 2 * math.cos(a), 73, cz + 2 * math.sin(a)), 1.2)
    for r in (4, 7, 10, 13):
        for k in range(int(r * 7)):
            a = k * 6.283 / (r * 7)
            if rng.random() < .86: w.plant(round(cx + r * math.cos(a)), round(73 + r * .2 - math.sin(a * 8) * .5), round(cz + r * math.sin(a)), w.idx('cobweb'))
    for i in range(15):                                     # lamps on threads, in uneven groups
        a = (i // 3) * 1.27 + rng.uniform(-.3, .3); r = rng.uniform(5, 13); x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a)); y = 63 + (i * 5) % 8
        if not w.empty(x, y, z): continue
        w.set(x, y, z, S + 'web_lamp', hanging='true')
        for yy in range(y + 1, 76):
            if not w.empty(x, yy, z): break
            w.set(x, yy, z, 'cobweb')
    fx, web_i = cx - 13, w.idx('cobweb')                    # the lair: a funnel of web in the back wall, lit from deep inside
    for k in range(9):
        x = fx - k; R = 4.6 - .42 * k; yc = 61.6 + .12 * k
        for z, y, d in disc(cz, round(yc), R + 1.2):
            if y < 58 or not w.inside(x, y, z): continue
            if d < R - .4 and y > w.ground(x, z) - 9: w.set(x, y, z, 'air')
            elif d >= R - .4 and (rng.random() < .82): w.put(x, y, z, web_i)
            if d >= R + .3 and not w.full(x - 1, y, z) and k > 3: w.set(x, y, z, 'mud')
    for k, l in ((0, 9), (3, 11), (6, 13)): w.set(fx - k, 62, cz, 'light', level=l, waterlogged='false')
    w.set(fx - 8, 61, cz, S + 'web_lamp', hanging='false'); w.set(fx - 8, 60, cz, 'mud')
    for i in range(12): a = 2.2 + i * .17; web(w, rng, (cx + 14.5 * math.cos(a), 64 + i % 4, cz + 14.5 * math.sin(a)), (fx + 1, 62 + i % 3, cz + (i - 6) * .5), .8)
    def drop(r, a, name, kind, f=None): x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a)); return lay(w, rng, x, z, name, kind, f)
    for a0, n in ((1.05, 5), (2.35, 7), (4.05, 6), (5.1, 4)):                                                  # eggs in heaps, the big ones in the middle
        for k in range(n): drop(11.6 + rng.uniform(-1.6, 1.8), a0 + (k - n / 2) * .11, 'egg_sac', (2, 1, 3, 0, 1, 5, 2)[k])
    for r, a, k in ((10.5, 1.55, 0), (11.5, 2.9, 1), (9.8, 3.5, 3), (12, 4.6, 2), (10.8, 5.6, 4), (8.6, 2.0, 5)): drop(r, a, 'cocoon', k)
    for r, a, k in ((7.6, 1.2, 5), (9.4, 4.3, 5), (6.6, 3.9, 5), (11, .9, 4)): drop(r, a, 'old_bones', k)
    for r, a in ((8.4, 5.2), (10.2, 2.6), (12.4, 3.9)): drop(r, a, 'forest_trace', 4)
    for i in range(60): a, r = rng.uniform(0, 6.283), rng.uniform(12, 16.5); x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a)); on(w, x, z, 'cobweb') if not w.near_path(x, z, 1) else None       # web lies over the slopes
    for a in (1.0, 2.2, 4.2, 5.2): x, z = round(cx + 9 * math.cos(a)), round(cz + 9 * math.sin(a)); glow(w, x, w.ground(x, z) + 2, z, 10)
    for i in (-2, 2): w.set(fx, 63, cz + i * 2, S + 'web_lamp', hanging='true'); w.set(fx, 64, cz + i * 2, 'cobweb')
    w.set(cx - 5, w.ground(cx - 5, cz + 6) + 1, cz + 6, 'skeleton_skull', rotation=10, powered='false')
    g = w.ground(cx, cz) + 1; w.mark('npc.aragog.1', (cx - 2, w.ground(cx - 2, cz) + 1, cz)); w.mark('npc.acromantula.1', *[(round(cx + 9 * math.cos(a)), w.ground(round(cx + 9 * math.cos(a)), round(cz + 9 * math.sin(a))) + 1, round(cz + 9 * math.sin(a))) for a in (1.3, 2.2, 3.4, 4.3, 5.2)])
    w.mark('forest.aragog_floor', (cx + 4, w.ground(cx + 4, cz) + 1, cz))

def nest(w, rng):
    cx, cz = -360, -140; top = {}; slip = [rng.uniform(0, 9) for _ in range(16)]
    def timber(x, y, z):                                   # trunks two thick and about eight long, laid round the ring like courses of a wall
        row = y // 2; run = int((math.atan2(z - cz, x - cx) + 3.15) * 13 / 8 + slip[row % 16]); return ('dark_oak_wood', 'spruce_wood', 'dark_oak_wood', 'mangrove_wood', 'spruce_wood', 'dark_oak_wood', 'oak_wood')[(run * 5 + row * 3) % 7]
    lay = lambda x, z: 'xz'[int(abs(math.sin(math.atan2(z - cz, x - cx))) < .7)]     # trunks lie round the ring
    for x, z, d in disc(cx, cz, 15):
        surface(w, x, z, w.mix(x, z, ['coarse_dirt', 'rooted_dirt', 'podzol']))
        a = (math.atan2(z - cz, x - cx) + 6.283 - .5) % 6.283; turn = a / 6.283
        if d > 8.6: H = round(11 * turn) if d <= 13.2 else 0                       # ramp of trunks, one turn, starting where the path arrives
        elif d > 6.2: H = max(9, round(11 * turn)) if d > 7 else 8
        else: H = 7
        top[x, z] = H
        for y in range(1, H + 1):
            if y < H - 1 and d < 12.2 and 1 < d: 
                continue
            w.set(x, 63 + y, z, timber(x, y, z), axis=lay(x, z))
    for (x, z), H in top.items():                          # close the sides so nobody falls into the pile
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(1, H):
                if top.get((x + a, z + b), 0) < y and w.empty(x, 63 + y, z): w.set(x, 63 + y, z, timber(x, y, z), axis=lay(x, z))
    for x, z, d in disc(cx, cz, 6):
        r = rng.random()
        if r < .35: w.set(x, 71, z, 'moss_carpet')
        elif r < .5: w.set(x, 70, z, 'hay_block', axis='y')
    b = Wood(w, 'dark_oak_wood'); lim = w.limit.copy(); w.limit[:] = 63
    for i in range(9):                                     # broken trunks stick out of it
        a = i * 6.283 / 9 + .9; r = 14.2; x, z = cx + r * math.cos(a), cz + r * math.sin(a)
        if abs((a - .5 + 3.14) % 6.283 - 3.14) < .55: continue
        stroke(w, b, (x, 62, z), (x + 5 * math.cos(a + .5), 62 + rng.randint(9, 15), z + 5 * math.sin(a + .5)), 1.7, .9)
    woods = [b, Wood(w, 'spruce_wood'), Wood(w, 'mangrove_wood'), Wood(w, 'dark_oak_wood')]
    for i in range(46):                                    # and more are wedged across the outside, crooked, never above the ramp
        a = .5 + rng.uniform(.75, 6.1); l = rng.uniform(5, 9); a2 = a + l / 14; h = lambda q: 11 * ((q - .5) % 6.283) / 6.283
        if a2 > 6.7: continue
        y0, y1 = rng.uniform(0, max(.3, h(a) - 1)), rng.uniform(0, max(.3, h(a2) - .6)); p, q = ((cx + r * math.cos(t), 63.4 + y, cz + r * math.sin(t)) for r, t, y in ((14.2, a, y0), (14.6, a2, y1)))
        stroke(w, rng.choice(woods), p, q, rng.uniform(.6, 1.3), .5)
    for i in range(24):                                    # torn trunks lean against it all round and break its rim
        a = 1.5 + i * 5.2 / 24 + rng.uniform(-.1, .1); H = 11 * ((a - .5) % 6.283) / 6.283; t = a + rng.uniform(-.28, .28); r0, r1 = rng.uniform(16, 18.5), rng.uniform(12.9, 13.6)
        stroke(w, rng.choice(woods), (cx + r0 * math.cos(a), 62.6, cz + r0 * math.sin(a)), (cx + r1 * math.cos(t), 63 + H + rng.uniform(.5, 4.5), cz + r1 * math.sin(t)), rng.uniform(1.1, 1.7), .6)
    for k in range(8):                                     # where the ramp ends high above its own beginning, trunks stick out of the wall, no two alike
        y = 64.5 + 1.35 * k; a = .3 + .05 * (k % 3); stroke(w, woods[k % 4], (cx + 8.4 * math.cos(a), y + rng.uniform(-.8, .8), cz + 8.4 * math.sin(a)), (cx + rng.uniform(13.5, 16.5) * math.cos(a - .05), y + rng.uniform(-1.2, 1.6), cz + 14.5 * math.sin(a - .05)), rng.uniform(.7, 1.4), .6)
    w.limit[:] = lim
    for k, mx, mz, r in ((0, -3, 2, 1.4), (3, 3, 3, 1.3), (1, -2, -3, 1.1), (2, 2, -3, .8), (4, 4, -1, .4), (5, -1, 4, 0)):      # marbles
        for x, y, z in ball(12): w.set(cx + mx + x, 72 + y, cz + mz + z, 'air') if y >= 0 and w.name(cx + mx + x, 72 + y, cz + mz + z) in ('moss_carpet', 'air') else None
        prop(w, cx + mx, 71, cz + mz, 'giant_marble', k, rng.choice(FACE)); boxed(w, cx + mx, 71 + (k in (0, 1, 3)), cz + mz, r) if r > .5 else None
    x, z = -334, -84; near = min(((a, b) for a in range(x - 5, x + 6) for b in range(z - 5, z + 6) if 2 < w.path[a + 384, b + 208] < 4 and w.empty(a, w.ground(a, b) + 1, b)), key=lambda q: abs(q[0] - x) + abs(q[1] - z), default=None)
    if near: g = w.ground(*near) + 1; prop(w, near[0], g, near[1], 'giant_marble', 2, 'west'); boxed(w, near[0], g, near[1], .8); glow(w, near[0], g + 2, near[1], 6)          # one rolled away: whoever finds it looks for the rest
    bone = Wood(w, 'bone_block'); p, q = (cx + 17, 64, cz + 12), (cx + 11.5, 64.4, cz + 17); stroke(w, bone, p, q, 1.1, .9)                                                 # gnawed
    for e in (p, q):
        for s in (-1, 1): stroke(w, bone, e, (e[0] + s * .9, e[1], e[2] + s * .9), 1.4, 1.2)
    club = Wood(w, 'stripped_oak_wood'); stroke(w, club, (cx - 16, 64, cz + 9), (cx - 12, 66, cz + 17), .6, 2.3)
    for k in range(5): a = k * 1.26; stroke(w, club, (cx - 12.4, 65.8, cz + 16), (cx - 12.4 + 3 * math.cos(a), 65.8 + 2.6 * math.sin(a), cz + 16.4), .5, .5)
    for fx, fz in ((cx + 9, cz + 20), (cx + 3, cz + 25)):   # one deep footprint after the other, full of rain
        for x in range(-2, 3):
            for z in range(-3, 4):
                heel = (x / 1.9) ** 2 + (z / 2.6) ** 2 < 1; toe = z == -3 and x in (-2, 0, 2) or z == -4
                if (heel or toe) and w.ground(fx + x, fz + z) <= 65 and w.path[fx + x + 384, fz + z + 208] > .8 and w.inside(fx + x, 60, fz + z):
                    g = w.ground(fx + x, fz + z); w.set(fx + x, g, fz + z, 'water', level=0); w.set(fx + x, g - 1, fz + z, 'mud'); w.set(fx + x, g + 1, fz + z, 'air'); w.h[fx + x + 384, fz + z + 208] = g - 1
    w.mark('secret.giant_nest', (cx, 71, cz + 1))

def hermit(w, rng, line):
    """Bent branches, bark and old sailcloth. Somebody has lived here for years, and counted the days."""
    cx, cz = -350, 120; bent = Wood(w, 'spruce_wood')
    for x, z, d in disc(cx, cz, 9): surface(w, x, z, w.mix(x, z, ['coarse_dirt', 'coarse_dirt', 'podzol']), **({'snowy': 'false'} if w.mix(x, z, [0, 0, 1]) else {}))
    for x in (-6, -3, 0, 2):                               # ribs from the ground at the back over the open front
        q = (cx + x, 63.5, cz - 7)
        for k in range(1, 7): t = k / 6; p = (cx + x + .4 * math.sin(k + x), 63.5 + 4.4 * math.sin(t * 2.0), cz - 7 + 5.4 * t); stroke(w, bent, q, p, .5, .5); q = p
    for x in range(-6, 3):
        for k in range(6):
            t = k / 5; y = round(63.9 + 4.4 * math.sin(t * 2.0)); z = cz - 7 + round(5.4 * t)
            if rng.random() < .9 and w.empty(cx + x, y, z): w.set(cx + x, y, z, rng.choice(['spruce_slab', 'spruce_slab', 'dark_oak_slab', 'mangrove_slab']), **slab('top' if k % 2 else 'bottom'))
        for y in range(64, 67):
            if w.empty(cx + x, y, cz - 6) and rng.random() < .9: w.set(cx + x, y, cz - 6, 'stripped_spruce_wood' if (x + y) % 4 else 'spruce_wood', axis='x')
    for y in range(64, 67):
        for z in range(cz - 6, cz - 3): w.set(cx - 6, y, z, 'spruce_wood', axis='z') if w.empty(cx - 6, y, z) and (y < 66 or z < cz - 4) else None
    for x in range(-5, 3):
        for y in (64, 65, 66): w.set(cx + x, y, cz - 5, 'air') if 'slab' not in w.name(cx + x, y, cz - 5) else None
    for x in (-4, 0, 1): w.set(cx + x, 64, cz - 5, 'air')
    prop(w, cx - 4, 64, cz - 5, 'hermit_scraps', 5, 'west')                                                   # bed of leaves
    w.set(cx, 64, cz - 5, 'lectern', facing='south', has_book='false', powered='false')
    w.set(cx + 2, 64, cz - 5, 'barrel', facing='up', open='false', nbt=loot('forest_hermit')); w.set(cx + 2, 65, cz - 5, 'air'); prop(w, cx + 2, 65, cz - 5, 'hermit_scraps', 3, 'south')            # candle in a jar
    for x, y, k in ((-3, 66, 1), (-1, 65, 2), (1, 66, 1), (-2, 65, 4), (0, 66, 2)):
        if w.full(cx + x, y, cz - 6): w.set(cx + x, y, cz - 5, 'air'); prop(w, cx + x, y, cz - 5, 'hermit_scraps', k, 'south')
    for x, z in ((-1, -4), (1, -3), (3, -4)): w.set(cx + x, 64, cz + z, 'air'); prop(w, cx + x, 64, cz + z, 'hermit_scraps', 0, rng.choice(FACE))
    w.set(cx + 4, 64, cz - 3, 'barrel', facing='west', open='true'); w.set(cx + 4, 65, cz - 3, 'air'); prop(w, cx + 4, 65, cz - 3, 'hermit_scraps', 0, 'east')
    w.set(cx + 1, 64, cz, 'campfire', facing='north', lit='false', signal_fire='false', waterlogged='false'); glow(w, cx + 1, 65, cz, 11); glow(w, cx - 2, 66, cz - 4, 8); glow(w, cx + 5, 65, cz + 4, 7)
    for q in ((3, 1), (0, 3)): w.set(cx + q[0], 64, cz + q[1], 'stripped_spruce_log', axis='x' if q[1] == 3 else 'z')
    for i in range(6): a = i * 1.047 + .3; on(w, round(cx + 1 + 6.4 * math.cos(a)), round(cz + 6.4 * math.sin(a)), S + 'burnt_rune', rune=i % 6, facing=toward(-math.cos(a), -math.sin(a)))
    for x, z, d in disc(cx, cz, 9):
        if d > 4.5 and rng.random() < .12: rng.choice([litter, lambda w, r, x, z: lay(w, r, x, z, 'root_tangle')])(w, rng, x, z)
    pts = []
    for k in range(20, len(line) - 6, 11):                 # each sign points along the trail
        x, z = math.floor(line[k][0]), math.floor(line[k][1]); g = w.ground(x, z) + 1; w.set(x, g, z, 'air') if not w.full(x, g, z) else None
        if on(w, x, z, S + 'burnt_rune', rune=(k // 11) % 6, facing=toward(line[k + 4][0] - line[k][0], line[k + 4][1] - line[k][1])): pts.append((x, g, z))
    w.mark('secret.hermit_camp', (cx, 64, cz - 3)); w.mark('forest.hermit_lectern', (cx, 64, cz - 5)); w.mark('forest.burnt_runes', *pts)
def oak(w, rng):
    cx, cz = -190, 130; b = Wood(w, 'oak_wood', 'oak_leaves', 'dark_oak_leaves', .2, hang=S + 'lantern_moss', hangs=.01)
    for x, z, d in disc(cx, cz, 9): surface(w, x, z, w.mix(x, z, ['podzol', 'moss_block', 'moss_block']))
    tree(w, rng, b, cx, cz, 34, 6, 17, 5, 10, lean=.03, twist=.1, L=11, depth=1, nroots=10, rl=6, rup=8)
    for x, z, d in disc(cx, cz, 2.6):
        w.set(x, 63, z, 'moss_block')
        for y in range(64, 68): w.set(x, y, z, 'air')
    for z in range(cz - 12, cz - 1):                       # one block high: for somebody very small
        for x in (cx,):
            if z > cz - 9: w.set(x, 64, z, 'air')
            if z > cz - 9 and w.empty(x, 65, z) and any(w.full(x + s, 64, z) for s in (-1, 1)): w.set(x, 65, z, 'oak_wood', axis='z')
    for x in (-1, 1):
        for z in range(cz - 8, cz - 2):
            if w.empty(cx + x, 64, z): w.set(cx + x, 64, z, 'oak_wood', axis='z')
    glow(w, cx - 1, 66, cz, 10); w.set(cx + 2, 64, cz + 1, 'barrel', facing='west', open='false', nbt=loot('forest_oak')); w.set(cx + 1, 64, cz + 2, 'potted_fern'); w.set(cx, 67, cz + 1, S + 'lantern_moss', tip='true'); w.set(cx - 1, 64, cz + 2, 'red_carpet')
    face = lambda x, y: next((z for z in range(cz - 12, cz - 1) if w.full(cx + x, y, z)), None)               # two eyes and a crooked mouth, seen from the path
    for x, y in ((-2, 69), (-2, 70), (-3, 70), (2, 69), (2, 70), (3, 70), (3, 71), (-1, 66), (0, 66), (1, 66), (1, 67), (2, 67)):
        z = face(x, y)
        if z is not None: w.set(cx + x, y, z, 'air'); w.set(cx + x, y, z + 1, 'air' if abs(x) == 2 and y == 70 else 'dark_oak_wood', **({} if abs(x) == 2 and y == 70 else {'axis': 'y'}))
    for x in (-2, 2):
        z = face(x, 70); glow(w, cx + x, 70, (z or cz - 5) + 1, 12); glow(w, cx + x, 70, (z or cz - 5), 12)
    w.set(cx, 63, cz - 9, 'stripped_oak_wood', axis='x'); w.set(cx, 63, cz - 8, 'stripped_oak_wood', axis='x')           # a worn threshold, two flat steps, and a light for very small people
    for z in (cz - 10, cz - 11): surface(w, cx, z, 'stripped_oak_wood', axis='x')
    w.set(cx + 1, 64, cz - 10, 'air'); prop(w, cx + 1, 64, cz - 10, 'hermit_scraps', 3, 'north'); on(w, cx - 1, cz - 10, 'potted_fern')
    w.mark('secret.hollow_oak', (cx, 64, cz)); w.mark('forest.oak_gap', (cx, 64, cz - 9))

def big_mushroom(w, rng, x, z, H, R, kind):
    g = w.ground(x, z); lx, lz = rng.uniform(-.15, .15), rng.uniform(-.15, .15); f = lambda **k: {**{d: 'true' for d in ('up', 'down', 'north', 'south', 'east', 'west')}, **k}
    for y in range(1, H + 1): 
        for a, b in ((0, 0),) if R < 4 else ((0, 0), (1, 0), (0, 1), (1, 1)): w.set(x + a + round(lx * y), g + y, z + b + round(lz * y), 'mushroom_stem', **f())
    cx, cz = x + round(lx * H), z + round(lz * H)
    for a, b, d in disc(0, 0, R):
        h = round((R * .55) * math.sqrt(max(0, 1 - (d / R) ** 2)))
        for y in {h, max(0, h - 1)} | ({-1} if d > R - 1.1 else set()): w.set(cx + a, g + H + y, cz + b, kind, **f())
        if d < R - 1.2 and d > 1 and rng.random() < .1: glow(w, cx + a, g + H + max(0, h - 1) - 1, cz + b, 9)
def ring(w, rng):
    cx, cz = -240, 150
    for x, z, d in disc(cx, cz, 13): surface(w, x, z, w.mix(x, z, ['mycelium', 'mycelium', 'podzol', 'moss_block']), **({'snowy': 'false'} if w.mix(x, z, [1, 1, 1, 0]) else {}))
    for i, (H, R, k) in enumerate(((9, 5, 'brown_mushroom_block'), (6, 3.4, 'red_mushroom_block'), (11, 5.5, 'red_mushroom_block'), (5, 3, 'brown_mushroom_block'), (8, 4.4, 'brown_mushroom_block'), (7, 3.6, 'red_mushroom_block'), (12, 6, 'brown_mushroom_block'))):
        a = i * 6.283 / 7 + .25; big_mushroom(w, rng, round(cx + 10.5 * math.cos(a)), round(cz + 10.5 * math.sin(a)), H, R, k)
    for i in range(16):
        a = i * 6.283 / 16; x, z = round(cx + 5 * math.cos(a)), round(cz + 5 * math.sin(a)); glow(w, x, 65, z, 8) if i % 4 == 0 else on(w, x, z, rng.choice(['brown_mushroom', 'red_mushroom']))
    for x, z, d in disc(cx, cz, 13):
        if rng.random() < .1 and d > 6: on(w, x, z, rng.choice(['brown_mushroom', S + 'bracken', 'moss_carpet']))
    w.mark('forest.mushroom_ring', (cx, 64, cz))

BRICK = ((6, 'stone_bricks', {}), (4, 'mossy_stone_bricks', {}), (2, 'cracked_stone_bricks', {}), (1, 'mossy_cobblestone', {}))
def abbey(w, rng):
    cx, cz = -300, 155; x0, x1, z0, z1 = cx - 14, cx + 13, cz - 6, cz + 6      # nave runs west, the great window at its end
    def b(x, y, z): k = pick(rng, *BRICK); w.set(x, y, z, k[1], **k[2])
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k = pick(rng, (4, 'stone_bricks', {}), (3, 'mossy_stone_bricks', {}), (3, 'moss_block', {}), (1, 'polished_andesite', {})); surface(w, x, z, k[1])
            if z0 < z < z1 and rng.random() < .1: on(w, x, z, rng.choice(['moss_carpet', S + 'bracken', 'moss_carpet']))
    top = lambda x, s: int(6 + 3.2 * math.sin(x * .9 + s) + 1.6 * math.sin(x * 2.3 + s * 2)) + (5 if x < cx - 8 else 0)
    for s, z in ((0, z0), (2.2, z1)):
        for x in range(x0, x1 + 1):
            H = max(1, min(12, top(x, s))); m = (x - x0) % 5
            if m == 0: H = max(H, 4)
            for y in range(64, 64 + H):
                if m in (2, 3) and 66 <= y <= (70 if m == 2 else 69): continue     # lancets
                b(x, y, z)
            if m == 0:
                o = -1 if z == z0 else 1
                for y in range(64, 64 + max(1, H - 3)): b(x, y, z + o)
                w.set(x, 64 + max(1, H - 3), z + o, 'stone_brick_stairs', **stair('south' if o < 0 else 'north'))
            elif w.empty(x, 64 + H, z) and rng.random() < .4: w.set(x, 64 + H, z, rng.choice(['mossy_stone_brick_slab', 'stone_brick_slab']), **slab())
    for z in range(z0, z1 + 1):                             # west gable: the landmark, broken along one side, a tall pointed window in it
        u = abs(z - cz); H = 21 - int(u * 1.7) - (int((z - cz) * 1.5) if z > cz else 0) + (z == cz - 1)
        for y in range(64, 64 + H):
            q = 3.2 if y < 73 else math.sqrt(max(0, 1 - ((y - 73) / 6) ** 2)) * 3.2
            if y > 67 and u < q and y < 79:
                if u == 0 and y < 74 or y == 73 and rng.random() < .8: w.set(x0, y, z, 'stone_brick_wall', **WALL)      # tracery
                elif z < cz and rng.random() < .45: w.set(x0, y, z, ('light_blue', 'gray', 'cyan')[(y + z) % 3] + '_stained_glass')
                continue
            b(x0, y, z)
            if u in (3, 6) and y < 64 + H - 5: b(x0 - 1, y, z)
    for z in (cz - 2, cz + 2):                              # east door arch, still standing
        for y in range(64, 70): b(x1, y, z)
    for z in range(cz - 2, cz + 3): b(x1, 70 + (z == cz), z)
    for z in list(range(z0, cz - 2)) + list(range(cz + 3, z1 + 1)):
        for y in range(64, 64 + 3 + (abs(z - cz) * 7) % 4): b(x1, y, z)
    for k, x in enumerate(range(x0 + 5, x1 - 3, 4)):        # columns of all heights; the drums of some lie in the nave
        for q, z in enumerate((cz - 3, cz + 3)):
            H = ((8, 3), (1, 6), (5, 9), (7, 2), (2, 4))[k % 5][q]
            for y in range(64, 64 + H): w.set(x, y, z, 'stone_bricks' if y == 64 else 'polished_andesite')
            if H > 6: w.set(x, 64 + H, z, 'chiseled_stone_bricks')
            if H < 4:
                for d in range(1, 6 - H):
                    if w.empty(x + d + (d > 2), 64, z + (d > 1) * (1 if q == 0 else -1)): w.set(x + d + (d > 2), 64, z + (d > 1) * (1 if q == 0 else -1), 'polished_andesite')
    white = Wood(w, 'pale_oak_wood'); q = (cx + 6, 63, z0 + 1)   # a root burst through the floor of the nave
    for px, py, pz in ((cx + 4.5, 65.6, cz - 3), (cx + 2, 66, cz - 1.5), (cx - .5, 64.4, cz - .5), (cx - 2, 62.6, cz + .5)): stroke(w, white, q, (px, py, pz), 1.2, 1); q = (px, py, pz)
    w.fill((x0 + 2, 64, cz - 1), (x0 + 2, 64, cz + 1), 'chiseled_stone_bricks')
    for z, n in ((cz - 1, 2), (cz, 4), (cz + 1, 3)): w.set(x0 + 2, 65, z, 'white_candle', candles=n, lit='true', waterlogged='false')
    # stair into the crypt, behind the altar's south side
    for k in range(6):
        x, y = x0 + 4 + k, 63 - k
        for z in (cz + 4, cz + 5):
            for yy in range(y + 1, 64): w.set(x, yy, z, 'air')
            w.set(x, y, z, 'stone_brick_stairs', **stair('west'))
        for yy in range(y - 1, 64): b(x, yy, cz + 3) if yy < 63 else None; b(x, yy, cz + 6) if yy < 63 else None
    w.fill((x0 + 9, 56, cz - 5), (x0 + 19, 62, cz + 6), 'deepslate_bricks')
    for x in range(x0 + 10, x0 + 19):
        for z in range(cz - 4, cz + 6):
            for y in range(58, 62 if abs(z - cz) < 4 else 61): w.set(x, y, z, 'air')
            w.set(x, 57, z, rng.choice(['mossy_cobblestone', 'deepslate_tiles', 'cracked_deepslate_tiles', 'deepslate_tiles']))
    for yy in range(58, 61): 
        for z in (cz + 4, cz + 5):
            if yy > 58: w.set(x0 + 9, yy, z, 'air')
    for z in (cz + 4, cz + 5):
        for x in range(x0 + 4, x0 + 10):                   # clear the stair well again after the walls
            for y in range(64 - (x - x0 - 4), 64): w.set(x, y, z, 'air')
        w.set(x0 + 9, 58, z, 'stone_brick_stairs', **stair('west'))
    for x in range(x0 + 10, x0 + 19):                       # a vault on ribs
        for z, f in ((cz - 4, 'north'), (cz + 3, 'south')): w.set(x, 61, z, 'deepslate_brick_stairs', **stair(f, 'top'))
        if (x - x0) % 4 == 2:
            for z in (cz - 4, cz + 3): w.set(x, 60, z, 'deepslate_brick_stairs', **stair('north' if z < cz else 'south', 'top'))
            for z in (cz - 3, cz + 2): w.set(x, 61, z, 'deepslate_brick_stairs', **stair('north' if z < cz else 'south', 'top'))
    for z, off in ((cz - 3, 0), (cz, 1)):                   # two coffins; the lid of one has been moved
        for x, f in ((x0 + 14, 'east'), (x0 + 15, None), (x0 + 16, 'west')): w.set(x, 58, z, 'chiseled_deepslate' if f else 'polished_deepslate')
        for x in (x0 + 14, x0 + 15, x0 + 16): w.set(x, 59, z + (off if x == x0 + 16 else 0), 'polished_deepslate_slab', **slab())
        if off: w.set(x0 + 16, 58, z, 'polished_deepslate_stairs', **stair('north')); w.set(x0 + 16, 58, z + 1, 'polished_deepslate_wall', **WALL)
        w.set(x0 + 18, 58, z, 'candle', candles=3, lit='true', waterlogged='false')
    for k, x in enumerate((x0 + 11, x0 + 13, x0 + 15, x0 + 17)):                      # niches with those who were here before
        w.set(x, 59, cz - 5, 'air'); w.set(x, 60, cz - 5, 'air'); w.set(x, 59, cz - 5, *(('candle',) if k % 2 else ('skeleton_skull',)), **(dict(candles=2, lit='true', waterlogged='false') if k % 2 else dict(rotation=8, powered='false')))
        for y in (58, 59, 60, 61): w.set(x, y, cz - 6, 'deepslate_bricks')
    w.set(x0 + 18, 60, cz - 1, 'deepslate_bricks'); w.set(x0 + 18, 59, cz + 1, 'oak_wall_sign', facing='west', waterlogged='false', nbt={'id': 'minecraft:sign', 'is_waxed': 1, 'front_text': {'messages': ['Brother Aldwin', 'and Brother Osric', 'They kept the bell', 'and each other'], 'color': 'gray', 'has_glowing_text': 0}}) if w.empty(x0 + 18, 59, cz + 1) else None
    for x, z in ((x0 + 12, cz + 1), (x0 + 16, cz + 4), (x0 + 13, cz - 2)):
        if w.empty(x, 61, z) and w.full(x, 62, z): w.set(x, 61, z, 'pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged='false')
    for x, z in ((x0 + 11, cz), (x0 + 14, cz + 2), (x0 + 17, cz + 2), (x0 + 12, cz + 4)):
        for y in (61, 60):
            if w.empty(x, y, z) and w.full(x, y + 1, z): w.set(x, y, z, 'hanging_roots', waterlogged='false'); break
    prop(w, x0 + 17, 58, cz + 3, 'old_bones', 5); w.set(x0 + 12, 61, cz - 1, 'soul_lantern', hanging='true', waterlogged='false'); glow(w, x0 + 11, 59, cz + 3, 12); glow(w, x0 + 15, 60, cz - 1, 11); w.set(x0 + 18, 58, cz + 4, 'barrel', facing='west', open='false', nbt=loot('forest_crypt'))
    t = Wood(w, 'pale_oak_wood', 'pale_oak_leaves', hang='pale_hanging_moss', hangs=.15)     # a tree broke through the north aisle
    tree(w, rng, t, cx + 7, z0 + 1, 15, 2, 8, 3.6, 6, lean=.15, twist=.8, L=6, nroots=6, rl=4, rup=3)
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            for y in range(65, 74):
                if w.full(x, y, z) and w.empty(x, y, z + (1 if z == z0 else -1)) and rng.random() < .13:
                    w.set(x, y, z + (1 if z == z0 else -1), 'vine', **{'north': str(z == z0).lower(), 'south': str(z != z0).lower(), 'east': 'false', 'west': 'false', 'up': 'false'})
    for q in ((x1 - 2, cz - 4), (x1 - 2, cz + 4), (cx - 3, cz), (x1 + 2, cz + 3)): shroom(w, *q)
    w.mark('forest.abbey', (cx, 64, cz)); w.mark('forest.abbey_crypt', (x0 + 12, 58, cz + 1))

def tower(w, rng):
    cx, cz = -200, -160; R = 5
    def b(x, y, z): k = pick(rng, (5, 'cobblestone', {}), (4, 'mossy_cobblestone', {}), (3, 'stone_bricks', {}), (2, 'cracked_stone_bricks', {})); w.set(x, y, z, k[1])
    for x, z, d in disc(cx, cz, 5.6):
        a = math.atan2(z - cz, x - cx); H = 15 + round(3 * math.sin(a * 2 + 1)) - (5 if -.3 < a < .8 else 0)
        surface(w, x, z, rng.choice(['cobblestone', 'mossy_cobblestone', 'stone_bricks']))
        if d > 4.3:
            for y in range(64, 64 + H):
                if abs(x - cx) <= 1 and z > cz and y < 67 + (x == cx): continue                 # door, south
                if (round(a * 4) % 5 == 0) and y in (69, 70, 74, 75): continue
                b(x, y, z)
        else:
            if d > 1.2:                                     # one spiral of steps along the wall
                n = int(((a + math.pi / 2 + 6.283) % 6.283) / 6.283 * 12)
                if d > 2.2: w.set(x, 64 + n - 1, z, 'spruce_planks') if n > 0 else None
            else: 
                for y in range(64, 74): b(x, y, z) if d < .8 else None
    for x, z, d in disc(cx, cz, 4.4):                      # upper floor with the hole the stair comes through
        a = (math.atan2(z - cz, x - cx) + math.pi / 2 + 6.283) % 6.283
        if a < 4.2: w.set(x, 75, z, 'spruce_planks') if not w.full(x, 75, z) else None
    w.set(cx, 76, cz, 'lantern', hanging='false', waterlogged='false'); w.set(cx, 74, cz, 'cobblestone'); w.set(cx, 75, cz, 'chiseled_stone_bricks')
    w.set(cx, 66, cz + 1, 'air'); lamp_at = (cx + 2, 64, cz + 2); w.set(*lamp_at, S + 'pale_mushroom')
    shroom(w, cx + 3, cz + 7); shroom(w, cx - 3, cz + 7)
    for x, z in ((cx - 3, cz + 1), (cx - 1, cz + 3), (cx - 2, cz + 2)):
        if w.full(x, 75, z) and w.empty(x, 76, z): w.set(x, 76, z, 'barrel', facing='up', open='false', nbt=loot('forest_watchtower')); break
    else: raise SystemExit('no floor for the barrel in the watchtower')
    w.mark('forest.watchtower', (cx + 3, 76, cz + 1)); w.mark('forest.watchtower_door', (cx, 64, cz + 7))

def gate(w, rng):
    cx, cz = -360, 20
    def b(x, y, z): k = pick(rng, (4, 'mossy_stone_bricks', {}), (3, 'stone_bricks', {}), (2, 'cracked_stone_bricks', {}), (2, 'prismarine_bricks', {})); w.set(x, y, z, k[1])
    for s in (-1, 1):                                      # an arch that leads nowhere, standing in black water
        for y in range(58, 70):
            for a in (0, 1):
                for k in (0, 1): b(cx + a, y, cz + s * (4 + k))
        w.set(cx, 70, cz + s * 4, 'stone_brick_wall', **WALL); lamp(w, cx, 67, cz + s * 3)
        b(cx, 68, cz + s * 3)
    for t in range(41):
        a = t / 40 * math.pi; z, y = cz + 4.4 * math.cos(a), 69 + 4.2 * math.sin(a)
        if 1.9 < a < 2.35: continue                         # broken crown
        for k in (0, 1): b(cx + k, round(y), round(z)); b(cx + k, round(y + .9), round(z))
    for t in range(4): b(cx + 3, 63 - (t > 1), cz - 1 - t)
    for x, z, d in disc(cx, cz, 11):
        if d > 8.5 and rng.random() < .3: on(w, x, z, rng.choice([S + 'gloom_fern', 'moss_carpet', S + 'bracken', 'firefly_bush']))
        elif d < 8 and w.name(x, 62, z) == 'water' and w.empty(x, 63, z) and rng.random() < .1: w.set(x, 63, z, 'lily_pad')
    w.set(cx, 60, cz, 'light', level=12, waterlogged='true') if w.name(cx, 60, cz) == 'water' else None; shaft(w, cx + 1, cz, 63, 88)
    w.mark('forest.drowned_gate', (-351, 64, 25))

KNOLL = 2                                                  # the willow stands this much higher than the lawn
def willow(w, rng):
    """The mound inside the entity, the soil it has beaten bare, and the passage below. The roots you see are part of the model (gen/willow.py)."""
    cx, cz, K = -150, -120, KNOLL; T = 63 + K
    lim = w.limit.copy(); w.limit[:] = 63; grass = w.idx('grass_block', snowy='false')
    for x, z, d in disc(cx, cz, 19.4):                     # a bare knoll in the lawn
        v = d + 1.5 * w.mixes[2][x + 384, z + 208]; h = T if d < 14.4 or v < 15.6 else T - 1 if v < 18.2 else 63
        if h > w.h[x + 384, z + 208] or d < 15.2:
            for y in range(63, h + 1): w.set(x, y, z, 'dirt')
            for y in range(h + 1, 72): w.set(x, y, z, 'air') if w.get(x, y, z) else None
            w.h[x + 384, z + 208] = h
        e = d + 1.8 * w.mixes[1][x + 384, z + 208]; b = 'grass_block' if e > 14.2 else 'coarse_dirt' if e > 7 or w.mixes[0][x + 384, z + 208] > .2 else 'soul_soil'; surface(w, x, z, b, **(dict(snowy='false') if b == 'grass_block' else {}))
        if 6 < d < 14 and rng.random() < .03: litter(w, rng, x, z)
    for i in range(6):                                     # furrows, one deep: low enough to let a sweep pass over a crouching pupil
        a0 = i * 6.283 / 6 + .55; r = 7.6 + (i % 3) * 1.7
        for t in range(9):
            a = a0 + (t - 4) * .11; x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            if abs(x - cx) < 3 and z > cz: continue
            w.set(x, T, z, 'air'); w.set(x, T - 1, z, 'mud' if t % 3 else 'coarse_dirt'); w.set(x, T + 1, z, 'air'); w.h[x + 384, z + 208] = T - 1
    bark = Wood(w, 'dark_oak_wood')
    for x, z, d in disc(cx, cz, 2.6):                      # solid heart of the trunk, wholly inside the model
        for y in range(T + 1, T + 4 if d < 2 else T + 3): w.set(x, y, z, 'dark_oak_wood', axis='y')
        if d < 1.7:
            for y in range(T + 4, T + 9): w.set(x, y, z, 'barrier', waterlogged='false')
    for a in (-2.6, -1.9, -1.1, -.35, .35, 2.75):          # the roots can be climbed over: unseen steps inside them
        for r, h in ((3.4, 2), (4.4, 1)):
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            for y in range(T + 1, T + 1 + h): w.set(x, y, z, 'barrier', waterlogged='false') if w.empty(x, y, z) else None
    w.set(cx + 3, T + 1, cz + 3, 'dark_oak_wood', axis='y'); w.set(cx + 3, T + 1, cz + 2, 'dark_oak_wood', axis='y')
    for y in (T + 2, T + 3, T + 4): w.set(cx + 3, y, cz + 3, 'air'); w.set(cx + 4, y, cz + 3, 'air'); w.set(cx + 3, y, cz + 4, 'air')
    w.set(cx + 4, T + 1, cz + 3, 'air'); w.set(cx + 3, T + 2, cz + 3, S + 'willow_knot', lit='false', facing='south')
    # the way down between two roots: steps north under the trunk, then a burrow to the south-west
    dirt = lambda: rng.choice(['rooted_dirt', 'packed_mud', 'packed_mud', 'packed_mud', 'packed_mud'])
    air, floor = set(), {}
    for k in range(6 + K):
        z = cz + 7 + K - k; f = T + 1 - k
        for x in (cx - 1, cx, cx + 1):
            for y in range(f, f + 3 if k > 1 + K else T + 4): air.add((x, y, z))
            floor[x, z] = f - 1
    line = [(cx + .5, cz + 1.5), (cx + .5, cz - 1), (cx - 4, cz - 2), (cx - 9, cz + 3), (cx - 12, cz + 13), (cx - 10, cz + 22), (cx - 13, cz + 30)]
    from world import spline
    pts = spline(line, .5); n = len(pts)
    for i, (px, pz) in enumerate(pts):
        f = 59 - min(2, i // 14); mid = .42 < i / n < .62; r = 1.6 + .3 * math.sin(i * .3) + (.9 if i < 10 else 0) + (.5 if mid else 0)
        for x, z, d in disc(math.floor(px), math.floor(pz), r):
            hi = (3 if d < r - .8 else 2) if not mid else (2 if d > 1.2 else 3)      # one stretch is low and round
            for y in range(f, f + hi): air.add((x, y, z))
            floor[x, z] = min(floor.get((x, z), 99), f - 1)
    for x, y, z in sorted(air):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    q = (x + a, y + b, z + c)
                    if q not in air and q[1] < 63 and w.get(*q) == 0: w.set(*q, dirt())
    for q in air: w.set(*q, 'air')
    for (x, z), y in floor.items(): w.set(x, y, z, 'packed_mud' if w.mixes[1][x + 384, z + 208] > 0 else 'rooted_dirt') if (x, y, z) not in air else None
    free = lambda q: q in air and w.empty(*q)
    for i, (px, pz) in enumerate(pts):
        x, z = math.floor(px), math.floor(pz); y = floor[x, z] + 1
        if i % 9 == 4 and i > 12:                           # roots as ribs: up one wall, over the ceiling, down the other
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    for dy in range(-1, 5):
                        q = (x + dx, y + dy, z + dz); u = pts[min(n - 1, i + 3)]; v = pts[max(0, i - 3)]; tx, tz = u[0] - v[0], u[1] - v[1]; m = math.hypot(tx, tz) or 1
                        if q not in air and abs((dx * tx + dz * tz) / m) < .5 and any((q[0] + a, q[1] + b, q[2] + c) in air for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0))) and q[1] < 63: w.set(*q, 'dark_oak_wood', axis='y' if dy < 2 else 'z' if abs(tx) > abs(tz) else 'x')
        if i % 3 == 0:
            for q in ((x, y + 2, z), (x, y + 1, z)):
                if free(q) and w.full(q[0], q[1] + 1, q[2]) and rng.random() < .5: w.set(*q, 'hanging_roots', waterlogged='false'); break
    turns = [k for k in range(14, n - 4, 11)]
    for k in turns: x, z = map(math.floor, pts[k]); y = floor[x, z] + 1; w.set(x, y + 1, z, 'light', level=11, waterlogged='false') if w.empty(x, y + 1, z) else None        # there is always a warm glimmer ahead
    def beside(k):
        x, z = map(math.floor, pts[k])
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q = (x + a, floor.get((x + a, z + b), 99) + 1, z + b)
            if free(q) and w.full(q[0], q[1] - 1, q[2]): yield q
    for k, kind in ((n // 3, 1), (n // 2 + 4, 2), (n - 12, 3)):                     # three small finds
        if kind == 1:
            done = False
            for q in [r for t in range(-3, 4) for r in beside(k + t)]:
                for f, (dx, dz) in (('north', (0, 1)), ('south', (0, -1)), ('west', (1, 0)), ('east', (-1, 0))):
                    if not done and w.full(q[0] + dx, q[1] + 1, q[2] + dz) and w.empty(q[0], q[1] + 1, q[2]): prop(w, q[0], q[1] + 1, q[2], 'forest_trace', 1, f); done = True
        else:
            q = next(beside(k), None)
            if q: prop(w, *q, 'forest_trace', kind, 'east')
    q = next(beside(turns[1]), None); prop(w, *q, 'hermit_scraps', 3) if q else None
    q = next(beside(turns[-1]), None); prop(w, *q, 'hermit_scraps', 3) if q else None
    gate_cells = [(x, y, cz + 4) for x in (cx - 1, cx, cx + 1) for y in range(61, 64)]
    for q in gate_cells: w.set(*q, 'mangrove_roots', waterlogged='false')
    for x in (cx - 1, cx, cx + 1):                         # crumbling earth and root ends round the hole
        if w.empty(x, 64, cz + 4) and w.full(x, 65, cz + 4): w.set(x, 64, cz + 4, 'hanging_roots', waterlogged='false')
    for x in (cx - 2, cx + 2):
        for z in range(cz + 4, cz + 9):
            if rng.random() < .6: surface(w, x, z, 'rooted_dirt'); on(w, x, z, 'coarse_dirt') if z < cz + 6 else None
    ex, ez = math.floor(pts[-1][0]), math.floor(pts[-1][1]); fy = floor[ex, ez] + 1
    for q in ((ex, ez + 2), (ex - 1, ez + 2), (ex + 1, ez + 2)):
        for y in range(fy, fy + 3): w.set(q[0], y, q[1], 'mangrove_roots', waterlogged='false')
    w.limit[:] = lim
    w.mark('story.willow_trunk', (cx, T + 1, cz)); w.mark('story.willow_knot', (cx + 3, T + 2, cz + 3)); w.mark('forest.willow_gate', *gate_cells)
    w.mark('story.tunnel_a', (ex, fy, ez)); w.mark('forest.tunnel_mouth', (cx, T + 1, cz + 7 + K)); w.mark('forest.tunnel_room', (cx, 59, cz))
    # what is left of a few brooms; one stands in the soil
    for x, z, k, f in ((cx + 11, cz + 5, 0, 'east'), (cx + 6, cz + 12, 1, 'south'), (cx - 9, cz + 9, 2, 'west'), (cx + 13, cz - 5, 3, 'north')): lay(w, rng, x, z, 'broken_broom', k, f)
    for x, z in ((-135, -96), (-139, -99), (-131, -92), (-166, -98), (-150, -94)): shroom(w, x, z)
    glow(w, -135, 66, -100, 9)

def gateway(w, rng, line):
    """Where the lawn ends: two old trees lean together over the path."""
    k = min(range(len(line)), key=lambda i: abs(line[i][0] + 175)); px, pz = line[k]; x1, z1 = line[k + 4]; n = math.hypot(x1 - px, z1 - pz); tx, tz = (x1 - px) / n, (z1 - pz) / n; nx, nz = -tz, tx
    oak = Wood(w, 'dark_oak_wood', 'dark_oak_leaves', 'oak_leaves', .2); lim = w.limit.copy(); w.limit[:] = np_max(w)
    for s in (-1, 1):
        q = (px + nx * s * 5, 62, pz + nz * s * 5); g = w.ground(q[0], q[2]); roots(w, rng, oak, q[0], g, q[2], 7, 4.5, 1.5, 4)
        for t in range(1, 9):
            t /= 8; p = (px + nx * s * (5 - 6.4 * t ** 2.2) + tx * s * 1.5 * t, g + 13 * t ** .8, pz + nz * s * (5 - 6.4 * t ** 2.2) + tz * s * 1.5 * t); stroke(w, oak, q, p, 2.6 - 1.5 * t, 2.5 - 1.5 * t); q = p
        for a in range(4): branch(w, rng, oak, q, a * 1.57 + rng.uniform(-.3, .3), .5, 6, 1, 1, 3.6)
        branch(w, rng, oak, (px + nx * s * 4.4, g + 6, pz + nz * s * 4.4), math.atan2(-tz, -tx) + s * .5, .2, 5, .8, 0, 0)
    w.limit[:] = lim; cell = lambda a, b: (math.floor(px - tx * a + nx * b), math.floor(pz - tz * a + nz * b)); fence = dict(north='false', south='false', east='false', west='false', waterlogged='false')
    x, z = cell(4, 3.2); g = w.ground(x, z)
    if w.path[x + 384, z + 208] > .3:                       # the board
        w.set(x, g + 1, z, 'dark_oak_fence', **fence); w.set(x, g + 2, z, 'dark_oak_sign', rotation=5, waterlogged='false', nbt={'id': 'minecraft:sign', 'is_waxed': 1, 'front_text': {'messages': ['TURN BACK', 'This forest is', 'forbidden to', 'every pupil'], 'color': 'black', 'has_glowing_text': 0}})
    x, z = cell(4, -3.4); g = w.ground(x, z)
    if w.path[x + 384, z + 208] > .3:                       # a lantern on a hook
        for y in (1, 2, 3): w.set(x, g + y, z, 'dark_oak_fence', **fence)
        dx, dz = (1, 0) if nx > .5 else (-1, 0) if nx < -.5 else (0, 1) if nz > 0 else (0, -1); f = {(1, 0): ('east', 'west'), (-1, 0): ('west', 'east'), (0, 1): ('south', 'north'), (0, -1): ('north', 'south')}[dx, dz]
        w.set(x, g + 3, z, 'dark_oak_fence', **{**fence, f[0]: 'true'}); w.set(x + dx, g + 3, z + dz, 'dark_oak_fence', **{**fence, f[1]: 'true'}); lamp(w, x + dx, g + 2, z + dz, False)
    for b in (-6, -7, -9, -10, 6, 7, 8, 10):                # what is left of a fence
        x, z = cell(3 + (b % 3) * .4, b)
        if w.inside(x, 64, z) and w.path[x + 384, z + 208] > .5 and abs(b) != 8: on(w, x, z, 'dark_oak_fence', **fence)
    for a, b, k in ((2, -8, 'pumpkin'), (1, -9.4, 'carved_pumpkin'), (5, -8.6, 'pumpkin'), (3, 9, 'hay_block')): x, z = cell(a, b); on(w, x, z, k, **({'facing': 'east'} if k[0] == 'c' else {'axis': 'y'} if k[0] == 'h' else {}))
def np_max(w):
    import numpy as np
    return np.where(w.path <= .8, 68, w.h)
