#!/usr/bin/env python3
"""Paints every guide screen at several GUI sizes into PNG files, without starting the game, and checks the layout.
Run after `python tools/build.py --check guide`:  python modules/guide/gen/preview.py [output folder]"""
import os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; MOD = ROOT / 'modules/guide'
sys.path.insert(0, str(ROOT / 'tools'))
import build
from types import SimpleNamespace
args = SimpleNamespace(mc=None, deps=None, jdk=None)
tool, cp = build.classpath(args, ['guide'])
game = build.settings(args)[0] / 'versions' / build.MC / f'{build.MC}.jar'
out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'build/guide-preview').resolve(); out.mkdir(parents=True, exist_ok=True)
cp = [ROOT / 'build/check-guide', MOD, *cp, game]
main = sys.argv[2] if len(sys.argv) > 2 else 'Preview'
argfile = out / 'classpath.args'; argfile.write_text('-cp "' + os.pathsep.join(str(c).replace('\\', '/') for c in cp) + '"\n', 'utf-8')
sys.exit(subprocess.run([tool('java'), '-Djava.awt.headless=true', f'@{argfile}', str(MOD / f'test/{main}.java'), str(MOD / 'assets/hogwarts_saga'), str(game), str(out)], cwd=out).returncode)
