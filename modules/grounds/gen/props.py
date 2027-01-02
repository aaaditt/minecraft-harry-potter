"""Every three-dimensional prop of the grounds: shop goods, signs, station and train, pitch, graves, Hagrid's things, lake and road furniture. Run: python props.py

Writes textures g_*.png, models, block states, items, loot tables, the table java/dev/saga/grounds/PropTable.java and props.json (shapes, light and the parts of large models for kit.py, check.py and render.py).
"""
import random, shutil
from modelkit import *
from PIL import ImageFont
HERE = Path(__file__).resolve().parent
ROOT_ = HERE.parent.parent.parent
DATA = MODULE / 'data/hogwarts_saga'
for d, pat in ((AS / 'textures/block', 'g_*.png'), (AS / 'models/block/g', '*.json')):
    if d.exists():
        for f in d.glob(pat): f.unlink()
# ---------- textures: small, calm, lighter at the upper left
def tone(name, h, n=6, seed=1, fn=None, edge=0, a=255):
    t = flat(h, n=n, seed=seed + len(name)); y, x = np.mgrid[0:16, 0:16]; t[..., :3] *= (1.05 - .006 * (x + y))[..., None]
    if edge: t[0, :, :3] *= 1 + edge; t[:, 0, :3] *= 1 + edge; t[15, :, :3] *= 1 - edge; t[:, 15, :3] *= 1 - edge
    if fn: fn(t, x, y)
    if a < 255: t[..., 3] = a; SEE.add(name)
    f = AS / f'textures/block/g_{name}.png'; f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(np.clip(t, 0, 255).astype(np.uint8), 'RGBA').save(f, optimize=True)
def metal(t, x, y): t[..., :3] *= (1 + .14 * np.sin((x - y) * .8))[..., None]
def weave(t, x, y): t[(x + y) % 2 == 0, :3] *= .93
def folds(t, x, y): t[..., :3] *= (1 + .13 * np.sin(x * 1.57))[..., None]
def dim(t, m, k): t[m, :3] *= k
def specks(k, n, seed=4):
    def f(t, x, y): r = np.random.default_rng(seed); q = r.integers(0, 16, (n, 2)); t[q[:, 0], q[:, 1], :3] *= k
    return f
def grain(t, x, y): dim(t, (y + (x // 5) * 3) % 5 == 4, .82); dim(t, (y * 3 + x) % 17 == 2, .88)
def boards(t, x, y): dim(t, y % 5 == 4, .62); dim(t, y % 5 == 0, 1.08); dim(t, (x * 3 + (y // 5) * 7) % 16 == 0, .8)
def upright(t, x, y): dim(t, x % 5 == 4, .62); dim(t, x % 5 == 0, 1.08); dim(t, (y * 3 + (x // 5) * 7) % 16 == 0, .84)
def rusty(t, x, y): r = np.random.default_rng(8).random((16, 16)); r = (r + np.roll(r, 1, 0) + np.roll(r, 1, 1)) / 3; t[r > .56, :3] = C('8a4b25')[:3] * (.8 + .4 * r[r > .56])[:, None]
def mossy(t, x, y): r = np.random.default_rng(12).random((16, 16)); r = (r + np.roll(r, 1, 0) + np.roll(r, 1, 1) + np.roll(r, 2, 0)) / 4; m = r > .54; t[m, :3] = C('5b6b3a')[:3] * (.75 + .5 * r[m])[:, None]
def cracked(t, x, y):
    X = 4
    for q in range(16): t[q, X % 16, :3] *= .55; X += (1, 0, 1, -1, 0, 1, 1, 0)[q % 8]
def straw(t, x, y): dim(t, (x * 5 + y // 3) % 4 == 0, .78); dim(t, (x * 3 + y // 4) % 7 == 1, 1.12)
for n_, h_ in dict(brass='b98c3e', gold='e2b13c', silver='c3cad2', iron='3c4047', blackiron='26282d', bronze='9a6230', steel='8b939c', copper='b5673f', verdigris='5f9482').items(): tone(n_, h_, 5, 2, metal)
tone('rust', '4a4447', 6, 2, rusty); tone('spokeiron', '5a3434', 4, 3, metal)
for n_, h_ in dict(oak='9a7748', dark='4a3220', walnut='5d3f27', spruce='74532f', pale='c2a878', ebony='231c1a', cherry='b5796a', wine='5b2a26', drift='8f897c', mauve='5a3d66').items(): tone(n_, h_, 6, 5, grain); tone(n_ + '_b', h_, 6, 5, boards); tone(n_ + '_u', h_, 6, 5, upright)
tone('weather', '776c5f', 9, 6, boards); tone('weather_u', '776c5f', 9, 6, upright); tone('bark', '5a4636', 10, 7, lambda t, x, y: dim(t, (x + (y // 4)) % 4 == 0, .7)); tone('deadwood', '857a6b', 8, 7, lambda t, x, y: dim(t, (x + (y // 6)) % 5 == 0, .74)); tone('log_end', 'a8865a', 5, 7, lambda t, x, y: dim(t, (np.hypot(x - 7.5, y - 7.5).astype(int)) % 3 == 0, .82))
for n_, h_, f_ in (('stone', '85878a', specks(.86, 40)), ('stonedark', '55585c', specks(.85, 40)), ('wetstone', '3c4246', specks(.8, 40)), ('granite', '6d6a6c', specks(1.15, 50)), ('marble', 'cfcdc6', specks(.92, 26))): tone(n_, h_, 7, 11, f_)
tone('stone_moss', '7e8180', 7, 11, mossy); tone('stone_crack', '8b8c8e', 7, 11, cracked); tone('dark_moss', '55585c', 7, 11, mossy); tone('mosspad', '566b35', 12, 11, specks(.8, 60))
HUE = dict(r='8f1f26', y='d9a32a', b='264a8e', g='1d5b3d')
for k, h_ in HUE.items(): tone('cloth_' + k, h_, 5, 3, weave); tone('drape_' + k, h_, 5, 3, folds)
for n_, h_ in dict(white='e9e4d6', cream='e6d9b0', black='22202a', pink='d993ab', saffron='d98e2c', violet='5a3a78', grey='77767c', silver='aeb4bd', night='1d2340', teal='2f6d70', olive='6b6a35', brown='6a4a30', ochre='c98d2b', bronze='96683a', plum='6e2c4e', forest='2b4a32').items(): tone('cloth_' + n_, h_, 5, 4, weave); tone('drape_' + n_, h_, 5, 4, folds)
tone('crimson', '8c1a1e', 3, 3, None, .05); tone('crimson_dark', '6d1317', 3, 3); tone('enamel', '17171b', 3, 3); tone('coal', '1b1b1f', 10, 3, specks(1.7, 24)); tone('roofgrey', '4b4e53', 4, 3, lambda t, x, y: dim(t, x % 8 == 0, .8)); tone('creampaint', 'd9c9a0', 3, 3)
tone('paper', 'e6d9b4', 6, 6); tone('page', 'efe6c8', 4, 6, lambda t, x, y: dim(t, (y % 2 == 1) & (x > 1) & (x < 14) & ((x * 7 + y * 5) % 11 > 1), .72)); tone('wax', 'efe6cf', 4, 7); tone('bone', 'cfc5a8', 7, 8, specks(.85, 26)); tone('china', 'f1f0ea', 2, 9, None, .05)
tone('ink', '16161c', 3, 9); tone('rope', '9a7c4c', 8, 12, lambda t, x, y: dim(t, (x + y) % 3 == 0, .7)); tone('leather', '5b3620', 5, 12, specks(.8, 26), .1); tone('leather_d', '2c2622', 4, 12, specks(.8, 26), .1); tone('sack', 'a58e62', 8, 12, weave); tone('straw', 'c0a052', 9, 12, straw); tone('thatch', '7d6a44', 10, 12, straw)
for n_, h_, s_ in (('crust', 'c98a3e', 12), ('choc', '4a2a1a', 5), ('fudge', 'b98a56', 6), ('toffee', '9a5a22', 6), ('mint', 'a9dcc0', 5), ('candy_r', 'cf3040', 6), ('candy_g', '86b843', 6), ('candy_y', 'efcf4e', 6), ('candy_p', 'e68ab0', 6), ('candy_v', '8d5aa8', 6), ('candy_b', '6fb0d8', 6), ('candy_o', 'e88b35', 6), ('fire', 'ff9a2e', 12), ('ember', 'ffd873', 8), ('flamecore', 'fff0b8', 5), ('feather', 'ece8de', 6), ('fur', '5d4430', 12), ('furdark', '33281f', 10), ('bristle', 'b08a46', 14), ('amber', 'ffc46a', 5), ('foam', 'f4ecd6', 4), ('snow', 'f0f5fa', 3), ('leaf', '4f7a35', 14), ('leafdark', '38542b', 12), ('dryleaf', '8a6a3a', 14), ('reed', '6f7440', 10), ('reeddark', '565c34', 10), ('cattail', '5a3a22', 6), ('heather', '8c6590', 12), ('thistle', '8a4fa0', 10), ('weed', '33493a', 10), ('skin', 'c89a78', 5), ('soot', '211e1d', 6), ('ash', '6b6764', 8), ('ham', '9c4a38', 8), ('eyeo', 'f0a020', 3)): tone(n_, h_, s_, 15)
for k, h_ in dict(owl_brown='7b5b3c', owl_tawny='a87c4c', owl_grey='8b8a88', owl_snow='efece4', owl_barn='d2a866').items(): tone(k, h_, 8, 15, lambda t, x, y: dim(t, (x % 4 == 1) & (y % 3 == 1), .7))
tone('pumpkin', 'cf7420', 8, 15, lambda t, x, y: dim(t, x % 5 == 0, .74)); tone('pumpstem', '6d7a3a', 8, 15, folds); tone('patch', 'a8433a', 4, 3, lambda t, x, y: [t.__setitem__(((x // 4 == a) & (y // 4 == b), slice(0, 3)), C(('a8433a', 'd9b35a', '4a6a8c', '6d8a4a', '8a5a86', 'd8cdb0')[(a * 2 + b * 3) % 6])[:3]) for a in range(4) for b in range(4)])
for n_, h_, a_ in (('glass', 'cfe0e2', 80), ('gl_green', '3fae55', 165), ('gl_violet', '8a4ac0', 165), ('gl_blue', '3a7ad8', 165), ('gl_amber', 'e8942c', 175), ('gl_red', 'c9303a', 165), ('ice', 'd5ecf7', 190)): tone(n_, h_, 5, 5, None, .18, a_)
def candies(*cs):
    def f(t, x, y):
        r = random.Random(len(cs[0]) + ord(cs[0][1]))
        for a in range(0, 16, 2):
            for b in range(0, 16, 2): c = C(r.choice(cs))[:3]; t[b:b + 2, a:a + 2, :3] = c; t[b, a, :3] = c * 1.25; t[b + 1, a + 1, :3] = c * .7
    return f
for n_, cs in dict(mix_r=('cf3040', 'e6637a', 'f4b0c0', '9c1c30'), mix_g=('86b843', '4f9a4a', 'c5dc7a', '2f7a45'), mix_y=('efcf4e', 'e89a2c', 'f6e9a0', 'c86e1e'), mix_v=('8d5aa8', 'c79ad8', '5a3a8c', '6fb0d8'), beans=('cf3040', '86b843', 'efcf4e', '8d5aa8', '6fb0d8', '6a4a30', 'f1f0ea', 'e88b35')).items(): tone(n_, 'ffffff', 0, 1, candies(*cs))
def books(seed):
    def f(t, x, y):
        r = random.Random(seed); t[..., :3] = C('2a1a10')[:3]
        for row in (0, 8):
            X = 0
            while X < 16:
                w_, hh = r.choice((1, 2, 2, 3)), r.choice((5, 6, 6, 7)); c = C(r.choice(('6e2222', '274a35', '2b3d63', '7a5a26', '4a2f45', '8a6a4a', '3a3a3e', '95742e')))[:3]
                for q in range(X, min(16, X + w_)): t[row + 8 - hh:row + 8, q, :3] = c * (1.12 if q == X else .86 if q == X + w_ - 1 else 1)
                X += w_
    return f
tone('books', '6e4a2a', 0, 1, books(41)); tone('wallpaper', '7c8a6a', 5, 3, lambda t, x, y: (dim(t, (x % 8 == 0), .82), dim(t, ((x % 8 == 4) & (y % 8 == 4)) | ((x % 8 == 3) & (y % 8 == 3)) | ((x % 8 == 5) & (y % 8 == 3)), 1.25))); tone('slate', '43474f', 6, 3, lambda t, x, y: (dim(t, y % 4 == 3, .68), dim(t, (x + (y // 4) * 4) % 8 == 0, .76)))
# ---------- lettering: drawn with Pillow's own font (Aileron, CC0)
def lettered(name, W, H, lines, bg, fg, frame=None, fn=None):
    """A picture W x H (powers of two) with centred lines of text [(text, height share)]."""
    im = Image.new('RGBA', (W * 4, H * 4), '#' + bg); d = ImageDraw.Draw(im); tot = sum(k for _, k in lines); y = H * 4 * (1 - tot) / 2
    for t, k in lines:
        sz = H * 4 * k * .86; f = ImageFont.load_default(sz)
        while d.textlength(t, font=f) > W * 4 * .9: sz *= .96; f = ImageFont.load_default(sz)
        d.text((W * 2, y + H * 4 * k / 2), t, fill='#' + fg, font=f, anchor='mm', stroke_width=max(1, int(sz * .03)), stroke_fill='#' + fg); y += H * 4 * k
    if frame: d.rectangle([3, 3, W * 4 - 4, H * 4 - 4], outline='#' + frame, width=5)
    a = np.array(im.resize((W, H), Image.LANCZOS)).astype(float); a[..., :3] += np.random.default_rng(3).integers(-4, 5, (H, W, 1)); a[..., 3] = 255
    if fn: fn(a)
    png('g_' + name, a)
# ---------- registry
P, BIG = {}, {}
SHOW = [('facing=' + f, r) for f, r in ROT.items()]
def states(id_, ms, lit):
    v = {}
    for i, m in enumerate(ms):
        for f, r in ROT.items():
            for l in (('true', 'false') if lit else (None,)): v[f'facing={f}' + (f',lit={l}' if l else '') + (f',variant={i}' if len(ms) > 1 else '')] = {'model': T('g/' + m.n), **({'y': r} if r else {})}
    js(f'blockstates/{id_}.json', {'variants': v}); item(id_, T('g/' + ms[0].n)); return v
NO_ITEM = ('clock_hand', 'house_flag_cloth', 'shop_sign_body')          # the moving parts, see Props.java: a loot table that names an unknown item stops every world from loading
def row(id_, name, n, **k): P[id_] = dict(name=name, n=n, **k); drop = {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'hogwarts_saga:' + id_}], 'condition': {'type': 'minecraft:survives_explosion'}}]}; f = DATA / f'loot_table/blocks/{id_}.json'; f.parent.mkdir(parents=True, exist_ok=True); id_ not in NO_ITEM and f.write_text(json.dumps(drop) + '\n', 'utf-8')
def write(m, n): m.n = 'g/' + n; m.save(); m.n = n
def prop(id_, name, models, shape=(0, 0, 0, 16, 16, 16), light=0, high=2, solid=True, sound='wood', lit=False, kind=''):
    """One block. shape: box for facing north, or 'auto' for eighths taken from the model. high: solid height in half blocks for the walking test."""
    ms = models if isinstance(models, list) else [models]
    for i, m in enumerate(ms): write(m, id_ + (f'_{i}' if len(ms) > 1 else ''))
    row(id_, name, len(ms), shape=list(shape) if shape != 'auto' else None, mask=[octants(m) for m in ms] if shape == 'auto' else None, light=light, high=high if solid else 0, solid=solid, sound=sound, lit=lit, kind=kind); states(id_, ms, lit)
def big(id_, name, models, grid=1, light=0, solid=True, sound='wood', lit=False, kind='', lamps=None, need=.16):
    """A model of any size, cut into single blocks (grid 1) or as few pieces as possible (grid 3; people are stopped by BIG[id:solid] then). Coordinates in pixels; the block at the origin is the one you place. BIG[id][look] = [[dx, dy, dz, variant], ...], for facing north."""
    ms = models if isinstance(models, list) else [models]; out, looks, mask, glow, at = [], [], [], [], []
    for m in ms:
        parts = cut(m) if grid == 1 else groups(m)
        look = []
        for c, q in parts.items(): look.append([*c, len(out)]); glow.append(light if lamps is None or c in lamps else 0); mask.append(octants(q, need) if grid == 1 else 0); out.append(q)
        looks.append(look); at += [v for c, _ in parts.items() for v in (len(looks) - 1, *c)]
    for i, q in enumerate(out): write(q, f'{id_}_{i}' if len(out) > 1 else id_)
    lo, hi = bounds(ms[0]); k = min(1, 30 / max(hi - lo)); ic = moved(ms[0], (8 - (lo + hi) / 2), None, tuple((lo + hi) / 2), k); write(ic, id_ + '_item')
    row(id_, name, len(out), shape=None, mask=mask, light=max(glow), glow=glow, high=2 if solid else 0, solid=solid, sound=sound, lit=lit, kind=kind, at=at); states(id_, out, lit); item(id_, T(f'g/{id_}_item')); BIG[id_] = looks
    if grid > 1:                                                            # cells people must not walk through
        BIG[id_ + ':solid'] = [[list(c) for c, q in cut(m).items() if bin(octants(q, .3)).count('1') >= 3] for m in ms]
HN = dict(r='Gryffindor', y='Hufflepuff', b='Ravenclaw', g='Slytherin'); TRIM = dict(r='gold', y='ink', b='bronze', g='silver')
for part in ('props_shops.py', 'props_village.py', 'props_train.py', 'props_pitch.py', 'props_graves.py', 'props_land.py', 'props_hagrid.py'):
    if (HERE / part).exists(): exec(compile(open(HERE / part, encoding='utf-8').read(), part, 'exec'))
LANG = {**{f'block.hogwarts_saga.{k}': v['name'] for k, v in P.items()}}
(HERE / 'props.json').write_text(json.dumps({'props': P, 'big': BIG}, separators=(',', ':')).replace('},"', '},\n"') + '\n', 'utf-8')
def jrow(k, v): return f'        new Row("{k}", {v["n"]}, {str(v["solid"]).lower()}, {v["light"]}, {str(v["lit"]).lower()}, "{v["sound"]}", "{v["kind"]}", ' + ('new int[]{' + ', '.join(str(q) for q in v['mask']) + '}' if v['mask'] else 'null') + ', ' + ('new int[]{' + ', '.join(str(q) for q in v['glow']) + '}' if len(set(v.get('glow', [0]))) > 1 else 'null') + ', ' + ('new int[]{' + ', '.join(str(q) for q in v['at']) + '}' if v.get('at') else 'null') + (', ' + ', '.join(str(q) for q in v['shape']) if v['shape'] else '') + ')'
(MODULE / 'java/dev/saga/grounds/PropTable.java').write_text('package dev.saga.grounds;\n\nimport java.util.List;\n\n/** Written by gen/props.py; do not edit. One row per prop: name, number of looks or parts, whether it stops people, light, whether the light can be put out, sound, what it does, which eighths of the block each look fills (or null), light of each part (or null), for large models look and place of every part (four numbers each, or null), box when it faces north. */\nfinal class PropTable {\n    private PropTable() {}\n    record Row(String id, int looks, boolean solid, int light, boolean lit, String sound, String kind, int[] mask, int[] glow, int[] at, double... shape) {}\n    static final List<Row> ROWS = List.of(\n' + ',\n'.join(jrow(k, v) for k, v in P.items()) + ');\n}\n', 'utf-8')
lf = AS / 'lang/en_us.json'; old = json.loads(lf.read_text('utf-8')) if lf.exists() else {}; lf.write_text(json.dumps({**old, **LANG}, indent=1, ensure_ascii=False) + '\n', 'utf-8')
print(len(P), 'props,', sum(v['n'] for v in P.values()), 'models')
