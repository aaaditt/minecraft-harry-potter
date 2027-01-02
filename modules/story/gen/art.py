#!/usr/bin/env python3
"""Writes the item definitions of the story and calls the sculptors: props3d.py (things in scenes, the egg, the frame) and items3d.py (keepsakes). All original. itemview.py shows the results."""
import json, shutil
from pathlib import Path
import items3d, props3d
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; REF = 'hogwarts_saga:item/'
def write(name, data): p = A / f'{name}.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(data, separators=(',', ':')) + '\n', 'utf-8', newline='\n')
def model(m, **more): return {'type': 'minecraft:model', 'model': REF + m, **more}
def main():
    for x in ('items', 'models', 'blockstates', 'textures/item'): shutil.rmtree(A / x, ignore_errors=True)
    props = props3d.main()
    for n in props: write('items/story/' + n, {'model': model('story/' + n, **({'tints': [{'type': 'minecraft:dye', 'default': -1}]} if n == 'bottle' else {}))})
    keep = [n for n in items3d.main() if not n.startswith('mirror_shard')]
    for n in keep: write('items/' + n, {'model': model(n)})
    # open while it sings: as long as it cannot be used again
    write('items/golden_egg', {'model': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:cooldown', 'entries': [{'threshold': .02, 'model': model('golden_egg_open')}], 'fallback': model('golden_egg')}})
    write('items/mirror_shard', {'model': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': 0, 'entries': [{'threshold': i, 'model': model(f'mirror_shard_{i}')} for i in range(1, 8)], 'fallback': model('mirror_shard_0')}})
    write('items/mirror_frame', {'model': {'type': 'minecraft:model', 'model': 'hogwarts_saga:block/mirror_frame'}})
    write('blockstates/mirror_frame', {'variants': {f'facing={d}': {'model': 'hogwarts_saga:block/mirror_frame', **({'y': y} if y else {})} for d, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270))}})
    l = A.parent.parent / 'data/hogwarts_saga/loot_table/blocks/mirror_frame.json'; l.parent.mkdir(parents=True, exist_ok=True)
    l.write_text(json.dumps({'type': 'minecraft:block', 'pools': [{'condition': {'type': 'minecraft:survives_explosion'}, 'entries': [{'type': 'minecraft:item', 'name': 'hogwarts_saga:mirror_frame'}], 'rolls': 1}]}) + '\n', 'utf-8', newline='\n')
    print(len(props), 'props', len(keep) + 3, 'keepsakes')
if __name__ == '__main__': main()
