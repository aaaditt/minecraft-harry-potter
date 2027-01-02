"""Review cameras. name: (position, yaw, pitch, fov, time)"""
from render import Renderer
SHOTS = {
    'map': None, 'under': None,
    'entrance': ((-158, 66, 44), 105, -6, 75, 'dusk'), 'main_path': ((-196, 65.6, 25), 100, -4, 75, 'night'), 'walk': ((-206, 65.6, -2), 95, -4, 75, 'night'),
    'clearing': ((-247, 66, 2), 98, -8, 75, 'night'), 'clearing_far': ((-245, 70, -12), 50, 5, 80, 'dusk'), 'deep_path': ((-300, 65.6, -38), 122, -5, 75, 'night'),
    'forest_deep': ((-300, 66, 20), 90, -8, 70, 'night'), 'hollow': ((-316, 66, -53), 118, -12, 75, 'night'), 'hollow_in': ((-327, 65.6, -60), 90, -30, 85, 'night'), 'aragog': ((-346.5, 60, -66), 90, -12, 95, 'night'),
    'centaur': ((-227, 68, -76), 170, 6, 80, 'night'), 'glade': ((-270, 67, 80), 45, 4, 80, 'night'), 'glade_day': ((-271, 69, 97), 128, 14, 80, 'day'), 'thestral': ((-229, 67, -30), 128, 4, 80, 'dusk'),
    'pool': ((-300, 67, 53), 178, 18, 80, 'dusk'), 'pool_down': ((-298.5, 69, 47), 140, 48, 75, 'dusk'), 'car': ((-222, 66.8, 66), 238, 10, 65, 'night'), 'bow': ((-194, 66, -22), 145, -14, 75, 'night'), 'nest': ((-382.5, 70, -144.8), 282, 4, 85, 'day'), 'nest_side': ((-338, 69, -146), 74, 0, 80, 'day'), 'knot': ((-144, 69.2, -111), 155, 16, 70, 'dusk'), 'nest_top': ((-353, 77, -133), 135, 25, 85, 'dusk'),
    'hermit': ((-344, 66.5, 128), 148, 8, 75, 'night'), 'oak': ((-190, 66, 117), 0, -8, 75, 'dusk'), 'ring': ((-228, 66, 141), 52, -10, 80, 'night'), 'abbey': ((-282, 67, 156), 92, -8, 78, 'dusk'), 'abbey_side': ((-296, 70, 155), 90, -12, 80, 'day'), 'crypt': ((-303.5, 59.8, 158.5), 235, 6, 85, 'night'),
    'tower': ((-207, 66, -146), 206, -18, 75, 'dusk'), 'gate': ((-346, 66, 29), 122, -4, 75, 'night'), 'willow': ((-128, 66, -88), 135, -18, 65, 'dusk'), 'willow_mouth': ((-147, 69, -107), 170, 16, 80, 'day'), 'tunnel': ((-150, 60.6, -117), 125, 0, 85, 'night'),
    'tunnel_low': ((-160.5, 59.5, -96.5), 180, 2, 90, 'night'), 'tunnel_room': ((-158.5, 60.5, -118.5), 225, 2, 90, 'night'), 'canopy': ((-180, 128, 120), 135, 24, 75, 'day'), 'arch': ((-286, 65.6, -18), 125, -8, 78, 'dusk')}
def take(w, out, only=None, layer=None):
    import os; os.makedirs(out, exist_ok=True); R = Renderer(w)
    for n, s in SHOTS.items():
        if only and n not in only: continue
        if n == 'map': R.top(f'{out}/map.png')
        elif n == 'under': R.top(f'{out}/under.png', y=70)
        else: R.shot(f'{out}/{n}.png', *s[:3], fov=s[3], time=s[4], layer=layer(s) if layer else None)
    return R
