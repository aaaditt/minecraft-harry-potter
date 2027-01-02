#!/usr/bin/env python3
"""python test/load.py: builds a jar with core and vfx, lets Fabric apply the mixins and runs probe/VfxProbe. Opens no window and starts no world."""
import argparse, os, shutil, subprocess, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / 'tools')); import build
p = argparse.ArgumentParser(description=__doc__); p.add_argument('--work', default=str(ROOT / 'build/vfx-load')); p.add_argument('--iris', action='store_true', help='also load Iris and Sodium from the deps folders')
for o in ('mc', 'deps', 'jdk'): p.add_argument('--' + o)
a = p.parse_args(); build.ARGS = a; mc, dirs, tool = build.settings(a); libs, loader, mixin = build.library_jars(mc)
asm = [sorted((mc / 'libraries/org/ow2/asm' / n).glob('*/*.jar'))[-1] for n in ('asm', 'asm-analysis', 'asm-commons', 'asm-tree', 'asm-util')]; libs = [*asm, *[l for l in libs if 'ow2' not in str(l)]]; game = mc / 'versions' / build.MC / f'{build.MC}.jar'
r = subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--only', 'core,vfx'], capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout[-3000:] + r.stderr[-3000:])
src = max((ROOT / 'build/only').glob('*/*.jar'), key=lambda f: f.stat().st_mtime); work = Path(a.work); shutil.rmtree(work, ignore_errors=True); (work / 'run').mkdir(parents=True); ours = work / 'ours.jar'; shutil.copy(src, ours)
_, cp = build.classpath(a, ['core', 'vfx']); jars = [ours] + [build.find_dep(dirs, n) for n in ('fabric-api-', 'geckolib-', 'four_houses-')]
if a.iris: # Sodium wants the natives of LWJGL
    import json
    osn = {'nt': 'windows'}.get(os.name) or ('macos' if sys.platform == 'darwin' else 'linux')
    libs += [f for l in json.loads((mc / 'versions' / build.MC / f'{build.MC}.json').read_text('utf-8'))['libraries'] if l['name'].endswith('natives-' + osn) for f in [mc / 'libraries' / l['downloads']['artifact']['path']] if f.exists()]
    jars += [build.find_dep(dirs, n) for n in ('iris-', 'sodium-')]
for d, extra in (('launch', []), ('probe', [ours])): subprocess.run([tool('javac'), '-proc:none', '-nowarn', '-d', str(work / d), '-cp', os.pathsep.join(map(str, [*cp, loader, *extra, *libs])), *map(str, (HERE / d).glob('*.java'))], check=True)
with zipfile.ZipFile(ours, 'a') as z:
    for f in (work / 'probe').rglob('*.class'): z.write(f, f.relative_to(work / 'probe').as_posix())
q = subprocess.run([tool('java'), '-Xmx1500M', '--enable-native-access=ALL-UNNAMED', '--sun-misc-unsafe-memory-access=allow', '-Dfabric.addMods=' + os.pathsep.join(map(str, jars)), '-cp', os.pathsep.join(map(str, [work / 'launch', loader, mixin, *libs, game])), 'VfxLoad', str(work / 'run')], cwd=work / 'run', capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=240)
(work / 'out.txt').write_text(q.stdout + q.stderr, 'utf-8'); print('\n'.join(l[:300] for l in (q.stdout + q.stderr).splitlines() if any(k in l for k in ('PASS', 'FAIL', 'ERROR', 'Exception', 'Caused', 'vfx', '     ')))[:6000]); sys.exit('ALL PASS' not in q.stdout)
