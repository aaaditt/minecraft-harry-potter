#!/usr/bin/env python3
"""Draws the small pixel signs of the UI: seal, lines, needle, pins, ticks, tooltip, mirror mark. Panels, buttons and ribbons come from ornaments.py. Needs Pillow. The output is committed, so players and the build do not need this.
Run: python modules/guide/gen/sprites.py"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

MOD = Path(__file__).resolve().parent.parent; OUT = MOD / 'assets/hogwarts_saga/textures/gui/sprites/ui'
h = lambda s, a=255: (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)
PARCH, SHADE, DEEP, INK, FADED, WAX, GOLD, GOLD_L = h('E9DBB8'), h('CDB98C'), h('A98F5F'), h('2E2118'), h('6B5540'), h('8E2F2A'), h('B98B3E'), h('E8C878')
SILVER, SILVER_L, SILVER_D, NIGHT = h('6E6B78'), h('A9A7B4'), h('3A3844'), h('1B1822')
CLEAR = (0, 0, 0, 0)

def new(w, hh, c=CLEAR): return Image.new('RGBA', (w, hh), c)
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def save(name, im, nine=None, stretch=False):
    OUT.mkdir(parents=True, exist_ok=True); im.save(OUT / f'{name}.png', optimize=True)
    meta = OUT / f'{name}.png.mcmeta'
    if nine: meta.write_text(json.dumps({'gui': {'scaling': {'type': 'nine_slice', 'width': im.width, 'height': im.height, 'border': nine, **({'stretch_inner': True} if stretch else {})}}}) + '\n')
    elif meta.exists(): meta.unlink()

def buttons():
    im = new(16, 16, h('17131A', 236)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 15, 15), outline=GOLD); d.rectangle((1, 1, 14, 14), outline=h('17131A', 236)); save('tooltip', im, 4)
    im = new(6, 16, FADED); ImageDraw.Draw(im).rectangle((1, 1, 4, 14), fill=GOLD); save('scrollbar', im, 2)

def supersample(w, hh, draw, k=4):
    im = new(w * k, hh * k); draw(ImageDraw.Draw(im), k, im); return im.resize((w, hh), Image.LANCZOS)

def small():
    def seal(d, k, im):
        r = random.Random(3); pts = []
        for i in range(24):
            a = i / 24 * math.tau; q = (11 + r.uniform(-0.9, 0.7)) * k; pts.append((12 * k + math.cos(a) * q, 12 * k + math.sin(a) * q))
        d.polygon(pts, fill=WAX); d.ellipse((4.5 * k, 4.5 * k, 19.5 * k, 19.5 * k), outline=h('5E1A17'), width=k); d.arc((3 * k, 3 * k, 21 * k, 21 * k), 190, 280, fill=h('C2605A'), width=k)
    save('seal', supersample(24, 24, seal))
    im = new(96, 7); d = ImageDraw.Draw(im)
    for x in range(96):
        a = 1 - abs(x - 47.5) / 48; im.putpixel((x, 3), (*FADED[:3], round(255 * min(1, a * 1.8))))
    for i in range(4): d.line((44 + i, 3 - i, 51 - i, 3 - i), fill=INK) if i < 4 else None; d.line((44 + i, 3 + i, 51 - i, 3 + i), fill=INK)
    d.rectangle((47, 2, 48, 4), fill=PARCH); save('divider', im)
    im = new(128, 3)
    for x in range(128):
        a = min(1, (1 - abs(x - 63.5) / 64) * 2.2)
        for y, c, q in ((0, GOLD_L, .35), (1, GOLD_L, 1), (2, GOLD, .45)): im.putpixel((x, y), (*c[:3], round(255 * a * q)))
    save('goldline', im)
    art = {
     'needle': ('....a....', '...aba...', '...aba...', '..abbba..', '..abbba..', '.abbcbba.', '.abc.cba.', 'abc...cba', 'aa.....aa'),
     'tick': ('.......a', '......aa', '.....aa.', 'a...aa..', 'aa.aa...', '.aaa....', '..a.....', '........'),
     'box': ('.aaaaaa.', 'a......a', 'a......a', 'a......a', 'a......a', 'a......a', 'a......a', '.aaaaaa.'),
     'up': ('...a...', '..aaa..', '.aaaaa.', '...a...', '...a...', '...a...'), 'down': ('...a...', '...a...', '...a...', '.aaaaa.', '..aaa..', '...a...'),
     'quill': ('.......aa.', '.....aabba', '....abbbba', '...abbcba.', '..abbcbba.', '..abcbba..', '.acbbaa...', '.ca.......', 'c.........', 'c.........'),
     'pin': ('....a....', '...aba...', '..abcba..', '.abcccba.', 'abcccccba', '.abcccba.', '..abcba..', '...aba...', '....a....'),
     'ping': ('aaaaaaaaa', 'a.......a', 'a.......a', 'a.......a', 'a.......a', 'aaaa.aaaa', '...a.a...', '....a....', '.........'),
     'here': ('.aaaaa.', 'abbbbba', 'abcccba', 'abcccba', 'abbbbba', '.abbba.', '..aba..', '...a...'),
     'place': ('.aaa.', 'abbba', 'abbba', 'abbba', '.aaa.'),
     'lock': ('..aaaa..', '.a....a.', '.a....a.', 'aaaaaaaa', 'abbbbbba', 'abbaabba', 'abbbbbba', 'aaaaaaaa'),
     'dot': ('.aa.', 'aaaa', 'aaaa', '.aa.')}
    pal = {'needle': (h('3A2408'), GOLD_L, GOLD), 'tick': (h('FFFFFF'),) * 3, 'box': (h('FFFFFF'),) * 3, 'up': (h('FFFFFF'),) * 3, 'down': (h('FFFFFF'),) * 3, 'quill': (h('4A3B2A'), h('F3E9D2'), h('C9A24A')),
           'pin': (h('3A2408'), h('FFF3C8'), GOLD_L), 'ping': (h('FFFFFF'),) * 3, 'here': (INK, h('F3E9D2'), WAX), 'place': (INK, GOLD_L, GOLD), 'lock': (FADED, SHADE, SHADE), 'dot': (h('FFFFFF'),) * 3}
    for n, rows in art.items():
        im = new(len(rows[0]), len(rows))
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != '.': im.putpixel((x, y), pal[n]['abc'.index(c)])
        save(n, im)

CRACKS = [  # six strokes on a disc of radius 1. Together they are nearly a skull with a snake: one stroke is missing, the jaw.
    [(-.95, -.28), (-.62, -.40), (-.50, -.62), (-.18, -.74), (.02, -.98)],
    [(.02, -.74), (.34, -.70), (.58, -.46), (.60, -.14), (.92, .02)],
    [(-.50, -.62), (-.60, -.30), (-.52, .02), (-.30, .16), (-.26, .36)],
    [(.60, -.14), (.44, .10), (.26, .20), (.24, .40), (.40, .66), (.30, .95)],
    [(-.36, -.22), (-.20, -.34), (-.08, -.18), (-.22, -.06), (-.36, -.22), (-.44, -.24)],
    [(.10, -.18), (.24, -.34), (.38, -.20), (.24, -.06), (.10, -.18), (.02, .06), (-.06, .16)]]
def mirror():
    for size, name, w in ((32, 'mark', .75),):
        for i, line in enumerate(CRACKS, 1):
            def one(d, k, im, line=line):
                r = random.Random(i); c = size / 2 * k; q = (size / 2 - (4 if size > 50 else 1)) * k; pts = [(c + x * q, c + y * q) for x, y in line]; fine = [pts[0]]
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    n = 4 if size > 50 else 1
                    for s in range(1, n + 1):
                        j = (0 if s == n else r.uniform(-1.6, 1.6) * k * size / 100); fine.append((x0 + (x1 - x0) * s / n + j, y0 + (y1 - y0) * s / n - j))
                if size > 50: d.line([(x + k, y + k) for x, y in fine], fill=(8, 6, 12, 230), width=int(2 * k), joint='curve')
                d.line(fine, fill=h('D8D4E6'), width=max(1, int(1.3 * w * k * (1 if size > 50 else 1.2))), joint='curve')
            save(f'{name}_{i}', supersample(size, size, one))
    def ring(d, k, im): d.ellipse((k // 2, k // 2, 32 * k - k // 2, 32 * k - k // 2), fill=h('15121C', 210), outline=SILVER_L, width=int(1.4 * k))
    save('mark_0', supersample(32, 32, ring))

if __name__ == '__main__':
    buttons(); small(); mirror()
    print(len(list(OUT.glob('*.png'))), 'sprites,', round(sum(f.stat().st_size for f in OUT.glob('*.png')) / 1024), 'KB')
