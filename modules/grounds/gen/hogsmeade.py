"""Hogsmeade: one street, crooked roofs, a different trade behind every door."""
from kit import *

SIGNS = {n: i for i, n in enumerate(('jar', 'hat', 'brooms', 'teapot', 'letter', 'robe', 'gear', 'boar', 'quill'))}
BOARDS = {n: i for i, n in enumerate(('ollivander', 'honeydukes', 'zonko', 'broomsticks', 'post', 'gladrags', 'hogshead', 'puddifoot', 'scrivenshaft', 'dervish', 'brooms', 'scrolls', 'gringotts'))}


def hang(f, u, sign, y=7, v=-2):
    """Modelled sign on its bracket, at least four blocks over the street; stands on the jutting upper floor."""
    f.put(u, y, v, 'shop_sign', SIGNS[sign])


def board(f, u, name, y=4, v=-1): f.put(u, y, v, 'shop_fascia', BOARDS[name])


def bow(f, u, look, goods=(), wood='dark_oak', y=1):
    """Small-paned bow window, three wide and high, goods on a board behind it."""
    f.fill(u - 1, y, 0, u + 1, y + 1, 0, 'air'); f.put(u, y, -1, 'bow_window', look); f.fill(u - 1, 0, -1, u + 1, 0, -1, f'{wood}_stairs[facing=@B,half=top]')
    f.fill(u - 1, 0, 1, u + 1, 0, 1, f'{wood}_planks')
    for k, g in enumerate(goods):
        if g: n, _, q = g.partition(':'); f.put(u - 1 + k, 1, 1, n, int(q or 0))
    f.set(u, 3, 1, 'light[level=12]')


def warm(f, u0, v0, u1, v1, y, step=4):
    """Hidden light under the ceiling, so that a shop glows."""
    for u in range(u0, u1 + 1, step):
        for v in range(v0, v1 + 1, step):
            if f.get(u, y, v) == 'air': f.set(u, y, v, 'light[level=14]')


def eaves(f, w_, h1, seed=0, ivy_=True):
    """Icicles and a green garland under the jutting floor."""
    for u in range(w_):
        if f.get(u, h1 - 1, -1) in ('', 'air') and f.w.solid(*f.pos(u, h1, -1)) and (u * 5 + seed) % 4 < 2: f.put(u, h1 - 1, -1, 'icicles', (u + seed) % 4)
    dress(f, w_, h1, seed, ivy_)


def dress(f, w_, h1, seed=0, ivy_=True):
    """What gathers on the street wall of an old house: ivy from the ground, a bill or two at eye height, a plank shelf of pots."""
    bills = 0
    for u in range(w_):
        k = (u * 7 + seed * 3) % 11; way_in = any('door' in f.get(q, 0, 0) for q in (u - 1, u, u + 1)); free = lambda y: f.get(u, y, -1) in ('', 'air') and f.w.solid(*f.pos(u, y, 0)) and not any(q in f.get(u, y, 0) for q in ('hogwarts_saga', 'glass', 'door'))
        if k in (0, 4) and ivy_:
            if way_in: continue
            for y in range(h1 - (k == 4)):
                if free(y): f.put(u, y, -1, 'wall_ivy', min(2, y // 2))
        elif k in (2, 7, 9) and bills < 2 and free(1) and free(2): f.put(u, 2 if k != 7 else 1, -1, 'street_bill', (u + seed) % 4); bills += 1


def dish(f, u, y, v, s): f.set(u, y, v, s)


def lit(f, u, y, v): f.set(u, y, v, 'lantern[hanging=true]')


def rug(f, u0, v0, u1, v1, a, b):
    for u in range(u0, u1 + 1):
        for v in range(v0, v1 + 1): f.set(u, 0, v, f'{a if u in (u0, u1) or v in (v0, v1) else b}_carpet')


def hearth(f, u, v, h=4, side='@F'):
    """Fireplace 3 wide standing at the back wall, open to the room."""
    f.fill(u - 1, 0, v, u + 1, h, v, 'bricks'); f.set(u, 0, v, 'campfire[lit=true]'); f.set(u, 1, v, 'air'); f.set(u, 2, v, 'brick_stairs[facing=@B,half=top]')
    f.set(u - 1, 3, v - 1, 'brick_slab[type=bottom]'); f.set(u + 1, 3, v - 1, 'brick_slab[type=bottom]'); f.set(u, 3, v - 1, 'brick_slab[type=bottom]')
    f.set(u, 4, v - 1, 'potted_fern'); f.set(u - 1, 4, v - 1, 'candle[candles=3,lit=true]')


def inn(w):
    f = w.frame(-12, 292, 'south')
    y, top = house(f, 24, 14, 'oak', h1=6, h2=5, ridge='u', snow=.3, chimney=(21, 11), windows=True)
    # cross gable over the door
    s = TIMBER['oak']
    f.fill(8, y, -3, 16, y, 4, 'spruce_planks'); f.fill(8, 7, -2, 16, y - 1, -2, 'white_terracotta')
    for u in (8, 12, 16): f.fill(u, 7, -2, u, y, -2, 'dark_oak_log[axis=y]')
    f.fill(8, 6, -2, 16, 6, -1, 'dark_oak_log[axis=x]'); f.fill(9, 7, -1, 15, y - 1, 0, 'air')
    for u in (9, 13): window(f, u, 8, -2, 3, 2, 'spruce')
    roof(f, 8, 16, -2, 5, y, 'dark_oak', 'v', 2, 1, .3, None)
    for u in range(8, 17):
        i = min(u - 7, 17 - u)
        f.fill(u, y, -2, u, y + 2 * i - 1, -2, 'white_terracotta')
    f.set(12, y + 4, -2, 'glass_pane'); f.set(12, y + 5, -2, 'glass_pane')
    for u in (8, 16): f.fill(u, 0, -2, u, 5, -2, 'stripped_dark_oak_log[axis=y]')
    # front
    door(f, 11, 0, 0, 'dark_oak', double=True); f.set(11, 2, 0, 'dark_oak_planks'); f.set(12, 2, 0, 'dark_oak_planks')
    for u in (2, 5, 15, 18): window(f, u, 1, 0, 3 if u != 15 else 2, 3, 'dark_oak')
    for u in (10, 13): lit(f, u, 4, -1)
    hang(f, 4, 'brooms', 7, -2); board(f, 12, 'broomsticks', 5, -3); f.set(12, 3, -2, 'light[level=13]')
    # porch: the brightest door in the street
    for u in (9, 14): f.fill(u, 0, -2, u, 4, -2, 'stripped_dark_oak_log[axis=y]')
    for u in (10, 13): f.put(u, 2, -1, 'wall_sconce', 0) if 'wall_sconce' in CASTLE_PROPS else None
    for u in range(10, 15): f.put(u, 5, -1, 'icicles', u % 4) if u not in (11, 12, 13) and f.get(u, 5, -1) in ('', 'air') else None
    dress(f, 24, 6, 5)
    for u in (9, 15): f.put(u, 3, -3, 'wall_sconce', 0) if f.get(u, 3, -3) in ('', 'air') and 'wall_sconce' in CASTLE_PROPS else None
    for u in (3, 6, 16, 19): f.set(u, 4, 1, 'light[level=15]') if f.get(u, 4, 1) in ('', 'air') else None
    f.put(7, 0, -1, 'park_bench', 1); f.set(3, 0, -1, 'barrel[facing=up]'); f.put(20, 0, -2, 'sledge', 0)
    # hall: bar along v 7, hearth at the right, stairs at the left; panelling two high, beams every three
    for u in range(1, 23):
        for v in (1, 12):
            pass
    f.fill(5, 0, 7, 15, 0, 7, 'spruce_planks'); f.fill(5, 0, 8, 5, 0, 8, 'spruce_planks'); f.set(15, 0, 8, 'spruce_planks')
    f.fill(5, 0, 9, 5, 4, 9, 'dark_oak_log[axis=y]')
    for u in range(5, 16):
        if u % 3 == 0: f.put(u, 0, 12, 'tapped_cask', 0)
        else: f.set(u, 0, 12, 'barrel[facing=@F]')
        for yy in (1, 2, 3): f.put(u, yy, 12, 'bar_shelf', (u * 2 + yy) % 3)
    for u, k in ((6, 0), (9, 1), (11, 2), (14, 0)): f.put(u, 1, 7, 'butterbeer_mugs', k)
    for u in (6, 8, 10, 12, 14): f.put(u, 0, 6, 'bar_stool')
    f.put(8, 0, 9, 'great_barrel') if 0 else None
    hearth(f, 20, 12); f.fill(19, 3, 12, 21, 4, 12, 'bricks'); f.fill(18, 0, 12, 18, 4, 12, 'stone_bricks'); f.fill(22, 0, 12, 22, 4, 12, 'stone_bricks')
    for u, v, k in ((8, 3, 0), (14, 3, 1), (19, 4, 2), (19, 8, 0)):
        f.put(u, 0, v, 'inn_table', k); f.put(u - 1, 0, v, 'inn_chair', k % 3, '@R'); f.put(u + 1, 0, v, 'inn_chair', (k + 1) % 3, '@L')
        if k: f.put(u, 0, v + 1, 'inn_chair', k, '@F')
    for v in (2, 3): pass
    for u0 in (1,):                                                     # booth in the warm corner by the window
        for q, k in ((1, 2), (2, 1), (3, 0)): f.put(q, 0, 1, 'booth_bench', k, '@B')
        f.put(2, 0, 3, 'inn_table', 1); f.put(1, 0, 3, 'inn_chair', 1, '@R'); f.put(3, 0, 3, 'inn_chair', 0, '@L')
    rug(f, 18, 9, 22, 11, 'red', 'orange'); f.put(18, 0, 10, 'armchair_gryffindor', 0, '@R'); f.put(22, 0, 10, 'armchair_gryffindor', 0, '@L')
    for v in (2, 5, 8, 11):
        for u in range(1, 23):
            if u % 3 == 1 and not (u < 5 and v > 4) and not (v == 11 and 4 < u < 17): f.put(u, 5, v, 'mug_beam')
            elif not (u < 5 and v > 4): f.set(u, 5, v, 'stripped_dark_oak_log[axis=@U]')
    for u in (4, 9, 13, 17, 21):
        for v in (3, 9): lit(f, u, 5, v) if not (u == 4 and v == 9) else None
    for i in range(6): f.set(1 + 0, i, 6 + i, 'spruce_stairs[facing=@B]'); f.set(2, i, 6 + i, 'spruce_stairs[facing=@B]')
    f.fill(1, 6, 6, 2, 6, 11, 'air')
    for i in range(1, 6): f.fill(1, 0, 6 + i, 2, i - 1, 6 + i, 'spruce_planks')
    for v in range(6, 12): f.set(3, 7, v, 'dark_oak_fence')
    # upper floor: corridor and three guest rooms
    f.fill(1, 7, 5, 22, 10, 5, 'white_terracotta'); f.fill(4, 7, 5, 4, 8, 5, 'air')
    for u in (10, 17): f.fill(u, 7, 6, u, 10, 12, 'white_terracotta')
    for u in (6, 13, 20):
        door(f, u, 7, 5, 'spruce'); f.set(u + 1, 7, 12, 'red_bed[facing=@B,part=head]'); f.set(u + 1, 7, 11, 'red_bed[facing=@B,part=foot]'); f.set(u - 1, 7, 12, 'chest[facing=@F]', chest_nbt()); lit(f, u, 10, 9)
    for u in (4, 12, 19): lit(f, u, 10, 3)
    f.set(12, 7, 0, 'spruce_fence'); f.set(12, 8, 0, 'spruce_pressure_plate')
    line_room(f, 1, 1, 22, 12, 0, 4, 0, 2)
    warm(f, 2, 2, 21, 10, 3); w.mark('hogsmeade.broomsticks', (0, 64, 282)); w.mark('story.broomsticks_door', (0, 64, 294)); w.mark('npc.rosmerta.1', (0, 64, 282)); w.mark('npc.villager.inn', (-8, 64, 288), (5, 64, 289), (9, 64, 281), (6, 64, 287))
    # square with a well and benches
    put(w, -10, 64, 295, 'roofed_well', 'north'); put(w, -13, 64, 295, 'park_bench', 'east', 1); put(w, -7, 64, 294, 'park_bench', 'west', 2)


def post(w):
    f = w.frame(-41, 296 + bend(-34), 'south'); y, top = house(f, 14, 13, 'brown', h1=6, h2=5, ridge='v', snow=.3, chimney=(1, 11), windows=True)
    door(f, 6, 0, 0, 'spruce', double=True); bow(f, 3, 4, ('post_things:0', 'perched_owl:1', 'post_things:1'), 'spruce'); bow(f, 10, 4, ('perched_owl:4', 'post_things:1', 'perched_owl:6'), 'spruce'); hang(f, 9, 'letter'); board(f, 7, 'post'); eaves(f, 14, 6, 1)
    f.fill(1, 0, 8, 10, 0, 8, 'stripped_spruce_log[axis=x]')
    for u, k in ((1, 0), (4, 1), (9, 0)): f.put(u, 1, 8, 'post_things', k)
    f.put(7, 1, 8, 'scales'); f.put(6, 1, 8, 'perched_owl', 3)
    for u in range(1, 13):
        for yy in range(0, 5): f.put(u, yy, 11, 'post_pigeonholes', (u - 1) // 3 % 4)                  # one colour for each part of the country
    for v in range(3, 8):
        for yy in (0, 1, 2): f.put(12, yy, v, 'post_pigeonholes', (v + 2) // 2 % 4, '@L')
    # under the open ceiling: three beams with perches, owls of every size at eye height and above
    f.fill(4, 6, 2, 9, 6, 9, 'air')
    for v in (3, 6, 9): f.fill(1, 5, v, 12, 5, v, 'spruce_log[axis=x]')
    for a in ((3, 1, 10, 1), (3, 10, 10, 10), (3, 1, 3, 10), (10, 1, 10, 10)): f.fill(a[0], 7, a[1], a[2], 7, a[3], 'spruce_fence')
    n = 0
    for v in (3, 6):
        for u in (2, 4, 9, 11): f.put(u, 3, v, 'owl_perch'); f.put(u, 4, v, 'owl_perch') if 0 else None; f.set(u, 4, v, 'iron_chain') if 0 else None; n += 1
    for u, yy, v, k, d in ((2, 2, 4, 0, '@F'), (5, 6, 3, 2, '@F'), (7, 6, 3, 5, '@L'), (8, 6, 6, 4, '@F'), (4, 6, 6, 1, '@R'), (6, 6, 9, 7, '@F'), (9, 6, 9, 3, '@L'), (3, 8, 4, 6, '@R'), (10, 8, 7, 0, '@L'), (6, 8, 10, 2, '@F')): f.put(u, yy, v, 'perched_owl', k, d) if not (yy == 2) else None
    for u, k in ((2, 0), (4, 3), (9, 5), (11, 7)):
        for v, q in ((3, 0), (6, 2)): f.put(u, 3, v, 'owl_perch')
    for u, v, k in ((1, 2, 1), (12, 1, 4)): f.put(u, 0, v, 'owl_stand'); f.put(u, 1, v, 'perched_owl', k, '@B') if 0 else None
    for u, v in ((3, 3), (5, 4), (9, 5), (8, 3), (4, 6), (10, 6)): f.put(u, 0, v, 'owl_litter')
    f.set(2, 0, 5, 'hay_block'); f.put(2, 1, 5, 'perched_owl', 7, '@R'); f.put(1, 0, 6, 'birdcage')
    for u, v in ((3, 5), (10, 5), (6, 4), (6, 9)): lit(f, u, 4, v)
    for u in (2, 7, 11): lit(f, u, 10, 6)
    f.fill(6, y + 3, -1, 7, y + 5, -1, 'air'); f.put(6, y + 3, -1, 'perched_owl', 2); f.set(7, y + 5, 0, 'light[level=14]'); f.set(6, y + 2, -2, 'spruce_slab[type=top]'); f.set(7, y + 2, -2, 'spruce_slab[type=top]')          # the owls' own door in the gable
    line_room(f, 1, 1, 12, 11, 0, 4, 1, 2)
    warm(f, 2, 2, 11, 9, 3); w.mark('hogsmeade.post', f.pos(5, 0, 9)); w.mark('npc.wendeline.1', f.pos(5, 0, 9)); w.mark('npc.villager.post', f.pos(8, 0, 4), f.pos(4, 0, 5))


def shell(f, w_, d, style, name, sign, look, goods, note='closed for today', ridge='v', h1=5, **k):
    """Closed shop: warm windows with the goods behind them, and a sign that says so. Never a door that does nothing."""
    y, top = house(f, w_, d, style, h1=h1, h2=4, ridge=ridge, chimney=k.pop('chimney', (w_ - 2, d - 2)), snow=.3, **k)
    m = w_ // 2; s = TIMBER[style]['wood']
    f.set(m, 0, 0, 'stripped_dark_oak_log[axis=y]'); f.fill(m, 1, 0, m, 2, 0, f'{s}_planks'); f.sign(m, 1, -1, ['', note, '', ''], 'dark_oak_wall_sign'); f.fill(1, 0, 3, w_ - 2, h1 - 1, 3, 'spruce_planks')
    a, b = 2 if w_ < 12 else 3, w_ - 3 if w_ < 12 else w_ - 4; bow(f, a, look, goods[:3], s); bow(f, b, look, goods[3:6], s)
    for u in range(1, w_ - 1):
        if u != m and len(goods) > 6: n, _, q = goods[6 + u % (len(goods) - 6)].partition(':'); f.put(u, 1, 2, n, int(q or 0)); f.set(u, 0, 2, f'{s}_planks')
    for u in (3, w_ - 4): lit(f, u, h1 + 4, 4) if h1 == 5 else None
    hang(f, m + (1 if w_ > 11 else 0), sign, h1 + 2, -2); board(f, m, name, h1 - 1 if h1 == 5 else 4); eaves(f, w_, h1, w_)
    return y


def zonko(w):
    f = w.frame(-20, 305 + bend(-14), 'north'); y, _ = house(f, 12, 13, 'zonko', h1=6, h2=4, ridge='v', snow=.15, chimney=(10, 10))
    door(f, 5, 0, 0, 'mangrove', double=True); bow(f, 2, 3, ('joke_goods:0', 'joke_goods:3', 'joke_goods:1'), 'mangrove'); bow(f, 9, 3, ('joke_goods:4', 'joke_goods:2', 'joke_goods:0'), 'mangrove'); hang(f, 6, 'hat'); board(f, 6, 'zonko'); f.sign(4, 2, -1, ['', 'do not', 'press this', ''], 'mangrove_wall_sign'); f.set(4, 1, -1, 'stone_button[facing=@F,face=wall]'); eaves(f, 12, 6, 2)
    for u in range(1, 11):
        for v in range(1, 12): f.set(u, -1, v, 'purple_terracotta' if u in (1, 10) or v in (1, 11) else 'mangrove_planks')
    f.fill(2, 0, 9, 8, 0, 9, 'purple_terracotta')
    for u, n, k in ((2, 'joke_goods', 1), (3, 'joke_goods', 4), (8, 'joke_goods', 2)): f.put(u, 1, 9, n, k)
    for v in range(2, 9):                                                    # left dung and noise, right sweets with a catch; a gap to breathe in the middle
        if v == 5: f.put(1, 0, v, 'joke_goods', 3, '@R'); f.put(10, 0, v, 'joke_goods', 4, '@L'); continue
        for yy in (0, 1, 2): f.put(1, yy, v, 'joke_shelf', v // 3 % 3, '@R'); f.put(10, yy, v, 'joke_shelf', (v // 3 + 1) % 3, '@L')
    for u in range(1, 11):
        for yy in (0, 1, 2, 3): f.put(u, yy, 11, 'joke_shelf', (u - 1) // 3 % 3)
    for u, v, k in ((4, 4, 0), (7, 4, 3), (4, 7, 1), (7, 7, 2)): f.set(u, 0, v, 'barrel[facing=up]'); f.put(u, 1, v, 'joke_goods', k)
    for i, u in enumerate((3, 5, 7, 9)): f.set(u, 5, 3 + i * 2 % 7, 'iron_chain'); lit(f, u, 4, 3 + i * 2 % 7)
    line_room(f, 1, 1, 10, 11, 0, 4, 0, 5)
    warm(f, 2, 2, 9, 9, 3); w.mark('hogsmeade.zonko', f.pos(5, 0, 10)); w.mark('npc.fred.1', f.pos(4, 0, 10)); w.mark('npc.george.1', f.pos(6, 0, 10))


def honeydukes(w):
    f = w.frame(10, 304 + bend(17), 'north'); y, _ = house(f, 15, 13, 'honey', h1=6, h2=4, ridge='v', snow=.35, chimney=(12, 10))
    door(f, 7, 0, 0, 'cherry', double=False); f.set(7, 2, 0, 'pink_stained_glass'); bow(f, 3, 2, ('sweet_jars:0', 'sweet_table:1', 'lollipop_stand'), 'cherry'); bow(f, 11, 2, ('frog_boxes', 'sugar_quills', 'sweet_jars:2'), 'cherry'); hang(f, 9, 'jar'); board(f, 7, 'honeydukes'); eaves(f, 15, 6, 3, False)
    for u in range(1, 14):
        for v in range(1, 12): f.set(u, -1, v, 'white_terracotta' if u in (1, 13) or v in (1, 11) or (u + v) % 4 == 0 else 'birch_planks')
    for v in range(2, 11):                                                   # one colour a bay, gaps between the bays
        for u, d, c in ((1, '@R', 0), (13, '@L', 2)):
            if v in (5, 8): f.put(u, 0, v, 'bean_barrel' if v == 5 else 'lollipop_stand', 0, d); continue
            if u == 1 and v >= 9: f.put(u, 0, v, 'sweet_table', 1, d); continue                      # low by the trapdoor
            for yy in range(4): f.put(u, yy, v, 'sweet_jars', (c + v // 3) % 4, d)
    for u in range(3, 13):
        if u == 8: f.put(u, 0, 11, 'frog_boxes'); f.put(u, 1, 11, 'frog_boxes'); continue
        for yy in range(4): f.put(u, yy, 11, 'sweet_jars', (u // 3 + 1) % 4)
    f.fill(4, 0, 8, 12, 0, 8, 'cherry_planks')
    for u, n in ((4, 'sugar_quills'), (6, 'lollipop_stand'), (10, 'sugar_quills'), (12, 'frog_boxes')): f.put(u, 1, 8, n)
    f.put(9, 1, 8, 'scales')
    for u, v, k in ((4, 3, 0), (5, 3, 2), (9, 3, 1), (10, 3, 0), (4, 5, 1), (5, 5, 2), (9, 5, 2), (10, 5, 1)): f.put(u, 0, v, 'sweet_table', k, '@F' if v == 3 else '@B')
    for u, v in ((3, 2), (7, 3), (11, 2), (7, 6), (3, 7), (11, 7), (7, 9)): lit(f, u, 4, v); f.set(u, 5, v, 'iron_chain')
    # cellar with the end of the witch passage: trapdoor behind the counter
    f.fill(1, -7, 4, 13, -7, 13, 'cobblestone'); f.box(1, -7, 4, 13, -2, 13, 'cobblestone'); f.fill(1, -2, 4, 13, -2, 13, 'spruce_planks'); f.fill(2, -6, 5, 12, -3, 12, 'air')
    f.set(2, -1, 10, 'spruce_trapdoor[facing=@R,half=top,open=false]'); f.set(2, -2, 10, 'ladder[facing=@R]')
    f.set(2, 0, 10, 'air'); f.fill(2, 0, 10, 2, 3, 10, 'air')
    for yy in range(-6, -1): f.set(2, yy, 10, 'ladder[facing=@R]')
    for u, v, s in ((4, 12, 'barrel[facing=up]'), (5, 12, 'barrel[facing=@F]'), (11, 5, 'barrel[facing=up]'), (12, 5, 'barrel[facing=up]')): f.set(u, -6, v, s)
    for u, yy, v, n, k in ((6, -6, 12, 'jetty_things', 2), (7, -6, 12, 'jetty_things', 3), (12, -6, 6, 'jetty_things', 3), (11, -6, 12, 'jetty_things', 2), (8, -6, 5, 'bean_barrel', 0), (4, -5, 12, 'frog_boxes', 0), (12, -5, 5, 'sweet_jars', 1)): f.put(u, yy, v, n, k)
    lit(f, 5, -3, 8); lit(f, 10, -3, 9)
    f.fill(9, -7, 11, 10, -7, 12, 'chiseled_stone_bricks'); f.set(9, -6, 12, 'stone_brick_stairs[facing=@B]'); f.set(10, -6, 12, 'stone_brick_stairs[facing=@B]')
    line_room(f, 1, 1, 13, 11, 0, 4, 2, 2)
    warm(f, 3, 2, 12, 9, 3); w.mark('hogsmeade.honeydukes', f.pos(8, 0, 9)); w.mark('npc.flume.1', f.pos(8, 0, 9)); w.mark('passage.witch.b', f.pos(9, -6, 11)); w.mark('secret.honeydukes_cellar', f.pos(5, -6, 11)); w.mark('npc.villager.sweets', f.pos(7, 0, 5), f.pos(6, 0, 3))


def gladrags(w):
    f = w.frame(27, 305 + bend(32), 'north'); y, _ = house(f, 11, 13, 'grey', h1=5, h2=4, ridge='v', snow=.3, chimney=(1, 10))
    door(f, 5, 0, 0, 'dark_oak'); bow(f, 2, 1, ('tailors_dummy', 'hat_stand', ''), 'dark_oak'); bow(f, 8, 1, ('', 'sock_basket', 'tailors_dummy'), 'dark_oak'); hang(f, 6, 'robe', 7); board(f, 5, 'gladrags', 3); eaves(f, 11, 5, 4)
    for v in range(3, 9):
        if v == 6: f.put(1, 0, v, 'tall_mirror', 0, '@R'); f.put(9, 0, v, 'hat_stand', 0, '@L'); continue
        f.put(1, 0, v, 'robe_rack', v % 3, '@R')
        for yy in (0, 1, 2): f.put(9, yy, v, 'folded_cloaks', v // 3 % 3, '@L')
    f.fill(3, 0, 9, 7, 0, 9, 'dark_oak_planks'); f.put(4, 1, 9, 'sock_basket'); f.put(6, 1, 9, 'scales')
    for u in range(1, 10):
        for yy in range(3): f.put(u, yy, 11, 'folded_cloaks', (u - 1) // 3 % 3)
    rug(f, 3, 3, 7, 6, 'purple', 'magenta'); lit(f, 3, 3, 3); lit(f, 7, 3, 6); lit(f, 5, 3, 10)
    f.put(3, 0, 7, 'tailors_dummy', 0, '@F'); f.put(7, 0, 7, 'hat_stand')
    line_room(f, 1, 1, 9, 11, 0, 3, 0, 4)
    warm(f, 2, 2, 8, 9, 3); w.mark('hogsmeade.gladrags', f.pos(5, 0, 10)); w.mark('npc.gladrags.1', f.pos(5, 0, 10))


def hogs_head(w):
    f = w.frame(-50, 308, 'east'); y, _ = house(f, 12, 12, 'shabby', h1=5, h2=4, ridge='u', snow=.3, chimney=(2, 9))
    door(f, 7, 0, 0, 'dark_oak'); window(f, 2, 1, 0, 3, 1, 'dark_oak'); hang(f, 9, 'boar', 7); board(f, 7, 'hogshead', 3); eaves(f, 12, 5, 5)
    f.fill(1, 0, 7, 8, 0, 7, 'mud_bricks'); [f.put(u, 1, 7, 'butterbeer_mugs', u % 3) for u in (2, 6)]; [f.put(u, yy, 10, 'bar_shelf' if yy or u % 3 else 'tapped_cask', (u + yy) % 3 if yy or u % 3 else 0) for u in range(1, 10) for yy in range(3)]; [f.put(u, 0, 6, 'bar_stool') for u in (3, 7)]
    for u, v in ((2, 3), (4, 5), (9, 4)): [f.put(u, 0, v, 'inn_table', 2), f.put(u - 1, 0, v, 'inn_chair', 2, '@R'), f.put(u + 1, 0, v, 'inn_chair', 3 if u == 4 else 1, '@L') if u != 9 else None]
    for u, v in ((3, 2), (8, 4), (4, 9)): lit(f, u, 3, v)
    for u, v in ((1, 1), (10, 1), (10, 9)): f.set(u, 3, v, 'cobweb')
    f.fill(10, 0, 10, 10, 0, 10, 'hay_block')
    # portrait on the side wall that is a door for those who know
    f.fill(11, 0, 7, 11, 1, 8, 'dark_oak_planks'); f.fill(11, 2, 7, 11, 3, 8, 'dark_oak_planks'); f.put(10, 2, 8, 'girl_portrait', 0, '@L'); f.set(11, 1, 6, 'dark_oak_log[axis=y]') ; f.set(11, 1, 9, 'dark_oak_log[axis=y]')
    line_room(f, 1, 1, 10, 10, 0, 3, 1, None)
    w.mark('secret.hogs_head_portrait', f.pos(9, 0, 8)); w.mark('npc.aberforth.1', f.pos(5, 0, 8)); w.mark('hogsmeade.hogshead', f.pos(5, 0, 8))


def gringotts_vault(w):
    f = w.frame(40, 306, 'north', 58)      # x 40..52, z 306..318
    f.fill(-1, -1, -1, 13, 4, 13, 'polished_deepslate'); f.fill(0, 0, 0, 12, 3, 12, 'air')
    for u in range(13):
        for v in range(13): f.set(u, -1, v, 'polished_blackstone' if (u + v) % 2 else 'polished_deepslate')
    for u in (0, 12):
        for v in (0, 4, 8, 12): f.fill(u, 0, v, u, 3, v, 'quartz_pillar[axis=y]')
    f.fill(4, 0, 0, 8, 3, 0, 'waxed_copper_block'); f.fill(5, 0, 0, 7, 2, 0, 'waxed_chiseled_copper'); f.set(6, 1, 0, 'gold_block')      # the breathing door
    for u, v, s in ((2, 11, 'gold_block'), (3, 11, 'raw_gold_block'), (2, 10, 'raw_gold_block'), (10, 11, 'gold_block'), (10, 10, 'chest[facing=@L]'), (9, 11, 'raw_copper_block'), (2, 2, 'decorated_pot'), (10, 2, 'decorated_pot')): f.set(u, 0, v, s, chest_nbt('chests/grounds_secret') if 'chest' in s else None)
    f.set(2, 1, 11, 'raw_gold_block'); f.fill(5, 0, 9, 7, 0, 11, 'polished_blackstone_bricks'); f.set(6, 1, 10, 'chiseled_quartz_block')
    for u, v in ((2, 5), (10, 5), (2, 9), (10, 9), (6, 7)): f.set(u, 3, v, 'soul_lantern[hanging=true]') if u != 6 else lit(f, u, 3, v)
    w.mark('story.relic_cup', f.pos(6, 0, 7)); w.mark('story.relic_cup.pedestal', f.pos(6, 2, 10)); w.mark('story.relic_cup.door', f.pos(6, 0, 1))


def cottage(w, x, z, facing, style, wd=9, d=9, y=64, ridge='v', dark=False):
    f = w.frame(x, z, facing, y); house(f, wd, d, style, h1=4, h2=3, ridge=ridge, snow=.35, chimney=(wd - 2, d - 2))
    m = wd // 2; s = TIMBER[style]['wood']; door(f, m, 0, 0, s); window(f, 1, 1, 0, 2, 2, s); window(f, wd - 3, 1, 0, 2, 2, s)
    f.set(2, 0, d - 2, 'red_bed[facing=@R,part=foot]'); f.set(3, 0, d - 2, 'red_bed[facing=@R,part=head]'); f.set(wd - 2, 0, 2, 'chest[facing=@L]', chest_nbt()); f.put(3, 0, 3, 'inn_table', 0); f.put(4, 0, 3, 'inn_chair', 1, '@L'); f.put(2, 0, 3, 'inn_chair', 0, '@R'); eaves(f, wd, 4, wd); f.set(1, 0, d - 2, 'crafting_table')
    lit(f, m, 3, 4)
    return f


def street(w, land):
    for x in range(-54, 62):
        c = 300 + bend(x)
        for z in range(288, 312):
            e = abs(z - c); q = w.fine[z - Z0, x - X0]
            if w.get(x, 64, z) not in ('', 'air') and not w.get(x, 64, z).startswith('hogwarts_saga') and e > 3: continue
            if w.get(x, 63, z) not in ('', 'grass_block', 'grass_block[snowy=true]', 'dirt_path') and e > 3: continue
            if e <= 1: w.set(x, 63, z, 'cobblestone' if q > -.35 else 'gravel')                                          # cart ruts in old cobble
            elif e <= 3: w.set(x, 63, z, 'cobblestone' if q > -.1 else 'stone_bricks' if q > -.5 else 'mossy_cobblestone')
            elif e <= 5 and q > -.3 * (e - 3): w.set(x, 63, z, 'cobblestone' if q > .1 else 'coarse_dirt')
    for x in range(-15, 13):
        for z in range(290, 297): w.set(x, 63, z, 'stone_bricks' if w.fine[z - Z0, x - X0] > -.3 else 'cobblestone') if w.get(x, 63, z) in ('', 'grass_block', 'cobblestone', 'coarse_dirt') else None
    for z in range(304, 326):
        for x in range(-49, -44): w.set(x, 63, z, 'gravel' if (x * 3 + z * 5) % 4 else 'cobblestone')
    for z in range(286, 300):
        for x in range(13, 19): w.set(x, 63, z, 'cobblestone' if (x * 3 + z * 7) % 4 else 'mossy_cobblestone') if w.get(x, 64, z) in ('', 'air') else None
    side = [(58, -1), (44, 1), (33, -1), (25, 1), (13, -1), (7, 1), (-14, -1), (-22, 1), (-33, -1), (-45, 1)]; lamps = [(x, 300 + bend(x) + 3 * s) for x, s in side]
    for (x, z), (_, s) in zip(lamps, side): w.air((x, 64, z), (x, 68, z)); lamp(w, x, z, 64, 'village', (0, -s), register=False)
    w.mark('story.street_lamps', *[(x, 67, z) for x, z in lamps])
    br = [(x, 300 + bend(x) + 3 * s) for x, s in ((39, 1), (19, -1), (-7, 1), (-27, -1))]
    for x, z in br: w.set(x, 64, z, 'polished_blackstone_wall'); w.set(x, 65, z, 'campfire[lit=false]')
    w.mark('story.braziers', *[(x, 65, z) for x, z in br])
    w.mark('npc.villager.street', *[(x, 64, 300 + bend(x) + d) for x, d in ((30, 0), (-20, 1), (-38, -1), (10, 1), (48, -1), (3, -2))])
    # life on the street: stalls, sledges, owls on a stand, barrels by the doors
    def at(x0, d, name, face, look=0):
        for x in (x0, x0 + 1, x0 - 1, x0 + 2, x0 - 2, x0 + 3, x0 - 3, x0 + 5, x0 - 5):
            z = 300 + bend(x) + d; cells = [(x + TURN[face](c[0], c[2])[0], 64 + c[1], z + TURN[face](c[0], c[2])[1]) for c in BIG[name][look]] if name in BIG else [(x, 64, z)]
            if all(w.get(*c) in ('', 'air') for c in cells): put(w, x, 64, z, name, face, look); return x, z
        print('street: no room for', name, x0, z)
    for a in ((-3, 3, 'market_stall', 'north', 0), (36, -3, 'market_stall', 'south', 1), (50, 3, 'sledge', 'west'), (-24, -3, 'sledge', 'east'), (22, 3, 'owl_stand', 'north'), (-17, -3, 'park_bench', 'south', 1), (29, -3, 'park_bench', 'south', 2), (-36, 3, 'hand_cart', 'east'), (5, -4, 'notice_board', 'south'), (41, -3, 'trunk_pile', 'south', 1), (-41, 3, 'jetty_things', 'north', 2), (-40, 3, 'jetty_things', 'north', 3), (9, 3, 'jetty_things', 'north', 2)): at(*a)
    for x in range(16, 29):
        z = 300 + bend(x) + 3
        if w.name(x, 64, z) == 'hogwarts_saga:owl_stand' and w.get(x, 65, z) in ('', 'air'): put(w, x, 65, z, 'perched_owl', 'north', 2)
    # strings of light across the street
    for x in (-43, -30, -17, -4, 9, 22, 35, 48):
        c = 300 + bend(x); n = 0
        for z in range(c - 3, c + 4):
            k = abs(z - c); y = 72 if k == 3 else 71
            if w.get(x, y, z) in ('', 'air'): put(w, x, y, z, 'pine_garland', 'south' if z < c else 'north', k); n += 1


def gable_top(f, W, D, y, roof, wall, rise=7):
    """Steep gable towards the street over a wall top at y, one block of eaves all round."""
    for k in range(rise):
        a, b = k - 1, W - k
        if a > b: break
        for v in range(-1, D + 1):
            f.set(a, y + k, v, f'{roof}_stairs[facing=@R]') if a < b else f.set(a, y + k, v, FULL[roof]); f.set(b, y + k, v, f'{roof}_stairs[facing=@L]') if a < b else None
            if 0 <= v < D and v in (0, D - 1):
                for u in range(a + 1, b): f.set(u, y + k, v, wall(u, k))
    return y + rise


def old_shops(w):
    """Our faces for the three shops that come from Four Houses: bow window, board, sign and roof in front of their own walls."""
    # Ollivander: narrow, black, peeling; one wand on a faded cushion
    f = w.frame(20, 294 + bend(24), 'south'); W = 12
    dark = lambda u, y: 'dark_oak_log[axis=y]' if u in (0, 4, 7, 11) else 'spruce_planks' if (u * 7 + y * 5) % 11 == 0 else 'dark_oak_planks'
    f.fill(-1, 12, -2, W, 22, 12, 'air')
    for u in range(W):
        f.fill(u, 0, -1, u, 12, -1, 'air')
        for y in range(12):
            if u in (5, 6) and y < 3: continue
            f.set(u, y, 0, dark(u, y) if y not in (5, 11) else 'dark_oak_log[axis=x]')
    f.fill(5, 0, 0, 5, 2, 0, 'dark_oak_planks'); f.set(5, 1, 0, 'dark_oak_log[axis=y]'); f.set(6, 2, 0, 'dark_oak_planks')
    for v in range(0, 11):
        for u in (0, W - 1):
            for y in range(12):
                if f.get(u, y, v).split('[')[0] in ('end_stone_bricks', 'tuff_bricks', 'cracked_stone_bricks', 'stone_bricks'): f.set(u, y, v, 'cobbled_deepslate' if (v * 3 + y * 5) % 7 == 0 else 'deepslate_bricks')
    f.fill(0, 11, 0, W - 1, 11, 11, 'dark_oak_planks'); bow(f, 9, 0); f.put(9, 1, 1, 'wand_cushion'); f.fill(8, 3, 0, 10, 3, 0, 'dark_oak_planks')
    for u in (2, 9): window(f, u - (u > 5), 7, 0, 2, 2, 'dark_oak')
    board(f, 5, 'ollivander'); gable_top(f, W, 11, 12, 'deepslate_tile', lambda u, k: dark(u, k + 1)); f.set(5, 14, 0, 'glass_pane'); f.set(6, 14, 0, 'glass_pane'); lit(f, 6, 10, 2)
    chimney_stack(f, 9, 7, 13, 19, False); f.set(3, 2, -1, 'wall_torch[facing=@F]') if 0 else None
    # scrolls and brooms: their half-timbered fronts stay, now with glass that stands out, goods, boards and signs
    for x, name, sign_, goods, f in ((33, 'scrolls', 'quill', (('open_book', 'parchment', 'book_pile'), ('parchment', 'sugar_quills', 'open_book')), w.frame(33, 295 + bend(37), 'south')), (60, 'brooms', 'brooms', ((None, None, None), ('sweet_table:1', None, None)), w.frame(61, 295, 'west'))):
        for u, g in zip((2, 8), goods): f.fill(u - 1, 0, -1, u + 1, 3, -1, 'air'); bow(f, u, 0, g)
        f.fill(3, 4, -1, 7, 4, -1, 'air'); board(f, 5, name); hang(f, 9, sign_, 7, -1)
        if name == 'brooms':
            for u in (1, 2, 3, 7, 8, 9): f.put(u, 0, 1, 'broom_rack', 0)
            for x_ in range(58, 78):                                            # its patchwork of three stones becomes one wall
                for z_ in range(284, 310):
                    for y_ in range(64, 80):
                        n_ = w.get(x_, y_, z_); m_ = {'smooth_stone': 'tuff_bricks', 'polished_tuff': 'tuff_bricks', 'tuff': 'polished_tuff' if (x_ + z_ + y_ * 2) % 3 else 'tuff_bricks'}.get(n_)
                        if m_: w.set(x_, y_, z_, m_)
            f.set(5, 5, -1, 'air'); f.put(5, 6, -1, 'mounted_broom')
        for u in (2, 8): lit(f, u, 3, 2)


def build(w, land, scr):
    inn(w); post(w); zonko(w); honeydukes(w); gladrags(w); hogs_head(w)
    f = w.frame(-26, 295 + bend(-21), 'south'); shell(f, 11, 11, 'tea', 'puddifoot', 'teapot', 2, ('sweet_table:2', 'tea_set', 'flower_vase', 'flower_vase', 'tea_set', 'sweet_table:1'), 'back at five')
    f = w.frame(-6, 304 + bend(0), 'north'); shell(f, 13, 12, 'cream', 'scrivenshaft', 'quill', 0, ('sugar_quills', 'open_book', 'parchment', 'parchment', 'book_pile', 'sugar_quills', 'quill_shelf:0', 'quill_shelf:1'), 'gone for ink', ridge='u')
    f = w.frame(45, 295 + bend(50), 'south'); shell(f, 11, 12, 'grey', 'dervish', 'gear', 1, ('globe', 'silver_instrument', 'telescope', 'orrery', 'dark_detector', 'scales', 'bar_shelf:1'), 'out on repairs')
    npc = {}
    npc['wand'] = paste_fh(w, 'wand_shop', 20, 284 + bend(24), 63, 'south', scr); npc['spell'] = paste_fh(w, 'spell_shop', 33, 284 + bend(37), 63, 'south', scr)
    npc['gringotts'] = paste_fh(w, 'gringotts', 40, 304, 63, 'north', scr); npc['broom'] = paste_fh(w, 'broom_shop', 60, 295, 63, 'west', scr)
    old_shops(w); gringotts_vault(w)
    cottage(w, -60, 294, 'south', 'cream', 10, 9); cottage(w, -43, 304, 'north', 'brown', 9, 10, ridge='u'); cottage(w, -32, 304, 'north', 'oak', 10, 9)
    for x, z, st, wd in ((-8, 330, 'brown', 9), (18, 334, 'grey', 8), (-34, 332, 'cream', 9), (34, 326, 'oak', 9), (-34, 262, 'oak', 9), (-58, 272, 'brown', 8), (34, 268, 'cream', 9)):
        y = max(land.h[z + dz - Z0, x + dx - X0] for dx in (0, wd - 1) for dz in (0, 8)) + 1 + (x * 3 + z) % 3
        for dx in range(-1, wd + 1):
            for dz in range(-1, 10):
                h = land.h[z + dz - Z0, x + dx - X0]
                w.fill((x + dx, max(h, 63), z + dz), (x + dx, y - 1, z + dz), 'cobblestone' if 0 <= dx < wd and 0 <= dz < 9 else 'grass_block' if y < 66 else 'mossy_cobblestone')
        f = w.frame(x, z if z > 300 else z + 8, 'north' if z > 300 else 'south', y); house(f, wd, 9, st, h1=4, h2=3, snow=.4, chimney=(wd - 2, 7)); s = TIMBER[st]['wood']
        window(f, 1, 1, 0, 2, 2, s); f.set(wd // 2, 0, 0, TIMBER[st]['post'] + '[axis=y]'); f.set(wd // 2, 1, 0, TIMBER[st]['post'] + '[axis=y]'); f.fill(1, 0, 2, wd - 2, 3, 2, 'spruce_planks'); lit(f, 2, 3, 1); eaves(f, wd, 4, x)
    street(w, land)
    return npc
