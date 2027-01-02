#!/usr/bin/env python3
"""python modules/vfx/test/client.py --work <absolute folder> [--mods all] [--pack shaderpack.zip] [--seconds 500] [--plan flat|sky|boss|all] [--only core,vfx,grounds]
Opens the real game with core's client harness (modules/core/test/run.py, unchanged) and our own list of steps (test/client/ClientPlan.java): casts, hits, struggle, dark mark, far castle, moods,
screens. Pictures: <work>/client/run/screenshots. Needs 4 GB of free memory and 6 GB of disk; one game at a time."""
import shutil, sys
from pathlib import Path
M = Path(__file__).resolve().parents[1]; core = M.parent / 'core/test'; sys.path.insert(0, str(core)); import run
a = sys.argv[1:]; work = Path(a[a.index('--work') + 1]).resolve(); stage = work / 'stage'; shutil.rmtree(stage, ignore_errors=True); shutil.copytree(core, stage, ignore=shutil.ignore_patterns('__pycache__')); shutil.copy(M / 'test/client/ClientPlan.java', stage / 'mod/dev/sagatest/client/ClientPlan.java'); run.HERE = stage
if '--pack' in a:
    i = a.index('--pack'); pack = Path(a[i + 1]); del a[i:i + 2]; r = work / 'client/run'; shutil.rmtree(r, ignore_errors=True); (r / 'shaderpacks').mkdir(parents=True); (r / 'config').mkdir(); shutil.copy(pack, r / 'shaderpacks' / pack.name); (r / 'config/iris.properties').write_text(f'enableShaders=true\nshaderPack={pack.name}\n'); a += ['--keep']
sys.argv = ['run.py', 'client', '--no-hpww', *a]; run.main()
