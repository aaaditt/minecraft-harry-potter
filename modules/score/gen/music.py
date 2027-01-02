#!/usr/bin/env python3
"""Plays pieces.py and writes assets/hogwarts_saga/sounds/score/music/*.ogg (stereo). python gen/music.py [name ...]. About 30 to 110 s a piece."""
import sys, time
from pathlib import Path
import numpy as np
import pieces, sound
OUT = Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga/sounds/score/music'
# loudness: quiet places lie back, sport and danger come forward. Vanilla's own music measures -18 to -27.
LOUD = dict(title=-19, castle_day=-21, staircases=-21.5, castle_night=-23.5, common_room=-23, great_hall=-20, hogsmeade=-20.5, forest=-24, grounds=-21.5, dungeon=-22.5, chamber=-23, flying=-19.5, quidditch=-19, sorrow=-22.5, hope=-19.5, danger=-20, study=-22.5)

def render(name):
    s, lev = pieces.ALL[name](); x = s.mix(lev)
    if not s.loop: # end when the hall is silent
        e = np.abs(x).max(0); last = np.nonzero(e > e.max() * .0015)[0][-1]; x = x[:, :last]; m = int(1.2 * sound.SR); x[:, -m:] *= np.linspace(1, 0, m) ** 1.5; a = int(.004 * sound.SR); x[:, :a] *= np.linspace(0, 1, a)
    r = np.sqrt((x ** 2).mean(1)); x = x * (r.mean() / r)[:, None] ** .8 # the band may sit left and right, its weight should not
    for _ in range(3): x = sound.limit(x * 10 ** ((LOUD[name] - sound.lufs(x)) / 20))
    return x, s

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1:] or pieces.ALL:
        t = time.time(); x, s = render(n); sound.write(OUT / (n + '.ogg'), x, 1.5); print(f'{n}: {x.shape[1] / sound.SR:.1f} s, {sound.lufs(x):.1f} LUFS, peak {np.abs(x).max():.2f}, {(OUT / (n + ".ogg")).stat().st_size // 1024} KiB, {time.time() - t:.0f} s', flush=True)
