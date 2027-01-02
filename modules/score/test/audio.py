#!/usr/bin/env python3
"""python test/audio.py: decodes every finished file and measures it: loudness, peak, silence, the join of loops, clicks at the ends, side balance. Nobody listens here."""
import json, sys
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(M / 'gen')); import sound, foley, data
A = M / 'assets/hogwarts_saga/sounds/score'; bad = []
def check(ok, text): (bad.append(text) if not ok else None); return '' if ok else '  <-- ' + text
def frames(x, n): m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
def join(x):
    """The step from the last sample to the first against the usual steps nearby, and the level on both sides."""
    step = abs(x[0] - x[-1]); usual = np.percentile(np.abs(np.diff(np.concatenate([x[-4000:], x[:4000]]))), 99.5); n = 2205; a, b = np.sqrt((x[-n:] ** 2).mean()), np.sqrt((x[:n] ** 2).mean()); return step / max(usual, 1e-6), 20 * np.log10((b + 1e-9) / (a + 1e-9))
def holes(x, sr): # longest stretch inside that is next to nothing
    q = frames(x, sr // 10) < 10 ** (-62 / 20); k = np.nonzero(~q)[0]; q = q[k[0]:k[-1] + 1]; best = run = 0
    for v in q: run = run + 1 if v else 0; best = max(best, run)
    return best / 10
print('music            length  LUFS  peak  hole  L-R dB  width  join'); total = 0
for n in data.MUSIC:
    f = A / f'music/{n}.ogg'; x = sound.read(f); L, R = x[0], x[-1]; m = (L + R) / 2; l = sound.lufs(x); pk = np.abs(x).max(); h = holes(m, sound.SR); bal = 20 * np.log10(np.sqrt((L ** 2).mean()) / np.sqrt((R ** 2).mean())); w = np.sqrt(((L - R) ** 2).mean() / ((L + R) ** 2).mean()); loop = n in data.LOOPS; t = len(m) / sound.SR; note = check(t >= 60, f'{n} is short') + check(pk < .98, f'{n} clips') + check(h < 2.5, f'{n} has a hole of {h} s') + check(abs(bal) < 2.5, f'{n} leans to one side') + check(-26 < l < -17, f'{n} loudness')
    if loop: j = [join(L), join(R)]; s = f'{max(a for a, _ in j):.2f} {j[0][1]:+.1f} dB'; note += check(max(a for a, _ in j) < 1.6 and abs(j[0][1]) < 9, f'{n} loop join {s}')
    else: e = np.abs(m[-2205:]).max(); s = f'end {e:.4f}'; note += check(e < .01, f'{n} ends abruptly')
    print(f'{n:15} {t:6.1f} {l:6.1f} {pk:5.2f} {h:5.1f} {bal:6.1f} {w:6.2f}  {s}{note}'); total += f.stat().st_size
print('\neffect                 length  loud   peak'); 
for n, s in foley.S.items():
    for f in foley.files(n):
        x = sound.read(A / f'fx/{f}.ogg'); note = check(len(x) == 1, f'{f} is not mono'); x = x[0]; l = sound.lufs(x) if s['loop'] else sound.peak_loudness(x); pk = np.abs(x).max(); note += check(abs(l - s['level']) < 1.5, f'{f} is {l:.1f}, not {s["level"]}') + check(pk < .98, f'{f} clips'); e = ''
        if s['loop']: a, d = join(x); e = f'join {a:.2f} {d:+.1f} dB'; note += check(a < 1.6, f'{f} loop join {e}')
        else: note += check(abs(x[0]) < .02 and abs(x[-1]) < .02, f'{f} clicks at an end')
        if s['loop'] or note: print(f'{f:22} {len(x) / sound.SR:5.1f} {l:6.1f} {pk:5.2f}  {e}{note}')
        total += (A / f'fx/{f}.ogg').stat().st_size
print(f'\n{total / 1048576:.1f} MiB;', f'{len(bad)} FAULTS: ' + '; '.join(bad) if bad else 'ALL PASS'); sys.exit(bool(bad))
