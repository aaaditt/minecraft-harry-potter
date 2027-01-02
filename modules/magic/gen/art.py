#!/usr/bin/env python3
"""Draws every picture of this module: item and block models, item textures, clothes, figures, sprites, spell icons. All original. Needs Pillow. preview.py shows them on sheets."""
import json, math, random, shutil
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; REPO = A.parents[3]
def rgb(s, a=255): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def mix(a, b, k): return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (a[3] if len(a) > 3 else 255,)
def save(img, name, nine=None):
    p = A / 'textures' / f'{name}.png'; p.parent.mkdir(parents=True, exist_ok=True); img.save(p)
    if nine: Path(str(p) + '.mcmeta').write_text(json.dumps({'gui': {'scaling': {'type': 'nine_slice', 'width': img.width, 'height': img.height, 'border': nine}}}) + '\n', 'utf-8')
def write(name, data): p = A / f'{name}.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(data, separators=(',', ':')) + '\n', 'utf-8')
HOUSE = ['none', 'gryffindor', 'hufflepuff', 'ravenclaw', 'slytherin']
CLOTH = {'none': ('5A5662', 'C9C2B4'), 'gryffindor': ('A3262C', 'E0B04A'), 'hufflepuff': ('E0AE34', '2B2622'), 'ravenclaw': ('2B4F94', 'B98F56'), 'slytherin': ('1F6B45', 'C3CCD1')}
def ref(path, **k): return {'type': 'minecraft:model', 'model': 'hogwarts_saga:' + path, **k}
def item(name, m): write('items/' + name, {'model': m})
def steps(models, index=0): return {'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': index, 'entries': [{'threshold': i, 'model': m} for i, m in enumerate(models) if i], 'fallback': models[0]}

def on_ground(ground, other): return {'type': 'minecraft:select', 'property': 'minecraft:display_context', 'cases': [{'when': 'ground', 'model': ground}], 'fallback': other}
def hop(rest, frames):
    """The frog jumps while it lies on the ground. hogwarts_saga:hop counts 0 to 29, one step a tick (client/Hop.java)."""
    return {'type': 'minecraft:range_dispatch', 'property': 'hogwarts_saga:hop', 'entries': [{'threshold': t, 'model': m} for t, m in frames], 'fallback': rest}
def models():
    """Which model an item or block shows. The models themselves are sculpted: things3d.py, items3d.py."""
    face = {'north': 0, 'east': 90, 'south': 180, 'west': 270}; turn = lambda m, y: {'model': 'hogwarts_saga:block/' + m, **({'y': y} if y else {})}
    for n in ('wandmakers_bench', 'quidditch_crate', 'owl_post_box'): write('blockstates/' + n, {'variants': {f'facing={f}': turn(n, y) for f, y in face.items()}}); item(n, ref('block/' + n))
    write('blockstates/house_cup', {'variants': {f'facing={f},house={i}': turn('house_cup_' + h, y) for f, y in face.items() for i, h in enumerate(HOUSE)}}); item('house_cup', steps([ref('block/house_cup_' + h) for h in HOUSE]))
    write('blockstates/dark_lantern', {'variants': {'hanging=false': turn('dark_lantern', 0), 'hanging=true': turn('dark_lantern_hanging', 0)}})
    for n in ('quaffle', 'bludger', 'snitch_body', 'snitch_wing', 'beater_bat', 'decoy_detonator', 'golden_snitch'): item(n, ref('item/' + n))
    item('house_scarf', steps([ref(f'item/house_scarf_{h}_{g}') for g in (0, 1) for h in HOUSE]))
    tints = [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': 0x8A6A40}]
    item('bench_wand', steps([{'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': 1, 'entries': [{'threshold': 3, 'model': ref(f'item/bench_wand_{c}_3', tints=tints)}], 'fallback': ref(f'item/bench_wand_{c}_0', tints=tints)} for c in range(3)]))

# ================================================================ small pictures on a 16 grid, light from the top left, dark outline
class P:
    def __init__(s, size=16): s.i = Image.new('RGBA', (size, size)); s.d = ImageDraw.Draw(s.i)
    def poly(s, c, *p): s.d.polygon(p, fill=rgb(c)); return s
    def line(s, c, *p, w=1): s.d.line(p, fill=rgb(c), width=w); return s
    def oval(s, c, x0, y0, x1, y1): s.d.ellipse((x0, y0, x1, y1), fill=rgb(c)); return s
    def ring(s, c, x0, y0, x1, y1, w=1): s.d.ellipse((x0, y0, x1, y1), outline=rgb(c), width=w); return s
    def box(s, c, x0, y0, x1, y1): s.d.rectangle((x0, y0, x1, y1), fill=rgb(c)); return s
    def arc(s, c, x0, y0, x1, y1, a, b, w=1): s.d.arc((x0, y0, x1, y1), a, b, fill=rgb(c), width=w); return s
    def dot(s, c, *p): [s.i.putpixel(q, rgb(c)) for q in p]; return s
    def cut(s, *p): [s.i.putpixel(q, (0, 0, 0, 0)) for q in p]; return s
    def done(s, light=.28, dark=.3, outline=True):
        g = s.i; n = g.size[0]; o = g.copy(); on = lambda x, y: 0 <= x < n and 0 <= y < n and g.getpixel((x, y))[3] > 0
        for y in range(n):
            for x in range(n):
                c = g.getpixel((x, y))
                if c[3]:
                    if not on(x - 1, y) and not on(x, y - 1) or not on(x, y - 1) and on(x, y + 1): c = mix(c, (255, 246, 214), light)
                    elif not on(x + 1, y) or not on(x, y + 1): c = mix(c, (40, 24, 64), dark)
                    o.putpixel((x, y), c)
                elif outline:
                    near = [g.getpixel(q) for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if on(*q)]
                    if near: o.putpixel((x, y), mix(near[0], (26, 14, 30), .72))
        return o
PLAIN = 'wand_core_unicorn_hair wand_core_dragon_heartstring wand_core_phoenix_feather broom_twigs broom_kit marauders_map every_flavour_beans deluminator extendable_ears dungbomb enchanted_letter howler invisibility_cloak dragonhide_coat butterbeer pumpkin_juice draught_of_peace veritaserum polyjuice_potion felix_felicis amortentia treacle_tart shepherds_pie sunday_roast sherry_trifle porridge pumpkin_pasty'.split()
def items():
    for n in PLAIN: item(n, ref('item/' + n))
    item('remembrall', steps([ref('item/remembrall'), ref('item/remembrall_red')])); box, frog = [ref('item/chocolate_frog')] + [ref(f'item/chocolate_frog_hop_{i}') for i in (1, 2, 3)], [ref('item/frog_leap')] + [ref(f'item/frog_hop_{i}') for i in range(1, 6)]; item('chocolate_frog', on_ground(steps([hop(box[0], [(16, box[1]), (18, box[2]), (20, box[3]), (23, box[2]), (25, box[1]), (27, box[0])]), hop(frog[0], [(t, frog[i]) for t, i in ((14, 1), (16, 2), (18, 3), (21, 4), (23, 5), (25, 1), (27, 0))])]), steps([box[0], frog[0]]))); item('bouquet', steps([ref(f'item/bouquet_{i}') for i in range(6)])); item('school_robe', steps([ref('item/school_robe_' + h) for h in HOUSE])); item('dress_robe', steps([ref('item/dress_robe_' + h) for h in HOUSE])); item('frog_card', steps([ref(f'item/frog_card_{i}') for i in range(24)]))

# ================================================================ figures in the skin layout of the game
def skin(path, robe, trim, second, face='E2B48C', hair='4A2E1C', eyes='2A2030', long=False, legs='2A2632', stripe=None, goggles=False, stone=False, old=False, bow=None):
    im = Image.new('RGBA', (64, 64)); d = ImageDraw.Draw(im); R = random.Random(path)
    def r(x, y, w, h, c): d.rectangle((x, y, x + w - 1, y + h - 1), fill=rgb(c))
    def cloth(x, y, w, h, c, fold=3):
        b = rgb(c)
        for j in range(h):
            for i in range(w):
                k = mix(b, (255, 238, 210), .12) if i % fold == 0 else mix(b, (18, 12, 40), .26) if i % fold == fold - 1 else b
                if stone: k = mix(b, (255, 250, 235) if R.random() < .5 else (20, 20, 30), R.random() * .22); k = mix(k, (20, 20, 30), .35) if j == h - 1 or i == w - 1 else k
                im.putpixel((x + i, y + j), mix(k, (18, 12, 40), .16) if j > h - 3 else k)
    def soft(x, y, w, h, c):
        b = rgb(c); [im.putpixel((x + i, y + j), mix(b, (255, 240, 214), .1) if j < 2 else mix(b, (90, 40, 60), .18) if j > h - 3 else b) for j in range(h) for i in range(w)]
    f = cloth if stone else soft; f(0, 8, 32, 8, face); f(8, 0, 16, 8, face)
    if stone: r(8, 10, 8, 2, '1A1A20'); r(11, 9, 2, 7, 'A5A398'); r(9, 13, 6, 1, '2A2A30'); cloth(40, 0, 8, 8, robe); r(43, 0, 2, 8, second)
    else:
        for x in (1, 5): r(8 + x, 11, 2, 2, 'F6F0EA'); r(8 + x + (x == 1), 11, 1, 2, eyes); r(8 + x, 10, 2, 1, hair)
        r(11, 14, 2, 1, 'A05048'); [im.putpixel((x, 13), mix(rgb(face), (120, 50, 50), .28)) for x in (11, 12)]
        if old: [im.putpixel((x, 13), mix(rgb(face), (90, 40, 60), .35)) for x in (9, 14)]
        n = 8 if long else 5; cloth(8, 0, 8, 8, hair, 2); cloth(0, 8, 8, n, hair, 2); cloth(16, 8, 8, n, hair, 2); cloth(24, 8, 8, 8 if long else 7, hair, 2); r(8, 8, 8, 1, hair); r(8, 8, 1, 3, hair); r(15, 8, 1, 3, hair); f(0, 13, 8, 3, face) if not long else None; f(16, 13, 8, 3, face) if not long else None
        if long: cloth(32, 8, 8, 8, hair, 2); cloth(48, 8, 16, 8, hair, 2); r(40, 8, 1, 7, hair); r(47, 8, 1, 7, hair); cloth(40, 0, 8, 8, hair, 2)
        if goggles: r(40, 9, 8, 3, '6E3520'); r(41, 10, 2, 1, 'BFE6F2'); r(45, 10, 2, 1, 'BFE6F2'); [r(x, 10, 8, 1, '6E3520') for x in (32, 48, 56)]
        if bow: r(42, 0, 4, 2, bow); r(43, 0, 2, 2, second)
    cloth(16, 16, 24, 16, robe); arms = ((40, 16), (32, 48)); feet = ((0, 16), (16, 48))
    for x, y in arms: cloth(x, y, 16, 16, robe); f(x + 8, y, 4, 4, face); f(x, y + 13, 16, 3, face) if not stripe else cloth(x, y + 12, 16, 4, '95492B'); r(x, y + 11, 16, 1, trim)
    for x, y in feet: cloth(x, y, 16, 16, legs); r(x, y + 12, 16, 4, '1C1418' if not stone else '55555C')
    if stripe: r(16, 25, 24, 2, stripe); r(20, 20, 8, 1, second); r(32, 21, 8, 1, second); [r(x, y + 4, 16, 2, stripe) for x, y in arms]; [r(x, y + 5, 16, 5, '95492B') for x, y in feet]; d.polygon(((22, 20), (25, 20), (24, 22), (23, 22)), fill=rgb(second)); r(34, 23, 4, 1, 'F4F0E6'); r(37, 23, 1, 6, 'F4F0E6'); r(34, 26, 4, 1, 'F4F0E6')
    elif stone: r(20, 24, 8, 1, '4A4A50'); r(23, 20, 2, 12, 'A5A398'); r(21, 25, 6, 1, second)
    else: r(22, 20, 4, 4, 'F0EADC'); r(23, 21, 2, 5, trim); r(20, 20, 1, 12, trim); r(27, 20, 1, 12, trim); r(20, 28, 8, 1, second)
    save(im, 'entity/' + path)
def figures():
    """The borrowed faces; every other body is a mesh."""
    skin('disguise/snape', '17161C', '2A2830', '3A3842', 'DCC8B0', '0E0D12', long=True, legs='121116'); skin('disguise/mcgonagall', '1F4A38', '2E6A4E', 'C9A548', 'E6C6A8', '4A4038', long=False, legs='173528', old=True, bow='173528'); skin('disguise/filch', '5A4632', '7A6044', '3A2C20', 'D4B094', '8A8078', long=True, legs='3E3226', old=True); skin('disguise/umbridge', 'E27AA4', 'F6BCD0', 'FFFFFF', 'EAC2A6', '7A5638', legs='B85C82', old=True, bow='1C1418')

# ================================================================ screen sprites
def gui(im, n, nine=None): save(im, 'gui/sprites/magic/' + n, nine)
def paper(w, h, base, edge, ink, seed, burn=0):
    R = random.Random(seed); im = Image.new('RGBA', (w, h)); b, e = rgb(base), rgb(edge); jag = [[R.randrange(2) for _ in range(max(w, h))] for _ in range(4)]
    for y in range(h):
        for x in range(w):
            q = min(x - jag[0][y], w - 1 - x - jag[1][y], y - jag[2][x], h - 1 - y - jag[3][x])
            if q < 0: continue
            c = mix(b, e, max(0, 1 - q / 9) * .7 + R.random() * .08); im.putpixel((x, y), mix(c, rgb(ink), .75) if q == 0 or q <= burn and R.random() < .5 else c)
    return im
def sprites():
    im = Image.new('RGBA', (64, 64)); d = ImageDraw.Draw(im); R = random.Random(2)
    for i, c in enumerate(('150C0A', '4A2314', '6E3520', '5A2A18', '1E1210', 'C2933A', '8E6420', '1E1512')): d.rectangle((i, i, 63 - i, 63 - i), fill=rgb(c))
    for y in range(8, 56):
        for x in range(8, 56): im.putpixel((x, y), mix(rgb('2A1E1A'), rgb('3A2A22'), R.random() * .5))
    for x, y, sx, sy in ((0, 0, 1, 1), (63, 0, -1, 1), (0, 63, 1, -1), (63, 63, -1, -1)): [im.putpixel((x + sx * i, y + sy * j), rgb('EBCB74' if i + j < 5 else 'C2933A' if i + j < 9 else '8E6420')) for i in range(10) for j in range(10) if i + j < 10]
    gui(im, 'book_frame', 12)
    for n, a, b, c in (('slot', '8E6420', '1E1512', '3A2A22'), ('slot_on', 'FFE58A', 'C2933A', '5A3E22')):
        im = Image.new('RGBA', (36, 36)); d = ImageDraw.Draw(im); [d.rounded_rectangle((i, i, 35 - i, 35 - i), 7 - i, fill=rgb(q)) for i, q in ((0, '150C0A'), (1, a), (3, b), (5, c))]; d.line((7, 6, 28, 6), fill=mix(rgb(c), (0, 0, 0, 255), .4)); gui(im, n)
    for n, a, c, i0 in (('seal', '8E8E8E', 'DADADA', 0), ('seal_on', 'FFE58A', 'FFF6D8', 0)):
        im = Image.new('RGBA', (20, 20)); d = ImageDraw.Draw(im); d.ellipse((0, 0, 19, 19), fill=rgb('2A1C16')); d.ellipse((1, 1, 18, 18), fill=rgb(a)); d.ellipse((2, 2, 17, 17), fill=rgb('3A2A22' if n == 'seal' else '5A3E22')); d.arc((2, 2, 17, 17), 200, 290, fill=rgb('1E1512')); gui(im, n)
    gui(paper(64, 64, 'EFE2C2', 'C8A878', '6A4A2C', 1), 'letter', 14); gui(paper(64, 64, 'C83A2A', '7A1A12', '2A0A08', 7, 2), 'howler_paper', 14)
    im = paper(128, 96, 'E9DBB8', 'B8935E', '523C28', 11, 1); d = ImageDraw.Draw(im); [d.line((x, 3, x, 92), fill=mix(rgb('E9DBB8'), rgb('B8935E'), .45)) for x in (32, 64, 96)]; [d.line((x + 1, 3, x + 1, 92), fill=rgb('F4E9CC')) for x in (32, 64, 96)]; d.rectangle((5, 5, 122, 90), outline=rgb('8A6A48')); save(im, 'gui/sprites/magic/map'); Path(A / 'textures/gui/sprites/magic/map.png.mcmeta').write_text(json.dumps({'gui': {'scaling': {'type': 'stretch'}}}) + '\n', 'utf-8')
    im = Image.new('RGBA', (3, 5)); [im.putpixel(q, (255, 255, 255, 255)) for q in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (0, 3), (1, 3), (0, 4), (1, 4))]; gui(im, 'print')
    im = Image.new('RGBA', (11, 9)); d = ImageDraw.Draw(im); d.polygon(((5, 0), (10, 8), (5, 6), (0, 8)), fill=(255, 255, 255, 255), outline=(150, 150, 150, 255)); gui(im, 'arrow')
    im = Image.new('RGBA', (8, 8)); d = ImageDraw.Draw(im); d.ellipse((0, 0, 7, 7), fill=rgb('AB3A28'), outline=rgb('4E1410')); d.point(((2, 2), (3, 2)), fill=rgb('E8785A')); gui(im, 'quaffle')
    im = Image.new('RGBA', (33, 33)); d = ImageDraw.Draw(im); d.ellipse((0, 0, 32, 32), outline=(255, 255, 255, 255), width=3); gui(im, 'ring')
    king = lambda c: P().box(c, 4, 12, 11, 14).poly(c, (5, 11), (10, 11), (11, 6), (4, 6)).box(c, 7, 1, 8, 5).box(c, 6, 2, 9, 3).box(c, 5, 5, 10, 6).done(); gui(king('F4EAD0'), 'chess_king'); gui(king('3A3444'), 'chess_black_king'); gui(P().box('F4EAD0', 3, 12, 12, 14).box('F4EAD0', 5, 6, 10, 11).box('F4EAD0', 3, 3, 12, 6).box('F4EAD0', 3, 1, 4, 3).box('F4EAD0', 7, 1, 8, 3).box('F4EAD0', 11, 1, 12, 3).done(), 'chess_rook')

# ================================================================ one icon for each spell; m = colour, c = bright core, e = dark edge (from design/spells.json)
def star(p, c, x, y, r): return p.line(c, (x - r, y), (x + r, y)).line(c, (x, y - r), (x, y + r))
def note(p, c, x, y): return p.box(c, x, y - 5, x, y).box(c, x - 2, y, x, y + 1).box(c, x + 1, y - 5, x + 2, y - 4)
GLYPH = dict(                                                                           # the others are drawn in glyphs.py
    lumos=lambda p, m, c, e: star(p.line('5A3A24', (2, 14), (8, 8), w=2).oval(m, 6, 2, 13, 9), c, 10, 5, 2).dot(m, (14, 1), (4, 3), (14, 10)),
    wingardium_leviosa=lambda p, m, c, e: p.poly(c, (12, 1), (14, 4), (9, 9), (5, 10), (6, 6)).line(m, (13, 2), (4, 11)).line(m, (3, 13), (6, 13)).line(m, (8, 14), (11, 14)).dot(m, (2, 9), (13, 9), (11, 11)),
    alohomora=lambda p, m, c, e: p.ring(m, 1, 4, 7, 10, 2).box(m, 7, 6, 14, 8).box(m, 11, 8, 12, 11).box(m, 14, 8, 15, 10).line(c, (8, 6), (14, 6)),
    colloportus=lambda p, m, c, e: p.arc(e, 4, 1, 11, 11, 180, 360, 2).box(m, 2, 7, 13, 14).box(e, 7, 9, 8, 12).line(c, (3, 8), (12, 8)),
    silencio=lambda p, m, c, e: p.oval(c, 2, 4, 13, 11).line(e, (2, 7), (13, 7)).line('A83434', (3, 13), (12, 2), w=2),
    aguamenti=lambda p, m, c, e: p.poly(m, (8, 1), (12, 8), (12, 11), (10, 14), (5, 14), (3, 11), (3, 8)).oval(c, 5, 8, 7, 11),
    glacius=lambda p, m, c, e: star(star(p.line(e, (3, 3), (12, 12)).line(e, (12, 3), (3, 12)), m, 8, 8, 6), c, 8, 8, 2).dot(c, (6, 2), (9, 2), (2, 6), (2, 9)),
    lumos_solem=lambda p, m, c, e: star(p, e, 8, 8, 7).line(e, (3, 3), (12, 12)).line(e, (12, 3), (3, 12)).oval(m, 3, 3, 12, 12).oval(c, 5, 5, 9, 9),
    herbivicus=lambda p, m, c, e: p.line(e, (8, 15), (8, 5)).oval(m, 1, 6, 7, 10).oval(m, 9, 3, 15, 7).oval(c, 6, 1, 10, 4),
    orchideous=lambda p, m, c, e: p.oval(m, 5, 0, 10, 5).oval(m, 0, 4, 5, 9).oval(m, 10, 4, 15, 9).oval(m, 2, 9, 7, 14).oval(m, 8, 9, 13, 14).oval('F2C84A', 5, 5, 10, 10),
    scourgify=lambda p, m, c, e: p.oval(m, 1, 5, 9, 13).oval(m, 8, 1, 14, 7).oval(m, 10, 9, 14, 13).dot(c, (3, 7), (4, 7), (10, 3), (11, 10)),
    muffliato=lambda p, m, c, e: p.oval(e, 5, 4, 10, 11).arc(m, 0, 2, 9, 13, 110, 250, 2).arc(m, 6, 2, 15, 13, 290, 70, 2).line('A83434', (6, 7), (9, 7)),
    arresto_momentum=lambda p, m, c, e: p.poly(m, (3, 1), (12, 1), (8, 7), (12, 14), (3, 14), (7, 7)).line(e, (2, 1), (13, 1)).line(e, (2, 14), (13, 14)).line(c, (5, 12), (10, 12)).dot(c, (8, 9), (6, 3), (8, 3)),
    ascendio=lambda p, m, c, e: p.poly(m, (8, 0), (13, 6), (10, 6), (10, 10), (5, 10), (5, 6), (2, 6)).line(c, (7, 3), (7, 9)).line(m, (4, 12), (11, 12)).line(e, (5, 14), (10, 14)),
    apparate=lambda p, m, c, e: p.arc(m, 1, 1, 14, 14, 0, 250, 2).arc(c, 4, 4, 11, 11, 180, 60, 2).oval(e, 6, 6, 9, 9),
    point_me=lambda p, m, c, e: p.ring(e, 0, 0, 15, 15).poly('D8433A', (8, 1), (10, 8), (6, 8)).poly(c, (8, 14), (10, 8), (6, 8)),
    reparo=lambda p, m, c, e: p.poly(m, (3, 3), (12, 3), (11, 10), (4, 10)).box(m, 6, 11, 9, 11).box(m, 4, 13, 11, 14).line('F2C84A', (7, 3), (6, 6), (9, 8), (8, 11)),
    duro=lambda p, m, c, e: p.box(m, 1, 3, 14, 13).line(e, (1, 6), (14, 6)).line(e, (1, 10), (14, 10)).line(e, (5, 3), (5, 6)).line(e, (10, 3), (10, 6)).line(e, (8, 7), (8, 10)).line(e, (4, 10), (4, 13)).line(e, (11, 10), (11, 13)).dot(c, (2, 3), (6, 3), (2, 7), (9, 7)),
    geminio=lambda p, m, c, e: p.oval(e, 7, 1, 11, 5).poly(e, (6, 13), (7, 6), (12, 6), (14, 13)).oval(m, 3, 3, 7, 7).poly(m, (1, 15), (2, 8), (8, 8), (9, 15)),
    bombarda=lambda p, m, c, e: p.oval(e, 2, 5, 11, 14).line('C39F4A', (9, 5), (12, 2), w=2).dot('FFE9A0', (13, 1), (14, 3), (11, 0), (14, 0)).dot(m, (4, 7), (5, 7), (4, 8)),
    reducto=lambda p, m, c, e: p.line(m, (1, 3), (6, 8), (1, 13), w=2).line(m, (5, 3), (10, 8), (5, 13), w=2).line(c, (10, 3), (15, 8), (10, 13), w=2),
    impedimenta=lambda p, m, c, e: p.line(m, (0, 12), (15, 12), w=2).line(m, (3, 3), (3, 9)).line(m, (8, 2), (8, 9)).line(m, (13, 3), (13, 9)).line(c, (1, 6), (5, 6)).line(c, (6, 5), (10, 5)).line(c, (11, 6), (15, 6)),
    riddikulus=lambda p, m, c, e: p.poly(m, (8, 1), (13, 11), (3, 11)).oval('F2C84A', 7, 0, 9, 2).line(c, (6, 6), (10, 7)).line(e, (5, 9), (11, 10)).line(e, (2, 12), (13, 12), w=2).dot('F2C84A', (1, 3), (14, 4), (2, 7), (13, 2)),
    tarantallegra=lambda p, m, c, e: note(note(p, m, 5, 11), m, 12, 9).dot(c, (2, 3), (9, 13), (14, 13)),
    serpensortia=lambda p, m, c, e: p.line(m, (3, 14), (12, 13), (12, 10), (4, 9), (4, 6), (10, 5), w=2).oval(m, 9, 2, 14, 6).dot('F2C020', (12, 3)).line('C8324A', (14, 5), (15, 7)),
    protego_maxima=lambda p, m, c, e: p.poly(m, (1, 2), (14, 2), (14, 8), (8, 15), (7, 15), (1, 8)).line(c, (4, 4), (11, 11)).line(c, (11, 4), (4, 11)).line(e, (8, 2), (8, 14)),
    piertotum_locomotor=lambda p, m, c, e: p.box('85857F', 4, 1, 11, 9).box('1A1A20', 5, 4, 10, 5).box('66666B', 2, 10, 13, 14).line(m, (8, 1), (7, 3)).line(m, (5, 10), (7, 12), (6, 14)).line(m, (11, 11), (10, 14)).poly('A83434', (7, 0), (12, 0), (9, 1)),
    vulnera_sanentur=lambda p, m, c, e: p.oval('C8324A', 1, 2, 8, 9).oval('C8324A', 7, 2, 14, 9).poly('C8324A', (1, 7), (14, 7), (8, 14), (7, 14)).line(m, (2, 6), (5, 6), (7, 3), (9, 9), (11, 6), (14, 6)),
    rennervate=lambda p, m, c, e: p.ring(m, 1, 1, 14, 14, 2).poly(c, (8, 3), (4, 9), (7, 9), (6, 13), (11, 7), (8, 7)),
    flagrate=lambda p, m, c, e: p.line(m, (2, 13), (6, 3), (9, 12), (13, 2), w=2).line(c, (3, 11), (6, 4), (9, 11), (13, 3)).dot(m, (1, 4), (12, 13)),
    evanesco=lambda p, m, c, e: p.oval(m, 2, 2, 13, 13).cut((9, 3), (11, 5), (12, 8), (10, 7), (8, 6), (12, 11), (9, 10), (10, 12), (7, 12), (11, 9), (13, 6)).dot(m, (15, 2), (15, 6), (14, 0)).dot(c, (4, 5), (5, 4)))
def icons():
    import glyphs as G
    s = json.loads((REPO / 'design/spells.json').read_text('utf-8')); ours = [x for x in s if x['by'] != 'FH']; assert {x['id'] for x in ours} == set(GLYPH) | set(G.ART), {x['id'] for x in ours} ^ (set(GLYPH) | set(G.ART)); assert {x['id'] for x in s if x['by'] == 'FH'} == set(G.FH)
    for x in ours: l = x['look']; save(G.draw(G.ART[x['id']], P, l, rgb) if x['id'] in G.ART else GLYPH[x['id']](P(), l['main'], l['core'], l['edge']).done(.12, .22), 'gui/spell/' + x['id'])
    for x in s:
        if x['by'] == 'FH': f = A.parent / f'four_houses/textures/gui/spell/{x["id"]}.png'; f.parent.mkdir(parents=True, exist_ok=True); G.draw(G.FH[x['id']], P, x['look'], rgb).save(f, optimize=True)      # the same style for the spells of The Four Houses
def main():
    for x in ('items', 'models', 'blockstates', 'equipment', 'textures/block', 'textures/item', 'textures/entity', 'textures/gui/sprites', 'textures/gui/spell', 'magic_mesh'): shutil.rmtree(A / x, ignore_errors=True)
    import items3d, meshes, fh3d, bites; shutil.rmtree(A.parent / 'four_houses/items', ignore_errors=True); shutil.rmtree(A.parent / 'four_houses/models', ignore_errors=True); models(); items(); figures(); sprites(); icons(); items3d.main(); bites.main(); meshes.main(); fh3d.main(); print('art:', sum(1 for _ in A.rglob('*.*')), 'files')
if __name__ == '__main__': main()
