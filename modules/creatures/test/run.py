#!/usr/bin/env python3
"""python modules/creatures/test/run.py: builds a jar with core and creatures, lets Fabric apply the mixins and runs CreatureCheck. Opens no window and starts no world. Settings as in tools/build.py."""
import argparse, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / 'tools')); import build

# Real membranes only. Everything else has to have a thickness, or it vanishes from the side.
SHEETS = {'thestral': {f'{b}_{s}' for b in ('wing', 'fore', 'finger0', 'finger1', 'finger2') for s in 'rl'}}
def sheets():
    """Cubes without thickness outside the named membranes, in models of entities and of items."""
    bad = []; models = HERE.parent / 'assets/hogwarts_saga'
    for f in sorted((models / 'geckolib/models/entity').glob('*.geo.json')):
        n = f.name[:-9]
        for b in json.loads(f.read_text('utf-8'))['minecraft:geometry'][0]['bones']: bad += [f'{n}/{b["name"]} {c["size"]}' for c in b.get('cubes', []) if min(c['size']) < 0.05 and b['name'] not in SHEETS.get(n, ())]
    for f in sorted((models / 'models/item').glob('*.json')):
        m = json.loads(f.read_text('utf-8')); bad += [f'item {f.stem}: flat picture, no model'] if 'generated' in m.get('parent', '') else []
        bad += [f'item {f.stem} {e["from"]} {e["to"]}' for e in m.get('elements', []) if min(b - a for a, b in zip(e['from'], e['to'])) < 0.05]
    return bad
if flat := sheets(): sys.exit('FAIL without thickness:\n' + '\n'.join(flat[:30]))
print('no cube without thickness except the thestral\'s wings')
p = argparse.ArgumentParser(description=__doc__); p.add_argument('--work', default=str(ROOT / 'build/creatures-check'))
for o in ('mc', 'deps', 'jdk'): p.add_argument('--' + o)
a = p.parse_args(); build.ARGS = a; mc, dirs, tool = build.settings(a); libs, loader, mixin = build.library_jars(mc)
asm = [sorted((mc / 'libraries/org/ow2/asm' / n).glob('*/*.jar'))[-1] for n in ('asm', 'asm-analysis', 'asm-commons', 'asm-tree', 'asm-util')]; libs = [*asm, *[l for l in libs if 'ow2' not in str(l)]]; game = mc / 'versions' / build.MC / f'{build.MC}.jar'
r = subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--only', 'core,creatures'], capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout[-3000:] + r.stderr[-3000:])
src = max((ROOT / 'build/only').glob('*creatures*/*.jar'), key=lambda f: f.stat().st_mtime); work = Path(a.work).resolve(); shutil.rmtree(work, ignore_errors=True); (work / 'run').mkdir(parents=True); ours = work / 'ours.jar'; shutil.copy(src, ours)
_, cp = build.classpath(a, ['core', 'creatures']); jars = [ours] + [build.find_dep(dirs, n) for n in ('fabric-api-', 'geckolib-', 'four_houses-')]
for d, files, extra in (('launch', (HERE / 'launch').glob('*.java'), []), ('check', (HERE / 'dev').rglob('*.java'), [ours])):
    r = subprocess.run([tool('javac'), '-proc:none', '-nowarn', '-Xlint:-removal', '-XDignore.symbol.file', '-encoding', 'UTF-8', '-d', str(work / d), '-cp', os.pathsep.join(map(str, [*cp, loader, *extra, *libs])), *map(str, files)]).returncode
    if r: sys.exit('the check does not compile')
with zipfile.ZipFile(ours, 'a') as z:
    for f in (work / 'check').rglob('*.class'): z.write(f, f.relative_to(work / 'check').as_posix())
q = subprocess.run([tool('java'), '-Xmx1500M', '--enable-native-access=ALL-UNNAMED', '--sun-misc-unsafe-memory-access=allow', '-Dfabric.addMods=' + os.pathsep.join(map(str, jars)), '-cp', os.pathsep.join(map(str, [work / 'launch', loader, mixin, *libs, game])), 'CreatureLoad', str(work / 'run'), str(HERE.parent), str(ROOT / 'modules/bosses')], cwd=work / 'run', capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
(work / 'out.txt').write_text(q.stdout + q.stderr, 'utf-8'); print('\n'.join(l.split('[STDOUT]: ')[-1][:400] for l in (q.stdout + q.stderr).splitlines() if '[STDOUT]' in l or 'ERROR' in l or 'Exception' in l or '[STDERR]' in l)[-7000:]); sys.exit(q.returncode)
