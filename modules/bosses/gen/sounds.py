#!/usr/bin/env python3
"""Synthesises every sound and all music of bosses from noise and sine waves: assets/hogwarts_saga/sounds/bosses/*.ogg, sounds.json and the subtitles in lang/en_us.json.
Nothing is sampled and every tune is our own. Needs numpy and ffmpeg (FFMPEG=path if it is not on PATH). python gen/sounds.py [name ...] renders only these."""
import functools, json, os, shutil, subprocess, sys, zlib
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[1]; A = M / 'assets/hogwarts_saga'; OUT = A / 'sounds/bosses'; SR = 44100
FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found; set FFMPEG'); TAU = 2 * np.pi; rng = np.random.default_rng(1)

# ---- tools
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def spec(x, f): X = np.fft.rfft(x); return np.fft.irfft(X * f(np.fft.rfftfreq(len(x), 1 / SR)), len(x))
def band(x, lo, hi, s=2.0): return spec(x, lambda f: 1 / (1 + (lo / np.maximum(f, 1)) ** (2 * s)) / (1 + (f / hi) ** (2 * s)))
def norm(x, p=1.0): return x / max(1e-9, np.abs(x).max()) * p
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def curve(t, *k): return np.interp(t / max(t[-1], 1e-9), [a for a, _ in k], [b for _, b in k])
def pad(*xs): n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def at(x, s): return np.pad(x, (int(s * SR), 0))
def bell(t, f, d, parts=((1, 1), (2.0, .5), (2.76, .35), (5.4, .15), (8.9, .06))): return sum(a * np.sin(TAU * f * r * t + r) * np.exp(-t / (d / r ** .7)) for r, a in parts)
def sweep(x, f, q=.35):
    """Noise through a band whose centre follows the list f."""
    n, h = 2048, 512; L = len(x); x = np.pad(x, (n, n)); out = np.zeros(len(x)); w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR); st = range(0, len(x) - n, h)
    for i, s in enumerate(st): c = np.exp(np.interp(i / max(1, len(st) - 1), np.linspace(0, 1, len(f)), np.log(f))); out[s:s + n] += np.fft.irfft(np.fft.rfft(x[s:s + n] * w) * np.exp(-(np.log(np.maximum(fr, 1) / c) / q) ** 2), n)
    return norm(out[n:n + L])
def impulse(d, lo, hi, n=None): n = n or int(d * 2.2 * SR); ir = band(rng.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / SR / d * 3); return ir / np.sqrt((ir ** 2).sum())
def room(x, d=.8, wet=.25, lo=150, hi=4500): ir = impulse(d, lo, hi); m = len(x) + len(ir); k = 1 << m.bit_length(); y = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:m]; return np.pad(x, (0, len(ir))) + wet * y
def thump(d=.35, f0=120, f1=38, k=.12): t = T(d); return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .04)) / SR) * env(t, .002, k)
def whoosh(d, *f, a=.3, q=.35): t = T(d); return sweep(noise(d), f, q) * curve(t, (0, 0), (a, 1), (1, 0)) ** 1.5
def grains(d, n, f, g=1.0):
    out = np.zeros(int(d * SR) + SR)
    for i in range(n): x = f(i); s = int(rng.uniform() ** g * d * SR); x = x[:len(out) - s]; out[s:s + len(x)] += x
    return out
def rocks(d, n, g=1.4): return grains(d, n, lambda i: thump(.18, rng.uniform(150, 420), rng.uniform(70, 150), .04) * rng.uniform(.2, 1) + .5 * band(noise(.18), 300, 2600) * env(T(.18), .001, .03) * rng.uniform(.1, .7), g)
def crackle(d, n, lo=1500, hi=9000): return grains(d, n, lambda i: band(noise(.02), lo, hi) * env(T(.02), .0005, .004) * rng.uniform(.3, 1))
def bub(d, n, lo, hi): return grains(d, n, lambda i: (lambda f, t: np.sin(TAU * np.cumsum(f * (1 + 1.2 * t / t[-1])) / SR) * env(t, .008, .035))(rng.uniform(lo, hi), T(.13)) * rng.uniform(.2, .9))
def throat(d, f, forms, rough=.5, breath=.25, sub=.5):
    """An animal's voice: a rough pulse train (it breaks, it has a sub-octave) through formants that move. f: pitch curve, forms: [(curve, width, gain)]"""
    t = T(d); jit = np.repeat(rng.standard_normal(int(d * 70) + 2), SR // 70 + 1)[:len(t)]; jit = np.convolve(jit, np.hanning(600) / 300, 'same'); fr = curve(t, *f) * (1 + .09 * rough * jit)
    p = np.cumsum(fr) / SR; x = (2 * (p % 1) - 1) + sub * np.sign(np.sin(np.pi * p)) * (1 + rough * jit); x = x * (1 + rough * .8 * np.sin(TAU * np.cumsum(27 + 6 * jit) / SR)) + breath * rng.standard_normal(len(t)) * 1.6
    n, h = 2048, 512; L = len(x); x = np.pad(x, (n, n)); out = np.zeros(len(x)); w = np.hanning(n); q = np.fft.rfftfreq(n, 1 / SR)
    for s in range(0, len(x) - n, h): u = np.clip((s - n / 2) / L, 0, 1); g = sum(a * np.exp(-((q - np.interp(u, *zip(*c))) / b) ** 2) for c, b, a in forms); out[s:s + n] += np.fft.irfft(np.fft.rfft(x[s:s + n] * w) * (g + .015), n)
    return norm(np.tanh(2.2 * norm(out[n:n + L])))
def hold(d, a=.1, r=.4): t = T(d); return np.minimum(1, t / a) * np.minimum(1, (d - t) / r) ** 1.3
S = {}
def add(name, sub, f, far=0, vol=1.0, n=1, q=2, peak=.85): S[name] = dict(f=f, sub=sub, far=far, vol=vol, n=n, q=q, peak=peak, music=False)

# ---- blows
add('hit', 'Blow lands', lambda: pad(thump(.25, 190, 60, .07), .7 * band(noise(.16), 400, 5200) * env(T(.16), .001, .03), .25 * at(whoosh(.2, 3000, 900), .01)), n=3)
add('down', 'Someone falls to their knees', lambda: room(pad(thump(.5, 95, 34, .16), at(.6 * thump(.3, 120, 50, .08), .16), .35 * band(noise(.5), 200, 1600) * env(T(.5), .01, .12), .4 * at(bell(T(1.6), 196, .6), .1)), 1, .35))
add('curse', 'Curse flies', lambda: room(pad(whoosh(.55, 420, 3200, 500, a=.18), .55 * np.sin(TAU * np.cumsum(curve(T(.5), (0, 760), (.2, 420), (1, 120))) / SR) * env(T(.5), .004, .14), .5 * thump(.3, 160, 50, .08), .25 * crackle(.4, 18)), .5, .2), n=3)
add('slam', 'Ground shakes', lambda: room(pad(1.2 * thump(1.1, 110, 26, .32), .8 * band(noise(.5), 60, 900) * env(T(.5), .002, .1), .5 * at(rocks(.7, 26), .05)), .9, .35, 40, 1800), far=32, n=2)
add('whoosh', 'Something heavy swings', lambda: whoosh(.7, 140, 720, 180, a=.5, q=.55), n=2)
add('crash', 'Things break', lambda: room(pad(thump(.7, 130, 36, .2), .9 * rocks(.9, 60, 1.9), .5 * band(noise(.6), 700, 6000) * env(T(.6), .002, .12), .4 * grains(.8, 14, lambda i: bell(T(.3), rng.uniform(900, 3600), .05) * rng.uniform(.1, .5), 1.6)), .9, .3), far=32, n=2)
add('chain', 'Chain rattles', lambda: grains(.8, 26, lambda i: bell(T(.35), rng.uniform(850, 2900), .05, ((1, 1), (1.51, .7), (2.37, .6), (3.9, .4))) * rng.uniform(.15, .8) + .3 * band(noise(.35), 2000, 8000) * env(T(.35), .0005, .01), .9), n=2)
add('stone', 'Stone grinds', lambda: pad(band(noise(.9), 70, 700) * hold(.9, .08, .5) * (1 + .8 * np.sin(TAU * 23 * T(.9))), .7 * rocks(.8, 40, 1)), n=2)
add('wall', 'Something moves in the walls', lambda: room(pad(band(noise(1.1), 180, 1100) * hold(1.1, .15, .5) * (1 + .9 * np.sin(TAU * np.cumsum(curve(T(1.1), (0, 9), (1, 17))) / SR)) * .5, .6 * at(thump(.3, 140, 60, .07), .1), .6 * at(thump(.3, 150, 60, .07), .52), .4 * rocks(1, 14, 1)), .8, .4, 100, 1500), n=2)
# ---- troll
A_ = lambda lo, hi, end, w, g: ([(0, lo), (.35, hi), (1, end)], w, g)
add('troll_roar', 'Mountain troll roars', lambda: room(throat(1.7, [(0, 62), (.25, 88), (.6, 80), (1, 46)], [A_(260, 520, 240, 110, 1), A_(700, 1050, 600, 160, .7), (((0, 2300), (1, 2000)), 380, .22)], .9, .35, .9) * hold(1.7, .12, .6), 1.1, .3), far=40, n=2)
add('troll_grunt', 'Mountain troll grunts', lambda: throat(.55, [(0, 74), (.3, 84), (1, 50)], [A_(240, 380, 220, 90, 1), A_(620, 800, 560, 140, .5)], .7, .3, .9) * hold(.55, .05, .3), n=3)
# ---- snakes and the dead
add('hiss', 'Something hisses', lambda: pad(sweep(noise(1.2), (2600, 5200, 6800, 4200), .5) * hold(1.2, .25, .6) * (1 + .35 * np.sin(TAU * 31 * T(1.2))), .12 * throat(1.2, [(0, 60), (1, 48)], [A_(300, 420, 300, 120, 1)], 1, .5) * hold(1.2, .3, .6)), n=3)
add('snake_roar', 'Basilisk shrieks', lambda: room(pad(throat(1.6, [(0, 150), (.2, 260), (.6, 215), (1, 90)], [A_(500, 1300, 420, 240, 1), A_(1500, 2700, 1200, 420, .8), (((0, 4200), (1, 3600)), 900, .3)], 1, .8, .7) * hold(1.6, .06, .7), .55 * sweep(noise(1.7), (3000, 6500, 3000), .55) * hold(1.7, .1, .9)), 1.4, .35), far=40, n=2)
add('spit', 'Venom splashes', lambda: pad(whoosh(.35, 500, 2600, a=.2), .8 * at(bub(.35, 16, 250, 900), .05), .4 * band(noise(.4), 2500, 8000) * env(T(.4), .02, .1)), n=2)
add('bubbles', 'Water bubbles', lambda: bub(1.6, 60, 130, 620), n=2)
def phoenix():
    y = np.zeros(int(3.5 * SR))
    for f, b, s, d in ((1174, .03, 0, .7), (1396, .05, .55, .6), (1760, -.04, 1.05, 1.0), (1568, .06, 1.9, .5), (2093, -.05, 2.3, 1.05)): t = T(d); w = np.sin(np.pi * t / d); p = TAU * np.cumsum(f * (1 + b * w) * (1 + .006 * np.sin(TAU * 5.5 * t))) / SR; k = int(s * SR); y[k:k + len(t)] += np.sin(p) * w ** .8 + .2 * np.sin(2 * p) * w ** 2
    return room(y, 2.2, .55, 500, 7000)
add('phoenix', 'Phoenix sings', phoenix, far=48)
add('rattle', 'Dementor breathes', lambda: pad(sweep(noise(2), (380, 900, 1500, 700), .5) * hold(2, .8, .9) * (.35 + .65 * (np.sin(TAU * np.cumsum(curve(T(2), (0, 13), (1, 21))) / SR) > .1)), .3 * band(noise(2), 60, 220) * hold(2, .6, .9)), n=2)
add('gasp', 'Dementor recoils', lambda: room(pad(sweep(noise(1.3), (900, 3200, 500), .45) * hold(1.3, .25, .8), .35 * throat(1.3, [(0, 330), (.3, 470), (1, 180)], [A_(800, 1500, 600, 250, 1)], .8, .9) * hold(1.3, .2, .8)), 1.6, .5), n=2)
add('silver', 'Silver light rings', lambda: room(pad(*[at(bell(T(1.6), f, .5) * .4, i * .05) for i, f in enumerate((587, 880, 1174, 1480, 1760))], .25 * whoosh(.9, 1800, 6500, a=.4)), 1.8, .45))
# ---- dragon
add('dragon_roar', 'Dragon roars', lambda: room(pad(throat(2.4, [(0, 58), (.18, 122), (.55, 104), (1, 42)], [A_(320, 760, 260, 160, 1), A_(900, 1650, 700, 280, .8), (((0, 3000), (.4, 3600), (1, 2400)), 700, .3)], 1, .6, 1) * hold(2.4, .16, 1), .6 * band(noise(2.4), 35, 140) * hold(2.4, .2, 1.2), .25 * at(crackle(1.2, 40), .7)), 1.6, .35), far=64, n=2)
add('inhale', 'A deep breath is drawn', lambda: sweep(noise(1.2), (240, 500, 1400), .5) * curve(T(1.2), (0, 0), (.85, 1), (1, 0)) ** 1.4, far=24)
add('fire', 'Fire roars', lambda: pad(sweep(noise(1.7), (300, 900, 620, 300), .8) * curve(T(1.7), (0, 0), (.08, 1), (.6, .8), (1, 0)), .8 * band(noise(1.7), 40, 260) * curve(T(1.7), (0, 0), (.06, 1), (1, 0)), .5 * crackle(1.5, 90)), far=32, n=2)
add('wing', 'Great wings beat', lambda: pad(*[at(pad(whoosh(.55, 110, 420, 90, a=.35, q=.6), .7 * thump(.4, 80, 30, .12)), s) for s in (0, .62)]), far=32)
# ---- the Dark Lord
def laugh():
    y = np.zeros(int(2.6 * SR)); s = 0
    for i, (f, d) in enumerate(((255, .24), (275, .2), (262, .2), (246, .19), (232, .2), (214, .22), (190, .5))): x = throat(d, [(0, f * 1.12), (1, f * .82)], [(((0, 620), (1, 480)), 110, 1), (((0, 1500), (1, 1300)), 190, .55), (((0, 2900), (1, 2700)), 350, .25)], .25, .9, .1) * hold(d, .03, d * .6) * (1 - .07 * i); k = int(s * SR); y[k:k + len(x)] += x; s += d + .045
    return room(y, 2.2, .55, 250, 5000)
add('cold_laugh', 'Someone laughs, high and cold', laugh, far=40)
add('avada', 'The Killing Curse', lambda: room(pad(at(1.1 * thump(1.3, 150, 24, .4), .02), sweep(noise(1.6), (6000, 1500, 260), .6) * env(T(1.6), .004, .4), .5 * np.sin(TAU * np.cumsum(curve(T(1.6), (0, 1700), (.15, 520), (1, 60))) / SR) * env(T(1.6), .003, .35), .5 * crackle(1, 60)), 2, .5, 60, 6000), far=64)
add('shield', 'Shield rings', lambda: room(pad(.6 * bell(T(1.4), 311, .45), .5 * bell(T(1.4), 466, .4), .6 * thump(.3, 200, 80, .08), .3 * whoosh(.4, 900, 3800, a=.2)), 1, .35), far=24)
add('beam', 'Two spells lock', lambda: room((lambda t: (np.tanh(3 * np.sin(TAU * 98 * t + 3 * np.sin(TAU * 49 * t))) * .4 + .5 * np.sin(TAU * 784 * t + 2 * np.sin(TAU * 7 * t)) + .5 * band(noise(2.2), 1500, 7000) * (.5 + .5 * np.sin(TAU * 41 * t))) * hold(2.2, .08, 1.1))(T(2.2)), 1.2, .35), far=40)
add('heart', 'A heartbeat', lambda: pad(thump(.4, 78, 40, .1), .75 * at(thump(.4, 70, 36, .11), .24)))
add('wind', 'Wind crosses the stones', lambda: sweep(noise(3.2), (300, 620, 420, 760, 300), .5) * hold(3.2, 1.1, 1.4), far=32)

# ---- music: a small orchestra of sums of sines. Everything is mixed into a ring, so tails run over the seam and the loop has no join.
NOTE = dict(zip('C C# D Eb E F F# G Ab A Bb B'.split(), range(12)))
def hz(n):
    if not isinstance(n, str): return 440 * 2 ** ((n - 69) / 12)
    return 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) + 12 - 69) / 12)
def rich(t, f, bright, top=5200, roll=1.1, vib=.004, ph=0.0):
    f = f * (1 + vib * np.sin(TAU * 5.3 * t + ph) * np.minimum(1, t / .5)); p = TAU * np.cumsum(f) / SR; out = np.zeros(len(t)); f0 = f[0]
    for h in range(1, max(2, int(min(top, SR / 2.4) / f0)) + 1): out += np.sin(h * p + h * h * .7 + ph) / h ** roll * np.exp(-h * f0 / bright)
    return out
@functools.lru_cache(None)
def play(inst, n, d):
    f = hz(n); r = {'str': .35, 'low': .3, 'brass': .22, 'choir': .7, 'spic': .16, 'pizz': .5, 'harp': 1.4, 'cel': 2.0, 'glass': 1.6, 'flute': .25}[inst]; t = T(d + r); g = np.clip((d + r - t) / r, 0, 1) ** 1.5
    if inst in ('str', 'low'): return sum(rich(t, f * 2 ** (c / 1200), 2300 if inst == 'str' else 900, vib=.0035, ph=i * 2.1) for i, c in enumerate((-9, 0, 8))) / 3 * np.minimum(1, t / min(.14, d / 2)) * g
    if inst == 'spic': return sum(rich(t, f * 2 ** (c / 1200), 1900, vib=0, ph=i) for i, c in enumerate((-7, 6))) / 2 * env(t, .008, .14) * g + .04 * band(rng.standard_normal(len(t)), 1500, 5000) * env(t, .002, .02)
    if inst == 'brass': k = np.minimum(1, t / .09); soft = rich(t, f, 420, vib=.002); hard = rich(t, f * 1.001, 1500, vib=.002); return (soft * (1 - .7 * k) + hard * .8 * k * np.exp(-t / 1.6) + soft * .4) * k * g
    if inst == 'choir':
        x = sum(rich(t, f * 2 ** (c / 1200), 6000, roll=.75, vib=.008, ph=i * 1.7) for i, c in enumerate((-13, -3, 5, 14))) / 4; x = x + .05 * rng.standard_normal(len(t)); y = spec(x, lambda q: np.exp(-((q - 620) / 150) ** 2) + .55 * np.exp(-((q - 1080) / 170) ** 2) + .2 * np.exp(-((q - 2700) / 350) ** 2) + .05); return norm(y, .7) * np.minimum(1, t / min(.35, d / 2)) * g
    if inst == 'flute': return (rich(t, f, 700, top=3000, vib=.006) + .05 * band(rng.standard_normal(len(t)), f, 4 * f)) * np.minimum(1, t / .08) * g
    if inst == 'pizz': return rich(t, f, 900, vib=0) * env(t, .003, .11) * g
    if inst == 'harp': return rich(t, f, 1300, vib=0) * env(t, .003, .45) * g
    if inst == 'cel': return bell(t, f, .55, ((1, 1), (3, .22), (4.1, .1))) * np.minimum(1, t / .002) * g
    if inst == 'glass': return (np.sin(TAU * f * t) + .3 * np.sin(TAU * f * 2.003 * t)) * np.minimum(1, t / .5) * g
class Score:
    def __init__(self, bpm, beats, seed): global rng; rng = np.random.default_rng(seed); self.b = 60 / bpm; self.n = int(beats * self.b * SR); self.dry = np.zeros((2, self.n)); self.wet = np.zeros((2, self.n)); self.beats = beats
    def put(self, x, beat, g=1.0, pan=0.0, wet=.35):
        i = (int(beat * self.b * SR) + np.arange(len(x))) % self.n
        for c, k in enumerate((np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2))): np.add.at(self.dry[c], i, x * g * k); np.add.at(self.wet[c], i, x * g * k * wet)
    def line(self, inst, start, notes, g=1.0, pan=0.0, wet=.35, legato=.97):
        """notes: 'D4:2 Eb4:1 -:1' name:beats"""
        b = start
        for w in notes.split():
            n, d = w.split(':'); d = float(d)
            if n != '-': [self.put(play(inst, k, round(d * self.b * legato, 3)), b + rng.uniform(0, .012), g * rng.uniform(.93, 1.05), pan, wet) for k in n.split('+')]
            b += d
        return b
    def drum(self, beats, g=1.0, f=70, pan=0.0):
        for i, b in enumerate(beats): self.put(pad(thump(.9, f * 1.9, f * .62, .24), .25 * band(rng.standard_normal(int(.12 * SR)), 150, 1800) * env(T(.12), .001, .025)), b, g * rng.uniform(.88, 1.08), pan, .5)
    def tick(self, beats, g=.2, lo=3500, hi=9000, d=.05): [self.put(band(rng.standard_normal(int(d * 4 * SR)), lo, hi) * env(T(d * 4), .001, d), b, g * rng.uniform(.7, 1.1), .3, .3) for b in beats]
    def swell(self, start, beats, g=.4): x = T(beats * self.b); self.put(band(rng.standard_normal(len(x)), 1200, 8000) * (x / x[-1]) ** 3, start, g, 0, .5)
    def ring(self, start, g=.5, f=1): self.put(sum(np.sin(TAU * q * f * T(3) + q) for q in rng.uniform(400, 6000, 40)) / 14 * env(T(3), .004, .8), start, g, -.2, .5)
    def done(self, d=2.6, wet=.8, hi=5000):
        out = [];
        for c in (0, 1): ir = impulse(d, 180, hi)[:self.n]; out.append(self.dry[c] + wet * np.fft.irfft(np.fft.rfft(self.wet[c]) * np.fft.rfft(ir, self.n), self.n))
        x = np.stack(out); x = x / np.sqrt((x ** 2).mean()) * .16; return np.tanh(x * 1.15)              # even loudness, soft ceiling

def troll():                                             # a heavy, stupid, dangerous thing on the stairs: low brass that trips over its own feet
    s = Score(104, 64, 11)
    for k in range(0, 64, 8):
        s.line('spic', k, 'D2:.5 D2:.5 -:.5 D2:.5 F2:.5 D2:.5 Ab2:.5 G2:.5 D2:.5 D2:.5 -:.5 D2:.5 Bb1:.5 C2:.5 C#2:1', .75, -.3, .2); s.line('low', k, 'D1+D2:3 Ab1:1 D1+D2:2 Bb1:1 C#2:1', .5, .1)
        s.drum([k, k + 1.5, k + 3, k + 4, k + 5.5, k + 7], .8); s.tick([k + i for i in range(1, 8, 2)], .13)
    for k in (8, 40): s.line('brass', k, 'D3:1.5 D3:.5 F3:1 Ab3:1 G3:2 -:2 D3:1.5 D3:.5 F3:1 Bb3:1 A3:1 Ab3:1 G3:1 E3:1', .8, .25)
    for k in (24, 56): s.line('brass', k, 'D3+A3:1.5 Eb3+Bb3:.5 D3+A3:2 C3+G3:1 C#3+Ab3:1 D3+A3:2', .75, .25)
    for k in (16, 48): s.line('pizz', k, 'D4:.5 F4:.5 Ab4:.5 F4:.5 D4:.5 -:.5 C#4:.5 -:.5 D4:.5 F4:.5 Bb4:.5 A4:.5 Ab4:1 -:1', .8, .4); s.line('str', k, 'D4+F4:4 D4+E4:4', .3, -.3)
    s.line('str', 32, 'A4:3 Bb4:1 A4:2 Ab4:2', .45, -.3); s.line('str', 56, 'D5:2 C#5:2 C5:1 B4:1 Bb4:1 C#5:1', .5, -.3); s.swell(28, 4, .16); s.swell(60, 4, .22); s.ring(0, .3); s.ring(32, .3); return s.done(1.8, .6)
def basilisk():                                          # water, pipes, one line that never stops sliding
    s = Score(76, 48, 12); slide = 'C3:.5 C#3:.5 Eb3:.5 D3:.5 C3:.5 B2:.5 C3:.5 F#3:.5 F3:.5 E3:.5 Eb3:.5 D3:.5 C#3:.5 C3:.5 Bb2:.5 B2:.5'
    for k in range(0, 48, 8): s.line('spic' if k % 16 else 'str', k, slide, .42, -.45, .4); s.line('low', k, 'C1+C2:6 B1:2' if k % 16 else 'C1+C2:5 F#1:3', .7, .2); s.drum([k, k + .75, k + 4.5], .6, 58)
    for k, w in ((8, 'C4+Eb4:4 B3+D4:4'), (16, 'C4+F#4:4 C4+F4:2 B3+Eb4:2'), (24, 'Ab3+Eb4:4 G3+D4:4'), (40, 'C4+Eb4+Ab4:4 B3+D4+F#4+G4:4')): s.line('choir', k, w, .5, .1, .7)
    s.line('flute', 0, '-:2 G5:1.5 F#5:.5 C5:2 -:2 -:2 Ab5:1.5 G5:.5 Eb5:1 D5:1 C5:2', .3, .5, .8); s.line('brass', 32, 'C3:2 Eb3:1 D3:1 F#3:3 F3:1 C3+G3:2 B2+F#3:2 C3+G3:4', .7, .3)
    for i in range(16): t = T(.5); f = rng.uniform(900, 1900); s.put(np.sin(TAU * np.cumsum(f * (1 + 1.4 * t / .5)) / SR) * env(t, .002, .03), rng.uniform(0, 48), .3, rng.uniform(-.8, .8), 1.4)
    s.swell(29, 3, .2); s.ring(32, .25); return s.done(4.2, .9, 3800)
def dementors():                                         # nothing to hold on to: high glass, a cold floor, and a music box that loses its tune
    s = Score(60, 40, 13)
    for k, lo, hi in ((0, 'D1+D2+A2', 'A5+Bb5'), (10, 'Bb1+F2', 'Ab5+A5'), (20, 'D1+D2+Ab2', 'G5+Ab5'), (30, 'C#2+E2', 'E5+F5')): s.line('low', k, lo + ':10', .55); s.line('glass', k, hi + ':9', .10, .4, 1); s.line('choir', k + 2, {0: 'D4+F4:7', 10: 'D4+E4:7', 20: 'C#4+F4:7', 30: 'C#4+E4+Bb4:7'}[k], .34, -.2, 1)
    s.line('cel', 4, 'A5:1 F5:1 E5:1 D5:3 -:2 A5:1 F5:1 E5:4 -:3 A5:1 F5:5 -:4 Ab5:1 E5:2 D5:6', .34, .3, 1.1)
    for i in range(20): s.put(pad(thump(.4, 66, 34, .1), .7 * at(thump(.4, 60, 32, .1), .27)), i * 2, .34, 0, .3)
    x = sweep(rng.standard_normal(int(9 * SR)), (300, 900, 500, 1100, 300), .4) * hold(9, 3, 4); s.put(x, 6, .22, -.5, .6); s.put(x[::-1], 24, .22, .5, .6); return s.done(5, 1, 4200)
def dragon():                                            # 6/8 at a run
    s = Score(138, 72, 14)                                # beats are quarters; a bar is 3
    for i, r in enumerate('E E F E E F D E C C D D E E F D F E C D E E F E'.split()): k = i * 3; o = {'E': 'E2 E2 B2 E2 F2 B2', 'F': 'F2 F2 C3 F2 A2 C3', 'D': 'D2 D2 A2 D2 F2 A2', 'C': 'C2 C2 G2 C2 E2 G2'}[r]; s.line('spic', k, ' '.join(n + ':.5' for n in o.split()), .8, -.35, .2); s.line('low', k, {'E': 'E1+E2', 'F': 'F1+F2', 'D': 'D1+D2', 'C': 'C2'}[r] + ':3', .42, .1); s.drum([k, k + 1.5] + ([k + 2, k + 2.5] if i % 4 == 3 else []), .85, 76); s.tick([k + .5, k + 1, k + 2, k + 2.5], .11)
    s.line('brass', 12, 'E3:1.5 F3:.5 G#3:1 B3:3 A3:1 G#3:1 F3:1 E3:3'.replace('G#', 'Ab'), .85, .3); s.line('brass', 24, 'E3+B3:1.5 F3+C4:.5 Ab3+D4:1 B3+E4:3 A3+D4:1.5 F3+C4:1.5 E3+B3:3', .8, .3)
    s.line('str', 36, 'B4:2 C5:1 B4:1.5 A4:1.5 Ab4:3 F4:1.5 E4:1.5 A4:2 B4:1 C5:3 B4:3 Ab4:3', .55, -.3); s.line('brass', 54, 'C3+G3+C4:3 D3+A3+D4:3 E3+B3+E4:3 E3+B3+E4:1.5 F3+C4+F4:1.5 E3+B3+E4:4', .85, .3); s.line('choir', 54, 'G4+C5:3 A4+D5:3 B4+E5:6 C5+F5:3 B4+E5:3', .5, 0, .6)
    s.line('flute', 0, '-:6 E5:.5 F5:.5 Ab5:.5 B5:.5 Ab5:.5 F5:.5 E5:3', .3, .5, .6); s.swell(9, 3, .2); s.swell(51, 3, .3); s.swell(69, 3, .2); [s.ring(k, .35) for k in (12, 36, 54)]; return s.done(2.2, .6)
DARK = 'C4:1.5 C#4:.5 C4:1 G3:1 Ab3:1.5 G3:.5 Eb3:2'       # his tune: a step up that falls back at once
def voldemort_return():                                  # a slow march in a graveyard
    s = Score(84, 64, 15)
    for i, c in enumerate(('C', 'Ab', 'C', 'C#', 'C', 'Ab', 'F', 'G') * 2): k = i * 4; o = {'C': 'C2 G2 Eb2 G2', 'Ab': 'Ab1 Eb2 C2 Eb2', 'C#': 'C#2 Ab2 F2 Ab2', 'F': 'F1 C2 Ab1 C2', 'G': 'G1 D2 B1 D2'}[c]; s.line('low', k, ' '.join(n + ':1' for n in o.split()), .75, .1, .3, .8); s.drum([k, k + 2, k + 3.5], .7, 60); s.line('str', k, {'C': 'Eb4+G4', 'Ab': 'Eb4+Ab4', 'C#': 'F4+Ab4', 'F': 'F4+Ab4', 'G': 'F4+B4'}[c] + ':4', .26, -.35)
    s.line('choir', 0, DARK + ' C4:1.5 C#4:.5 C4:1 F3:1 G3:4', .6, 0, .7); s.line('brass', 16, DARK + ' Ab3:1.5 G3:.5 F3:1 Eb3:1 D3:4', .75, .3); s.line('flute', 24, 'C5:2 B4:2 D5:3 B4:1', .3, .5, .8)
    s.line('choir', 32, 'C4+Eb4+G4:4 C4+Eb4+Ab4:4 C4+Eb4+G4:4 C#4+F4+Ab4:4', .55, 0, .7); s.line('str', 32, 'G5:3 Ab5:1 G5:2 Eb5:2 G5:3 C6:1 Ab5:4', .4, -.35); s.line('brass', 48, DARK.replace('4:', '4+C3:', 1) + ' Ab3+F3:2 F3+C3:2 G3+B2:4', .85, .3); s.line('choir', 48, 'C5+Eb5:4 C5+Eb5:4 C5+F5:4 B4+D5+F5:4', .5, 0, .7)
    [s.put(bell(T(5), 98, 1.8), k, .5, -.4, .7) for k in (0, 16, 32, 48)]; s.swell(28, 4, .16); s.swell(60, 4, .22); return s.done(3.4, .8)
def nagini():                                            # a waltz on tiptoe; it stops to listen
    s = Score(138, 72, 16)
    for i, c in enumerate('F F G F F C C# F F F G F Bb Bb F C F F G F C# C F -'.split()):
        k = i * 3
        if c == '-': continue
        lo, a = {'F': ('F2', 'Ab3+C4'), 'G': ('E2', 'Bb3+C#4'), 'C': ('C2', 'Bb3+E4'), 'C#': ('C#2', 'Ab3+F4'), 'Bb': ('Bb1', 'F3+C#4')}[c]; s.line('pizz', k, f'{lo}:1 {a}:1 {a}:1', .85, -.2, .35); s.tick([k + 1, k + 2], .07, 5000, 10000, .02)
        if i % 4 == 0: s.drum([k], .4, 56)
    s.line('cel', 0, '-:3 C6:1 B5:1 C6:1 Ab5:3 -:3', .28, .4, .8); s.line('flute', 12, 'F5:2 E5:1 F5:2 Ab5:1 G5:1 F#5:1 F5:1 C5:3', .42, .3, .5); s.line('str', 24, 'C5:2 B4:1 C5:2 F5:1 E5:1 Eb5:1 D5:1 C#5:3 C5:3 Bb4:2 A4:1 Bb4:2 C#5:1 C5:6', .42, -.3)
    s.line('flute', 48, 'F5:1 C#5:1 C5:1 F5:1 Ab5:1 C6:1 Bb5:1 A5:1 Bb5:1 Ab5:3 C#6:2 Bb5:1 G5:2 E5:1 F5:2', .4, .3, .5); s.line('cel', 60, 'C#6:.5 C6:.5 Bb5:.5 Ab5:.5 G5:.5 F5:.5 E5:1 G5:1 Bb5:1 F5:3', .25, .4, .8); s.line('low', 48, 'F2:6 E2:3 F2:3 C#2:3 C2:3 F1+F2:2', .5, .1); return s.done(2, .6)
def voldemort_final():                                   # his tune against the school's: the second half answers the first with the same four notes, upside down, rising
    s = Score(126, 128, 17)
    roots = 'D D Bb A D D Bb A G D Eb A G Bb A A Bb C D D Bb C F A Bb C D Bb G A D D'.split(); low = {'D': 'D2', 'Bb': 'Bb1', 'A': 'A1', 'G': 'G1', 'Eb': 'Eb2', 'C': 'C2', 'F': 'F1'}; five = {'D': 'A2 F2', 'Bb': 'F2 D2', 'A': 'E2 C#2', 'G': 'D2 Bb1', 'Eb': 'Bb2 G2', 'C': 'G2 E2', 'F': 'C2 A1'}; chord = {'D': 'D4+F4+A4', 'Bb': 'D4+F4+Bb4', 'A': 'C#4+E4+A4', 'G': 'D4+G4+Bb4', 'Eb': 'Eb4+G4+Bb4', 'C': 'C4+E4+G4', 'F': 'C4+F4+A4'}
    for i, c in enumerate(roots):
        k = i * 4; l = low[c]; a, b = five[c].split(); s.line('spic', k, ' '.join(n + ':.5' for n in (l, l, a, l, b, l, a, b)), .85, -.35, .2); s.line('low', k, l + ':4', .5, .1); s.drum([k, k + 1.5, k + 3] if i < 16 else [k, k + 1, k + 1.5, k + 2.5, k + 3], .85, 64); s.tick([k + j / 2 for j in range(1, 8, 2)], .1)
        if i >= 8: s.line('str', k, chord[c] + ':4', .24, -.3)
        if i % 8 == 7: s.drum([k + 2, k + 2.25, k + 2.5, k + 2.75, k + 3.25, k + 3.5, k + 3.75], .55, 90)
    dark = 'D4:1.5 Eb4:.5 D4:1 A3:1 Bb3:1.5 A3:.5 F3:2'; s.line('brass', 8, dark, .8, .3); s.line('brass', 16, dark + ' Bb3:1.5 A3:.5 G3:1 F3:1 E3:2 C#3:2', .85, .3); s.line('choir', 24, 'D4+F4:4 C#4+E4:4', .5, 0, .6)
    s.line('choir', 32, 'G4+Bb4:4 F4+A4:4 G4+Bb4:4 E4+A4:4 G4+D5:4 F4+D5:4 E4+C#5:4 A4+E5:4', .6, 0, .7); s.line('str', 32, 'D5:3 Eb5:1 D5:2 A4:2 Bb4:3 G4:1 A4:4 D5:2 G5:2 F5:2 D5:2 E5:4 C#5:4', .5, -.3)
    school = 'D4:1.5 C4:.5 D4:1 A4:1 G4:1.5 A4:.5 C5:2'; s.line('brass', 64, school + ' D5:2 A4:1 F4:1 A4:4', .85, .3); s.line('flute', 72, 'F5:2 A5:2 D6:4', .35, .5, .6); s.line('brass', 80, 'F4+D4:1.5 F4+D4:.5 G4+E4:1 C5+G4:1 C5+A4:3 F4+C4:1 E4+C#4:2 A4+E4:2', .85, .3)
    s.line('brass', 96, 'D4+Bb3+F4:2 F4+D4+Bb4:2 G4+E4+C5:4 A4+F4+D5:3 C5:1 Bb4+F4+D5:4', .85, .3); s.line('choir', 96, 'D5+F5:4 E5+G5:4 F5+A5:4 D5+F5+Bb5:4 D5+G5:4 C#5+E5+A5:4 D5+F5+A5:8', .6, 0, .7); s.line('str', 96, 'Bb5:3 A5:1 G5:2 C6:2 A5:3 G5:1 F5:4 G5:2 Bb5:2 A5:2 C#6:2 D6:6 -:2', .5, -.3); s.line('brass', 112, 'G4+D4+Bb3:4 A4+E4+C#4:4 D4+A3+F3:3 Eb4:1 D4+A3:4', .9, .3)
    for k in (60, 92, 124): s.swell(k, 4, .28)
    [s.ring(k, .4) for k in (0, 32, 64, 96)]; [s.put(bell(T(5), 146.8, 1.8), k, .4, -.4, .7) for k in (0, 64)]; return s.done(2.8, .7)
def wind():                                              # when the castle falls silent, only this, and far away four notes of the school's tune
    s = Score(60, 36, 18); n = s.n; t = np.arange(n) / n
    for c in (0, 1): gust = .45 + .55 * (.5 + .5 * sum(a * np.sin(TAU * (k * t + p + c * .13)) for k, a, p in ((2, .5, .1), (5, .3, .5), (7, .2, .8)))); s.dry[c] += norm(band(rng.standard_normal(n), 190, 620, 1.3) * gust + .35 * band(rng.standard_normal(n), 900, 1900, 2) * gust ** 3) * .8 + .1 * norm(band(rng.standard_normal(n), 40, 110))
    s.line('cel', 14, 'D5:2 C5:1 D5:2 A5:6', .10, .2, 2); s.line('glass', 0, 'D3+A3:17', .03, 0, 1); s.line('glass', 18, 'D3+F3:17', .03, 0, 1); return s.done(5, .8) * .6
for n_, f_ in dict(troll=troll, basilisk=basilisk, dementors=dementors, dragon=dragon, voldemort_return=voldemort_return, nagini=nagini, voldemort_final=voldemort_final, wind=wind).items(): S['music.' + n_] = dict(f=f_, sub=None, far=0, vol=.9, n=1, q=1.5, peak=None, music=True)

def files(name): s = S[name]; return [name.replace('.', '_') + (f'_{i}' if s['n'] > 1 else '') for i in range(s['n'])]
def render(name):
    s = S[name]
    for i, f in enumerate(files(name)):
        global rng; rng = np.random.default_rng(zlib.crc32(f'{name}/{i}'.encode())); x = np.asarray(s['f'](), float)
        if s['music']: assert x.shape[0] == 2 and np.abs(x).max() < 1
        else: k = np.nonzero(np.abs(x) > np.abs(x).max() * .004)[0]; x = x[:k[-1] + 1]; m = min(len(x), int(.02 * SR)); x[-m:] *= np.linspace(1, 0, m); x -= x.mean(); x = norm(x, s['peak'])[None]
        assert np.isfinite(x).all() and np.abs(x).max() > .1, name
        subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(x)), '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', str(s['q']), str(OUT / (f + '.ogg'))], input=x.T.astype('<f4').tobytes(), check=True); print(f, round(x.shape[1] / SR, 2), 's')
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); [render(n) for n in (sys.argv[1:] or S)]; js, lang = {}, {}
    for name, s in S.items():
        e = {}
        if s['sub']: key = 'subtitles.hogwarts_saga.bosses.' + name; e['subtitle'] = key; lang[key] = s['sub']
        o = {}
        if s['vol'] != 1: o['volume'] = s['vol']
        if s['far']: o['attenuation_distance'] = s['far']
        if s['music']: o['stream'] = True
        e['sounds'] = [{'name': 'hogwarts_saga:bosses/' + f, **o} if o else 'hogwarts_saga:bosses/' + f for f in files(name)]; js['bosses.' + name] = e
    keep = {f for n in S for f in files(n)}; [p.unlink() for p in OUT.glob('*.ogg') if p.stem not in keep]
    (A / 'sounds.json').write_text(json.dumps(js, indent=1, ensure_ascii=False) + '\n', 'utf-8'); (A / 'lang').mkdir(exist_ok=True); lf = A / 'lang/en_us.json'; old = json.loads(lf.read_text('utf-8')) if lf.exists() else {}
    lf.write_text(json.dumps({**{k: v for k, v in old.items() if not k.startswith('subtitles.')}, **lang}, indent=1, ensure_ascii=False) + '\n', 'utf-8'); print(len(S), 'events', sum(p.stat().st_size for p in OUT.glob('*.ogg')) // 1024, 'KiB')
