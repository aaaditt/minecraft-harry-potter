#!/usr/bin/env python3
"""Makes all sounds of the classes from nothing (numpy) and packs them with ffmpeg: mono, three variants, with subtitles. The three tells sound like DESIGN.md 7.1: low creak, rising hum, bell."""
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

def make(n, v):
    k = 1 + (v - 1) * .05
    if n == 'bark': return room(add(voice(lambda t: 260 * k * (1 + .7 * np.exp(-t / .04)), .22, ((500, 1), (1100, .8), (2300, .4)), .008, .06, 1.2), voice(lambda t: 230 * k * (1 + .7 * np.exp(-t / .04)), .24, ((480, 1), (1000, .8), (2200, .4)), .008, .07, 1.2), .3))
    if n == 'beast_alert': return room(voice(lambda t: 620 * k * (1 + .35 * np.sin(np.pi * t / .8)) * (1 + .03 * np.sin(2 * np.pi * 24 * t)), .8, ((1300, 1), (2600, .8), (4200, .3)), .04, .4, .5))
    if n == 'applause':                                                                     # a small class: nobody claps in time, it swells and thins out
        x = np.zeros(1); t = T(.05)
        for _ in range(9):
            at = R.uniform(0, .25); pace = R.uniform(.17, .26); f = R.uniform(900, 1700); q = R.uniform(.5, 1)
            while at < 2.5: x = add(x, band(noise(t), f * .6, f * 2.6) * env(t, .001, .009) * q * np.interp(at, [0, .3, 1.7, 2.5], [.5, 1, .9, .2]), at); at += pace * R.uniform(.9, 1.12)
        return room(x, .3, .4)
    if n == 'bell': return room(bell(660 * k, .7))
    if n == 'bludger': return add(thud(85 * k, .12, 1), band(noise(T(.2)), 600, 3500) * env(T(.2), .001, .03))
    if n == 'bubble':
        x = np.zeros(1); t = T(.09)
        for f, at in zip(R.uniform(180, 520, 7) * k, R.uniform(0, .6, 7)): x = add(x, sine(f * (1 + 1.6 * t / .09), t) * env(t, .01, .03), at)
        return x
    if n == 'clash': return room(add(bell(1240 * k, .16, ((1, 1), (1.48, .8), (2.3, .7), (3.9, .5))), band(noise(T(.12)), 2500, 9000) * env(T(.12), .001, .03)))
    if n == 'cloth': return rustle(.4, 500, 3800, 7)
    if n == 'coin': return add(bell(2300 * k, .14, ((1, 1), (1.52, .7), (2.6, .4))), bell(2750 * k, .2, ((1, .8), (1.52, .5))), .07)
    if n == 'dial': return add(thud(240 * k, .025, 1), bell(1500 * k, .06, ((1, .4), (2.3, .3))), .03)
    if n == 'eat': return sum(np.pad(band(noise(T(.09)), 400, 2600) * env(T(.09), .008, .03), (int(i * .16 * SR), SR - int(i * .16 * SR) - len(T(.09)))) for i in range(3))[:int(.6 * SR)]
    if n == 'fire': return whoosh(.6, 120, 1600, .25) + rustle(.6, 1500, 6000, 12) * .35
    if n == 'good': return room(add(bell(880 * k, .35), bell(1318.5 * k, .5), .08), .3)
    if n == 'knock': return room(add(add(thud(150 * k, .04, 1.2), thud(145 * k, .04, 1.2), .22), thud(155 * k, .05, 1.2), .44), .4)
    if n == 'lash': return add(whoosh(.22, 800, 5000, .7), band(noise(T(.12)), 900, 6000) * env(T(.12), .001, .025) * 1.4, .17)
    if n == 'mandrake_cry': return room(voice(lambda t: 760 * k * (1 + .28 * np.sin(np.pi * t / 1.5)) * (1 + .05 * np.sin(2 * np.pi * 31 * t)), 1.5, ((1000, 1), (2900, 1), (3900, .6)), .05, 1.6, .8))
    if n == 'mandrake_pull': return add(rustle(.35, 200, 2200, 9), thud(170 * k, .07), .25)
    if n == 'miss': return add(bell(233 * k, .14, ((1, 1), (2, .3))), bell(196 * k, .22, ((1, 1), (2, .3))), .09)
    if n == 'note': return room(bell(698 * k ** .2, .45, ((1, 1), (2, .35), (3, .12))), .3)
    if n == 'pick': return add(rustle(.14, 900, 4500, 3), sine(np.linspace(420, 760, len(T(.08))) * k, T(.08)) * env(T(.08), .01, .03) * .5, .03)
    if n == 'pulse': t = T(.42); return (sine(98 * k * (1 + .5 * np.exp(-t / .03)), t) + .4 * sine(196 * k, t) + .15 * sine(588 * k, t)) * env(t, .006, .1)
    if n == 'rank_up':
        x = np.zeros(1)
        for i, f in enumerate((392, 523.25, 659.25, 783.99, 1046.5)): x = add(x, bell(f, .55 + i * .12) * (.7 + i * .08), i * .13)
        t = T(1.8); return room(add(x, sum(sine(f, t) for f in (261.6, 392, 523.25)) * .16 * np.sin(np.pi * t / 1.8), .4), .35, .7)
    if n == 'ring': return room(add(bell(1046 * k, .3, ((1, 1), (2, .3))), whoosh(.35, 900, 5000, .3) * .5), .2)
    if n == 'room_turn': return add(add(creak(38, 52, 1.6, 5) * 1.2, thud(62 * k, .22, .8), 1.35), thud(70 * k, .16, .8), .05)
    if n == 'round': return room(add(bell(587 * k, .25, ((1, 1), (2, .3))), bell(880 * k, .3, ((1, 1), (2, .3))), .12))
    if n == 'splash': return add(band(noise(T(.4)), 500, 5000) * env(T(.4), .006, .09), sum(np.pad(sine(np.linspace(f, f * 2.2, len(T(.06))), T(.06)) * env(T(.06), .008, .02), (int(at * SR), SR // 2 - int(at * SR) - len(T(.06)))) for f, at in zip(R.uniform(400, 900, 5), R.uniform(.05, .4, 5))) * .5)
    if n == 'tell_guard': return room(add(thud(210 * k, .05, .6), thud(280 * k, .06, .4), .1))
    if n == 'tell_open': return room(add(bell(1174 * k, .4), bell(1174 * k, .45), .16), .3)
    if n == 'tell_step': return room(creak(58 * k, 30 * k, .65, 7), .3)
    if n == 'tell_ward': t = T(.75); f = np.interp(t, [0, .75], [150, 420]) * k; return (sine(f, t) + .5 * sine(f * 1.5, t) + .3 * sine(f * 2.01, t)) * np.sin(np.pi * np.minimum(1, t / .75)) ** .5 * (.6 + .4 * t / .75)
    if n == 'touch': return add(band(noise(T(.08)), 700, 5000) * env(T(.08), .001, .015), bell(1568 * k, .2, ((1, .8), (2, .4))), .01)
    if n == 'turn': return add(thud(330 * k, .03, .8), whoosh(.2, 600, 2800, .3) * .6)
    if n == 'vine_creak': return creak(46 * k, 74 * k, .55, 8) + rustle(.55, 900, 3500, 6) * .3
    if n == 'vine_listen': t = T(.9); return add(thud(72 * k, .1, .2), (sine(110, t) + .6 * sine(116.5, t)) * np.sin(np.pi * t / .9) ** 1.5 * .5, .08)
    if n == 'vine_sleep': return rustle(1.1, 900, 5200, 22) * .8
    if n == 'whoosh': return whoosh(.4 / k, 400, 3600)
    if n == 'wind': t = T(2.4); return band(noise(t), 200, 900) * np.sin(np.pi * t / 2.4) ** 1.2 + band(noise(t), 700, 1400) * np.sin(np.pi * t / 2.4) ** 4 * .8
    if n == 'wings': return sum(np.pad(band(noise(T(.18)), 120, 1300) * np.sin(np.pi * T(.18) / .18) ** 2, (int(i * .26 * SR), SR - int(i * .26 * SR) - len(T(.18)))) for i in range(3))[:int(.8 * SR)]
    raise KeyError(n)
NAMES = 'applause bark beast_alert bell bludger bubble clash cloth coin dial eat fire good knock lash mandrake_cry mandrake_pull miss note pick pulse rank_up ring room_turn round splash tell_guard tell_open tell_step tell_ward touch turn vine_creak vine_listen vine_sleep whoosh wind wings'.split()
ONE = {'applause', 'rank_up', 'note', 'pulse', 'mandrake_cry', 'wind', 'round', 'room_turn', 'bell'}      # a tone that must stay the same, or long
LOUD = {'good': .55, 'note': .5, 'miss': .5, 'pick': .45, 'dial': .5, 'turn': .55, 'cloth': .5, 'vine_sleep': .4, 'whoosh': .5, 'wind': .5, 'round': .55, 'ring': .55, 'bubble': .5, 'mandrake_cry': .75, 'eat': .5}
def main():
    ff = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found'); out = A / 'sounds/mastery'; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); table = {}
    with tempfile.TemporaryDirectory() as tmp:
        for n in NAMES:
            files = []
            for v in range(1 if n in ONE else 3):
                x = make(n, v); x = x - x.mean(); x[-400:] *= np.linspace(1, 0, 400); x = np.tanh(x / np.abs(x).max() * 1.1); x = x / np.abs(x).max() * LOUD.get(n, .7); assert np.isfinite(x).all() and .05 < len(x) / SR < 6, n
                w = Path(tmp) / 'a.wav'
                with wave.open(str(w), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32000).astype('<i2').tobytes())
                name = f'{n}{v + 1}' if n not in ONE else n; subprocess.run([ff, '-v', 'error', '-y', '-i', str(w), '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', str(out / f'{name}.ogg')], check=True); files.append(f'hogwarts_saga:mastery/{name}')
            table[f'mastery.{n}'] = {'subtitle': f'subtitles.hogwarts_saga.mastery.{n}', 'sounds': files}
    (A / 'sounds.json').write_text(json.dumps(table, indent=1) + '\n', 'utf-8'); print(len(table), 'sounds,', len(list(out.glob('*.ogg'))), 'files,', sum(f.stat().st_size for f in out.glob('*.ogg')) // 1024, 'KB')
if __name__ == '__main__': main()
