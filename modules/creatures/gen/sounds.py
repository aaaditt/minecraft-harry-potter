"""Makes every sound of the creatures from noise and simple waves (all original). Needs numpy and ffmpeg on the PATH."""
import json, subprocess
from pathlib import Path
import numpy as np
R, A = 44100, Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga'
def t(s): return np.arange(int(R * s)) / R
def noise(n, rng, lo, hi): f = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / R); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); x = np.fft.irfft(f, n); return x / np.abs(x).max()
def phase(f): return 2 * np.pi * np.cumsum(f) / R
def curve(k, *p): return np.interp(k, [a for a, _ in p], [b for _, b in p])
def bell(k, a, d): return np.clip(k / a, 0, 1) * np.exp(-np.clip(k - a, 0, None) / d) * np.clip((k[-1] - k) / .03, 0, 1)
def hump(k, p=1.): return np.sin(np.pi * np.clip(k / k[-1], 0, 1)) ** p
def form(x, *bands):
    """Lets through a few bands: the shape of a mouth. bands: (hertz, width, strength)"""
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f * sum(g * np.exp(-((q - c) / w) ** 2) for c, w, g in bands), len(x))
def voice(f, rng, breath=.1, rough=0., n=24):
    """A throat: a buzz at f hertz with some breath."""
    k = np.arange(len(f)) / R; f = f * (1 + rough * np.interp(k, np.linspace(0, k[-1], 40), rng.uniform(-1, 1, 40))); p = phase(f); x = sum(np.sin(i * p) / i * (i * f < 9000) for i in range(1, n)); return x / np.abs(x).max() + breath * noise(len(f), rng, 300, 5000)
def put(L, *parts):
    x = np.zeros(int(R * L))
    for at, y in parts: i = int(at * R); y = y[:len(x) - i]; x[i:i + len(y)] += y
    return x
def chirp(L, a, b, rng, d=.06, h=.3): k = t(L); f = curve(k, (0, a), (L, b)); p = phase(f); return (np.sin(p) + h * np.sin(2 * p)) * bell(k, .006, d)

def thestral(r): k = t(1.5); f = curve(k, (0, 520), (.3, 780), (1.5, 260)) * r.uniform(.93, 1.05); return form(voice(f, r, .5, .1), (900, 300, 1), (2100, 500, .7), (3400, 700, .3)) * hump(k, .7) * (1 + .4 * np.sin(2 * np.pi * 23 * k))
def flap(r): k = t(.5); return noise(len(k), r, 90, 900) * np.exp(-((k - .14) / .07) ** 2) + .5 * noise(len(k), r, 1200, 5000) * np.exp(-((k - .2) / .05) ** 2)
def snort(r): k = t(.55); return noise(len(k), r, 250, 1800) * bell(k, .03, .13) * (1 + .6 * np.sin(2 * np.pi * 31 * k))
def unicorn(r): k = t(1.3); f = curve(k, (0, 900), (.25, 1250), (.8, 980), (1.3, 700)) * r.uniform(.95, 1.05) * (1 + .03 * np.sin(2 * np.pi * 9 * k)); return form(voice(f, r, .12), (1300, 500, 1), (2800, 700, .5)) * hump(k, .8) + .25 * sum(np.sin(2 * np.pi * q * k) * np.exp(-k / .5) for q in (1760, 2217, 2637))
def centaur(r): k = t(.9); f = curve(k, (0, 95), (.2, 118), (.9, 82)) * r.uniform(.93, 1.07); return form(voice(f, r, .08, .03), (480, 130, 1), (1050, 200, .6), (2400, 400, .15)) * hump(k, .6)
def bow(r): k = t(.5); return sum(np.sin(2 * np.pi * 148 * q * k) * np.exp(-k / d) for q, d in ((1, .12), (2.01, .08), (3.02, .05))) + .5 * noise(len(k), r, 1500, 6000) * np.exp(-k / .03) + .3 * noise(len(k), r, 2500, 7000) * np.exp(-((k - .15) / .07) ** 2)
def bowtruckle(r): return put(.6, *[(.02 + .09 * i, chirp(.07, r.uniform(2200, 3200), r.uniform(2600, 4000), r, .02) * .6 + noise(int(R * .07), r, 1500, 6000) * np.exp(-t(.07) / .006)) for i in range(int(r.integers(2, 5)))])
def pixie(r): return put(.9, *[(.02 + .085 * i, chirp(.08, 2700 - 90 * i + r.uniform(-200, 200), 1900 - 60 * i, r, .03, .6)) for i in range(8)])
def pixie_buzz(r): k = t(1.); return np.tanh(3 * np.sin(phase(np.full(len(k), 210.) * (1 + .05 * np.sin(2 * np.pi * 3 * k))))) * .5 * hump(k, .4) + .2 * noise(len(k), r, 2000, 6000) * hump(k, .4)
def boggart(r): k = t(2.); f = curve(k, (0, 60), (1, 46), (2, 70)) * r.uniform(.9, 1.1); return form(voice(f, r, .7, .12), (210, 90, 1), (640, 160, .6), (1500, 400, .25)) * hump(k, .7) * (1 + .5 * np.sin(2 * np.pi * 5.3 * k))
def boggart_change(r): k = t(.9); return noise(len(k), r, 120, 2600) * hump(k, 2) + np.sin(phase(curve(k, (0, 70), (.5, 260), (.9, 50)))) * hump(k, 1.5) * .7
def boggart_pop(r): k = t(1.4); x = np.sin(phase(900 * np.exp(-k / .05) + 80)) * np.exp(-k / .06); return x + sum(.35 * chirp(1.4, 500 * q, 260 * q, r, .5) * (1 + .5 * np.sin(2 * np.pi * 8 * k)) * np.clip(1.4 - k, 0, 1) for q in (1, 1.5))
def phoenix_song(r):
    s = r.permutation(np.array([523.25, 587.33, 659.25, 783.99, 880, 1046.5])); at = .05; parts = []
    for i, f in enumerate(s[:5]): L = r.uniform(.7, 1.1); k = t(L); v = f * (1 + .012 * np.sin(2 * np.pi * 5.5 * k) * np.clip(k * 3, 0, 1)); p = phase(v); parts.append((at, (np.sin(p) + .3 * np.sin(2 * p) + .12 * np.sin(3 * p) + .04 * noise(len(k), r, 800, 5000)) * hump(k, .5))); at += L * .72
    x = put(5, *parts); y = x.copy()
    for d, g in ((.13, .4), (.29, .28), (.47, .18)): i = int(d * R); y[i:] += x[:-i] * g
    return y * np.clip((5 - t(5)) / .5, 0, 1)
def phoenix(r): return put(.8, (.02, chirp(.3, 900, 1500, r, .12)), (.3, chirp(.45, 1500, 980, r, .2)))
def elf(r): f0 = r.uniform(330, 390); return put(.75, *[(.02 + .16 * i, form(voice(curve(t(.17), (0, f0 * q), (.17, f0 * q * r.uniform(.85, 1.2))), r, .1), (900 + 300 * (i % 2), 200, 1), (2300, 400, .5)) * hump(t(.17), .6)) for i, q in enumerate(r.uniform(.9, 1.35, 4))])
def elf_snap(r): k = t(.5); return noise(len(k), r, 1500, 9000) * np.exp(-k / .004) + .7 * np.sin(phase(420 * np.exp(-k / .03) + 60)) * np.exp(-k / .05) + .25 * noise(len(k), r, 300, 2500) * bell(k, .02, .09)
def ghost(r): k = t(2.2); f = r.uniform(210, 270) * curve(k, (0, 1), (.8, 1.25), (2.2, .8)) * (1 + .02 * np.sin(2 * np.pi * 5 * k)); return form(voice(f, r, .9), (420, 120, 1), (900, 200, .4), (2700, 900, .2)) * hump(k, 1.2)
def sob(r): return put(1.7, *[(.05 + .27 * i, form(voice(curve(t(.24), (0, 620 - 40 * i), (.24, 430 - 30 * i)), r, .25), (800, 250, 1), (2500, 500, .4)) * hump(t(.24), .7)) for i in range(5)])
def owl(r): h = lambda L, f: np.sin(phase(np.full(int(R * L), f) * (1 - .06 * t(L) / L))) * hump(t(L), .6) + .12 * noise(int(R * L), r, 300, 1500) * hump(t(L)); f = r.uniform(330, 400); return put(1.7, (.02, h(.28, f)), (.42, h(.12, f * 1.04)), (.6, h(.14, f * 1.04)), (.85, h(.7, f)))
def screech(r): k = t(.7); return form(voice(curve(k, (0, 1500), (.2, 2300), (.7, 1700)), r, .9, .1), (2200, 500, 1), (3900, 900, .6)) * hump(k, .6)
def student(r): f0 = r.uniform(170, 290); n = int(r.integers(2, 5)); return put(.24 * n + .2, *[(.02 + .2 * i, form(voice(curve(t(.21), (0, f0 * q), (.21, f0 * q * r.uniform(.8, 1.1))), r, .08), (r.uniform(400, 750), 130, 1), (r.uniform(1100, 1900), 220, .5), (2900, 400, .15)) * hump(t(.21), .5)) for i, q in enumerate(r.uniform(.9, 1.2, n))])
def merperson(r): k = t(1.6); f = curve(k, (0, 420), (.5, 690), (1., 520), (1.6, 610)) * r.uniform(.9, 1.1); return form(voice(f, r, .2, .05), (1200, 260, 1), (2600, 500, .5)) * hump(k, .7) * (1 + .5 * np.sin(2 * np.pi * 17 * k)) + .2 * noise(len(k), r, 200, 900) * hump(k)
def grindylow(r): return put(.9, *[(.02 + r.uniform(0, .6), chirp(.12, r.uniform(180, 420), r.uniform(600, 1100), r, .04)) for _ in range(6)]) + .5 * form(voice(curve(t(.9), (0, 230), (.9, 150)), r, .4, .2), (700, 250, 1)) * hump(t(.9))
def hiss(r): k = t(.9); return noise(len(k), r, 2200, 9000) * curve(k, (0, .1), (.7, 1), (.9, 0)) + .3 * noise(len(k), r, 80, 300) * (k / .9)
def blast(r): k = t(1.); return np.tanh(3 * (noise(len(k), r, 40, 1800) * bell(k, .004, .2) + np.sin(phase(150 * np.exp(-k / .08) + 38)) * np.exp(-k / .22))) + .2 * noise(len(k), r, 1500, 6000) * bell(k, .01, .25)
def growl(r): k = t(1.8); return np.tanh(2 * form(voice(np.full(len(k), 52.) * r.uniform(.9, 1.1), r, .3, .12), (260, 120, 1), (700, 200, .6), (1700, 500, .2))) * hump(k, .5) * (1 + .5 * np.sin(2 * np.pi * 19 * k))
def bark3(r): return put(1.3, *[(.02 + .22 * i, form(voice(curve(t(.3), (0, f), (.08, f * 1.5), (.3, f * .7)), r, .4, .1), (500, 200, 1), (1100, 300, .7), (2400, 600, .3)) * bell(t(.3), .012, .09)) for i, f in enumerate((92, 78, 104))])
def snore(r): k = t(3.6); inn = form(noise(len(k), r, 60, 1500), (240, 140, 1), (800, 300, .4)) * np.exp(-((k - .9) / .5) ** 2) * (1 + .9 * np.sin(2 * np.pi * 24 * k)); out = form(noise(len(k), r, 200, 3000), (500, 250, 1), (1600, 500, .3)) * np.exp(-((k - 2.5) / .55) ** 2) * .5; return inn / np.abs(inn).max() + out / np.abs(out).max() * .5
def yawn(r): k = t(2.2); return form(voice(curve(k, (0, 90), (.7, 190), (2.2, 70)), r, .5, .05), (600, 220, 1), (1200, 300, .4)) * hump(k, .8)
def woof(r): f = r.uniform(130, 160); return put(.75, *[(.02 + .3 * i, form(voice(curve(t(.24), (0, f), (.06, f * 1.7), (.24, f * .8)), r, .35, .06), (650, 220, 1), (1300, 300, .6)) * bell(t(.24), .01, .07)) for i in range(2)])
def whine(r): k = t(1.); return form(voice(curve(k, (0, 620), (.3, 900), (1, 560)) * r.uniform(.95, 1.05), r, .15), (900, 300, 1), (1900, 400, .4)) * hump(k, .7)
def squid(r): k = t(3.); return form(voice(curve(k, (0, 38), (1.5, 58), (3, 32)), r, .4, .06), (120, 60, 1), (300, 90, .5)) * hump(k) + .4 * noise(len(k), r, 50, 250) * hump(k)
def splash(r): k = t(1.4); return noise(len(k), r, 200, 4500) * bell(k, .02, .32) + put(1.4, *[(r.uniform(.2, 1.1), chirp(.1, r.uniform(300, 700), r.uniform(700, 1400), r, .03) * .3) for _ in range(12)])
def peeves(r): f = r.uniform(420, 500); return put(1.2, *[(.02 + .11 * i, form(voice(curve(t(.1), (0, f * (1.5 - .05 * i)), (.1, f * (1.1 - .05 * i))), r, .15), (1300, 300, 1), (2700, 500, .7)) * hump(t(.1), .5)) for i in range(9)])
def raspberry(r): k = t(.9); f = curve(k, (0, 70), (.9, 48)); return np.tanh(4 * (np.sin(phase(f * (1 + .1 * np.sin(2 * np.pi * 7 * k)))) - .2)) * hump(k, .4) * .6 + .5 * noise(len(k), r, 400, 3000) * (np.sin(phase(f)) > 0) * hump(k, .4)
def skrewt(r): k = t(.9); return put(.9, *[(r.uniform(0, .8), noise(int(R * .03), r, 900, 5000) * np.exp(-t(.03) / .005)) for _ in range(22)]) + .3 * noise(len(k), r, 3000, 9000) * hump(k)
def aragog(r): k = t(2.); x = put(2., *[(.05 + .12 * i + r.uniform(0, .05), noise(int(R * .05), r, 500, 3500) * np.exp(-t(.05) / .009)) for i in range(14)]); return x + .8 * form(voice(curve(k, (0, 58), (2, 44)), r, .5, .1), (300, 110, 1), (800, 200, .4)) * hump(k, .6)
def whistle(r): k = t(1.5); f = curve(k, (0, 1500), (.35, 2100), (.5, 2100), (.7, 1650), (1.5, 2300)) * (1 + .008 * np.sin(2 * np.pi * 27 * k)); return (np.sin(phase(f)) + .06 * noise(len(k), r, 1500, 6000)) * hump(k, .4) * np.where((k > .52) & (k < .6), .1, 1)
def button(r): k = t(.9); return sum(np.sin(2 * np.pi * f * k) * np.exp(-k / d) for f, d in ((2637, .16), (3951, .1), (5274, .07))) + .5 * np.sin(2 * np.pi * 3520 * k) * np.exp(-np.clip(k - .12, 0, None) / .2) * (k > .12)
def pencil(r): k = t(1.); return noise(len(k), r, 1800, 7000) * (.5 + .5 * np.sin(2 * np.pi * (5 + 2 * np.sin(3 * k)) * k)) ** 2 * hump(k, .3)
def friend(r): k = t(1.6); return sum(np.sin(2 * np.pi * f * (k - .13 * i)) * (k > .13 * i) * np.exp(-np.clip(k - .13 * i, 0, None) / .5) for i, f in enumerate((587.33, 739.99, 880, 1174.66))) * np.clip((1.6 - k) / .2, 0, 1)

LIST = {'thestral': (thestral, 3, .6, 24), 'thestral_flap': (flap, 3, .7, 32), 'snort': (snort, 3, .5, 16), 'unicorn': (unicorn, 3, .5, 24), 'centaur': (centaur, 3, .6, 16), 'centaur_bow': (bow, 2, .7, 24), 'bowtruckle': (bowtruckle, 3, .35, 10), 'pixie': (pixie, 3, .45, 16), 'pixie_buzz': (pixie_buzz, 1, .2, 8), 'boggart': (boggart, 3, .7, 24), 'boggart_change': (boggart_change, 2, .8, 24), 'boggart_pop': (boggart_pop, 1, .8, 32),
        'phoenix_song': (phoenix_song, 3, .6, 32), 'phoenix': (phoenix, 2, .5, 16), 'house_elf': (elf, 4, .45, 12), 'elf_snap': (elf_snap, 1, .8, 20), 'ghost': (ghost, 3, .4, 14), 'myrtle_sob': (sob, 2, .5, 16), 'owl': (owl, 3, .5, 28), 'owl_screech': (screech, 2, .5, 24), 'student': (student, 5, .35, 10), 'merperson': (merperson, 3, .6, 24), 'grindylow': (grindylow, 3, .55, 16), 'fuse': (hiss, 2, .55, 16), 'blast': (blast, 2, .9, 40),
        'fluffy_growl': (growl, 2, .8, 32), 'fluffy_bark': (bark3, 2, .95, 48), 'fluffy_snore': (snore, 1, .7, 24), 'fluffy_yawn': (yawn, 2, .6, 24), 'fang': (woof, 3, .7, 24), 'fang_whine': (whine, 2, .5, 16), 'squid': (squid, 2, .8, 48), 'squid_splash': (splash, 2, .8, 40), 'peeves': (peeves, 3, .6, 28), 'peeves_raspberry': (raspberry, 1, .7, 28), 'skrewt': (skrewt, 3, .5, 16), 'aragog': (aragog, 3, .8, 32), 'whistle': (whistle, 1, .6, 48), 'button': (button, 1, .5, 20), 'sketch': (pencil, 2, .35, 8), 'friend': (friend, 1, .6, 16)}
def main():
    d = A / 'sounds/creatures'; d.mkdir(parents=True, exist_ok=True); js = {}
    for name, (f, n, peak, far) in LIST.items():
        files = []
        for i in range(n):
            x = f(np.random.default_rng(sum(name.encode()) * 10 + i)); assert np.isfinite(x).all(), name; x = x - x.mean(); x[-400:] *= np.linspace(1, 0, 400); x = (x / np.abs(x).max() * peak * 32767).astype('<i2'); q = f'{name}{i + 1}' if n > 1 else name
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '3', str(d / f'{q}.ogg')], input=x.tobytes(), check=True)
            files.append({'name': f'hogwarts_saga:creatures/{q}', 'attenuation_distance': far})
        js['creatures.' + name] = {'subtitle': f'subtitles.hogwarts_saga.creatures.{name}', 'sounds': files}
    (A / 'sounds.json').write_text(json.dumps(js, indent=1) + '\n', 'utf-8', newline='\n'); print(len(js), 'sounds', sum(p.stat().st_size for p in d.iterdir()) // 1024, 'KB')
if __name__ == '__main__': main()
