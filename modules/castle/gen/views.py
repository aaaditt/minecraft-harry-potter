"""Standard review pictures. python views.py snapshot.npz out_dir [name ...]"""
import sys, time
from render import Scene
V = {
 'door_g': ((58, 103, -53.5), 270, 0, dict(fov=80, mode='in')), 'door_r': ((-58, 103, -53.5), 90, 0, dict(fov=80, mode='in')), 'door_h': ((55, 73, -3.5), 270, 0, dict(fov=80, mode='in')), 'door_s': ((-51.5, 70, 4.5), 90, 12, dict(fov=80, mode='in')),
 'lake': ((118, 74, 178), 150, -14, dict(fov=62, size=(1200, 760), mode='dusk')),
 'air': ((-130, 190, 150), 222, 32, dict(fov=60, size=(1200, 800))),
 'east': ((175, 105, 20), 80, 0, dict(fov=62, size=(1200, 760))),  # name: (eye, yaw, pitch, options)
 'south': ((0, 118, 210), 180, 4, dict(fov=62, size=(1200, 760))),
 'threeq': ((150, 150, 190), 142, 14, dict(fov=60, size=(1200, 760))),
 'dusk': ((-120, 100, 185), 214, -4, dict(fov=66, size=(1200, 760), mode='dusk')),
 'north': ((-120, 150, -200), 330, 14, dict(fov=60, size=(1100, 700))),
 'top': ((0, 175, 0), 180, 90, dict(ortho=128, size=(1000, 1000))),
 'cut_z': ((0, 118, 124), 180, 0, dict(ortho=100, size=(1500, 940), clip=((-128, 20, -128), (128, 220, -10)), mode='cut')),
 'cut_x': ((-2, 118, 0), 90, 0, dict(ortho=100, size=(1500, 940), clip=((-128, 20, -128), (0, 220, 128)), mode='cut')),
 'courtyard': ((0, 84, 86), 180, -12, dict(fov=70)),
 'bridge': ((0, 84, 124), 180, -14, dict(fov=70)),
 'entrance': ((0, 83, 29), 180, 0, dict(fov=80, mode='in')),
 'stairs': ((0, 83, 1), 180, -20, dict(fov=85, mode='in')),
 'hall': ((40, 83, 6), 180, -12, dict(fov=78, mode='in')),
 'hall2': ((42, 87, -24), 2, 6, dict(fov=78, mode='in')),
 'library': ((45, 99, 53), 180, 25, dict(fov=80, mode='in')),
 'red': ((70, 114, -51), 180, 14, dict(fov=85, mode='in')), 'blue': ((-70, 114, -51), 180, 14, dict(fov=85, mode='in')),
 'green': ((-60, 69, 0), 90, 4, dict(fov=80, mode='in')), 'yellow': ((78, 73, 3), 110, 4, dict(fov=85, mode='in')),
 'headmaster': ((0, 125, -60), 180, 18, dict(fov=85, mode='in')), 'astro': ((90, 150, 30), 180, 14, dict(fov=70, mode='night')),
 'charms': ((-45, 84, 28), 180, 8, dict(fov=80, mode='in')), 'dada': ((-45, 94, 28), 180, 4, dict(fov=80, mode='in')),
 'trans': ((55, 84, 27), 180, 8, dict(fov=80, mode='in')), 'potions': ((-31, 74, -19), 125, 6, dict(fov=80, mode='in')),
 'undercroft': ((-30, 74, -36), 135, 4, dict(fov=80, mode='in')), 'kitchens': ((40, 74, 3), 180, 8, dict(fov=80, mode='in')),
 'hospital': ((13, 95, 10), 90, 10, dict(fov=80, mode='in')), 'chamber': ((0, 33, 8), 180, -14, dict(fov=80, mode='in')),
 'chamber2': ((0, 40, -40), 0, 20, dict(fov=85, mode='in')), 'require': ((-20, 106, -61), 180, 12, dict(fov=85, mode='in')),
 'lost': ((-11, 105, -86), 90, 6, dict(fov=80, mode='in')), 'greenhouse': ((-85, 84, 71), 180, 4, dict(fov=80)),
 'gallery': ((-50, 103, -54), 270, 0, dict(fov=75, mode='in')), 'bath': ((25, 84, -43), 140, 12, dict(fov=80, mode='in')),
 'snakes': ((35, 32, 8), 180, 0, dict(fov=75, mode='in')), 'west': ((-150, 96, 20), 270, 2, dict(fov=70, size=(1100, 700))),
 'owlery': ((-95, 113, 26), 180, 0, dict(fov=85)), 'lobby': ((24, 84, 20), 270, 0, dict(fov=80, mode='in')), 'odd': ((-30, 124, -18), 90, 10, dict(fov=85, mode='in')),
 'bluedorm': ((-70, 123, -51), 180, 12, dict(fov=90, mode='in')), 'serpents': ((0, 34, -4), 180, -6, dict(fov=85, mode='in')), 'link': ((-22, 93, 20.5), 90, 0, dict(fov=75, mode='in')), 'seventh': ((0, 103, -53), 0, -4, dict(fov=80, mode='in')),
 'bath5': ((-30, 114, -18), 90, 14, dict(fov=90, mode='in')), 'dorm': ((70, 123, -50), 180, 10, dict(fov=85, mode='in')), 'maproom': ((13, 95, -17), 115, 8, dict(fov=80, mode='in')),
}
if __name__ == '__main__':
    s = Scene(sys.argv[1]); print('scene ready', flush=True)
    for n in sys.argv[3:] or V:
        t = time.time(); e, y, p, o = V[n]; o = dict(o); black = n.startswith('sil')
        s.shoot(e, y, p, black=black, **o).save(f'{sys.argv[2]}/{n}.png'); print(n, round(time.time() - t, 1), flush=True)
