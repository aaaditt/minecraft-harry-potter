"""Generates the grounds: land, lake, village, station, stadium, arena, graveyard, shack and the hidden sets.

  python modules/grounds/gen/build_grounds.py [--dump FILE.npy] [--no-write]
Needs numpy. Four Houses' shops are read from the jar given by SAGA_DEPS (see tools/build.py) or build/local.json.
Same input, same output.
"""
import json, os, sys, tempfile, time, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import check, export, hogsmeade, land, places, sets

BIOMES = [   # painted by core; later boxes win
    {'biome': 'hogwarts_saga:indoors', 'from': [-34, 8, 200], 'to': [34, 36, 242]}, {'biome': 'hogwarts_saga:indoors', 'from': [56, 8, 200], 'to': [104, 28, 236]}, {'biome': 'hogwarts_saga:indoors', 'from': [128, 8, 318], 'to': [152, 28, 342]},
    {'biome': 'hogwarts_saga:white', 'from': [72, 8, 320], 'to': [108, 28, 340]}, {'biome': 'hogwarts_saga:village', 'from': [-76, 50, 250], 'to': [132, 160, 380]}, {'biome': 'hogwarts_saga:graveyard', 'from': [-284, 50, 228], 'to': [-220, 160, 292]},
    {'biome': 'hogwarts_saga:grounds', 'from': [-448, 50, 201], 'to': [447, 160, 463]}, {'biome': 'hogwarts_saga:grounds', 'from': [-149, 50, -272], 'to': [447, 160, 200]}]
FIRST = [(-34, 0, 200, 34, 40, 242), (56, 0, 200, 104, 40, 236), (56, 60, 305, 130, 110, 345), (32, 40, 120, 292, 110, 248), (-65, 50, 270, 76, 120, 345)]


def shops():
    """Folder with Four Houses' village structures, unpacked from the jar into a temporary place."""
    loc = json.loads((ROOT / 'build/local.json').read_text('utf-8')) if (ROOT / 'build/local.json').exists() else {}
    for d in (os.environ.get('SAGA_DEPS') or loc.get('deps') or str(ROOT / 'deps')).split(os.pathsep):
        for j in sorted(Path(d).glob('four_houses-*.jar')) if Path(d).is_dir() else []:
            t = Path(tempfile.mkdtemp(prefix='grounds_'))
            with zipfile.ZipFile(j) as z:
                for n in z.namelist():
                    if n.startswith('data/four_houses/structure/village/') and n.endswith('.nbt'): p = t / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(n))
            return t
    sys.exit('four_houses-*.jar not found. Set SAGA_DEPS.')


def main():
    t = time.time(); w = World(); L = land.Land(w); L.build(); fh = shops()
    places.lake(w)
    npc = hogsmeade.build(w, L, fh); places.station(w, L); places.hagrid(w); places.pitch(w); places.shack(w); places.graveyard(w); places.manor(w, L); places.arena(w, L); places.viaduct(w); places.wayside(w, L); sets.build(w)
    for k, m in (('wand', 'hogsmeade.ollivander'), ('broom', 'hogsmeade.brooms'), ('spell', 'hogsmeade.scrolls'), ('gringotts', 'hogsmeade.gringotts')):
        print(k, npc[k]); w.mark(m, next((p for n, p in npc[k].items() if any(q in n for q in ('Ollivander', 'Mirabel', 'Barnaby', 'Griphook'))), next(iter(npc[k].values()))))
    # lines that are no places of their own
    s = land.spline([(88, 313), (84, 304), (76, 284), (58, 262), (30, 250), (3, 238), (0, 224), (0, 206), (0, 178), (0, 150), (0, 122)], 1.0); idx = np.linspace(0, len(s) - 1, 20).astype(int)
    pt = lambda x, z: (int(round(x)), w.top(int(round(x)), int(round(z))) + 1, int(round(z)))
    w.mark('path.carriage', *[pt(*s[i]) for i in idx]); w.mark('story.waves', (0, w.top(0, 160) + 1, 160), (-110, 64, 130))
    w.mark('story.umbridge_run', *[pt(x, z) for x, z in ((-10, 127), (-28, 130), (-58, 129), (-88, 128), (-119, 124), (-123, 96), (-126, 66), (-146, 50))], (-190, 64, 60))
    places.path_lamps(w, L); places.fill_light(w, L, check.light(w)); L.plant(); L.snow(); print('lamps without a hook:', mend(w, L.foreign) or 'none'); finish(w)
    w.mark('lamp', *[(x, y, z) for x, y, z in w.lamps]); print(f'generated in {time.time() - t:.0f} s, {L.trees} trees, {len(w.lamps)} lamps')
    print('props in the way of others:', len(CLASH), CLASH[:14]); ok = check.run(w, L); ok &= not any(check.integrity(w, L).values())
    if '--dump' in sys.argv: p = sys.argv[sys.argv.index('--dump') + 1]; np.save(p, w.a); json.dump(w.names, open(p + '.json', 'w'))
    if '--no-write' not in sys.argv:
        lst, total = export.export(w, FIRST)
        lamps = {f'lamp.{i + 1}': p for i, p in enumerate(w.markers.pop('lamp'))}
        marks = {k: v[0] if len(v) == 1 else v for k, v in sorted(w.markers.items())}
        out = HERE.parent / 'data/hogwarts_saga/saga_map/grounds.json'; out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({'templates': lst, 'biomes': BIOMES[::-1], 'markers': {**marks, **lamps}}, separators=(',', ':')).replace('},{', '},\n{').replace(',"lamp.', ',\n"lamp.'), 'utf-8')
    print(f'{time.time() - t:.0f} s'); sys.exit(0 if ok else 1)


if __name__ == '__main__': main()
