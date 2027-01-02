#!/usr/bin/env python3
"""Draws every picture of the classes: item models and textures (items3d, props3d), the sprites of the skill screen (gui). All original. Needs Pillow. preview.py shows them."""
import json, shutil
from pathlib import Path
import gui, items3d, props3d
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'
def write(name, data): p = A / f'{name}.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(data, separators=(',', ':')) + '\n', 'utf-8')

# ================================================================ items: the shapes are sculpted in items3d.py and props3d.py
def items():
    shutil.rmtree(A / 'items', ignore_errors=True); shutil.rmtree(A / 'models/item', ignore_errors=True)
    for n in items3d.main() + props3d.main():
        tint = '"tintindex"' in (A / f'models/item/{n}.json').read_text()
        write(f'items/{n}', {'model': {'type': 'minecraft:model', 'model': 'hogwarts_saga:item/' + n, **({'tints': [{'type': 'minecraft:dye', 'default': -1}]} if tint else {})}})

if __name__ == '__main__':
    for x in ('items', 'models', 'textures'): shutil.rmtree(A / x, ignore_errors=True)
    items(); gui.main(); print(sum(1 for _ in A.rglob('*.*')), 'files')
