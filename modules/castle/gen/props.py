"""The furniture and small things of the castle as real 3D block models. Everything is drawn here. Run: python props.py

Writes textures p_*.png, models, block states, items, the table java/dev/saga/castle/PropTable.java and props.json (heights and light for check.py and light.py).
"""
import random
from modelkit import *
import modelkit
VAN.update(oak='oak_planks', dark='dark_oak_planks', spruce='spruce_planks', birch='birch_planks', darklog='stripped_dark_oak_log', sprucelog='stripped_spruce_log', stone='stone_bricks', smooth='smooth_stone', andesite='polished_andesite', tuff='polished_tuff', deep='polished_deepslate', dirt='dirt', moss='moss_block',
           mangrove='mangrove_planks', copper='copper_block', oxid='oxidized_copper', black='black_concrete', hay='hay_block_side', bark='dark_oak_log', calcite='calcite', quartz='quartz_block_side', crimson='stripped_mangrove_log', leaf='flowering_azalea_leaves')
# ---------- textures: small, calm, lighter at the upper left
def tone(name, h, n=6, seed=1, fn=None, edge=0, a=255):
    t = flat(h, n=n, seed=seed + len(name)); y, x = np.mgrid[0:16, 0:16]; t[..., :3] *= (1.05 - .006 * (x + y))[..., None]
    if edge: t[0, :, :3] *= 1 + edge; t[:, 0, :3] *= 1 + edge; t[15, :, :3] *= 1 - edge; t[:, 15, :3] *= 1 - edge
    if fn: fn(t, x, y)
    if a < 255: lead = (np.abs(t[..., :3].astype(int) - np.array(C('3a3d42')[:3], int)).sum(-1) < 6); t[..., 3] = a; t[lead, 3] = 255; SEE.add(name)      # the lead between the panes stays solid
    f = AS / f'textures/block/p_{name}.png'; f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(np.clip(t, 0, 255).astype(np.uint8), 'RGBA').save(f, optimize=True)
def metal(t, x, y): t[..., :3] *= (1 + .16 * np.sin((x - y) * .8))[..., None]
def weave(t, x, y): t[(x + y) % 2 == 0, :3] *= .93
def leather(t, x, y): r = np.random.default_rng(4); [t.__setitem__((int(q[0]), int(q[1]), slice(0, 3)), t[int(q[0]), int(q[1]), :3] * .82) for q in r.integers(0, 16, (26, 2))]
def folds(t, x, y): t[..., :3] *= (1 + .13 * np.sin(x * 1.57))[..., None]
for n_, h_ in dict(brass='b98c3e', gold='e2b13c', silver='c3cad2', iron='4c5058', bronze='96683a', steel='8b939c').items(): tone(n_, h_, 5, 2, metal)
HUE = dict(r='8f1f26', y='d9a32a', b='264a8e', g='1d5b3d')
for k, h_ in HUE.items(): tone('cloth_' + k, h_, 5, 3, weave); tone('drape_' + k, h_, 5, 3, folds)
for k, h_ in dict(r='7c2320', y='b7842a', b='2b4168', g='1f3a30').items(): tone('hide_' + k, h_, 4, 5, leather, .16)
for n_, h_ in dict(white='e9e4d6', pink='e39ab4', saffron='e0982c', violet='5a3a78', grey='77767c', night='1d2340').items(): tone('cloth_' + n_, h_, 5, 4, weave); tone('drape_' + n_, h_, 5, 4, folds)
def page(t, x, y): t[(y % 2 == 1) & (x > 1) & (x < 14) & ((x * 7 + y * 5) % 11 > 1), :3] *= .72
tone('paper', 'e6d9b4', 6, 6); tone('page', 'efe6c8', 4, 6, page); tone('wax', 'efe6cf', 4, 7); tone('bone', 'd9cfb2', 7, 8, leather); tone('china', 'f1f0ea', 2, 9, None, .05); tone('marble', 'd8d5cc', 5, 9, lambda t, x, y: t.__setitem__(((x + 2 * y + (y // 5)) % 13 == 0, slice(0, 3)), t[(x + 2 * y + (y // 5)) % 13 == 0, :3] * .86))
tone('ink', '16161c', 3, 9); tone('stonecut', '7f8180', 9, 11, leather); tone('stonedark', '55585a', 8, 12, leather); tone('rope', '9a7c4c', 8, 12, lambda t, x, y: t.__setitem__(((x + y) % 3 == 0, slice(0, 3)), t[(x + y) % 3 == 0, :3] * .7))
def staves(t, x, y): t[x % 4 == 3, :3] *= .6; t[x % 4 == 0, :3] *= 1.1
tone('staves', '8a5c32', 8, 13, staves); tone('walnut', '4e3220', 6, 14, lambda t, x, y: t.__setitem__((y % 5 == 4, slice(0, 3)), t[y % 5 == 4, :3] * .8)); tone('mahogany', '6b3420', 5, 14, lambda t, x, y: t.__setitem__(((y + x // 6) % 6 == 5, slice(0, 3)), t[(y + x // 6) % 6 == 5, :3] * .82))
for n_, h_, s_ in (('crust', 'c98a3e', 12), ('meat', '8c4a24', 12), ('skin', 'b8672c', 8), ('greens', '4f8a35', 14), ('apple', 'b3262a', 6), ('lime', '7fae3a', 6), ('orange', 'd9822b', 8), ('grape', '5b2f6a', 8), ('cream', 'f3e8d0', 4), ('custard', 'e9c65a', 4), ('jam', '8e1f33', 6), ('choc', '4a2a1a', 5), ('potato', 'cfae62', 9), ('fire', 'ff9a2e', 12), ('ember', 'ffd873', 8), ('feather', 'ece8de', 6), ('fleece', '3a2a20', 10), ('shell', 'a8b05a', 8), ('eye', 'ded8c4', 5)): tone(n_, h_, s_, 15)
def books(seed):
    def f(t, x, y):
        r = random.Random(seed); X = 0; t[..., :3] = C('2a1a10')[:3]
        for row in (0, 8):
            X = 0
            while X < 16:
                w_, hh = r.choice((1, 2, 2, 3)), r.choice((5, 6, 6, 7)); c = C(r.choice(('6e2222', '274a35', '2b3d63', '7a5a26', '4a2f45', '8a6a4a', '3a3a3e', '95742e', '5c2a18')))[:3]
                for q in range(X, min(16, X + w_)): t[row + 8 - hh:row + 8, q, :3] = c * (1.12 if q == X else .86 if q == X + w_ - 1 else 1); 
                if w_ > 1: t[row + 8 - hh + 1, X:X + w_, :3] = C('c9a04a')[:3]; t[row + 6, X:X + w_, :3] = c * 1.3
                X += w_
    return f
for i in range(3): tone(f'books{i}', '6e4a2a', 0, 1, books(40 + i))
def board(t, x, y): t[..., :3] += (np.random.default_rng(3).integers(0, 14, (16, 16, 1)))
tone('slateboard', '23302c', 3, 1, board)
for n_, h_, a_ in (('glass', 'cfe0e2', 90), ('gl_green', '3fae55', 165), ('gl_violet', '8a4ac0', 165), ('gl_blue', '3a7ad8', 165), ('gl_amber', 'e8942c', 175), ('gl_red', 'c9303a', 165), ('gl_teal', '39b3a8', 165)): tone(n_, h_, 6, 5, None, .2, a_)
def globe(t, x, y): m = (np.sin(x * .9 + 1) + np.sin(y * 1.1) + np.sin((x + y) * .6)) > .5; t[m, :3] = C('b39a55')[:3]
tone('globe', '5a8296', 5, 3, globe); tone('sky', '17204a', 4, 3, lambda t, x, y: [t.__setitem__((b, a, slice(0, 3)), C('fff2c0')[:3]) for a, b in ((2, 3), (6, 1), (9, 6), (13, 4), (4, 9), (11, 11), (7, 13), (14, 14), (1, 14))])
GEMS = dict(ruby='d02236', topaz='f0b81e', sapphire='2f63d8', emerald='1faa55')
def gem(t, x, y): c = ((x // 2 * 3 + y // 2 * 5) % 4); t[..., :3] *= np.array([.7, .95, 1.2, 1.45])[c][..., None]; t[(x % 2 == 1) & (y % 2 == 1), :3] *= .75
for k, h_ in GEMS.items(): tone(k, h_, 4, 3, gem)
# ---------- registry
P = {}                                                              # id -> dict(name, variants, shape, light, high, flags)
BOX = dict(full=(0, 0, 0, 16, 16, 16))
def prop(id_, name, models, shape=(0, 0, 0, 16, 16, 16), light=0, high=2, solid=True, sound='wood', turn=True, info=None):
    """models: one M or a list (variants). shape for facing north. high: solid height in half blocks for the walk test."""
    ms = models if isinstance(models, list) else [models]; P[id_] = dict(name=name, n=len(ms), shape=list(shape), light=light, high=high if solid else 0, solid=solid, sound=sound)
    for i, m in enumerate(ms): m.n = id_ + (f'_{i}' if len(ms) > 1 else ''); m.save()
    js(f'blockstates/{id_}.json', {'variants': {f'facing={f}' + (f',variant={i}' if len(ms) > 1 else ''): {'model': T(m.n), **({'y': r} if r else {})} for f, r in ROT.items() for i, m in enumerate(ms)}}); item(id_, T(ms[0].n))
HN = dict(r='Gryffindor', y='Hufflepuff', b='Ravenclaw', g='Slytherin'); HOUSE_OF = dict(r='gryffindor', y='hufflepuff', b='ravenclaw', g='slytherin'); TRIM_OF = dict(r='gold', y='ink', b='bronze', g='silver'); WOOD_OF = dict(r='mahogany', y='spruce', b='walnut', g='ink')
from kit import HERE
for part in ('props_a.py', 'props_b.py', 'props_c.py', 'props_d.py', 'props_e.py', 'props_f.py'):
    if (HERE / part).exists(): exec(open(HERE / part, encoding='utf-8').read())
(HERE / 'props.json').write_text(json.dumps(P, indent=0) + '\n', 'utf-8')
# the game's table of all of them
rows = [f'        new Row("{k}", {v["n"]}, {str(v["solid"]).lower()}, {v["light"]}, "{v["sound"]}", {", ".join(str(q) for q in v["shape"])})' for k, v in P.items()]
(MODULE / 'java/dev/saga/castle/PropTable.java').write_text('package dev.saga.castle;\n\nimport java.util.List;\n\n/** Written by gen/props.py; do not edit. One row per furniture block: name, number of looks, whether it stops people, light, sound, shape when it faces north. */\nfinal class PropTable {\n    private PropTable() {}\n    record Row(String id, int looks, boolean solid, int light, String sound, double... shape) {}\n    static final List<Row> ROWS = List.of(\n' + ',\n'.join(rows) + ');\n}\n', 'utf-8')
