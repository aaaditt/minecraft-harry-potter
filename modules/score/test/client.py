#!/usr/bin/env python3
"""python modules/score/test/client.py --work <absolute folder> [--jar x.jar | --only core,score,...] [--seconds 900]
Opens the real game with core's client harness (modules/core/test/run.py, unchanged) and our own steps (client/ClientPlan.java): which music and which voices play where. Almost silent. Needs 4 GB of free memory; one game at a time."""
import re, shutil, sys
from pathlib import Path
M = Path(__file__).resolve().parents[1]; core = M.parent / 'core/test'; sys.path.insert(0, str(core)); import run
a = sys.argv[1:]; work = Path(a[a.index('--work') + 1]).resolve(); stage = work / 'stage'; shutil.rmtree(stage, ignore_errors=True); shutil.copytree(core, stage, ignore=shutil.ignore_patterns('__pycache__')); shutil.copy(M / 'test/client/ClientPlan.java', stage / 'mod/dev/sagatest/client/ClientPlan.java')
f = stage / 'mod/dev/sagatest/client/SagaTestClient.java'; t = f.read_text('utf-8'); old = 'pause(60); shot("title");'; assert t.count(old) == 1; f.write_text(t.replace(old, 'ClientPlan.title();'), 'utf-8'); run.HERE = stage
r = work / 'client/run'; shutil.rmtree(r, ignore_errors=True); r.mkdir(parents=True); (r / 'options.txt').write_text('fullscreen:false\nsoundCategory_master:0.01\nonboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nrenderDistance:8\nguiScale:2\nskipMultiplayerWarning:true\njoinedFirstServer:true\nnarrator:0\nshowSubtitles:true\n')
sys.argv = ['run.py', 'client', '--no-hpww', '--keep', *a]; run.main()
