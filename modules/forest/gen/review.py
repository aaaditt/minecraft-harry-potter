"""Review pictures of the finished map with the willow and the car standing in it: python review.py FOLDER [shot ...]. Reads the saved canvas of the last build (build_forest.py --keep FILE)."""
import pickle, sys
import numpy as np
from PIL import Image
import geo, shots, willow, car
def layer(s, size=(960, 540)):
    """Both entities, as seen by the camera of a shot, with the light of its hour."""
    pos, yaw, pitch, fov, time = s; z = img = None; light = {'night': .3, 'dusk': .55, 'day': .95}[time]
    for mod, name, at, turn in ((willow, 'whomping_willow', (-149.5, 66, -119.5), 0), (car, 'flying_car', (-214.5, 64, 60.5), 90)):
        if max(abs(at[0] - pos[0]), abs(at[2] - pos[2])) > 90: continue
        m = mod.build(); q = geo.pose(m); c, n = np.cos(np.radians(turn)), np.sin(np.radians(turn)); q = [(np.stack([k[:, 0] * c - k[:, 2] * n, k[:, 1], k[:, 0] * n + k[:, 2] * c], 1), uv) for k, uv in q]
        z, img = geo.draw(q, Image.open(geo.A / f'textures/entity/{name}.png'), pos, yaw, pitch, fov, size, at, light, z, img)
    return None if z is None else (z, img)
if __name__ == '__main__':
    with open(sys.argv[1] + '/canvas.pkl', 'rb') as f: w = pickle.load(f)
    shots.take(w, sys.argv[1], sys.argv[2:] or None, layer)
