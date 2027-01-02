#!/usr/bin/env python3
"""Synthesises every sound of vfx from noise and sine waves: assets/hogwarts_saga/sounds/fx/*.ogg, sounds.json, the subtitles in lang/en_us.json and SoundList.java.
Nothing is sampled. Needs numpy and ffmpeg (FFMPEG=path if it is not on PATH). python gen/sounds.py [name ...] renders only these."""
import json, os, shutil, subprocess, sys, zlib
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[1]; A = M / 'assets/hogwarts_saga'; OUT = A / 'sounds/fx'; SR = 44100
FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found; set FFMPEG'); TAU = 2 * np.pi; rng = np.random.default_rng(1)

def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def spec(x, f):
    """Filter by a gain curve over frequency; circular, so that loops stay seamless."""
    X = np.fft.rfft(x); return np.fft.irfft(X * f(np.fft.rfftfreq(len(x), 1 / SR)), len(x))
def band(x, lo, hi, s=2.0): return spec(x, lambda f: 1 / (1 + (lo / np.maximum(f, 1)) ** (2 * s)) / (1 + (f / hi) ** (2 * s)))
def norm(x, p=.8): return x / max(1e-9, np.abs(x).max()) * p
def env(t, a, d, c=1.0): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d) ** c
def tone(t, f0, f1=None, k=1.0): f = f0 if f1 is None else f0 + (f1 - f0) * (t / t[-1]) ** k; return np.sin(TAU * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
def bell(t, f, d, parts=((1, 1), (2.0, .5), (2.76, .35), (5.4, .15), (8.9, .06))): return sum(a * np.sin(TAU * f * r * t + r) * np.exp(-t / (d / r ** .7)) for r, a in parts)
def sweep(x, f0, f1, q=.35, k=1.0):
    """Noise through a moving band: overlapping blocks."""
    n, h = 2048, 512; x = np.pad(x, (n, n)); out = np.zeros(len(x)); w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR); steps = range(0, len(x) - n, h)
    for i, s in enumerate(steps): c = f0 * (f1 / f0) ** ((i / max(1, len(steps) - 1)) ** k); out[s:s + n] += np.fft.irfft(np.fft.rfft(x[s:s + n] * w) * np.exp(-(np.log(np.maximum(fr, 1) / c) / q) ** 2), n)
    return norm(out[n:-n], 1)
def room(x, d=.8, wet=.25, lo=200, hi=4500):
    n = int(d * 2.2 * SR); ir = band(rng.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / SR / d * 3); ir /= np.sqrt((ir ** 2).sum()); m = len(x) + n; k = 1 << (m - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:m]; return np.pad(x, (0, n)) + wet * y
def pad(*xs): n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def at(x, s): return np.pad(x, (int(s * SR), 0))
def fit(x, d): n = int(d * SR); return np.pad(x, (0, max(0, n - len(x))))[:n]
def grains(d, n, f, g=1.0): # many short events; f(i) -> samples
    out = np.zeros(int(d * SR) + SR)
    for i in range(n): x = f(i); s = int(rng.uniform(0, 1) ** g * d * SR); x = x[:len(out) - s]; out[s:s + len(x)] += x
    return out
def thump(d=.35, f0=120, f1=38, k=.12): t = T(d); return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .04)) / SR) * env(t, .002, k)
def whoosh(d, f0, f1, a=.3): t = T(d); return sweep(noise(d), f0, f1) * np.interp(t / d, [0, a, 1], [0, 1, 0]) ** 1.5
def chime(fs, gap, d, spread=0): return pad(*[at(bell(T(d * 3), f, d) * .5, i * gap) for i, f in enumerate(fs)])
def crackle(d, n, lo=1500, hi=9000): return grains(d, n, lambda i: band(noise(.02), lo, hi) * env(T(.02), .0005, .004) * rng.uniform(.3, 1), 1.0)
def zap(d): t = T(d); g = np.repeat(rng.uniform(0, 1, int(d * 90) + 1), SR // 90 + 1)[:len(t)] ** 2; return (band(noise(d), 1200, 9000) * .5 + np.sign(np.sin(TAU * 55 * t + 6 * np.cumsum(g) / 900)) * .18) * g * env(t, .005, d / 2)
def rocks(d, n): return grains(d, n, lambda i: thump(.18, rng.uniform(150, 420), rng.uniform(70, 150), .04) * rng.uniform(.2, 1) + .5 * band(noise(.18), 300, 2600) * env(T(.18), .001, .03) * rng.uniform(.1, .7), 1.4)
def bubbles(d, n, lo=300, hi=1100): return grains(d, n, lambda i: (lambda f, t: np.sin(TAU * np.cumsum(f * (1 + 1.2 * t / t[-1])) / SR) * env(t, .006, .025))(rng.uniform(lo, hi), T(.09)) * rng.uniform(.2, .9))
def glass(d, n): return grains(d, n, lambda i: bell(T(.5), rng.uniform(1800, 6500), .09) * rng.uniform(.1, .6), 1.8)
def voice(t, f, form=((600, 90), (1040, 110), (2400, 160))): # sung vowel made of filtered pulses
    p = np.cumsum(np.broadcast_to(f, t.shape)) / SR; x = 2 * (p % 1) - 1; return spec(x, lambda q: sum(np.exp(-((q - c) / w) ** 2) for c, w in form))
def loop(d, f):
    """f(length) must be circular or is cross-faded over 1.5 s."""
    x = f(d + 1.5); n, m = int(d * SR), int(1.5 * SR); w = np.linspace(0, 1, m); y = x[:n].copy(); y[:m] = x[:m] * np.sqrt(w) + x[n:n + m] * np.sqrt(1 - w); return y
def long(d, f, parts=3):
    """A long loop out of several takes of the same place, each faded into the next and the last into the first: nothing comes back before d seconds."""
    m, n = int(1.5 * SR), int(d / parts * SR); w = np.sqrt(np.linspace(0, 1, m)); out = np.zeros(n * parts + m)
    for i in range(parts): x = np.asarray(f(d / parts + 1.5))[:n + m].copy(); x /= np.sqrt((x ** 2).mean()); x[:m] *= w; x[-m:] *= w[::-1]; out[i * n:i * n + len(x)] += x
    out[:m] += out[n * parts:]; return out[:n * parts]
def slow(n, per, lo=0.0, seed=0): t = np.arange(n) / n; r = np.random.default_rng(seed); x = sum(r.uniform(.4, 1) * np.sin(TAU * (k * t + r.uniform())) for k in range(1, max(2, int(n / SR / per)) + 1)); x = (x - x.min()) / (np.ptp(x) + 1e-9); return lo + (1 - lo) * x
def wind(d, c=420, seed=0, low=.25): x = noise(d); n = len(x); return norm(band(x, c * .5, c * 1.6, 1.4) * slow(n, 4, .2, seed) + .8 * band(noise(d), c * 1.6, c * 3, 2) * slow(n, 5, 0, seed + 1) ** 2 + low * band(noise(d), 40, 160), 1)
def bird(k=0): # short phrase
    y = []; 
    for i in range(rng.integers(2, 6)): d = rng.uniform(.05, .16); t = T(d); f = rng.uniform(2300, 4600); y += [np.sin(TAU * np.cumsum(f * (1 + rng.uniform(-.25, .25) * t / d + .05 * np.sin(TAU * 34 * t))) / SR) * np.sin(np.pi * t / d) ** 1.5, np.zeros(int(rng.uniform(.03, .12) * SR))]
    return np.concatenate(y)
def owl(): t = T(.42); h = lambda d, f: tone(T(d), f, f * .93) * np.sin(np.pi * T(d) / d) ** .8; return room(np.concatenate([h(.3, 390), np.zeros(int(.12 * SR)), h(.14, 380), np.zeros(int(.09 * SR)), h(.62, 395)]), 1.6, .5, 150, 1500)
def drip(): t = T(.16); return room(np.sin(TAU * np.cumsum(rng.uniform(700, 1300) * (1 + 1.6 * t / t[-1])) / SR) * env(t, .002, .03), 1.8, .5, 300, 5000)
def crow():
    y = []
    for i in range(3): t = T(.3); y += [band(np.sign(np.sin(TAU * np.cumsum(430 + 90 * np.sin(np.pi * t / .3) + 30 * rng.standard_normal(len(t))) / SR)), 700, 2600) * np.sin(np.pi * t / .3) ** .7, np.zeros(int(.16 * SR))]
    return room(np.concatenate(y), 1.4, .4)
S = {}
def snd(name, sub, src='players', far=0, vol=1.0, n=1, q=2, sr=44100, loop=False, level=None):
    def d(f): S[name] = dict(f=f, sub=sub, src=src, far=far, vol=vol, n=n, q=q, sr=sr, loop=loop, level=level); return f
    return d
def add(name, sub, f, **k):
    if name.startswith(('cast.', 'burst.')) and not name.startswith(('burst.dark_', 'burst.dread', 'burst.rank_up', 'burst.relic')): k['n'] = max(3, k.get('n', 1)) # never the same twice in a row
    snd(name, sub, **k)(f)

# ---- Voldemort. The voices are filtered noise in the shape of speech: no words, nothing recorded
def murmur(d, seed, low=False):
    """Whispering: breath through a mouth that changes its shape with every syllable."""
    r = np.random.default_rng(seed); n = int(d * SR); out = np.zeros(n); x = r.standard_normal(n); p = 0; k = .78 if low else 1
    while p < n - 2000:
        m = int(r.uniform(.07, .19) * SR); m = min(m, n - p); t = np.arange(m) / m; f1, f2, f3 = r.uniform(320, 850) * k, r.uniform(900, 2300) * k, r.uniform(2500, 3600) * k; hiss = r.random() < .3
        y = spec(x[p:p + m], (lambda q: np.exp(-((q - 5200) / 1500) ** 2) * .9) if hiss else (lambda q: .5 * np.exp(-((q - f1) / 130) ** 2) + np.exp(-((q - f2) / 180) ** 2) + .55 * np.exp(-((q - f3) / 260) ** 2))); out[p:p + m] += y / max(1e-9, np.abs(y).max()) * np.sin(np.pi * t) ** .8 * r.uniform(.4, 1); p += int(m * r.uniform(.75, 1.05)) + (int(r.uniform(.05, .2) * SR) if r.random() < .22 else 0)
    return out * np.interp(np.arange(n) / n, [0, .12, .8, 1], [0, 1, .9, 0])
def exhale(d, seed, c=700): r = np.random.default_rng(seed); n = int(d * SR); x = r.standard_normal(n); t = np.arange(n) / n; y = sweep(x, c * 1.5, c * .55, .55)[:n]; rattle = 1 - .45 * (np.sin(TAU * np.cumsum(23 + 6 * np.sin(TAU * t * 1.3)) / SR) > .55); return norm(y * rattle * np.interp(t, [0, .18, .5, 1], [0, 1, .6, 0]) ** 1.3, .8)
def drone_(d): # three low tones that never agree, and air under a door
    t = T(d); w = lambda f: np.round(f * d) / d; y = sum(a * np.sin(TAU * w(f) * t + 1.5 * np.sin(TAU * w(.09 * i + .06) * t) + i) for i, (f, a) in enumerate(((36.7, 1), (38.9, .8), (55.1, .5), (73.6, .28), (77.9, .22)))); return norm(y, .7) * (.75 + .25 * np.sin(TAU * w(.13) * t)) + .22 * band(noise(d), 90, 420) * slow(len(t), 5, .1, 4) + .05 * voice(t, w(110), ((420, 60), (760, 70), (2300, 90)))
_w, _b = iter(range(400, 500)), iter(range(500, 560))
add('dread.drone', None, lambda: loop(16, drone_), src='hostile', loop=True, vol=.9, q=1)
add('dread.whisper', 'Something whispers behind you', lambda: (lambda s: room(pad(.9 * murmur(1.5, s, True), at(.45 * murmur(1.1, s + 50), .3)), 1.0, .28, 300, 5000))(next(_w)), src='hostile', n=5, vol=.7)
add('dread.breath', 'Cold breath', lambda: room(exhale(1.7, next(_b)), .8, .22), src='hostile', n=3, vol=.7)
add('dread.heart', None, lambda: pad(thump(.3, 78, 40, .07), at(.7 * thump(.3, 66, 36, .06), .24)), src='hostile', vol=.9)
add('dread.candle', 'A candle goes out', lambda: pad(.7 * whoosh(.3, 900, 260, .12), .2 * exhale(.5, 77, 1500)), src='ambient', n=2, vol=.6)
add('burst.dark_arrival', 'Darkness gathers', lambda: room(pad(.9 * whoosh(1.5, 160, 1100, .8), .6 * murmur(1.5, 610, True), at(1.2 * thump(.9, 70, 26, .35), 1.05), at(.55 * exhale(1.5, 611, 520), 1.15)), 1.6, .3, 100, 3500), src='hostile', far=40)
add('burst.dark_step', 'Smoke rushes past', lambda: room(pad(whoosh(.55, 1300, 180, .1), .5 * thump(.4, 80, 30, .12), .3 * murmur(.6, 615, True)), .9, .25, 100, 4000), src='hostile', far=32, n=2)
add('burst.dark_surge', 'Darkness tears free', lambda: room(pad(1.3 * thump(1.1, 95, 24, .45), .9 * whoosh(1.2, 1500, 140, .08), .55 * voice(T(1.4), 92 + 26 * np.sin(TAU * 5.3 * T(1.4)) + 40 * np.exp(-T(1.4) / .2), ((520, 110), (980, 140), (2700, 240))) * env(T(1.4), .02, .4), .4 * murmur(1.3, 612)), 1.5, .3, 90, 4000), src='hostile', far=48)
add('burst.dread_end', 'The darkness lets go', lambda: room(pad(.8 * exhale(2.6, 613, 420), .35 * murmur(2.4, 614, True) * np.linspace(1, 0, int(2.4 * SR)) ** 1.5), 2.2, .4, 120, 3000), src='hostile', far=40)

# ---- the wand: one voice per kind of spell; pitch differs by spell
c = 'cast.'
add(c + 'bolt', 'Spell flies', lambda: pad(whoosh(.45, 700, 2600, .15), .5 * tone(T(.25), 900, 260) * env(T(.25), .004, .06)), n=2)
add(c + 'heavy', 'Spell roars', lambda: pad(whoosh(.55, 300, 1400, .12), .8 * thump(.4, 170, 55)), n=2)
add(c + 'charm', 'Charm rings', lambda: pad(.6 * whoosh(.5, 1200, 4200, .3), .6 * chime([880, 1318], .06, .22)), n=2)
add(c + 'blade', 'Spell cuts the air', lambda: pad(whoosh(.24, 2400, 6500, .2), .3 * bell(T(.4), 3100, .1)), n=2)
add(c + 'fire', 'Flames leap', lambda: pad(whoosh(.7, 260, 900, .2), .5 * crackle(.6, 40)))
add(c + 'water', 'Water jets', lambda: pad(.7 * whoosh(.7, 900, 2600, .25), .6 * bubbles(.6, 26)))
add(c + 'ice', 'Frost hisses', lambda: pad(.6 * whoosh(.6, 3000, 7000, .3), .5 * glass(.5, 14)))
add(c + 'nature', 'Leaves rustle', lambda: pad(grains(.5, 26, lambda i: band(noise(.05), 2500, 8000) * env(T(.05), .01, .015) * .6), .4 * chime([523, 659, 784], .07, .2)))
add(c + 'shield', 'Shield rises', lambda: (lambda t: pad(tone(t, 180, 420, .5) * np.sin(np.pi * t / .8) * .6, .4 * tone(t, 361, 843, .5) * np.sin(np.pi * t / .8), .5 * bell(T(.9), 1046, .3)))(T(.8)))
add(c + 'dark', 'Dark spell whispers', lambda: room(pad(whoosh(.8, 900, 180, .2), .6 * tone(T(.8), 92, 61) * env(T(.8), .05, .3), .3 * band(noise(.8), 2500, 6000) * slow(int(.8 * SR), .1, 0, 3)), .7, .3))
add(c + 'mind', 'Spell murmurs', lambda: room(voice(T(.9), 196 + 6 * np.sin(TAU * 5 * T(.9))) * np.sin(np.pi * T(.9) / .9), .8, .5))
add(c + 'music', 'Spell sings', lambda: chime([659, 784, 988], .08, .25))
add(c + 'door', 'Lock turns', lambda: pad(*[at(band(noise(.05), 900, 5000) * env(T(.05), .0005, .008) + .4 * bell(T(.05), 1900, .02), s) for s in (0, .09, .17)], .4 * at(bell(T(.6), 1175, .2), .2)))
add(c + 'heal', 'Healing spell glows', lambda: room(chime([523, 659, 784, 1046], .09, .5), 1, .3))
add(c + 'change', 'Shape shifts', lambda: pad(tone(T(.5), 260, 1040, 2) * np.sin(np.pi * T(.5) / .5) * .6, .5 * whoosh(.5, 500, 3000, .6), at(.6 * bell(T(.4), 1568, .12), .42)))
add(c + 'light', 'Wand lights up', lambda: pad(.5 * tone(T(.35), 700, 1400, .6) * env(T(.35), .02, .1), .6 * chime([1318, 1976], .05, .3)))
# ---- signatures: the famous spells are known by ear. cast.<spell> wins over the voice of its kind
def rise(d, f0, f1=None, k=1.0): t = T(d); return tone(t, f0, f1, k)
def soft(x, a=.01, b=.1): n = len(x); return x * np.minimum(1, np.arange(n) / max(1, a * SR)) * np.minimum(1, np.arange(n)[::-1] / max(1, b * SR))
def howl(d, f, form, grow=.15): t = T(d); return voice(t, f * (1 + .012 * np.sin(TAU * 5.6 * t)) * (1 + .02 * band(noise(d), .5, 9) ), form) * np.interp(t, [0, grow, d * .7, d], [0, 1, .7, 0])
add(c + 'avada_kedavra', 'The Killing Curse rushes', lambda: room(pad(soft(.9 * sweep(noise(1.1), 240, 4200, .3, .7), .02, .5), at(1.1 * thump(.9, 130, 27, .35), .1), .5 * soft(rise(1.1, 58, 49), .01, .6) * (1 + .6 * np.sign(rise(1.1, 31))), .35 * soft(sum(rise(1.1, f, f * .5, .6) for f in (1480, 1571, 1107)), .05, .7), .5 * zap(.8)), 1.3, .3, 90, 3500), far=40)
add(c + 'crucio', 'The Torture Curse tears', lambda: room(pad(.7 * howl(1.1, 148 + 70 * np.sin(TAU * 1.3 * T(1.1)), ((700, 120), (1180, 140), (2900, 260)), .05), .9 * zap(1.0), .5 * soft(np.sign(rise(1.0, 71, 88)) * .4 + rise(1.0, 2150, 2480), .03, .4) * slow(int(SR), .06, .1, 7), .4 * thump(.3, 150, 60)), .8, .3), far=32)
add(c + 'patronus', 'A Patronus breaks forth', lambda: room(pad(.5 * soft(whoosh(1.7, 300, 5200, .35)), chime([392, 587, 784, 1175, 1568], .085, .9), .5 * sum(howl(1.8, np.full(int(1.8 * SR), f), ((520, 90), (920, 120), (2600, 200)), .5) for f in (196, 293.7, 392)), at(.35 * thump(.7, 80, 40, .3), .35)), 2, .45), far=48)
add(c + 'expelliarmus', 'The Disarming Charm cracks', lambda: pad(1.0 * band(noise(.07), 900, 8000) * env(T(.07), .0005, .012), .8 * thump(.25, 260, 80, .07), at(whoosh(.32, 900, 3800, .15), .02), at(.5 * soft(rise(.3, 620, 1240, .5), .002, .2), .02), at(.3 * bell(T(.5), 1244, .12), .05)))
add(c + 'desmaius', 'The Stunning Spell flies', lambda: pad(.9 * thump(.3, 210, 62, .1), .8 * whoosh(.5, 1600, 420, .08), .6 * soft(rise(.42, 740, 185, .55), .002, .25) * (1 + .5 * rise(.42, 46)), .35 * crackle(.35, 16, 1800, 7000)))
add(c + 'incendio', 'A jet of fire roars', lambda: pad(1.1 * sweep(noise(1.1), 180, 620, .6) * np.interp(T(1.1), [0, .05, .5, 1.1], [0, 1, .75, 0]) * (.7 + .3 * slow(int(1.1 * SR), .08, 0, 5)), .6 * thump(.4, 110, 45, .16), .6 * crackle(1.0, 75, 1200, 7000), .35 * sweep(noise(1.1), 1400, 3000, .4) * env(T(1.1), .03, .3)))
add(c + 'lumos', 'Wand lights up', lambda: room(pad(.16 * band(noise(.03), 2000, 9000) * env(T(.03), .0005, .006), .6 * soft(rise(.5, 523, 1046, .4), .03, .3), at(.55 * chime([1568, 2349], .07, .45), .1), .18 * soft(whoosh(.5, 1500, 6000, .5))), .7, .25), vol=.8)
add(c + 'nox', 'Wand goes dark', lambda: room(pad(.6 * soft(rise(.42, 1046, 392, .7), .01, .25), at(.3 * thump(.15, 190, 90, .04), .3), .25 * soft(whoosh(.45, 4200, 600, .2))), .6, .25), vol=.7)
add(c + 'apparate', 'Someone twists away', lambda: pad(.9 * whoosh(.42, 180, 3600, .92) * (1 + .5 * rise(.42, 9, 34)), .5 * soft(rise(.42, 90, 430, 2.5), .05, .01), at(pad(1.3 * band(noise(.09), 500, 9000) * env(T(.09), .0003, .012), 1.0 * thump(.3, 320, 48, .07)), .41)), far=40)
add(c + 'protego', 'A shield springs up', lambda: room(pad(.7 * thump(.22, 170, 75, .06), .55 * soft(rise(.9, 220, 440, .25), .004, .6), .4 * soft(rise(.9, 331, 660, .25), .004, .6), .55 * bell(T(1.2), 880, .4, ((1, 1), (1.5, .6), (2.02, .5), (3.01, .25))), .35 * whoosh(.35, 900, 5200, .3)), .9, .28))
add(c + 'sectumsempra', 'Invisible blades', lambda: pad(*[at(pad(whoosh(.15, 3000, 9000, .2), .35 * bell(T(.35), 2700 + 260 * i, .07)), .075 * i) for i in range(4)], .4 * howl(.6, 120 - 40 * T(.6), ((500, 100), (1500, 200)), .03)))
add(c + 'reducto', 'The Reductor Curse hammers', lambda: pad(1.2 * thump(.4, 300, 44, .11), .9 * band(noise(.12), 400, 5000) * env(T(.12), .0005, .03), at(.7 * whoosh(.4, 2600, 300, .06), .03), at(.35 * rocks(.4, 10), .05)))
# ---- impacts
b = 'burst.'
add(b + 'impact', 'Spell hits', lambda: pad(thump(), .5 * band(noise(.25), 500, 5000) * env(T(.25), .001, .05), .3 * at(whoosh(.3, 2200, 600), .02)), n=3)
add(b + 'sparkle', 'Magic sparkles', lambda: glass(.35, 9) * .7, vol=.45, n=3)
add(b + 'shockring', 'Shock wave', lambda: pad(thump(.5, 150, 34, .2), .7 * whoosh(.5, 1800, 220, .05)), n=2)
add(b + 'explosion', 'Explosion', lambda: room(pad(thump(.8, 190, 30, .3), .9 * sweep(noise(1.1), 2600, 130) * env(T(1.1), .002, .28), .4 * at(rocks(.8, 18), .1)), 1, .3), far=64, n=2)
add(b + 'frost', 'Frost spreads', lambda: pad(glass(.8, 26), .5 * whoosh(.7, 2600, 6500, .1), .4 * crackle(.6, 24, 2500, 9000)))
add(b + 'water', 'Water splashes', lambda: pad(.8 * sweep(noise(.6), 2600, 800) * env(T(.6), .01, .14), .7 * bubbles(.6, 24)), n=2)
add(b + 'petals', 'Flowers open', lambda: pad(grains(.6, 26, lambda i: band(noise(.05), 2200, 7000) * env(T(.05), .012, .014) * .5), .5 * chime([784, 988, 1175], .07, .25)), vol=.7)
add(b + 'bubbles', 'Bubbles foam', lambda: bubbles(.8, 34, 500, 1900), vol=.6)
add(b + 'smoke_apparate', 'Someone apparates', lambda: pad(whoosh(.35, 300, 3200, .9), at(pad(thump(.25, 260, 60, .06), band(noise(.12), 900, 7000) * env(T(.12), .0005, .016)), .3)), far=32, n=2)
add(b + 'dust', 'Dust settles', lambda: pad(.6 * thump(.25, 100, 45), .6 * sweep(noise(.6), 1500, 400) * env(T(.6), .02, .15)), vol=.6, n=2)
add(b + 'runes', 'Runes hum', lambda: room(chime([392, 587, 440], .1, .35) * .8, 1, .4))
add(b + 'heal', 'Wounds close', lambda: room(chime([523, 659, 784, 1046, 1318], .11, .5) * .8, 1.2, .35), vol=.7)
add(b + 'revelio_wave', 'Something is revealed', lambda: room(pad(whoosh(1, 500, 3800, .4), .4 * bell(T(1.2), 1480, .5), .3 * at(bell(T(1), 2217, .4), .15)), 1.2, .4))
add(b + 'sun', 'Sunlight bursts', lambda: room(pad(.6 * thump(.4), whoosh(.9, 700, 5200, .15), .6 * chime([523, 659, 784, 1046], .02, .8)), 1.2, .35))
add(b + 'confetti', 'Confetti pops', lambda: pad(band(noise(.1), 600, 7000) * env(T(.1), .0005, .018), .5 * chime([1046, 1318, 1568], .06, .14)))
add(b + 'web_burn', 'Fire catches', lambda: pad(.8 * sweep(noise(.8), 400, 900) * env(T(.8), .05, .22), .7 * crackle(.9, 60)), n=2)
add(b + 'feather_light', 'Something floats', lambda: pad(.6 * whoosh(.7, 700, 1700, .4), .4 * chime([1175, 1568], .1, .3)), vol=.6)
add(b + 'rank_up', 'Rank rises', lambda: room(pad(chime([392, 494, 587, 784, 988], .11, .8), .5 * at(chime([392, 587, 784, 1175], 0, 1.1), .55), .3 * whoosh(.9, 400, 3000, .7)), 1.4, .35))
add(b + 'points', 'House points fall', lambda: glass(.7, 18) * .8)
add(b + 'relic_scream', 'A relic screams', lambda: (lambda t: room(pad(band(voice(t, 520 + 260 * np.sin(np.pi * t / 1.8) + 24 * np.sin(TAU * 7 * t), ((900, 160), (1700, 200), (3300, 300))) + .35 * voice(t, 551 + 250 * np.sin(np.pi * t / 1.8), ((800, 160), (1900, 200))), 300, 6000) * np.interp(t, [0, .15, 1.2, 1.8], [0, 1, .8, 0]), .6 * whoosh(1.8, 200, 900, .4), thump(.6, 90, 30, .3)), 1.6, .45))(T(1.8)), far=48)
add(b + 'mirror_crack', 'Glass cracks', lambda: pad(band(noise(.08), 2000, 9000) * env(T(.08), .0005, .012), glass(.8, 30)), n=2)
add(b + 'cut_strokes', 'Slash', lambda: pad(*[at(whoosh(.18, 2800, 7000, .25) * .9, i * .13) for i in range(3)]), n=2)
add(b + 'hex_flash', 'Ward holds', lambda: pad(.7 * bell(T(.8), 587, .22), .5 * bell(T(.8), 881, .2), .5 * thump(.2, 200, 90, .05)), n=2)
add(b + 'stone_creep', 'Limbs turn to stone', lambda: pad(grains(.8, 40, lambda i: band(noise(.04), 400, 2200) * env(T(.04), .002, .01) * rng.uniform(.3, .9)), .5 * tone(T(.8), 70, 110) * np.sin(np.pi * T(.8) / .8)))
add(b + 'shock_web', 'Sparks jump', lambda: zap(.5), n=2)
add(b + 'mist_ring', 'Mist rolls', lambda: whoosh(.9, 500, 900, .3) * .7, vol=.55)
add(b + 'green_flash', 'Green flash', lambda: np.concatenate([pad(sweep(noise(.55), 5000, 300) * env(T(.55), .004, .13), .9 * thump(.5, 230, 32, .22), .4 * tone(T(.5), 1300, 90, .5) * env(T(.5), .002, .1)), np.zeros(int(.2 * SR))]), far=48)
add(b + 'key_click', 'Lock clicks', lambda: pad(*[at(band(noise(.04), 900, 6000) * env(T(.04), .0005, .006) * v, s) for s, v in ((0, .5), (.12, .7), (.26, 1))], at(.5 * thump(.12, 320, 140, .03), .26)))
add(b + 'dial', 'Time slows', lambda: room(pad(*[at(bell(T(.2), 1400 - 90 * i, .03) * .6, sum(.1 + .035 * j for j in range(i))) for i in range(7)], .5 * tone(T(1.6), 330, 110, .6) * env(T(1.6), .1, .6)), 1, .3))
add(b + 'note_sparks', 'Notes jingle', lambda: chime(list(rng.permutation([659, 784, 880, 988, 1175])[:4]), .09, .2), vol=.6, n=3)
add(b + 'glass_ripple', 'Air shimmers', lambda: (lambda t: (np.sin(TAU * np.cumsum(900 + 60 * np.sin(TAU * 6 * t)) / SR) + .5 * np.sin(TAU * np.cumsum(1350 + 80 * np.sin(TAU * 5 * t)) / SR)) * np.sin(np.pi * t / .9) ** 2 * .5)(T(.9)), vol=.5)
add(b + 'pulse', 'Heart beats', lambda: pad(thump(.25, 90, 45, .09), at(.7 * thump(.25, 80, 42, .08), .2)), vol=.9)
add(b + 'bubble_pop', 'Bubble pops', lambda: pad(tone(T(.55), 240, 760, 2) * np.sin(np.pi * T(.55) / 1.1) * .5, at(band(noise(.05), 900, 6000) * env(T(.05), .0005, .009), .55)))
add(b + 'rubble', 'Stone breaks', lambda: pad(thump(.5, 140, 34, .2), rocks(1, 34), .4 * sweep(noise(.8), 1600, 260) * env(T(.8), .005, .2)), far=40, n=2)
add(b + 'cube_turn', 'Shape turns inside out', lambda: pad(*[at(bell(T(.25), 420 * 2 ** (i / 6), .06) * .5, i * .07) for i in range(8)], .4 * whoosh(.7, 400, 2400, .5)))
add(b + 'hole_grid', 'Matter vanishes', lambda: grains(.8, 30, lambda i: tone(T(.03), rng.uniform(500, 2200)) * env(T(.03), .001, .008) * .5) + 0)
add(b + 'chevrons', 'Force strikes', lambda: pad(whoosh(.16, 900, 6000, .5), at(pad(thump(.3, 220, 50, .1), .6 * band(noise(.2), 800, 7000) * env(T(.2), .0005, .04)), .1)), n=2)
add(b + 'glyph_line', 'A line is written', lambda: pad(grains(.7, 24, lambda i: band(noise(.05), 1800, 5000) * env(T(.05), .012, .012) * .5), .4 * tone(T(.8), 220, 330) * np.sin(np.pi * T(.8) / .8)))
add(b + 'rope_wrap', 'Ropes tighten', lambda: pad(*[at(whoosh(.2, 500, 1700, .4), i * .1) for i in range(3)], at(grains(.35, 14, lambda i: band(noise(.05), 250, 1100) * env(T(.05), .008, .014)), .28)))
add(b + 'firework', 'Firework', lambda: room(pad(thump(.4, 170, 45, .12), .8 * band(noise(.3), 500, 6000) * env(T(.3), .001, .07), at(crackle(1, 70, 2500, 9000) * .6, .3)), 1.5, .35), far=64, n=2)
add(b + 'clang', 'Metal clangs', lambda: bell(T(.9), rng.uniform(620, 760), .28, ((1, .6), (2.32, .8), (3.71, .6), (5.13, .4), (7.9, .25))), n=2)
add(b + 'ward_return', 'Ward throws the spell back', lambda: pad(.7 * bell(T(.8), 740, .25), .5 * bell(T(.8), 1109, .22), whoosh(.3, 700, 4600, .3)), vol=.95)
# ---- signs of danger (DESIGN 7.1)
add('tell.step', 'Low creak: step aside', lambda: (lambda t: norm(band(np.sign(np.sin(TAU * np.cumsum(38 + 26 * (t / .8) ** 2 + 5 * rng.standard_normal(len(t))) / SR)), 90, 700), .9) * np.interp(t, [0, .1, .7, .8], [0, .8, 1, 0]))(T(.8)), src='hostile', level=-15)
add('tell.ward', 'Rising hum: ward now', lambda: (lambda t: (tone(t, 150, 520, 1.6) + .5 * tone(t, 300, 1040, 1.6) + .25 * tone(t, 451, 1561, 1.6)) * np.interp(t, [0, .9, 1], [.15, 1, 0]) * .6)(T(1)), src='hostile', level=-15)
add('tell.open', 'Bell: strike now', lambda: room(bell(T(1.4), 1046, .6) + .5 * bell(T(1.4), 1568, .5), 1, .25), src='hostile', level=-15)
# ---- struggle, screen, sky
add('struggle.loop', 'Spells wrestle', lambda: loop(3, lambda d: norm(band(noise(d), 700, 5000) * slow(int(d * SR), .12, .3, 5) * .5 + tone(T(d), 110) * .5 + tone(T(d), 165.3) * .3 + np.sign(tone(T(d), 55)) * .15, 1)), loop=True, vol=.7)
add('struggle.win', None, lambda: loop(4, lambda d: norm(sum(tone(T(d), f) * a for f, a in ((220, .6), (330.5, .5), (441, .4), (661, .25), (883, .15))) * (.7 + .3 * tone(T(d), 7)) + .5 * band(noise(d), 2500, 8000) * slow(int(d * SR), .1, .2, 15), 1)), loop=True, vol=.7)
add('struggle.lose', None, lambda: loop(4, lambda d: norm(np.tanh(2.2 * tone(T(d), 41)) * .32 + tone(T(d), 58.3) * .7 + tone(T(d), 61.9) * .6 + .8 * band(noise(d), 120, 700) * slow(int(d * SR), .18, .1, 16) + .25 * fit(crackle(d, 90, 900, 5000), d), 1)), loop=True, vol=.7)
add('struggle.end', 'The knot bursts', lambda: room(pad(thump(.6, 200, 36, .25), sweep(noise(.8), 5000, 300) * env(T(.8), .003, .2), .4 * bell(T(1), 880, .4)), 1, .3))
add('screen.shock', 'A jolt', lambda: pad(thump(.7, 80, 26, .35), .5 * tone(T(1.6), 3900, 3600) * env(T(1.6), .01, .5) * .4), src='ambient')
add('screen.vision', 'A foreign memory', lambda: room(pad(whoosh(1.5, 200, 1600, .8), .5 * voice(T(1.5), 147) * np.sin(np.pi * T(1.5) / 1.5)), 1.4, .5), src='ambient')
add('screen.mirror_break', 'A mirror shatters', lambda: room(pad(thump(.3, 200, 60, .08), band(noise(.12), 1500, 9500) * env(T(.12), .0005, .02), glass(1.8, 80)), 1, .3), src='ambient')
add('mark.rise', 'A dark sign rises', lambda: (lambda t: room(pad(thump(1.6, 70, 24, .8), whoosh(4, 120, 700, .5) * .7, .6 * sum(voice(t, f) for f in (98, 116.5, 147)) * np.sin(np.pi * t / 4) ** 1.5), 2, .5, 80, 3000))(T(4)), src='weather', far=256, sr=32000)
add('mark.piece', 'The dark sign tears', lambda: room(pad(sweep(noise(1), 400, 2600) * env(T(1), .05, .3), .5 * chime([587, 784], .08, .5)), 1.5, .4), src='weather', far=128)
# ---- places (loops) and moods
P = dict(src='ambient', loop=True, q=0, sr=24000)
add('place.castle', '', lambda: long(45, lambda d: norm(wind(d, 260, 11) * .5 + .25 * fit(grains(d, 6, lambda i: thump(.3, 120, 70, .05) * .4), d) + .12 * fit(grains(d, 50, lambda i: band(noise(.02), 1500, 6000) * env(T(.02), .0005, .004)), d), 1)), **P)
add('place.dungeon', '', lambda: long(45, lambda d: norm(band(noise(d), 40, 180) * .8 + .5 * fit(grains(d - 3, 7, lambda i: drip()), d) + .1 * wind(d, 200, 21), 1)), **P)
add('place.forest', '', lambda: long(48, lambda d: norm(wind(d, 520, 31) * .6 + .5 * band(noise(d), 2500, 7000) * slow(int(d * SR), 3, 0, 33) ** 2 * .3 + .3 * fit(grains(d - 2, 5, lambda i: band(noise(.08), 400, 2500) * env(T(.08), .001, .012)), d), 1)), **P)
add('place.lake', '', lambda: long(45, lambda d: norm(band(noise(d), 300, 1400) * slow(int(d * SR), 2.2, .1, 41) ** 2 * .7 + .25 * fit(grains(d - 1, 30, lambda i: bubbles(.1, 2, 250, 700)), d) + .2 * wind(d, 380, 42), 1)), **P)
add('place.chamber', '', lambda: long(48, lambda d: norm(band(noise(d), 30, 110) + .35 * sum(tone(T(d), f) for f in (55, 58.4, 82.6)) * slow(int(d * SR), 5, .3, 51) + .4 * fit(grains(d - 4, 5, lambda i: drip()), d) + .15 * band(noise(d), 3000, 6500) * slow(int(d * SR), 3, 0, 52) ** 4, 1)), **P)
add('place.village', '', lambda: long(45, lambda d: norm(wind(d, 340, 61) * .7 + .12 * fit(grains(d - 2, 8, lambda i: bell(T(.6), rng.uniform(1200, 2400), .12)), d), 1)), **P)
add('mood.wind', '', lambda: long(45, lambda d: wind(d, 620, 71)), **P)
add('mood.choir', '', lambda: long(48, lambda d: norm(sum(voice(T(d), f * (1 + .004 * np.sin(TAU * v * T(d)))) * slow(int(d * SR), 6, .3, i) for i, (f, v) in enumerate(((73.4, .23), (110, .31), (116.5, .27), (174.6, .19)))) + .02 * wind(d, 300, 81), 1)), **P)
add('mood.clock', '', lambda: (lambda x: norm(x, 1))(sum(np.roll(np.pad(room(band(noise(.05), 700, 4500) * env(T(.05), .0004, .006) * (1 if i % 2 else .8) + .3 * bell(T(.05), 900 if i % 2 else 1100, .01), .8, .4), (0, 8 * SR))[:8 * SR], i * SR) for i in range(8))), **P)
add('mood.crowd', '', lambda: long(42, lambda d: norm(sum(band(voice(T(d), f * slow(int(d * SR), .6, .85, i)), 250, 1800) * slow(int(d * SR), .8, .1, i + 20) for i, f in enumerate(rng.uniform(110, 330, 12))) + .4 * band(noise(d), 400, 1500) * slow(int(d * SR), 2, .4, 9), 1)), **P)
add('mood.note', '', lambda: long(42, lambda d: (sum(a * np.sin(TAU * f * T(d)) for f, a in ((440, 1), (880, .3), (660, .18), (441.1, .6)))) * .4 * slow(int(d * SR), 6, .6, 3)), **P)
E1 = dict(src='ambient', sr=32000, q=1)
add('mood.birds', 'Birds sing', lambda: room(grains(2, 3, lambda i: bird() * rng.uniform(.3, .8)), .8, .2), n=4, **E1)
add('mood.owl', 'Owl calls', owl, n=2, **E1)
add('mood.crow', 'Crow caws', crow, **E1)
add('mood.bell', 'Tower bell tolls', lambda: room(bell(T(6), 196, 2.6, ((.5, .5), (1, 1), (1.19, .7), (1.5, .4), (2, .6), (2.74, .3), (4.1, .15))), 2.5, .4, 80, 3000), src='ambient', far=160, sr=32000, q=1)
add('mood.thunder', 'Thunder rolls', lambda: (lambda t: norm(band(noise(5), 25, 260, 1.2) * np.interp(t, [0, .2, .5, 1.1, 1.5, 5], [0, 1, .5, .9, .4, 0]) + .15 * band(noise(5), 200, 900) * np.interp(t, [0, .15, .6, 5], [0, 1, .1, 0]), 1))(T(5)), src='weather', n=2, sr=32000, q=1)
add('mood.shutter', 'A shutter bangs', lambda: room(pad(thump(.2, 240, 90, .05), band(noise(.1), 300, 2500) * env(T(.1), .001, .02), at(.6 * thump(.2, 220, 85, .05), .35)), 1.2, .5), **E1)
add('mood.far_impact', 'Distant impact', lambda: room(band(pad(thump(1.2, 90, 28, .5), .5 * at(rocks(1, 14), .2)), 25, 500), 2, .6, 50, 700), n=2, **E1)
add('mood.drip', 'Water drips', drip, n=3, **E1)

# single sounds of a place, heard now and then from somewhere near
add('place.stairs', 'A staircase grinds', lambda: room(pad(band(np.sign(tone(T(2.4), 33, 41)) * .3 + noise(2.4) * .5, 60, 480) * np.interp(T(2.4), [0, .3, 2, 2.4], [0, 1, .8, 0]) * (.6 + .4 * slow(int(2.4 * SR), .12, 0, 8)), at(1.1 * thump(.5, 90, 34, .14), 2.25)), 2.2, .5, 60, 2500), n=3, **E1)
add('place.portraits', 'Portraits murmur', lambda: room(pad(*[at(band(murmur(1.6, int(rng.integers(1e6)), i == 0), 250, 2600) * (.9 if i == 0 else .5), i * .4) for i in range(2)]), 1.5, .6, 200, 2600), n=4, vol=.7, **E1)
add('place.choir', 'A choir practises far away', lambda: room(band(pad(*[at(sum(howl(1.5, np.full(int(1.5 * SR), f), ((560, 90), (980, 120), (2500, 200)), .35) for f in fs), i * 1.25) for i, fs in enumerate(((220, 277.2, 329.6), (196, 246.9, 293.7), (174.6, 220, 261.6), (220, 277.2, 329.6)))]), 120, 1500), 3.2, .9, 150, 1600), n=2, vol=.6, **E1)
add('place.step', 'Footsteps echo', lambda: room(pad(*[at(pad(.8 * thump(.1, 210, 95, .025), .3 * band(noise(.05), 500, 2600) * env(T(.05), .001, .01)) * rng.uniform(.6, 1) * (1 - i * .09), i * rng.uniform(.46, .52)) for i in range(7)]), 2, .7, 150, 2200), n=3, vol=.6, **E1)
add('place.lap', 'Water laps at the shore', lambda: pad(*[at(band(noise(.8), 250, 1700) * np.sin(np.pi * T(.8) / .8) ** 2 * rng.uniform(.4, 1), i * .55) for i in range(3)], .5 * bubbles(1.6, 12, 260, 700)), n=3, **E1)
add('place.twig', 'Something moves in the trees', lambda: room(pad(*[at(band(noise(.05), 700, 4500) * env(T(.05), .0005, .009) * rng.uniform(.4, 1), x) for x in np.sort(rng.uniform(0, .9, 4))], .4 * grains(1.1, 30, lambda i: band(noise(.06), 1800, 7000) * env(T(.06), .015, .015) * .5)), 1.2, .35), n=3, **E1)
add('place.stone', 'Something stirs deep down', lambda: room(pad(.9 * band(noise(1.8), 40, 260) * np.sin(np.pi * T(1.8) / 1.8) ** 1.5, at(rocks(.5, 7) * .5, .9)), 3, .8, 50, 900), n=3, **E1)
add('place.door', 'A shop bell rings', lambda: room(pad(.5 * thump(.15, 190, 85, .04), at(.5 * chime([2093, 2637, 2093], .12, .2), .08)), .9, .35), n=2, **E1)

def render(name):
    s = S[name]; files = []
    for i in range(s['n']):
        global rng; rng = np.random.default_rng(zlib.crc32(f'{name}/{i}'.encode())); x = np.asarray(s['f'](), float)
        if not s['loop']: k = np.nonzero(np.abs(x) > np.abs(x).max() * .004)[0]; x = x[:k[-1] + 1]; m = min(len(x), int(.02 * SR)); x[-m:] *= np.linspace(1, 0, m)
        x -= x.mean(); x = norm(x, .5 if s['loop'] else .8)
        if s['n'] > 1 and name.startswith(('cast.', 'burst.')) and i: k = (1, .93, 1.07)[i % 3]; x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x) # the takes differ in pitch too
        if s['level']: # loudness of the sounding part, for signals that must be heard through a fight
            for _ in range(12): a = x[np.abs(x) > np.abs(x).max() * .05]; x = np.tanh(x * 10 ** (s['level'] / 20) / np.sqrt((a ** 2).mean()) * 1.02); x *= min(1, .92 / np.abs(x).max())
        assert np.isfinite(x).all() and np.abs(x).max() > .1, name
        f = name.replace('.', '_') + (f'_{i}' if s['n'] > 1 else ''); files.append(f)
        cmd = [FF, '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-ar', str(s['sr']), '-c:a', 'libvorbis', '-q:a', str(s['q']), str(OUT / (f + '.ogg'))]
        subprocess.run(cmd, input=x.astype('<f4').tobytes(), check=True)
    return files

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); want = sys.argv[1:] or list(S); js = {}; lang = {}
    for name, s in S.items():
        f = render(name) if name in want else [name.replace('.', '_') + (f'_{i}' if s['n'] > 1 else '') for i in range(s['n'])]; e = {}
        if s['sub']: key = 'subtitles.hogwarts_saga.vfx.' + name; e['subtitle'] = key; lang[key] = s['sub']
        def entry(x):
            o = {'name': 'hogwarts_saga:fx/' + x}
            if s['vol'] != 1: o['volume'] = s['vol']
            if s['far']: o['attenuation_distance'] = s['far']
            if s['loop']: o['stream'] = True
            return o if len(o) > 1 else o['name']
        e['sounds'] = [entry(x) for x in f]; js['vfx.' + name] = e
    if not sys.argv[1:]:
        keep = {n.replace('.', '_') + (f'_{i}' if s['n'] > 1 else '') for n, s in S.items() for i in range(s['n'])}
        for p in OUT.glob('*.ogg'):
            if p.stem not in keep: p.unlink()
    (A / 'sounds.json').write_text(json.dumps(js, indent=1, ensure_ascii=False) + '\n', 'utf-8')
    (A / 'lang').mkdir(exist_ok=True); lf = A / 'lang/en_us.json'; old = json.loads(lf.read_text('utf-8')) if lf.exists() else {}
    lf.write_text(json.dumps({**{k: v for k, v in old.items() if not k.startswith('subtitles.')}, **lang}, indent=1, ensure_ascii=False) + '\n', 'utf-8')
    src = {'players': 'PLAYERS', 'hostile': 'HOSTILE', 'ambient': 'AMBIENT', 'weather': 'WEATHER'}
    (M / 'java/dev/saga/vfx/SoundList.java').write_text('package dev.saga.vfx;\n\nimport java.util.Map;\nimport net.minecraft.sounds.SoundSource;\nimport static java.util.Map.entry;\n\n/** Sound events of this module. GENERATED by gen/sounds.py: do not edit. */\nfinal class SoundList {\n    private SoundList() {}\n    static final Map<String, SoundSource> ALL = Map.ofEntries(\n' + ',\n'.join(f'            entry("vfx.{n}", SoundSource.{src[s["src"]]})' for n, s in S.items()) + ');\n}\n', 'utf-8')
    size = sum(p.stat().st_size for p in OUT.glob('*.ogg')); print(len(S), 'events,', len(list(OUT.glob('*.ogg'))), 'files,', size // 1024, 'KiB')
