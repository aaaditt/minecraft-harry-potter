"""The music of the saga, written for orchestra.py. All tunes are our own.

One short call belongs to the school (MOTIF: fifth, tonic, second, raised fourth, third) and returns in most pieces, changed: bright at the gate, broken in the dungeon,
in minor for the empty chairs, whole again at the end. Each function returns (Score, loudness of single players)."""
from orchestra import Score, voices, bass, chord, midi
import numpy as np


# ---------- writing helpers

def prog(text):
    """'D:4 E/D:4' -> [(beat, name, beats), ...]"""
    out, b = [], 0.0
    for w in text.split():
        if w == '|': continue
        n, d = w.rsplit(':', 1); out.append((b, n, float(d))); b += float(d)
    return out

def level(shape, b): return 1 if not shape else float(np.interp(b, [x for x, _ in shape], [y for _, y in shape]))

def pad(s, inst, at, text, lo, hi, n=3, vel=.4, shape=None, tie=True, gate=1.0, **k):
    """Held chords; a voice that keeps its note is not struck again."""
    ps = prog(text); vs = voices([x[1] for x in ps], lo, hi, n)
    for v in range(n):
        i = 0
        while i < len(ps):
            j, d = i + 1, ps[i][2]
            while tie and j < len(ps) and vs[j][v] == vs[i][v] and d < 8: d += ps[j][2]; j += 1
            s.play(inst, at + ps[i][0], vs[i][v], d, vel * level(shape, ps[i][0]), gate, **k); i = j
    return vs

def low(s, inst, at, text, vel=.45, lo='E1', shape=None, style='hold', **k):
    ps = prog(text)
    for (b, name, d), p in zip(ps, bass([x[1] for x in ps], lo)):
        g = vel * level(shape, b); fifth = p + 7 if (p + 7) % 12 in chord(name)[1] else p + 12
        if style == 'hold': s.play(inst, at + b, p, d, g, **k)
        elif style == 'two': # one and three
            for i in np.arange(0, d, 2): s.play(inst, at + b + i, p if i % 4 == 0 else fifth, min(1, d), g * (1 if i % 4 == 0 else .8), **k)
        elif style == 'waltz':
            for i in np.arange(0, d, 3): s.play(inst, at + b + i, p if i % 6 == 0 else fifth, 1, g, **k)
        elif style == 'pulse':
            for i in np.arange(0, d, .5): s.play(inst, at + b + i, p, .4, g * (1 if i % 2 == 0 else .68), **k)

def arp(s, inst, at, text, lo, hi, unit=.5, order=(0, 1, 2, 3, 2, 1), vel=.4, shape=None, ring=2.0, rest=(), **k):
    """Broken chords: order counts the chord's notes from lo upwards."""
    for b, name, d in prog(text):
        pcs = chord(name)[1]; ns = [p for p in range(midi(lo), midi(hi) + 1) if p % 12 in pcs]
        for i in range(int(round(d / unit))):
            j = order[i % len(order)]
            if j is None or i % 8 in rest: continue
            s.play(inst, at + b + i * unit, ns[min(j, len(ns) - 1)], min(unit * ring, d - i * unit + .15 * unit), vel * level(shape, b + i * unit) * (1.12 if i % len(order) == 0 else .92), **k)

def offbeats(s, inst, at, text, lo, hi, beats=(1, 2), bar=3, vel=.35, n=3, d=.4, shape=None, **k):
    ps = prog(text); vs = voices([x[1] for x in ps], lo, hi, n)
    for (b, _, l), v in zip(ps, vs):
        for i in np.arange(0, l, bar):
            for o in beats:
                if i + o < l:
                    for p in v: s.play(inst, at + b + i + o, p, d, vel * level(shape, b), **k)

def hits(s, inst, at, pitch, beats, vel=.5, d=.5, **k):
    for b in beats: s.play(inst, at + b, pitch, d, vel, **k)

def roll(s, at, pitch, beats, v0, v1, rate=.125):
    n = int(beats / rate)
    for i in range(n): s.play('timpani', at + i * rate, pitch, rate, (v0 + (v1 - v0) * i / n) * (1 if i % 2 else .9))


# ---------- 1 the gate: title screen and first arrival. D with a raised fourth, 4/4

def title():
    s = Score(140, [(0, 72), (16, 76), (80, 80), (112, 78), (128, 66), (140, 50)], 11, 5, (2.8, 3400))
    intro = 'D:4 E/D:4 D:4 E/D:4'; a = 'D:4 D:4 Bm7:4 E:4 | G:4 D/F#:4 Em7:4 A7sus4:2 A:2'; b = 'Bm:4 F#m/A:4 G:4 D/F#:4 | Em7:4 G:4 C:4 A7sus4:2 A:2'
    arp(s, 'harp', 0, intro + ' ' + a, 'D3', 'A5', .5, (0, 2, 3, 4, 6, 4, 3, 2), .34)
    arp(s, 'harp', 48, b, 'B2', 'F#5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .30); arp(s, 'harp', 80, a, 'D3', 'A5', .5, (0, 2, 4, 5, 7, 5, 4, 2), .36)
    pad(s, 'violas', 0, intro, 'D4', 'B4', 2, .20, [(0, .5), (16, 1.3)]); s.play('basses', 8, 'D2', 8, .28); s.play('celli', 0, 'D3', 16, .26)
    s.line('celesta', 8, 'A5/1.5 D6/.5 E6/1 G#6/1 F#6/3.5', .5)
    first = 'A4/1.5 D5/.5 E5/1 G#5/1 | F#5/3 D5/.5 E5/.5 | F#5/1.5 A5/.5 E5/1 D5/1 | B4/3 r/1 | B4/1.5 D5/.5 G5/1 A5/1 | F#5/2 E5/1 D5/1 | E5/1.5 F#5/.5 G5/1 B4/1 | D5/2 C#5/2'
    s.line('flute', 16, first, .55, [(0, .9), (16, 1.1), (32, .9)]); s.line('violins', 32, 'B4/1.5 D5/.5 G5/1 A5/1 | F#5/2 E5/1 D5/1 | E5/1.5 F#5/.5 G5/1 B4/1 | D5/2 C#5/2', .34)
    pad(s, 'violins2', 16, a, 'F#4', 'E5', 2, .26); pad(s, 'violas', 16, a, 'A3', 'A4', 2, .28); low(s, 'celli', 16, a, .36, 'C2'); low(s, 'basses', 32, 'G:4 D/F#:4 Em7:4 A:4', .34)
    s.line('horns', 48, 'F#4/2 D4/1 F#4/1 | A4/3 C#4/1 | B3/1.5 D4/.5 G4/1 B4/1 | A4/3 F#4/1 | G4/2 E4/1 G4/1 | B4/2 A4/1 G4/1 | E4/1.5 G4/.5 C5/1 B4/1 | A4/4', .6, [(0, .85), (20, 1), (32, 1.15)])
    sw = [(0, .7), (16, .85), (32, 1.25)]; pad(s, 'violins', 48, b, 'D5', 'C6', 2, .34, sw); pad(s, 'violas', 48, b, 'B3', 'B4', 2, .34, sw); pad(s, 'choir_oo', 48, b, 'F#4', 'E5', 3, .30, sw); low(s, 'celli', 48, b, .42, 'C2', sw); low(s, 'basses', 48, b, .4, 'E1', sw)
    roll(s, 76, 'A2', 4, .1, .55); s.play('cymbal', 77, 60, 3, .7)
    s.line('violins:tune', 80, first, .74, [(0, 1), (16, 1.12), (32, 1)]); s.line('violins2:tune', 80, first, .5, up=-12); s.line('trumpets', 80, 'r/4 r/2 F#4/.5 A4/.5 D5/1 | r/4 | r/2 B4/1 E5/1 | r/4 | r/2 A4/1 D5/1 | r/4 | E5/2 E5/1 C#5/1', .42)
    pad(s, 'choir', 80, a, 'D4', 'D5', 3, .46); pad(s, 'horns', 80, a, 'F#3', 'F#4', 2, .40); pad(s, 'violas', 80, a, 'D4', 'C#5', 2, .40); low(s, 'celli', 80, a, .5, 'C2'); low(s, 'basses', 80, a, .5); low(s, 'trombones', 96, 'G:4 D/F#:4 Em7:4 A:4', .34, 'E2')
    for b_, p in ((80, 'D2'), (88, 'B2'), (96, 'G2'), (104, 'E2')): s.play('timpani', b_, p, 2, .6)
    s.play('crash', 80, 60, 1, .5); hits(s, 'glock', 80, 'D6', (0,), .3); s.line('glock', 84, 'F#6/1 r/3 r/4 B5/1', .26)
    end = 'D:4 E/D:4 D:4 G/D:4 | D:12'; pad(s, 'violins', 112, end, 'F#4', 'B5', 3, .32, [(0, 1), (28, .4)]); pad(s, 'choir_oo', 112, 'D:4 E/D:4 D:4 G/D:4 D:8', 'A3', 'B4', 2, .26, [(0, 1), (24, .5)]); low(s, 'celli', 112, end, .34, 'C2'); s.play('basses', 112, 'D2', 20, .3)
    arp(s, 'harp', 112, 'D:4 E/D:4 D:4 G/D:4', 'D3', 'A5', .5, (0, 2, 3, 4, 6, 4, 3, 2), .28); s.line('horn', 112, 'A3/1.5 D4/.5 E4/1 G#4/1 F#4/4', .42); s.line('celesta', 120, 'A5/1.5 D6/.5 E6/1 G#6/1 F#6/3', .42)
    s.chord('harp', 128, 'D3 A3 D4 F#4 A4 D5 F#5', 6, .34, .12); s.play('celesta', 130, 'D7', 4, .24)
    return s, {'choir': .85}


# ---------- 2 the castle by day: a walk through busy corridors. G with a lowered seventh, 4/4

def castle_day():
    s = Score(144, [(0, 100), (96, 104), (136, 98), (144, 80)], 12, 4, (2.2, 3600))
    a = 'G:4 F/G:4 G:4 C:2 D:2 | Em:4 C:4 Am7:4 D:4'; b = 'C:4 G/B:4 Am:4 Em:4 | F:4 C/E:4 D7sus4:4 D:4'; c = 'Eb:4 Bb/D:4 Cm7:4 G/B:4 | Am7:4 C:4 D7sus4:4 D:4'
    tune = 'D5/.5 G5/.5 A5/.5 B5/.5 G5/1 D5/1 | C5/1 A4/.5 C5/.5 F5/1.5 E5/.5 | D5/.5 B4/.5 D5/.5 G5/.5 B5/1 A5/.5 G5/.5 | E5/1 G5/1 F#5/2 | G5/.5 E5/.5 B4/1 E5/.5 F#5/.5 G5/1 | E5/1.5 D5/.5 C5/1 E5/1 | A4/.5 C5/.5 E5/.5 G5/.5 F#5/.5 E5/.5 C5/1 | D5/3 r/1'
    low(s, 'pizz_low', 0, 'G:4 F/G:4', .46, 'E2', style='two'); arp(s, 'pizz', 0, 'G:4 F/G:4', 'D4', 'D5', .5, (0, None, 1, 2, None, 1, 2, 1), .36)
    low(s, 'pizz_low', 8, a, .46, 'E2', style='two'); arp(s, 'pizz', 8, a, 'B3', 'D5', .5, (None, 1, 2, 1, None, 3, 2, 1), .33); s.line('clarinet', 8, tune, .54)
    s.line('bassoon', 24, 'E3/1 G3/1 B3/2 | C4/1 G3/1 E3/2 | A3/1 C4/1 G3/1 E3/1 | F#3/1 A3/1 D3/2', .40)
    low(s, 'pizz_low', 40, b, .44, 'E2', style='two'); pad(s, 'violins2', 40, b, 'E4', 'E5', 2, .28); pad(s, 'violas', 40, b, 'G3', 'G4', 2, .28); low(s, 'celli', 40, b, .3, 'C2')
    s.line('oboe', 40, 'G5/2 E5/1 C5/1 | D5/3 B4/1 | C5/1 E5/1 A5/1.5 G5/.5 | G5/2 E5/2 | F5/1.5 A5/.5 C6/1 A5/1 | G5/2 E5/1 C5/1 | D5/1 G5/1 A5/1 G5/1 | F#5/3 r/1', .5, [(0, .85), (20, 1.15), (32, .9)])
    low(s, 'pizz_low', 72, a, .5, 'E2', style='two'); arp(s, 'violas:short', 72, a, 'G3', 'D5', .5, (0, 2, 1, 2), .30, None, .6); s.line('violins', 72, tune, .5); s.line('flute', 72, tune, .5, up=12, gate=.85); pad(s, 'horns', 72, a, 'D3', 'E4', 2, .26); low(s, 'celli', 72, a, .32, 'C2')
    hits(s, 'triangle', 72, 60, (0, 8, 16, 24), .5); hits(s, 'wood', 72, 84, [i + .5 for i in range(0, 32, 4)], .28)
    sw = [(0, .8), (16, 1.1), (32, 1.25)]; pad(s, 'violins', 104, c, 'Eb5', 'D6', 2, .36, sw); pad(s, 'violas', 104, c, 'G3', 'A4', 2, .36, sw); low(s, 'celli', 104, c, .42, 'C2', sw); low(s, 'basses', 104, c, .38, 'E1', sw)
    s.line('horn', 104, 'Bb3/1.5 Eb4/.5 F4/1 A4/1 | G4/0.5 F4/2.5 D4/1 | Eb4/1 G4/1 Bb4/2 | B4/2 G4/2 | E4/1 G4/1 C5/2 | E5/1 C5/1 G4/2 | A4/4 | F#4/4', .6, sw); arp(s, 'harp', 104, c, 'G3', 'G5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .28)
    s.line('clarinet', 136, 'D5/.5 G5/.5 A5/.5 B5/.5 G5/1 D5/1 | G4/1', .44); low(s, 'pizz_low', 136, 'G:4', .42, 'E2', style='two'); s.play('pizz_low', 140, 'G2', 1, .5); s.chord('pizz', 140, 'B3 D4 G4', 1, .36); pad(s, 'violas', 136, 'G:5', 'B3', 'G4', 2, .2)
    return s, {}


# ---------- 3 the moving staircases: a clockwork waltz. B flat, 3/4

def staircases():
    s = Score(168, [(0, 148), (144, 152), (160, 140), (168, 96)], 13, 4, (2.3, 3600))
    a = 'Bb:6 Gb/Bb:6 Bb:6 Eb:3 F:3 | Gm:6 Eb:6 Cm7:6 F:6'; b = 'Db:6 Ab/C:6 Bbm:6 F/A:6 | Gb:6 Db/F:6 Ebm7:6 F7:6'
    def oom(at, t, v): low(s, 'pizz_low', at, t, v, 'F2', style='waltz'); offbeats(s, 'pizz', at, t, 'F3', 'F4', (1, 2), 3, v * .62)
    one = 'F5/1 D5/.5 F5/.5 Bb5/1 | A5/1 F5/2 | Gb5/1 Db5/.5 Gb5/.5 Bb5/1 | Ab5/1 Gb5/2 | F5/.5 G5/.5 F5/1 D5/1 | Bb4/1 D5/1 F5/1 | G5/1.5 Eb5/.5 Bb4/1 | A4/1 C5/1 F5/1 | D5/1 Bb4/.5 D5/.5 G5/1 | F5/1 D5/2 | Eb5/1 G5/1 Bb5/1 | Bb5/1 G5/2 | C5/.5 D5/.5 Eb5/1 G5/1 | F5/1 Eb5/1 C5/1 | A4/1 C5/1 Eb5/1 | F5/2 r/1'
    oom(0, 'Bb:6 Bb:6', .42); oom(12, a, .42); s.line('musicbox', 12, one, .5, up=12); s.line('clarinet', 36, 'D4/3 F4/3 | G4/3 Eb4/3 | Eb4/3 G4/3 | A4/3 F4/3', .36)
    two = 'F5/2 Db5/1 | Ab5/3 | Eb5/2 C5/1 | Ab5/2 Gb5/1 | F5/2 Db5/1 | Bb4/2 Db5/1 | C5/2 A4/1 | F5/3 | Gb5/2 Bb5/1 | Db6/2 Bb5/1 | Ab5/2 F5/1 | Db5/2 F5/1 | Gb5/1.5 F5/.5 Eb5/1 | Bb4/1 Db5/1 Gb5/1 | F5/2 Eb5/1 | C5/3'
    oom(60, b, .4); s.line('violins', 60, two, .46, [(0, .9), (30, 1.15), (48, .9)]); pad(s, 'violas', 60, b, 'Ab3', 'Ab4', 2, .26); low(s, 'celli', 60, b, .3, 'C2'); s.line('flute', 84, 'r/1 Bb5/1 Db6/1 | Gb6/3 | r/1 Ab5/1 Db6/1 | F6/3 | r/1 Gb5/1 Bb5/1 | Eb6/3 | r/1 A5/1 C6/1 | Eb6/3', .36)
    oom(108, a, .48); s.line('violins', 108, one, .46); s.line('musicbox', 108, one, .4, up=12); s.line('bassoon', 108, 'Bb2/1 D3/1 F3/1 | Bb3/1 F3/1 D3/1 | Gb3/1 Db3/1 Bb2/1 | Db3/1 Gb3/1 Bb3/1 | Bb3/1 F3/1 D3/1 | Bb2/1 D3/1 F3/1 | G3/3 | A3/3 | G3/1 D3/1 Bb2/1 | G2/1 Bb2/1 D3/1 | Eb3/1 G3/1 Bb3/1 | G3/1 Eb3/2 | C3/1 Eb3/1 G3/1 | Bb3/1 G3/1 Eb3/1 | F3/1 A3/1 C4/1 | F3/2 r/1', .42)
    hits(s, 'wood', 108, 88, range(0, 48, 3), .3); hits(s, 'glock', 108, 'Bb5', (0, 24), .3); pad(s, 'horns', 132, 'Gm:6 Eb:6 Cm7:6 F:6', 'F3', 'Eb4', 2, .24)
    s.line('musicbox', 156, 'F6/1 D6/.5 F6/.5 Bb6/1 | A6/1 F6/2 | F6/1 D6/1 Bb5/1', .36); oom(156, 'Bb:6', .32); s.chord('harp', 165, 'Bb2 F3 D4 Bb4 D5', 3, .36, .06); s.play('celesta', 165, 'Bb6', 3, .3)
    return s, {'musicbox': 1.25}


# ---------- 4 the castle at night. A in the Dorian scale, 4/4, slow and sparse

def castle_night():
    s = Score(112, [(0, 60), (96, 58), (112, 46)], 14, 5, (3.2, 2600), 1.15)
    a = 'Am:8 D/A:8 | Fmaj7:4 C/E:4 D:4 Esus4:4'; b = 'F:4 G:4 Am:8 | Dm7:4 F:4 Bm7b5:4 E:4'
    pad(s, 'violas', 0, a, 'A3', 'A4', 2, .22, [(0, .4), (8, 1)], a=.6); s.play('basses', 0, 'A1', 16, .24, a=1.0); low(s, 'celli', 16, 'Fmaj7:4 C/E:4 D:4 Esus4:4', .26, 'C2', a=.4)
    s.line('celesta', 4, 'E5/1 A5/1 r/2 | B5/1.5 D6/.5 r/2 | F#5/1 A5/1 r/6 | C6/1 A5/1 E5/2 | F#5/2 r/2', .42); arp(s, 'harp', 16, 'Fmaj7:4 C/E:4 D:4 Esus4:4', 'E3', 'E5', 1, (0, 2, 3, 4), .24, None, 3)
    s.line('clarinet', 32, 'E4/1.5 A4/.5 B4/2 | r/1 C5/1 B4/1 G4/1 | A4/2 F#4/2 | r/1 D4/1 E4/1 F#4/1 | A4/3 E4/1 | G4/2 E4/2 | F#4/1.5 A4/.5 D5/2 | B4/3 r/1', .44, [(0, .8), (16, 1.1), (32, .8)])
    pad(s, 'violins2', 32, a, 'C4', 'C5', 2, .22, a=.5); pad(s, 'violas', 32, a, 'A3', 'F4', 2, .22, a=.5); low(s, 'celli', 32, a, .26, 'C2', a=.4); s.play('celesta', 44, 'E6', 2, .26); s.play('celesta', 45, 'D6', 2, .22); arp(s, 'harp', 32, a, 'A3', 'E5', 1, (0, 2, None, 3, None, 4, 2, None), .22, None, 3)
    s.line('violin', 64, 'C5/2 A4/1 C5/1 | D5/2 B4/2 | C5/1.5 B4/.5 A4/2 | r/1 E5/1 C5/1 A4/1 | D5/2 F5/1.5 E5/.5 | C5/2 A4/2 | B4/2 D5/1 A4/1 | G#4/4', .46, [(0, .8), (16, 1.1), (24, 1), (32, .7)])
    sw = [(0, .8), (18, 1.2), (32, .8)]; pad(s, 'choir_oo', 64, b, 'A3', 'A4', 3, .24, sw); pad(s, 'violas', 64, b, 'F3', 'F4', 2, .24, sw, a=.5); low(s, 'celli', 64, b, .32, 'C2', sw); low(s, 'basses', 64, b, .28, 'E1', sw); arp(s, 'harp', 64, b, 'F3', 'F5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .18, None, 3)
    pad(s, 'violas', 96, 'Am:4 D/A:4 Am:8', 'A3', 'A4', 2, .20, a=.6); s.play('celli', 96, 'A2', 15, .24, a=.6); s.play('basses', 96, 'A1', 14, .22, a=.8); s.line('celesta', 96, 'E5/1.5 A5/.5 B5/1 D#6/1 C6/2 r/2 | r/2 E6/1 A6/4', .36); s.play('chimes', 104, 'A3', 6, .24)
    return s, {}


# ---------- 5 the common room: a fire, a chair, nobody in a hurry. F, 3/4

def common_room():
    s = Score(132, [(0, 84), (24, 88), (108, 84), (132, 58)], 15, 4.5, (1.8, 2800), .85)
    a = 'F:3 C/E:3 Dm:3 Am/C:3 | Bb:3 F/A:3 Gm7:3 C:3'; a2 = 'F:3 C/E:3 Dm:3 Am/C:3 | Bb:3 C7:3 F:6'; b = 'Dm:3 Bb:3 F:3 C:3 | Gm:3 Dm/F:3 Eb:3 C7sus4:3'
    def lute(at, t, v=.5): arp(s, 'lute', at, t, 'C3', 'A4', .5, (0, 2, 3, 4, 3, 2), v, None, 3)
    lute(0, 'F:3 C/E:3 F:3 C/E:3', .44); low(s, 'celli', 6, 'F:3 C/E:3', .22, 'C2'); lute(12, a + ' ' + a2); low(s, 'pizz_low', 12, a + ' ' + a2, .28, 'E2')
    t1 = 'C5/1 F5/1 A5/1 | G5/2 E5/1 | F5/1 D5/1 A4/1 | C5/3 | D5/1 F5/1 Bb5/1 | A5/1.5 G5/.5 F5/1 | G5/1 F5/1 D5/1 | C5/3'; t2 = 'C5/1 F5/1 A5/1 | G5/2 C6/1 | A5/1 F5/1 D5/1 | E5/3 | D5/1 F5/1 Bb5/1 | A5/1 G5/1 E5/1 | F5/3 | r/3'
    s.line('clarinet', 12, t1, .48, up=-12); s.line('clarinet', 36, t2, .48, up=-12); pad(s, 'violas', 36, a2, 'F3', 'F4', 2, .22)
    lute(60, b, .42); s.line('oboe', 60, 'A4/1 D5/1 F5/1 | F5/1.5 E5/.5 D5/1 | C5/1 F5/1 A5/1 | G5/3 | Bb5/1.5 A5/.5 G5/1 | F5/1 D5/1 A4/1 | Bb4/1 Eb5/1 G5/1 | F5/2 E5/1', .46, [(0, .85), (15, 1.1), (24, .85)])
    pad(s, 'violins2', 60, b, 'D4', 'D5', 2, .24); pad(s, 'violas', 60, b, 'F3', 'G4', 2, .24); low(s, 'celli', 60, b, .32, 'C2')
    lute(84, a2, .46); s.line('violins', 84, t2, .36, up=0); s.line('cello', 84, 'A3/3 | G3/3 | F3/2 A3/1 | C4/3 | Bb3/2 F3/1 | G3/1 Bb3/1 C4/1 | A3/6', .42); pad(s, 'violas', 84, a2, 'F3', 'F4', 2, .26); low(s, 'celli', 84, a2, .28, 'C2'); s.line('celesta', 87, 'r/2 C6/1 | r/3 | r/1 E6/1 C6/1 | r/6 | A6/3', .24)
    lute(108, 'F:3 C/E:3 Bb/D:3 F/C:3 | Bb:3 C7:3', .38); pad(s, 'violas', 108, 'F:3 C/E:3 Bb/D:3 F/C:3 Bb:3 C7:3 F:6', 'F3', 'F4', 2, .22, [(0, 1), (24, .6)]); low(s, 'celli', 108, 'F:3 C/E:3 Bb/D:3 F/C:3 Bb:3 C7:3 F:6', .26, 'C2'); s.line('clarinet', 108, 'A4/2 G4/1 | E4/3 | F4/2 D4/1 | C4/3 | D4/1 F4/1 Bb4/1 | G4/2 E4/1 | F4/5', .4); s.chord('lute', 126, 'F3 C4 F4 A4 C5 F5', 5, .4, .14)
    return s, {'lute': 2.0}


# ---------- 6 the Great Hall: a thousand candles. B flat, 4/4, broad

def great_hall():
    s = Score(124, [(0, 66), (32, 70), (96, 70), (112, 62), (124, 48)], 16, 5.5, (3.4, 3000), 1.1)
    h1 = 'Bb:4 Eb/Bb:4 F/A:4 Gm:4 | Eb:4 Bb/D:4 Cm7:4 F:4'; h2 = 'Gm:4 Dm/F:4 Eb:4 Bb/D:4 | Ab:4 Eb/G:4 F7sus4:4 F:4'
    pad(s, 'organ', 0, h1, 'D4', 'D5', 3, .34, [(0, .8), (32, 1)]); low(s, 'organ:pedal', 0, h1, .40, 'E2'); pad(s, 'men', 16, 'Eb:4 Bb/D:4 Cm7:4 F:4', 'Bb2', 'C4', 2, .24)
    hymn = 'D5/2 F5/1 Bb4/1 | Eb5/2 G5/2 | F5/1.5 Eb5/.5 C5/2 | D5/1 Bb4/1 G4/2 | G4/1 Bb4/1 Eb5/2 | D5/2 F5/2 | Eb5/1.5 D5/.5 C5/1 Bb4/1 | C5/4'
    s.line('horn', 16, 'r/4 | F4/4 | G4/2 Eb4/2 | F4/4', .36); s.line('choir', 32, hymn, .54, [(0, .8), (16, 1.1), (32, .9)]); pad(s, 'choir:low', 32, h1, 'F3', 'Bb4', 3, .36); pad(s, 'organ', 32, h1, 'D4', 'D5', 3, .22); low(s, 'organ:pedal', 32, h1, .30, 'E2'); low(s, 'celli', 32, h1, .32, 'C2'); arp(s, 'harp', 48, 'Eb:4 Bb/D:4 Cm7:4 F:4', 'G3', 'G5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .26)
    sw = [(0, .75), (16, 1.05), (28, 1.35), (32, 1.3)]; s.line('violins', 64, 'D5/2 Bb4/1 D5/1 | F5/2 A4/1 D5/1 | G5/1.5 F5/.5 Eb5/2 | D5/2 F5/2 | Eb5/1.5 Ab5/.5 C6/1 Bb5/1 | Bb5/2 G5/1 Eb5/1 | F5/2 Bb5/2 | A5/4', .58, sw); s.line('violins2', 64, 'D5/2 Bb4/1 D5/1 | F5/2 A4/1 D5/1 | G5/1.5 F5/.5 Eb5/2 | D5/2 F5/2 | Eb5/1.5 Ab5/.5 C6/1 Bb5/1 | Bb5/2 G5/1 Eb5/1 | F5/2 Bb5/2 | A5/4', .42, sw, up=-12)
    pad(s, 'horns', 64, h2, 'F3', 'F4', 3, .38, sw); pad(s, 'violas', 64, h2, 'D4', 'D5', 2, .36, sw); low(s, 'celli', 64, h2, .44, 'C2', sw); low(s, 'basses', 64, h2, .42, 'E1', sw); pad(s, 'choir_oo', 64, h2, 'F4', 'F5', 2, .28, sw); arp(s, 'harp', 64, h2, 'G3', 'G5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .24)
    roll(s, 92, 'F2', 4, .08, .5); s.play('cymbal', 93, 60, 3, .6)
    fin = 'Bb:4 Gb:4 Ab:4 Bb:4'; s.line('trumpets', 96, 'F4/1.5 Bb4/.5 C5/1 E5/1 | Db5/3 Bb4/1 | C5/1.5 Eb5/.5 Ab4/2 | Bb4/4', .5); pad(s, 'choir', 96, fin, 'D4', 'F5', 3, .5); pad(s, 'horns', 96, fin, 'F3', 'F4', 3, .44); pad(s, 'violins', 96, fin, 'Bb4', 'Bb5', 3, .42); low(s, 'trombones', 96, fin, .42, 'E2'); low(s, 'basses', 96, fin, .48); low(s, 'organ:pedal', 96, fin, .42, 'E2'); hits(s, 'timpani', 96, 'Bb2', (0, 12), .62); s.play('crash', 96, 60, 1, .5); s.play('chimes', 96, 'Bb4', 4, .4)
    pad(s, 'organ', 112, 'Eb:4 Bb:8', 'D4', 'D5', 3, .26); s.play('organ:pedal', 112, 'Bb2', 12, .28); pad(s, 'choir_oo', 112, 'Eb:4 Bb:8', 'F3', 'Bb4', 3, .26, [(0, 1), (4, .8)]); s.line('celesta', 114, 'F5/1.5 Bb5/.5 C6/1 E6/1 D6/4', .36)
    return s, {'organ': .9}


# ---------- 7 Hogsmeade: a reel in the snow. D with a lowered seventh, 6/8 counted in eighths (beat = eighth)

def hogsmeade():
    s = Score(312, [(0, 288), (288, 294), (306, 262), (312, 170)], 17, 3.5, (1.6, 3800), .7)
    a = 'D:6 D:6 C:6 G:6 | D:6 Bm:6 C:6 D:6'; b = 'Bm:6 G:6 D:6 A:6 | G:6 D/F#:6 C:6 D:6'; c = 'G:6 G:6 D:6 D:6 | Em:6 C:6 A:6 A:6'
    ta = 'A4/1 D5/1 E5/1 F#5/2 D5/1 | A5/1 F#5/1 D5/1 E5/1 F#5/1 D5/1 | E5/1 C5/1 G4/1 C5/1 E5/1 G5/1 | D5/1 B4/1 D5/1 G5/2 F#5/1 | A5/2 F#5/1 D5/1 E5/1 F#5/1 | D5/1 B4/1 D5/1 F#5/2 E5/1 | G5/1 E5/1 C5/1 E5/1 D5/1 C5/1 | D5/3 D5/2 r/1'
    tb = 'B4/1 D5/1 F#5/1 B5/2 A5/1 | G5/1 B5/1 G5/1 D5/2 B4/1 | A4/1 D5/1 F#5/1 A5/2 F#5/1 | E5/1 C#5/1 E5/1 A4/3 | B4/1 D5/1 G5/1 B5/1 A5/1 G5/1 | F#5/1 A5/1 F#5/1 D5/2 A4/1 | C5/1 E5/1 G5/1 E5/1 D5/1 C5/1 | D5/3 D5/2 r/1'
    def strum(at, t, v=.4):
        for bt, n, d in prog(t):
            pcs = chord(n)[1]; ns = [p for p in range(50, 75) if p % 12 in pcs]
            for o, k in ((0, 1), (3, .8), (5, .5)): s.chord('dulcimer', at + bt + o, ns[1:5], 2.5 if o == 0 else 2 if o == 3 else 1, v * k, .06)
    def drum(at, bars, v=.5):
        for i in range(bars): s.play('bodhran', at + i * 6, 'A2', 1, v); s.play('bodhran', at + i * 6 + 3, 'D3', 1, v * .7); s.play('bodhran', at + i * 6 + 5, 'D3', 1, v * .45); s.play('shaker', at + i * 6 + 2, 60, 1, .4); s.play('shaker', at + i * 6 + 4, 60, 1, .3)
    strum(0, 'D:6 D:6 C:6 D:6', .34); drum(12, 2, .36); s.line('whistle', 24, ta, .5, gate=.9); strum(24, a); drum(24, 8); low(s, 'pizz_low', 24, a, .46, 'E2')
    s.line('fiddle', 72, tb, .56, gate=.9); strum(72, b); drum(72, 8); low(s, 'pizz_low', 72, b, .5, 'E2'); pad(s, 'violas', 72, b, 'D4', 'D5', 2, .2)
    s.line('fiddle', 120, ta, .54, gate=.9); s.line('whistle', 120, ta, .42, gate=.9); strum(120, a); drum(120, 8, .56); low(s, 'pizz_low', 120, a, .5, 'E2'); s.line('bassoon', 120, 'D3/3 A3/3 | D3/3 A3/3 | C3/3 G3/3 | G3/3 D3/3 | D3/3 A3/3 | B2/3 F#3/3 | C3/3 G3/3 | D3/5 r/1', .38, gate=.6)
    s.line('clarinet', 168, 'B4/3 D5/3 | G5/4 F#5/1 E5/1 | F#5/3 D5/3 | A4/6 | B4/3 E5/3 | G5/4 E5/2 | C#5/3 E5/3 | A4/5 r/1', .46); pad(s, 'violins2', 168, c, 'G4', 'G5', 2, .24); pad(s, 'violas', 168, c, 'B3', 'B4', 2, .24); low(s, 'celli', 168, c, .34, 'C2'); arp(s, 'harp', 168, c, 'G3', 'B5', 1, (0, 2, 4, 5, 4, 2), .26); hits(s, 'triangle', 168, 60, range(0, 48, 12), .4); hits(s, 'glock', 168, 'D6', (6, 30), .26)
    s.line('fiddle', 216, tb, .6, gate=.9); s.line('whistle', 216, tb, .46, gate=.9); strum(216, b, .46); drum(216, 8, .6); low(s, 'pizz_low', 216, b, .54, 'E2'); pad(s, 'horns', 216, b, 'F#3', 'F#4', 2, .24)
    s.line('fiddle', 264, 'A4/1 D5/1 E5/1 F#5/2 D5/1 | A5/1 F#5/1 D5/1 E5/1 F#5/1 D5/1 | E5/1 C5/1 G4/1 C5/1 E5/1 G5/1 | D5/3 B4/3 | A5/2 F#5/1 D5/1 E5/1 F#5/1 | G5/1 E5/1 C5/1 E5/1 D5/1 C5/1 | D5/3 A4/3 | D5/4', .58, gate=.9); strum(264, 'D:6 D:6 C:6 G:6 D:6 C:6 D:6', .44); drum(264, 7, .56); low(s, 'pizz_low', 264, 'D:6 D:6 C:6 G:6 D:6 C:6 D:6', .5, 'E2'); s.chord('dulcimer', 306, 'D3 A3 D4 F#4 A4 D5', 6, .5, .15); s.play('pizz_low', 306, 'D2', 4, .5); s.play('bodhran', 306, 'A2', 1, .6)
    return s, {'dulcimer': 2.1, 'bodhran': .9, 'shaker': 1.2}


# ---------- 8 the Forbidden Forest: something keeps step with you. E with a lowered second, free pulse

def forest():
    s = Score(104, [(0, 54), (104, 50)], 18, 6, (3.6, 1900), 1.25)
    s.play('basses', 0, 'E1', 30, .30, a=3, r=3); s.play('celli', 2, 'E2', 27, .22, a=3, r=3); s.play('celli:b', 10, 'F2', 6, .14, a=2.5, r=2.5)
    for b, p, d, v in ((4, 'B3', 7, .18), (9, 'C4', 6, .16), (14, 'A#3', 7, .18), (20, 'B3', 8, .18)): s.play('violas', b, p, d, v, a=2, r=2)
    hits(s, 'bassdrum', 0, 'E1', (6, 7.1, 18, 19.1, 30, 31.1, 46, 47.1, 62, 63.1, 78, 79.1, 90), .32)
    s.line('flute', 12, 'B4/1.5 C5/.5 B4/2 | r/1 G4/1 F4/1 E4/3', .42, up=-0); s.line('flute', 26, 'E5/1.5 F5/.5 D5/1 B4/3 | r/1 C5/.5 B4/.5 G#4/3', .40)
    for b, p in ((10.5, 86), (11, 83), (24, 88), (24.5, 82), (40, 90), (40.33, 84), (40.66, 86), (70, 85), (70.5, 91), (94, 88)): s.play('wood', b, p, .2, .26)
    for b, t in ((32, 'E4 F4 B4'), (39, 'D4 G#4 A4'), (46, 'C4 F#4 B4'), (53, 'B3 F4 A4')):
        for i, n in enumerate(t.split()): s.play('violins2', b + i * .7, n, 6.4 - i * .7, .20, a=2, r=1.6)
    s.play('basses', 32, 'C2', 14, .30, a=2, r=2); s.play('basses', 46, 'F1', 14, .30, a=2, r=2); s.play('celli', 32, 'G2', 13, .22, a=2, r=2); s.play('celli', 46, 'C3', 13, .2, a=2, r=2)
    s.line('bassoon', 33, 'E3/2 G3/1 F3/1 | E3/1.5 D#3/.5 B2/3 | r/2 C3/1 E3/1 F#3/2 | B3/1.5 A#3/.5 G3/1 F3/1 E3/3', .46); s.line('celesta', 50, 'B5/1.5 E6/.5 F6/1 A#6/1 G6/3', .28)
    s.play('men', 60, 'E3', 14, .32, a=3, r=3); s.play('men', 62, 'B2', 12, .30, a=3, r=3); s.play('men', 66, 'F3', 6, .18, a=2, r=2); s.play('basses', 60, 'E1', 32, .34, a=2, r=4); s.play('celli', 74, 'E2', 16, .24, a=2, r=3)
    s.line('violin', 64, 'B4/3 C5/1~ B4/2 r/1 | E5/2~ F5/1~ E5/1 D5/1 B4/3 | r/1 G4/1~ A#4/1~ B4/4', .40); s.play('cymbal', 74, 60, 5, .32); s.chord('harp', 79, 'E2 B2 F3 A#3 E4', 6, .3, .2); s.play('violins', 76, 'B5', 9, .10, a=3, r=3, vib=.3); s.play('violins', 78, 'C6', 6, .08, a=2.5, r=2.5, vib=.3)
    s.line('flute', 88, 'B4/1.5 C5/.5 B4/2 r/1 | G4/1 F4/1 E4/5', .34); s.play('violas', 88, 'G3', 9, .16, a=2, r=3)
    return s, {}


# ---------- 9 lake and grounds: open air, slow water. E flat, 6/4 as 3 + 3

def grounds():
    s = Score(150, [(0, 92), (24, 96), (126, 92), (150, 62)], 19, 5, (2.5, 3400))
    a = 'Eb:6 Bb/D:6 Cm7:6 Ab:6 | Eb/G:6 Ab:6 Fm7:6 Bb:6'; b = 'Cm:6 Gm/Bb:6 Ab:6 Eb/G:6 | F:6 Ab:6 Bb7sus4:6 Bb:6'
    def water(at, t, v=.28): arp(s, 'harp', at, t, 'Eb3', 'Bb5', .5, (0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1), v, None, 2.5)
    water(0, 'Eb:6 Ab/Eb:6'); pad(s, 'violas', 0, 'Eb:6 Ab/Eb:6', 'G3', 'Ab4', 2, .2, [(0, .5), (12, 1)]); water(12, a); pad(s, 'violas', 12, a, 'G3', 'G4', 2, .25); pad(s, 'violins2', 12, a, 'Bb3', 'D5', 2, .2); low(s, 'celli', 12, a, .32, 'C2')
    t = 'Bb4/2 Eb5/1 G5/3 | F5/2 D5/1 Bb4/3 | C5/1 Eb5/1 G5/1 Bb5/2 G5/1 | Ab5/2 G5/1 Eb5/3 | Bb4/2 Eb5/1 G5/2 F5/1 | Eb5/1 C5/1 Ab4/1 C5/3 | F5/2 Eb5/1 C5/2 Ab4/1 | Bb4/3 D5/2 r/1'
    s.line('oboe', 12, t, .46, [(0, .9), (18, 1.1), (48, .85)]); s.line('flute', 36, 'r/3 Bb5/1 C6/1 Bb5/1 | Ab5/3 r/3 | r/3 C6/1 Ab5/1 F5/1 | F5/3 r/3', .36)
    sw = [(0, .8), (24, 1.1), (36, 1.3), (48, 1)]; s.line('horn', 60, 'G4/3 Eb4/2 C4/1 | D4/3 Bb3/3 | C4/1 Eb4/1 Ab4/1 C5/2 Bb4/1 | Bb4/2 G4/1 Eb4/3 | A4/3 C5/2 A4/1 | Ab4/3 C5/2 Eb5/1 | F5/2 Eb5/1 C5/2 Ab4/1 | Bb4/5 r/1', .54, sw); water(60, b, .26); pad(s, 'violins', 60, b, 'G4', 'Ab5', 3, .30, sw); pad(s, 'violas', 60, b, 'Eb3', 'Eb4', 2, .30, sw); low(s, 'celli', 60, b, .38, 'C2', sw); low(s, 'basses', 60, b, .34, 'E1', sw); s.play('cymbal', 97, 60, 5, .4)
    t2 = 'Bb4/2 Eb5/1 G5/3 | F5/2 D5/1 Bb4/3 | C5/1 Eb5/1 G5/1 Bb5/2 G5/1 | C6/3'
    s.line('violins', 108, t2 + ' Bb5/1 Ab5/1 C5/1', .56); s.line('flute', 108, t2, .42, up=12); water(108, 'Eb:6 Bb/D:6 Cm7:6 Ab:6'); pad(s, 'violas', 108, 'Eb:6 Bb/D:6 Cm7:6 Ab:6', 'G3', 'G4', 2, .32); pad(s, 'horns', 108, 'Eb:6 Bb/D:6 Cm7:6 Ab:6', 'Eb3', 'Eb4', 2, .28); low(s, 'celli', 108, 'Eb:6 Bb/D:6 Cm7:6 Ab:6', .4, 'C2'); low(s, 'basses', 108, 'Eb:6 Bb/D:6 Cm7:6 Ab:6', .36)
    water(132, 'Eb:6 Ab/Eb:6', .22); pad(s, 'violins2', 132, 'Eb:6 Ab/Eb:6 Eb:5', 'G3', 'Bb4', 3, .22, [(0, 1), (16, .5)]); s.play('celli', 132, 'Eb3', 16, .24); s.line('oboe', 132, 'Bb4/1.5 Eb5/.5 F5/1 A5/3 | Ab5/2 C5/1 Eb5/3 | G5/5', .36); s.chord('harp', 144, 'Eb3 Bb3 Eb4 G4 Bb4 Eb5', 6, .28, .16)
    return s, {}


# ---------- 10 the dungeons: potions, damp stone, somebody's dry humour. C minor, 4/4

def dungeon():
    s = Score(120, [(0, 88), (104, 86), (120, 62)], 20, 5, (3.0, 2200), 1.1)
    a = 'Cm:4 Cm:4 Ab:4 G:4 | Cm:4 Fm:4 D7:4 G7:4'; b = 'Fm:4 Cm/Eb:4 Db:4 Cm:4 | Ab:4 Fm:4 Db:4 G7:4'
    def creep(at, t, v=.44): low(s, 'pizz_low', at, t, v, 'F2', style='two')
    creep(0, 'Cm:4 Cm:4', .42); s.line('clarinet', 4, 'r/2 G3/.5 F#3/.5 G3/1', .34); creep(8, a); arp(s, 'pizz', 8, a, 'G3', 'G4', .5, (None, None, 1, None, None, 2, None, 0), .28)
    t = 'G3/1.5 C4/.5 D4/1 F#4/1 | Eb4/2 D4/.5 C4/.5 G3/1 | C4/1 Eb4/.5 C4/.5 Ab3/2 | B3/1 D4/1 G3/2 | G3/.5 C4/.5 D4/.5 Eb4/.5 G4/1 Eb4/1 | F4/1 Eb4/.5 D4/.5 C4/2 | F#4/1 A3/1 C4/1 Eb4/1 | D4/2 B3/1 r/1'
    s.line('bassoon', 8, t, .54); s.line('clarinet', 24, 'r/2 Eb4/1 C4/1 | C4/2 Ab3/2 | r/2 F#4/1 A4/1 | G4/2 F4/2', .34); s.play('celli', 24, 'C2', 8, .22); s.play('celli', 32, 'D2', 4, .22); s.play('celli', 36, 'G2', 4, .22)
    creep(40, b, .42); pad(s, 'violas', 40, b, 'Ab3', 'Ab4', 2, .24, a=.3); pad(s, 'celli', 40, b, 'C3', 'C4', 2, .22, a=.3); s.line('cello', 40, 'Ab3/1.5 C4/.5 F4/2 | Eb4/1 D4/.5 C4/.5 G3/2 | F4/1.5 Eb4/.5 Db4/1 Ab3/1 | G3/3 r/1 | C4/1.5 Eb4/.5 Ab4/1 G4/1 | F4/1 Eb4/1 C4/2 | Db4/1 F4/1 Ab4/1 F4/1 | D4/2 B3/2', .5, [(0, .85), (20, 1.15), (32, .9)]); s.line('celesta', 50, 'r/2 Ab5/.5 F5/.5 Db6/1 | r/4 | r/4 | r/2 C6/.5 Ab5/.5 F5/1 | r/4 | r/2 B5/.5 F5/.5 D6/1', .30)
    creep(72, a, .48); arp(s, 'pizz', 72, a, 'G3', 'G4', .5, (None, 2, 1, None, None, 2, 1, 0), .30); s.line('bassoon', 72, t, .5); s.line('clarinet', 72, t, .36, up=12); pad(s, 'violas', 72, a, 'G3', 'G4', 2, .20, a=.3); hits(s, 'wood', 72, 80, [3.5 + 8 * i for i in range(4)], .3); s.line('horn', 88, 'C4/4 | Ab3/4 | A3/4 | B3/4', .28); low(s, 'basses', 72, a, .28)
    creep(104, 'Cm:4 Db:4 Cm:4', .38); s.line('clarinet', 104, 'G4/1.5 C5/.5 D5/1 F#5/1 | F5/2 Ab4/2 | G4/3', .34); pad(s, 'violas', 104, 'Cm:4 Db:4 Cm:6', 'G3', 'F4', 2, .22, a=.4); s.play('pizz_low', 116, 'C2', 1, .5); s.play('pizz_low', 117, 'G2', 1, .3); s.play('bassoon', 116, 'C3', 2.5, .36)
    return s, {}


# ---------- 11 the Chamber of Secrets: too large, too old. F sharp minor; a loop

def chamber():
    s = Score(96, 52, 21, 6, (4.6, 1700), 1.35, loop=True)
    for b, p in ((0, 'F#1'), (24, 'D2'), (48, 'F#1'), (72, 'C#2')): s.play('basses', b, p, 24, .34, a=2.5, r=2.5); s.play('organ', b, midi(p) + 12, 24, .24, a=2.5, r=2.5)
    for b, ch in ((6, 'F#3 C#4'), (14, 'G3 C#4'), (30, 'F#3 A3'), (38, 'F3 A3'), (54, 'F#3 C#4'), (62, 'G3 D4'), (78, 'G#3 C#4'), (86, 'F3 B3')): s.chord('men', b, ch, 7, .34, a=2.2, r=2.2)
    s.line('cello', 10, 'C#3/3 D3/1~ C#3/2 | r/1 A2/1 B2/1 F#2/4', .36); s.line('horn', 32, 'C#3/1.5 F#3/.5 G#3/1 C4/1 | A3/3 F3/3', .32); s.line('cello', 56, 'F#3/2 G3/1~ F#3/1 E3/1 C#3/3 | r/1 D3/1 C#3/5', .38)
    hits(s, 'bassdrum', 0, 'E1', (0, 1.2, 24, 25.2, 48, 49.2, 72, 73.2), .40); s.play('chimes', 20, 'F#3', 4, .26); s.play('chimes', 68, 'C#3', 4, .26); s.play('cymbal', 42, 60, 6, .28)
    for b, t in ((16, 'C#6 G5'), (44, 'A5 F5'), (66, 'C#6 D6'), (90, 'B5 F5')):
        for i, n in enumerate(t.split()): s.play('celesta', b + i * 1.5, n, 3, .20)
    for b, p, d in ((26, 'A4', 7), (29, 'G#4', 5), (74, 'G#4', 8), (78, 'A4', 6)): s.play('violins2', b, p, d, .14, a=2.5, r=2.5, vib=.3)
    return s, {'organ': .8}


# ---------- 12 flying: wind, height, the towers far below. A with a raised fourth, 4/4; a loop

def flying():
    s = Score(160, 138, 22, 4, (2.2, 3800), .9, loop=True)
    a = 'A:8 B/A:8 A:8 F#m7:4 E:4 | D:8 A/C#:8 Bm7:8 E:8'; b = 'F:8 C/E:8 Dm7:8 A:8 | Bb:8 F/A:8 G:8 E7sus4:4 E:4'; i_ = 'A:8 B/A:8'
    whole = i_ + ' ' + a + ' ' + b + ' ' + i_
    arp(s, 'violas:short', 0, whole, 'E3', 'E5', .5, (0, 2, 1, 3, 2, 1, 3, 2), .36, None, .62); arp(s, 'violins2:short', 16, a + ' ' + b, 'A4', 'E5', .5, (1, 0, 2, 0), .24, None, .6); low(s, 'pizz_low', 0, whole, .46, 'E2', style='two'); low(s, 'celli', 16, a + ' ' + b, .36, 'C2'); low(s, 'basses', 16, a + ' ' + b, .34)
    t = 'E4/3 A4/1 B4/2 D#5/2 | C#5/5 A4/1 B4/2 | C#5/3 E5/1 B4/2 A4/2 | F#4/4 G#4/4 | A4/3 B4/1 D5/2 E5/2 | C#5/5 B4/1 A4/2 | D5/3 C#5/1 B4/2 F#4/2 | G#4/4 B4/4'
    s.line('horns', 16, t, .62); s.line('flute', 32, 'C#6/1 B5/1 A5/2 E6/4 | r/4 B5/2 G#5/2 | r/8 | E6/1 C#6/1 A5/2 C#6/4 | r/8 | E6/2 D6/2 B5/4', .38)
    s.line('violins', 80, 'C5/3 F5/1 A5/2 C6/2 | G5/5 E5/1 C5/2 | F5/3 E5/1 D5/2 A5/2 | E5/8 | D5/3 F5/1 Bb5/2 D6/2 | C6/5 A5/1 F5/2 | B5/3 A5/1 G5/2 D5/2 | A5/2 B5/2 G#5/4', .64, [(0, .9), (32, 1.05), (56, 1.2), (64, 1.1)]); pad(s, 'horns', 80, b, 'F3', 'F4', 2, .36); pad(s, 'choir', 112, 'Bb:8 F/A:8 G:8 E7sus4:4 E:4', 'D4', 'D5', 3, .40); s.play('cymbal', 139, 60, 5, .5)
    s.line('celesta', 144, 'E5/1.5 A5/.5 B5/1 D#6/1 C#6/4 | r/8', .4); s.line('celesta', 0, 'r/8 F#6/1 D#6/1 B5/2 r/4', .34); hits(s, 'timpani', 16, 'A2', (0, 32, 64), .5); hits(s, 'triangle', 0, 60, range(0, 160, 16), .42)
    return s, {}


# ---------- 13 Quidditch: four hoops, one small golden nuisance. C, 4/4; a loop

def quidditch():
    s = Score(160, 132, 23, 3, (1.9, 3800), .8, loop=True)
    a = 'C:4 Bb:4 F:4 C:4 | Am:4 F:4 G:4 G:4'; b = 'Eb:4 Bb:4 Ab:4 Eb:4 | F:4 Bb:4 G7sus4:4 G:4'; c = 'Am:8 F:8 Dm:8 E:8'
    def march(at, n, v=.42):
        for i in range(n):
            for o, k in ((0, 1), (1, .5), (1.5, .4), (2, .8), (3, .5), (3.25, .35), (3.5, .55), (3.75, .4)): s.play('snare', at + 4 * i + o, 60, .2, v * k)
    march(0, 2, .4); hits(s, 'timpani', 0, 'C3', (0, 2, 4, 6), .45); hits(s, 'timpani', 1, 'G2', (0, 2, 4, 6), .35); low(s, 'pizz_low', 0, 'C:8', .5, 'E2', style='two')
    t = 'G4/1 C5/1 E5/1.5 D5/.5 | D5/1 Bb4/1 F4/2 | A4/.5 C5/.5 F5/1 E5/1 D5/1 | E5/3 r/1 | C5/1 E5/1 A5/1.5 G5/.5 | F5/1 C5/1 A4/2 | B4/.5 D5/.5 G5/1 F5/.5 E5/.5 D5/1 | G5/3 r/1'
    def body(at, h, v=.4): low(s, 'celli', at, h, v, 'C2', style='pulse'); low(s, 'basses', at, h, v, 'E1', style='two'); offbeats(s, 'violas:short', at, h, 'E3', 'E4', (1, 3), 4, v * .9)
    s.line('trumpets', 8, t, .62, gate=.86); pad(s, 'horns', 8, a, 'E3', 'E4', 2, .40); body(8, a); march(8, 8, .34); hits(s, 'timpani', 8, 'C3', (0, 12, 28), .5)
    s.line('violins', 40, t, .6, gate=.9); s.line('violas', 40, t, .5, up=-12, gate=.9); s.line('flute', 40, 'r/2 G6/.5 E6/.5 C6/1 | r/4 | r/2 F6/.5 C6/.5 A5/1 | r/4 | r/2 E6/.5 C6/.5 A5/1 | r/4 | r/2 D6/.5 B5/.5 G5/1 | r/4', .44); body(40, a, .44); pad(s, 'horns', 40, a, 'E3', 'E4', 2, .36); low(s, 'trombones', 40, a, .36, 'E2', gate=.6)
    s.line('horns:tune', 72, 'G4/2 Bb4/1 Eb4/1 | F4/3 D4/1 | Eb4/1 Ab4/1 C5/1 Bb4/1 | G4/4 | A4/2 C5/1 F4/1 | D5/3 Bb4/1 | C5/2 D5/1 C5/1 | B4/4', .64); body(72, b, .42); pad(s, 'violins', 72, b, 'Bb4', 'Bb5', 3, .34); march(72, 8, .36); s.play('crash', 72, 60, 1, .45)
    # the snitch: everything drops away, a glitter that will not stay
    arp(s, 'violins2:short', 104, c, 'A4', 'A5', .25, (0, 1, 2, 1), .26, None, .8); low(s, 'pizz_low', 104, c, .44, 'E2', style='two'); s.line('celesta', 104, 'E6/.25 A6/.25 C7/.5 r/1 B6/.25 A6/.25 E6/.5 r/5 | r/2 C7/.25 A6/.25 F6/.5 r/1 C6/.25 F6/.25 A6/.5 r/3 | D6/.25 F6/.25 A6/.5 r/1 F6/.25 D6/.25 A5/.5 r/5 | r/2 E6/.25 G#6/.25 B6/.5 D7/.25 B6/.25 G#6/.5 r/4', .42); s.line('clarinet', 104, 'r/4 A4/.5 C5/.5 E5/1 D5/.5 C5/.5 B4/1 | r/3 A4/.5 C5/.5 F5/2 C5/2 | r/3 D5/.5 F5/.5 A5/2 F5/2 | E5/2 B4/2 G#4/4', .44)
    roll(s, 132, 'G2', 4, .1, .6); s.play('cymbal', 132, 60, 4, .6)
    f = 'C:4 Bb:4 F:4 C:4 | Ab:4 Bb:4'; s.line('trumpets', 136, 'G4/1 C5/1 E5/1.5 D5/.5 | D5/1 Bb4/1 F4/2 | A4/.5 C5/.5 F5/1 A5/1 F5/1 | G5/4 | Ab5/2 Eb5/1 C5/1 | D5/2 F5/2', .68, gate=.9); s.line('violins', 136, 'G4/1 C5/1 E5/1.5 D5/.5 | D5/1 Bb4/1 F4/2 | A4/.5 C5/.5 F5/1 A5/1 F5/1 | G5/4 | Ab5/2 Eb5/1 C5/1 | D5/2 F5/2', .5); pad(s, 'horns', 136, f, 'E3', 'F4', 3, .46); low(s, 'trombones', 136, f, .46, 'E2'); body(136, f, .46); march(136, 6, .44); hits(s, 'timpani', 136, 'C3', (0, 12), .6); s.play('crash', 136, 60, 1, .5)
    return s, {}


# ---------- 14 empty chairs: loss. D minor, 4/4, a cello alone at first

def sorrow():
    s = Score(96, [(0, 56), (32, 58), (80, 54), (96, 40)], 24, 5.5, (3.0, 2400), 1.1)
    a = 'Dm:4 Dm/C:4 Bb:4 F/A:4 | Gm:4 Dm/F:4 Em7b5:4 A:4'; b = 'F:4 C/E:4 Dm:4 Bb:4 | Gm7:4 F/A:4 Bb:4 C:2 A:2'
    s.line('cello', 0, 'A2/1.5 D3/.5 E3/1 G#3/1 | F3/3 E3/1 | D3/1.5 F3/.5 Bb3/1 A3/1 | C4/2 A3/1 F3/1 | G3/1.5 Bb3/.5 D4/2 | A3/2 F3/1 D3/1 | E3/1 G3/1 Bb3/1 G3/1 | A3/3 r/1', .5, [(0, .8), (14, 1.1), (32, .85)], up=0)
    s.play('violas', 4, 'D4', 4, .14, a=1); pad(s, 'violas', 8, 'Bb:4 F/A:4 | Gm:4 Dm/F:4 Em7b5:4 A:4', 'A3', 'A4', 2, .18, a=.6); pad(s, 'violins2', 16, 'Gm:4 Dm/F:4 Em7b5:4 A:4', 'D4', 'D5', 2, .16, a=.6)
    arp(s, 'harp', 32, b, 'F3', 'A5', .5, (0, 1, 2, 3, 4, 3, 2, 1), .24, None, 3); sw = [(0, .75), (16, 1), (26, 1.35), (32, 1)]
    s.line('violins', 32, 'C5/2 A4/1 F4/1 | G4/2 C5/2 | F5/1.5 E5/.5 D5/1 A4/1 | Bb4/2 D5/2 | Bb5/2 A5/1 G5/1 | F5/1.5 C5/.5 A5/2 | D5/1 F5/1 Bb5/1 A5/1 | G5/2 E5/2', .46, sw); pad(s, 'violins2', 32, b, 'F4', 'F5', 2, .28, sw); pad(s, 'violas', 32, b, 'A3', 'A4', 2, .30, sw); low(s, 'celli', 32, b, .38, 'C2', sw); low(s, 'basses', 48, 'Gm7:4 F/A:4 Bb:4 C:2 A:2', .36, 'E1'); pad(s, 'choir_oo', 48, 'Gm7:4 F/A:4 Bb:4 C:2 A:2', 'D4', 'D5', 2, .24)
    s.line('violin', 64, 'D5/3 C5/1 | Bb4/2 F5/2 | G5/1.5 F5/.5 D5/2 | E5/2 C#5/2', .46, [(0, 1), (16, .8)]); pad(s, 'violas', 64, 'Dm:4 Bb:4 Gm:4 A:4', 'D4', 'D5', 2, .24, [(0, 1), (16, .7)]); low(s, 'celli', 64, 'Dm:4 Bb:4 Gm:4 A:4', .32, 'C2')
    s.line('cello', 80, 'A2/1.5 D3/.5 E3/1 G#3/1 | F3/4 | D3/6', .40); pad(s, 'violas', 80, 'Dm:8 Dm:7', 'A3', 'F4', 2, .15, a=.8); s.play('celesta', 88, 'A5', 3, .22); s.play('celesta', 90, 'D6', 5, .22); s.play('basses', 84, 'D2', 10, .22, a=1)
    return s, {}


# ---------- 15 first light: what is left is enough. D flat turning to E flat, 4/4

def hope():
    s = Score(128, [(0, 64), (32, 70), (64, 76), (104, 74), (116, 64), (128, 46)], 25, 5.5, (2.9, 3300))
    a = 'Db:4 Ab/C:4 Bbm7:4 Gb:4 | Db/F:4 Gb:4 Ebm7:4 Ab:4'; b = 'Eb:4 Bb/D:4 Cm:4 Ab:4 | Eb/G:4 Ab:4 Bb7sus4:4 Bb:4'; c = 'Cm:4 Ab:4 Eb/G:4 Bb:4 | Fm7:4 Ab:4 Bb7sus4:4 Bb:4'
    arp(s, 'harp', 0, 'Db:4 Gb/Db:4', 'Ab3', 'Ab5', .5, (0, 2, 3, 4, 3, 2, 1, 2), .24, None, 3); s.play('celli', 0, 'Db3', 8, .2, a=1)
    s.line('flute', 8, 'Ab4/2 Db5/1 F5/1 | Eb5/3 C5/1 | Db5/1 F5/1 Ab5/1.5 F5/.5 | Gb5/2 Bb4/2 | Ab4/1 Db5/1 F5/2 | Gb5/1 F5/1 Db5/2 | Eb5/1.5 Gb5/.5 Bb5/1 Gb5/1 | Ab5/2 Eb5/2', .46, [(0, .8), (20, 1.1), (32, 1)]); arp(s, 'harp', 8, a, 'Ab3', 'Ab5', .5, (0, 2, 3, 4, 3, 2, 1, 2), .24, None, 3); pad(s, 'violas', 8, a, 'F3', 'Ab4', 3, .22, [(0, .7), (32, 1.2)]); low(s, 'celli', 8, a, .28, 'C2', [(0, .7), (32, 1.2)])
    sw = [(0, .8), (16, 1), (32, 1.2)]; s.line('horns', 40, 'Bb3/1.5 Eb4/.5 F4/1 A4/1 | G4/0.5 F4/2.5 D4/1 | Eb4/1.5 G4/.5 C5/1 Bb4/1 | Ab4/3 Eb4/1 | G4/1.5 Bb4/.5 Eb5/1 D5/1 | C5/2 Ab4/2 | Bb4/1 C5/1 Eb5/1 C5/1 | D5/4', .58, sw); pad(s, 'violins', 40, b, 'G4', 'G5', 3, .32, sw); pad(s, 'violas', 40, b, 'Eb4', 'Eb5', 2, .32, sw); low(s, 'celli', 40, b, .4, 'C2', sw); low(s, 'basses', 40, b, .38, 'E1', sw); arp(s, 'harp', 40, b, 'Bb3', 'Bb5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .28)
    roll(s, 68, 'Bb2', 4, .08, .5); s.play('cymbal', 69, 60, 3, .6); big = 'G5/2 Eb5/1 G5/1 | Ab5/1.5 G5/.5 Eb5/2 | Bb5/1.5 Ab5/.5 G5/1 Eb5/1 | F5/2 D5/2 | C5/1 F5/1 Ab5/1 C6/1 | C6/1.5 Bb5/.5 Ab5/2 | Bb5/2 Eb5/1 F5/1 | F5/2 D5/2'
    s.line('violins:tune', 72, big, .74, [(0, .95), (20, 1.15), (32, 1)]); s.line('violins2:tune', 72, big, .52, up=-12); pad(s, 'choir', 72, c, 'Eb4', 'F5', 3, .46); pad(s, 'horns', 72, c, 'Eb3', 'F4', 3, .42); pad(s, 'violas', 72, c, 'Eb4', 'Eb5', 2, .36); low(s, 'celli', 72, c, .5, 'C2'); low(s, 'basses', 72, c, .48); low(s, 'trombones', 72, c, .34, 'E2'); hits(s, 'timpani', 72, 'C3', (0,), .6); hits(s, 'timpani', 88, 'F2', (0,), .5); s.play('crash', 72, 60, 1, .5); arp(s, 'harp', 72, c, 'C3', 'Eb5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .3); s.line('glock', 76, 'Eb6/2 r/2 Bb5/2', .26)
    e = 'Eb:4 Ab/Eb:4 Eb:15'; pad(s, 'violins', 104, e, 'Bb4', 'C6', 3, .30, [(0, 1), (20, .5)]); pad(s, 'choir_oo', 104, e, 'G3', 'Ab4', 3, .28, [(0, 1), (20, .5)]); s.play('celli', 104, 'Eb3', 22, .3); s.play('basses', 104, 'Eb2', 21, .28); arp(s, 'harp', 104, 'Eb:4 Ab/Eb:4 Eb:8', 'Bb3', 'Bb5', .5, (0, 2, 3, 4, 5, 4, 3, 2), .24); s.line('celesta', 108, 'Bb5/1.5 Eb6/.5 F6/1 A6/1 G6/4', .38); s.line('horn', 112, 'Bb3/1.5 Eb4/.5 F4/1 A4/1 G4/5', .38); s.chord('harp', 120, 'Eb3 Bb3 Eb4 G4 Bb4 Eb5', 7, .3, .14)
    return s, {'choir': .85}


# ---------- 16 danger: wand out. C sharp minor, 4/4; a loop that leaves room for spells

def danger():
    s = Score(128, 120, 26, 3.5, (2.2, 2800), .9, loop=True)
    h = 'C#m:8 A:8 F#m:8 G#:8'; h2 = 'C#m:8 D:8 F#m:8 G#7:8'; g = 'A:8 F:8 C#m:8 G#:8'; full = ' '.join((h, h2, g, h2))
    for b, n, d in prog(full):
        p = bass([n], 'C2')[0]
        for i in range(int(d * 2)): s.play('celli', b + i * .5, p + (12 if i % 8 in (3, 6) else 0), .32, .42 * (1.15 if i % 8 == 0 else .8))
    low(s, 'basses', 0, full, .38, 'E1'); hits(s, 'bassdrum', 0, 'E1', [8 * i + o for i in range(16) for o in (0, 2.5)], .42); hits(s, 'timpani', 0, 'C#3', [32 * i for i in range(4)], .5); hits(s, 'timpani', 28, 'G#2', [32 * i + o for i in range(4) for o in (0, 1, 2, 2.5, 3, 3.5)], .34)
    pad(s, 'violas', 0, h, 'C#4', 'C#5', 2, .24, a=.4); s.line('horns', 32, 'G#3/3 C#4/1 D#4/2 G4/2 | F#4/5 D4/3 | C#4/2 F#4/2 A4/4 | G#4/4 F#4/2 C4/2', .46); pad(s, 'violins2', 32, h2, 'F#4', 'G5', 2, .26, a=.4)
    s.line('violins', 64, 'E5/3 C#5/1 A4/4 | F5/3 C5/1 A4/4 | G#5/3 E5/1 C#5/4 | D#5/4 C5/4', .5); s.line('violins2', 64, 'E5/3 C#5/1 A4/4 | F5/3 C5/1 A4/4 | G#5/3 E5/1 C#5/4 | D#5/4 C5/4', .4, up=-12); pad(s, 'horns', 64, g, 'C#3', 'D#4', 2, .34); arp(s, 'violas:short', 64, g, 'E3', 'E5', .5, (0, 2, 1, 2), .30, None, .6)
    low(s, 'trombones', 96, h2, .36, 'C2', gate=.7); arp(s, 'violas:short', 96, h2, 'E3', 'E5', .5, (0, 2, 1, 2), .28, None, .6); s.line('clarinet', 96, 'G#4/3 C#5/1 D#5/2 G5/2 | F#5/5 D5/3 | r/8 | r/8', .36); pad(s, 'men', 112, 'F#m:8 G#7:8', 'F#3', 'G#4', 2, .3); s.play('cymbal', 122, 60, 5, .42)
    return s, {}


# ---------- 17 ink and candle light: library and lessons. E minor to G, 4/4, small and busy

def study():
    s = Score(128, [(0, 92), (112, 90), (128, 64)], 27, 4, (1.8, 3000), .85)
    a = 'Em:4 C:4 G/B:4 D/A:4 | Em:4 Am7:4 C:4 D:4'; b = 'G:4 D/F#:4 Em:4 Bm/D:4 | C:4 G/B:4 Am7:4 B7:4'
    fig = (0, 2, 1, 3, 2, 1, 2, 1); arp(s, 'pizz', 0, 'Em:4 Em:4', 'E3', 'E4', .5, fig, .34); arp(s, 'pizz', 8, a, 'E3', 'G4', .5, fig, .34); low(s, 'celli', 8, a, .26, 'C2')
    t = 'B4/.5 E5/.5 G5/1 F#5/.5 E5/.5 B4/1 | C5/1 E5/1 G5/2 | D5/.5 G5/.5 B5/1 A5/.5 G5/.5 D5/1 | F#5/3 r/1 | E5/.5 F#5/.5 G5/1 B5/1 G5/1 | A5/1 G5/.5 E5/.5 C5/2 | E5/.5 D5/.5 C5/1 G5/1 E5/1 | D5/2 F#5/2'
    s.line('clarinet', 8, t, .46); arp(s, 'harp', 40, b, 'G3', 'G5', .5, (0, 2, 3, 4, 3, 2, 3, 2), .28); pad(s, 'violas', 40, b, 'G3', 'G4', 2, .24); low(s, 'celli', 40, b, .3, 'C2')
    s.line('flute', 40, 'D5/1.5 G5/.5 B5/2 | A5/1 F#5/1 D5/2 | G5/1.5 F#5/.5 E5/1 B4/1 | D5/1 F#5/1 B5/2 | G5/1 E5/1 C5/2 | D5/1 G5/1 B5/2 | C6/1 A5/1 G5/1 E5/1 | F#5/2 D#5/2', .44, [(0, .85), (20, 1.1), (32, .9)])
    arp(s, 'pizz', 72, a, 'E3', 'G4', .5, fig, .36); s.line('oboe', 72, t, .42); s.line('celesta', 72, 'r/2 G6/.5 F#6/.5 E6/1 | r/4 | r/2 B6/.5 A6/.5 G6/1 | r/4 | r/2 B6/.5 G6/.5 E6/1 | r/4 | r/2 G6/.5 E6/.5 C6/1 | r/4', .28); s.line('bassoon', 72, 'E3/2 B3/2 | C4/2 G3/2 | B3/2 G3/2 | A3/2 F#3/2 | E3/2 G3/2 | A3/2 E3/2 | C3/2 E3/2 | D3/2 F#3/2', .36); pad(s, 'violins2', 88, 'Em:4 Am7:4 C:4 D:4', 'E4', 'E5', 2, .22)
    arp(s, 'pizz', 104, 'Em:4 C:4 Am7:4 B7:4', 'E3', 'F#4', .5, fig, .30); pad(s, 'violas', 104, 'Em:4 C:4 Am7:4 B7:4 Em:6', 'G3', 'G4', 2, .22); low(s, 'celli', 104, 'Em:4 C:4 Am7:4 B7:4 Em:6', .26, 'C2'); s.line('clarinet', 104, 'B3/1.5 E4/.5 F#4/1 A#4/1 | G4/3 E4/1 | C5/1 B4/1 A4/1 G4/1 | F#4/2 D#4/2 | E4/5', .4); s.chord('harp', 120, 'E3 B3 E4 G4 B4', 5, .32, .12); s.play('celesta', 121, 'E6', 4, .26)
    return s, {'pizz': 1.15}


ALL = dict(title=title, castle_day=castle_day, staircases=staircases, castle_night=castle_night, common_room=common_room, great_hall=great_hall, hogsmeade=hogsmeade, forest=forest, grounds=grounds, dungeon=dungeon,
           chamber=chamber, flying=flying, quidditch=quidditch, sorrow=sorrow, hope=hope, danger=danger, study=study)
