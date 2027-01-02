"""The five ghosts of the castle and Peeves, on the kit for people (figure.py, folk.py). Ghosts are mist: colours keep only their lightness, the body thins out towards a wisp where feet would be. The story borrows these models."""
from kit import *
import figure, folk
from figure import cloth, solid, strand
F = figure
TONES = '1c2740 324562 566b86 7288a4 91a8c1 b1c5d9 d0dfed eaf3fb ffffff'
Z = lambda *k: rot({t: v for t, v in k})

def bare(m, *bones):
    """Takes the boxes off these bones; the bones stay."""
    for b in bones: gone = [id(c) for c in m.bones[b]['cubes']]; m.bones[b]['cubes'] = []; m.jobs = [j for j in m.jobs if id(j[1]) not in gone]
def wisp(m, y0, rx, rz, low=-1., flare=2.6, n=12, mats=('robe', 'robe', 'hem', 'mist'), back=.9, name='skirt', w=1.32, z0=0.):
    """A closed skirt of overlapping panels in four links: it opens, draws together again and trails off to the back."""
    b = m.bones.get('skirt') and 'skirt' or m.bone('skirt', 'body', (0, m.y['hip'], 0)); L = y0 - low; seg = (L * .3, L * .27, L * .25, L * .26); chains = []
    for i in range(n):
        a = 360 * i / n; r = math.radians(a); px, pz = -rx * math.sin(r), z0 - rz * math.cos(r); p, at = b, y0; per = TAU * (rx + rz + flare * 1.4) / 2 / n * w; ln = math.degrees(math.atan2(flare, L * .57)); hind = (1 - math.cos(r)) / 2
        for k, l in enumerate(seg):
            l *= 1 + .16 * ((i * 5 % 3) - 1) * (k == 3); q = m.bone(f'{name}{i}' + 'bcd'[k - 1] * (k > 0), p, (px, at, pz), (-ln, a, 0) if k == 0 else ((ln * .75, ln * 1.7, -ln * .3)[k - 1], 0, 0)); ww = per * (.86, 1.12, .92, .5)[k]; o = .22 * (i % 2)
            m.box(q, (px - ww / 2, at - l, pz - .5 - o), (ww, l + .7, 1.), mats[k]); p, at = q, at - l; chains.append((q, i, k, hind))
    return chains
def chain(m, bone, a, b, n, s=1.5, mat='iron'):
    """Real links, each a small frame, turned a quarter against the next."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / n; L = np.linalg.norm(d) * 1.3; rx = math.degrees(math.atan2(math.hypot(d[0], d[2]), d[1])); ry = math.degrees(math.atan2(d[0], d[2]))
    for i in range(n):
        c = a + d * (i + .5); t = 90 * (i % 2); w = s * .3; R = F.math and __import__('geo')._R(math.radians(rx), math.radians(ry), 0)
        for off, sz in (((s / 2 - w / 2, 0, 0), (w, L, w)), ((-s / 2 + w / 2, 0, 0), (w, L, w)), ((0, L / 2 - w / 2, 0), (s, w, w)), ((0, -L / 2 + w / 2, 0), (s, w, w))):
            o = np.array(off); o = o if not t else np.array((0, o[1], o[0])); z = sz if not t else (sz[2], sz[1], sz[0]); m.mid(bone, c + R @ o, z, mat, (-rx, ry, 0))
def ruff(m, bone, y, r0, r1, n=18, mat='ruff', t=1.5, tilt=0.):
    """Starched folds: narrow leaves round the neck, every second one lower."""
    for i in range(n): a = 360 * i / n; k = (i % 2) * 2 - 1; w = TAU * r1 / n * 1.25; m.box(bone, (-w / 2, y - t / 2 + k * .36, -r1), (w, t * .5, r1 - r0), mat, (tilt, a, 22 * k), (0, y, 0))
def sway(bones, L, a, x=0., lag=.75, side=0., n=6, m=None):
    """Every link follows the one above it a little later."""
    out = {}
    for q, i, k, h in bones:
        r = math.radians(m.bones[bones[i * 4][0]]['rotation'][1]); back = x * (.5, 1.1, 1.2, .8)[k]
        out[q] = rot(wave(n, L, lambda p, i=i, k=k: ((a * (.4 + .4 * k)) * math.sin(p - k * lag - i * .52) + back * math.cos(r), 0, back * math.sin(r) + side * math.cos(p - k * lag))))
    return out
def stream(m, L, a, x=0., n=6):
    """Hair, plaits, scarves and ends: everything the kit marked as soft, except the skirt. x: degrees every link is blown to the back."""
    out = {}; soft = {s[0] for s in m.soft}
    for j, (b, kind, *_r) in enumerate(m.soft):
        if b.startswith('skirt') or b not in m.bones: continue
        k = _r[2] if len(_r) > 2 else 0; yaw, p = 0., b
        while p in soft: yaw += m.bones[p]['rotation'][1]; p = m.bones[p]['parent']
        r = math.radians(yaw); w = x if m.bones[b]['pivot'][2] > -1 or kind == 2 or b.startswith('weed') else x * .3
        out[b] = rot(wave(n, L, lambda p, j=j, k=k: ((a * (.5 + .4 * k)) * math.sin(p - k * .8 - j * .4) + w * math.cos(r), 0, a * .3 * math.cos(p - j * .5) + w * math.sin(r))))
    return out

def spirit(who):
    f = dict(ruff=cloth('eef0f4', k=.05), stain=solid('1c1e26', -.06, k=.3), iron=solid('565c68', 0, k=.2), rim=solid('ffffff', .3), hem=cloth('9a9ea8'), mist=cloth('9a9ea8', torn=.35), rope=solid('c0b8a0', k=.3)); T = (256, 128); arms = dict(arm_r=(2, 0, 5), arm_l=(2, 0, -5), fore_r=(-14, 0, 0), fore_l=(-14, 0, 0)); H = 'head'; extra = {}
    def body(H_, head, col, build, hair, tex=T, eye='6A7A8A', **k): m = folk.start('ghost_' + who, 'D8D4D0', hair, H_, head, 1., tex, eye, f | dict(robe=cloth(col), hem=cloth(col, seed=5), mist=cloth(col, seed=6, torn=.4), top=cloth(col, seed=8)) | k.pop('mats', {}), **k); B = dict(folk.BUILDS[build]); return m, B
    if who == 'nick':
        m, B = body(30, (6.2, 7.2, 6.2), '7c808c', 'slim', '8a8580', old=.4, mats=dict(slash=cloth('d4d8e0', k=.06), hat=cloth('4c505c'), band=cloth('d4d8e0'), plume=strand('f0f2f6', k=.26, step=1.3), cut=solid('2a2c38', 0, k=.3), cape=cloth('5a5e6a'))); B |= dict(neck=3.3, W=7.4, D=4.2); y = m.rig(30, head=(6.2, 7.2, 6.2), sleeve='robe', low='robe', **B); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l'); m.face('long', lid=.32, brow=(.9, 8, .5), jaw=.7, mouth=(.36, 10), cheek=.7)
        sh, c, D = y['sh'], y['c'], y['D']; ruff(m, 'chest', sh + .1, 1.8, 5.6, 20, t=1.6, tilt=-2); ruff(m, 'chest', sh + .8, 1.8, 4.4, 16, t=1.1, tilt=-2)
        m.mid('neck', (0, c - .5, .2), (3.5, .7, 3.4), 'cut'); m.mid('neck', (0, c - .15, .2), (2.7, .5, 2.6), 'rim'); [m.mid('neck', (x, c - .95 - .3 * (i % 2), -1.55), (.5, .9 + .5 * (i % 2), .4), 'cut') for i, x in enumerate((-1.1, -.4, .3, 1))]; m.mid(H, (0, c + .05, .2), (3, .35, 3), 'cut')
        for s in (-1, 1): m.mid('chest', (1.6 * s, y['wy'] + 4, -D / 2 - .25), (.8, 6.4, .5), 'slash', (0, 0, 8 * s)); m.mid('arm' + ('_l' if s > 0 else '_r'), (y['X'] * s, y['p'] - 1.2, 0), (4, 3.4, 4), 'slash', (0, 45, 6 * s)); m.mid('arm' + ('_l' if s > 0 else '_r'), (y['X'] * s, y['p'] - 1.2, 0), (4.2, 3, 3.4), 'robe', (0, 0, 8 * s))
        m.buttons(5, 'rim', s=.7); m.belt('hat', 1.1, 'rim'); m.drape('body', 'tab', y['wy'] + .3, y['waist'] / 2 + .3, D / 2 + .4, [30 * i for i in range(12)], 2.3, [3.2], 26, ['slash'], .6, 0, .3); m.cuff('ruff', 1.3, 1.36); b = m.bone('sword', 'body', (y['hips'] / 2 + .6, y['wy'], 0), (32, 0, 0)); X = y['hips'] / 2 + .8; m.mid(b, (X, y['wy'] - 5, 0), (.7, 12, 1), 'hat'); m.mid(b, (X, y['wy'] + 1.4, 0), (.9, .7, 3.4), 'rim'); m.mid(b, (X, y['wy'] + 2.9, 0), (.7, 2.6, .8), 'iron'); m.mid(b, (X, y['wy'] + 4.4, 0), (1.2, 1.2, 1.2), 'rim', (0, 45, 45))
        m.cap(.5, .5, .74, .14, part=.8); m.mane((3.4, 2.6), n=9, arc=230, w=2.2, lean=12, uneven=.2, bend=-16); [m.curls([(2.9 * s, c + 1.2, .8), (2.8 * s, c + .4, 2.4)], 2) for s in (-1, 1)]; m.mous(1., 'hair', 6); m.mid('jaw', (0, c - .1, -y['d'] / 2), (1.7, 1.6, 1), 'hair', (-8, 0, 0)); m.mid('jaw', (0, c - 1, -y['d'] / 2 - .1), (.9, 1, .8), 'hair', (-10, 0, 0))
        hy = y['H'] - .7; b = m.bone('hat', H, (0, hy, .2), (-6, 0, 8)); R = 6.4
        for i in range(8): a = 45 * i; w = 2 * R * math.tan(math.radians(22.5)) * .98; m.box(b, (-w / 2, hy - .3 + .06 * (i % 2), .2 - R), (w, .7, R - 1.6), 'hat', ((-8, -14, 4, 6, 2, 10, 16, 2)[i], a, 0), (0, hy, .2))
        [m.mid(b, (0, hy + 1.6, .3), (q, 3.4, q), 'hat', (0, a, 0)) for q, a in ((6.4, 0), (6.2, 45))]; [m.mid(b, (0, hy + 3.4, .4), (q, 1., q), 'hat', (0, a, 0)) for q, a in ((5, 0), (5, 45))]; [m.mid(b, (0, hy + .8, .3), (6.8, 1.1, 6.8), 'band', (0, a, 0)) for a in (0, 45)]; m.mid(b, (3.5, hy + 1.3, -.4), (.8, 1.7, 1.7), 'rim', (45, 0, 0))
        p, q = b, np.array((3.7, hy + 1.6, .4)); d = np.array((.42, .82, .38))      # the plume: three links that curl over to the back
        for k, (l, w0) in enumerate(((3.6, 3), (3.4, 3.4), (3, 2.4))):
            p = m.bone(f'plume{k}', p, q); e = q + d / np.linalg.norm(d) * l; m.limb(p, q, e, .5, .4, 'rim', 1)
            for t in (.15, .4, .65, .9): x = q + (e - q) * t; [m.mid(p, x + np.array((0, .1, w0 * .28 * s)), (.9, 1.3, w0 * .6), 'plume', (34 * s - 20 * k, 0, -16)) for s in (-1, 1)]
            m.hang(p, 2, 180, .5, k); q = e; d = d * (1, .35, 1.6) + np.array((.1, -.25 * k, .5))
        m.cape((6, 6), n=5, arc=120, flare=9, mat='cape', hem='cape', gain=.8); arms |= dict(arm_l=(-18, 0, -34), fore_l=(-46, 60, 0))
    elif who == 'baron':
        m, B = body(32, (5.8, 7.8, 6.2), '686c78', 'slim', 'b8bcc6', old=1., dark=.34, mats=dict(slash=cloth('c0c4ce', k=.06), coat=cloth('565a66'), trim=solid('c8ccd6', .1), wig=strand('d4d8e0', k=.3, step=1.2), wig2=strand('a4aab8', k=.3, step=1.2))); B |= dict(W=8.2, D=4.2, neck=1.6, armw=2.3, hunch=8); y = m.rig(32, head=(5.8, 7.8, 6.2), sleeve='coat', low='robe', top='coat', **B); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l'); m.face('hook', lid=.42, brow=(1.2, -16, -.1), jaw=.6, mouth=(.4, -22), cheek=1.5, chin=.5); sh, c, D = y['sh'], y['c'], y['D']; hd = y['d'] / 2
        [m.mid(H, (y['w'] * .36 * s, c + 2.2, -hd - .02), (1.5, 1.7, .3), 'stain', (0, 0, 14 * s)) for s in (-1, 1)]; [m.mid(H, (y['w'] * .235 * s, c + 3.9, -hd - .04), (2.4, 2.4, .1), 'iron') for s in (-1, 1)]
        m.cap(.7, .5, .7, .06, 'wig'); m.dome('wig', .9)
        ring = [(180 - 12 - 22.5 * i, 10.5 + 1.6 * math.sin(i * 1.3)) for i in range(-6, 7)]      # a full wig: ringlets, each turned a little further than the last
        for i, (a, l) in enumerate(ring):
            r = math.radians(a + 12 - 22.5 * 0); a = 180 + 21 * (i - 6); r = math.radians(a); px, pz = -(y['w'] / 2 + .9) * math.sin(r), .6 - (hd + .9) * math.cos(r); b = m.bone(f'ringlet{i}', H, (px, c + 6, pz), (-5, a, 0)); n = 7
            for k in range(n): q = (2.5, 2.6, 2.5, 2.4, 2.2, 1.9, 1.3)[k]; m.mid(b, (px, c + 6 - l * (k + .3) / n, pz), (q, l / n * .86, q * .8), 'wig' if k % 2 else 'wig2', (0, 38 * k, 12))
            m.hang(b, 3, a, .35)
        m.front(3, 'slash', y['wy'] - .4, sh - .6, out=.3); [m.mid('chest', (.35 * (-1) ** k, sh - 1.2 - 1.1 * k, -D / 2 - .7), (2.9 - .4 * k, 1.3, .9), 'slash', (-10, 0, 7 * (-1) ** k)) for k in range(4)]; m.lapels('trim', 1., 2.3, .9); m.collar(2, 'coat', 2.4, high=1.4); m.cuff('trim', 2., 1.3); m.belt('stain', 1.3, 'rim')
        for x, yy, w, h in ((-.6, 5.4, 2.6, 2.4), (.7, 3.8, 2.4, 3.8), (-1.2, 2.2, 1.6, 3.4), (1.9, 2, 1.1, 3.2), (.1, .9, 1.4, 2.8), (-2.3, 4, 1.2, 2)): m.mid('chest', (x, y['wy'] + yy, -D / 2 - .78 - .03 * h), (w, h, .3), 'stain', (0, 0, 9 * x))
        m.mid('fore_r', (y['X'] * -1 + .1, y['p'] - y['A'] * .6, -1.3), (1.5, 3, .5), 'stain'); m.mid('hand_r', (y['X'] * -1, y['p'] - y['A'] * .84, -.2), (1.5, 1.4, 2), 'stain')
        for s in (-1, 1): chain(m, 'chest', (4.4 * s, sh + .3, -D / 2 - .2), (-3.6 * s, y['wy'] - .4, -D / 2 - 1.3), 8, 1.4)
        for q, s in S: X, wr = y['X'] * s, y['p'] - y['A'] * .76; [m.mid('fore' + q, (X, wr, 0), (3.5, 1.3, 3.5), 'iron', (0, a, 0)) for a in (0, 45)]; b = m.bone('chain' + q, 'fore' + q, (X, wr - .6, 0)); chain(m, b, (X, wr - .7, .8), (X + .4 * s, wr - 11, 1.4), 7, 1.5); m.hang(b, 3, 0, 1)
        b = m.bone('chain_m', 'body', (0, y['hip'], -D / 2 - 2)); chain(m, b, (-2.6, y['wy'], -D / 2 - 1.6), (-3.8, 3, -D / 2 - 3.2), 6, 1.6); m.hang(b, 3, 0, 1); arms |= dict(arm_r=(-8, 0, 8), arm_l=(4, 0, -7), fore_r=(-26, 0, 0), fore_l=(-18, 0, 0)); extra = dict(head=(4, 0, 0))
    elif who == 'friar':
        m, B = body(26.6, (7.4, 7, 7), 'a8a49c', 'stout', '807a74', blush=.7, mats=dict(hood=cloth('98948c'), wood=solid('b0a890', .05, k=.3), froth=solid('ffffff', .3), rope=solid('dcd6c4', k=.35))); B |= dict(W=10, D=6.4, waist=11, hips=10.4, belly=3.4, neck=.2, armw=3.2); y = m.rig(26.6, head=(7.4, 7, 7), sleeve='robe', low='robe', top='robe', **B); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l'); m.face('bulb', lid=.2, brow=(1.1, 10, .5), jaw=.94, mouth=(.44, 24), cheek=1.9, wide=1.1); sh, c, D, w, d, T0 = y['sh'], y['c'], y['D'], y['w'], y['d'], y['H']
        m.mid('jaw', (0, c - .2, -.6), (6.4, 1.8, 5.6), 'skin'); m.mid('jaw', (0, c - 1, -.9), (4.6, 1.2, 4.6), 'skin'); m.dome('skin', 0)
        for i in range(16):                          # the ring of hair round a bald crown
            a = 22.5 * i; r = math.radians(a)
            if abs(((a + 180) % 360) - 180) > 40: m.mid(H, (-(w / 2 + .3) * math.sin(r), c + 4.7, -(d / 2 + .3) * math.cos(r) + .2), (2.1, 3.4, 1.6), 'hair', (10, a, 5 * (-1) ** i))
        [m.mid(H, ((-3 + 1.5 * i), T0 - 1.1, -d / 2 - .2), (1.5, 1.3, .8), 'hair', (-8, 0, 6 * (-1) ** i)) for i in range(5)]
        [m.mid('chest', (0, sh + .4, .6), (q, 1.8, q * .84), 'hood', (0, a, 0)) for q, a in ((9.4, 0), (8.6, 45))]; m.mid('chest', (0, sh + .4, D / 2 + .9), (7, 4, 2.6), 'hood', (18, 0, 0)); m.mid('chest', (0, sh - 2.2, D / 2 + 1.4), (4, 2.6, 1.6), 'hood', (30, 0, 0)); by = y['wy'] - .4
        for i in range(14): a = 360 * i / 14; r = math.radians(a); m.mid('chest', (-5.9 * math.sin(r), by + .35 * (i % 2), -1.2 - 5.4 * math.cos(r)), (3, 1, 1.1), 'rope', (0, a, 8))
        b = m.bone('cord', 'body', (-2.4, by, -6.6)); m.limb(b, (-2.4, by, -6.7), (-2.8, by - 7, -8), .9, .8, 'rope', 3); [m.mid(b, (-2.4 - .06 * k * 2, by - 2.4 * k, -6.8 - .42 * k), (1.7, 1.2, 1.7), 'rope', (0, 45, 0)) for k in (0, 1, 2, 3)]; m.hang(b, 3, 0, .8)
        m.bell(5, 2.3, 'robe', 'robe', 'hem'); g = m.bone('tankard', 'hold_r', m.palm('_r'), (84, 0, 0)); x, yy, z = m.palm('_r'); z0 = z - 2.6; yy += .4
        [m.mid(g, (x, yy + .2, z0), (q, 5, q), 'wood', (0, a, 0)) for q, a in ((3.6, 0), (3.6, 45))]; [m.mid(g, (x, yy + e, z0), (q, .7, q), 'iron', (0, a, 0)) for e in (-1.6, 1.8) for q, a in ((3.9, 0), (3.9, 45))]; m.mid(g, (x, yy + 3, z0), (3.4, 1.4, 3.2), 'froth', (0, 20, 0)); m.mid(g, (x + .8, yy + 3.8, z0 - .6), (1.6, 1.2, 1.6), 'froth', (0, 40, 10)); [m.mid(g, (x, yy + e, z0 + h), s, 'iron') for e, h, s in ((1.4, 2.5, (.8, .8, 1.8)), (-1, 2.5, (.8, .8, 1.8)), (.2, 3.3, (.8, 3.2, .8)))]
        arms |= dict(arm_r=(-36, 0, 6), fore_r=(-54, 16, 0), fing_r=40, arm_l=(-20, 0, -12), fore_l=(-58, 40, 0))
    elif who == 'grey_lady':
        m, B = body(29.6, (5.7, 6.9, 5.8), 'b4b8c4', 'slim', 'c4c4cc', mats=dict(veil=cloth('dce0e8', k=.07), trim=cloth('eef0f4', k=.05), hair=strand('b8bac4', 'eceef4', .3))); B |= dict(W=6.6, waist=4.8, hips=6, neck=1.7, armw=2., bust=1.1); y = m.rig(29.6, head=(5.7, 6.9, 5.8), sleeve='robe', low='robe', top='robe', **B); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l'); m.face('sharp', lid=.36, brow=(.55, 10, .5), jaw=.64, mouth=(.3, -4), cheek=.7, ears=0); sh, c, D, w = y['sh'], y['c'], y['D'], y['w']
        m.cap(.55, .62, .86, .13, part=0.); m.mane((6.4, 6, 5.4), n=13, arc=250, w=1.75, lean=5, uneven=.22, gain=.9, thick=1.2, bend=-2, grow=-.1); m.mane((5, 4.6), n=6, arc=160, w=1.7, lean=12, uneven=.3, thick=1.1, name='upper', y=y['H'] - .6, rx=w * .44, rz=w * .5)
        for s in (-1, 1): m.lock(m.bone(f'front{s}', H, (2.7 * s, c + 5, -2.6)), (2.8 * s, c + 5.2, -2.5), (3.5 * s, c - 6.5, -3.2), 1.5, .8, n=4); m.hang(f'front{s}', 2, 0, .5)
        for i in range(12):                          # the diadem: a band, five points and a stone
            a = 30 * i; r = math.radians(a); m.mid(H, (-(w / 2 + .8) * math.sin(r), y['H'] - .9 + .5 * math.cos(r), -(w / 2 + .8) * math.cos(r) + .1), (2, .7, .5), 'rim', (0, a, 0))
        for a, l in ((0, 3.4), (28, 2.4), (-28, 2.4), (54, 1.6), (-54, 1.6)): r = math.radians(a); m.mid(H, (-(w / 2 + .8) * math.sin(r), y['H'] - .4 + l / 2, -(w / 2 + .8) * math.cos(r) + .1), (.8, l, .5), 'rim', (-6, a, a * -.2))
        m.mid(H, (0, y['H'] + .6, -w / 2 - 1), (1.5, 1.5, .8), 'white', (0, 0, 45)); m.collar(1.5, 'trim', 1.4, high=.6); m.belt('trim', .8, None); m.mid('chest', (0, y['wy'] - .5, -D / 2 - .5), (1.1, 2, .4), 'trim', (0, 0, 45)); m.bell(9, 1.7, 'robe', 'veil', 'hem', back=4); m.mid('chest', (0, sh - 1.8, -D / 2 - .7), (.4, 2.4, .3), 'rim'); m.cape((8, 9, 9), n=5, arc=120, flare=5, mat='veil', hem='mist', gain=1.2); arms |= dict(arm_r=(-22, 16, 4), arm_l=(-22, -16, -4), fore_r=(-54, 24, 0), fore_l=(-54, -24, 0))
    else:
        m, B = body(25.4, (6.6, 7, 6.4), '5c606c', 'child', '6a6660', blush=.6, mats=folk.uniform('8a8e98', 'd0d4da', '8a8e98', '5c606c') | dict(hem=cloth('5c606c'), mist=cloth('5c606c', torn=.4), hair=strand('747078', k=.24), ribbon=cloth('e8eaee'), spot=solid('3a3c48'), rimd=solid('24262e', k=.1), lens=solid('eef2f8', .2))); B |= dict(W=6.8, waist=6.4, hips=6.6, hunch=12); y = m.rig(25.4, head=(6.6, 7, 6.4), sleeve='robe', low='robe', **B); bare(m, 'thigh_r', 'thigh_l', 'shin_r', 'shin_l'); m.face('snub', eye=1.2, lid=.4, brow=(.8, 22, .5), jaw=.8, mouth=(.32, -30), cheek=1.1, pout=.3); sh, c, w, d = y['sh'], y['c'], y['w'], y['d']
        m.school(open_=24, low=9, belt=False); bare_ = [n for n in m.order if n.startswith('skirt') and n != 'skirt']; [bare(m, n) for n in bare_]; m.soft = [s for s in m.soft if s[0] not in bare_]
        for n in bare_: del m.bones[n]; m.order.remove(n)
        m.cap(.6, .5, .66, .24, part=0.); x = m.glasses('round', 'rimd', r=1.75); m.glasses('round', 'rimd', r=1.5)
        for q, s in S:                               # low bunches, tied with ribbons that hang limp
            m.mid(H, ((w / 2 + 1.1) * s, c + 3.4, 1), (1.8, 1.8, 2), 'ribbon', (0, 0, 20 * s)); [m.mid(H, ((w / 2 + 1.7) * s, c + 3.6, 1 + 1.5 * k), (.7, 1.4, 1.7), 'ribbon', (24 * k, 0, 10 * s)) for k in (-1, 1)]; m.tail(((w / 2 + 1.5) * s, c + 3, 1), (3, 3.2, 2.8), (2.9, 3.2, 2.4, 1), name='bunch' + q, out=8, side=16 * s)
            [m.lock(H, ((w / 2 + 1.4) * s, c + 2.6, 1 + e), ((w / 2 + 2.6 + .3 * e) * s, c - 3.4 + abs(e), 1.4 + 1.6 * e), 1.5, .7, n=2) for e in (-.8, .8)]
        [m.mid(H, p, (.5, .5, .3), 'spot') for p in ((1.6, c + .9, -d / 2 - .1), (-2.1, c + 5.9, -d / 2 - .1), (-1.2, c + 1.2, -d / 2 - .1))]; arms |= dict(arm_r=(4, 0, 9), arm_l=(4, 0, -9), fore_r=(-20, 0, 0), fore_l=(-20, 0, 0)); extra = dict(head=(8, 0, 5))
    y = m.y; belly = y['belly']; k = {'nick': dict(flare=2.2, n=12), 'baron': dict(flare=2.8, n=13, mats=('coat', 'coat', 'hem', 'mist')), 'friar': dict(flare=2.2, n=15), 'grey_lady': dict(flare=4.2, n=13), 'myrtle': dict(flare=2.8, n=12)}[who]
    sk = wisp(m, y['wy'] + (.3 if who != 'friar' else -.2), y['waist'] / 2 + (.1 if belly else -.2), y['D'] / 2 + belly * .55 - .1, low=-1.5, z0=-belly * .4, **k)
    folk.settle(m, arms); folk.misty(m, TONES, y['H'] - 5, 0., .74, .10, .10); return m, sk, arms, extra
def ghost(who):
    m, sk, arms, extra = spirit(who); B = m.bones; hood = dict(extra); L = 5
    fl = lambda L, a=.9, up=2.: {'position': wave(8, L, lambda p: (0, up + a * math.sin(p), 0))}; talk = {t: (0 if i % 2 == 0 else (13, 7, 16, 9, 12, 6)[i // 2 % 6], 0, 0) for i, t in enumerate(np.linspace(0, 2.4, 13).round(3).tolist())}
    A = {'idle': anim(5, {**sway(sk, 5, 7, m=m), **stream(m, 5, 4), 'body': fl(5), 'head': rot(swing(2, 8, 2, L=5)), 'arm_r': rot(swing(2, 0, 2, L=5)), 'arm_l': rot(swing(-2, 0, -2, 1, L=5)), 'chest': {'scale': wave(6, 5, lambda p: (1 + .008 * math.sin(p), 1, 1 + .02 * math.sin(p)))}}, base=hood),
         'walk': anim(3, {**sway(sk, 3, 5, 13, m=m), **stream(m, 3, 5, 16), 'body': {'rotation': swing(2, 0, 1.5, L=3, mid=(15, 0, 0)), **fl(3, .8, 2.4)}, 'head': rot(swing(0, 5, 0, L=3, mid=(-11, 0, 0))), 'arm_r': rot(swing(3, 0, 2, L=3, mid=(14, 0, 4))), 'arm_l': rot(swing(-3, 0, -2, L=3, mid=(14, 0, -4)))}, base=hood),
         'speak': anim(2.4, {'head': Z((0, (0, 0, 0)), (.4, (-6, 6, 0, 'easeInOutSine')), (.9, (4, -4, 0, 'easeInOutSine')), (1.5, (-5, 0, 5, 'easeInOutSine')), (2.4, (0, 0, 0, 'easeInOutSine'))), 'jaw': rot(talk), 'brow_r': {'position': {0: (0, 0, 0), .4: (0, .5, 0), 1.1: (0, -.2, 0), 1.6: (0, .4, 0), 2.4: (0, 0, 0)}}, 'brow_l': {'position': {0: (0, 0, 0), .4: (0, .5, 0), 1.1: (0, -.2, 0), 1.6: (0, .4, 0), 2.4: (0, 0, 0)}}, **({'arm_l': Z((0, (0, 0, 0)), (.5, (-34, 0, -8, 'easeInOutSine')), (1.4, (-42, -10, -4)), (2.4, (0, 0, 0, 'easeInOutSine')))} if who in ('friar', 'baron') else {'arm_r': Z((0, (0, 0, 0)), (.5, (-46, 0, 10, 'easeInOutSine')), (1.4, (-58, 14, 4)), (2.4, (0, 0, 0, 'easeInOutSine')))})}, loop=False), 'blink': blink(m)}
    if who == 'nick':
        A['bow'] = anim(3.4, {'head': {'rotation': {0: (0, 0, 0), .5: (0, 0, 0), .9: (0, 0, 84), 1.4: (0, 0, 84), 2.4: (0, 0, 84), 2.9: (0, 0, 0, 'easeInOutSine'), 3.4: (0, 0, 0)}, 'position': {0: (0, 0, 0), .5: (0, 0, 0), .9: (3.4, .8, 0), 1.5: (4.4, -4, -6.5, 'easeInOutSine'), 2.2: (4.4, -4, -6.5), 2.9: (0, 0, 0, 'easeInOutSine'), 3.4: (0, 0, 0)}}, 'chest': Z((0, (0, 0, 0)), (1, (0, 0, 0)), (1.6, (30, 0, 0, 'easeInOutSine')), (2.2, (30, 0, 0)), (2.9, (0, 0, 0, 'easeInOutSine')), (3.4, (0, 0, 0))), 'arm_l': Z((0, (0, 0, 0)), (.8, (-120, 0, 10, 'easeOutCubic')), (1.5, (-66, -10, 16)), (2.2, (-66, -10, 16)), (3, (0, 0, 0)), (3.4, (0, 0, 0))), 'fore_l': Z((0, (0, 0, 0)), (.8, (10, -50, 0)), (2.2, (10, -50, 0)), (3, (0, 0, 0)), (3.4, (0, 0, 0))), 'arm_r': Z((0, (0, 0, 0)), (1, (0, 0, 0)), (1.6, (24, 0, 34, 'easeInOutSine')), (2.2, (24, 0, 34)), (3, (0, 0, 0)), (3.4, (0, 0, 0)))}, loop=False)
    if who == 'myrtle': A['sob'] = anim(2, {'arm_r': rot(still((-112, 22, 0))['rotation']), 'arm_l': rot(still((-112, -22, 0))['rotation']), 'fore_r': rot(still((-62, 0, 0))['rotation']), 'fore_l': rot(still((-62, 0, 0))['rotation']), 'chest': rot(wave(16, 2, lambda p: (12 + 3 * math.sin(6 * p), 0, 0))), 'head': rot(wave(16, 2, lambda p: (14 + 3 * math.sin(6 * p + 1), 0, 0))), 'jaw': rot(wave(16, 2, lambda p: (12 + 5 * math.sin(6 * p), 0, 0))), **shut(m)})
    return m, A, (2, 2.6, 1.1)

# ================================================================ Peeves
def balloon(m, b, c, k=1.):
    """A knotted water balloon, about five pixels wide; the thrown one is the item model of the same shape."""
    x, y, z = c; [m.mid(b, (x, y + dy * k, z), (w * k, h * k, w * k), mt, (0, a, 0)) for w, h, dy, a, mt in ((3.4, 5, 0, 0, 'rubber'), (4.8, 3.2, -.2, 0, 'rubber'), (4.4, 3.6, -.2, 45, 'rubber'), (4.9, .9, -.9, 22, 'rubber2'))]; m.mid(b, (x - 1.3 * k, y + .9 * k, z - 2.2 * k), (.9 * k, 1.3 * k, .5 * k), 'white'); m.mid(b, (x, y + 2.7 * k, z), (1 * k, .9 * k, 1 * k), 'rubber2'); m.mid(b, (x, y + 3.4 * k, z), (1.9 * k, .7 * k, 1.9 * k), 'rubber2', (8, 45, 10))
def peeves():
    checks = lambda c: np.where((np.floor(c.P[:, 0] / 1.6 + c.P[:, 2] / 1.6) + np.floor(c.P[:, 1] / 1.6)) % 2 == 0, .1, -.1)
    f = dict(coat=cloth('C8472E', 'F2C14E', .9), sleeve=cloth('E8A92E'), vest=Mat('4a2c70 5e3a8c 7a54aa 9672c4', lambda c: checks(c) * 1.6), top=cloth('5E3A8C'), breech=cloth('4A2C70', k=.06), sock=cloth('E8E0D0', pat='rings', second='C8472E'), glove=cloth('F2EEE4', k=.05), ruffle=cloth('F2C14E', k=.08), rufb=cloth('C8472E', k=.08), purple=cloth('5E3A8C'), gold=solid('F0BC3C', .1, k=.2), shoe=solid('D89A24', .04), sole=Mat('6a3a1c 8f5528 b87a44 d9a066', F.plain(.12), light=.3, ao=.3), bell=Mat('8a5a10 c98a1c f0bc3c ffe48a fff8d0', F.plain(.05), glow=.12), slit=solid('2a1808'), hair=strand('2E9A8E', k=.34, step=1.2), brow=strand('1E6A64', k=.1), rubber=solid('4A8CD8', .02, k=.1), rubber2=solid('F0BC3C', .02, k=.1), chalk=solid('F6F2E8', .1, k=.08), lip=solid('A02838'), maw=Mat('2a0810 4a101c', F.plain(), ao=0), red=solid('D8584A'), tongue=solid('E0707A'))
    m = folk.start('peeves', 'D8D0E4', '2E9A8E', 22.5, (7, 6.6, 6.6), 1., (256, 128), 'F0A828', f, blush=.9, lip='A02838'); y = m.rig(22.5, head=(7, 6.6, 6.6), hip=8.6, W=7, D=4.2, waist=5.6, hips=6.4, armw=2.3, legw=2.7, neck=.5, belly=.9, top='coat', low='breech', sleeve='sleeve', legs='breech', shoe='shoe', hand='glove'); H = 'head'; c, sh, D, w, d = y['sh'] + .5, y['sh'], y['D'], y['w'], y['d']; hd = d / 2
    m.face('sharp', eye=1.18, lid=.16, brow=(1.2, -18, .5), jaw=.86, mouth=(.6, 34), cheek=1.6, chin=.5, ears=1.5, wide=1.3)
    [m.mid(H, (w * .4 * s, c + 1.9, -hd - .3), (1.5, 1.5, .5), 'red', (0, 0, 45)) for _, s in S]; m.mid('jaw', (0, c + .7, -hd + 1.2), (2.4, .5, 2.2), 'tongue')
    for i in range(9):                                 # a wild mop under the cap, all round the back
        a = 58 + 30.5 * i; r = math.radians(a); p = np.array((-(w / 2 + .1) * math.sin(r), c + 4.6 - .8 * (i % 2), .3 - (hd + .1) * math.cos(r))); m.limb(H, p, p + np.array((-math.sin(r) * 2.4, -3 - .9 * (i % 3), -math.cos(r) * 2.4)), (2.6, 1.6), (1.1, .8), 'hair', 2)
    [m.limb(H, (x, c + 5.6, -hd - .1), (x * 1.5 + .4, c + 4.2, -hd - 1.3), (1.5, .9), (.8, .6), 'hair', 1) for x in (-2, -.4, 1.4)]
    ty = y['H'] - .5; [m.mid(H, (0, ty, .3), (q, 1.7, q), 'purple', (0, a, 0)) for q, a in ((7.5, 0), (6.9, 45))]; m.mid(H, (0, ty + 1.2, .4), (6, 1.4, 6), 'purple')
    for i in range(8): a = 45 * i + 22; r = math.radians(a); m.mid(H, (-3.9 * math.sin(r), ty - .8, .3 - 3.9 * math.cos(r)), (1.9, 1.5, .8), 'gold' if i % 2 else 'rufb', (0, a, 45))
    horns = []
    for i, (at, dirs, mt) in enumerate((((-2.4, ty + 1, .2), ((-.75, .75, 0), (-1, .1, .1), (-.5, -1, .1)), 'coat'), ((0, ty + 1.4, 1), ((0, .8, .5), (.1, .2, 1), (.1, -.9, .7)), 'gold'), ((2.4, ty + 1, .2), ((.75, .75, 0), (1, .1, .1), (.5, -1, .1)), 'purple'))):
        p, q = H, np.array(at, float)
        for k, dr in enumerate(dirs): b = m.bone(f'horn{i}' + 'bc'[k - 1] * (k > 0), p, q); e = q + np.array(dr) / np.linalg.norm(dr) * (3, 2.8, 2.2)[k]; t0, t1 = ((3.8, 3), (2.9, 2.2), (2.1, 1.2))[k]; m.limb(b, q, e, t0, t1, mt, 2, over=.9); horns.append((b, i, k)); p, q = b, e
        [m.mid(p, q + np.array((0, -.6, 0)), z, 'bell', (0, a, 0)) for z, a in (((1.8, 1.7, 1.8), 0), ((1.6, 1.5, 1.6), 45))]; m.mid(p, q + np.array((0, -1.3, 0)), (.5, .5, 1.95), 'slit')
    ruff(m, 'chest', sh + .5, 1.6, 5, 16, 'ruffle', 1.5); ruff(m, 'chest', sh - .2, 1.6, 4.3, 14, 'rufb', 1.3)
    m.front(3.4, 'vest', out=1.); m.buttons(3, 'bell', z=-D / 2 - 1.5, s=.9); m.lapels('ruffle', 1.2, 2.4, .8); m.belt('gold', 1., None); m.cuff('ruffle', 1.3, 1.45)
    [m.mid('chest', (1.9 * s, sh - 1.4, -D / 2 - 1.3), (2.6, 2, .9), 'purple', (0, 0, -16 * s)) for _, s in S]; m.mid('chest', (0, sh - 1.4, -D / 2 - 1.5), (1.2, 1.4, 1.1), 'gold'); tb = m.bone('tiebell', 'chest', (0, sh - 2, -D / 2 - 1.8)); [m.mid(tb, (0, sh - 3.2, -D / 2 - 1.9), (2.1, 2, 2.1), 'bell', (0, a, 0)) for a in (0, 45)]; m.mid(tb, (0, sh - 4, -D / 2 - 1.9), (.6, .6, 2.6), 'slit')
    tails = []
    for q, s in S:                                     # coat tails: two links each, long at the back, curling out at the ends
        for j, (a, l, wd) in enumerate(((150, 7.6, 3), (108, 5.6, 3))):
            r = math.radians(a) * s * -1; px, pz = -(y['waist'] / 2 + .3) * math.sin(r), -(D / 2 + .5) * math.cos(r); b = m.bone(f'tail{j}{q}', 'body', (px, y['wy'] + .3, pz), (-10, math.degrees(r), 0)); m.box(b, (px - wd / 2, y['wy'] + .3 - l * .55, pz - .5), (wd, l * .55, 1), 'coat'); e = y['wy'] + .3 - l * .5; b2 = m.bone(f'tail{j}b{q}', b, (px, e, pz), (-14, 0, 0)); m.box(b2, (px - wd * .62, e - l * .4, pz - .55), (wd * 1.24, l * .42, 1.1), 'coat'); m.mid(b2, (px, e - l * .5, pz), (wd * .7, wd * .7, .8), 'gold', (0, 0, 45)); m.mid(b2, (px, e - l * .4 - wd * .55, pz), (1.2, 1.2, 1.2), 'bell'); tails += [(b, 0, j, s, r), (b2, 1, j, s, r)]
        X = y['hips'] * .25 * s; [m.mid('shin' + q, (X, yy, 0), (2.9, .9, 2.9), 'sock' if yy < 4 else 'gold') for yy in (4.4, 3.2, 2.1)]; m.limb('shin' + q, (X, .9, -2.4), (X * 1.1, 2.6, -5), (1.9, 1.6), (1., .9), 'shoe', 2); m.mid('shin' + q, (X * 1.1, 3.1, -5.2), (1.3, 1.3, 1.3), 'bell')
    p = m.palm('_r'); b = m.bone('balloon', 'hold_r', p); balloon(m, b, p + np.array((0, -2.2, -.4)), .8); b = m.bone('chalk', 'hold_r', p); m.mid(b, p + np.array((0, 0, -1.6)), (1.8, 1.8, 6), 'chalk'); m.mid(b, p + np.array((.1, .1, -4.9)), (1.3, 1.3, .9), 'chalk', (12, 10, 0))
    folk.settle(m, dict(arm_r=(0, 0, 0), arm_l=(0, 0, 0), fore_r=(0, 0, 0), fore_l=(0, 0, 0)))
    L0 = {'balloon': {'scale': {0.: (0, 0, 0)}}, 'chalk': {'scale': {0.: (0, 0, 0)}}}
    def bits(L, x=0, a=12, n=8, cyc=1):
        o = {b: rot(wave(n, L, lambda p, i=i, k=k: (x * (.5 + .3 * k) + a * .6 * math.sin(p - k * .8 + i), 0, a * math.sin(p * 1 - k * .9 + i * 1.7)), cyc)) for b, i, k in horns}
        for b, k, j, s, r in tails: o[b] = rot(wave(n, L, lambda p, k=k, j=j, s=s, r=r: (x * math.cos(r) * (.9, .7)[k] + a * .7 * math.sin(p - k + j * .7 + s) - (10 if k else 0), 0, x * math.sin(r) * (.9, .7)[k]), cyc))
        o['tiebell'] = rot(swing(a * .6, 0, a * .8, L=L, cycles=cyc)); return o
    sit = {'thigh_r': (-78, 22, 0), 'thigh_l': (-68, -22, 0), 'shin_r': (98, 0, 0), 'shin_l': (84, 0, 0), 'arm_r': (-44, 26, 0), 'arm_l': (-36, -26, 0), 'fore_r': (-70, 20, 0), 'fore_l': (-74, -20, 0)}
    A = {'idle': anim(2.4, {**L0, **bits(2.4), 'body': {'rotation': swing(3, 0, 8, L=2.4), 'position': wave(8, 2.4, lambda p: (0, 3 + 1.4 * math.sin(2 * p), 0))}, 'head': rot({0: (0, -12, -8), .7: (6, 14, 14, 'easeInOutSine'), 1.5: (-6, 10, -16, 'easeInOutSine'), 2.4: (0, -12, -8, 'easeInOutSine')}), 'thigh_r': rot(swing(12, 0, 0, L=2.4)), 'thigh_l': rot(swing(-12, 0, 0, L=2.4)), 'shin_l': rot(swing(14, 0, 0, 1, L=2.4)), 'arm_r': rot(swing(8, 0, 5, L=2.4)), 'arm_l': rot(swing(-8, 0, -5, L=2.4)), 'jaw': rot(still((5, 0, 0))['rotation'])}, base=sit),
         'walk': anim(.8, {**L0, **bits(.8, 34, 10), 'body': {'rotation': swing(0, 0, 12, L=.8, mid=(38, 0, 0)), 'position': wave(8, .8, lambda p: (0, 3 + math.sin(2 * p), 0))}, 'head': rot(swing(0, 0, 10, L=.8, mid=(-32, 0, 0))), 'thigh_r': rot(swing(38, 0, 0, L=.8, mid=(8, 0, 0))), 'thigh_l': rot(swing(-38, 0, 0, L=.8, mid=(8, 0, 0))), 'shin_r': rot(swing(20, 0, 0, 1, L=.8, mid=(36, 0, 0))), 'shin_l': rot(swing(-20, 0, 0, 1, L=.8, mid=(36, 0, 0))), 'arm_r': rot(still((-152, 0, 22))['rotation']), 'arm_l': rot(still((-152, 0, -22))['rotation']), 'fore_r': rot(swing(14, 0, 0, L=.8, mid=(-14, 0, 0), cycles=2)), 'fore_l': rot(swing(-14, 0, 0, L=.8, mid=(-14, 0, 0), cycles=2)), 'jaw': rot(still((10, 0, 0))['rotation'])}),
         'throw': anim(1.1, {**{b: {'scale': {0: (0, 0, 0), .08: (1.15, 1.15, 1.15), .14: (1, 1, 1), .54: (1, 1, 1), .55: (0, 0, 0), 1.1: (0, 0, 0)}} for b in ('balloon', 'chalk')}, **bits(1.1, 0, 16), 'arm_r': Z((0, (-44, 26, 0)), (.14, (-70, 10, 0)), (.42, (-200, 0, 24, 'easeOutCubic')), (.55, (-84, 6, 0, 'easeInQuad')), (.7, (-20, 16, 0, 'easeOutQuad')), (1.1, (-44, 26, 0))), 'fore_r': Z((0, (-70, 20, 0)), (.14, (-60, 10, 0)), (.42, (-70, 0, 0)), (.55, (-6, 0, 0, 'easeInQuad')), (1.1, (-70, 20, 0))), 'arm_l': Z((0, (-36, -26, 0)), (.42, (-86, -10, 0, 'easeOutCubic')), (.6, (10, -20, 0)), (1.1, (-36, -26, 0))), 'head': Z((0, (0, 0, 0)), (.42, (-8, 0, 12)), (.55, (6, 0, -6)), (1.1, (0, 0, 0))), 'jaw': Z((0, (4, 0, 0)), (.45, (18, 0, 0)), (.6, (24, 0, 0)), (1.1, (5, 0, 0))), 'body': {'position': {0.: (0, 3, 0)}, 'rotation': {0: (0, 0, 0), .42: (-16, 24, 0, 'easeOutCubic'), .58: (20, -20, 0, 'easeInQuad'), 1.1: (0, 0, 0)}}, **{k: rot(still(sit[k])['rotation']) for k in ('thigh_r', 'thigh_l', 'shin_r', 'shin_l')}}, loop=False),
         'laugh': anim(1.6, {**L0, **bits(1.6, 0, 18, 16, 2), 'body': {'rotation': wave(16, 1.6, lambda p: (-24 * math.sin(p / 2) + 4 * math.sin(6 * p), 0, 8 * math.sin(2 * p))), 'position': wave(16, 1.6, lambda p: (0, 3.2 + .7 * math.sin(6 * p), 0))}, 'head': rot(wave(16, 1.6, lambda p: (14 * math.sin(p / 2) + 7 * math.sin(6 * p), 0, 9 * math.sin(2 * p)))), 'jaw': rot(wave(16, 1.6, lambda p: (20 + 9 * math.sin(6 * p), 0, 0))), 'arm_r': rot(wave(16, 1.6, lambda p: (-52 + 6 * math.sin(6 * p), 44, 0))), 'arm_l': rot(wave(16, 1.6, lambda p: (-96 + 10 * math.sin(6 * p), -6, 0))), 'fore_r': rot(still((-74, 50, 0))['rotation']), 'fore_l': rot(still((-14, 0, 0))['rotation']), 'thigh_r': rot(wave(16, 1.6, lambda p: (-70 + 34 * math.sin(4 * p), 14, 0))), 'thigh_l': rot(wave(16, 1.6, lambda p: (-70 - 34 * math.sin(4 * p), -14, 0))), 'shin_r': rot(wave(16, 1.6, lambda p: (56 - 34 * math.sin(4 * p + .8), 0, 0))), 'shin_l': rot(wave(16, 1.6, lambda p: (56 + 34 * math.sin(4 * p + .8), 0, 0)))}, loop=False),
         'mute': anim(1, {**L0, **bits(1, 0, 10), 'body': {'position': {0.: (0, 3, 0)}}, 'arm_r': rot(wave(8, 1, lambda p: (-104 + 12 * math.sin(2 * p), 38, 0))), 'arm_l': rot(wave(8, 1, lambda p: (-104 - 12 * math.sin(2 * p), -38, 0))), 'fore_r': rot(still((-74, 24, 0))['rotation']), 'fore_l': rot(still((-74, -24, 0))['rotation']), 'head': rot(wave(8, 1, lambda p: (0, 24 * math.sin(2 * p), 0))), 'brow_r': {'position': {0.: (0, .8, 0)}}, 'brow_l': {'position': {0.: (0, .8, 0)}}, 'thigh_r': rot(swing(24, 0, 0, L=1, cycles=2)), 'thigh_l': rot(swing(-24, 0, 0, L=1, cycles=2))}), 'blink': blink(m)}
    return m, A, (2, 2.2, .9)

WHO = ('nick', 'baron', 'friar', 'grey_lady', 'myrtle')
MODELS = {'ghost_' + w: (lambda w=w: ghost(w)) for w in WHO} | {'peeves': peeves}
SHOTS = {'ghost_' + w: [('idle', 0, 20, 4), ('idle', 1, 60, 4), ('walk', 1, 90, 4), ('idle', 0, 180, 5), ('bow' if w == 'nick' else 'sob' if w == 'myrtle' else 'speak', 1.8 if w == 'nick' else 1, 35, 4)] for w in WHO} | {'peeves': [('idle', 0, 20, 4), ('idle', .8, 160, 4), ('walk', .2, 60, 6), ('throw', .4, 30, 4), ('laugh', .5, 15, 4)]}
