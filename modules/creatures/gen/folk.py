"""What a member of the school is made of: folk() puts body, clothes and hair together out of figure.py. Both files are copies of the kit for the people of the story (module story/gen), so that this module builds alone; see NOTES.md."""
from figure import *

def start(name, skin, hair, H, head, scale=1., tex=(128, 128), eye='5A6E7A', mats=None, **k):
    m = Fig(name, common(skin, hair, eye, (H - head[1], head[1], head[2]), **k), tex, scale); m.mats |= mats or {}; return m
GOLD = dict(gold=solid('D8B04A', .1, k=.2))
def uniform(house, second, jumper='5A5C66', robe='2E2E3A', seed=3):
    """house: colour, second: metal colour of the house."""
    return GOLD | dict(top=cloth(jumper, pat='knit'), jumper=cloth(jumper, second, 0, pat='knit'), robe=cloth(robe, seed=seed), robehem=cloth(robe, seed=seed + 1), lining=cloth(house), trim=cloth(second), tie=cloth(house, pat='rings', second=second), pleat=cloth('3A3C46'), scarf=cloth(house, pat='rings', second=second), fringe=cloth(second), legs=cloth('34363F'), shoe=solid('221A16', .06), leather=solid('7A5434', k=.18), paper=solid('E6DAB8', .1))
HOUSES = dict(g=('8E2028', 'E0B040'), s=('1F6A44', 'C3C9CF'), r=('27407E', 'B8864A'), h=('D8A828', '2A2622'))
def satchel(m, side=1, mat='leather', low=0.):
    y = m.y; X = (y['hips'] / 2 + 1.4) * side; b = m.bone('satchel', 'body', (X, y['wy'], 0)); m.mid(b, (X, y['hip'] - 1.8 - low, .4), (2.2, 4.8, 5.6), mat); m.mid(b, (X + .4 * side, y['hip'] - .6 - low, .4), (2, 2.4, 5.9), mat); m.mid(b, (X + 1.5 * side, y['hip'] - 2 - low, .4), (.4, 1, 1), 'gold'); m.hang(b, 3, 90 * -side, .4); r = y['sh'] - y['wy']
    for z in (-1, 1): m.limb('chest', (X * .9, y['wy'] - 1.2, z * (y['D'] / 2 + .55)), (-y['W'] * .3 * side, y['sh'] + .3, z * (y['D'] / 2 + .4)), (1.1, .5), (1.1, .5), mat, 1)
BUILDS = dict(   # shoulders, depth, waist, hips, arm, leg, belly, bust, hunch, head width
    slim=dict(W=6.8, D=3.6, waist=5.2, hips=5.6, armw=2.15, legw=2.3), plain=dict(W=7.6, D=4.1, waist=6.2, hips=6.4, armw=2.45, legw=2.6), broad=dict(W=9.6, D=4.9, waist=7.6, hips=7., armw=3., legw=3., slope=10), stout=dict(W=9, D=5.8, waist=9.2, hips=8.8, armw=2.9, legw=3., belly=2.4, neck=.4, slope=18),
    curvy=dict(W=7.4, D=4.2, waist=5.4, hips=7.4, armw=2.3, legw=2.6, bust=1.5), matron=dict(W=8.8, D=5.4, waist=8.2, hips=9.2, armw=2.8, legw=2.9, bust=2., belly=1., neck=.5), frail=dict(W=6.8, D=3.7, waist=5.6, hips=6, armw=2.1, legw=2.2, hunch=16, slope=20), child=dict(W=6.2, D=3.5, waist=5.4, hips=5.4, armw=2.1, legw=2.2, neck=.8))
def folk(name, l, H=29, build='plain', wear='robe', head=None, nose='plain', cut=None, prop=None, face=None, old=0., scale=1., house=None, tex=(256, 128), blush=.35, dark=0., hold=None):
    """Somebody out of the look table: body, clothes, hair and one thing of their own."""
    B = dict(BUILDS[build]); wear == 'school' and B.update(belly=0, bust=0.); head = head or (6.3, 6.9, 6.3); R, T, A = l['robe'], l['trim'], l['accent']; hair = l['hair']; eye = l.get('eyes') or mix(mix(hair, '4A6A7A', .5), '8AA0AA', .2)
    M = GOLD | dict(top=cloth(R), robe=cloth(R, pat='patch' if l.get('patches') else 'stars' if l.get('stars') else None, second=mix(R, T, .6)), coat=cloth(R), hem=cloth(R, T, 1.3), robehem=cloth(R, T, 1.), lining=cloth(mix(T, '000000', .25)), trim=cloth(T), vest=cloth(mix(T, R, .35), pat='pin', second=A), apron=cloth(l.get('apron') or 'E8DCC0', k=.07), aphem=cloth(l.get('apron') or 'E8DCC0', mix(l.get('apron') or 'E8DCC0', '000000', .16), 1), tie=cloth(A), hair=strand(hair, mix(hair, 'FFFFFF', .22), .2), beard=strand(l.get('beard') or hair), scarf=cloth(l.get('scarf') or A, pat='rings', second=mix(T, 'FFFFFF', .3)), fringe=cloth(mix(T, 'FFFFFF', .3)), legs=cloth(mix(R, '1c1c22', .7)), shoe=solid('3A2A1E', .02, k=.18), cloak=cloth(l.get('cloak') or R), clhem=cloth(l.get('cloak') or R, T, .9), tape=solid('F4E2BC', .15), hat=cloth(mix(R, '000000', .2)), band=cloth(T), iron=solid('3A3A40', k=.16), feather=strand('B8A07A', 'E8DCC0', .4), accent=cloth(A), jar=solid('B4C8C0', .1), ribbon=cloth(A))
    if house: M |= uniform(*HOUSES[house]) | dict(hair=M['hair'], ribbon=cloth(HOUSES[house][0]))
    m = start(name, l['skin'], hair, H, head, scale, tex, eye, M, old=old, blush=blush, dark=dark, scar=bool(l.get('scar'))); robe = wear in ('robe', 'dress', 'apron', 'gown'); y = m.rig(H, head=head, sleeve='robe' if house else 'coat', low='top' if robe else 'legs', **B)
    f = dict(eye=1., lid=.22, brow=(.85, 4, .25), jaw=.74, mouth=(.36, 10)); f |= face or {}; m.face(nose, **f)
    if wear == 'school': m.school(skirt=bool(l.get('skirt')))
    elif wear == 'coat':
        m.front(y['waist'] * .7, 'vest', out=.25 + y['belly'] * .85); m.front(1.9, 'shirt', y['sh'] - 2.4, out=.4 + y['belly'] * .3); m.tie('tie', 2.6); m.box('chest', (-y['W'] * .52, y['wy'] - .5, y['D'] * .12), (y['W'] * 1.04, y['sh'] - y['wy'], y['D'] * .5), 'coat'); [m.box('chest', (y['W'] * .43 * s - 1, y['wy'] - .5, -y['D'] / 2 - .4 - y['belly'] * .3), (2, y['sh'] - y['wy'] - .8, y['D'] * .9 + y['belly'] * .3), 'coat') for _, s in S]; m.robe(flare=2.2, n=9, l1=.5, low=7, open_=32, lining='lining', hem='robehem'); m.collar(1.5, 'coat', 2.); m.buttons(3, 'gold', z=-y['D'] / 2 - .3); m.cuff('trim', .8, 1.08)
    elif wear == 'jacket': m.front(3, 'shirt', out=.3); m.lapels('coat', 1.7, 2.1, .9); m.collar(1.5, 'trim', 1.8); m.belt('leather', 1, 'gold'); m.drape('body', 'jersey', y['wy'] + .3, y['waist'] / 2, y['D'] / 2, [40 * i for i in range(9)], y['waist'] * .42, [3.4], 9, ['hem'], .6, 0, .5); m.cuff('trim', .9, 1.08)
    elif wear == 'jersey': m.mid('chest', (0, y['sh'] - 4.4, 0), (y['W'] + .3, 1.6, y['D'] + .5), 'trim'); m.belt('leather', 1.1, 'gold'); m.robe(flare=3.4, n=8, l1=.5, low=y['hip'] * .6, open_=44, lining='lining', gain=1.4); m.cuff('leather', 3, 1.12); [m.mid('shin' + q, (y['hips'] * .25 * s, 4.4, -.6), (y['legw'] * 1.02, 5, y['legw'] * 1.12), 'leather') for q, s in S]; m.collar(1.4, 'trim', 1.4)
    elif wear == 'gown': m.robe(flare=2.4, n=10, l1=.45, low=1.6); m.collar(1.2, 'trim', 1.); m.buttons(4, 'gold', s=.5); m.cuff('trim', .8, 1.1)
    else:
        m.robe(flare=2.6 + (.8 if build in ('curvy', 'matron') else 0), n=11, l1=.45, lining='lining'); m.collar(1.5, 'trim', 1.2, high=.8 if l.get('collar') else 0); m.belt('leather' if wear != 'dress' else 'trim', 1.1, 'gold'); wear == 'robe' and m.buttons(4, 'gold', s=.6); m.cuff('trim', 1., 1.1)
        if wear == 'apron': z = y['D'] / 2 + y['belly'] * .85 + y['bust'] if 'bust' in y else y['D'] / 2; m.front(y['waist'] * .74, 'apron', y['wy'] + .2, y['sh'] - 2.2, out=.7 + y['belly'] * .9 + B.get('bust', 0) * .9, t=.5); m.drape('skirt', 'apron', y['wy'] + .9, y['waist'] * .3, y['D'] * .5 + y['belly'] * .7 + .5, (-30, 0, 30), y['waist'] * .46, [y['hip'] * .42, y['hip'] * .38], 14, ['apron', 'aphem'], .5, 0, 1, 0, .16)
    if l.get('cloak'): m.cape((8, 8, 8), n=6, arc=160, flare=5, hem='clhem', lining='lining')
    if l.get('beard') is not None and l['beard']: m.beard((2.6, 2.), (5, 4, 1.8), (2., 1.6, 1), whisk=1.) if l.get('long_beard') is None else m.beard((4, 4, 3), (5.6, 5, 3.6, 1.4), whisk=1.)
    if l.get('scarf') and not l.get('noscarf'): m.scarf('scarf', 8)
    if l.get('satchel'): satchel(m)
    if l.get('plaster'): m.mid('head', (1.7, y['c'] + 2.6, -y['d'] / 2 - .5), (2, .9, .3), 'tape', (0, 0, 24))
    if l.get('earrings'): [m.mid('head', ((y['w'] / 2 + .5) * s, y['c'] + 2, -.2), (.6, 1.3, .6), 'gold') for _, s in S]
    if l.get('feathers'): m.drape('chest', 'plume', y['sh'] + .4, y['W'] * .42, 2, [36 * i + 18 for i in range(10)], 2.2, [3.4], 52, ['feather'], .5, 3, .2)
    m.hairdo(cut or l['cut'], 'ribbon' if house or wear == 'dress' else 'trim')
    if l.get('glasses'): m.glasses('round', 'dark' if l['glasses'] == 1 else 'metal', r=1.25)
    if l.get('hat') == 'cap': m.mid('head', (0, y['H'] + .6, .1), (y['w'] + 1.6, 1.6, y['d'] + 1.6), 'band'); m.mid('head', (0, y['H'] + 2, .3), (y['w'] + 2.4, 1.7, y['d'] + 2.4), 'hat', (-4, 0, 0)); m.mid('head', (0, y['H'] + .1, -y['d'] / 2 - 1.5), (y['w'] * .9, .5, 2.8), 'dark', (14, 0, 0)); m.mid('head', (0, y['H'] + 1.6, -y['d'] / 2 - 1.1), (1.4, 1.4, .5), 'gold'); m.meta['tall'] = y['H'] + 3
    elif l.get('hat') == 'witch': m.hat(brim=2.8, tall=11, bend=(1.4, 3), n=6, droop=8)
    H_ = dict(arm_r=(2, 0, 5), fore_r=(-14, 0, 0), arm_l=(2, 0, -5), fore_l=(-14, 0, 0))
    m.pose(**(H_ | (hold or {}))); return m

# ================================================================ what only this module needs
def settle(m, hold):
    """The story's renderer holds the arms and shuts the lids while it draws; ours plays animations only, so the rest pose is built in. The lids go to m.lid for kit.blink."""
    lid = m.meta['lid']; m.lid = {}
    for b, r in hold.items():
        if b.startswith('fing'): m.bones[b]['rotation'] = [0, 0, -r * (-1 if b.endswith('r') else 1)]
        else: m.bones[b]['rotation'] = [round(p + q, 2) for p, q in zip(m.bones[b]['rotation'], r)]
    for q in ('_r', '_l'):
        k = m.bones['lid' + q]['cubes'][0]; t = k['origin'][1] + k['size'][1]; k['size'][1] = round(k['size'][1] * lid, 3); k['origin'][1] = round(t - k['size'][1], 3); k['uv'] = {f: ({'uv': v['uv'], 'uv_size': [v['uv_size'][0], k['size'][1]]} if f in ('north', 'south', 'east', 'west') else v) for f, v in k['uv'].items()}; m.lid['lid' + q] = (1, round(1 / lid, 2), 1)
def misty(m, tones, top, hem, a0=.72, a1=.10, glow=.12):
    """The same person out of mist: every colour keeps only its lightness, and the body thins out from the head (a0) to the hem (a1). Eyes and the names in `bright` stay clear and shine a little."""
    out = {}
    for k, v in m.mats.items():
        if v is None: continue
        bright = k in ('white', 'iris', 'pupil', 'shine', 'rim', 'lens')
        def f(c, v=v, bright=bright, k=k):
            r = v.f(c); r = r if isinstance(r, tuple) else (r,); pick = np.broadcast_to(np.asarray(r[2] if len(r) > 2 else 0), c.u.shape).astype(int); L = np.array([float(x.mean()) / 255 for x in v.ramps]); val = np.broadcast_to(np.asarray(r[0], float), c.u.shape)
            t = np.clip((c.P[:, 1] - hem) / (top - hem), 0, 1); al = a1 + (a0 - a1) * t ** .8 + (.2 if bright else 0) + .05 * (noise(c.P, 4, 9) - .5); cut = np.broadcast_to(np.asarray(r[1] if len(r) > 1 else 1, float), c.u.shape)
            return val * .8 + (L[pick] - .46) * .95 + .02 - (.5 if k in ('pupil', 'mouth', 'brow', 'scar') else 0), np.where(cut > .5, np.clip(al, .03, .95), 0)
        out[k] = Mat(tones, f, glow=.55 if bright and k != 'pupil' else glow, ao=v.ao * .8, light=v.light, soft=True)
    m.mats = out; return m
