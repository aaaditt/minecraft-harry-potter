#!/usr/bin/env python3
"""Makes all sounds of this module from nothing (numpy) and packs them with ffmpeg: mono, subtitles in lang.py. The wind is a loop without a seam."""
import json, os, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; SR = 32000; R = np.random.default_rng(11)
def T(s): return np.arange(int(SR * s)) / SR
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def sine(f, t): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
def noise(t): return R.uniform(-1, 1, len(t))
def band(x, lo, hi): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), len(x))
def add(x, y, at=0): n = int(at * SR); z = np.zeros(max(len(x), n + len(y))); z[:len(x)] += x; z[n:n + len(y)] += y; return z
def bell(f, d, parts=((1, 1), (2.01, .5), (2.76, .3), (4.07, .15))): t = T(d * 2.4); return sum(a * sine(f * k, t) * env(t, .002, d / k ** .6) for k, a in parts)
def room(x, wet=.25, d=.4): t = T(d); ir = noise(t) * np.exp(-t / (d / 4)); n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(band(ir, 200, 5000), n), n); return add(x, y / np.abs(y).max() * np.abs(x).max() * wet)
def thud(f, d, n=.5): t = T(d * 5); return sine(f * (1 + 1.2 * np.exp(-t / .02)), t) * env(t, .001, d) + n * band(noise(t), 80, 1200) * env(t, .001, d * .4)
def voice(f, s, forms, a, d, rough): t = T(s); f = np.broadcast_to(f(t), t.shape); src = sum(sine(f * k, t) / k for k in range(1, 16)) + rough * noise(t); return sum(band(src, c * .85, c * 1.15) * g for c, g in forms) * env(t, a, d) * np.minimum(1, (s - t) / .04)
def make(n, v):
    k = 1 + (v - 1) * .05
    if n == 'whistle': t = T(.9); pea = 1 + .06 * np.sign(np.sin(2 * np.pi * 34 * t)); return room((sine(2350 * pea, t) + .6 * sine(2820 * pea, t) + .25 * band(noise(t), 2000, 6000)) * np.minimum(1, t / .02) * np.minimum(1, (.9 - t) / .06) * (.75 + .25 * np.sin(2 * np.pi * 34 * t)), .35, .6)
    if n == 'wind': t = T(4); a = 2 * np.pi * t / 4; x = band(noise(t), 160, 700) * (1 + .25 * np.sin(a)) + band(noise(t), 700, 2200) * .45 * (1 + .4 * np.sin(2 * a + 1)); return x    # whole periods and an FFT filter: the end fits the beginning
    if n == 'patronus':
        x = np.zeros(1)
        for i, at in enumerate((0, .13, .2, .42, .55, .62, .84, .97)): x = add(x, thud(130 + i % 3 * 18, .035, .8) * .6 + 0, at)
        t = T(1.9); return room(add(x, sum(sine(f * (1 + .003 * np.sin(2 * np.pi * 5 * t)), t) * g for f, g in ((523.25, 1), (783.99, .7), (1046.5, .5), (1567.98, .25))) * np.sin(np.pi * t / 1.9) ** .8 * .35), .5, .9)
    if n == 'ink': t = T(1.1); return band(noise(t), 900, 5200) * np.abs(np.sin(2 * np.pi * (5 + 3 * t) * t)) ** 3 * np.sin(np.pi * t / 1.1) + .15 * sine(300 + 120 * t, t) * np.sin(np.pi * t / 1.1) ** 2
    if n == 'howler': return room(add(voice(lambda t: 210 * (1 + .5 * np.sin(np.pi * np.minimum(1, t / .5))) * (1 + .04 * np.sin(2 * np.pi * 38 * t)), 1.2, ((650, 1), (1250, .9), (2700, .7)), .03, .9, 1.4), band(noise(T(.7)), 1500, 7000) * env(T(.7), .1, .2) * .3, .5), .4, .7)
    if n == 'frog': return add(voice(lambda t: 190 * k * (1 + .8 * t / .16), .16, ((500, 1), (1300, .7)), .01, .07, .5), thud(260 * k, .03, .8) * .5, .02)
    if n == 'chess': t = T(.5); return room(add(band(noise(t), 120, 900) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * t / .5) ** .5 * .7, thud(110, .08, 1.2), .46), .4)
    if n == 'owl':
        h = lambda f, s: voice(lambda t: f * k * (1 - .08 * t / s), s, ((420, 1), (840, .4)), .05, s, .12); w = lambda: band(noise(T(.2)), 120, 1100) * np.sin(np.pi * T(.2) / .2) ** 2 * .5; return room(add(add(add(add(h(400, .22), h(390, .5), .32), w(), .85), w(), 1.1), w(), 1.35), .35, .6)
    if n == 'sand': t = T(.42); return band(noise(t), 1400, 6500) * np.sin(np.pi * np.minimum(1, t / .42)) ** 1.5 * (.7 + .3 * np.sin(2 * np.pi * 60 * k * t))
    if n == 'secret':
        x = np.zeros(1)
        for i, f in enumerate((440, 523.25, 659.25, 880, 1318.5)): x = add(x, bell(f, .5) * (.6 + i * .1), i * .1)
        return room(x, .45, .9)
    raise KeyError(n)
MANY = {'frog', 'owl', 'sand'}; LOUD = {'wind': .55, 'ink': .5, 'sand': .5, 'frog': .55, 'patronus': .7}
def main():
    ff = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found'); out = A / 'sounds/magic'; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); table = {}
    with tempfile.TemporaryDirectory() as tmp:
        for n in 'whistle wind patronus ink howler frog chess owl sand secret'.split():
            files = []
            for v in range(3 if n in MANY else 1):
                x = make(n, v); x = x - x.mean()
                if n != 'wind': x[-400:] *= np.linspace(1, 0, 400)
                x = np.tanh(x / np.abs(x).max() * 1.1); x = x / np.abs(x).max() * LOUD.get(n, .75); assert np.isfinite(x).all() and .05 < len(x) / SR < 6, n; w = Path(tmp) / 'a.wav'
                with wave.open(str(w), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32000).astype('<i2').tobytes())
                name = f'{n}{v + 1}' if n in MANY else n; subprocess.run([ff, '-v', 'error', '-y', '-i', str(w), '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', str(out / f'{name}.ogg')], check=True); files.append(f'hogwarts_saga:magic/{name}')
            table[f'magic.{n}'] = {'subtitle': f'subtitles.hogwarts_saga.magic.{n}', 'sounds': files}
    (A / 'sounds.json').write_text(json.dumps(table, indent=1) + '\n', 'utf-8'); print(len(table), 'sounds,', sum(f.stat().st_size for f in out.glob('*.ogg')) // 1024, 'KB')
if __name__ == '__main__': main()
