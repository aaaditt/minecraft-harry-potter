"""Which player is how loud, part by part: a mix on paper. python gen/balance.py piece ..."""
import sys, numpy as np, pieces, sound
for name in sys.argv[1:]:
    s, lev = pieces.ALL[name](); T = 16; print(name); tot = {}
    for k, (inst, b) in s.tracks.items():
        b = b * lev.get(k, lev.get(k.split(':')[0], 1)) * (1 + inst.send); v = sound.blocks(b, 2, 2); cells = [v[int(i * len(v) / T):max(int(i * len(v) / T) + 1, int((i + 1) * len(v) / T))] for i in range(T)]; print('  %-16s' % k, ' '.join('%4s' % ('.' if c.max() < -60 else '%.0f' % c.max()) for c in cells))
