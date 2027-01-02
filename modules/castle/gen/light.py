"""Block light: levels per state, the flood that spreads them, and the pass that fills dark corners on walkable floors."""
import re
import numpy as np
from kit import PROPS, A, X0, Y0, Z0, S, STATES, split, is_full, put, noise
def light_of(state):
    n, p = split(state); b = n.split(':')[-1]
    if b in PROPS: return PROPS[b]['light']
    if b == 'light': return int(p.get('level', 15))
    if b in ('glowstone', 'shroomlight', 'sea_lantern', 'beacon', 'lava', 'conduit', 'jack_o_lantern') or 'froglight' in b: return 15
    if b in ('soul_lantern', 'soul_torch', 'soul_wall_torch', 'soul_campfire', 'crying_obsidian'): return 10
    if 'lantern' in b or b == 'floating_candle': return 15
    if b in ('torch', 'wall_torch', 'end_rod') or 'copper_torch' in b or 'copper_wall_torch' in b: return 14
    if b in ('campfire', 'redstone_lamp') or 'copper_bulb' in b: return 15 if p.get('lit', 'true') == 'true' else 0
    if 'candle' in b: return 3 * int(p.get('candles', 1)) if p.get('lit') == 'true' else 0
    if b == 'amethyst_cluster': return 5
    if b == 'glow_lichen': return 7
    if b == 'pensieve': return 9
    if b in ('cave_vines', 'cave_vines_plant'): return 14 if p.get('berries') == 'true' else 0
    return 0
def spread(level, opaque, n=15):
    L = level.astype(np.int8)
    for _ in range(n):
        M = L.copy()
        for ax in range(3):
            s0, s1 = [slice(None)] * 3, [slice(None)] * 3; s0[ax], s1[ax] = slice(1, None), slice(None, -1); s0, s1 = tuple(s0), tuple(s1)
            np.maximum(M[s0], L[s1] - 1, out=M[s0]); np.maximum(M[s1], L[s0] - 1, out=M[s1])
        M[opaque] = level[opaque]; L = np.maximum(M, 0)
    return L

def fill_dark(target=9, rounds=6):
    """Where a covered floor stays below `target`, hang an invisible light block at head height. Lamps you can see come first; this only evens them out."""
    n = 0
    for k in range(rounds):
        full = np.array([is_full(split(x)[0].split(':')[-1]) and not re.search('glass|leaves|ice$|grate|enchanted_ceiling', x) for x in STATES]); lv = np.array([light_of(x) for x in STATES], np.int8); free = np.array([x in ('air', 'void') or x.endswith('_carpet') for x in STATES])
        op = full[A]; L = spread(lv[A], op); fr = free[A]; roof = np.cumsum(op[:, ::-1], 1)[:, ::-1]; ys = np.arange(A.shape[1]) + Y0
        goal = np.where(np.arange(A.shape[1]) + Y0 >= 80, target + 2, target)[None, :, None]; c = fr & (L < goal) & (roof > 0); c[:, 1:-3] &= op[:, :-4] & fr[:, 2:-2] & fr[:, 3:-1]; c[:, 0] = c[:, -3:] = False; c &= (roof > 0); c[:, ys < 29] = False
        deep = ys < 56; c[:, deep] &= (L < 8)[:, deep]; c[:, ys < 64] &= (A > 0)[:, ys < 64]
        P = np.argwhere(c)
        if not len(P): break
        off = (k * 3) % 7; key = (P[:, 0] + off) // 7 * 1000000 + P[:, 1] // 4 * 1000 + (P[:, 2] + off) // 7; score = np.abs((P[:, 0] + off) % 7 - 3) + np.abs((P[:, 2] + off) % 7 - 3) + L[P[:, 0], P[:, 1], P[:, 2]] * .5; o = np.lexsort((score, key)); P, key = P[o], key[o]; first = np.r_[True, key[1:] != key[:-1]]
        for x, y, z in P[first]:
            h = 2 if A[x, y + 2, z] < 2 else 1
            A[x, y + h, z] = S(f'light[level={14 if y + Y0 >= 80 else 12 if y + Y0 > 56 else 11},waterlogged=false]'); n += 1
    print(n, 'light blocks added to dark corners')
