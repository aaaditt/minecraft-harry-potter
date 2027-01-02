"""A small orchestra made of numbers: every instrument is computed here from waves and noise, nothing is sampled. Needs numpy only.

Sustained instruments read two single-cycle waves, a soft and a bright one, and move between them with the loudness of the note, as real strings and brass do.
Struck and plucked ones are sums of partials that die away each at its own pace. A Score collects notes in beats, a tempo map turns beats into seconds,
each player is a little early or late and never quite in tune, and a hall made of decaying noise joins them."""
import re
import numpy as np

SR = 44100
TAU = 2 * np.pi
N = 4096
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(name):
    """'F#4' -> 66. Numbers pass through."""
    if not isinstance(name, str): return name
    m = re.fullmatch(r'([A-G])([#b]*)(-?\d)', name)
    if not m: raise ValueError(f'no note {name!r}')
    return NOTE[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


# ---------- spectra: loudness of harmonic k at frequency f, for a soft and a bright tone

def peaks(f, *p): return sum(g * np.exp(-((np.log2(np.maximum(f, 20) / c)) / w) ** 2) for c, w, g in p)
def fall(f, c, s): return 1 / (1 + (f / c) ** s)

def sp_violin(k, f, hot): return k ** -1.0 * (.35 + peaks(f, (290, .25, .8), (470, .3, .9), (900, .5, .7), (2700, .6, 1.3 if hot else .55))) * fall(f, 5200 if hot else 2300, 3)
def sp_viola(k, f, hot): return k ** -1.05 * (.4 + peaks(f, (220, .3, .8), (380, .3, .9), (800, .5, .6), (2000, .6, .9 if hot else .4))) * fall(f, 4200 if hot else 1800, 3)
def sp_cello(k, f, hot): return k ** -1.05 * (.45 + peaks(f, (110, .4, .6), (200, .3, .9), (400, .4, .7), (1500, .7, .9 if hot else .35))) * fall(f, 3400 if hot else 1300, 3)
def sp_bass(k, f, hot): return k ** -1.1 * (.5 + peaks(f, (80, .5, .8), (160, .4, .7), (700, .7, .5))) * fall(f, 1800 if hot else 750, 3)
def sp_flute(k, f, hot): return np.where(k == 1, 1, np.where(k == 2, .42 if hot else .18, np.where(k == 3, .22 if hot else .06, .1 * (3.0 / k) ** 2.5))) * fall(f, 5000, 4)
def sp_whistle(k, f, hot): return np.where(k == 1, 1, .24 * (1.0 if hot else .5) * (2.0 / k) ** 2.2) * fall(f, 7000, 4)
def sp_clarinet(k, f, hot): return np.where(k % 2 == 1, k ** -.95, .05 + .25 * (k > 7) * k ** -.9) * (.5 + peaks(f, (1500, .7, .7), (400, .7, .5))) * fall(f, 3600 if hot else 1500, 3)
def sp_oboe(k, f, hot): return (k ** -.55) * (.12 + peaks(f, (1100, .4, 1.2), (2800, .35, .5 if hot else .2), (600, .5, .35))) * fall(f, 5200 if hot else 3000, 4)
def sp_bassoon(k, f, hot): return (k ** -.55) * (.14 + peaks(f, (460, .38, 1.3), (1150, .35, .35), (230, .5, .4))) * fall(f, 2800 if hot else 1400, 4)
def sp_horn(k, f, hot): return k ** (-.55 if hot else -1.1) * (.45 + peaks(f, (400, .6, .9), (900, .5, .3))) * fall(f, 2300 if hot else 620, 3.2)
def sp_trumpet(k, f, hot): return k ** (-.2 if hot else -.9) * (.4 + peaks(f, (1300, .7, .9), (2600, .6, .5))) * fall(f, 5600 if hot else 1500, 3)
def sp_trombone(k, f, hot): return k ** (-.3 if hot else -1.0) * (.45 + peaks(f, (520, .6, .9), (1400, .6, .5))) * fall(f, 3600 if hot else 800, 3)
def sp_ah(k, f, hot): return k ** -1.0 * (.03 + peaks(f, (680, .17, 1), (1100, .15, .7), (2700, .17, .3 if hot else .1), (3400, .15, .15 if hot else .03)))
def sp_oo(k, f, hot): return k ** -1.1 * (.03 + peaks(f, (350, .3, 1), (780, .2, .35), (2500, .2, .06)))
def sp_mm(k, f, hot): return k ** -1.2 * (.02 + peaks(f, (270, .4, 1), (1000, .2, .1)))

def sp_organ(k, f, hot):
    """Pipes of 8', 4', 2 2/3' and 2' seen as harmonics; a touch of reeds when hot."""
    base = np.select([k == 1, k == 2, k == 3, k == 4, k == 6, k == 8], [1, .7, .22, .38, .12, .16], .015 if not hot else .12 * k ** -.4)
    return base * fall(f, 6000, 3)


_tables = {}
def table(spec, f0, hot):
    """One cycle of the wave, equal in loudness for every pitch. Cached by half semitones."""
    key = (spec.__name__, round(np.log2(f0) * 24), hot)
    if key not in _tables:
        top = max(1, min(N // 4, int(15000 / f0))); k = np.arange(1, top + 1); a = np.nan_to_num(spec(k.astype(float), k * f0, hot))
        ph = np.random.default_rng(len(spec.__name__) * 7919 + 3).uniform(0, TAU, N // 2); X = np.zeros(N // 2 + 1, complex); X[1:top + 1] = a * np.exp(1j * ph[:top]); w = np.fft.irfft(X, N)
        w /= np.sqrt((w ** 2).mean()); _tables[key] = np.append(w, w[0]).astype(np.float32)
    return _tables[key]


def read(tab, phase): i = phase.astype(np.int32); fr = phase - i; return tab[i] * (1 - fr) + tab[i + 1] * fr


def smooth(n, hz_, rng):
    """Slow random wandering around 0, size about 1."""
    m = max(3, int(n / SR * hz_) + 3); return np.interp(np.linspace(0, m - 1, n), np.arange(m), rng.standard_normal(m)).astype(np.float32)


def adsr(n, hold, a, r, shape=1.0):
    """Rises in a seconds, lives for hold seconds, leaves in r seconds."""
    t = np.arange(n, dtype=np.float32) / SR; up = np.clip(t / max(a, 1e-3), 0, 1); dn = np.clip((hold + r - t) / max(r, 1e-3), 0, 1)
    return np.sin(up * np.pi / 2) ** 2 ** shape * (dn * dn * (3 - 2 * dn))


_air = {}
def air(n, lo, hi, rng):
    """Breath, bow or key noise, cut from one long strip."""
    if (lo, hi) not in _air:
        L = SR * 12; X = np.fft.rfft(np.random.default_rng(5).standard_normal(L)); f = np.fft.rfftfreq(L, 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(X, L); _air[lo, hi] = (x / x.std()).astype(np.float32)
    s = _air[lo, hi]; o = int(rng.integers(0, len(s))); return np.take(s, np.arange(o, o + n), mode='wrap')


class Sustained:
    """Strings, winds, brass, voices, organ."""
    def __init__(self, spec, players=1, a=.06, r=.18, vib=(5.3, .18, .25), detune=5, late=.012, noise=(0, 2500, 7000), hot=.55, spread=.25, pan=0.0, gain=1.0, send=.35, swell=.18, slide=0.0, flutter=.05):
        self.__dict__.update(locals()); del self.self
    def note(self, out, at, m, dur, vel, rng, prev=None, vib=1.0, a=None, r=None):
        """Adds the note to the stereo array out. prev: the pitch to slide from."""
        a, r = (self.a if a is None else a), (self.r if r is None else r); a = min(a * (1.25 - .5 * vel), dur * .6 + .01); f0 = hz(m); soft, bright = table(self.spec, f0, False), table(self.spec, f0, True)
        for p in range(self.players):
            shift = rng.normal(0, self.late) if self.players > 1 else rng.normal(0, self.late * .4); s = max(0, int((at + shift) * SR)); n = int((dur + r) * SR) + 1; n = min(n, out.shape[1] - s)
            if n < 64: continue
            t = np.arange(n, dtype=np.float32) / SR; rate, depth, wait = self.vib; rate *= rng.uniform(.93, 1.07)
            cents = rng.normal(0, self.detune) + 1.8 * smooth(n, 3, rng)
            if depth: cents = cents + depth * 100 * vib * .5 * np.clip((t - wait) / .5, 0, 1) * np.sin(TAU * rate * t + rng.uniform(0, TAU)) * (1 + .2 * smooth(n, 1.5, rng))
            if prev is not None and self.slide: cents = cents + (prev - m) * 100 * np.exp(-t / self.slide * 3)
            f = f0 * 2 ** (cents / 1200); ph = (np.cumsum(f, dtype=np.float64) / SR + rng.uniform()) % 1 * N; ph = np.minimum(ph, N - 1e-3)
            e = adsr(n, dur, a, r); arch = 1 + self.swell * np.sin(np.pi * np.clip(t / max(dur, .05), 0, 1)) - self.swell * .5
            e = e * arch * (1 + self.flutter * smooth(n, 5, rng)); b = np.clip(self.hot * (.35 + .9 * vel) * e, 0, 1)
            x = read(soft, ph) * (1 - b) + read(bright, ph) * b
            if self.noise[0]: x = x + self.noise[0] * air(n, *self.noise[1:], rng) * (1 + 1.5 * np.exp(-t / .05))
            x = x * e * (vel ** 1.5) * self.gain / self.players ** .62
            where = self.pan + (self.spread * (2 * p / max(1, self.players - 1) - 1) if self.players > 1 else 0); th = (np.clip(where, -1, 1) + 1) * np.pi / 4
            out[0, s:s + n] += x * np.cos(th); out[1, s:s + n] += x * np.sin(th)


class Struck:
    """Bells, harp, plucked strings, drums. parts: (ratio, loudness, seconds to fall to a third)."""
    def __init__(self, parts, gain=1.0, pan=0.0, send=.4, click=(0, 1500, 6000, .006), damp=None, keytrack=.5, hard=.5, bend=0.0, pair=0.0):
        self.__dict__.update(locals()); del self.self
    def note(self, out, at, m, dur, vel, rng, **_):
        f0 = hz(m); s = max(0, int((at + rng.normal(0, .004)) * SR)); scale = (261.6 / f0) ** self.keytrack; ps = self.parts(f0, vel) if callable(self.parts) else self.parts
        long = max(d for _, _, d in ps) * scale * 6; stop = dur + self.damp if self.damp else long; n = min(int(min(long, stop + .25) * SR), out.shape[1] - s)
        if n < 64: return
        t = np.arange(n, dtype=np.float32) / SR; x = np.zeros(n, np.float32); det = rng.normal(0, 2)
        for r, a, d in ps:
            f = f0 * r * 2 ** (det / 1200)
            if f > 15000: continue
            k = int(min(n, d * scale * 7 * SR)); tt = t[:k]; w = a * (vel ** (self.hard * max(0, np.log2(r)) + 1)) * np.exp(-tt / (d * scale)); ph = TAU * f * tt + rng.uniform(0, .6)
            if self.bend: ph = ph + TAU * f * self.bend * .03 * (1 - np.exp(-tt / .03))
            x[:k] += w * np.sin(ph)
            if self.pair: x[:k] += .8 * w * np.sin(ph * (1 + self.pair / 1200 * .693))
        g, lo, hi, d = self.click
        if g: x += g * vel ** 1.5 * air(n, lo, hi, rng) * np.exp(-t / d)
        x *= np.clip(t / .0015, 0, 1)
        if self.damp: x *= np.clip((stop - t) / self.damp, 0, 1) ** 1.5 if stop * SR < n + 1 else 1
        m_ = min(n, 600); x[-m_:] *= np.linspace(1, 0, m_); x *= self.gain; th = (np.clip(self.pan + rng.normal(0, .02), -1, 1) + 1) * np.pi / 4; out[0, s:s + n] += x * np.cos(th); out[1, s:s + n] += x * np.sin(th)


def pluck(bright, pos, life):
    """Harmonics of a plucked string: pos is the place of the finger (0..1), higher ones die sooner."""
    def f(f0, vel):
        top = min(28, int(9000 / f0) + 1); return [(k * np.sqrt(1 + 1.2e-4 * k * k), abs(np.sin(np.pi * k * pos)) * k ** -bright, life / (1 + .22 * (k - 1))) for k in range(1, top + 1)]
    return f


class Noise:
    """Cymbals, snares, shakers. m is ignored except as colour."""
    def __init__(self, lo, hi, d, gain=1.0, pan=0.0, send=.4, swell=False, body=None, ring=()): self.__dict__.update(locals()); del self.self
    def note(self, out, at, m, dur, vel, rng, **_):
        s = max(0, int(at * SR)); d = self.d; n = min(int((dur + d * 5 if self.swell else d * 7) * SR), out.shape[1] - s)
        if n < 64: return
        t = np.arange(n, dtype=np.float32) / SR
        env = np.where(t < dur, np.clip(t / max(dur, .01), 0, 1) ** 2.2, np.exp(-np.maximum(0, t - dur) / d)) if self.swell else np.exp(-t / d) * np.clip(t / .001, 0, 1)
        for c in (0, 1):
            x = air(n, self.lo, self.hi, rng) * env
            if self.ring: x = x * .6 + sum(a * np.sin(TAU * f * t + c) for f, a in self.ring) * env
            if self.body: f0, f1, k, a = self.body; x = x + a * np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .02)) / SR) * np.exp(-t / k)
            out[c, s:s + n] += x * vel ** 1.5 * self.gain * (1 - .6 * self.pan if c == 0 else 1 + .6 * self.pan) * .7


S = Sustained
BAND = {
    'violins':  lambda: S(sp_violin, 6, .10, .24, (5.6, .22, .2), 7, .016, (.05, 2500, 8000), .6, .22, -.42, .40, .42),
    'violins2': lambda: S(sp_violin, 5, .11, .24, (5.3, .20, .25), 7, .018, (.05, 2500, 8000), .5, .2, -.12, .36, .44),
    'violas':   lambda: S(sp_viola, 5, .11, .26, (5.2, .20, .25), 7, .018, (.045, 2000, 6000), .5, .2, .18, .38, .44),
    'celli':    lambda: S(sp_cello, 5, .10, .28, (5.0, .22, .25), 6, .016, (.04, 1500, 5000), .55, .18, .42, .44, .40),
    'basses':   lambda: S(sp_bass, 3, .12, .28, (4.6, .12, .3), 5, .016, (.03, 800, 3000), .5, .12, .5, .50, .34),
    'violin':   lambda: S(sp_violin, 1, .07, .16, (5.8, .34, .18), 2, .01, (.07, 2500, 8000), .7, 0, -.2, .40, .38, .22, .07),
    'fiddle':   lambda: S(sp_violin, 1, .03, .07, (5.9, .18, .22), 3, .008, (.11, 2500, 8000), .9, 0, -.25, .36, .26, .12, .035),
    'cello':    lambda: S(sp_cello, 1, .08, .22, (5.3, .34, .2), 2, .01, (.06, 1500, 5000), .7, 0, .12, .50, .38, .24, .09),
    'flute':    lambda: S(sp_flute, 1, .05, .12, (5.1, .20, .3), 3, .01, (.10, 1800, 6000), .6, 0, -.1, .34, .42, .2, .02),
    'whistle':  lambda: S(sp_whistle, 1, .025, .06, (5.6, .14, .25), 3, .008, (.07, 2500, 7000), .7, 0, .15, .28, .32, .1, .02),
    'clarinet': lambda: S(sp_clarinet, 1, .05, .12, (4.8, .05, .4), 2, .01, (.015, 1500, 5000), .6, 0, .1, .36, .40, .22, .025),
    'oboe':     lambda: S(sp_oboe, 1, .045, .11, (5.5, .22, .25), 2, .01, (.015, 2000, 6000), .55, 0, -.05, .30, .40, .22, .025),
    'bassoon':  lambda: S(sp_bassoon, 1, .045, .11, (5.0, .14, .3), 2, .01, (.015, 800, 3000), .55, 0, .2, .40, .36, .16, .02),
    'horns':    lambda: S(sp_horn, 4, .09, .22, (4.8, .06, .5), 5, .012, (.008, 400, 2000), .75, .16, -.3, .46, .52, .22),
    'horn':     lambda: S(sp_horn, 1, .07, .20, (4.9, .10, .4), 2, .01, (.01, 400, 2000), .65, 0, -.28, .44, .52, .24),
    'trumpets': lambda: S(sp_trumpet, 3, .05, .14, (5.2, .08, .4), 4, .009, (.008, 1500, 5000), .65, .14, .25, .30, .46, .14),
    'trombones': lambda: S(sp_trombone, 3, .08, .2, (4.8, .05, .5), 4, .011, (.008, 500, 2500), .6, .14, .38, .40, .46, .18),
    'choir':    lambda: S(sp_ah, 9, .22, .5, (5.4, .26, .25), 11, .035, (.03, 1500, 6000), .5, .6, 0, .42, .6, .22),
    'choir_oo': lambda: S(sp_oo, 9, .28, .6, (5.2, .22, .3), 11, .04, (.025, 800, 3000), .5, .6, 0, .44, .62, .2),
    'men':      lambda: S(sp_mm, 7, .3, .6, (4.7, .16, .4), 10, .04, (.02, 400, 1800), .5, .5, 0, .50, .6, .2),
    'organ':    lambda: S(sp_organ, 2, .05, .16, (0, 0, 0), 3, .004, (.012, 600, 3000), .25, .5, 0, .26, .7, 0, 0, .008),
    'celesta':  lambda: Struck(((1, 1, .75), (2.003, .12, .35), (4.02, .22, .16), (9.1, .05, .05)), .22, .28, .5, (.05, 2000, 7000, .004), keytrack=.55, pair=1.4),
    'glock':    lambda: Struck(((1, 1, .8), (2.756, .34, .3), (5.404, .18, .12), (8.93, .05, .05)), .13, .34, .55, (.04, 3000, 9000, .003), keytrack=.4),
    'musicbox': lambda: Struck(((1, 1, .6), (2.01, .25, .3), (5.9, .2, .1), (11.2, .04, .04)), .2, -.2, .4, (.1, 3000, 9000, .003), keytrack=.4),
    'chimes':   lambda: Struck(((.5, .3, 2.2), (1, 1, 2.4), (1.19, .35, 1.5), (1.5, .45, 1.6), (2, .6, 1.3), (2.74, .28, .8), (4.07, .14, .4)), .16, .3, .7, (.05, 800, 4000, .008), keytrack=.3),
    'harp':     lambda: Struck(pluck(1.15, .33, .95), .30, .35, .42, (.03, 800, 4000, .006), keytrack=.55),
    'lute':     lambda: Struck(pluck(.95, .18, .5), .26, -.2, .3, (.06, 1200, 5000, .005), keytrack=.5),
    'dulcimer': lambda: Struck(pluck(.8, .11, .55), .20, .28, .34, (.08, 2000, 7000, .004), keytrack=.5, pair=5),
    'pizz':     lambda: Struck(pluck(1.35, .28, .16), .46, -.2, .4, (.12, 500, 2500, .008), keytrack=.35),
    'pizz_low': lambda: Struck(pluck(1.3, .28, .26), .62, .4, .36, (.1, 300, 1500, .01), keytrack=.35),
    'timpani':  lambda: Struck(((1, 1, .55), (1.5, .55, .4), (1.99, .35, .3), (2.44, .2, .2), (2.9, .12, .12)), .60, .1, .5, (.22, 80, 700, .018), keytrack=.2, bend=.05),
    'bodhran':  lambda: Struck(((1, 1, .11), (1.59, .5, .07), (2.14, .3, .05)), .75, -.1, .25, (.25, 200, 1800, .01), keytrack=.1, bend=.3),
    'bassdrum': lambda: Struck(((1, 1, .42), (1.6, .4, .2), (2.2, .2, .12)), .95, 0, .5, (.12, 50, 400, .025), keytrack=.1, bend=.15),
    'wood':     lambda: Struck(((1, 1, .022), (2.57, .6, .014), (4.1, .3, .008)), .5, .3, .4, (.1, 1000, 5000, .004), keytrack=.1),
    'snare':    lambda: Noise(900, 7000, .07, .16, .1, .35, body=(330, 190, .06, .9)),
    'cymbal':   lambda: Noise(2500, 11000, .9, .07, .2, .5, swell=True),
    'crash':    lambda: Noise(1800, 11000, .8, .10, -.1, .5),
    'triangle': lambda: Noise(5000, 11000, .5, .03, .4, .5, ring=((4130, .8), (6630, .6), (9100, .4))),
    'shaker':   lambda: Noise(4500, 10000, .03, .06, -.3, .25),
}


def hall(seconds=2.3, damp=3200, seed=3, early=True):
    """Stereo impulse response: first echoes from walls, then noise that darkens as it dies."""
    rng = np.random.default_rng(seed); n = int(seconds * 1.25 * SR); t = np.arange(n) / SR; out = []
    for c in (0, 1):
        x = np.zeros(n); f = np.fft.rfftfreq(n, 1 / SR)
        for lo, hi, k in ((60, 250, 1.05), (250, 900, 1.0), (900, 2600, .78), (2600, 9000, .42)):
            X = np.fft.rfft(rng.standard_normal(n)) / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6) / (1 + (f / damp) ** 2) ** .5; x += np.fft.irfft(X, n) * np.exp(-6.9 * t / (seconds * k))
        x *= np.clip((t - .012) / .03, 0, 1); x /= np.sqrt((x ** 2).sum())
        if early:
            for i in range(9): d = .009 + .0075 * i + rng.uniform(0, .006); x[int(d * SR)] += .22 * .82 ** i * rng.choice((-1, 1))
        out.append(x)
    return np.array(out)


def convolve(x, ir):
    n = len(x) + len(ir) - 1; k = 1
    while k < n: k *= 2
    return np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:n]


class Score:
    """Music in beats. tempo: [(beat, bpm), ...], in between it glides."""
    def __init__(self, beats, tempo, seed=1, tail=3.5, hall_=(2.3, 3200), wet=1.0, loop=False):
        self.beats, self.loop, self.tail, self.wet, self.hall = beats, loop, tail, wet, hall_; self.rng = np.random.default_rng(seed)
        tempo = [(0, tempo)] if not isinstance(tempo, list) else tempo; g = np.linspace(0, beats + 32, int((beats + 32) * 16) + 1); bpm = np.interp(g, [b for b, _ in tempo], [v for _, v in tempo])
        self._b, self._s = g, np.concatenate([[0], np.cumsum(np.diff(g) * 60 / ((bpm[1:] + bpm[:-1]) / 2))]); self.len = float(self.sec(beats)); self.n = int((self.len + tail) * SR); self.tracks = {}; self.notes = []
    def sec(self, b): return np.interp(b, self._b, self._s)
    def play(self, inst, beat, pitch, beats, vel=.6, gate=.97, **k):
        if vel <= 0: return
        name = inst.split(':')[0]; buf = self.tracks.get(inst)
        if buf is None: buf = self.tracks[inst] = (BAND[name](), np.zeros((2, self.n + SR), np.float32))
        s = float(self.sec(beat)); e = float(self.sec(beat + beats * gate)); self.notes.append((inst, beat, midi(pitch), beats, vel)); buf[0].note(buf[1], s, midi(pitch), max(.03, e - s), min(1.0, vel), self.rng, **k)
    def line(self, inst, beat, text, vel=.6, shape=None, gate=.97, up=0, **k):
        """'D5/1 E5/.5 r/1 F#5/2!' : pitch/beats; ! louder, ? softer, ~ slides into the next. shape: [(beat in the line, factor)]. Returns the beat after it."""
        prev = None; b0 = beat
        for w in text.split():
            if w == '|': continue
            m = re.fullmatch(r'(r|[A-G][#b]*\d)/([\d.]+)([!?~]*)', w)
            if not m: raise ValueError(f'{w!r} in a line of {inst}')
            d = float(m[2])
            if m[1] != 'r':
                v = vel * (np.interp(beat - b0, [a for a, _ in shape], [c for _, c in shape]) if shape else 1) * (1.18 if '!' in m[3] else .78 if '?' in m[3] else 1); p = midi(m[1]) + up
                self.play(inst, beat, p, d, v * self.rng.uniform(.96, 1.04), gate if '~' not in m[3] else 1.02, prev=prev, **k); prev = p if '~' in m[3] or gate > .9 else None
            else: prev = None
            beat += d
        return beat
    def chord(self, inst, beat, notes, beats, vel=.5, roll=0.0, **k):
        for i, p in enumerate(notes.split() if isinstance(notes, str) else notes): self.play(inst, beat + i * roll, p, beats - i * roll, vel, **k)
    def mix(self, levels=None, trim=True):
        """Adds the players and the hall. A loop folds its tail back onto its beginning, so the join is exact."""
        levels = levels or {}; dry = np.zeros((2, self.n + SR)); send = np.zeros_like(dry)
        for name, (inst, buf) in self.tracks.items(): g = levels.get(name, levels.get(name.split(':')[0], 1)); dry += buf * g; send += buf * g * inst.send
        irs = hall(*self.hall); n = self.n + SR; wet = np.stack([convolve(send[c], irs[c]) for c in (0, 1)]); m = wet.shape[1]; out = self.wet * wet * 1.25; out[:, :n] += dry
        if self.loop:
            L = int(round(self.len * SR)); folded = np.zeros((2, L))
            for s in range(0, m, L): p = out[:, s:s + L]; folded[:, :p.shape[1]] += p
            out = folded
        return highpass(out, 28, self.loop)


def highpass(x, f, circular=False):
    k = x.shape[1]; X = np.fft.rfft(x, k, axis=1); q = np.fft.rfftfreq(k, 1 / SR); X *= 1 / (1 + (f / np.maximum(q, .1)) ** 4); return np.fft.irfft(X, k, axis=1)


# ---------- harmony helpers

QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), 'aug': (0, 4, 8), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), 'm7b5': (0, 3, 6, 10), 'dim7': (0, 3, 6, 9), 'maj9': (0, 4, 11, 14), 'lyd': (0, 4, 6, 11), '5': (0, 7, 12), 'mmaj7': (0, 3, 7, 11), '7sus4': (0, 5, 7, 10)}

def chord(name):
    """'F#m7/C#' -> (pitch class of the bass, pitch classes of the chord)."""
    m = re.fullmatch(r'([A-G][#b]?)(\w*?)(?:/([A-G][#b]?))?', name)
    if not m or m[2] not in QUAL: raise ValueError(f'no chord {name!r}')
    r = (NOTE[m[1][0]] + m[1].count('#') - m[1][1:].count('b')) % 12; b = r if not m[3] else (NOTE[m[3][0]] + m[3].count('#') - m[3][1:].count('b')) % 12
    return b, [(r + q) % 12 for q in QUAL[m[2]]]

def voices(names, lo, hi, count=3, start=None):
    """Chord voicings of count notes between lo and hi in which every voice moves as little as possible."""
    lo, hi = midi(lo), midi(hi); out, prev = [], start
    import itertools
    for nm in names:
        pcs = list(dict.fromkeys(chord(nm)[1])); cand = [p for p in range(lo, hi + 1) if p % 12 in pcs]; best = None
        for c in itertools.combinations(cand, count):
            gaps = [b - a for a, b in zip(c, c[1:])]
            if gaps and (min(gaps) < 2 or max(gaps) > 12): continue
            have = {p % 12 for p in c}; cost = 6 * len([q for q in pcs[:4] if q not in have]) + (.6 * abs(np.mean(c) - (lo + hi) / 2) if prev is None else sum(abs(a - b) for a, b in zip(c, prev)) + .12 * abs(np.mean(c) - (lo + hi) / 2))
            if prev is not None and len(c) > 1 and all((a - b) == (c[0] - prev[0]) != 0 for a, b in zip(c, prev)): cost += 5 # no marching in parallel
            if best is None or cost < best[0]: best = (cost, c)
        prev = best[1]; out.append(list(prev))
    return out

def bass(names, lo='E1'):
    lo = midi(lo); return [lo + (chord(n)[0] - lo) % 12 for n in names]
