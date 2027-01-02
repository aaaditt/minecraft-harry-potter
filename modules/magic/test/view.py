#!/usr/bin/env python3
"""Opens the real game with this module and photographs everything it draws: python modules/magic/test/view.py --work FOLDER [--mods all] (needs 4 GB of memory and 6 GB of disk). Pictures: FOLDER/client/run/screenshots.
Uses core's harness (modules/core/test/run.py) with the steps of view/ClientPlan.java."""
import shutil, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parents[1] / 'core/test'; sys.dont_write_bytecode = True; sys.path.insert(0, str(C)); import run
with tempfile.TemporaryDirectory() as t:
    for n in ('mod', 'launch'): shutil.copytree(C / n, Path(t) / n)
    shutil.copy(H / 'view/ClientPlan.java', Path(t) / 'mod/dev/sagatest/client/ClientPlan.java'); run.HERE = Path(t)
    sys.argv = [sys.argv[0], 'client', *(['--only', 'core,magic'] if '--jar' not in sys.argv else []), '--no-hpww', '--seconds', '420', *sys.argv[1:]]; run.main()
