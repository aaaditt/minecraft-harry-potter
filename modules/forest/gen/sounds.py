"""Makes every sound of the forest module from noise and simple waves (all original). Needs numpy and ffmpeg on the PATH."""
import json, subprocess
import numpy as np
from world import MODULE
R, A = 44100, MODULE / 'assets/hogwarts_saga'

def t(s): return np.arange(int(R * s)) / R
def noise(n, rng, lo, hi):
    """Band-limited noise."""
    f = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / R); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); x = np.fft.irfft(f, n); return x / np.abs(x).max()
def env(x, a, d, p=1.): n = len(x); k = np.arange(n) / R; return x * np.minimum(1, k / a) * np.exp(-np.maximum(0, k - a) / d) ** p * np.minimum(1, (n - np.arange(n)) / (R * .02))
def phase(f): return 2 * np.pi * np.cumsum(f) / R
def stick(s, f0, f1, rng, rough):
    """Wood under load: a row of small slips whose rate glides, ringing through a few resonances."""
    n = int(R * s); rate = np.linspace(f0, f1, n) * (1 + rough * np.interp(np.arange(n), np.linspace(0, n, 14), rng.uniform(-1, 1, 14))); p = np.cumsum(rate) / R; hit = np.diff(np.floor(p), prepend=0) > 0; x = hit * rng.uniform(.5, 1, n)
    k = t(.09); ring = sum(a * np.sin(2 * np.pi * f * k + i) * np.exp(-k / d) for i, (f, a, d) in enumerate(((210, 1, .02), (430, .8, .014), (890, .5, .008), (1650, .25, .004)))); m = len(x) + len(ring); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ring, m), m)[:n]
def groan(rng): x = stick(2.2, rng.uniform(26, 34), rng.uniform(12, 17), rng, .35); k = t(2.2); f = 62 + 9 * np.sin(2 * np.pi * .8 * k + rng.uniform(0, 6)); y = np.sin(phase(f)) + .5 * np.sin(phase(2.02 * f)); return x / np.abs(x).max() * np.sin(np.pi * k / 2.2) ** .6 + .5 * y * np.sin(np.pi * k / 2.2) ** 2
def creak(rng): x = stick(1., rng.uniform(22, 28), rng.uniform(75, 95), rng, .2); return x * np.linspace(.35, 1, len(x)) ** 1.3       # rises until the blow
def whoosh(rng): k = t(.62); c = np.exp(-((k - .3) / .12) ** 2); return (noise(len(k), rng, 260, 1500) * c + .5 * noise(len(k), rng, 1500, 5000) * np.exp(-((k - .34) / .06) ** 2)) * np.minimum(1, (.62 - k) / .05)
def slam(rng):
    k = t(1.1); f = 34 + 70 * np.exp(-k / .05); x = 1.2 * np.sin(phase(f)) * np.exp(-k / .2) + env(noise(len(k), rng, 60, 900), .002, .11) + .5 * env(noise(len(k), rng, 1500, 7000), .001, .025)
    for _ in range(9): i = rng.integers(3000, 26000); g = env(noise(900, rng, 500, 4000), .001, .006); x[i:i + 900] += g * rng.uniform(.05, .22)        # clods falling back
    return x
def rumble(rng): k = t(1.35); return (noise(len(k), rng, 28, 95) + .35 * stick(1.35, 9, 34, rng, .3)) * (k / 1.2).clip(0, 1) ** 1.2 * np.minimum(1, (1.35 - k) / .15)
def knot(rng): k = t(1.6); x = env(noise(len(k), rng, 300, 2500), .001, .02) + .8 * np.sin(phase(150 * np.exp(-k * 1.2) + 60)) * np.exp(-k / .5); return x + .3 * sum(np.sin(2 * np.pi * f * k) * np.exp(-k / d) * (k > at) for f, d, at in ((587, .5, .1), (880, .6, .25)))
def star(rng): k = t(.5); f = rng.uniform(.96, 1.04); return env(noise(len(k), rng, 200, 1400), .01, .06) * .8 + .5 * sum(a * np.sin(2 * np.pi * f * q * k) * np.exp(-k / d) for q, a, d in ((1046, 1, .14), (2489, .5, .08)))
def solve(rng):
    k = t(3.2); x = np.zeros(len(k))
    for i, f in enumerate((440, 554.37, 659.25, 880)): j = k - .22 * i; x += (j / .006).clip(0, 1) * np.exp(-j.clip(0) / .9) * (np.sin(2 * np.pi * f * j) + .35 * np.sin(2 * np.pi * 2.76 * f * j) * np.exp(-j.clip(0) / .25))
    return x * np.minimum(1, (3.2 - k) / .4)
def motor(s, f, rng, wob=.0):
    k = t(s); f = np.broadcast_to(f, k.shape) * (1 + wob * np.interp(k, np.linspace(0, s, 20), rng.uniform(-1, 1, 20))); p = phase(f); return np.tanh(2.2 * (np.sin(p) + .7 * np.sin(2 * p + .6) + .5 * np.sin(3.01 * p) + .3 * np.sin(.5 * p))) + .16 * noise(len(k), rng, 400, 3000) * (.5 + .5 * np.sin(p))
def cough(rng):
    x = np.zeros(int(R * 1.1))
    for at in (.02, .3, .52): g = env(motor(.26, np.linspace(46, 27, int(R * .26)), rng, .12), .01, .09); i = int(at * R); x[i:i + len(g)] += g
    return x + .02 * rng.standard_normal(len(x)) * 0
def engine(rng): k = t(2.6); return motor(2.6, 24 + 58 * np.minimum(1, k / .9) ** 2 - 14 * (k / 2.6), rng, .04) * np.minimum(1, k / .08) * np.minimum(1, (2.6 - k) / .7)
def horn(rng): k = t(.75); return np.tanh(1.8 * (np.sin(2 * np.pi * 392 * k) + np.sin(2 * np.pi * 494 * k))) * np.minimum(1, k / .02) * np.minimum(1, (.75 - k) / .12)

LIST = {'willow_groan': (groan, 3, .8, 40), 'willow_creak': (creak, 3, .9, 32), 'willow_whoosh': (whoosh, 3, .9, 32), 'willow_slam': (slam, 3, .95, 48), 'willow_rumble': (rumble, 3, .9, 32), 'willow_knot': (knot, 1, .8, 32),
        'star_turn': (star, 3, .6, 16), 'star_solve': (solve, 1, .7, 48), 'car_cough': (cough, 3, .7, 24), 'car_engine': (engine, 1, .5, 40), 'car_horn': (horn, 1, .5, 40)}
def main():
    d = A / 'sounds/forest'; d.mkdir(parents=True, exist_ok=True); js = {}
    for name, (f, n, peak, far) in LIST.items():
        files = []
        for i in range(n):
            x = f(np.random.default_rng(sum(name.encode()) * 10 + i)); x = x - x.mean(); x = (x / np.abs(x).max() * peak * 32767).astype('<i2'); q = f'{name}{i + 1}' if n > 1 else name
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '3', str(d / f'{q}.ogg')], input=x.tobytes(), check=True)
            files.append({'name': f'hogwarts_saga:forest/{q}', 'attenuation_distance': far})
        js['forest.' + name] = {'subtitle': f'subtitles.hogwarts_saga.forest.{name}', 'sounds': files}
    (A / 'sounds.json').write_text(json.dumps(js, indent=1) + '\n', 'utf-8', newline='\n'); print(len(js), 'sounds', sum(p.stat().st_size for p in d.iterdir()) // 1024, 'KB')
if __name__ == '__main__': main()
