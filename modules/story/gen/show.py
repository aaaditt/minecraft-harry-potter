#!/usr/bin/env python3
"""Pictures of the figures exactly as the game's model classes build and pose them (test/FigureCheck writes FACES.bin). Needs numba.
python show.py FACES.bin OUT.png [--cols n] [--outline] [--yaw degrees] [--px n] [--names 0] [--top blocks] [--face] person[:pose] ..   or only --cast / --outlines for the two large pictures   poses: stand sit kneel lie wand afraid stone fold dance fly walk talk aim far"""
import json, math, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo
PITCH = float(os.environ.get('SHOW_PITCH', 5))                                        # degrees the camera looks down
MODULES = Path(__file__).resolve().parents[2]
def faces(path):
    b = Path(path).read_bytes(); p, out = 0, {}
    def word():
        nonlocal p; n = struct.unpack_from('>H', b, p)[0]; s = b[p + 2:p + 2 + n].decode(); p += 2 + n; return s
    while k := word(): skin = word(); n = struct.unpack_from('>i', b, p)[0]; p += 4; out[k] = (skin, np.frombuffer(b, '>f4', n * 24, p).reshape(n, 4, 6).astype(float)); p += n * 96
    return out
@lru_cache(None)
def skin(path): return Image.open(next(f for f in (m / 'assets/hogwarts_saga' / path for m in [MODULES / 'story', *MODULES.iterdir()]) if f.exists())).convert('RGBA')
def shot(a):
    """One figure, standing on the lower edge; every picture has the same scale: px pixels to a block, drawn twice as large and reduced."""
    path, q, yaw, px, wide, tall, outline, face = a; im = skin(path); W, H = int(wide * px) * 2, int(tall * px) * 2; w, h = im.size; Q = [(np.stack([f[:, 0], 1.5 - f[:, 1], -f[:, 2]], 1), f[:, 3:5] * [w, h]) for f in q]; pitch = PITCH; d = 26.; y0 = face if face else 0
    at = np.array((0, y0 + (tall / 2 - .12) , 0)); A, B = math.radians(yaw), math.radians(pitch); cam = at + d * np.array([math.sin(A) * math.cos(B), math.sin(B), math.cos(A) * math.cos(B)]); glow = np.zeros((h, w, 4)); fov = math.degrees(2 * math.atan(tall / 2 / d))
    lit = [f[0, 5] > 0 for f in q]; z, c = geo.draw(Q, im, cam, 180 - yaw, pitch, fov, (W, H), light=1.32)
    if any(lit): z2, c2 = geo.draw([x for x, l in zip(Q, lit) if l], im, cam, 180 - yaw, pitch, fov, (W, H), light=2.2); on = z2 <= z + 1e-6; c[on] = c2[on]
    on = z < 1e8; rgb = np.zeros((H, W, 3)) if outline else np.clip(c, 0, 1); al = on.astype(float); r = lambda x: x.reshape(H // 2, 2, W // 2, 2, -1).mean((1, 3)); al2 = r(al[..., None]); col = r(rgb * al[..., None]) / np.maximum(al2, 1e-6); return Image.fromarray((np.concatenate([col, al2], 2) * 255).round().astype(np.uint8), 'RGBA')
def font(n):
    try: return ImageFont.truetype('segoeui.ttf', n)
    except OSError: return ImageFont.load_default()
def sheet(d, who, cols=8, yaw=28, px=150, wide=1.7, tall=3.1, outline=False, names=None, bg=((112, 122, 140), (66, 72, 86)), face=False, title=None):
    B = json.loads((MODULES / 'story/assets/hogwarts_saga/story/body.json').read_text('utf-8'))['people']; who = [w if ':' in w else w + ':stand' for w in who]; js = []
    for w in who:
        p, q = d[w]; top = 1.5 - q[:, :, 1].min(); js.append((p, q, yaw, px, wide, tall, outline, max(.001, (B[w.split(':')[0]].get('chin', 21) * B[w.split(':')[0]].get('scale', 1)) / 16 - tall * .2) if face else 0))
    with ProcessPoolExecutor(2) as ex: pics = list(ex.map(shot, js))
    w, h = int(wide * px), int(tall * px); lab = 30 if names is not False else 8; rows = math.ceil(len(who) / cols); head = 46 if title else 0; W, H = cols * w, rows * (h + lab) + head; g = np.linspace(0, 1, H)[:, None, None]; im = Image.fromarray(np.broadcast_to(np.array(bg[0]) * (1 - g) + np.array(bg[1]) * g, (H, W, 3)).astype(np.uint8)).copy() if not outline else Image.new('RGB', (W, H), (236, 232, 222)); t = ImageDraw.Draw(im)
    if title: t.text((16, 8), title, fill=(30, 30, 30) if outline else (255, 246, 220), font=font(24))
    for i, p in enumerate(pics):
        x, y = i % cols * w, head + i // cols * (h + lab)
        if not outline and not face: s = Image.new('L', (w, h + lab), 0); ImageDraw.Draw(s).ellipse((w * .2, h - .27 * px, w * .8, h - .02 * px), fill=70); im.paste((20, 22, 28), (x, y), s)
        im.paste(p, (x, y), p)
        if names is not False: n = (names or {}).get(who[i], who[i].replace(':stand', '').replace(':', ', ').replace('_', ' ')); t.text((x + w / 2, y + h + 12), n, fill=(40, 40, 44) if outline else (240, 240, 244), font=font(17), anchor='mm')
    return im
def rows(d, groups, yaw=28, px=130, tall=3.75, outline=False, names=None, title=None, note=None, width=2400, bg=((118, 128, 146), (62, 68, 82)), small=17):
    """Everybody on lines of their own width, all to one scale. groups: lists of persons, each starts a new line."""
    A, js, at, y, lab = math.radians(yaw), [], [], 58 if title else 8, 34; line = []
    def flush():
        nonlocal line, y
        if not line: return
        h = max(v[2] for v in line); free = (width - sum(v[1] for v in line)) / (len(line) + 1); x = free
        for w, wd, ht in line: at.append((w, int(x), y + h - ht, wd, ht)); x += wd + free
        y += h + lab; line = []
    for g in groups:
        for w in g:
            w = w if ':' in w else w + ':stand'; q = d[w][1]; e = max(np.abs(q[:, :, 0] * math.cos(A) + k * q[:, :, 2] * math.sin(A)).max() for k in (-1, 1)); wd = int(max(1.05, 2.12 * e + .16) * px); ht = int((1.5 - q[:, :, 1].min() + .34) * px)
            if sum(v[1] for v in line) + wd > width: flush()
            line.append((w, wd, ht))
        flush()
    js = [(*d[w], yaw, px, wd / px + 1e-6, ht / px + 1e-6, outline, 0) for w, _, _, wd, ht in at]
    with ProcessPoolExecutor(2) as ex: pics = list(ex.map(shot, js))
    H = y + 8; g = np.linspace(0, 1, H)[:, None, None]; im = Image.new('RGB', (width, H), (238, 234, 224)) if outline else Image.fromarray(np.broadcast_to(np.array(bg[0]) * (1 - g) + np.array(bg[1]) * g, (H, width, 3)).astype(np.uint8)).copy(); t = ImageDraw.Draw(im); ink = (44, 44, 50) if outline else (242, 242, 246)
    if title: t.text((24, 12), title, fill=ink, font=font(28)); note and t.text((width - 24, 22), note, fill=ink, font=font(18), anchor='ra')
    for (w, x, y0, wd, ht), p in zip(at, pics):
        if not outline and 'lie' not in w: s = Image.new('L', (wd, ht + 10), 0); r = min(wd * .36, .6 * px); ImageDraw.Draw(s).ellipse((wd / 2 - r, ht - .24 * px, wd / 2 + r, ht + .02 * px), fill=80); im.paste((20, 22, 28), (x, y0), s)
        im.paste(p, (x, y0), p); t.text((x + wd / 2, y0 + ht + 14), (names or {}).get(w.split(':')[0], w.split(':')[0].replace('_', ' ')), fill=ink, font=font(small), anchor='mm')
    return im
MAIN = [['dumbledore', 'mcgonagall', 'snape', 'hagrid', 'flitwick', 'sprout', 'umbridge', 'lupin'], ['student_1', 'luna', 'neville', 'fred', 'george', 'lee', 'ollivander', 'filch', 'hooch', 'sinistra', 'pomfrey'], ['ottilie', 'caspian', 'bram', 'imogen', 'crane', 'lucan', 'toby', 'pim', 'rosmerta', 'flume', 'aberforth', 'clerk'], ['stationmaster', 'trolley', 'gladrags', 'wendeline', 'villager_a', 'villager_b', 'villager_c', 'villager_d', 'cadmus', 'ghost_snape', 'shade', 'hat', 'niffler'], ['student_2', 'student_3', 'student_4', 'student_5', 'student_6', 'student_7', 'student_8', 'student_9', 'student_10', 'student_11', 'student_12', 'firstyear', 'sleeper']]
def names(): import json as j; P = j.loads((MODULES / 'story/data/hogwarts_saga/story/people.json').read_text('utf-8')); n = {k: v['name'] for k, v in P.items()}; n.update(clerk='Goblin clerk', student_1='A student', **{f'student_{i}': f'Student {i}' for i in range(2, 13)}); return n
def main():
    a = sys.argv[1:]; d = faces(a.pop(0)); out = a.pop(0); o = {}
    if a and a[0] == '--cast': rows(d, MAIN, title='The people of Hogwarts Saga', note='all to one scale, posed by the game\'s own model classes', names=names()).save(out); return print(out)
    if a and a[0] == '--outlines': rows(d, MAIN[:3], outline=True, title='The same people as outlines', note='all to one scale', names=names()).save(out); return print(out)
    for k, f in (('cols', int), ('yaw', float), ('px', int), ('wide', float), ('top', float)):
        if '--' + k in a: i = a.index('--' + k); o['tall' if k == 'top' else k] = f(a[i + 1]); del a[i:i + 2]
    for k in ('outline', 'face'):
        if '--' + k in a: a.remove('--' + k); o[k] = True
    im = sheet(d, a or [k for k in d if k.endswith(':stand')], **o); im.save(out); print(out, im.size)
if __name__ == '__main__': main()
