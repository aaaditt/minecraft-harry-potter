"""Writes modules/core/docs-data.json from the code and data of core. Run: python modules/core/gen/docs.py"""
import json, re
from pathlib import Path
CORE = Path(__file__).resolve().parents[1]; ROOT = CORE.parents[1]; J = CORE / 'java/dev/saga/core'
read = lambda p: (CORE / p).read_text('utf-8') if isinstance(p, str) else p.read_text('utf-8')
lang = json.loads(read('assets/hogwarts_saga/lang/en_us.json'))
every = {k: v for f in ROOT.glob('modules/*/assets/hogwarts_saga/lang/en_us.json') for k, v in json.loads(f.read_text('utf-8')).items()}      # place names belong to the map modules
design = lambda n: json.loads((ROOT / f'design/{n}.json').read_text('utf-8'))
places = [dict(id=n.lower(), name=every.get(f'anchor.hogwarts_saga.{n.lower()}', n.capitalize()), built_by=m, x=int(x), y=int(y), z=int(z), radius=int(r), travel=t == 'true')
          for n, m, x, y, z, _, r, t in re.findall(r'\b([A-Z_]+)\("(\w+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), (\d+), (true|false)\)', read(J / 'api/Anchors.java'))]
keys = [dict(id=i, name=lang[f'key.hogwarts_saga.{i}'], default=k) for i, k in re.findall(r'key\("(\w+)", InputConstants\.KEY_(\w+)\)', read(J / 'api/client/SagaKeys.java'))]
cmd = read(J / 'command/SagaCommand.java').split('CommandRegistrationCallback.EVENT', 1)[1].split('private static', 1)[0]
admin = [c for c in re.findall(r'^ {16}\.then\(literal\("(\w+)"\)', cmd, re.M)]
items = [i for i in design('items') if i['module'] == 'core']
out = {
    'module': 'core',
    'items': [dict(id='hogwarts_saga:' + i['id'], name=lang[f'item.hogwarts_saga.{i["id"]}'], source=i['source'], use=i['use']) for i in items],
    'commands': {'everyone': ['/hogwarts', '/saga objective', '/saga letter'], 'operators': ['/saga admin ' + c for c in admin]},
    'keys': keys, 'places': places,
    'stages': [dict(id=s['id'], title=s['title'], objective=s['objective']) for s in design('stages')],
    'biomes': sorted(p.stem for p in (CORE / 'data/hogwarts_saga/worldgen/biome').glob('*.json')),
    'free_plot': [[int(x) for x in c.split(',')] for c in re.findall(r'PLOT_[AB] = new BlockPos\(([^)]+)\)', read(J / 'world/Protect.java'))],
}
for k in ('places', 'keys', 'items', 'stages', 'biomes'): assert out[k], k
assert admin and len(out['free_plot']) == 2
(CORE / 'docs-data.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', 'utf-8')
print({k: len(v) for k, v in out.items() if k != 'module'}, admin)
