# The four doors of the common rooms as solid work, 48 wide, 64 high and up to 8 pixels proud of the wall. Runs inside art.py. u runs from the viewer's left, so x = 48 - u. Open doors are drawn by HouseDoors.java with moving displays; the open block itself is empty.
def frame_gryffindor(m):
    for a, b, c, d in ((0, 0, 48, 5), (0, 59, 48, 64), (0, 0, 5, 64), (43, 0, 48, 64)):                     # five steps of carved gilt wood
        h_ = c - a > d - b
        for k, (z, i) in enumerate(((3, 0), (1.4, .8), (0, 1.8))):
            L_ = [(a, b + i, c, d - i)] if h_ else [(a + i, b, c - i, d)]
            for x0, y0, x1, y1 in L_:
                for q in range(3 if h_ else 4): s_ = 16 * q; (m.b(s_, y0, z, s_ + 16, y1, z + 3.4, 'gold') if h_ else m.b(x0, s_, z, x1, s_ + 16, z + 3.4, 'gold'))
    for x in (2.5, 45.5):
        for y in range(6, 62, 7): m.ball(x, y, .6, 1.7, 'brass')
    for y in (2.5, 61.5):
        for x in range(8, 44, 8): m.ball(x, y, .6, 1.7, 'brass')
    for x in (3.4, 44.6):
        for y in (3.4, 60.6): m.b(x - 3.4, y - 3.4, -1.4, x + 3.4, y + 3.4, 4, 'gold', ('z', 45, (x, y, 1))); m.ball(x, y, -1, 2, 'ruby')
    m.b(17, 61, -1, 31, 64, 4, 'gold'); m.ball(24, 62, -1, 2.6, 'topaz')
def door_models():
    G = door_gryffindor(); mask = door_gryffindor(True); lady = Big('g'); fr_ = [door_gryffindor(), door_gryffindor(eyes=True), door_gryffindor(mouth=True)]
    def split(name, frames, times):                                  # the picture as 12 tiles; frames animate eyes and mouth
        for r_ in range(4):
            for c in range(3): png(f'{name}_{c}_{r_}', np.concatenate([f[64 - 16 * (r_ + 1):64 - 16 * r_, 16 * c:16 * c + 16] for f in frames]) if r_ in (1, 2) and len(frames) > 1 else frames[0][64 - 16 * (r_ + 1):64 - 16 * r_, 16 * c:16 * c + 16]); (js(f'textures/block/{name}_{c}_{r_}.png.mcmeta', {'animation': {'frames': [{'index': i, 'time': t} for i, t in times]}}) if r_ in (1, 2) and len(frames) > 1 else None)
    for f in fr_: f[..., 3] = 255
    split('lady', fr_, [(0, 70), (1, 3), (0, 50), (2, 5), (0, 4), (2, 6), (0, 40), (1, 3), (0, 6), (2, 4)])
    for r_ in range(4):
        for c in range(3):
            X, Y = 48 - 16 * c, 16 * r_; n = f'@lady_{c}_{r_}'; lady.b(X - 16, Y, 7, X, Y + 16, 10, n, faces=['north'], uv={'north': [0, 0, 16, 16]}); k = mask[64 - Y - 16:64 - Y, 16 * c:16 * c + 16]
            body, head = k.copy(), np.zeros_like(k); yy = 64 - Y - 16 + np.arange(16); head[(yy > 8) & (yy < 36)] = k[(yy > 8) & (yy < 36)]; xx = 16 * c + np.arange(16); head[:, (xx < 12) | (xx > 35)] = False
            relief(lady, n, body, X, Y + 16, 1, 1, 5.6, 7.2, 2, 16, 16); relief(lady, n, head, X, Y + 16, 1, 1, 4.2, 7, 2, 16, 16)
    frame_gryffindor(lady); lady.b(0, 0, 9.8, 48, 64, 12, 'dark') if 0 else [lady.b(16 * c, 16 * r_, 10, 16 * c + 16, 16 * r_ + 16, 12, 'dark') for c in range(3) for r_ in range(4)]
    rav = Big('r')                                                   # bowed oak in eight planks, iron bands, the eagle with a ring in its beak
    for i in range(8):
        z = 6 - 4 * math.sin((i + .5) / 8 * math.pi)
        for r_ in range(4): rav.b(i * 6, r_ * 16, z, i * 6 + 5.7, r_ * 16 + 16, 13, 'walnut')
        for y in (7, 54): rav.b(i * 6, y, z - .9, i * 6 + 6, y + 4, z + 1, 'iron'); rav.ball(i * 6 + 3, y + 2, z - .8, .9, 'bronze')
    B = lambda x0, y0, z0, x1, y1, z1, mt='bronze', rot=None: rav.b(24 + x0, 30 + y0, z0, 24 + x1, 30 + y1, z1, mt, (rot[0], rot[1], (24 + rot[2][0], 30 + rot[2][1], rot[2][2])) if rot else None)
    [B(-15, -15, 1.4, 15, 15, 3, 'dark', ('z', a, (0, 0, 2))) for a in (0, 45)]; [B(-6.4, 14.2, .8, 6.4, 16, 3, 'bronze', ('z', a, (0, 0, 2))) for a in range(0, 360, 45)]; B(-4.4, -5, -2, 4.4, 5, 2); B(-3.6, 3, -4, 3.6, 9.6, 1.6); B(-3.2, 9, -3, 3.2, 10.8, 1); B(-1.4, 4.4, -7, 1.4, 7.4, -3.6, 'gold'); B(-1.1, 2.6, -7.4, 1.1, 5, -5.4, 'gold'); [B(q * 2.6 - .8, 6.4, -4.6, q * 2.6 + .8, 8, -3.6, 'ember') for q in (-1, 1)]; [B(q * 2.6 - 1.5, 8, -5, q * 2.6 + 1.5, 9, -3) for q in (-1, 1)]
    for q in (-1, 1): [B(q * 4, -2 + i * 2.2, -.6 - i * .2, q * (14 - i * 1.6), .4 + i * 2.2, .8, 'bronze' if i % 2 else 'gold', ('z', q * (-6 + i * 14), (q * 4, 0, 0))) for i in range(5)]
    [B(4.4 * math.cos(a) - .8, -3 + 4.4 * math.sin(a) - 1.5, -7, 4.4 * math.cos(a) + .8, -3 + 4.4 * math.sin(a) + 1.5, -5.6, 'brass', ('z', math.degrees(a), (4.4 * math.cos(a), -3 + 4.4 * math.sin(a), -6))) for a in [i * math.pi / 5 for i in range(10)]]
    huf = Big('h'); [huf.b(16 * c, 16 * r_, 12, 16 * c + 16, 16 * r_ + 16, 15, 'dark') for c in range(3) for r_ in range(4)]
    def cask(x, y, r, z0, lid='spruce'):
        for ang_ in (0, 45, 90, 135): q = r * .414; [huf.b(x - q * f, y - r * f, a, x + q * f, y + r * f, b, mt, ('z', ang_, (x, y, 6))) for f, a, b, mt in ((.94, z0 + .8, 15, 'staves'), (1, z0 + 5, 13, 'staves'), (.99, z0 + 1.6, z0 + 3, 'iron'), (1.05, z0 + 6, z0 + 7.4, 'iron'), (.8, z0 + .2, z0 + 1.6, lid))]
        huf.b(x - r * .7, y - .7, z0 - .4, x + r * .7, y + .7, z0 + .8, 'oak_'); huf.b(x - .7, y - r * .6, z0 - 2, x + .7, y - r * .6 + 1.2, z0 + 1, 'brass')
    VAN['oak_'] = 'oak_planks'
    for x, y, r, z in ((12, 12, 11.6, -4), (36.4, 11, 10.8, -1), (24, 33, 11.8, -6), (6.6, 34, 7, 1), (41.4, 33, 6.8, 2), (12.4, 52.6, 8.8, -1), (33, 52, 9.6, -3), (45, 48, 4.4, 4), (24, 60, 4, 3)): cask(x, y, r, z)
    r_ = Pad(32, 32); badger(r_, 'a8743f', '3a2412', 'a8743f'); png('badger_mark', r_.out()); relief(huf, '@badger_mark', np.array(r_.out())[..., 3] > 120, 24 + 7, 33 + 7, 14 / 32, 14 / 32, -7, -5.6, 3)
    sly = Big('s'); S_ = np.array(door_slytherin()); S_[..., 3] = 255; r = np.random.default_rng(12); pts = [(int(24 + 9 * math.sin(i / 29 * 9)), int(8 + i / 29 * 48)) for i in range(30)]
    split('damp', [S_], [])
    for row in range(8):                                             # every stone sits a little differently; a wet serpent runs in the joints
        for i in range(-1, 4):
            a, b = max(0, i * 16 + (row % 2) * 8), min(48, i * 16 + (row % 2) * 8 + 16)
            for c in range(3):
                x0, x1 = max(a, 16 * c), min(b, 16 * c + 16)
                if x1 <= x0: continue
                Y1 = 64 - row * 8; q = 3 - (row // 2) if 0 else (Y1 - 8) // 16; v = (row * 8) % 16; z = float(np.random.default_rng(row * 9 + i + 5).uniform(0, 2.2)); sly.b(48 - x1, Y1 - 8 + .25, z, 48 - x0, Y1 - .25, 14, f'@damp_{c}_{q}', uv={**{f: [x0 - 16 * c, v, x1 - 16 * c, v + 8] for f in ('north', 'south')}, **{f: [0, v, 8, v + 8] for f in ('east', 'west')}, **{f: [x0 - 16 * c, v, x1 - 16 * c, v + 1] for f in ('up', 'down')}})
    [sly.b(16 * c, 16 * r2, 13.6, 16 * c + 16, 16 * r2 + 16, 14.6, 'stonedark') for c in range(3) for r2 in range(4)]
    var = {}
    for hi, (h, big) in enumerate((('gryffindor', lady), ('hufflepuff', huf), ('ravenclaw', rav), ('slytherin', sly))):
        for part in range(12):
            c, row = part % 3, part // 3; n = f'door_{h}_{part}'; m = big.part(n, 2 - c, row); m.save()
            for f, rr in ROT.items():
                for o in ('false', 'true'): var[f'facing={f},house={hi},open={o},part={part}'] = {'model': T(n if o == 'false' else 'door_gone'), **({'y': rr} if rr else {})}
    js('models/block/door_gone.json', {'textures': {'particle': 'minecraft:block/dark_oak_planks'}, 'elements': []}); js('blockstates/house_door.json', {'variants': var})
    m = M('serpent_sign')                                            # what glows in the joints before the stones move
    for i in range(1, 44): t = i / 43; x, y = 8 + 9 * math.sin(t * 9), 38 - t * 46; w = 1.6 if i > 4 else 3; (m.b(x - w / 2, y - .7, -3, x + w / 2, y + .9, -2.2, 'emerald', glow=15) if y < 31 else None)
    m.b(13, 28, -3.4, 21, 32, -2, 'emerald', glow=15); [m.b(x, 29.4, -3.8, x + 1.2, 31, -3.3, 'ember', glow=15) for x in (14.4, 18.4)]; m.save(); facing('serpent_sign'); item('serpent_sign')
door_models()
for q in list((AS / 'models/block').glob('door_*_open.json')): q.unlink()
for q in list((AS / 'textures/block').glob('door_*_*.png')): q.unlink()
