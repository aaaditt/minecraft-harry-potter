"""python sheet.py DUMP DIR name ... : the named views, joined into DIR/sheet.png"""
import sys, view
from PIL import Image
d, o, n = sys.argv[1], sys.argv[2], sys.argv[3:]; ims = []
for q in n: view.see(d, f'{o}/{q}.png', *view.VIEWS[q]); ims.append(Image.open(f'{o}/{q}.png').resize((860, 502)))
s = Image.new('RGB', (1720, 502 * ((len(n) + 1) // 2)))
for i, m in enumerate(ims): s.paste(m, (i % 2 * 860, i // 2 * 502))
s.save(f'{o}/sheet.png')
