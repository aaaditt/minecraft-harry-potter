# Round woven rugs six blocks across (four quarters), a night ceiling with points of light, round honey windows. Runs inside props.py.
RUGS = (('r', ('7c1f24', 'a8322c', 'd9a32a', '7c1f24', '5a1519', 'c2552e', 'd9a32a')), ('y', ('e0a92f', '2a2420', 'e9c469', 'b9772a', 'f1e2b8', '2a2420', 'e0a92f')), ('b', ('1f3566', '96683a', '2f5596', 'cdd6e2', '1f3566', '96683a', '2a4a86')),
        ('g', ('16382a', 'aab4b0', '1d5b3d', '0f2a20', 'aab4b0', '1d5b3d', '16382a')), ('plum', ('4a2347', 'c39a45', '6b2f5e', '8c4a6e', 'c39a45', '3a1c3c', '6b2f5e')), ('rust', ('8c4324', 'd98a3a', '5f2f1c', 'e6c088', '8c4324', 'b8642c', '5f2f1c')))
def rug_tex(k, cols):
    y, x = np.mgrid[0:64, 0:64]; r = np.hypot(48 - x - .5, 48 - y - .5); a = np.arctan2(48 - y, 48 - x); t = np.zeros((64, 64, 4), np.uint8); ins = (r < 47.2) & (x < 48) & (y < 48); ring_ = np.minimum((r / 47.3 * 7).astype(int), 6)
    for i, c in enumerate(cols):
        m = ins & (ring_ == i); v = C(c)[None, :3] * (1 + .10 * np.sin(a[m] * (i + 1) * 14 + r[m] * 1.3)[:, None]) * (.97 + .06 * ((x + y)[m] % 2))[:, None]; t[m, :3] = np.clip(v, 0, 255); t[m, 3] = 255
    Image.fromarray(t, 'RGBA').save(AS / f'textures/block/p_rug_{k}.png', optimize=True)
    t[ins & (ring_ % 2 == 1), 3] = 0; Image.fromarray(t, 'RGBA').save(AS / f'textures/block/p_rug2_{k}.png', optimize=True)
def quarter(k):
    m = M('x'); U = {'up': [0, 0, 12, 12]}
    m.b(-16, 0, -16, 32, .7, 32, 'rug_' + k, faces=['up'], uv=U); m.b(-16, .2, -16, 32, 1.15, 32, 'rug2_' + k, faces=['up'], uv=U)
    for i in range(12):                                                                   # a woven edge with some thickness
        a0, a1 = math.pi / 24 * i, math.pi / 24 * (i + 1); b = (a0 + a1) / 2; x, z = 32 - 46.2 * math.cos(b), 32 - 46.2 * math.sin(b); m.b(max(-16, x - 1), 0, z - 3.1, x + 1, 1.35, z + 3.1, 'cloth_' + {'plum': 'violet', 'rust': 'saffron'}.get(k, k), rot=('y', round(-math.degrees(b), 2), (x, 0, z)))
    return m
for k, c in RUGS: rug_tex(k, c)
prop('round_rug', 'Round Woven Rug (quarter)', [quarter(k) for k, _ in RUGS], (0, 0, 0, 16, 1, 16), high=0, solid=False, sound='wool')
def night(seed, n):
    tone(f'night{seed}', '101a3a', 3, seed, lambda t, x, y: t[..., :3].__imul__((1 + .12 * np.sin((x + y * 1.7 + seed * 5) * .35))[..., None])); m = M('x'); m.b(0, 0, 0, 16, 16, 16, f'night{seed}'); [f.__setitem__('cullface', k) for k, f in m.e[-1]['faces'].items()]; r = random.Random(seed * 7 + 1)
    for i in range(n): x, z, s = r.uniform(2, 14), r.uniform(2, 14), r.choice((.35, .35, .5, .8)); m.b(x - s, -.12, z - s, x + s, .1, z + s, 'wax' if i % 3 else 'glass', glow=15)
    return m
prop('night_ceiling', 'Night Ceiling', [night(i, n) for i, n in enumerate((0, 1, 2, 3, 5))], light=3, sound='stone')
def honey():
    m = M('x')
    for i in range(12): a = math.pi / 6 * i; x, y = 8 + 13 * math.cos(a), 8 + 13 * math.sin(a); m.b(x - 1.8, y - 3.8, 11.5, x + 1.8, y + 3.8, 16, 'spruce', rot=('z', round(math.degrees(a), 1), (x, y, 14)))
    for i in range(-6, 6): w = (12.2 ** 2 - (2 * i + 1) ** 2) ** .5; m.b(8 - w, 8 + 2 * i, 14.6, 8 + w, 10 + 2 * i, 15.4, 'pane_lit', glow=12)
    m.b(7.2, -4, 13.4, 8.8, 20, 14.8, 'spruce'); m.b(-4, 7.2, 13.3, 20, 8.8, 14.7, 'spruce')
    for i, h in enumerate((5, 8, 4, 7, 9, 5, 6)): x = -1.5 + i * 3; m.b(x, -3 + abs(3 - i) * .9, 14.2, x + .8, h - 2, 14.5, 'greens', rot=('z', (-9, 6, 12, -5, 8, -12, 4)[i], (x, 0, 14.3)))
    return m
prop('honey_window', 'Round Honey Window', honey(), (0, 0, 12, 16, 16, 16), light=12, high=0, solid=False, sound='glass')
def runner(k):
    m = M('x'); m.b(0, 0, 0, 16, 1, 16, 'velvet_g')
    if k: m.b(0, .2, 0, 16, 1.25, 3, 'cloth_grey'); m.b(0, .3, 1, 16, 1.5, 2, 'silver'); [m.b(2 + 8 * i, .3, 4.4, 6 + 8 * i, 1.3, 5.4, 'silver') for i in (0, 1)]
    return m
tone('velvet_g', '12402b', 4, 3, weave); prop('serpent_runner', 'Green Runner', [runner(0), runner(1)], (0, 0, 0, 16, 1, 16), high=0, solid=False, sound='wool')
def bigger(m, k, drop):
    """The same model k times as large, standing `drop` pixels lower (one block below its own cell when 16)."""
    f = lambda p, i: round(max(-16, min(32, (p - 8) * k + 8 if i != 1 else p * k - drop)), 3)
    for e in m.e:
        e['from'] = [f(v, i) for i, v in enumerate(e['from'])]; e['to'] = [f(v, i) for i, v in enumerate(e['to'])]
        if 'rotation' in e: e['rotation'] = {**e['rotation'], 'origin': [f(v, i) for i, v in enumerate(e['rotation']['origin'])]}
    return m
prop('giant_chess_piece', 'Giant Chess Piece', [bigger(man(k, w), 1.48, 16) for w in (1, 0) for k in range(6)] + [bigger(broken(i), 1.48, 0) for i in range(3)], (0, 0, 0, 16, 16, 16), sound='stone')
def hammock():
    m = M('x')
    for i in range(11): x = -14 + 4 * i; h = 15 - 12 * (1 - ((i - 5) / 5) ** 2); m.b(x, h, 3, x + 4.2, h + 1.2, 13, ('drape_violet', 'drape_saffron')[i % 2]); m.b(x, h + .8, 2.4, x + 4.2, h + 2.4, 3.6, 'rope'); m.b(x, h + .8, 12.4, x + 4.2, h + 2.4, 13.6, 'rope')
    m.b(-16, 14, 7.4, -13, 26, 8.6, 'rope', ('z', 24, (-14, 15, 8))); m.b(29, 14, 7.4, 32, 26, 8.6, 'rope', ('z', -24, (30, 15, 8))); m.b(18, 5, 4, 26, 8, 12, 'cloth_white', ('z', 18, (22, 6, 8))); return m
prop('hammock', 'Hammock', hammock(), (0, 2, 3, 16, 10, 13), high=0, solid=False, sound='wool')
def mermaid():
    """Picture in coloured glass, three wide and three high: a mermaid on a rock, brushing her hair."""
    m = M('x'); m.b(-15, -15, 11, 31, 31, 12, 'gl_teal', glow=9)
    for q in ((-16, -16, 10, -13, 32, 14), (29, -16, 10, 32, 32, 14), (-16, 29, 10, 32, 32, 14), (-16, -16, 10, 32, -13, 14)): m.b(*q, 'brass')
    for i in range(5): m.b(-12 + i * 9, -12 + (i % 2) * 2, 9.6, -4 + i * 9, -6 + (i * 5) % 4, 11, 'gl_blue', glow=7)
    m.b(0, -9, 9, 18, -1, 11, 'stonecut'); m.b(3, -2, 8.6, 14, 2, 11, 'stonecut')
    for i in range(6): a = i * 14; m.b(12 + i * 2.2, 2 - i * 1.8, 8.4, 17 + i * 2 - i * .5, 6 - i * 1.5, 10.6, 'gl_green', ('z', -a * .4, (14 + i * 2, 3 - i * 1.7, 9)), glow=8)
    m.b(23, -11, 8.3, 29, -6, 10.6, 'gl_green', ('z', 30, (26, -8, 9)), glow=8); m.b(6, 3, 8, 11.4, 13, 10.6, 'cream', glow=6); m.ball(8.6, 16.4, 9.4, 3, 'cream'); m.b(3.4, 5, 7.8, 6.6, 20, 10.8, 'gl_amber', glow=9); m.b(4, 17.4, 7.6, 12, 20.6, 11, 'gl_amber', glow=9); m.b(10.6, 9, 7.8, 17, 10.8, 9.6, 'cream', ('z', 48, (11, 10, 9))); m.ball(22, 23, 11, 3.2, 'gl_amber')
    for i in range(7): m.b(-12 + i * 6.6, -14, 10.4, -11.4 + i * 6.6, 30, 11.4, 'ink')
    for y in (0, 15): m.b(-14, y, 10.4, 30, y + .6, 11.4, 'ink')
    return m
prop('mermaid_window', 'Mermaid Window', mermaid(), (0, 0, 9, 16, 16, 14), light=10, high=0, solid=False, sound='glass')
def foam(k):
    m = M('x'); r = random.Random(k); [m.ball(r.uniform(1, 15), r.uniform(.4, 1.6), r.uniform(1, 15), r.uniform(1.4, 3.6), ('china', 'cloth_white', 'pink_foam' if k else 'china')[i % 3]) for i in range(9)]; return m
tone('pink_foam', 'f1cfe0', 3, 2); prop('bath_foam', 'Bath Foam', [foam(0), foam(1)], (0, 0, 0, 16, 3, 16), high=0, solid=False, sound='wool')
def stair_cloth(edge):
    """A carpet laid over one stair step; stands in the free cell above the step, so its lower half reaches down. Front = the way up."""
    m = M('x'); e = {1: (0, 2), 2: (14, 16)}.get(edge)
    for c, x0, x1 in (('velvet_r', 0, 16), *((('gold', *e),) if e else ())):
        t = .7 if c == 'gold' else .55
        m.b(x0, 0, 0, x1, t, 8 + t, c); m.b(x0, -8, 8, x1, t, 8 + t, c); m.b(x0, -8, 8, x1, -8 + t, 16 + t, c); m.b(x0, -16, 16, x1, -8 + t, 16 + t, c)
    for y, z in ((-8, 8), (-16, 16)): m.b(0, y + .5, z + .4, 16, y + 1.3, z + 1.2, 'gold')
    return m
tone('velvet_r', '7a1b20', 4, 5, weave); prop('stair_runner', 'Red Stair Runner', [stair_cloth(i) for i in range(3)], (0, 0, 0, 16, 1, 9), high=0, solid=False, sound='wool')
