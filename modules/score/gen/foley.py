#!/usr/bin/env python3
"""Everything of this module that is not music: the sound of places, and the actions that were silent or borrowed an unfitting sound of the game. Nothing is sampled.
python gen/foley.py [name ...] writes assets/hogwarts_saga/sounds/score/fx/*.ogg (mono, so that the game can place them). gen/data.py turns the table S into sounds.json, subtitles and Java."""
import sys, zlib
from pathlib import Path
import numpy as np
import sound
SR, TAU = sound.SR, 2 * np.pi
OUT = Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga/sounds/score/fx'
rng = np.random.default_rng(1)

# ---------- bricks
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def spec(x, g): X = np.fft.rfft(x); return np.fft.irfft(X * g(np.fft.rfftfreq(len(x), 1 / SR)), len(x))
def band(x, lo, hi, s=2.0): return spec(x, lambda f: 1 / (1 + (lo / np.maximum(f, 1)) ** (2 * s)) / (1 + (f / hi) ** (2 * s)))
def unit(x): return x / max(1e-9, np.abs(x).max())
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def curve(t, *k): return np.interp(t / max(t[-1], 1e-9), [a for a, _ in k], [b for _, b in k])
def pad(*xs): n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def at(x, s): return np.pad(x, (int(s * SR), 0))
def seq(*pairs): return pad(*[at(x, s) for s, x in pairs])
def tone(t, *k): return np.sin(TAU * np.cumsum(curve(t, *k)) / SR)
def thump(d, f0, f1, k): t = T(d); return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .03)) / SR) * env(t, .002, k)
def modes(d, f, parts, k): t = T(d); return sum(a * np.sin(TAU * f * r * t + 2.1 * r) * np.exp(-t / (k * q)) for r, a, q in parts) * np.minimum(1, t / .0008)
def bell(d, f, k): return modes(d, f, ((1, 1, 1), (2.0, .5, .6), (2.76, .35, .45), (5.4, .16, .25), (8.9, .06, .15)), k)
def glass(d, f, k): return modes(d, f, ((1, 1, 1), (2.32, .45, .7), (4.25, .3, .4), (6.6, .15, .25)), k)
def metal(d, f, k): return modes(d, f, ((1, 1, 1), (1.47, .8, .8), (2.09, .7, .7), (2.56, .5, .5), (3.92, .4, .35), (5.3, .25, .25)), k)
def woodk(d, f, k): return modes(d, f, ((1, 1, 1), (2.57, .5, .6), (4.3, .25, .35)), k) + .25 * band(noise(d), 400, 3500) * env(T(d), .0006, .008)
def moving(x, pts, q=.35):
    """Noise through a band whose middle follows pts."""
    n, h = 1024, 256; L = len(x); x = np.pad(x, (n, n)); out = np.zeros(len(x)); w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR); st = range(0, len(x) - n, h)
    for s in st: c = np.exp(np.interp(s / max(1, st[-1]), np.linspace(0, 1, len(pts)), np.log(pts))); out[s:s + n] += np.fft.irfft(np.fft.rfft(x[s:s + n] * w) * np.exp(-(np.log(np.maximum(fr, 1) / c) / q) ** 2), n)
    return unit(out[n:n + L])
def swish(d, *pts, top=.3, q=.4, p=1.5): return moving(noise(d), pts, q) * curve(T(d), (0, 0), (top, 1), (1, 0)) ** p
def hold(d, a=.05, r=.2): t = T(d); return np.minimum(1, t / a) * np.minimum(1, (d - t) / r) ** 1.3
def wander(n, per, lo=0.0, seed=0):
    """Slow periodic rise and fall: starts where it ends."""
    r = np.random.default_rng(seed); t = np.arange(n) / n; x = sum(r.uniform(.4, 1) * np.sin(TAU * (k * t + r.uniform())) for k in range(1, max(2, int(n / SR / per)) + 1)); return lo + (1 - lo) * (x - x.min()) / (np.ptp(x) + 1e-9)
def room(x, d=.8, wet=.3, lo=150, hi=4000, seed=7):
    n = int(d * 1.3 * SR); r = np.random.default_rng(seed); ir = band(r.standard_normal(n), lo, hi) * np.exp(-6.9 * np.arange(n) / SR / d); ir /= np.sqrt((ir ** 2).sum()); m = len(x) + n; k = 1 << (m - 1).bit_length(); return np.pad(x, (0, n)) + wet * np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:m]
def crack(lo=1200, hi=8000, k=.003): return band(noise(.03), lo, hi) * env(T(.03), .0004, k)
def grit(d, n, lo, hi, k=.012, g=1.0): # many small grains inside d
    out = np.zeros(int((d + .15) * SR))
    for s in d * rng.uniform(0, 1, n) ** g: x = band(noise(.1), lo, hi) * env(T(.1), .0008, k) * rng.uniform(.15, 1); i = int(s * SR); out[i:i + len(x)] += x
    return out
def bubble(f, k=.03): t = T(.16); return np.sin(TAU * np.cumsum(f * (1 + .9 * t / t[-1])) / SR) * env(t, .004, k)
def paper(d, n=18, lo=1500, hi=9000): # a sheet that moves: dense crackle over a soft hiss
    return grit(d, n, lo, hi, .006) + .35 * band(noise(d + .15), lo, hi * .8) * np.pad(curve(T(d), (0, 0), (.25, 1), (.6, .5), (1, 0)), (0, int(.15 * SR) + 1))[:int((d + .15) * SR)]
def creak(d, f0, f1, rough=.5, body=(420, 900, 1700)):
    """Stick and slip: a hinge or a board under weight."""
    t = T(d); rate = curve(t, (0, f0), (.5, f1), (1, f0 * .8)) * (1 + .25 * wander(len(t), .08, -1, int(rng.integers(1e6)))); ph = np.cumsum(rate) / SR; p = np.diff(np.floor(ph), prepend=0) * rng.uniform(1 - rough, 1, len(t)); kx = T(.03); k = sum(np.sin(TAU * b * kx) * np.exp(-kx / (.004 + 2 / b)) for b in body); m = 1 << (len(p) + len(k)).bit_length(); return unit(np.fft.irfft(np.fft.rfft(p, m) * np.fft.rfft(k, m), m)[:len(p)]) * hold(d, .05, d * .3)
def grind(d, lo=60, hi=520, rate=14): # stone over stone
    t = T(d); x = band(noise(d), lo, hi) * (.55 + .45 * np.abs(np.sin(np.pi * np.cumsum(rate * (1 + .3 * wander(len(t), .2, -1, 5))) / SR))) + .35 * np.pad(grit(d - .15, int(d * 45), 300, 2400, .01), (0, 9))[:len(t)]; return unit(x) * hold(d, .12, .15)
VOW = ((650, 1080, 2450), (400, 2000, 2600), (300, 870, 2240), (450, 800, 2830), (570, 1750, 2500))
def babble(d, f0, seed, lively=.5, rate=5.2, close=True):
    """Speech without words: pulses through a mouth that changes with each syllable, with pauses and a tune."""
    r = np.random.default_rng(seed); n = int(d * SR); out = np.zeros(n); p = 0
    while p < n - 3000:
        m = min(int(r.uniform(.6, 1.4) / rate * SR), n - p); t = np.arange(m) / m; f = f0 * 2 ** (lively * (r.uniform(-.35, .5) + r.uniform(-.3, .3) * t)); ph = np.cumsum(f * (1 + .01 * np.sin(TAU * 6 * t * m / SR))) / SR; x = 2 * (ph % 1) - 1 + .10 * r.standard_normal(m); a, b, c = VOW[r.integers(5)]; k = f0 / 130 if f0 > 200 else 1; k = min(1.25, k ** .4)
        y = spec(x, lambda q: np.exp(-((q - a * k) / 110) ** 2) + .55 * np.exp(-((q - b * k) / 150) ** 2) + .22 * np.exp(-((q - c * k) / 220) ** 2)); out[p:p + m] += y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t) ** .6 * r.uniform(.45, 1); p += int(m * .97) + (int(r.uniform(.12, .45) * SR) if r.random() < .2 else 0)
    return out
def laugh(f0, n, seed): r = np.random.default_rng(seed); return seq(*[(i * .155 + r.uniform(0, .02), babble(.14, f0 * (1.25 - .05 * i), seed + i, .1, 9) * (1 - i / n * .6)) for i in range(n)])
def clop(f=300): return pad(woodk(.12, f, .018), .4 * thump(.1, 130, 70, .02), .3 * crack(800, 3500, .006))
def step(hard=1.0): return pad(.8 * thump(.1, 190, 85, .02), hard * .35 * band(noise(.06), 600, 3200) * env(T(.06), .001, .009))
def bird_call(d, f0, f1, wob=0.0): t = T(d); return np.sin(TAU * np.cumsum(curve(t, (0, f0), (.5, f1), (1, f0)) * (1 + wob * np.sin(TAU * 30 * t))) / SR) * np.sin(np.pi * t / d) ** 1.4
def flap(n=3, gap=.13, lo=150, hi=1400): return seq(*[(i * gap * rng.uniform(.9, 1.1), swish(.14, hi * rng.uniform(.7, 1), lo * 2, top=.25, q=.7) * (1 - .15 * i)) for i in range(n)])

class Ring:
    """A loop: what runs over its end comes back at its beginning, so there is no seam to hide."""
    def __init__(s, d): s.n = int(d * SR); s.x = np.zeros(s.n); s.d = d
    def put(s, x, when, g=1.0): i = (int(when * SR) + np.arange(len(x))) % s.n; np.add.at(s.x, i, g * x); return s
    def air(s, lo, hi, g, per=0, low=.3, seed=0, p=1.0): x = band(noise(s.d), lo, hi); x /= x.std(); s.x += g * x * (wander(s.n, per, low, seed) ** p if per else 1); return s
    def some(s, n, f, g=(.3, 1)): # n events anywhere, never two at once by much
        for i in range(n): s.put(f(i), (i + rng.uniform(0, .9)) * s.d / n, rng.uniform(*g))
        return s
    def hall(s, d, wet, lo=150, hi=3500): y = room(s.x, d, wet, lo, hi)[s.n - 1 + 1:]; x = room(s.x, d, wet, lo, hi)[:s.n]; x[:len(y)] += y[:s.n]; s.x = x; return s

S = {}
def add(name, sub, f, src='blocks', level=-23, n=1, far=0, loop=False, q=2.0, sr=44100, lo=0): S[name] = dict(f=f, sub=sub, src=src, level=level, n=n, far=far, loop=loop, q=q, sr=sr, lo=lo)

# ---------- places: loops. level is the loudness of the file; how loud it is in the world is decided in client/Ears.java
L = dict(src='ambient', loop=True, q=1.0, sr=32000)
add('amb.fire', 'Fire crackles', lambda: Ring(19).air(45, 160, .5, 1.1, .5, 1).air(200, 900, .16, .5, .2, 2).some(95, lambda i: crack(900, 7000, rng.uniform(.0015, .006)), (.3, 2.6)).some(16, lambda i: seq(*[(k * .021 * rng.uniform(.6, 1.4), crack(700, 5000, .004) * .8 ** k) for k in range(rng.integers(2, 6))]), (.8, 2.2)).some(5, lambda i: thump(.14, 140, 60, .03), (.6, 1.4)).x, level=-27, **L)
add('amb.cauldron', 'A cauldron simmers', lambda: Ring(16).air(60, 260, .25, .8, .4, 3).some(120, lambda i: bubble(rng.uniform(160, 520), rng.uniform(.02, .05)), (.2, 1)).some(14, lambda i: pad(bubble(rng.uniform(90, 150), .07), .2 * crack(1500, 5000, .01)), (.8, 1.5)).x, level=-28, **L)
add('amb.fountain', 'Water splashes in a fountain', lambda: Ring(17).air(500, 2600, .5, .5, .6, 4).air(2600, 8000, .25, .4, .5, 5).some(190, lambda i: bubble(rng.uniform(500, 1900), rng.uniform(.01, .025)), (.3, 1.3)).x, level=-28, **L)
add('amb.shore', 'Water laps at the stones', lambda: Ring(31).air(60, 300, .12, 3, .4, 6).some(13, lambda i: pad(band(noise(1.9), 260, 1900) * curve(T(1.9), (0, 0), (.3, 1), (.5, .5), (1, 0)) ** 1.6 * 1.6, at(.7 * seq(*[(k * .07, bubble(rng.uniform(350, 1000), .02) * rng.uniform(.2, 1)) for k in range(9)]), .5)), (.35, 1)).x, level=-29, **L)
add('amb.clock', 'Great wheels tick', lambda: (lambda r: [r.put(room(pad(woodk(.09, 210 if i % 2 else 260, .02), .5 * metal(.25, 640 if i % 2 else 760, .05), .5 * crack(1200, 5000, .004)), .7, .35, 120, 3000), i * 1.0) for i in range(12)] and r.some(4, lambda i: room(grit(.5, 12, 500, 2500, .01) * .4, .6, .3)).x)(Ring(12)), level=-27, **L)
add('amb.hall', 'Many voices fill the hall', lambda: (lambda r: [r.put(band(babble(rng.uniform(1.4, 3.2), f, int(rng.integers(1e6)), .6), 150, 2600), rng.uniform(0, r.d), rng.uniform(.25, 1)) for f in np.concatenate([rng.uniform(190, 300, 46), rng.uniform(100, 160, 20)])] and r.some(44, lambda i: glass(.22, rng.uniform(1900, 4200), .03) if i % 3 else metal(.2, rng.uniform(1400, 2600), .025), (.05, .25)).some(7, lambda i: laugh(rng.uniform(220, 330), 5, int(rng.integers(1e6))), (.3, .6)).hall(2.4, 1.1, 150, 2800).x)(Ring(37)), level=-27, **L)
add('amb.tavern', 'A full taproom', lambda: (lambda r: [r.put(band(babble(rng.uniform(1.2, 3), f, int(rng.integers(1e6)), .7), 130, 1500), rng.uniform(0, r.d), rng.uniform(.3, 1)) for f in np.concatenate([rng.uniform(95, 160, 24), rng.uniform(180, 260, 16)])] and r.some(24, lambda i: glass(.25, rng.uniform(900, 1900), .04), (.1, .4)).some(7, lambda i: laugh(rng.uniform(120, 240), 6, int(rng.integers(1e6))), (.4, .8)).some(12, lambda i: woodk(.14, rng.uniform(150, 260), .025), (.3, .8)).hall(.7, .5, 120, 1800).x)(Ring(29)), level=-28, **L)
add('amb.tower_wind', 'Wind moans round the towers', lambda: Ring(41).air(140, 520, .5, 4, .15, 7, 1.4).air(480, 760, .32, 3, 0, 8, 2.2).air(900, 1250, .09, 3, 0, 9, 3).air(40, 130, .35, 5, .3, 10).x, level=-28, **L)
add('amb.hall_air', 'The old stones breathe', lambda: (lambda r: [r.put(room(x, 2.8, 1.2, 120, 1800), t) for t, x in ((3, .5 * thump(.3, 90, 60, .07)), (11, .25 * creak(1.1, 11, 17)), (19, .35 * step(.5)), (19.5, .28 * step(.5)), (20, .22 * step(.5)), (29, .4 * thump(.5, 70, 45, .12)))] and r.x)(Ring(37).air(50, 180, .05, 5, .4, 11).air(300, 620, .018, 4, .1, 12)), level=-31, **L)
add('amb.rain_glass', 'Rain beats on the windows', lambda: Ring(23).air(300, 1100, .16, 2, .5, 13).air(1800, 7500, .17, 1.3, .45, 14).some(430, lambda i: pad(glass(.05, rng.uniform(1700, 3900), .005) * .5, crack(1800, 9000, .002)), (.15, 1.1)).some(9, lambda i: swish(.9, 700, 2400, 900, top=.4, q=.6) * .5, (.3, .9)).x, level=-27, **L)
add('amb.crickets', 'Crickets sing', lambda: (lambda r: [r.put(seq(*[(k * .052, np.sin(TAU * f * T(.03)) * np.sin(np.pi * T(.03) / .03) ** 2) for k in range(n)]), t, g) for f, per, n, g, o in ((4150, 1.25, 3, .5, 0), (4420, 1.6667, 4, .3, .4), (3900, 2.5, 7, .2, .9)) for t in np.arange(o, 20 + o - 1e-6, per)] and r.x)(Ring(20)), level=-33, **{**L, 'sr': 44100})
add('amb.steam', 'An engine waits under steam', lambda: (lambda r: [r.put(pad(swish(.55, 900, 2600, 1100, top=.15, q=.9) * .8, .9 * thump(.3, 75, 42, .08), at(.35 * metal(.3, 310, .04), .05)), t) for t in np.arange(0, 20, 2.5)] and r.some(5, lambda i: band(noise(1.3), 2500, 9000) * hold(1.3, .2, .9) * .5).some(8, lambda i: metal(.5, rng.uniform(500, 900), .07) * .18).x)(Ring(20).air(60, 240, .2, 2, .6, 15).air(1500, 6000, .05, 3, .4, 16)), level=-27, **L)
add('amb.greenhouse', 'Leaves stir by themselves', lambda: Ring(27).air(2500, 7000, .02, 3, .1, 17).some(20, lambda i: grit(rng.uniform(.3, .9), 26, 1800, 7000, .014) * .6, (.2, 1)).some(14, lambda i: room(bubble(rng.uniform(700, 1200), .02), .7, .4), (.2, .6)).some(5, lambda i: creak(.6, 16, 30, body=(300, 640, 1100)) * .25).x, level=-31, **L)
add('amb.library', 'Quills scratch, pages turn', lambda: Ring(33).air(200, 700, .008, 5, .4, 18).some(13, lambda i: seq(*[(k * .11 * rng.uniform(.8, 1.2), band(noise(.08), 2600, 7500) * np.sin(np.pi * T(.08) / .08) ** 2 * rng.uniform(.3, 1)) for k in range(rng.integers(4, 11))]) * .35, (.3, 1)).some(7, lambda i: paper(.5, 14) * .6, (.5, 1)).some(3, lambda i: thump(.14, 160, 80, .025) * .4).hall(1.3, .5, 200, 3500).x, level=-33, **L)

# ---------- places: single sounds
A = dict(src='ambient', sr=32000, q=1.5)
add('place.pupils', 'Pupils laugh somewhere', lambda: room(band(pad(laugh(rng.uniform(250, 330), 5, int(rng.integers(1e6))), at(.7 * babble(1.1, rng.uniform(230, 300), int(rng.integers(1e6)), .8), .7), at(.6 * laugh(rng.uniform(210, 290), 4, int(rng.integers(1e6))), 1.5)), 180, 2000), 2.4, 1.3, 180, 2000), n=4, level=-25, **A)
add('place.running', 'Somebody runs to class', lambda: room(band(seq(*[(i * rng.uniform(.235, .26), step(.9) * (.35 + .65 * np.sin(np.pi * (i + 1) / 13))) for i in range(12)]), 90, 2400), 2.2, 1.0, 150, 2200), n=3, level=-25, **A)
add('place.far_door', 'A heavy door falls shut', lambda: room(seq((0, .3 * creak(.8, 14, 26)), (.85, pad(thump(.5, 110, 48, .1), .4 * woodk(.2, 170, .03), .25 * metal(.3, 420, .03)))), 2.8, .9, 70, 1500), n=2, level=-24, **A)
add('place.mutter', 'A portrait mutters', lambda: room(band(babble(rng.uniform(1.3, 2.1), rng.choice([118, 142, 196, 225]), int(rng.integers(1e6)), .5, 4.6), 220, 2600), .7, .3, 200, 2800), n=6, level=-25, **A)
add('place.snore', 'A portrait snores', lambda: room(pad(band(noise(1.3), 160, 900) * curve(T(1.3), (0, 0), (.6, 1), (1, 0)) ** 1.5 * (.4 + .6 * np.abs(np.sin(np.pi * 27 * T(1.3)))), at(.5 * band(noise(1.1), 400, 1600) * curve(T(1.1), (0, 0), (.3, 1), (1, 0)) ** 2, 1.55)), .6, .25), n=2, level=-27, **A)
add('place.stair_swing', 'A staircase swings round', lambda: room(seq((0, .7 * thump(.3, 120, 50, .06)), (.12, grind(2.6, 50, 420, 11) * .9), (.3, .25 * creak(2.0, 9, 15, body=(190, 410, 820))), (2.75, pad(1.3 * thump(.6, 95, 33, .15), .5 * woodk(.2, 130, .03)))), 2.4, .6, 50, 2200), n=2, level=-22, far=24, **A)
add('place.owl', 'An owl hoots', lambda: (lambda f: room(seq((0, tone(T(.34), (0, f), (.3, f * 1.06), (1, f * .93)) * np.sin(np.pi * T(.34) / .34) ** .8), (.55, .7 * tone(T(.16), (0, f * .98), (1, f)) * np.sin(np.pi * T(.16) / .16)), (.78, tone(T(.75), (0, f * 1.02), (.2, f * 1.07), (1, f * .9)) * np.sin(np.pi * T(.75) / .75) ** .7 * (1 + .25 * np.sin(TAU * 13 * T(.75))))), 1.1, .4, 150, 1500))(rng.uniform(340, 430)), n=4, level=-25, **A)
add('place.owl_rustle', 'An owl shifts its wings', lambda: pad(flap(int(rng.integers(2, 4)), .11, 300, 2000), .4 * grit(.5, 12, 1500, 6000), at(.25 * woodk(.08, 420, .01), .3)), n=3, level=-27, **A)
add('place.shutter_sign', 'A shop sign creaks', lambda: pad(.8 * creak(1.0, 18, 31, body=(900, 1700, 2900)), at(.5 * creak(.8, 24, 16, body=(900, 1700, 2900)), 1.1)), n=2, level=-28, **A)
add('place.sleigh', 'Small bells on a harness', lambda: room(seq(*[(i * .31 + k * rng.uniform(.01, .05), bell(.35, rng.uniform(2300, 3600), .05) * rng.uniform(.15, .6)) for i in range(7) for k in range(4)]), .6, .25, 500, 7000), n=2, level=-28, **A)
add('place.pipes', 'Something runs through the pipes', lambda: room(pad(moving(noise(1.9), (220, 420, 300, 700), .5) * hold(1.9, .4, .6) * (.6 + .4 * wander(int(1.9 * SR), .1, 0, 3)), .25 * seq(*[(rng.uniform(.2, 1.5), metal(.3, rng.uniform(260, 420), .05)) for _ in range(5)])), 1.3, .5, 90, 1800), n=2, level=-27, **A)
add('place.jackdaw', 'Jackdaws call round the towers', lambda: room(seq(*[(t, .8 * unit(band(np.sign(tone(T(.11), (0, 900), (.4, 1250), (1, 760))) + .4 * noise(.11), 900, 4200)) * np.sin(np.pi * T(.11) / .11) * g) for t, g in ((0, 1), (.19, .8), (.9, .5), (1.06, .6), (1.7, .35))]), 1.5, .5, 300, 3500), n=3, level=-27, **A)
add('place.fish', 'A fish jumps', lambda: seq((0, .4 * bubble(700, .02)), (.35, pad(band(noise(.45), 500, 4200) * env(T(.45), .006, .07), .7 * thump(.2, 260, 110, .03), at(.5 * seq(*[(k * .05, bubble(rng.uniform(500, 1400), .015)) for k in range(6)]), .08)))), n=2, level=-26, **A)

# ---------- doors, walls and things of the castle
B = dict(src='blocks')
add('castle.portrait_swing', 'A portrait swings open', lambda: room(seq((0, .5 * woodk(.1, 320, .012)), (.06, .8 * creak(.85, 15, 27, body=(310, 720, 1400))), (.1, .35 * swish(.8, 300, 900, 400, q=.7)), (.95, .5 * thump(.2, 130, 70, .04))), .9, .3), n=2, level=-22, **B)
add('castle.portrait_close', 'A portrait closes', lambda: room(seq((0, .5 * creak(.5, 24, 14, body=(310, 720, 1400))), (.5, pad(thump(.28, 140, 62, .05), .5 * woodk(.12, 260, .015), .25 * metal(.2, 800, .02)))), .9, .3), n=2, level=-22, **B)
add('castle.stone_door', 'A wall slides aside', lambda: room(seq((0, .7 * thump(.2, 120, 55, .04)), (.08, grind(1.5, 60, 600, 16)), (1.55, .9 * thump(.4, 95, 38, .09))), 1.3, .4, 60, 2500), n=2, level=-20, **B)
add('castle.refuse', 'A portrait says no', lambda: room(band(seq((0, babble(.2, 245, 31, .1, 6)), (.25, tone(T(.42), (0, 238), (.3, 262), (1, 176)) * .2 * hold(.42, .03, .2)), (.25, babble(.42, 225, 33, -.5, 3))), 200, 3000), .6, .2), level=-22, **B)
add('castle.eagle', 'A bronze eagle considers', lambda: room(pad(.7 * metal(.8, 392, .16), at(.5 * bell(1.2, 784, .3), .07), .3 * bird_call(.3, 1500, 2100, .08)), 1, .35), level=-22, **B)
add('castle.barrel_knock', 'Somebody knocks on a barrel', lambda: room(pad(woodk(.3, 128, .06), .8 * thump(.25, 150, 88, .06), .3 * crack(600, 2500, .005)), .5, .25, 80, 1500), n=3, level=-20, **B)
add('castle.vinegar', 'Vinegar splashes', lambda: pad(band(noise(.9), 600, 5200) * env(T(.9), .02, .22), .6 * seq(*[(rng.uniform(.05, .8), bubble(rng.uniform(400, 1300), .02)) for _ in range(22)]), .5 * thump(.2, 220, 90, .03)), level=-20, **B)
add('castle.gargoyle', 'A gargoyle leaps aside', lambda: room(seq((0, grind(.55, 90, 900, 22)), (.55, pad(1.2 * thump(.45, 110, 40, .1), .4 * grit(.3, 20, 500, 3000))), (.75, .7 * grind(1.5, 50, 420, 9))), 1.2, .35, 60, 2500), level=-20, **B)
add('castle.stair_moves', 'The Odd Stair turns', lambda: room(seq((0, pad(.9 * woodk(.2, 110, .04), thump(.3, 100, 45, .07))), (.15, .8 * grind(1.5, 60, 460, 12)), (.25, .3 * creak(1.2, 10, 18, body=(200, 450, 900))), (1.65, thump(.4, 105, 40, .1))), 1.7, .5, 60, 2400), n=2, level=-21, **B)
add('castle.wall_wakes', 'The blank wall hums', lambda: room(sum(tone(T(1.8), (0, f), (1, f * 1.03)) * a for f, a in ((98, 1), (147, .6), (196, .35), (294, .22))) * curve(T(1.8), (0, 0), (.4, 1), (1, 0)) ** 1.2 + .25 * np.pad(grit(1.5, 16, 300, 1800), (0, 9000))[:int(1.8 * SR)], 1.6, .4, 80, 2500), level=-24, **B)
add('castle.wall_opens', 'A door grows out of the wall', lambda: room(seq((0, .7 * grind(2.0, 70, 700, 18) * np.linspace(.3, 1, int(2.0 * SR))), (.2, .35 * swish(1.9, 250, 2600, top=.85)), (.5, .22 * sum(at(bell(1.8, f, .6), i * .22) [:int(1.8 * SR)] for i, f in enumerate((392, 523, 659, 784)))), (2.0, pad(.9 * thump(.4, 100, 42, .1), .5 * metal(.4, 520, .06)))), 1.7, .45, 70, 4000), level=-20, **B)
add('castle.wall_shuts', 'The wall is blank again', lambda: room(seq((0, .7 * grind(1.2, 70, 620, 15) * np.linspace(1, .3, int(1.2 * SR))), (1.15, .8 * thump(.4, 90, 40, .1))), 1.4, .4, 70, 2500), level=-22, **B)
add('castle.pensieve', 'Memories swirl', lambda: room(pad(.5 * swish(2.0, 500, 1700, 700, 2200, top=.5, q=.5), .35 * sum(tone(T(2.0), (0, f), (.5, f * 1.02), (1, f)) for f in (392, 587, 880)) * np.sin(np.pi * T(2.0) / 2) ** 2 / 2, .3 * seq(*[(rng.uniform(.1, 1.7), glass(.5, rng.uniform(1500, 3200), .1) * rng.uniform(.2, .7)) for _ in range(9)])), 1.8, .5, 200, 5000), level=-22, **B)
add('castle.telescope', 'A telescope slides out', lambda: seq((0, .5 * metal(.12, 1500, .015)), (.03, .5 * moving(noise(.35), (1400, 3200), .5) * hold(.35, .03, .08)), (.38, pad(.8 * metal(.15, 1150, .02), .5 * woodk(.06, 600, .008)))), level=-23, **B)
add('castle.feast', 'The dish is full again', lambda: room(pad(.5 * swish(.4, 900, 3200, top=.7), at(.6 * metal(.5, 1250, .07), .28), at(.35 * bell(.7, 1568, .16), .3)), .9, .3), n=2, level=-24, **B)
add('castle.eat', 'Cutlery clinks', lambda: seq((0, .6 * metal(.3, 2300, .03)), (.13, .45 * metal(.25, 2750, .025)), (.3, .5 * band(noise(.09), 900, 4500) * env(T(.09), .003, .02)), (.46, .45 * band(noise(.09), 800, 4000) * env(T(.09), .003, .02))), n=3, level=-25, **B)
add('castle.trunk', 'A trunk is unlatched', lambda: seq((0, pad(.8 * metal(.12, 1700, .014), .5 * crack())), (.14, pad(.8 * metal(.12, 1560, .014), .5 * crack())), (.28, .55 * creak(.5, 20, 34, body=(380, 820, 1500))), (.7, .35 * thump(.16, 140, 80, .03))), n=2, level=-22, **B)
add('castle.prop', 'Something is moved', lambda: pad(.7 * woodk(.14, rng.uniform(210, 320), .02), at(.4 * band(noise(.16), 300, 1800) * hold(.16, .03, .08), .03), at(.35 * thump(.12, 160, 90, .02), .15)), n=3, level=-25, **B)
add('castle.picture', 'A picture is changed', lambda: seq((0, .5 * woodk(.08, 480, .01)), (.05, .8 * paper(.35, 12)), (.42, .6 * woodk(.1, 360, .014))), n=2, level=-25, **B)
add('castle.pear', 'A pear giggles', lambda: seq(*[(i * .1 + .01 * (i % 2), tone(T(.075), (0, 980 + 90 * (i % 3)), (.4, 1260 + 60 * (i % 2)), (1, 900)) * np.sin(np.pi * T(.075) / .075) * (1 - .06 * i)) for i in range(9)]), level=-22, **B)
add('castle.lock_click', 'A lock springs', lambda: pad(.8 * metal(.16, 1350, .018), .6 * woodk(.1, 300, .015), .5 * crack(1500, 7000, .003), at(.5 * metal(.14, 1750, .014), .055)), n=3, level=-22, **B)
add('castle.chess_smash', 'A stone piece is shattered', lambda: room(pad(1.2 * thump(.5, 140, 42, .09), .8 * grit(.9, 60, 400, 4200, .014, 2.2), seq((.01, .6 * woodk(.1, 420, .015)), (.25, .4 * thump(.2, 210, 110, .03)), (.45, .25 * thump(.2, 260, 130, .025)))), 1.3, .35), level=-17, **B)
add('castle.chandelier', 'A chain gives way', lambda: room(seq((0, pad(metal(.3, 980, .05), crack(900, 6000, .006))), (.06, .6 * seq(*[(k * .045, metal(.12, rng.uniform(900, 1800), .015)) for k in range(9)]))), .9, .3), level=-17, **B)

# ---------- things in the hand
P = dict(src='players')
add('item.cloak_on', 'A cloak swallows its wearer', lambda: pad(.8 * swish(.75, 500, 2400, 700, top=.35, q=.8), .25 * swish(.9, 3000, 6500, top=.7), .18 * tone(T(.8), (0, 620), (1, 310)) * np.sin(np.pi * T(.8) / .8)), level=-24, **P)
add('item.cloak_off', 'A cloak is thrown back', lambda: pad(.9 * swish(.5, 2200, 600, top=.2, q=.8), .15 * tone(T(.5), (0, 310), (1, 620)) * np.sin(np.pi * T(.5) / .5)), level=-24, **P)
add('item.remembrall', 'Smoke turns inside glass', lambda: pad(.6 * glass(.9, 1320, .2), .4 * swish(.9, 400, 1100, 600, top=.5), .25 * tone(T(.9), (0, 440), (1, 466)) * np.sin(np.pi * T(.9) / .9)), level=-24, **P)
add('item.frog_box', 'A frog box pops open', lambda: seq((0, .6 * paper(.16, 8, 900, 5000)), (.14, pad(.8 * woodk(.07, 620, .008), .6 * crack(900, 5000, .004))), (.2, .5 * pad(tone(T(.13), (0, 300), (.5, 210), (1, 260)) * np.sign(tone(T(.13), (0, 38), (1, 44))) * .4 * hold(.13, .01, .05)))), n=2, level=-23, **P)
add('item.card', 'A card is turned', lambda: pad(.9 * band(noise(.09), 1400, 7000) * env(T(.09), .002, .016), at(.6 * crack(900, 5000, .005), .07)), n=3, level=-25, **P)
add('item.letter', 'A letter is unfolded', lambda: seq((0, pad(.7 * crack(700, 4500, .006), .4 * woodk(.05, 700, .006))), (.09, paper(.55, 20)), (.5, .5 * paper(.25, 9))), n=2, level=-23, **P)
add('item.parchment', 'Parchment rustles', lambda: paper(rng.uniform(.3, .45), 16, 1100, 7000), n=4, level=-25, **P)
add('item.star_chart', 'Stars light up on a chart', lambda: pad(.6 * paper(.5, 16), at(seq(*[(i * .1, .35 * glass(.6, f, .12)) for i, f in enumerate((1760, 2093, 2637, 3136))]), .25)), level=-24, **P)
add('item.ears', 'Ears unwind', lambda: pad(.5 * seq(*[(k * .035 * (1 - k * .012), crack(1500, 5000, .003) * .7) for k in range(18)]), .5 * tone(T(.6), (0, 300), (1, 620)) * hold(.6, .05, .2) * .5, at(.5 * bubble(260, .05), .55)), level=-24, **P)
add('item.decoy', 'A decoy detonator honks', lambda: unit(seq(*[(t, band(np.sign(tone(T(d), (0, f), (1, f * .96))) + .7 * np.sign(tone(T(d), (0, f * 1.26), (1, f * 1.2))), 300, 3200) * hold(d, .015, .04)) for t, d, f in ((0, .16, 311), (.22, .16, 311), (.44, .42, 294))])), n=1, level=-15, far=24, **P)
add('item.dungbomb', 'A Dungbomb bursts', lambda: pad(.9 * thump(.25, 190, 70, .05), .8 * seq(*[(rng.uniform(0, .3), bubble(rng.uniform(110, 320), .035)) for _ in range(14)]), .6 * band(noise(.5), 250, 1600) * env(T(.5), .004, .1)), n=2, level=-19, **P)
add('item.deluminator', 'A Deluminator clicks', lambda: seq((0, pad(.9 * metal(.1, 1900, .01), crack(2000, 8000, .002))), (.06, .45 * swish(.45, 3800, 900, top=.25)), (.4, .3 * bell(.6, 1175, .12))), level=-22, **P)
add('item.polish', 'A broom is polished', lambda: seq(*[(i * .27, .8 * moving(noise(.24), (900, 2200, 1100), .6) * np.sin(np.pi * T(.24) / .24) ** 1.3) for i in range(3)], (.85, .3 * bell(.5, 1568, .1))), level=-24, **P)
add('item.bad_bean', 'That one was not toffee', lambda: band(seq((0, babble(.28, 180, 71, .9, 3.4)), (.32, .9 * band(noise(.22), 700, 3800) * hold(.22, .02, .1)), (.6, babble(.3, 150, 72, -.6, 3.2))), 150, 4500), level=-21, **P)
add('item.medal', 'A medal is pinned on', lambda: seq((0, .5 * metal(.12, 2100, .012)), (.1, .7 * bell(.9, 1318, .2)), (.16, .4 * bell(.9, 1976, .18))), level=-23, **P)
add('item.mug', 'Mugs clink', lambda: pad(.8 * glass(.5, 1150, .07), at(.45 * glass(.4, 1420, .05), .03), .3 * woodk(.1, 260, .012)), n=3, level=-24, **P)
add('item.portkey', 'A hook behind the navel', lambda: room(pad(.9 * swish(1.1, 160, 2600, top=.85, q=.5) * (1 + .6 * tone(T(1.1), (0, 7), (1, 26))), .5 * tone(T(1.1), (0, 70), (1, 330)) * curve(T(1.1), (0, 0), (.85, 1), (1, 0)), at(pad(thump(.3, 260, 55, .06), .6 * crack(600, 6000, .01)), 1.06)), .7, .25), level=-18, **P)
add('item.arrive', 'Somebody arrives', lambda: room(pad(at(pad(1.0 * thump(.35, 240, 52, .07), .7 * crack(500, 7000, .012)), .14), .7 * swish(.5, 2600, 300, top=.3, q=.5)), .8, .3), level=-19, **P)
add('item.caught', 'Caught!', lambda: pad(.7 * woodk(.07, 380, .01), .5 * swish(.16, 700, 2100, top=.5), at(.4 * bell(.4, 1760, .07), .07)), level=-24, **P)
add('item.burning_letter', 'A letter burns up', lambda: pad(.8 * moving(noise(.9), (300, 900, 1500), .7) * curve(T(.9), (0, 0), (.15, 1), (1, 0)) ** 1.3, .7 * grit(.8, 40, 1500, 8000, .004)), level=-20, **P)

# ---------- paper, screens and signs (heard by one player only)
U = dict(src='ui')
add('ui.task', 'A quill notes the next step', lambda: seq(*[(i * .1, .7 * moving(noise(.09), (2600, 5200, 3000), .5) * np.sin(np.pi * T(.09) / .09)) for i in range(3)], (.36, .35 * bell(.5, 1046, .1))), n=2, level=-26, **U)
add('ui.ask', 'A question waits', lambda: seq((0, .6 * bell(.9, 784, .18)), (.13, .6 * bell(1.0, 1175, .2))), level=-25, **U)
add('ui.ping', 'A friend points at something', lambda: pad(.7 * glass(.7, 1568, .12), at(.5 * glass(.7, 2349, .1), .06)), level=-24, **U)
add('ui.open', 'A book is opened', lambda: seq((0, .6 * thump(.12, 170, 95, .02)), (.02, .8 * paper(.3, 12)), (.26, .35 * thump(.1, 140, 85, .02))), n=2, level=-25, **U)
add('ui.close', 'A book is closed', lambda: seq((0, .5 * paper(.16, 7)), (.14, pad(.9 * thump(.14, 190, 90, .025), .3 * band(noise(.05), 400, 2400) * env(T(.05), .001, .01)))), n=2, level=-25, **U)
add('ui.page', 'A page is turned', lambda: pad(.9 * moving(noise(.32), (1500, 4200, 2400), .7) * curve(T(.32), (0, 0), (.35, 1), (1, 0)) ** 1.4, .5 * grit(.28, 9, 1500, 7000, .005)), n=3, level=-26, **U)
add('ui.map', 'A map unfolds', lambda: seq((0, paper(.4, 16, 900, 6000)), (.3, .8 * paper(.4, 16, 900, 6000)), (.66, .4 * thump(.1, 180, 100, .02))), level=-24, **U)
add('ui.points_up', 'House points rise', lambda: seq(*[(i * .07, .6 * glass(.5, f, .08)) for i, f in enumerate((1046, 1318, 1568))]), level=-25, **U)
add('ui.points_down', 'House points fall', lambda: seq(*[(i * .11, .6 * glass(.5, f, .08)) for i, f in enumerate((988, 784, 622))]), level=-25, **U)

# ---------- outside
add('grounds.hut_door', 'A great door groans', lambda: room(seq((0, pad(.8 * metal(.15, 560, .02), .5 * woodk(.12, 170, .02))), (.1, .9 * creak(1.2, 9, 17, body=(170, 380, 760, 1300))), (1.3, .5 * thump(.25, 110, 52, .06))), .5, .2), n=2, level=-20, src='blocks')
add('grounds.hut_shut', 'A great door falls to', lambda: room(seq((0, .5 * creak(.5, 16, 10, body=(170, 380, 760, 1300))), (.5, pad(1.1 * thump(.4, 120, 44, .09), .6 * woodk(.2, 140, .03), .3 * metal(.2, 480, .025)))), .5, .2), level=-20, src='blocks')
add('grounds.hoof', 'Hooves on the road', lambda: clop(rng.uniform(250, 340)), n=5, level=-27, src='neutral')
add('grounds.wheel', 'Carriage wheels creak', lambda: pad(.5 * creak(.6, 9, 14, body=(260, 560, 1100)), .6 * grit(.55, 20, 250, 1900, .012), .3 * thump(.3, 80, 48, .06)), n=3, level=-27, src='neutral')
add('grounds.edge_wind', 'The storm at the edge of the land', lambda: pad(.9 * moving(noise(3.2), (260, 560, 380, 700, 300), .35) * np.sin(np.pi * T(3.2) / 3.2) ** 1.2, .4 * moving(noise(3.2), (900, 1500, 1000), .25) * np.sin(np.pi * T(3.2) / 3.2) ** 2), n=2, level=-22, src='weather')
add('grounds.brick', 'A brick is tapped', lambda: pad(.8 * woodk(.09, 900, .009), .5 * thump(.08, 240, 140, .014), .3 * grit(.18, 7, 1200, 5000)), n=3, level=-23, src='blocks')
add('forest.moss', 'Leaves are brushed aside', lambda: grit(.5, 34, 1300, 6500, .016), n=2, level=-25, src='blocks')

# ---------- creatures of The Four Houses that were silent or sounded like farm animals
N_ = dict(src='neutral')
add('creature.dementor', 'A Dementor draws breath', lambda: room(pad(moving(noise(2.1), (300, 900, 520), .6) * curve(T(2.1), (0, 0), (.65, 1), (1, 0)) ** 1.4 * (.45 + .55 * (np.sin(TAU * np.cumsum(19 + 5 * wander(int(2.1 * SR), .3, -1, 9)) / SR) > -.2)), .25 * moving(noise(2.1), (2600, 5200), .4) * curve(T(2.1), (0, 0), (.8, 1), (1, 0)) ** 2), 1.4, .4, 120, 3500), n=3, level=-21, src='hostile')
add('creature.niffler', 'A Niffler snuffles', lambda: seq(*[(i * .15 + rng.uniform(0, .03), pad(.8 * moving(noise(.1), (1100, 2300), .5) * hold(.1, .015, .05), .25 * tone(T(.08), (0, 620), (1, 840)) * hold(.08, .01, .04)) * rng.uniform(.5, 1)) for i in range(rng.integers(3, 6))]), n=4, level=-24, **N_)
add('creature.niffler_squeak', 'A Niffler squeaks', lambda: pad(tone(T(.2), (0, 900), (.3, 1750), (1, 1100)) * hold(.2, .01, .08), .4 * tone(T(.2), (0, 1800), (.3, 3500), (1, 2200)) * hold(.2, .01, .08), .3 * band(noise(.2), 1500, 5000) * hold(.2, .01, .1)), n=2, level=-20, **N_)
def beast(d, pitch, form, rough): t = T(d); j = wander(len(t), .03, -1, int(rng.integers(1e6))); p = np.cumsum(curve(t, *pitch) * (1 + .08 * rough * j)) / SR; x = (2 * (p % 1) - 1) * (1 + rough * np.sin(TAU * 31 * t)) + rough * .5 * rng.standard_normal(len(t)); return unit(np.tanh(2 * unit(spec(x, lambda q: sum(a * np.exp(-((q - f) / b) ** 2) for f, b, a in form))))) * hold(d, .03, d * .45)
add('creature.hippogriff', 'A Hippogriff clicks its beak', lambda: seq((0, .6 * beast(.42, ((0, 520), (.3, 760), (1, 430)), ((1300, 260, 1), (2600, 420, .6)), .45)), (.55, .5 * woodk(.06, 1250, .006)), (.66, .4 * woodk(.06, 1180, .006))), n=3, level=-23, **N_)
add('creature.hippogriff_cry', 'A Hippogriff screams', lambda: room(beast(.95, ((0, 700), (.2, 1150), (.7, 980), (1, 560)), ((1500, 300, 1), (2900, 500, .8), (4200, 600, .3)), .6), .8, .2), n=2, level=-16, **N_)
add('creature.fire_crab', 'A Fire Crab clatters', lambda: pad(.7 * seq(*[(i * rng.uniform(.05, .08), woodk(.06, rng.uniform(700, 1300), .006) * rng.uniform(.4, 1)) for i in range(7)]), .25 * glass(.5, 2400, .08), .25 * grit(.5, 12, 1500, 7000, .004)), n=3, level=-24, **N_)
add('creature.content', 'It likes that', lambda: seq((0, .6 * beast(.5, ((0, 150), (.5, 180), (1, 140)), ((420, 140, 1), (1100, 260, .4)), .25) * (.6 + .4 * np.sin(TAU * 24 * T(.5)))), (.3, .35 * band(noise(.12), 700, 3000) * hold(.12, .02, .06))), n=2, level=-24, **N_)
add('creature.serpent', 'A conjured serpent hisses', lambda: band(noise(.9), 2600, 8500) * curve(T(.9), (0, 0), (.15, 1), (.5, .6), (.7, .9), (1, 0)) * (.8 + .2 * wander(int(.9 * SR), .05, 0, 4)), n=3, level=-22, **N_)
add('creature.knight_step', 'A stone knight walks', lambda: pad(1.0 * thump(.22, 120, 52, .045), .5 * metal(.16, 620, .02), .35 * grit(.16, 8, 500, 2800)), n=4, level=-22, **N_)
add('creature.knight_hit', 'Stone rings', lambda: pad(.9 * woodk(.16, 340, .025), .7 * metal(.3, 760, .04), .6 * crack(900, 6000, .006)), n=2, level=-19, **N_)
add('creature.knight_falls', 'A stone knight falls apart', lambda: room(pad(1.1 * thump(.5, 120, 40, .1), .8 * grit(1.0, 55, 350, 3800, .016, 1.5), .5 * seq(*[(rng.uniform(.05, .8), metal(.25, rng.uniform(500, 1100), .03)) for _ in range(6)])), .8, .25), level=-17, **N_)

def make(name, i):
    global rng; rng = np.random.default_rng(zlib.crc32(f'{name}/{i}'.encode())); s = S[name]; x = np.asarray(s['f'](), float)
    if not s['loop']:
        k = np.nonzero(np.abs(x) > np.abs(x).max() * .003)[0]; x = x[max(0, k[0] - 40):k[-1] + 1]; m = min(len(x) // 4, int(.03 * SR)); x[-m:] *= np.linspace(1, 0, m); x[:40] *= np.linspace(0, 1, 40); x = np.pad(x, (130, 200))
    else: x = x - x.mean(); x = spec(x, lambda f: 1 / (1 + (30 / np.maximum(f, .1)) ** 4))
    if not np.isfinite(x).all(): raise ValueError(name)
    for _ in range(4): # to its loudness; what would clip is rounded off
        now = sound.lufs(x) if s['loop'] else sound.peak_loudness(x); x = x * 10 ** ((s['level'] - now) / 20); p = np.abs(x).max()
        if p > .9: x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .3 * np.tanh((np.abs(x) - .6) / .3)), x)
    return x

def files(name): return [name.replace('.', '_') + (f'_{i}' if S[name]['n'] > 1 else '') for i in range(S[name]['n'])]
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); want = sys.argv[1:] or list(S)
    for n in want:
        for i, f in enumerate(files(n)): x = make(n, i); sound.write(OUT / (f + '.ogg'), x, S[n]['q'], S[n]['sr']); print(f'{f}: {len(x) / SR:.2f} s, loudness {sound.lufs(x) if S[n]["loop"] else sound.peak_loudness(x):.1f}, peak {np.abs(x).max():.2f}', flush=True)
    if not sys.argv[1:]:
        keep = {f for n in S for f in files(n)}
        for p in OUT.glob('*.ogg'):
            if p.stem not in keep: p.unlink()
    print(len(S), 'events,', sum(p.stat().st_size for p in OUT.glob('*.ogg')) // 1024, 'KiB')
