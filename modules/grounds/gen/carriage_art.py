"""Everything under assets/: the train window's moving night (32 small animated textures), the carriage skin, block models and the language file."""
import json, numpy as np
from pathlib import Path
from PIL import Image
OUT = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'
DATA = Path(__file__).resolve().parent.parent / 'data/hogwarts_saga'
W, H, FRAMES = 128, 32, 128                                                      # eight blocks wide, two high; one loop


def dump(p, o): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, indent=1), 'utf-8')
def rgb(h): return np.array([h >> 16, h >> 8 & 255, h & 255])


def ridge(seed, base, amp, waves):
    r = np.random.RandomState(seed); x = np.arange(W) * 2 * np.pi / W                                      # whole waves only, so the picture joins
    return base + sum(amp / k ** .8 * np.sin(k * x + r.rand() * 6.3) for k in waves)


def night(seed, water, front):
    """front False: sky, moonlit hills and water; True: only what is close, on transparent ground. FRAMES pictures H x W in world direction (+x to the right); far things move 1 pixel a frame, near ones 3."""
    r = np.random.RandomState(seed); sky = np.array([rgb(0x0B1026) * (1 - t) + rgb(0x33406E) * t for t in np.linspace(0, 1, H)])
    stars = [(r.randint(W), r.randint(1, 13), r.choice([0x9FB0D8, 0xE8ECFF, 0xC9B98A])) for _ in range(26)]
    far, mid = ridge(seed + 1, 15, 3.2, (1, 2, 3, 5)), ridge(seed + 2, 20, 2.4, (2, 3, 4, 7)); near = ridge(seed + 3, 27, 1.1, (1, 3, 4))
    trees = [(int(x), r.randint(8, 15)) for x in np.cumsum(r.randint(9, 24, 9)) if x < W - 6]; huts = [(23, 1), (78, 0)]; out = []
    for f in range(FRAMES):
        im = np.repeat(sky[:, None], W, 1); al = np.zeros((H, W), bool)
        for x, y, c in stars: im[y, x] = rgb(c)
        X = np.arange(W); Y = np.arange(H)[:, None]; at = lambda line, v: line[(X + v * f) % W]             # the train goes east, the land goes west
        def lay(line, v, col, rim):
            nonlocal im; l = np.round(at(line, v)); im = np.where((Y >= l)[..., None], rgb(col), im); im = np.where((Y == l)[..., None], rgb(rim), im)
            return Y >= l
        lay(far, 1, 0x1C2444, 0x4C5A8C)
        if water:
            m = Y >= 21; g = ((X + 2 * f) % W * 7 + Y * 13) % 23 == 0; im = np.where(m[..., None], rgb(0x16203F), im); im = np.where((m & g)[..., None], rgb(0x7C8CBC), im); im = np.where((Y == 21)[..., None], rgb(0x2E3B66), im)
        else: lay(mid, 2, 0x131A30, 0x28335A)
        for hx, tall in huts:
            x = (hx - 2 * f) % W; y = 21 + tall
            for k, dx in ((0, 0), (0, 1), (1, 0), (1, 1)): im[y - k, (x + dx) % W] = rgb(0xFFC266)
        if not front: out.append(im.astype(np.uint8)); continue
        al |= lay(near, 3, 0x080B14, 0x1A2440)
        for tx, h in trees:                                                                                # firs close to the line
            for k in range(h):
                half = int(k * .32 + (k % 3) * .5)
                for d in range(-half, half + 1): im[max(0, 27 - h + k), (tx + d - 3 * f) % W] = rgb(0x070A12); al[max(0, 27 - h + k), (tx + d - 3 * f) % W] = True
        out.append(np.dstack([im, al * 255]).astype(np.uint8))
    return np.stack(out)


def window():
    """A real frame: sill, rails and a bar every fourth block; the land lies in two sheets 4 and 10 pixels behind the glass, so it shifts as you walk by."""
    tex = OUT / 'textures/block/train_window'; tex.mkdir(parents=True, exist_ok=True); md = OUT / 'models/block/train_window'; md.mkdir(parents=True, exist_ok=True); variants = {}
    for q in (*tex.glob('*'), *md.glob('*')): q.unlink()
    (OUT / 'models/block/train_window.json').unlink(missing_ok=True)
    WOOD, BRASS, GLASS = 'minecraft:block/dark_oak_planks', 'minecraft:block/gold_block', 'minecraft:block/glass'
    def box(a, b, t, **k): return {'from': a, 'to': b, **k, 'faces': {s: {'texture': t} for s in ('north', 'south', 'east', 'west', 'up', 'down')}}
    def sheet(d, t, y0=0, y1=16): return {'from': [0, y0, d], 'to': [16, y1, d], 'shade': False, 'light_emission': 13, 'faces': {'north': {'texture': t, 'uv': [0, 0, 16, 16]}}}
    def frame(up, left, right):                                                                            # front = north; the viewer stands there
        e = [box([0, 13, 0], [16, 16, 5], '#wood'), box([0, 12.2, 1], [16, 13, 3], '#brass')] if up else [box([0, 0, 0], [16, 2, 6], '#wood'), box([0, 2, 0], [16, 3, 2], '#brass')]
        return e + [box([16 - 2, 0, .4], [16, 16, 5], '#wood')] * left + [box([0, 0, .4], [2, 16, 5], '#wood')] * right
    for south, seed in ((False, 11), (True, 47)):
        films = [night(seed, south, q) for q in (False, True)]; side = 's' if south else 'n'
        for up in (False, True):
            for p in range(8):
                name = f'{side}{"u" if up else "l"}{p}'; q = {'particle': WOOD, 'wood': WOOD, 'brass': BRASS}
                for film, k in zip(films, 'bf'):
                    strip = film[:, 0 if up else 16:16 if up else 32, p * 16:p * 16 + 16]
                    if south: strip = strip[:, :, ::-1]                                                    # a north face shows +x on the left
                    if k == 'f' and not strip[..., 3].any(): continue
                    im = Image.fromarray(strip.reshape(-1, 16, strip.shape[-1])); im = im.quantize(48) if k == 'b' else im.quantize(24, method=Image.Quantize.FASTOCTREE); im.save(tex / f'{name}{k}.png', optimize=True)
                    dump(tex / f'{name}{k}.png.mcmeta', {'animation': {'frametime': 2}}); q[k] = f'hogwarts_saga:block/train_window/{name}{k}'
                bar = p % 4 == 0; e = [sheet(15.4, '#b')] + ([sheet(9, '#f')] if 'f' in q else []) + frame(up, bar and south, bar and not south)
                dump(md / f'{name}.json', {'parent': 'minecraft:block/block', 'textures': q, 'elements': e})
                variants[f'phase={p},south={str(south).lower()},upper={str(up).lower()}'] = {'model': f'hogwarts_saga:block/train_window/{name}', **({} if south else {'y': 180})}
    dump(OUT / 'blockstates/train_window.json', {'variants': variants}); dump(OUT / 'items/train_window.json', {'model': {'type': 'minecraft:model', 'model': 'hogwarts_saga:block/train_window/item'}})
    v = lambda s: f'hogwarts_saga:block/train_window/{s}'; half = lambda d, t, y: {'from': [2, y, d], 'to': [14, y + 6, d], 'shade': False, 'light_emission': 13, 'faces': {'north': {'texture': t, 'uv': [2, 4, 14, 10]}}}
    q = {'particle': WOOD, 'wood': WOOD, 'brass': BRASS, 'u': v('su1b'), 'l': v('sl1b'), **({'f': v('sl1f')} if (tex / 'sl1f.png').exists() else {})}
    dump(md / 'item.json', {'parent': 'minecraft:block/block', 'textures': q, 'elements': [half(12, '#u', 8), half(12, '#l', 2)] + ([half(9, '#f', 2)] if 'f' in q else []) + [box([0, 0, 3], [16, 2, 13], '#wood'), box([0, 14, 4], [16, 16, 13], '#wood'), box([0, 2, 4], [2, 14, 13], '#wood'), box([14, 2, 4], [16, 14, 13], '#wood'), box([2, 2, 12.1], [14, 14, 13], '#wood'), box([7.4, 2, 5], [8.6, 14, 6], '#brass'), box([2, 7.4, 5], [14, 8.6, 6], '#brass')]})
    dump(DATA / 'loot_table/blocks/train_window.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'hogwarts_saga:train_window'}], 'condition': {'type': 'minecraft:survives_explosion'}}]})


# ---------- the carriage: one list of boxes for model and picture; y grows downwards, the road is at 24, the horse goes before -z
import math
TONE = dict(wood=(0x2A1D14, 0x3E2C1E, 0x5A4230), black=(0x121318, 0x1C1E26, 0x31343F), hood=(0x1B1512, 0x2A211C, 0x40332B), cushion=(0x4A1420, 0x641D2C, 0x8A3040), iron=(0x25272D, 0x3A3D46, 0x62666F), brass=(0x7A5F2E, 0xB8934A, 0xE6C877), pole=(0x2A1F17, 0x3B2C20, 0x574232), lamp=(0xE8A53C, 0xFFC861, 0xFFF0BE), glass=(0x232B3C, 0x33405A, 0x6F84A8), crest=(0x641D2C, 0x7F2638, 0xB8934A))


def boxes():
    """(part, kind, x, y, z, w, h, d, pivot, rotation in degrees)"""
    B = []
    def b(k, x, y, z, w, h, d, p=None, r=(0, 0, 0), part='coach'): B.append((part, k, x, y, z, w, h, d, p, r))
    b('wood', -13, 10, -20, 26, 2, 40); b('iron', -11, 12, -18, 2, 1, 36); b('iron', 9, 12, -18, 2, 1, 36)
    for s in (-1, 1):                                                                                      # the tub swells outwards, board over board, and dips at the door
        for y, o in ((7, 12.4), (4, 13.6), (1, 14.4), (-2, 14.8)):
            for z, d in ((-20, 13), (7, 13)): b('black', s * o - .8, y, z, 1.6, 3, d)
        for y, o in ((7, 12.6), (4, 13.8), (1, 14.5)): b('black', s * o - .6, y, -6.6, 1.2, 3, 13.2)
        for z, d in ((-20.5, 13.5), (7, 13.5)): b('brass', s * 15 - 1, -3, z, 2, 1, d)
        b('brass', s * 14.7 - .9, .2, -7, 1.8, .8, 14); b('iron', s * 14.9 - .6, 2, -6.9, 1.2, 8, .6); b('iron', s * 14.9 - .6, 2, 6.3, 1.2, 8, .6); b('brass', s * 15.8 - .5, 2, 3.4, 1, 1, 2.4)
        b('crest', s * 15.4 - .4, 2.6, -2.6, .8, 4, 4.4); b('brass', s * 15.7 - .3, 3.4, -1.6, .6, 2, 2.4); b('brass', s * 15.6 - .3, 6.6, -1.4, .6, .8, 2)
        for z in (-19.6, -7.6): b('black', s * 14 - .7, -20, z, 1.4, 18, 1.4)                                       # window frame in front of the hood
        b('black', s * 14 - .7, -21, -20, 1.4, 1.4, 14); b('glass', s * 14 - .2, -19.6, -18.4, .4, 7, 10.8); b('brass', s * 14 - .6, -12.6, -18.4, 1.2, .7, 10.8)
        b('iron', s * 17 - 2.6, 15, -4, 5.2, .8, 8); b('iron', s * 16 - 2.2, 11.4, -3.6, 4.4, .8, 7.2); b('iron', s * 15.4 - .4, 11, -3, .8, 4.6, .8); b('iron', s * 15.4 - .4, 11, 2.2, .8, 4.6, .8)
        for z in (-14, 14):                                                                                 # leaf springs: three curved leaves each
            for k, L in enumerate((11, 8, 5)): b('iron', s * 10 - .9, 13.2 + k * .8, z - L / 2, 1.8, .7, L)
            b('iron', s * 10 - .7, 14.6, z - .7, 1.4, 2.4, 1.4)
        b('pole', s * 8 - 1, 10.5, -64, 2, 2, 45); b('brass', s * 8 - 1.3, 10.2, -65, 2.6, 2.6, 1.4)
        b('iron', s * 16.4 - .4, -12, -19.4, 3 if s > 0 else 3, .7, .7) if s > 0 else b('iron', -19, -12, -19.4, 3, .7, .7)
        L = 'lamps'; x = s * 17.6; b('lamp', x - 1.5, -12, -20.5, 3, 4.6, 3, part=L); b('brass', x - 2, -7.4, -21, 4, .9, 4); b('brass', x - 2, -12.9, -21, 4, .9, 4); b('brass', x - 1.2, -14, -20.2, 2.4, 1.1, 2.4); b('brass', x - .4, -15, -19.4, .8, 1, .8)
        for dx in (-1.9, 1.3):
            for dz in (-20.9, -17.7): b('brass', x + dx, -12, dz, .6, 4.6, .6)
    b('black', -13, -8, -20.6, 26, 18, 1.6); b('brass', -13.6, -9, -21, 27.2, 1, 2.4); b('black', -13, -7, 18.6, 26, 17, 1.6); b('black', -14.7, -22, -20.4, 29.4, 1.6, 16); b('brass', -15, -20.6, -20.8, 30, .8, .8)
    for z0, s in ((-18.6, 1), (18.6, -1)):                                                                 # two padded benches
        b('wood', -12.4, 6, min(z0, z0 + 8 * s), 24.8, 4, 8)
        for i in range(4): b('cushion', -12.2 + i * 6.15, 3.6, min(z0, z0 + 8.4 * s), 5.9, 2.4, 8.4); b('cushion', -12.2 + i * 6.15, -5.4, min(z0, z0 + 2 * s), 5.9, 9, 2)
    for i, a in enumerate((-62, -38, -14, 10, 34)):                                                        # leather hood over the back seat, folded rib behind rib
        b('hood', -15 - .15 * (i % 2), -19.4, -4.8 + 0, 30 + .3 * (i % 2), 1.3, 9.2, (0, -4, 8), (-a - 24, 0, 0)); b('wood', -15.5, -20, -.7, 31, 1, 1.4, (0, -4, 8), (-a - 12, 0, 0))
    for s in (-1, 1): b('hood', s * 14.6 - .5, -16, -1, 1, 13, 20); b('hood', s * 14.6 - .5, -19, 2, 1, 3, 15); b('hood', s * 14.6 - .5, -21.4, 5, 1, 2.6, 9)
    b('hood', -14.6, -16, 18, 29.2, 10, 1); b('iron', -10, 13, 13, 20, 1.6, 1.6); b('iron', -10, 15, -15, 20, 1.6, 1.6); b('pole', -9, 10.6, -24, 18, 2, 2)
    for z in (-50, -58): b('pole', -5, -6, z, 10, 1.6, 2); b('pole', -5, 6.4, z, 10, 1.6, 2); b('pole', -6.6, -4.6, z, 1.6, 11, 2); b('pole', 5, -4.6, z, 1.6, 11, 2); b('brass', -.8, -7, z + .2, 1.6, 1.2, 1.6)
    for i in range(4):                                                                                     # wheels: a round rim of fourteen pieces, eight spokes, hub
        R = 10 if i > 1 else 8; n = 14; x = 0; part = f'wheel_{i}'; L = 2 * R * math.tan(math.pi / n) + .25
        for k in range(n): a = 360 / n * k; b('iron', x, -R, -L / 2, 2.4, .7, L, (0, 0, 0), (a, 0, 0), part); b('wood', x + .2, -R + .7, -L / 2 + .15, 2, 1.3, L - .3, (0, 0, 0), (a, 0, 0), part)
        for k in range(4): b('wood', x + .7, -R + 1.8, -.6, 1, 2 * R - 3.6, 1.2, (0, 0, 0), (45 * k + 10, 0, 0), part)
        b('iron', x - .3, -1.7, -1.7, 3, 3.4, 3.4, None, (0, 0, 0), part); b('brass', x - .8, -1, -1, 4, 2, 2, None, (0, 0, 0), part)
    return B


def skin():
    """Packs one net for every size and kind of box, paints it in three tones with lit upper edges, and writes the Java table."""
    SZ = 256; r = np.random.RandomState(5); a = np.zeros((SZ, SZ, 4), np.uint8); B = boxes(); nets = {}; size = lambda e: (e[1], max(1, math.ceil(e[5])), max(1, math.ceil(e[6])), max(1, math.ceil(e[7])))
    x = y = row = 0
    for k in sorted({size(e) for e in B}, key=lambda k: -(k[2] + k[3])):
        kind, w, h, d = k; W_, H_ = 2 * (w + d), h + d
        if x + W_ > SZ: x, y, row = 0, y + row, 0
        assert y + H_ <= SZ, 'carriage picture is full'; nets[k] = (x, y); row = max(row, H_)
        lo, mid, hi = map(rgb, TONE[kind])
        for f, (fx, fy, fw, fh) in {'top': (d, 0, w, d), 'bottom': (d + w, 0, w, d), 'right': (0, d, d, h), 'front': (d, d, w, h), 'left': (d + w, d, d, h), 'rear': (2 * d + w, d, w, h)}.items():
            n = np.repeat(r.rand(fh, 1), fw, 1) if fw >= fh else np.repeat(r.rand(1, fw), fh, 0); c = mid + (n[..., None] - .5) * (hi - lo) * .22; c = np.clip(c, 0, 255)
            if f == 'bottom': c = np.repeat(np.repeat(lo[None, None], fh, 0), fw, 1).astype(float)
            elif min(fw, fh) > 1: c[0] = hi; c[-1] = lo
            elif f == 'top': c[:] = hi * .6 + mid * .4
            if kind == 'cushion' and min(fw, fh) > 4: c[2::3, 1::3] = lo; c[fh // 2, fw // 2] = rgb(0xB8934A)
            if kind == 'glass' and min(fw, fh) > 3: yy, xx = np.mgrid[:fh, :fw]; c[(xx + yy) % 9 < 2] = hi
            a[y + fy:y + fy + fh, x + fx:x + fx + fw, :3] = np.clip(c, 0, 255); a[y + fy:y + fy + fh, x + fx:x + fx + fw, 3] = 255
        x += W_
    p = OUT / 'textures/entity/carriage.png'; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(p, optimize=True)
    F = lambda v: f'{round(float(v), 3):g}f'; rows = []
    for e in B:
        part, kind, bx, by, bz, w, h, d, pv, ro = e; u, v = nets[size(e)]; pv = pv or (0, 0, 0)
        rows.append(f'        {{{", ".join(F(q) for q in (["coach", "lamps", "wheel_0", "wheel_1", "wheel_2", "wheel_3"].index(part), u, v, bx, by, bz, w, h, d, *pv, *ro))}}},')
    J = Path(__file__).resolve().parent.parent / 'java/dev/saga/grounds/client/CarriageShape.java'
    J.write_text('package dev.saga.grounds.client;\n\n/** Written by gen/carriage_art.py: part, texture u v, x y z, width height depth, pivot, rotation in degrees. */\nfinal class CarriageShape {\n    static final float[][] BOXES = {\n' + '\n'.join(rows) + '\n    };\n}\n', 'utf-8'); print('carriage:', len(B), 'boxes, picture used to', y + row)


LANG = {'anchor.hogwarts_saga.diagon': 'Diagon Alley', 'anchor.hogwarts_saga.hagrid': "Hagrid's hut", 'anchor.hogwarts_saga.quidditch': 'Quidditch pitch', 'anchor.hogwarts_saga.hogsmeade': 'Hogsmeade, village square',
        'anchor.hogwarts_saga.shop': 'Hogsmeade, wand shop', 'anchor.hogwarts_saga.station': 'Hogsmeade Station', 'anchor.hogwarts_saga.shack': 'Shrieking Shack', 'anchor.hogwarts_saga.graveyard': 'Old graveyard',
        'anchor.hogwarts_saga.lake': 'Black Lake, eastern shore', 'anchor.hogwarts_saga.dragon': 'Dragon arena', 'block.hogwarts_saga.train_window': 'Train Window', 'entity.hogwarts_saga.carriage': 'Horseless Carriage'}
def loot():
    """What lies in the chests: things people would keep there, and a little money where someone hid it."""
    def item(n, weight, a=1, b=1): return {'type': 'minecraft:item', 'name': n, 'weight': weight, **({'modifier': {'type': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': a, 'max': b}}} if b > 1 else {})}
    def table(name, lo, hi, *items): dump(DATA / f'loot_table/chests/{name}.json', {'type': 'minecraft:chest', 'pools': [{'rolls': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}, 'entries': [item(*i) for i in items]}]})
    table('grounds_cupboard', 3, 5, ('minecraft:bread', 6, 1, 3), ('minecraft:apple', 5, 1, 3), ('minecraft:candle', 4, 1, 3), ('minecraft:string', 4, 1, 3), ('minecraft:paper', 4, 1, 4), ('minecraft:white_wool', 3, 1, 2), ('minecraft:honey_bottle', 2), ('minecraft:book', 2), ('four_houses:knut', 3, 1, 5))
    table('grounds_secret', 4, 6, ('four_houses:knut', 5, 4, 12), ('four_houses:sickle', 4, 1, 4), ('minecraft:amethyst_shard', 4, 1, 3), ('minecraft:glow_berries', 4, 2, 5), ('minecraft:map', 2), ('minecraft:nautilus_shell', 2), ('minecraft:experience_bottle', 3, 1, 3))


if __name__ == '__main__':
    window(); skin(); loot(); _l = OUT / 'lang/en_us.json'; dump(_l, {**(json.loads(_l.read_text('utf-8')) if _l.exists() else {}), **LANG})
