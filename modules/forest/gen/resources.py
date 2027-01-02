"""Writes the texts, loot, damage type, tags and docs-data.json of the forest module."""
import json, re
from world import MODULE
D, A = MODULE / 'data/hogwarts_saga', MODULE / 'assets/hogwarts_saga'
S = 'hogwarts_saga:'
def write(p, o): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, indent=1, ensure_ascii=False) + '\n', 'utf-8', newline='\n')

BLOCKS = {'pale_mushroom': ('Pale Mushroom', 13, 'Marks the safe path, every 7 to 10 blocks'), 'moon_bloom': ('Moon Bloom', 7, 'Silver flower of the glade and the pool'), 'gloom_fern': ('Gloom Fern', 4, 'Glows a little where nothing else does'),
          'lantern_moss': ('Lantern Moss', 9, 'Hangs from branches; the last piece carries the light'), 'burnt_rune': ('Burnt Rune', 4, 'Six signs; a trail of them leads to the hermit'), 'web_lamp': ('Webbed Lamp', 11, 'Something in a cocoon still glows'),
          'bracken': ('Bracken', 0, 'Arched fronds, green or dry; grows all over the forest'), 'root_tangle': ('Root Tangle', 0, 'Roots that come up and dive back into the soil'), 'shelf_fungus': ('Shelf Fungus', 0, 'Grows on old trunks'),
          'broken_broom': ('Broken Broom', 0, 'What the willow leaves of a broom'), 'egg_sac': ('Egg Sac', 3, 'Spider eggs, whole or torn open'), 'cocoon': ('Cocoon', 0, 'Something wrapped in silk: a person, or a deer'), 'old_bones': ('Old Bones', 0, 'Ribs, a back, a long horned skull'),
          'giant_marble': ("Giant's Marble", 0, 'A giant plays with these'), 'hermit_scraps': ("Hermit's Scraps", 12, 'Pages, drawings, a bed, and a candle in a jar; only the candle shines'), 'forest_trace': ('Forest Trace', 0, 'Hoof prints, claw marks and other signs'),
          'star_line': ('Star Inlay', 5, 'Floor of the centaur circle; shines once the circle is solved'), 'moonbeam': ('Moonbeam', 13, 'Moonlight that reaches the ground; cannot be touched'),
          'star_stone': ('Star Stone', 9, 'Right-click to turn it through four signs'), 'willow_knot': ('Willow Knot', 7, 'Press it and the Whomping Willow stands still for 20 seconds'), 'unseen_bridge': ('Unseen Bridge', 0, 'Seen only in the water below it')}
NO_ITEM = ('willow_knot', 'unseen_bridge', 'star_line', 'moonbeam')
NOTES = {1: ["A mirror, broken in two. One half is drawn again and again.", "Under it, in capitals: DO NOT ANSWER IT.", "It asked me about my day. Nobody else did.", "I live out here now. The trees do not ask."],
         2: ["We were eleven. He gave me one half and kept the other.", "He said that friends should never be out of reach.", "I told him everything. One day the headmaster knew it too.", "I have the other half still. It is warm at night."],
         3: ["The last page is new. The ink is hardly dry.", "It went quiet tonight. For the first time I slept.", "Whoever you are, you did not keep it for yourself.", "I think I shall go and look at the lake."]}
CAR = {'hungry': 'It coughs. The tank is as dry as a bone. It might take anything that burns.', 'fed': 'The headlights blink, and then they look at you.', 'rescue': 'Two headlights come down through the webs. Get in!'}
SOUND = {'willow_groan': 'Whomping Willow groans', 'willow_creak': 'A branch creaks', 'willow_whoosh': 'A branch whips past', 'willow_slam': 'A branch hits the ground', 'willow_rumble': 'Roots tremble', 'willow_knot': 'The knot gives way',
         'star_turn': 'Stone turns', 'star_solve': 'Stars answer', 'car_cough': 'Car coughs', 'car_engine': 'Engine starts', 'car_horn': 'Car hoots'}
LOOT = {'forest_feed': ('Feed barrel in the thestral clearing', [('beef', 1, 3, 6), ('mutton', 1, 3, 6), ('bone', 1, 4, 4), ('coal', 2, 4, 5), ('leather', 1, 2, 2)]),
        'forest_hermit': ('Barrel in the hermit\'s camp', [('dried_kelp', 2, 5, 5), ('candle', 1, 3, 4), ('paper', 2, 6, 5), ('ink_sac', 1, 2, 3), ('mushroom_stew', 1, 1, 3), ('charcoal', 2, 5, 4)]),
        'forest_oak': ('Barrel in the hollow oak', [('glow_berries', 2, 6, 6), ('sweet_berries', 2, 6, 5), ('honeycomb', 1, 3, 4), ('stick', 3, 8, 4), (S + 'pale_mushroom', 1, 3, 3)]),
        'forest_crypt': ('Barrel in the abbey crypt', [('gold_nugget', 3, 9, 6), ('candle', 1, 4, 5), ('amethyst_shard', 1, 3, 4), ('bone', 1, 4, 5), ('experience_bottle', 1, 3, 2), ('golden_apple', 1, 1, 1)]),
        'forest_watchtower': ('Barrel on top of the watchtower', [('arrow', 4, 12, 6), ('spyglass', 1, 1, 2), ('bread', 1, 4, 5), ('torch', 3, 8, 5), ('map', 1, 1, 2)])}
SECRETS = {'flying_car': ('The Flying Car', 'Feed it anything that burns in a furnace. Its headlights follow you, and it fetches you out of the spiders\' hollow once'), 'centaur_circle': ('The Centaur Circle', 'Turn the three low stones until each shows the sign on the tall stone behind it'),
           'unicorn_glade': ('The Unicorn Glade', 'Walk in. If you ran or rode, go out of sight and come again'), 'thestral_clearing': ('The Thestral Clearing', 'Go there from the night on the Astronomy Tower on'),
           'bowtruckle_tree': ('The Bowtruckle Tree', 'Offer the trunk a stick'), 'webbed_hollow': ('The Webbed Hollow', 'From the search in the library on: follow the webs to the bottom of the hollow'), 'still_pool': ('The Still Pool', 'The water shows a bridge that is not there. Walk on it to the islet'),
           'hermit_camp': ('The Hermit\'s Camp', 'Follow the burnt runes and read the notes on the lectern. They change with the story'), 'giant_nest': ('The Giant\'s Nest', 'Climb the torn trees'), 'hollow_oak': ('The Hollow Oak', 'Shrink, or crawl through the gap between the roots')}
EXTRA = {'abbey': ('The Drowned Abbey', 'Ruins with a crypt below'), 'watchtower': ('The Watchtower', 'A broken tower above the trees'), 'mushroom_ring': ('The Mushroom Ring', 'A ring of pale mushrooms'), 'willow_trunk': ('The Whomping Willow', 'Press the knot at its foot, then go down between the roots')}

def main():
    lang = {'anchor.hogwarts_saga.forest': 'Forbidden Forest', 'anchor.hogwarts_saga.willow': 'Whomping Willow', 'entity.hogwarts_saga.whomping_willow': 'Whomping Willow', 'entity.hogwarts_saga.flying_car': 'Flying Car',
            'death.attack.hogwarts_saga.willow': '%1$s was hit by the Whomping Willow', 'death.attack.hogwarts_saga.willow.player': '%1$s was hit by the Whomping Willow while running from %2$s', 'hogwarts_saga.forest.hermit.name': 'A page in small writing'}
    lang |= {f'block.hogwarts_saga.{b}': n for b, (n, _, _) in BLOCKS.items()} | {f'subtitles.hogwarts_saga.forest.{k}': v for k, v in SOUND.items()} | {f'hogwarts_saga.forest.car.{k}': v for k, v in CAR.items()} | {f'hogwarts_saga.forest.hermit.{p}.{i + 1}': t for p, l in NOTES.items() for i, t in enumerate(l)}
    long = [k for k, v in lang.items() if len(v) > 90]; assert not long, f'longer than 90 letters: {long}'
    write(A / 'lang/en_us.json', lang)
    write(D / 'damage_type/willow.json', {'message_id': 'hogwarts_saga.willow', 'scaling': 'never', 'exhaustion': 0.0})
    for b in BLOCKS:
        if b not in NO_ITEM: write(D / f'loot_table/blocks/{b}.json', {'type': 'minecraft:block', 'pools': [{'condition': {'type': 'minecraft:survives_explosion'}, 'entries': [{'type': 'minecraft:item', 'name': S + b}], 'rolls': 1}]})
    full = lambda n: n if ':' in n else 'minecraft:' + n
    for t, (_, rows) in LOOT.items():
        write(D / f'loot_table/chests/{t}.json', {'type': 'minecraft:chest', 'pools': [{'rolls': {'type': 'minecraft:uniform', 'min': 3, 'max': 5}, 'entries': [{'type': 'minecraft:item', 'name': full(n), 'weight': w, 'modifier': {'type': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': a, 'max': b}}} for n, a, b, w in rows]}]})
    write(MODULE / 'data/minecraft/tags/block/mineable/pickaxe.json', {'values': [S + 'star_stone']})
    # facts for the wiki; numbers come from the code and the map, not from here
    m = json.loads((D / 'saga_map/forest.json').read_text('utf-8')); mark = m['markers']; at = lambda k: (mark[k][0] if isinstance(mark[k][0], list) else mark[k]) if k in mark else None
    src = {p.stem: p.read_text('utf-8') for p in (MODULE / 'java/dev/saga/forest').glob('*.java')}; num = lambda f, r: float(re.search(r, src[f]).group(1))
    def lit(b):
        """The highest light level in the line that registers the block."""
        line = next(x for x in src['ForestBlocks'].splitlines() if re.search(rf'(?:block|prop)\("{b}"', x)); v = re.search(r'\? (\d+) :', line) or re.search(r'(?:plant|prop)\(.*, (\d+)\)', line); return int(v.group(1)) if v else 0
    for b, (_, l, _) in BLOCKS.items(): assert lit(b) == l, f'{b}: light {lit(b)} in the code, {l} here'
    write(MODULE / 'docs-data.json', {'module': 'forest', 'blocks': [{'id': S + b, 'name': n, 'light': l, 'text': t, 'item': b not in NO_ITEM} for b, (n, l, t) in BLOCKS.items()],
        'entities': [{'id': S + 'whomping_willow', 'name': 'Whomping Willow', 'immortal': True, 'damage': num('WhompingWillow', r'source\(DAMAGE\), ([\d.]+)\)'), 'reach': num('Reach', r'LONG = ([\d.]+)'), 'branches': 9, 'warning_ticks': {k.lower(): int(num('Reach', rf'\b{k} = (\d+)')) for k in ('SLAM', 'SWEEP', 'TREMBLE', 'SWAT')}, 'frozen_ticks': int(num('Willow', r'FREEZE = (\d+)')),
                      'avoid': {'slam': 'step aside', 'sweep': 'crouch in a furrow, or be above it', 'tremble': 'jump, or be 7 blocks away', 'swat': 'only for brooms; no damage'}}, {'id': S + 'flying_car', 'name': 'Flying Car', 'food': 'anything a furnace burns', 'awake_ticks': int(num('WildCar', r'awake = (\d+)'))}],
        'locations': [{'id': 'secret.' + k, 'name': n, 'pos': at('secret.' + k), 'how': h} for k, (n, h) in SECRETS.items()] + [{'id': k, 'name': n, 'pos': at('forest.' + k) or at('story.' + k), 'how': h} for k, (n, h) in EXTRA.items()],
        'loot': [{'table': S + 'chests/' + t, 'where': w, 'items': [full(r[0]) for r in rows]} for t, (w, rows) in LOOT.items()],
        'events': ['willow.frozen', 'forest.tunnel'] + ['forest.' + k for k in SECRETS] + [f'forest.hermit_page.{i}' for i in NOTES], 'sounds': [S + 'forest.' + k for k in SOUND], 'map': {'templates': len(m['templates']), 'markers': len(mark)}})
    print(len(lang), 'texts,', len(LOOT), 'chests; places without a marker:', [k for k in SECRETS if not at('secret.' + k)] + [k for k in EXTRA if not (at('forest.' + k) or at('story.' + k))])
if __name__ == '__main__': main()
