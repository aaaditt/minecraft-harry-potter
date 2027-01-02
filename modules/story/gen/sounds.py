#!/usr/bin/env python3
"""Makes the three sounds of the story from nothing (numpy) and packs them with ffmpeg: an own waltz for the ball, the golden egg in air and under water."""
import json, os, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parent.parent / 'assets/hogwarts_saga'; SR = 32000; R = np.random.default_rng(7)
def T(s): return np.arange(int(SR * s)) / SR
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def sine(f, t): f = np.broadcast_to(f, t.shape); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def noise(t): return R.uniform(-1, 1, len(t))
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f * g, len(x))
def add(x, y, at=0):
    n = int(at * SR); m = max(len(x), n + len(y)); z = np.zeros(m); z[:len(x)] += x; z[n:n + len(y)] += y; return z
def bell(f, d, parts=((1, 1), (2.01, .5), (2.76, .35), (4.07, .2), (5.4, .1))): t = T(d * 2.4); return sum(a * sine(f * k, t) * env(t, .002, d / k ** .6) for k, a in parts)
def room(x, wet=.25, d=.35): t = T(d); ir = noise(t) * np.exp(-t / (d / 4)); n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(band(ir, 200, 5000), n), n); return add(x, y / (np.abs(y).max() + 1e-9) * np.abs(x).max() * wet)
def thud(f, d, n=.5): t = T(d * 5); return sine(f * (1 + 1.2 * np.exp(-t / .02)), t) * env(t, .001, d) + n * band(noise(t), 80, 900) * env(t, .001, d * .4)
def creak(f0, f1, s, rough): t = T(s); f = np.interp(t, [0, s], [f0, f1]) * (1 + .12 * band(noise(t), 1, 9) / .05 * .2); saw = (np.cumsum(f) / SR) % 1; x = np.exp(-saw * rough) * (1 + .5 * noise(t)); return band(x - x.mean(), 180, 2600) * np.sin(np.pi * t / s) ** .6
def rustle(s, lo=1500, hi=7000, grains=14): t = T(s); g = sum(np.exp(-((t - R.uniform(.05, s - .05)) / R.uniform(.01, .04)) ** 2) * R.uniform(.4, 1) for _ in range(grains)); return band(noise(t), lo, hi) * g
def whoosh(s, lo, hi, peak=.45): t = T(s); x = np.exp(-((t - s * peak) / (s * .22)) ** 2); return (band(noise(t), lo, (lo + hi) / 2) * (1 - x * .5) + band(noise(t), (lo + hi) / 2, hi) * x) * x
def voice(f, s, forms, a=.02, d=None, rough=0): t = T(s); f = np.broadcast_to(f(t) if callable(f) else f, t.shape); src = sum(sine(f * k, t) / k for k in range(1, 18)) + rough * noise(t); y = sum(band(src, c * .85, c * 1.15) * g for c, g in forms); return y * env(t, a, d or s / 3) * np.minimum(1, (s - t) / .03)

NOTE = {n: i for i, n in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'))}
def hz(n): return 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12)
def strings(f, s, a=.09): t = T(s); v = 1 + .005 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / .35); x = sum(sine(f * d * k * v, t) / k ** 1.5 for k in range(1, 7) for d in (.998, 1.002)); return band(x, 120, 3600) * np.minimum(1, t / a) * np.minimum(1, (s - t) / .12)
def pluck(f, d): return bell(f, d, ((1, 1), (2, .45), (3, .2), (4, .1)))
# an own tune in D minor, 3/4, sixteen bars and a second time with a second voice: (note, beats)
TUNE = 'A4 2 F4 1 E4 2 D4 1 F4 1 G4 1 A4 1 D5 3 C5 2 A4 1 Bb4 2 G4 1 A4 1 G4 1 F4 1 E4 3 F4 2 A4 1 D5 2 E5 1 F5 1 E5 1 D5 1 Bb4 3 A4 2 F4 1 G4 1 F4 1 E4 1 D4 3 D4 3'.split()
BARS = 'D3:F4:A4 A2:E4:A4 F3:A4:C5 Bb2:F4:Bb4 A2:E4:A4 G2:D4:Bb4 F2:C4:A4 A2:E4:G4 D3:F4:A4 Bb2:D4:F4 F2:C4:A4 G2:D4:Bb4 D3:F4:A4 A2:C#4:G4 D3:F4:A4 D3:F4:A4'.split()
def waltz():
    q = 60 / 148; n = len(BARS); x = np.zeros(int(SR * (2 * n * 3 * q + 3)))
    for r in range(2):
        for b, c in enumerate(BARS):
            at = (r * n + b) * 3 * q; lo, *hi = c.split(':'); x = add(x, pluck(hz(lo), .5) * .55, at); [x := add(x, pluck(hz(h), .16) * .2, at + k * q) for k in (1, 2) for h in hi]
        at = r * n * 3 * q
        for m, l in zip(TUNE[::2], TUNE[1::2]):
            s = int(l) * q; x = add(x, strings(hz(m), s * .97) * .24, at)
            if r: x = add(x, pluck(hz(m) * 2, .35) * .16, at); x = add(x, strings(hz(m) * .5, s * .97) * .1, at)
            at += s
    x = add(x, pluck(hz('D3'), 1) * .5 + pluck(hz('D4'), 1) * .3, 2 * n * 3 * q); return room(x, .3, .9)
def egg(): t = T(1.9); f = 1500 * (1 + .25 * np.sin(2 * np.pi * 7 * t) + .1 * band(noise(t), 1, 20) / .05); return room(voice(f, 1.9, ((1700, 1), (3100, 1), (4600, .7)), .02, 2.4, .9) * (1 + .4 * np.sin(2 * np.pi * 43 * t)), .3)
def egg_song():
    x = np.zeros(1); q = .62
    for k, (m, l) in enumerate((('D4', 2), ('F4', 1), ('A4', 2), ('G4', 1), ('E4', 2), ('F4', 1), ('D4', 3))): s = l * q + .5; at = sum((2, 1, 2, 1, 2, 1, 3)[:k]) * q; x = add(x, sum(voice(hz(m) * d, s, ((700, 1), (1150, .6), (2500, .15)), .2, 9) for d in (1, 1.5, 2.005)), at)
    return room(band(x, 150, 1500), .8, 1.6)
def door_open():
    """A latch, two heavy leaves on dry hinges, and the soft knock when they rest."""
    x = add(thud(190, .03, .9) * .35, thud(130, .04, .8) * .4, .09); x = add(x, creak(95, 150, 1.15, 7) * .5, .16); x = add(x, creak(70, 118, 1.3, 9) * .4, .3); x = add(x, band(noise(T(1.4)), 60, 420) * np.sin(np.pi * T(1.4) / 1.4) ** 2 * .25, .2); return room(add(x, thud(62, .11, .7) * .8, 1.5), .3, .7)
SOUNDS = {'waltz': (waltz, .6), 'egg': (egg, .5), 'egg_song': (egg_song, .6), 'door_open': (door_open, .7)}
def main():
    ff = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found'); out = A / 'sounds/story'; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); table = {}
    with tempfile.TemporaryDirectory() as tmp:
        for n, (make, loud) in SOUNDS.items():
            x = make(); x = x - x.mean(); x[-3000:] *= np.linspace(1, 0, 3000); x = np.tanh(x / np.abs(x).max() * 1.2); x = x / np.abs(x).max() * loud; assert np.isfinite(x).all(); w = Path(tmp) / 'a.wav'
            with wave.open(str(w), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32000).astype('<i2').tobytes())
            subprocess.run([ff, '-v', 'error', '-y', '-i', str(w), '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', str(out / f'{n}.ogg')], check=True)
            table[f'story.{n}'] = {'subtitle': f'subtitles.hogwarts_saga.story.{n}', 'sounds': [{'name': f'hogwarts_saga:story/{n}', 'stream': True} if n == 'waltz' else f'hogwarts_saga:story/{n}']}; print(n, round(len(x) / SR, 1), 's', (out / f'{n}.ogg').stat().st_size // 1024, 'KB', 'rms', round(float(np.sqrt((x ** 2).mean())), 3))
    (A / 'sounds.json').write_text(json.dumps(table, indent=1) + '\n', 'utf-8')
if __name__ == '__main__': main()
