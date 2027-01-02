#!/usr/bin/env python3
"""Writes the screen effects: post_effect/fx_<name>_<1..3>.json (one shader, three strengths for fading in and out) and the edge and frost textures of the overlays."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga'
#        tint of the grey picture, how grey, contrast, blur (share of the height), wave, darkness at the rim, lift of the dark parts
FX = {'cold': ((.72, .88, 1.08), .72, 1.05, .0, .0, .55, .0), 'petrify': ((.94, .95, .98), .95, 1.35, .0, .0, .5, .02), 'vision': ((.62, .95, .72), .8, 1.25, .006, .010, .75, .0),
      'dream': ((1.06, .98, 1.08), .25, .9, .008, .003, .1, .08), 'memory': ((.86, .95, 1.06), .7, .95, .005, .004, .6, .05), 'low_light': ((.6, .7, .95), .45, .95, .0, .0, .75, -.06)}
v = lambda n, t, x: {'name': n, 'type': t, 'value': x}
(A / 'post_effect').mkdir(exist_ok=True)
for n, (tint, grey, con, blur, wave, rim, lift) in FX.items():
    for i in (1, 2, 3):
        k = i / 3
        u = [v('Tint', 'vec3', list(tint)), v('Grey', 'float', round(grey * k, 4)), v('Contrast', 'float', round(1 + (con - 1) * k, 4)), v('Blur', 'float', round(blur * k, 5)), v('Wave', 'float', round(wave * k, 5)), v('Rim', 'float', round(rim * k, 4)), v('Lift', 'float', round(lift * k, 4))]
        (A / f'post_effect/fx_{n}_{i}.json').write_text(json.dumps({'targets': {'swap': {}}, 'passes': [
            {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'hogwarts_saga:post/fx', 'inputs': [{'sampler_name': 'In', 'target': 'minecraft:main', 'bilinear': True}], 'output': 'swap', 'uniforms': {'FxConfig': u}},
            {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'minecraft:post/blit', 'inputs': [{'sampler_name': 'In', 'target': 'swap'}], 'output': 'minecraft:main', 'uniforms': {'BlitConfig': [v('ColorModulate', 'vec4', [1.0, 1.0, 1.0, 1.0])]}}]}) + '\n', 'utf-8')
# with a shader pack the moods are graded on the finished picture: colour of the dark parts, colour of the light parts, how grey, exposure, contrast
MOOD = {'lamplight': ((.05, .07, .20), (1.10, .98, .86), .12, .62, 1.05), 'damp': ((.13, .17, .14), (.86, .97, .88), .40, .84, .88), 'cold': ((.10, .15, .22), (.86, 1.00, 1.20), .45, 1.00, .98),
        'festival': ((.06, .05, .06), (1.10, 1.03, .88), -.18, 1.06, 1.04), 'grave': ((.03, .09, .05), (.70, 1.06, .72), .60, .50, 1.08), 'decree': ((.12, .13, .15), (.97, 1.00, 1.04), .55, .96, .92),
        'storm': ((.05, .08, .13), (.74, .92, 1.14), .88, .46, 1.10), 'dark_mark': ((.01, .09, .04), (.52, 1.12, .62), .62, .42, 1.14), 'rust': ((.12, .06, .04), (1.18, .86, .68), .35, .80, 1.0),
        'battle': ((.10, .03, .02), (1.42, .74, .50), .45, .50, 1.18), 'truce': ((.06, .06, .09), (.96, .95, 1.00), .85, .50, .95), 'dawn': ((.12, .07, .09), (1.16, .96, .80), .05, 1.02, .96)}
for n, (low, high, grey, gain, con) in MOOD.items():
  for night in (0, 1):                                      # at night the picture is dark enough already: all of the colour, little of the darkness
    if night: gain = 1 - (1 - gain) * .22; low = tuple(q * .8 for q in low)
    for i in range(1, 5):
        k = i / 4 * .68; u = [v('Low', 'vec3', [round(q * k, 4) for q in low]), v('Grey', 'float', round(grey * k, 4)), v('High', 'vec3', [round(1 + (q - 1) * k, 4) for q in high]), v('Gain', 'float', round(1 + (gain - 1) * k, 4)), v('Contrast', 'float', round(1 + (con - 1) * k, 4))]
        (A / f'post_effect/fx_mood_{n}_{"n" * night}{i}.json').write_text(json.dumps({'targets': {'swap': {}}, 'passes': [
            {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'hogwarts_saga:post/mood', 'inputs': [{'sampler_name': 'In', 'target': 'minecraft:main', 'bilinear': True}], 'output': 'swap', 'uniforms': {'MoodConfig': u}},
            {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'minecraft:post/blit', 'inputs': [{'sampler_name': 'In', 'target': 'swap'}], 'output': 'minecraft:main', 'uniforms': {'BlitConfig': [v('ColorModulate', 'vec4', [1.0, 1.0, 1.0, 1.0])]}}]}) + '\n', encoding='utf-8')
# near Voldemort the colours go; six small steps, and the client moves at most one step a tick
for i in range(1, 7):
    k = i / 6; u = [v('Drain', 'float', round(.70 * k, 4)), v('Chill', 'float', round(k, 4)), v('Crush', 'float', round(.12 * k, 4)), v('Rim', 'float', round(.16 * k, 4))]
    (A / f'post_effect/fx_dread_{i}.json').write_text(json.dumps({'targets': {'swap': {}}, 'passes': [
        {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'hogwarts_saga:post/dread', 'inputs': [{'sampler_name': 'In', 'target': 'minecraft:main', 'bilinear': True}], 'output': 'swap', 'uniforms': {'DreadConfig': u}},
        {'vertex_shader': 'minecraft:core/screenquad', 'fragment_shader': 'minecraft:post/blit', 'inputs': [{'sampler_name': 'In', 'target': 'swap'}], 'output': 'minecraft:main', 'uniforms': {'BlitConfig': [v('ColorModulate', 'vec4', [1.0, 1.0, 1.0, 1.0])]}}]}) + '\n', 'utf-8')
S = 256; y, x = np.mgrid[0:S, 0:S]; X = np.abs((x + .5) / S * 2 - 1); Y = np.abs((y + .5) / S * 2 - 1); d = np.clip(((X ** 3 + Y ** 3) ** (1 / 3) - .6) / .62, 0, 1)
def save(name, a): Image.fromarray(np.dstack([np.full((S, S, 3), 255, np.uint8), (np.clip(a, 0, 1) * 255).round().astype(np.uint8)])).save(A / f'textures/fx/{name}.png', optimize=True)
save('edge', d ** 1.5)
rng = np.random.default_rng(3); f = np.zeros((S, S)) # ice needles that branch inwards from the rim
def needle(px, py, a, l, w, depth):
    n = int(l); 
    for i in range(n):
        qx, qy = int(px + math.cos(a) * i), int(py + math.sin(a) * i); k = w * (1 - i / n)
        if 0 <= qx < S and 0 <= qy < S: f[qy, qx] = max(f[qy, qx], k)
        if depth and i % 5 == 3: needle(px + math.cos(a) * i, py + math.sin(a) * i, a + rng.choice([-1, 1]) * rng.uniform(.7, 1.1), l * (1 - i / n) * .5, k * .85, depth - 1)
for i in range(190):
    s, t = rng.integers(4), rng.uniform(0, S); c = abs(t / S * 2 - 1) ** 2; px, py = [(t, 0), (t, S - 1), (0, t), (S - 1, t)][s]; a = [math.pi / 2, -math.pi / 2, 0, math.pi][s] + rng.uniform(-.5, .5); needle(px, py, a, rng.uniform(16, 40) + 60 * c, rng.uniform(.5, 1), 2)
f = np.maximum(f, .45 * np.maximum.reduce([np.roll(f, q, a) for q in (-1, 1) for a in (0, 1)])); save('frost', np.maximum(f * np.clip(.35 + d * 1.6, 0, 1), d ** 1.8 * .45))
