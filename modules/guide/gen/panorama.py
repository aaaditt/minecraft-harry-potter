#!/usr/bin/env python3
"""The picture behind the title screen: Hogwarts at blue hour, seen across the lake. It is not painted. It reads the map templates of castle, grounds and
forest and ray-casts them with the castle's preview renderer; this file adds the sky, the moon and a lake that mirrors.
Run it again when the map changes:  python modules/guide/gen/panorama.py WORK_FOLDER [size] [face ...]      (needs numpy and Pillow; about 1.5 GB of memory)
WORK_FOLDER keeps the assembled world. With `test` as size it only writes a wide test picture there. Faces as in the game: 0 ahead, 1 right, 2 back, 3 left, 4 up, 5 down."""
import sys, time
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / 'modules/castle/gen'), str(ROOT / 'tools')]
work = Path(sys.argv[1]).resolve(); size = sys.argv[2] if len(sys.argv) > 2 else '1024'; argv, sys.argv = sys.argv, sys.argv[:1]
import around, render

OUT = Path(__file__).resolve().parent.parent / 'assets/minecraft/textures/gui/title/background'
LO, HI = (-300, 48, -200), (384, 200, 400); EYE, YAW = (92, 69, 206), 163.0
TOP, MID, LOW = (np.array(c) / 255 for c in ((9, 13, 38), (38, 48, 98), (150, 112, 128)))
unit = lambda v: np.array(v, float) / np.linalg.norm(v)
def aim(yaw, pitch): y, p = np.radians(yaw), np.radians(pitch); return np.array([-np.sin(y) * np.cos(p), -np.sin(p), np.cos(y) * np.cos(p)])
MOON = aim(141, -27); SUN = unit((.45, .62, .5))                     # the light falls from behind the viewer, so the walls keep their shape

def sky(d, stars=True):
    e = np.clip(d[:, 1], 0, 1)[:, None]; c = np.where(e < .22, LOW + (MID - LOW) * (e / .22) ** .7, MID + (TOP - MID) * np.clip((e - .22) / .6, 0, 1) ** .8)
    west = np.clip(d @ aim(118, 0), 0, 1)[:, None] ** 3; c = c + np.array([.30, .12, .02]) * west * np.exp(-e * 9)
    m = np.clip(d @ MOON, -1, 1); a = np.degrees(np.arccos(m)); c = c + np.array([.30, .34, .46]) * (np.exp(-a / 5) * .8 + np.exp(-a / 18) * .22)[:, None]
    if stars:
        q = np.floor(d * 130).astype(np.int64); r = (q[:, 0] * 73856093 ^ q[:, 1] * 19349663 ^ q[:, 2] * 83492791) % 100003 / 100003; near = np.linalg.norm(d * 130 - q - .5, axis=1); on = (r < .012) & (near < .27) & (e[:, 0] > .1); c = c + (on * (.25 + .75 * ((r * 83.3) % 1)) * np.clip((e[:, 0] - .1) * 4, 0, 1))[:, None] * np.array([.9, .92, 1])
    # a full moon with a few grey seas
    up = unit(np.array([0, 1, 0]) - MOON * MOON[1]); side = np.cross(up, MOON); u, v = d @ side, d @ up; R = .036; disc = np.clip((R - np.hypot(u, v)) / .002, 0, 1) * (m > 0); sea = sum(np.clip(1 - np.hypot(u - x * R, v - y * R) / (s * R), 0, 1) for x, y, s in ((-.3, .3, .55), (.25, .45, .35), (.3, -.1, .5), (-.35, -.35, .4)))
    return c * (1 - disc[:, None]) + np.array([.98, .96, .88]) * (1 - .28 * np.clip(sea * 1.5, 0, 1))[:, None] * disc[:, None]

def look(s, o, d, deep=0):
    """Colour of each ray."""
    T, F, ID, C = s.march(o, d, tmax=900); hit = np.isfinite(T); out = sky(d, not deep); out[~hit] *= np.where(C[~hit] < 1, C[~hit], 1)
    if not hit.any(): return out
    P = o[hit] + d[hit] * T[hit][:, None]; nm = np.array([[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]], np.float32)[F[hit]]; q = P + nm * .55
    K, L = s.trilin(s.K, q) / 15, s.trilin(s.L, q) / 15; ao = 1 - .7 * np.clip(s.trilin(s.O, q + .5), 0, 1); nl = np.clip(nm @ SUN, 0, 1); sh = np.zeros(len(P), np.float32); m = nl > 0
    if deep == 0 and m.any(): t2, *_ = s.march((P[m] + nm[m] * .02).astype(np.float32), np.repeat(SUN[None], m.sum(), 0).astype(np.float32), any_=True); sh[m] = ~np.isfinite(t2)
    else: sh[m] = .7
    face = np.array([.84, .9, .6, 1.0, .8, 1.0])[F[hit]]; lit = np.array([.27, .31, .50]) * (np.maximum(K, .15) * ao * face)[:, None] + np.array([.24, .27, .36]) * (nl * sh)[:, None] + np.array([1.0, .70, .36]) * (1.45 * L ** 1.7 * (.5 + .5 * ao) * (.8 + .2 * face))[:, None]
    em = s.lv[ID[hit]] > 8; lit[em] = np.maximum(lit[em], np.array([1.5, 1.25, .85])); col = C[hit] * lit
    wet = s.wet[ID[hit]] & (F[hit] == 3)
    if wet.any():
        p, dd, far = P[wet], d[hit][wet], T[hit][wet]
        if deep: col[wet] = np.array([.05, .07, .14])
        else:
            w = p + np.array(LO); f = np.clip(far / 26, .35, 1) * np.clip(40 / far, .25, 1) * .017; n = np.stack([f * (np.sin(w[:, 0] * 2.9 + w[:, 2] * 1.1) + np.sin(w[:, 0] * .63 - w[:, 2] * 1.31 + 2)), np.ones(len(w)), f * (np.sin(w[:, 2] * 3.7 - w[:, 0] * .8 + 1) + np.sin(w[:, 2] * .9 + w[:, 0] * .5))], 1); n /= np.linalg.norm(n, axis=1)[:, None]
            r = dd - 2 * (dd * n).sum(1)[:, None] * n; r[:, 1] = np.maximum(r[:, 1], .004); r /= np.linalg.norm(r, axis=1)[:, None]; g = look(s, (p + np.array([0, .05, 0])).astype(np.float32), r.astype(np.float32), 1); k = np.clip(.42 + .55 * (1 - np.abs(dd[:, 1])) ** 4, 0, .92)[:, None]
            col[wet] = g * k * np.array([.86, .92, 1.0]) + np.array([.022, .04, .085]) * (1 - k)
    fog = np.clip((T[hit] - 90) / 650, 0, .55)[:, None]; haze = sky(np.stack([d[hit][:, 0], np.full(hit.sum(), .03), d[hit][:, 2]], 1), False); out[hit] = col * (1 - fog) + np.clip(haze, 0, 1) * fog * .8
    return out

def shot(s, yaw, pitch, w, h, fov):
    f = aim(yaw, pitch); y = np.radians(yaw); r = np.array([-np.cos(y), 0, -np.sin(y)]); u = np.cross(r, f); k = np.tan(np.radians(fov) / 2); rows = []
    for a in range(0, h, 128):
        px, py = np.meshgrid((np.arange(w) + .5) / h * 2 - w / h, 1 - (np.arange(a, min(h, a + 128)) + .5) / h * 2); d = f + r * px.ravel()[:, None] * k + u * py.ravel()[:, None] * k; d /= np.linalg.norm(d, axis=1)[:, None]
        rows.append(look(s, np.repeat((np.array(EYE) - LO)[None], len(d), 0).astype(np.float32), d.astype(np.float32)).reshape(-1, w, 3))
    c = np.clip(np.concatenate(rows), 0, None); c = c / (1 + np.maximum(c - .75, 0) * .8); return Image.fromarray((np.clip(c, 0, 1) ** .92 * 255).astype(np.uint8))

def main():
    global EYE, YAW
    work.mkdir(parents=True, exist_ok=True); f = work / 'world.npz'; around.LO, around.HI = LO, HI; render.X0, render.Y0, render.Z0 = LO; t = time.time()
    if not f.exists(): A, st = around.world(); np.savez_compressed(f, A=A, states=np.array(st), marks='{}')
    s = render.Scene(str(f)); s.T[render.TID['block/water_still'], ..., 3] = 1; s.wet = np.array([x.split('[')[0] == 'water' for x in s.st]); print('scene ready', round(time.time() - t), 's', flush=True)
    if size == 'test': EYE = tuple(map(float, argv[3:6])) or EYE; YAW = float(argv[6]) if len(argv) > 6 else YAW; shot(s, YAW, -6, 1100, 620, 72).save(work / f'test_{EYE[0]:.0f}_{EYE[2]:.0f}.png'); print('test', round(time.time() - t), 's'); return
    n = int(size); OUT.mkdir(parents=True, exist_ok=True)
    for i in map(int, argv[3:] or range(6)):
        yaw, pitch = [(YAW, 0), (YAW + 90, 0), (YAW + 180, 0), (YAW - 90, 0), (YAW, -90), (YAW, 90)][i]
        im = shot(s, yaw, pitch, n * 3 // 2, n * 3 // 2, 90).resize((n, n), Image.LANCZOS); im.quantize(palette=im.quantize(240), dither=Image.Dither.FLOYDSTEINBERG).save(OUT / f'panorama_{i}.png', optimize=True); print('face', i, round(time.time() - t), 's', flush=True)
if __name__ == '__main__': main()
