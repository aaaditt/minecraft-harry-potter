# The Quidditch stadium. Crests: the castle module's banner pictures, copied when this runs.
HOUSE4 = (('gryffindor', 'r'), ('hufflepuff', 'y'), ('ravenclaw', 'b'), ('slytherin', 'g'))
CREST = {h: Image.open(ROOT_ / f'modules/castle/assets/hogwarts_saga/textures/block/banner_{h}.png').convert('RGBA') for h, _ in HOUSE4}
for h, k in HOUSE4:
    CREST[h].save(AS / f'textures/block/g_txt_banner_{h}.png'); base = CREST[h].crop((4, 8, 28, 9)).resize((64, 32), Image.BOX); fl = Image.new('RGBA', (64, 32), base.getpixel((8, 4))); d = ImageDraw.Draw(fl); trim = CREST[h].getpixel((2, 1)); d.rectangle([0, 0, 63, 1], fill=trim); d.rectangle([0, 30, 63, 31], fill=trim); d.rectangle([0, 0, 1, 31], fill=trim); d.rectangle([62, 0, 63, 31], fill=trim); c = CREST[h].crop((4, 16, 28, 46)).resize((30, 28), Image.LANCZOS); fl.paste(c, (17, 2)); png(f'g_txt_flag_{h}', fl)
def hoop(H):
    """Ring with an opening of six blocks; the block is its middle. The pole tapers down to H blocks below."""
    m = M('x'); ringz(m, 8, 8, 4.6, 11.4, 53.6, 4.8, 'bronze', 36); ringz(m, 8, 8, 5.9, 10.1, 54.6, 6.8, 'brass', 36); [m.b(8 - 3, 8 + 46.6, 4, 8 + 3, 8 + 56, 12, 'gold', ('z', a, (8, 8, 8))) for a in (0, 90, 270)]
    y0 = -16 * H; top = 8 - 54; n = 6
    for i in range(n): a = y0 + (top - y0) * i / n; b = y0 + (top - y0) * (i + 1) / n; r = 4.6 - 2.4 * i / n; m.cyl(8, 8, r, a, b, 'bronze', 3); m.cyl(8, 8, r + .8, b - 1.2, b + .6, 'brass', 3)
    m.cyl(8, 8, 9, y0, y0 + 4, 'brass', 4); m.cyl(8, 8, 7, y0 + 4, y0 + 8, 'bronze', 4); [tube(m, (8 + s * 2, top - 12, 8), (8 + s * 18, top + 6, 8), 2, 'bronze') for s in (-1, 1)]; return m
big('quidditch_hoop', 'Quidditch Goal Hoop', [hoop(16), hoop(19)], grid=3, solid=False, sound='metal')
m = M('x'); m.cyl(8, 8, 1.4, 0, 16, 'oak', 3); m.cyl(8, 8, 1.2, 16, 30.4, 'oak', 3); m.ball(8, 31, 8, 1.6, 'gold'); prop('house_flag', 'House Flag', [m, M('a'), M('b'), M('c')] if 0 else [moved(m) for _ in range(4)], (6, 0, 6, 10, 16, 10), solid=False, kind='flag')
def strip(h, i): m = M('x'); m.b(8, 5, 7.6, 15.4, 29, 8.4, 'txt_flag_' + h, faces=['north', 'south', 'up', 'down', 'east', 'west'], uv={'north': [16 - 16 * (i + 1) / 6, 0, 16 - 16 * i / 6, 16], 'south': [16 * i / 6, 0, 16 * (i + 1) / 6, 16], 'up': [0, 0, 1, 1], 'down': [0, 15, 1, 16], 'east': [0, 0, 1, 16], 'west': [0, 0, 1, 16]}); return m
prop('house_flag_cloth', 'Strip of a Flag', [strip(h, i) for h, _ in HOUSE4 for i in range(6)], (0, 0, 6, 16, 16, 10), solid=False, sound='wool')
def banner(h):
    """Three wide, seven high, hangs in front of a wall behind it; the block is the middle of its top row."""
    m = M('x'); n = 7
    for i in range(n):
        y1 = 12 - i * 15.4; wob = (0, .5, 1, .7, .2, .6, 1.2)[i]
        for j in range(3): x0 = -14 + j * 14.7; m.b(x0, y1 - 15.4, 13.6 - wob - (j == 1) * .5, x0 + 14.7, y1, 14.4 - wob, 'txt_banner_' + h, uv={'north': [16 * (2 - j) / 3, 16 * i / n, 16 * (3 - j) / 3, 16 * (i + 1) / n], **{f: [0, 16 * i / n, .5, 16 * (i + 1) / n] for f in ('south', 'east', 'west', 'up', 'down')}})
    tube(m, (-16, 12.4, 12.6), (31.6, 12.4, 12.6), 1.6, 'oak') if 0 else [tube(m, (a, 12.4, 12.8), (b, 12.4, 12.8), 1.8, 'dark') for a, b in ((-16, 8), (8, 32))]; [m.ball(x, 12.4, 12.8, 1.6, 'gold') for x in (-16.4, 32.4)]; return m
big('stadium_banner', 'Tall House Banner', [banner(h) for h, _ in HOUSE4], solid=False, sound='wool')
def scallop(k):
    m = M('x'); a, b = {'r': ('cloth_r', 'gold'), 'y': ('cloth_y', 'ink'), 'b': ('cloth_b', 'bronze'), 'g': ('cloth_g', 'silver')}[k]; m.b(0, 12, 12.6, 16, 16, 14.2, b)
    for i in range(2): c = a if i else ('cloth_white' if k in 'g' else {'r': 'cloth_y', 'y': 'cloth_black', 'b': 'cloth_silver'}[k]); m.b(i * 8, 5, 12.9, i * 8 + 8, 12.4, 13.9, c); m.b(i * 8 + 1.2, 2.2, 12.9, i * 8 + 6.8, 5.2, 13.9, c); m.b(i * 8 + 2.8, .6, 12.9, i * 8 + 5.2, 2.4, 13.9, c); m.ball(i * 8 + 4, .2, 13.4, .8, b)
    return m
prop('roof_scallop', 'Scalloped Roof Edge', [scallop(k) for _, k in HOUSE4], (0, 0, 12, 16, 16, 15), solid=False, sound='wool')
def bowl(h):
    m = M('x'); m.cyl(8, 8, 6, 0, 2, 'blackiron', 3); m.cyl(8, 8, 2.2, 2, h, 'blackiron', 3); [tube(m, (8 + 5 * math.cos(a), 1, 8 + 5 * math.sin(a)), (8 + 7 * math.cos(a), h + 3, 8 + 7 * math.sin(a)), 1.2, 'blackiron') for a in (.8, 2.37, 3.94, 5.5)]; m.cyl(8, 8, 6.4, h, h + 2.4, 'blackiron', 3); m.cyl(8, 8, 9, h + 2.2, h + 5, 'blackiron', 4); m.cyl(8, 8, 10.6, h + 4.8, h + 7.4, 'blackiron', 4); m.cyl(8, 8, 10.9, h + 6.8, h + 7.8, 'brass', 4); m.cyl(8, 8, 9.4, h + 6.6, h + 7.9, 'ember', 4, glow=15); r = random.Random(h)
    for i in range(13): a = i * 2.4; q = 7 * math.sqrt(i / 13); x, z = 8 + q * math.cos(a), 8 + q * math.sin(a); H = 11 - q * .9 + r.random() * 3; tube(m, (x, h + 7, z), (x * .75 + 2 + r.random(), h + 7 + H, z * .75 + 2), 3.4 - i * .1, 'fire', glow=15); tube(m, (x, h + 7, z), (x * .8 + 1.6, h + 7 + H * .6, z * .8 + 1.6), 3.9 - i * .1, 'ember', glow=15)
    return m
prop('fire_bowl', 'Great Fire Bowl', [bowl(9), bowl(16)], (2, 0, 2, 14, 16, 14), light=15, sound='metal', kind='fire')
m = M('x'); m.b(-14, 0, 6, 30, 12, 8, 'cloth_y'); m.b(-16, 12, 3, 32, 14, 15, 'dark'); [m.b(x, 0, 6, x + 2, 12, 14, 'dark') for x in (-15, 29)]; m.b(-4, 1, 5.4, 20, 11, 6, 'cloth_black')
for i, (z0, r) in enumerate(((1, 5.6), (4, 4.2), (7, 2.9), (10, 1.8))): disc(m, 3, 21.4, z0 - 3, z0 + .2, r, 'brass', 6)
disc(m, 3, 21.4, -2.4, -1.9, 4.6, 'ink', 6); tube(m, (3, 14, 6), (3, 20, 6), 1.3, 'brass'); m.b(15, 14, 5, 24, 14.6, 12, 'page', ('y', 12, (19, 14, 8))); m.b(10, 14, 6, 13, 18, 9, 'china'); hat(m, 27, 14, 10, 'cloth_y', 'cloth_black', 3.4) if 0 else None; prop('commentator_desk', "Commentator's Desk", m, (0, 0, 3, 16, 14, 15))
def board():
    m = M('x'); [m.b(x, 0, 6, x + 4, 32, 10, 'dark_u') for x in (-36, 48)]; [m.b(x, 32, 6, x + 4, 62, 10, 'dark_u') for x in (-36, 48)]; [m.b(x, 20, 7, x + 22, 60, 9.4, 'dark_b') for x in (-36, -14, 8, 30)]; [m.b(x, 60, 5.6, x + 22.5, 63, 10.4, 'gold') for x in (-37, -14.5, 8, 30.5)]; [m.b(x, 17.6, 5.6, x + 22.5, 20.4, 10.4, 'gold') for x in (-37, -14.5, 8, 30.5)]; lettered('txt_points', 64, 16, [('HOUSE  POINTS', .8)], '231c1a', 'e2b13c'); plate(m, 'txt_points', -20, 36, 50, 58, 6.2, 7, 'dark', 4)
    for i, (h, k) in enumerate(HOUSE4): x = -33 + i * 21.4; m.b(x, 23, 5.8, x + 16.4, 48, 7, 'txt_banner_' + h, uv={'north': [1, 3.6, 15, 12]})
    return m
big('stadium_board', 'Stadium Board', board(), sound='wood')
m = M('x'); m.b(0, 7, 2, 16, 9, 9, 'weather'); m.b(0, 5.6, 3, 16, 7, 4, 'weather'); m.b(3, 0, 3, 5, 7, 8, 'dark'); m.b(11, 0, 3, 13, 7, 8, 'dark'); m2 = moved(m); m2.b(0, 9, 8.6, 16, 20, 10, 'dark_b'); m2.b(0, 9, 2.4, 16, 10, 8.6, 'cloth_plum'); m2.b(0, 19.6, 8.2, 16, 21, 10.4, 'gold'); prop('stand_bench', 'Grandstand Bench', [m, m2], (0, 0, 2, 16, 9, 9))
