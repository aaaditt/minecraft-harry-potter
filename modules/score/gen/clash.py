"""Reading a score for mistakes, since nobody here can hear it: long half-tone rubs, notes outside an instrument's range, leaps, lengths."""
import sys, collections
import orchestra as o, pieces
R = {'violins': (55, 100), 'violins2': (55, 96), 'violas': (48, 88), 'celli': (36, 76), 'basses': (24, 60), 'violin': (55, 100), 'fiddle': (55, 96), 'cello': (36, 79), 'flute': (59, 98), 'whistle': (62, 98), 'clarinet': (50, 91), 'oboe': (58, 91), 'bassoon': (34, 72), 'horns': (36, 77), 'horn': (36, 77), 'trumpets': (52, 84), 'trombones': (34, 72), 'choir': (48, 84), 'choir_oo': (48, 84), 'men': (40, 67), 'celesta': (60, 108), 'glock': (77, 108), 'harp': (24, 103)}
NAMES = 'C C# D Eb E F F# G Ab A Bb B'.split(); nm = lambda p: f'{NAMES[p % 12]}{p // 12 - 1}'
DRY = {'snare', 'cymbal', 'crash', 'triangle', 'shaker', 'wood', 'bassdrum', 'bodhran', 'timpani', 'chimes'}
class Mute:  # a score that writes notes down without playing them
    pass
o.Sustained.note = o.Struck.note = o.Noise.note = lambda *a, **k: None
for name in sys.argv[1:] or pieces.ALL:
    s, _ = pieces.ALL[name](); print(f'== {name}: {s.len:.1f} s, {len(s.notes)} notes, {len({n[0] for n in s.notes})} parts')
    for i, b, p, d, v in s.notes:
        r = R.get(i.split(':')[0])
        if r and not r[0] <= p <= r[1]: print(f'   range: {i} {nm(p)} at {b}')
        if b + d > s.beats + .01 and not s.loop: print(f'   past the end: {i} {nm(p)} {b}+{d}')
    ns = [n for n in s.notes if n[0].split(':')[0] not in DRY and n[3] >= .9]; seen = collections.Counter()
    for x, (i, b, p, d, v) in enumerate(ns):
        for j, c, q, e, w in ns[x + 1:]:
            over = min(b + d, c + e) - max(b, c)
            if over >= .9 and abs(p - q) in (1, 13): seen[(round(max(b, c), 2), nm(min(p, q)), nm(max(p, q)), i if p < q else j, j if p < q else i, round(over, 1))] += 1
    for k in sorted(seen): print('   rub at %s: %s %s (%s, %s) %s beats' % k)
