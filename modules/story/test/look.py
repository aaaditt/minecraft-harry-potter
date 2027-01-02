#!/usr/bin/env python3
"""Floor plans around a point from the file of modules/mastery/test/mapdump.py: python look.py MAP X Y Z [radius] [layers below] [layers above]. . free, - lower half, # full, | fence, ~ water, = upper half, @ the point."""
import gzip, struct, sys
d = gzip.open(sys.argv[1]).read(); x0, y0, z0, nx, ny, nz, n = struct.unpack('>7i', d[:28]); c = d[28 + n:]
X, Y, Z = (int(float(v) // 1) for v in sys.argv[2:5]); r, lo, hi = (int(v) for v in (sys.argv[5:] + ['5', '1', '2'][len(sys.argv) - 5:]))
for z in range(Z - r, Z + r + 1): print(f'{z:5}  ' + '   '.join(''.join('@' if (x, y, z) == (X, Y, Z) else '.-#|~='[c[(y - y0) * nx * nz + (z - z0) * nx + x - x0]] for x in range(X - r, X + r + 1)) for y in range(Y - lo, Y + hi + 1)))
