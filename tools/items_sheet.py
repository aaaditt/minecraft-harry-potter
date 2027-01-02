#!/usr/bin/env python3
"""Pictures of all sculpted items: python tools/items_sheet.py FOLDER   writes items-3d.png, items-3d-worn-and-lessons.png and items-inventory-size.png.
python tools/items_sheet.py --icons    writes the small icons that the screen preview of module magic uses (modules/magic/test/icons)."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); import build
from itemview import *
H = ('gryffindor', 'hufflepuff', 'ravenclaw', 'slytherin')
LANG = {}
for f in build.MODS.glob('*/assets/hogwarts_saga/lang/en_us.json'): LANG |= json.loads(f.read_text('utf-8'))
def title(n):
    b = n; n = n.rstrip('_0123456789') if n[-1].isdigit() and not n.startswith('sign') else n
    for c in (n, n.rsplit('_', 1)[0], *((n[:-len(h) - 1] for h in (*H, 'none') if n.endswith(h)))):
        if f'item.hogwarts_saga.{c}' in LANG: b = LANG[f'item.hogwarts_saga.{c}']; break
        if f'block.hogwarts_saga.{c}' in LANG: b = LANG[f'block.hogwarts_saga.{c}']; break
    else: b = n.split('/')[-1].replace('_', ' ').capitalize()
    if n.startswith('worn'): b = n
    for h in H:
        if n.endswith(h): b += ', ' + h.capitalize()
    return b + {'frog_leap': ' '}.get(n, '')
GROUPS = [('Sweets, drinks and potions', 'chocolate_frog frog_leap frog_card every_flavour_beans pumpkin_pasty butterbeer pumpkin_juice felix_felicis polyjuice_potion amortentia veritaserum draught_of_peace mandrake_restorative gillyweed'),
    ('Letters, maps and magical things', 'acceptance_letter enchanted_letter howler marauders_map star_chart invisibility_cloak time_turner remembrall remembrall_red deluminator extendable_ears dungbomb sketchbook creature_whistle'),
    ('Food from the long tables, flowers', 'treacle_tart shepherds_pie sunday_roast sherry_trifle porridge bouquet_0 bouquet_1 bouquet_2 bouquet_3 bouquet_5 niffler_treat moon_bloom gloom_fern lantern_moss'),
    ('Robes, wand cores, broom care', 'school_robe_none school_robe_gryffindor school_robe_hufflepuff school_robe_ravenclaw school_robe_slytherin dress_robe_gryffindor dress_robe_ravenclaw dragonhide_coat wand_core_phoenix_feather wand_core_unicorn_hair wand_core_dragon_heartstring broom_twigs broom_kit burnt_rune'),
    ('Keepsakes and trophies', 'da_coin duelling_medal order_medal goblet_slip sealed_snitch resurrection_stone mirror_shard_0 mirror_shard_3 mirror_shard_7 basilisk_fang nagini_scale dragon_scale phoenix_spawn_egg boggart_spawn_egg'),
    ('Scarves, wands, Quidditch, more', 'house_scarf_gryffindor_0 house_scarf_hufflepuff_0 house_scarf_ravenclaw_0 house_scarf_slytherin_0 bench_wand_0_0 bench_wand_1_3 bench_wand_2_0 golden_snitch quaffle bludger beater_bat decoy_detonator golden_egg mandrake')]
LESSON = [('Lessons: ingredients, tools, chess, plants', 'fern berries root scale crystal mushroom feather quill letter snitch stir_left stir_right rook bishop knight king moonpetal sunpetal silverfern bellfern bloodroot honeyroot'), ('Lessons: signs of the sky', 'sign_moon sign_sun sign_lion sign_ship sign_crown sign_tree sign_key sign_swan')]
def there(groups):
    """The main project has 24 wizard cards instead of one, and dresses people in its own way: leave out what is not there."""
    gone = [n for _, g in groups for n in g.split() if n != 'frog_card' and 'hogwarts_saga:item/' + n not in files()]
    if gone: print('NOT THERE, left out (a generator may be running):', *gone)
    return [(t, ' '.join(n for n in g.replace('frog_card', 'frog_card' if 'hogwarts_saga:item/frog_card' in files() else 'frog_card_6').split() if 'hogwarts_saga:item/' + n in files())) for t, g in groups]
def grid(groups, size, cols, head, pre='', mode='big', extra=(), hero=()):
    w, h = size + 10, size + 34; rows = sum(-(-len(g.split()) // cols) for _, g in groups); W_ = max([cols * w + 30] + [30 + sum(q.width + 10 for _, q in t) for _, _, t in extra]); H_ = 86 + rows * h + len(groups) * 44 + sum(h2 for _, h2, _ in extra) + 14 + (hero[1] if hero else 0); im = Image.new('RGB', (W_, H_), (24, 26, 34)); d = ImageDraw.Draw(im); d.text((20, 18), head, fill=(244, 232, 200), font=FONT(38)); y = 80
    if hero: x = 20; d.text((20, y + 6), hero[0], fill=(232, 190, 104), font=FONT(30))
    for name, q in (hero[2] if hero else ()): im.paste(q.convert('RGB'), (x, y + 50)); d.text((x + 2, y + 54 + q.height), name, fill=(226, 220, 206), font=FONT(22)); x += q.width + 12
    if hero: y += hero[1]
    for t, g in groups:
        d.text((20, y + 6), t, fill=(232, 190, 104), font=FONT(24)); y += 44
        for i, n in enumerate(g.split()):
            x, yy = 20 + i % cols * w, y + i // cols * h; im.paste(shot('hogwarts_saga:item/' + pre + n, mode, size).convert('RGB'), (x, yy)); s = 'Chocolate frog, out of the box' if n == 'frog_leap' else 'Remembrall, red' if n == 'remembrall_red' else title(n); f = 17
            while d.textlength(s, font=FONT(f)) > size: f -= 1
            d.text((x + 2, yy + size + 3), s, fill=(226, 220, 206), font=FONT(f))
        y += -(-len(g.split()) // cols) * h
    for t, hh, tiles in extra:
        d.text((20, y + 6), t, fill=(232, 190, 104), font=FONT(24)); x = 20
        for name, q in tiles: im.paste(q.convert('RGB'), (x, y + 44)); d.text((x + 2, y + 44 + q.height + 3), name, fill=(226, 220, 206), font=FONT(17)); x += q.width + 10
        y += hh
    return im
def slots(out):
    """As in an inventory: 16 dots a thing, at interface size 2, 3 and 4."""
    names = ' '.join(g for _, g in GROUPS).split(); im = Image.new('RGB', (1500, 1130), (198, 198, 198)); d = ImageDraw.Draw(im); y = 14
    for k in (2, 3, 4):
        s = 18 * k; cols = 1470 // s; d.text((16, y), f'Interface size {k}: {16 * k} dots', fill=(50, 50, 60), font=FONT(20)); y += 30
        for i, n in enumerate(names):
            x, yy = 16 + i % cols * s, y + i // cols * s; d.rectangle((x, yy, x + s - 1, yy + s - 1), fill=(55, 55, 55)); d.rectangle((x + k, yy + k, x + s - 1, yy + s - 1), fill=(255, 255, 255)); d.rectangle((x + k, yy + k, x + s - k - 1, yy + s - k - 1), fill=(139, 139, 139)); q = shot('hogwarts_saga:item/' + n, 'gui', 16 * k, bg=False); im.paste(q, (x + k, yy + k), q)
        y += -(-len(names) // cols) * s + 18
    im.crop((0, 0, 1500, y)).save(out)
def main(a):
    global GROUPS
    GROUPS = there(GROUPS); OWN = 'hogwarts_saga:item/worn/school_robe_body' in files() or any('/worn/' in k for k in files())
    if a[0] == '--icons':
        out = build.MODS / 'magic/test/icons'; out.mkdir(parents=True, exist_ok=True)
        for f in sorted((build.MODS / 'magic/assets/hogwarts_saga/items').glob('*.json')):
            n = f.stem; m = {'bouquet': 'bouquet_0', 'school_robe': 'school_robe_none', 'dress_robe': 'dress_robe_none'}.get(n, n)
            if 'elements' in model('hogwarts_saga:item/' + m) and n != 'bench_wand': shot('hogwarts_saga:item/' + m, 'gui', 64, bg=False).save(out / f'{n}.png', optimize=True)
        print(len(list(out.glob('*.png'))), 'icons'); return
    out = Path(a[0]); grid(GROUPS, 210, 14, 'Hogwarts Saga: every item is a solid model', hero=('Chocolate Frog', 860, [(t, shot('hogwarts_saga:item/' + n, 'big', 760)) for t, n in (('In its five-sided box', 'chocolate_frog'), ('Out of the box', 'frog_leap'), ('It leaps away', 'frog_hop_2'), ('', 'frog_hop_4'))])).save(out / 'items-3d.png', optimize=True); print('items-3d.png'); slots(out / 'items-inventory-size.png'); print('items-inventory-size.png')
    T = ['robe_trim_body_2', 'robe_trim_sleeve_right_2', 'robe_trim_sleeve_left_2', 'robe_hem_skirt_right', 'robe_hem_skirt_left']; W = [] if not OWN else [('School robe, Gryffindor', worn('school_robe', '_gryffindor', 300)), ('Hufflepuff, walking', worn('school_robe', '_hufflepuff', 300, step=28)), ('Ravenclaw, gem trim, gold hem', worn('school_robe', '_ravenclaw', 300, step=16, extra=T)), ('From behind', worn('school_robe', '_slytherin', 300, yaw=150)), ('Dress robe, Ravenclaw', worn('dress_robe', '_ravenclaw', 300)), ('Dress robe, from behind', worn('dress_robe', '_slytherin', 300, yaw=-145, step=18)), ('Dragonhide coat', worn('dragonhide', '', 300, step=18)), ('Dragonhide coat, from behind', worn('dragonhide', '', 300, yaw=145))]
    hand = lambda n, m: shot('hogwarts_saga:item/' + n, m, 300 if m != 'first' else 220); V = [(title(n) + ', first person', hand(n, 'first')) for n in ('chocolate_frog', 'butterbeer', 'marauders_map', 'sketchbook', 'basilisk_fang', 'wand_core_phoenix_feather', 'time_turner')]; X = [(t, hand(n, m)) for t, n, m in (('In the hand', 'butterbeer', 'third'), ('In the hand', 'acceptance_letter', 'third'), ('In the hand', 'school_robe_gryffindor', 'third'), ('In a frame', 'frog_card', 'fixed'), ('In a frame', 'marauders_map', 'fixed'), ('Dropped', 'chocolate_frog', 'ground'), ('', 'chocolate_frog_hop_1', 'ground'), ('', 'chocolate_frog_hop_3', 'ground')) if 'hogwarts_saga:item/' + n in files()]
    grid(there([(t, ' '.join('lesson/' + n for n in g.split())) for t, g in LESSON]), 210, 11, 'Hogwarts Saga: ' + ('clothes on the body, ' if W else '') + 'things in the hand, things of the lessons', extra=[*([('Worn', 380, W)] if W else []), ('In the hand, first person', 300, V), ('Hand, frame, ground', 380, X)]).save(out / 'items-3d-worn-and-lessons.png', optimize=True); print('items-3d-worn-and-lessons.png')
if __name__ == '__main__': main(sys.argv[1:])
