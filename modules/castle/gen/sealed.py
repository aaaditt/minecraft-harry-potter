"""Lists roofed rooms a player can never enter: python sealed.py snapshot.npz"""
import sys
from collections import deque
from check import *
w = Walk(sys.argv[1]); w.run((0, 81, 110)); near = {(x, h // 2, z) for x, h, z in w.prev}
sol = w.top[w.A] > 0; roof = np.cumsum(sol[:, ::-1], 1)[:, ::-1] > 0; c = ~sol; c[:, 1:-1] &= sol[:, :-2] & ~sol[:, 2:] & roof[:, 1:-1]; c[:, 0] = c[:, -1] = False; c &= w.A > 0
todo = {(int(x) + X0, int(y) + Y0, int(z) + Z0) for x, y, z in np.argwhere(c)}; todo = {p for p in todo if not any((p[0], p[1] + k, p[2]) in near for k in (-1, 0, 1))}
while todo:
    p = todo.pop(); q, g = deque([p]), [p]
    while q:
        x, y, z = q.popleft()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for k in (-1, 0, 1):
                    n = (x + a, y + b, z + k)
                    if n in todo: todo.remove(n); q.append(n); g.append(n)
    if len(g) >= 20: print(len(g), [(min(v), max(v)) for v in zip(*g)])
