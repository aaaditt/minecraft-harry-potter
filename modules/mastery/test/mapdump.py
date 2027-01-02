#!/usr/bin/env python3
"""The built map as one compact file for LessonSim: python mapdump.py OUT. Reads every template and marker of the map modules.
Cells: 0 free, 1 lower half, 2 full, 3 fence or wall (1.5 high), 4 water, 5 upper half. Ground the maps never touch is grass at y 63."""
import gzip, json, re, struct, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'tools'))
from nbt import load
X0, Y0, Z0, NX, NY, NZ = -400, 0, -280, 800, 200, 700
FREE = re.compile(r'^(air|cave_air|void_air|structure_void|light|ladder|tripwire.*|short_grass|tall_grass|fern|large_fern|cobweb|kelp.*|seagrass|tall_seagrass|vine|.*vines.*|lily_.*|.*torch|.*_sapling|.*tulip|dandelion|poppy|cornflower|allium|oxeye_daisy|azure_bluet|blue_orchid|sweet_berry_bush|.*petals|torchflower|.*carpet|.*_button|.*pressure_plate|.*_sign|.*banner|.*candle|.*_door|.*gate|snow|rail|.*_rail|lever|.*mushroom|.*_bush|bush|rose_bush|lilac|peony|sunflower|sculk_vein|glow_lichen|leaf_litter|wildflowers|.*grass|floating_candle|portrait|dead_bush|sugar_cane|fire|soul_fire|redstone_wire|.*roots|nether_sprouts|spore_blossom|hanging_moss|pale_hanging_moss|firefly_bush|wheat|carrots|potatoes|beetroots|flower_pot|potted_.*|.*coral_fan|.*coral|sea_pickle|.*_bud|.*_cluster|pointed_dripstone|string)$')
def kind(q):
    b = q.get('id', '').split(':')[-1]; p = q.get('properties', {})
    if b in ('water', 'bubble_column') : return 4
    if b.endswith('_slab'): return {'bottom': 1, 'top': 5}.get(p.get('type'), 2)
    if b.endswith('trapdoor'): return 0 if p.get('open') == 'true' else 5 if p.get('half') == 'top' else 1
    if b.endswith(('_fence', '_wall')): return 3
    if b.endswith('leaves'): return 2
    return 0 if FREE.match(b) else 2
def main():
    c = bytearray(NX * NY * NZ); layer = NX * NZ
    for y in range(NY): c[y * layer:(y + 1) * layer] = bytes([2 if y <= 63 else 0]) * layer
    marks = {}; seen = {}
    for m in ('grounds', 'forest', 'castle'):
        d = json.loads((R / f'modules/{m}/data/hogwarts_saga/saga_map/{m}.json').read_text('utf-8')); marks.update(d['markers'])
        for t in d['templates']:
            n = load(R / f"modules/{m}/data/hogwarts_saga/structure/{t['template'].split(':')[1]}.nbt"); n = n.get('', n) if 'blocks' not in n else n; k = [kind(p) for p in n['palette']]
            for p in n['palette']: seen[p.get('id')] = kind(p)
            ox, oy, oz = t['x'] - X0, t['y'] - Y0, t['z'] - Z0
            for b in n['blocks']:
                x, y, z = b['pos']; x += ox; y += oy; z += oz
                if 0 <= x < NX and 0 <= y < NY and 0 <= z < NZ: c[y * layer + z * NX + x] = k[b['state']]
    a = re.findall(r'([A-Z_]+)\("\w+", (-?\d+), (-?\d+), (-?\d+), (\d+)', (R / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text('utf-8'))
    for n, x, y, z, _ in a: marks['anchor:' + n.lower()] = [int(x), int(y), int(z)]
    j = json.dumps(marks).encode()
    with gzip.open(sys.argv[1], 'wb', 5) as f: f.write(struct.pack('>7i', X0, Y0, Z0, NX, NY, NZ, len(j)) + j + c)
    print(len(marks), 'markers;', 'free:', ' '.join(sorted(str(i).split(':')[-1] for i, v in seen.items() if v == 0))[:3000]); print('full:', ' '.join(sorted(str(i).split(':')[-1] for i, v in seen.items() if v == 2))[:6000])
main()
