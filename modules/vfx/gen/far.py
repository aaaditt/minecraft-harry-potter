"""Writes assets/hogwarts_saga/fx/castle.bin: the real castle as it is seen from afar, as few large faces with the colours of its own blocks.

  python modules/castle/gen/castle.py snapshot.npz          (makes the castle, writes nothing but the snapshot)
  python modules/vfx/gen/far.py snapshot.npz                (needs your game jar for the block colours, like castle/gen/render.py)

Run both again whenever the castle has changed. File (big endian): short faces, short windows, short trees, short spires; per face: byte direction (-x +x -y +y -z +z), byte sprite,
bytes x y z (3-block cells from -128, 56, -128), bytes w h, 4 x short colour 565 per corner; per window: byte direction, short x y z (quarter blocks), bytes half height and half width (quarters), byte 1 = a light burns behind it;
per tree: short x, y, z of its tip, byte height, byte half width;
per spire: short x z (quarters), short low, short tip, byte radius (quarters), short colour.
"""
import struct, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve(); M = HERE.parents[1]; sys.path.insert(0, str(M.parent / 'castle/gen'))
import numpy as np
from render import Scene
from kit import split
C, BASE, X0, Y0, Z0 = 3, 56, -128, 16, -128
s = Scene(sys.argv[1]); names = [split(x)[0].split(':')[-1] for x in s.st]
THIN = ('void', 'air', 'light', 'vine', 'short_grass', 'fern', 'flower', 'bush', 'torch', 'chain', 'carpet', 'button', 'rail', 'banner', 'sign', 'ladder', 'lichen', 'web', 'petals', 'tulip', 'lily', 'roots', 'litter', 'sapling', 'mushroom', 'dandelion', 'poppy', 'daisy', 'seagrass', 'kelp', 'leaves', 'spruce_log')
mass = np.array([0 if n == '' or any(k in n for k in THIN) else 1 for n in names]); glass = np.array([any(k in n for k in ('glass', 'pane', 'window')) and not any(k in n for k in ('hourglass', 'cabinet', 'curtain')) for n in names]); water = np.array(['water' in n for n in names]); leaf = np.array(['leaves' in n for n in names])
A = s.A[:, BASE - Y0:, :]; O = mass[A].astype(np.float32)
# spires: a tip that stands alone is followed down for as long as it gets wider; it becomes a smooth cone and leaves the blocks
TOP = np.where(O.any(1), O.shape[1] - 1 - O[:, ::-1].argmax(1), -1); order = np.argwhere(TOP > 100 - BASE); order = order[np.argsort(-TOP[order[:, 0], order[:, 1]])]; used = np.zeros(TOP.shape, bool); spires = []
def island(x, z, y):
    R = 14; w = TOP[x - R:x + R + 1, z - R:z + R + 1] >= y; m = np.zeros(w.shape, bool); m[R, R] = True
    while True:
        q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= w
        if (q == m).all(): return m
        m = q
for x, z in order.tolist():
    if used[x, z] or not (16 < x < 240 and 16 < z < 240): continue
    y = tip = TOP[x, z]; best, last, still = None, 0, 0
    while y > 4:
        m = island(x, z, y); e = (m.sum() / np.pi) ** .5
        a, c = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; wide, deep = a[-1] - a[0] + 1, c[-1] - c[0] + 1
        if e > 11.5 or e > last * 1.45 + 1.4 or still > 3 or max(wide, deep) > 1.3 * min(wide, deep) + 2 or max(wide, deep) > 2.6 * e + 2: break
        still = still + 1 if e <= last + .05 else 0; last = max(last, e)
        if not still: best = (y, e, m)
        y -= 1
    R = 14; w = island(x, z, max(y, tip - 1)) if best is None else best[2]; used[x - R:x + R + 1, z - R:z + R + 1] |= w
    if best and tip - best[0] >= 6 and best[1] >= 1.1 and tip - best[0] > best[1] * .9:
        y, e, m = best; i, j = np.nonzero(m); spires.append((i.mean() + x - R + .5 + X0, j.mean() + z - R + .5 + Z0, y + BASE, tip + BASE + 1, e + .35)); q = O[x - R:x + R + 1, y + 1:, z - R:z + R + 1]; q[np.repeat(m[:, None], q.shape[1], 1)] = 0
n = [v // C for v in A.shape]
P = O[:n[0] * C, :n[1] * C, :n[2] * C].reshape(n[0], C, n[1], C, n[2], C).mean((1, 3, 5)) >= .2
# thin posts under what would float without them, such as the roof of the owlery
post = O[:n[0] * C, :n[1] * C, :n[2] * C].reshape(n[0], C, n[1], C, n[2], C).min(3).max((1, 4)) > 0; held = np.zeros_like(P); held[:, 0] = P[:, 0]
while True: # what stands on the ground
    q = held.copy()
    for x in range(3): q |= np.roll(held, 1, x) | np.roll(held, -1, x)
    q &= P
    if (q == held).all(): break
    held = q
below = held.copy(); above = P & ~held; near = lambda m: m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 2) | np.roll(m, -1, 2)
for y in range(1, n[1]): below[:, y] |= post[:, y] & near(below[:, y - 1:y])[:, 0]
for y in range(n[1] - 2, -1, -1): above[:, y] |= post[:, y] & near(above[:, y + 1:y + 2])[:, 0]
new = post & below & above & ~P; new[:, :12] = False; P |= new; print('thin posts', int(new.sum()))
P = np.pad(P, 1); P[:, 0] = True; out = np.zeros(P.shape, bool); out[:, -1] = ~P[:, -1]
while True: # air that is joined to the sky
    q = out.copy()
    for a in range(3):
        for d in (1, -1): q |= np.roll(out, d, a)
    q &= ~P; q[0] = q[-1] = False; q[:, :, 0] = q[:, :, -1] = False
    if (q == out).all(): break
    out = q
faces, panes = [], []; DIR = np.array([[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]])
def rows(F, same, top):
    """Greedy rectangles of equal class."""
    for i, j in np.argwhere(F):
        if not F[i, j]: continue
        k = same[i, j]; w = h = 1; ok = F & (same == k)
        while j + w < F.shape[1] and ok[i, j + w] and w < top[k]: w += 1
        while i + h < F.shape[0] and ok[i + h, j:j + w].all() and h < top[k]: h += 1
        F[i:i + h, j:j + w] = False; yield i, j, h, w, k
for d, v in enumerate(DIR):
    a = d // 2; F = P & np.roll(out, -v[a], a); # undersides too: whoever looks up from the lake sees the sky through every ledge without them
    if d == 2: F[:, :6] = False
    F[0] = F[-1] = False; F[:, :, 0] = F[:, :, -1] = False; F[:, :3] = False; at = np.argwhere(F); u = [x for x in range(3) if x != a]
    col = np.zeros((*F.shape, 3), np.float32); wet = np.zeros(F.shape, np.float32); got = np.zeros(F.shape, np.float32)
    for o1 in (.17, .5, .83):
        for o2 in (.17, .5, .83): # nine looks at every face from just outside
            p = (at - 1).astype(np.float32) * C; p[:, 1] += BASE - Y0; p[:, u[0]] += o1 * C; p[:, u[1]] += o2 * C; p[:, a] += (C if v[a] > 0 else 0) + v[a] * 1.02; T, G, ID, c = s.march(p, np.repeat(-v[None].astype(np.float32), len(p), 0), tmax=6.0); hit = np.isfinite(T); k = tuple(at.T)
            q = p - v * np.where(hit, T, 0)[:, None] + v * .6; sky = s.trilin(s.K, q) / 15; occ = 1 - .75 * np.clip(s.trilin(s.O, q + .5), 0, 1); col[k] += np.where(hit[:, None], c * (.35 + .65 * np.maximum(sky, .2) * occ)[:, None], 0); got[k] += hit
            n2 = np.where(hit, ID, 0); wet[k] += hit & water[n2]
    have = got > 0; col[have] /= got[have][:, None]; lum = col @ np.array([.3, .59, .11]); green = (col[..., 1] > col[..., 0] * 1.12) & (col[..., 1] > col[..., 2] * 1.12)
    kind = np.where(wet > 4, 3, np.where(green, 2, np.where(lum < .2, 1, 0))) # 0 stone 1 slate 2 green 3 water
    for lay in range(F.shape[a]): # calmer walls: every face takes on most of the colour around it
        sl = [slice(None)] * 3; sl[a] = lay; sl = tuple(sl); m, cs = (F[sl] & have[sl]).astype(np.float32), col[sl]; num, den = 0, 0
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): w = np.roll(m, (i, j), (0, 1)); near = np.exp(-(np.abs(np.roll(cs, (i, j), (0, 1)) - cs).sum(-1) / .35) ** 2); num = num + np.roll(cs, (i, j), (0, 1)) * (w * near)[..., None]; den = den + w * near
        col[sl] = np.where(m[..., None] > 0, cs * .25 + .75 * num / np.maximum(den, 1e-6)[..., None], cs)
    for lay in range(F.shape[a]): # single odd cells follow their neighbours, which keeps the faces large
        sl = [slice(None)] * 3; sl[a] = lay; sl = tuple(sl); m, k0 = F[sl] & have[sl], kind[sl]; vote = np.stack([sum(np.roll(m & (k0 == k), (i, j), (0, 1)).astype(int) * (2 if i == j == 0 else 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) for k in range(4)]); kind[sl] = np.where(m, vote.argmax(0), k0)
    # a face that no look met (a sparse cell) takes the colour and the kind of its neighbours; left out it would be a hole with the sky behind it
    for lay in range(F.shape[a]):
        sl = [slice(None)] * 3; sl[a] = lay; sl = tuple(sl); m, cs, kd, want = have[sl].copy(), col[sl], kind[sl], F[sl]
        for _ in range(40):
            if not (want & ~m).any() or not m.any(): break
            num = sum(np.roll(cs * m[..., None], r, x) for r in (1, -1) for x in (0, 1)); den = sum(np.roll(m.astype(np.float32), r, x) for r in (1, -1) for x in (0, 1)); new = ~m & (den > 0); cs[new] = num[new] / den[new][:, None]; kd[new] = np.where(cs[new] @ np.array([.3, .59, .11]) < .2, 1, 0); m |= new
        col[sl] = np.where((want & ~m)[..., None], .22, cs)
    # only what can be seen from outside, asked of the cells that are drawn and not of the blocks: a line from the middle or a corner of the face that leaves the castle or runs 45 blocks. People look up from the lake too, so lines go down as well
    free = np.zeros(F.shape, bool)
    for yaw in range(32):
        for up in (-.9, -.5, -.25, -.08, .03, .15, .3, .8):
            e = np.array([np.cos((yaw + .5) * np.pi / 16), up, np.sin((yaw + .5) * np.pi / 16)]); e /= np.linalg.norm(e)
            if e @ v <= .02: continue
            for o1, o2 in ((0, 0), (.42, .42), (-.42, .42), (.42, -.42), (-.42, -.42)):
                t = np.argwhere(F & ~free)
                if not len(t): break
                q = t + .5 + v * .52; q[:, u[0]] += o1; q[:, u[1]] += o2; ok = np.ones(len(t), bool)
                for r in np.arange(.2, 15, .2):
                    k = np.floor(q + e * r).astype(int); inside = ((k >= 0) & (k < P.shape)).all(1); ok &= ~(inside & P[tuple(np.clip(k, 0, np.array(P.shape) - 1).T)])
                    if not ok.any(): break
                free[tuple(t[ok].T)] = True
    F2 = F & free; lost_faces = int((F & free & ~have).sum()); print('side', d, 'faces', int(F.sum()), 'seen', int(F2.sum()), 'coloured from neighbours', lost_faces)
    for lay in range(F.shape[a]):
        sl = [slice(None)] * 3; sl[a] = lay; sl = tuple(sl); f = F2[sl].copy()
        if not f.any(): continue
        cc = col[sl]; m = F2[sl]; kd = kind[sl]
        # colour at the corners of the cells: mean of the faces that meet there and are of the same kind
        for i, j, h, w, k in rows(f, kd, {0: 8, 1: 5, 2: 10, 3: 12}):
            use = (m & (kd == k)); c4 = []
            for ci, cj in ((i, j), (i, j + w), (i + h, j + w), (i + h, j)):
                i0, i1, j0, j1 = max(0, ci - 1), ci + 1, max(0, cj - 1), cj + 1; z = use[i0:i1, j0:j1]; c4.append(cc[i0:i1, j0:j1][z].mean(0) if z.any() else cc[i, j])
            pos = [0, 0, 0]; pos[a] = lay - 1; pos[u[0]] = i - 1; pos[u[1]] = j - 1; faces.append((d, int(k), *pos, h, w, c4))
# the moat and the lake at the foot of the rock, at the height of the water
wf = water[A[:, 62 - BASE]][:n[0] * C, :n[2] * C].reshape(n[0], C, n[2], C).mean((1, 3)) > .4; c = [(.17, .27, .38)] * 4
for i, j, h, w, k in rows(wf.copy(), np.zeros(wf.shape, int), {0: 12}): faces.append((3, 3, i, 1, j, h, w, c))
# windows, block by block: glass with open sky before it
K, LI, G = s.K[:, BASE - Y0:], s.L[:, BASE - Y0:], glass[A] | (s.lv[A] > 8) & ~np.array(['lava' in q or 'fire' in q or q == 'light' for q in names])[A]; WN = np.array(['window' in q or 'leaded' in q for q in names])[A]; LV = np.where(np.array([q == 'light' for q in names])[A], 0, s.lv[A]); lost = 0
for d, v in enumerate(DIR):
    a = d // 2
    if a == 1: continue
    W = G & (np.roll(mass[A], -v[a], a) == 0) & ~np.roll(G, -v[a], a); pts = np.argwhere(W); seen = np.zeros(len(pts), bool) # those that a real line of sight reaches from outside
    for yaw in range(16):
        for up in (.02, .25):
            e = np.array([np.cos(yaw * np.pi / 8), up, np.sin(yaw * np.pi / 8)]); e /= np.linalg.norm(e); todo = np.nonzero(~seen)[0]
            if e @ v < .35 or not len(todo): continue
            p = (pts[todo] + .5 + v * .7).astype(np.float32); p[:, 1] += BASE - Y0; T, *_ = s.march(p, np.repeat(e[None].astype(np.float32), len(p), 0), any_=True); seen[todo] = ~np.isfinite(T)
    W[:] = False; W[tuple(pts[seen].T)] = True; W[0] = W[-1] = False; W[:, :, 0] = W[:, :, -1] = False; I = np.maximum(np.roll(LI, v[a], a), np.roll(LI, 2 * v[a], a)); t = 2 if a == 0 else 0
    for lay in range(1, W.shape[a] - 1):
        g = W[lay] if a == 0 else W[:, :, lay].T; lp = I[lay] if a == 0 else I[:, :, lay].T; g = g.copy() # rows y, columns along the wall
        for y, x in np.argwhere(g):
            if not g[y, x]: continue
            w = h = 1
            while y + h < g.shape[0] and h < 9 and (g[y + h, x] or y + h + 1 < g.shape[0] and g[y + h + 1, x]): h += 1 # one block of tracery does not part a window
            while x + w < g.shape[1] and g[y:y + h, x + w].mean() > .6 and w < 4: w += 1
            g[y:y + h, x:x + w] = False
            own = (LV[lay, y:y + h, x:x + w] if a == 0 else LV[x:x + w, y:y + h, lay]).max() > 8
            if w * h < 2 and not own and not (WN[lay, y, x] if a == 0 else WN[x, y, lay]): continue
            # the coarse wall lies up to two blocks further out than the glass: put the pane in front of it
            c = np.zeros(3); c[a] = lay + .5; c[1] = y + h / 2; c[t] = x + w / 2; k = (c // C).astype(int) + 1; step = 0
            for o in range(1, 5): # in front of everything coarse that covers it within twelve blocks
                q = k + v * o
                if 0 < q[a] < P.shape[a] - 1 and P[tuple(q)]: step = o
            k = k + v * (step + 1)
            c[a] = ((k[a] - 1) + (0 if v[a] > 0 else 1)) * C + v[a] * .15; panes.append((d, c[0] + X0, c[1] + BASE, c[2] + Z0, max(1.2, h / 2), max(.75, w / 2), bool(own or lp[y:y + h, x:x + w].max() > 5)))
print('windows per side', np.bincount([q[0] for q in panes]), 'hidden', lost)
def rgb(c): r, g, b = [int(round(min(1, max(0, float(v))) * m)) for v, m in zip(c, (31, 63, 31))]; return r << 11 | g << 5 | b
L = leaf[A]; H = np.where(L.any(1), L.shape[1] - 1 - L[:, ::-1].argmax(1), -1); trees = []
for x in range(3, 253):
    for z in range(3, 253):
        if H[x, z] < 0 or H[x, z] + BASE < 69 or H[max(0, x - 4):x + 5, max(0, z - 4):z + 5].max() > H[x, z] or any(abs(q[0] - x - X0) < 5 and abs(q[2] - z - Z0) < 5 for q in trees): continue
        y = H[x, z]; low = y
        while low > 0 and L[x - 2:x + 3, low - 1, z - 2:z + 3].any(): low -= 1
        if y - low > 3: trees.append((x + X0, y + BASE + 1, z + Z0, y - low + 3, max(2, round((L[x - 5:x + 6, low:y + 1, z - 5:z + 6].any(1).sum() / 3.14) ** .5))))
b = bytearray(struct.pack('>hhhh', len(faces), len(panes), len(trees), len(spires)))
for d, k, x, y, z, h, w, c in faces: b += struct.pack('>BBBBBBB4H', d, k, x, y, z, h, w, *map(rgb, c))
for d, x, y, z, h, w, l in panes: b += struct.pack('>BhhhBBB', d, round(x * 4), round(y * 4), round(z * 4), round(h * 4), round(w * 4), l)
for t in trees: b += struct.pack('>hhhBB', *t)
for x, z, y, t, e in spires: # its colour: four looks from the side
    p = np.array([[x - X0 + np.cos(k) * 16, y + (t - y) * h - Y0, z - Z0 + np.sin(k) * 16] for k in np.arange(0, 6.2, .5) for h in (.2, .4, .6)], np.float32); g = np.array([[x - X0, 0, z - Z0]], np.float32) - p; g[:, 1] = 0; T, G, ID, c = s.march(p, (g / np.linalg.norm(g, axis=1)[:, None]).astype(np.float32), tmax=17.0); k = np.isfinite(T) & (T > 16 - e - 1); b += struct.pack('>hhhhBH', round(x * 4), round(z * 4), y, t, min(255, round(e * 4)), rgb(c[k].mean(0) * .9 if k.any() else (.2, .2, .23)))
f = M / 'assets/hogwarts_saga/fx/castle.bin'; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b); print(len(faces), 'faces,', len(panes), 'windows,', len(b), 'bytes', np.bincount([q[1] for q in faces]), sum(p[6] for p in panes), 'lit,', len(trees), 'trees', len(spires), 'spires')
