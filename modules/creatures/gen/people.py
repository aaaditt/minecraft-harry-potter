"""How the students move and look; pupils.py builds the bodies."""
from kit import *

BLINK = {'lid' + q: {'position': {0: (0, 0, 0), 2.5: (0, 0, 0), 2.6: (0, -.9, -.02), 2.75: (0, 0, 0), 4: (0, 0, 0)}} for q, _ in S}
def walk(L, a=30, k=36, sk=True, up=.6):
    out = {'thigh_r': rot(swing(a, 0, 0, L=L)), 'thigh_l': rot(swing(-a, 0, 0, L=L)), 'shin_r': rot(wave(8, L, lambda p: (k * max(0, -math.cos(p)), 0, 0))), 'shin_l': rot(wave(8, L, lambda p: (k * max(0, math.cos(p)), 0, 0))), 'arm_r': rot(swing(-a * .8, 0, 0, L=L)), 'arm_l': rot(swing(a * .8, 0, 0, L=L)), 'fore_r': rot(still((-14, 0, 0))['rotation']), 'fore_l': rot(still((-14, 0, 0))['rotation']), 'chest': rot(swing(0, 5, 0, L=L, mid=(3, 0, 0))), 'body': {'position': wave(8, L, lambda p: (0, up * math.cos(2 * p) - up, 0))}}
    if sk: out |= {'skirt_r': rot(swing(a * .5, 0, 0, L=L, mid=(3, 0, 0))), 'skirt_l': rot(swing(-a * .5, 0, 0, L=L, mid=(3, 0, 0)))}
    return out
Z = lambda *k: rot({t: v for t, v in k})

# ---------- students: house, skin, hair colour and hair shape of the twelve; pupils.py builds them
LOOKS = [('g', 0, 1, 0), ('s', 1, 4, 1), ('r', 2, 0, 2), ('h', 0, 2, 3), ('g', 3, 4, 4), ('s', 0, 0, 5), ('r', 1, 5, 0), ('h', 2, 4, 1), ('g', 1, 3, 2), ('s', 3, 0, 3), ('r', 0, 2, 4), ('h', 3, 5, 5)]
def student_moves():
    """What students do; the bodies are in pupils.py."""
    b = {'arm_r': (0, 0, 4), 'arm_l': (0, 0, -4)}
    A = {'idle': anim(4, {**BLINK, 'chest': {'scale': wave(8, 4, lambda p: (1 + .008 * math.sin(p), 1, 1 + .02 * math.sin(p)))}, 'head': rot({0: (0, 0, 0), 1.4: (2, 13, 0, 'easeInOutSine'), 2.4: (0, 13, 3), 3.2: (0, -9, 0, 'easeInOutSine'), 4: (0, 0, 0)}), 'arm_r': rot(swing(2, 0, 2, L=4)), 'arm_l': rot(swing(-2, 0, -2, L=4)), 'ponytail': rot(swing(3, 0, 3, L=4))}, base=b),
         'walk': anim(.95, walk(.95) | {'ponytail': rot(swing(6, 0, 10, L=.95)), 'scarf': rot(swing(0, 0, 3, L=.95))}, base=b), 'run': anim(.55, walk(.55, 48, 80, True, 1) | {'chest': rot(still((14, 0, 0))['rotation']), 'ponytail': rot(still((44, 0, 0))['rotation'])}, base=b),
         'wave': anim(1.8, {'arm_r': Z((0, (0, 0, 4)), (.3, (0, 0, 150, 'easeOutBack')), (.6, (0, 0, 130)), (.9, (0, 0, 158)), (1.2, (0, 0, 130)), (1.45, (0, 0, 150)), (1.8, (0, 0, 4, 'easeInOutSine'))), 'head': Z((0, (0, 0, 0)), (.4, (-6, 0, 8)), (1.4, (-6, 0, 8)), (1.8, (0, 0, 0)))}, loop=False),
         'cheer': anim(1.6, {'arm_r': Z((0, (0, 0, 4)), (.25, (-170, 0, 12, 'easeOutBack')), (1.3, (-166, 0, 12)), (1.6, (0, 0, 4))), 'arm_l': Z((0, (0, 0, -4)), (.25, (-170, 0, -12, 'easeOutBack')), (1.3, (-166, 0, -12)), (1.6, (0, 0, -4))), 'body': {'position': {0: (0, 0, 0), .2: (0, 3, 0, 'easeOutQuad'), .4: (0, 0, 0), .7: (0, 3, 0, 'easeOutQuad'), .9: (0, 0, 0), 1.6: (0, 0, 0)}}}, loop=False),
         'jump': anim(1.2, {'body': {'position': {0: (0, 0, 0), .15: (0, 2.4, 1.6, 'easeOutQuad'), .35: (0, 0, 2), .9: (0, 0, 2), 1.2: (0, 0, 0)}}, 'arm_r': Z((0, (0, 0, 4)), (.15, (-60, 0, 50)), (.9, (-70, -20, 20)), (1.2, (0, 0, 4))), 'arm_l': Z((0, (0, 0, -4)), (.15, (-60, 0, -50)), (.9, (-70, 20, -20)), (1.2, (0, 0, -4))), 'chest': Z((0, (0, 0, 0)), (.15, (-12, 0, 0)), (.9, (-6, 0, 0)), (1.2, (0, 0, 0)))}, loop=False),
         'read': anim(5, {**BLINK, 'arm_r': rot(still((-46, 18, 0))['rotation']), 'arm_l': rot(swing(2, 0, 0, L=5, mid=(-46, -18, 0))), 'fore_r': rot(still((-44, 0, 0))['rotation']), 'fore_l': rot(still((-44, 0, 0))['rotation']), 'head': rot(swing(0, 6, 0, L=5, cycles=2, mid=(24, 0, 0)))}),
         'sit': anim(4, {**BLINK, 'body': {'position': {0.: (0, -9.6, 0)}}, **{x + q: rot(still(v)['rotation']) for q, s in S for x, v in (('thigh', (-86, 0, 0)), ('shin', (82, 0, 0)), ('skirt', (-66, 0, 0)))}, 'arm_r': rot(still((-34, 12, 0))['rotation']), 'arm_l': rot(still((-34, -12, 0))['rotation']), 'fore_r': rot(still((-30, 0, 0))['rotation']), 'fore_l': rot(still((-30, 0, 0))['rotation']), 'head': rot(swing(4, 16, 0, L=4))}),
         'look_up': anim(3, {'head': Z((0, (0, 0, 0)), (.5, (-40, 0, 0, 'easeInOutSine')), (2.4, (-40, 8, 0)), (3, (0, 0, 0)))}, loop=False)}
    return A
