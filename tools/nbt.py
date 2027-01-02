"""Structure templates and NBT for Minecraft 26.3, standard library only.

  import sys; sys.path.insert(0, '<repo>/tools'); from nbt import Template
  t = Template(48, 32, 48)                       # at most 48 on each axis
  t.set(1, 0, 1, 'stone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged='false')
  t.set(2, 0, 1, 'chest', nbt={'id': 'minecraft:chest', 'LootTable': 'hogwarts_saga:chests/tower'}, facing='south', type='single', waterlogged='false')
  t.entity(3.5, 1, 3.5, {'id': 'minecraft:item_display'})
  t.save('modules/castle/data/hogwarts_saga/structure/castle/hall_0_0_0.nbt')

Cells never set leave the world untouched; use t.air(...) inside rooms. Output is byte-identical for the same input.
In 26.3 palette keys are "id" and "properties". The older "Name" and "Properties" load WITHOUT an error, as air.
"""
import gzip, struct
from pathlib import Path
DATA_VERSION = 5023
class Byte(int): pass
class Short(int): pass
class Long(int): pass
class Float(float): pass
class IntArray(list): pass

def _str(s): b = s.encode('utf-8'); return struct.pack('>H', len(b)) + b
def _tag(v):
    for t, i in ((bool, 1), (Byte, 1), (Short, 2), (Long, 4), (Float, 5), (IntArray, 11), (int, 3), (float, 6), (str, 8), (dict, 10), (list, 9), (tuple, 9)):
        if isinstance(v, t): return i
    raise TypeError(f'no NBT type for {type(v).__name__}')
def _pay(v):
    t = _tag(v)
    if t in (1, 2, 3, 4): return struct.pack({1: '>b', 2: '>h', 3: '>i', 4: '>q'}[t], int(v))
    if t in (5, 6): return struct.pack('>f' if t == 5 else '>d', v)
    if t == 8: return _str(v)
    if t == 11: return struct.pack(f'>i{len(v)}i', len(v), *v)
    if t == 10: return b''.join(bytes([_tag(x)]) + _str(k) + _pay(x) for k, x in v.items()) + b'\0'
    kinds = {_tag(x) for x in v}
    if len(kinds) > 1: raise TypeError(f'mixed list {v!r}')
    return bytes([kinds.pop() if kinds else 0]) + struct.pack('>i', len(v)) + b''.join(map(_pay, v))
def dump(root, path):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0, compresslevel=9) as g: g.write(b'\x0a\0\0' + _pay(root))

def load(path):
    """Read a gzip NBT file into plain Python values."""
    b, at = gzip.open(path).read(), 0
    def num(f):
        nonlocal at
        r = struct.unpack_from('>' + f, b, at); at += struct.calcsize('>' + f); return r[0]
    def text():
        nonlocal at
        n = num('H'); s = b[at:at + n].decode('utf-8', 'replace'); at += n; return s
    def val(t):
        if t in (1, 2, 3, 4, 5, 6): return num(' bhiqfd'[t])
        if t in (7, 11, 12): return [num({7: 'b', 11: 'i', 12: 'q'}[t]) for _ in range(num('i'))]
        if t == 8: return text()
        if t == 9: k = num('b'); return [val(k) for _ in range(num('i'))]
        d = {}
        while (k := num('b')): n = text(); d[n] = val(k)
        return d
    t = num('b'); text(); return val(t)

class Template:
    def __init__(self, x, y, z):
        if not all(0 < n <= 48 for n in (x, y, z)): raise ValueError('a template is 1 to 48 blocks on each axis')
        self.size, self.cells, self.ents = (x, y, z), {}, []
    def set(self, x, y, z, block, nbt=None, **props):
        if not all(0 <= c < s for c, s in zip((x, y, z), self.size)): raise IndexError(f'{(x, y, z)} is outside {self.size}')
        self.cells[x, y, z] = (block if ':' in block else 'minecraft:' + block, tuple(sorted((k, str(v).lower()) for k, v in props.items())), nbt)
    def fill(self, a, b, block, **props):
        for x in range(min(a[0], b[0]), max(a[0], b[0]) + 1):
            for y in range(min(a[1], b[1]), max(a[1], b[1]) + 1):
                for z in range(min(a[2], b[2]), max(a[2], b[2]) + 1): self.set(x, y, z, block, **props)
    def air(self, a, b): self.fill(a, b, 'air')
    def entity(self, x, y, z, nbt): self.ents.append({'pos': [float(x), float(y), float(z)], 'blockPos': [int(x // 1), int(y // 1), int(z // 1)], 'nbt': nbt})
    def save(self, path):
        pal, out = {}, []
        for pos, (n, p, nbt) in sorted(self.cells.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
            c = {'pos': list(pos), 'state': pal.setdefault((n, p), len(pal))}
            if nbt: c['nbt'] = nbt
            out.append(c)
        dump({'DataVersion': DATA_VERSION, 'size': list(self.size), 'palette': [{'id': n, **({'properties': dict(p)} if p else {})} for n, p in pal], 'blocks': out, 'entities': self.ents}, path)
