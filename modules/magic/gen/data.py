#!/usr/bin/env python3
"""Loot tables of our blocks and the block tags. Recipes and advancements come from guide (design/)."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / 'data'
def write(p, d): f = D / f'{p}.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(d, indent=1) + '\n', 'utf-8')
# 26.3: "modifier" and "condition" with "type"; the older names are ignored without a word
def drops(block, item=None, modifier=()): write(f'hogwarts_saga/loot_table/blocks/{block}', {'type': 'minecraft:block', 'pools': [{'condition': {'type': 'minecraft:survives_explosion'}, 'entries': [{'type': 'minecraft:item', **({'modifier': list(modifier)} if modifier else {}), 'name': item or 'hogwarts_saga:' + block}], 'rolls': 1}], 'random_sequence': f'hogwarts_saga:blocks/{block}'})
def main():
    house = [{'type': 'minecraft:copy_state', 'block': 'hogwarts_saga:house_cup', 'properties': ['house']}, *[{'type': 'minecraft:set_custom_model_data', 'condition': {'type': 'minecraft:match_block', 'blocks': 'hogwarts_saga:house_cup', 'state': {'house': str(i)}}, 'floats': {'mode': 'replace_all', 'values': [i]}} for i in range(1, 5)]]
    drops('house_cup', modifier=house); [drops(b) for b in ('wandmakers_bench', 'quidditch_crate', 'owl_post_box')]; drops('dark_lantern', 'minecraft:lantern')
    write('minecraft/tags/block/mineable/axe', {'values': ['hogwarts_saga:' + b for b in ('wandmakers_bench', 'quidditch_crate', 'owl_post_box')]}); write('minecraft/tags/block/mineable/pickaxe', {'values': ['hogwarts_saga:house_cup', 'hogwarts_saga:dark_lantern']})
    glass = ['glass', 'glass_pane'] + [c + s for c in 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split() for s in ('_stained_glass', '_stained_glass_pane')]
    write('hogwarts_saga/tags/block/fragile', {'values': ['minecraft:' + b for b in (*glass, 'cobweb', 'decorated_pot', 'ice', 'frosted_ice', 'melon', 'pumpkin', 'carved_pumpkin', 'dead_bush', 'pointed_dripstone', 'chorus_flower')]}); print('data: written')
if __name__ == '__main__': main()
