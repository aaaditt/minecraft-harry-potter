#!/usr/bin/env python3
"""python modules/creatures/test/view.py [--iris SHADERPACK.zip] [--plan NAME] [--seconds 300]
Opens the real game with core and creatures in an empty flat world, puts the creatures in front of the camera and takes pictures (build/creatures-view*/client/run/screenshots), and checks what only a running client can show: blinks, a stolen hat, Peeves' throws, the sketchbook.
It is core's client test (modules/core/test/run.py) with the plan in test/view/. Needs about 4 GB of free memory; close other test games first."""
import argparse, importlib.util, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--iris'); p.add_argument('--plan', default='all'); p.add_argument('--seconds', default='300'); p.add_argument('--only', default='core,creatures'); a = p.parse_args()
work = ROOT / ('build/creatures-view-iris' if a.iris else 'build/creatures-view'); stage = work / 'stage'; shutil.rmtree(work, ignore_errors=True); stage.mkdir(parents=True)
shutil.copytree(ROOT / 'modules/core/test/launch', stage / 'launch'); shutil.copytree(HERE / 'view', stage / 'mod'); run = work / 'client/run'
if a.iris:
    (run / 'shaderpacks').mkdir(parents=True); (run / 'config').mkdir(); shutil.copy(a.iris, run / 'shaderpacks'); (run / 'config/iris.properties').write_text(f'enableShaders=true\nshaderPack={Path(a.iris).name}\n')
spec = importlib.util.spec_from_file_location('coretest', ROOT / 'modules/core/test/run.py'); core = importlib.util.module_from_spec(spec); spec.loader.exec_module(core); core.HERE = stage
core.__file__ = str(ROOT / 'modules/core/test/run.py')
sys.argv = ['run.py', 'client', '--only', a.only, '--no-hpww', '--keep', '--plan', a.plan, '--seconds', a.seconds, '--work', str(work), *(['--mods', 'all'] if a.iris else [])]; core.main()
