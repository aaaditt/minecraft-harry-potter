"""Contact sheet of all props through the preview renderer. python props_gallery.py out.png id[:variant] ... (or 'all')"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import kit, render
def special(n):
    i, _, v = n.partition(':')
    if i == 'portrait': return [(i, f'picture={v},pose=ahead', 0, 0)]
    if i == 'door': return [(('house_door'), f'house={v},open=false,part={q}', 1 - q % 3, q // 3) for q in range(12)]
    if i == 'candle': return [('floating_candle', f'!length={v}', 0, 0)]
    if i == 'great': return [(f'great_banner_{v}', f'variant={k}', 0, 3 - 3 * k) for k in (0, 1)]
def sheet(out, names, cell=300, cols=6, yaw=205):
    T = json.loads((kit.HERE / 'props.json').read_text('utf-8')); L = []
    for n in names:
        if special(n): L.append((n, special(n))); continue
        i, _, v = n.partition(':'); vs = [int(v)] if v else range(T[i]['n']) if i in T else [None]; L += [(i, k) for k in vs]
    A = np.zeros((len(L) * 8 + 8, 16, 24), np.uint16); st = ['void', 'air', 'smooth_stone', 'light[level=13,waterlogged=false]']
    for k, (i, v) in enumerate(L):
        x = k * 8 + 4; A[x - 3:x + 5, 3, :] = 2; A[x, 13, 3] = 3; A[x - 3, 12, 6] = 3
        if isinstance(v, list):
            for b, p, dx, dy in v: st.append(f'hogwarts_saga:{b}[' + (p[1:] if p[0] == '!' else 'facing=north,' + p) + ']'); A[x + dx, 4 + dy + (0 if i[:2] in ('do', 'gr') else 1), 10] = len(st) - 1
            continue
        s = f'hogwarts_saga:{i}[facing=north' + (f',variant={v}' if v is not None and T.get(i, {}).get('n', 1) > 1 else '') + ']'; st.append(s); A[x, 5 if i.startswith(('bed_', 'iron_bed', 'window_c', 'robe')) else 4, 10] = len(st) - 1
    np.savez(kit.HERE / '_g.npz', A=A, states=np.array(st), marks='{}'); render.X0, render.Y0, render.Z0 = 0, 70, 0; s = render.Scene(kit.HERE / '_g.npz'); (kit.HERE / '_g.npz').unlink(); im = Image.new('RGB', (cols * cell, (len(L) + cols - 1) // cols * cell))
    for k, (i, v) in enumerate(L):
        x = k * 8 + 4.5; t = Image.fromarray(np.array(s.shoot((x - 2.2, 76.6, 4.6) if i[:2] in ('do', 'gr') and isinstance(v, list) else (x - 1.15, 76.35, 7.6), 335, 12 if i[:2] in ('do', 'gr') and isinstance(v, list) else 25, fov=52, size=(cell, cell), mode='cut'))); ImageDraw.Draw(t).text((4, 3), i if isinstance(v, list) else f'{i}:{v}', fill='black'); im.paste(t, (k % cols * cell, k // cols * cell))
    im.save(out)
if __name__ == '__main__': sheet(sys.argv[1], sys.argv[2:] if sys.argv[2:] != ['all'] else list(json.loads((kit.HERE / 'props.json').read_text('utf-8'))))
