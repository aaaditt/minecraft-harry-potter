#!/usr/bin/env python3
"""python sheet.py OUT.png mode[,mode] size cols model ...   model: item/<name> or block/<name>"""
import sys; sys.dont_write_bytecode = True
from itemview import *
out, modes, size, cols, *ns = sys.argv[1:]; size, cols = int(size), int(cols); t = [(n, m, shot('hogwarts_saga:' + n, m, size)) for n in ns for m in modes.split(',')]
w = max(i.width for *_, i in t) + 4; im = Image.new('RGB', (cols * w, -(-len(t) // cols) * (size + 20)), (28, 30, 38)); d = ImageDraw.Draw(im)
for i, (n, m, p) in enumerate(t): x, y = i % cols * w, i // cols * (size + 20); im.paste(p.convert('RGB'), (x + 2, y + 2)); d.text((x + 5, y + size + 1), n.split('/')[1] + ' ' + m, fill=(232, 224, 206), font=FONT(12))
im.save(out); print(im.size)
