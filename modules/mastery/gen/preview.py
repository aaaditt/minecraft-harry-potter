#!/usr/bin/env python3
"""A contact sheet of every item and lesson model: python preview.py FILE.png. Scenes, bodies and movement: test/java/dev/saga/mastery/client/ScenePics.java."""
import sys
import numpy as np
from PIL import Image, ImageDraw
import gui
def main(out, size=96, cols=12):
    names = sorted(p.stem for p in (gui.A / 'models/item').rglob('*.json')); im = Image.new('RGB', (cols * (size + 4), -(-len(names) // cols) * (size + 14)), (96, 100, 96)); d = ImageDraw.Draw(im)
    for i, n in enumerate(names): x, y = i % cols * (size + 4), i // cols * (size + 14); q = Image.fromarray(np.clip(gui.photo(n, size), 0, 255).astype(np.uint8)); im.paste(q, (x, y), q); d.text((x + 2, y + size + 2), n, fill=(240, 240, 230))
    im.save(out); print(len(names), 'models')
if __name__ == '__main__': main(sys.argv[1])
