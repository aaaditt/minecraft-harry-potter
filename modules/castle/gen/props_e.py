# Gothic windows made of cells: real stone tracery, leaded glass with amber edges, arches that are curves and not steps. Runs inside props.py. furnish.py builds windows from them (see `pointed`).
VAN['ashlar'] = 'polished_andesite'
def strokes(ps, W, H, step=5.0):
    """Polylines (pixels) -> short straight pieces, each inside one cell."""
    for p, w in ps:
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / step))) if x0 != x1 and y0 != y1 else max(1, int(round(math.hypot(x1 - x0, y1 - y0) / 16)))
            for i in range(n): yield x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n, w
def arc(cx, cy, r, a0, a1, n=12): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def lancet(x0, x1, y):
    """Two arcs that meet in a point."""
    w = x1 - x0; return [arc(x1, y, w, 180, 120), arc(x0, y, w, 0, 60)]
def cells(nx, ny, inside, ps, stone='ashlar'):
    """Model of every cell of a window of nx by ny blocks. inside(x, y) = glass or stone; ps = tracery strokes (points, width)."""
    out = []; S_ = list(strokes(ps, nx * 16, ny * 16))
    for cy in range(ny):
        for cx in range(nx):
            m = M('x'); any_ = False
            for c in range(0, 16, 2):                                                    # the glass in strips, cut along the curve
                col = [inside(16 * cx + c + 1, 16 * cy + q + .5) for q in range(16)]; runs = []
                for q, v in enumerate(col):
                    if runs and runs[-1][2] == v: runs[-1][1] = q + 1
                    else: runs.append([q, q + 1, v])
                for a, b, v in runs:
                    edge = v and not all(inside(16 * cx + c + 1 + i, 16 * cy + (a + b) / 2 + j) for i, j in ((9, 0), (-9, 0), (0, 9)))
                    key = (a, b, v, edge)
                    if any_ and last[0] == key and last[1]['to'][0] == c: last[1]['to'][0] = c + 2; [f.update(uv=[0, f['uv'][1], c + 2 - last[1]['from'][0], f['uv'][3]]) for k, f in last[1]['faces'].items() if k in ('north', 'south')]; continue
                    m.b(c, a, 7.4 if v else 4, c + 2, b, 8.6 if v else 12, ('pane_edge' if edge else 'pane_clear') if v else stone)
                    if len(runs) == 1: last = (key, m.e[-1]); any_ = True
            for x0, y0, x1, y1, w in S_:
                if int(((x0 + x1) / 2) // 16) != cx or int(((y0 + y1) / 2) // 16) != cy: continue
                x, y = (x0 + x1) / 2 - 16 * cx, (y0 + y1) / 2 - 16 * cy; L = math.hypot(x1 - x0, y1 - y0) / 2 + .35; a = math.degrees(math.atan2(y1 - y0, x1 - x0)); z = 5.4 - w * .25 - (.02 if x0 == x1 else 0)
                if abs(a) in (0, 180): m.b(x - L, y - w / 2, z, x + L, y + w / 2, 16 - z, stone)
                elif abs(a) == 90: m.b(x - w / 2, y - L, z, x + w / 2, y + L, 16 - z, stone)
                else: m.b(x - L, y - w / 2, z + .03, x + L, y + w / 2, 15.97 - z, stone, rot=('z', round(a, 2), (x, y, 8)))
            out.append(m)
    return out
def gothic(nx, head, mull, extra):
    """Looks of one window kind: a plain row, a row with a transom, then `head` rows of arch."""
    W = nx * 16; sp = (head * 16) - W * .866 - .5                                          # where the arch springs, inside the head rows
    def ins(x, y): y -= 32 + sp; return 2 < x < W - 2 and (y < 0 or math.hypot(max(x, W - x), y) < W - 2)
    ps = [([(x, 0), (x, 32 + sp)], 3.2) for x in mull] + [([(0, 20), (W, 20)], 3.6)] + [([(1.4, 0), (1.4, 32 + sp)], 3), ([(W - 1.4, 0), (W - 1.4, 32 + sp)], 3)] + [(a, 4) for a in lancet(1, W - 1, 32 + sp)]
    ps += [(p, 2.6) for p in extra(W, 32 + sp)]; return cells(nx, head + 2, ins, ps)
def head3(W, y): return [*lancet(0, W / 2, y), *lancet(W / 2, W, y), arc(W / 2, y + W * .5, W * .15, 0, 360, 10)]
def head5(W, y):
    t = W / 3; return [*lancet(0, t, y), *lancet(t, 2 * t, y), *lancet(2 * t, W, y), arc(W / 2, y + W * .5, W * .17, 0, 360, 14), *[[(W / 2 + math.cos(a) * W * .05, y + W * .5 + math.sin(a) * W * .05), (W / 2 + math.cos(a) * W * .17, y + W * .5 + math.sin(a) * W * .17)] for a in [math.pi / 3 * i + .52 for i in range(6)]]]
def head9(W, y):
    c, r = (W / 2, y + W * .46), W * .2; t = W / 6; L = [q for i in range(6) for q in lancet(i * t, (i + 1) * t, y - 8)] + lancet(0, 2 * t, y - 2) + lancet(4 * t, W, y - 2) + [arc(*c, r, 0, 360, 24), arc(*c, r * .3, 0, 360, 10)]
    for i in range(8): a = math.pi / 4 * i; L.append([(c[0] + math.cos(a) * r * .3, c[1] + math.sin(a) * r * .3), (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r)]); b = a + math.pi / 8; L.append(arc(c[0] + math.cos(b) * r * .78, c[1] + math.sin(b) * r * .78, r * .2, 0, 360, 8))
    for s in (-1, 1): L.append(arc(W / 2 + s * W * .27, y + W * .17, W * .07, 0, 360, 10))
    return L
def rose(n):
    W = n * 16; c = W / 2; R = c - 3; ps = [(arc(c, c, R, 0, 360, 40), 5), (arc(c, c, R * .28, 0, 360, 14), 3), (arc(c, c, R * .66, 0, 360, 30), 2.4)]
    for i in range(12):
        a = math.pi / 6 * i; ps.append(([(c + math.cos(a) * R * .28, c + math.sin(a) * R * .28), (c + math.cos(a) * R * .97, c + math.sin(a) * R * .97)], 2.6)); b = a + math.pi / 12; ps.append((arc(c + math.cos(b) * R * .82, c + math.sin(b) * R * .82, R * .13, 0, 360, 9), 1.8))
    return cells(n, n, lambda x, y: math.hypot(x - c, y - c) < R, ps)
for id_, name_, ms_ in (('window_three', 'Pointed Window', gothic(3, 3, (24,), head3)), ('window_five', 'Wide Pointed Window', gothic(5, 5, (80 / 3, 160 / 3), head5)), ('window_nine', 'Great Hall Window', gothic(9, 8, (24, 48, 72, 96, 120), head9)), ('rose_window', 'Rose Window', rose(7))):
    prop(id_, name_, ms_, (0, 0, 5, 16, 16, 11), sound='glass')
