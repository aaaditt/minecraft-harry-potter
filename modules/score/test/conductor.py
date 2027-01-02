#!/usr/bin/env python3
"""python test/conductor.py: compiles ConductorTest.java against core and this module and runs it. No game."""
import os, subprocess, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[2]; sys.path.insert(0, str(ROOT / 'tools')); import build
class A: mc = deps = jdk = None
mc, dirs, tool = build.settings(A); _, cp = build.classpath(A, ['core', 'score']); libs, loader, mixin = build.library_jars(mc)
with tempfile.TemporaryDirectory() as t:
    src = [ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java', *[H.parent / f'java/dev/saga/score/{n}.java' for n in ('Place', 'Conductor', 'ScoreSounds')], H / 'ConductorTest.java']; c = os.pathsep.join(map(str, [*cp, *libs]))
    subprocess.run([tool('javac'), '-proc:none', '-nowarn', '-implicit:class', '-sourcepath', str(ROOT / 'modules/core/java'), '-d', t, '-cp', c, *map(str, src)], check=True); sys.exit(subprocess.run([tool('java'), '-Xmx300M', '-cp', t + os.pathsep + c, 'ConductorTest']).returncode)
