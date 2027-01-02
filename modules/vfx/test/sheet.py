#!/usr/bin/env python3
"""python test/sheet.py [out dir] [bursts spells grey other sky bright bench duel flat fp:<spell,..> orbit:<name,..>]: compiles engine/ (no game needed) and draws the contact sheets."""
import json, os, shutil, subprocess, sys
from pathlib import Path
M = Path(__file__).resolve().parents[1]; ROOT = M.parents[1]; out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'build/vfx-sheets'); cls = out / 'classes'; cls.mkdir(parents=True, exist_ok=True)
local = ROOT / 'build/local.json'; jdk = os.environ.get('SAGA_JDK') or (json.loads(local.read_text('utf-8')).get('jdk') if local.exists() else None) or os.environ.get('JAVA_HOME')
tool = lambda n: str(Path(jdk) / 'bin' / n) if jdk else shutil.which(n)
src = [str(p) for p in (M / 'java/dev/saga/vfx/engine').glob('*.java')] + [str(M / 'test/Sheet.java')]
subprocess.run([tool('javac'), '-encoding', 'UTF-8', '-d', str(cls), *src], check=True)
subprocess.run([tool('java'), '-Djava.awt.headless=true', '-Dvfx=' + str(M), '-cp', str(cls), 'Sheet', str(M / 'assets/hogwarts_saga/textures/fx/atlas.png'), str(out), *sys.argv[2:]], check=True)
