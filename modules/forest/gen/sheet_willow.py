"""Contact sheet of the willow poses. usage: sheet_willow.py out.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import willow, geo
m, a = willow.main(); a['frozen'] = {'bones': {k: v for i in range(9) for k, v in a[f'droop{i}']['bones'].items()} | a['frozen']['bones']}; tex = Image.open(willow.A / 'textures/entity/whomping_willow.png'); W, H = 640, 480
views = [('rest', None, 0, 0), ('rest 90', None, 0, 90), ('slam0 0.84', 'slam0', .84, 0), ('slam0 1.0', 'slam0', 1.0, 0), ('sweep0 0.9', 'sweep0', .9, 0), ('sweep0 1.1', 'sweep0', 1.1, 0), ('frozen', 'frozen', 0, 0), ('swat0 0.5', 'swat0', .5, 0), ('top slam2 1.0', 'slam2', 1.0, 'top')]
out = Image.new('RGB', (3 * W, 3 * H))
for i, (n, an, t, y) in enumerate(views):
    q = geo.pose(m, a.get(an), t); cam, yaw, pitch, fov = ((0, 34, .01), 0, 89.9, 50) if y == 'top' else ((0, 7, -25), 0, 0, 50) if y == 0 else ((25, 7, 0), 90, 0, 50)
    z, img = geo.draw(q, tex, cam, yaw, pitch, fov, (W, H)); bg = np.where(z[..., None] < 1e8, img * 1.35, np.array([.55, .62, .7])); im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.text((8, 8), n, fill=(255, 255, 0))
    if y != 'top': g = H / 2 + 7 / 25 / np.tan(np.radians(25)) * H / 2; d.line([(0, g), (W, g)], fill=(200, 60, 40))
    lo = min(c[:, 1].min() for c, _ in q); far = max(np.hypot(c[:, 0], c[:, 2]).max() for c, _ in q); hi = max(c[:, 1].max() for c, _ in q); d.text((8, 24), f'lowest {lo:.1f} high {hi:.1f} reach {far:.1f}', fill=(255, 255, 255)); out.paste(im, (i % 3 * W, i // 3 * H))
out.save(sys.argv[1]); print(len(m.order), 'bones', sum(len(b['cubes']) for b in m.bones.values()), 'cubes')
