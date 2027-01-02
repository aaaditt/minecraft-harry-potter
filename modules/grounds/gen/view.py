"""Pictures of the grounds with the real models.

  python view.py props OUT.png id[:look] ...                  a sheet of props, each on its own plate (a large one with all its parts)
  python view.py map DUMP.npy OUT_DIR name ...                 places from VIEWS, out of a world kept with build_grounds.py --dump
  python view.py see DUMP.npy OUT.png x y z yaw pitch [fov] [day|dusk|night] [reach]
"""
import json, sys, time
import numpy as np
from PIL import Image, ImageDraw
import kit, render
from kit import BIG, PROPS, ROOT

OFFS = {'north': lambda x, z: (x, z), 'east': lambda x, z: (-z, x), 'south': lambda x, z: (-x, -z), 'west': lambda x, z: (z, -x)}
MOVING = {'shop_sign': lambda v: [f'hogwarts_saga:shop_sign_body[facing=@,variant={v}]']}


def rest(states, A):
    """Moving parts are drawn by the game's renderer; here their rest position is laid over the block that carries them."""
    extra = {}
    for i, s in enumerate(states):
        n, p = render.split(s); b = n.split(':')[-1]
        if b in MOVING and n.startswith('hogwarts_saga'): extra[i] = [q.replace('@', p['facing']) for q in MOVING[b](int(p.get('variant', 0)))]
    return extra


def scene(A, states, corner):
    render.X0, render.Y0, render.Z0 = corner; old = render.shape; ex = rest(states, A); by = {states[i]: q for i, q in ex.items()}
    def shape(s): return old(s) + [b for q in by.get(s, ()) for b in old(q)]
    render.shape = shape
    try: return render.Scene(A, states)
    finally: render.shape = old


def props(out, names, size=300, yaw=215, pitch=22, mode='day'):
    tiles = []
    for nm in names:
        b, _, v = nm.partition(':'); v = int(v or 0); parts = BIG[b][v] if b in BIG else [[0, 0, 0, v]]; n = PROPS[b]['n']
        xs = np.array([p[:3] for p in parts]); g = 2 if b in BIG else 2; lo, hi = xs.min(0) - g, xs.max(0) + g + 1; A = np.ones(hi - lo, np.int32); st = ['void', 'air', 'smooth_stone']
        f = -lo[1] - 1
        if f >= 0 and not any(b.startswith(q) for q in ('shop_sign', 'icicles', 'hoop')): A[:, :f + 1] = 2
        for dx, dy, dz, k in parts:
            st.append(f'hogwarts_saga:{b}[facing=north' + (',lit=true' if PROPS[b]['lit'] else '') + (f',variant={k}' if n > 1 else '') + ']'); A[dx - lo[0], dy - lo[1], dz - lo[2]] = len(st) - 1
        s = scene(A, st, tuple(int(q) for q in lo)); c = (xs.min(0) + xs.max(0) + 1) / 2; r = max(1.05, (xs.max(0) - xs.min(0) + 1).max() * .62 + .35); y, p = np.radians(yaw - 180), np.radians(pitch); d = np.array([-np.sin(y + np.pi) * np.cos(p), -np.sin(p), np.cos(y + np.pi) * np.cos(p)])
        d = np.array([-np.sin(np.radians(yaw + 180)) * np.cos(p), -np.sin(p), np.cos(np.radians(yaw + 180)) * np.cos(p)]); im = s.shoot(tuple(c - d * 12), yaw + 180, pitch, ortho=r, size=(size, size), mode=mode); ImageDraw.Draw(im).text((5, 4), nm, fill=(20, 20, 20)); tiles.append(im)
        if getattr(s, 'jvm', None): s.p.kill(); s.p.wait()
    w = min(6, len(tiles)); h = -(-len(tiles) // w); sh = Image.new('RGB', (w * size, h * size))
    for i, t in enumerate(tiles): sh.paste(t, (i % w * size, i // w * size))
    sh.save(out)


VIEWS = json.loads((kit.HERE / 'views.json').read_text('utf-8')) if (kit.HERE / 'views.json').exists() else {}


def world(dump, eye, reach):
    a = np.load(dump, mmap_mode='r'); names = json.load(open(dump + '.json')); lo = [max(o, int(e - reach)) for e, o in zip(eye, (kit.X0, kit.Y0, kit.Z0))]; lo[1] = max(0, int(eye[1]) - 30) if eye[1] > 40 else 0
    hi = [min(o + n, int(e + reach)) for e, o, n in zip(eye, (kit.X0, kit.Y0, kit.Z0), (kit.NX, kit.NY, kit.NZ))]; hi[1] = min(160, int(eye[1]) + 60)
    A = np.asarray(a[lo[1] - kit.Y0:hi[1] - kit.Y0, lo[2] - kit.Z0:hi[2] - kit.Z0, lo[0] - kit.X0:hi[0] - kit.X0]).transpose(2, 0, 1).astype(np.int32); return scene(A, ['void', *names[1:]], tuple(lo))


def see(dump, out, eye, yaw, pitch, fov=70, mode='day', reach=70, size=(960, 560)):
    s = world(dump, eye, float(reach)); s.shoot(tuple(eye), float(yaw), float(pitch), fov=float(fov), size=size, mode=mode).save(out)
    if getattr(s, 'jvm', None): s.p.kill(); s.p.wait()


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'props': props(a[2], a[3:])
    elif a[1] == 'map':
        for n in a[4:] or VIEWS: t = time.time(); v = VIEWS[n]; see(a[2], f'{a[3]}/{n}.png', *v); print(n, round(time.time() - t), 's', flush=True)
    else: see(a[2], a[3], [float(q) for q in a[4:7]], *a[7:])
