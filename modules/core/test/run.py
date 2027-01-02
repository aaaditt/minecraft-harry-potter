#!/usr/bin/env python3
"""Runs core's tests in a real server or client, in a work folder of its own.

  python modules/core/test/run.py server [--no-hpww] [--plan NAME] [--keep] [--mem 2G]
  python modules/core/test/run.py net [--mods all]            a server and two clients on this computer; pictures in build/coretest/net/Saga*/client/run/screenshots
  python modules/core/test/run.py client [--seconds 180] [--mods all]     opens a game window; the world is created by the script

Uses the settings of tools/build.py (SAGA_MC, SAGA_DEPS, SAGA_JDK or build/local.json). HPWW's jar is looked for in deps too.
Tests the jar in dist/, or with --only core,magic a jar built from just these modules."""
import argparse, os, shutil, subprocess, sys, time, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'tools'), str(HERE)]; import build, lessonbot

def net(a):
    """A server and two real clients on this computer."""
    me = [sys.executable, __file__]; base = Path(a.work).resolve() / 'net'; base.mkdir(parents=True, exist_ok=True)
    common = ['--mem', a.mem, *(['--no-hpww'] if a.no_hpww else []), *(['--mods', a.mods] if a.mods else [])]
    def go(name, *args): return subprocess.Popen([*me, *args], stdout=open(base / f'{name}.txt', 'w'), stderr=subprocess.STDOUT)
    log = base / 'server/out.txt'; log.unlink(missing_ok=True)
    for n in ('SagaOne', 'SagaTwo'): (base / f'{n}.txt').unlink(missing_ok=True)          # no results of an earlier run
    server = go('server', 'server', '--plan', 'net', '-D', 'sagatest.real=true', '--seconds', str(a.seconds), '--work', str(base), *(['--only', a.only] if a.only else ['--jar', a.jar] if a.jar else []), '--mem', a.mem, *(['--no-hpww'] if a.no_hpww else []))
    while server.poll() is None and not (log.exists() and 'the dimension exists' in log.read_text('utf-8', 'replace')): time.sleep(1)
    clients = []
    for n in ('SagaOne', 'SagaTwo'):
        if server.poll() is None: clients.append(go(n, 'client', '--jar', str(base / 'server/mods/saga.jar'), '--connect', '127.0.0.1:25599', '--name', n, '--work', str(base / n), '--seconds', str(a.seconds), *common)); time.sleep(20)
    for x in (server, *clients): x.wait()
    for n in ('server', 'SagaOne', 'SagaTwo'):
        if (base / f'{n}.txt').exists(): print('==', n); print((base / f'{n}.txt').read_text('utf-8', 'replace')[-5000:])

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('side', choices=['server', 'client', 'net']); p.add_argument('--no-hpww', action='store_true'); p.add_argument('--plan', default='all'); p.add_argument('--keep', action='store_true'); p.add_argument('--connect', default=''); p.add_argument('--name', default='SagaTester')
    p.add_argument('--mem', default='2G'); p.add_argument('--cpus', type=int, default=0, help='pretend to have only so many cores'); p.add_argument('--seconds', type=int, default=300); p.add_argument('--mods', default='', help='all: also every other jar in the deps folders'); p.add_argument('--work', default=str(ROOT / 'build/coretest')); p.add_argument('--jar'); p.add_argument('--only'); p.add_argument('--pack', help='shader pack to switch on (zip), with --mods all')
    p.add_argument('-D', action='append', default=[]); p.add_argument('--nvidia', action='store_true', help='laptops with two graphics chips: ask the driver for the fast one'); p.add_argument('--gui', type=int, default=2, help='GUI scale of the client')
    for o in ('mc', 'deps', 'jdk'): p.add_argument('--' + o)
    a = p.parse_args(); build.ARGS = a
    if a.side == 'net': return net(a)
    mc, dirs, tool = build.settings(a); libs, loader, mixin = build.library_jars(mc)
    asm = [sorted((mc / 'libraries/org/ow2/asm' / n).glob('*/*.jar'))[-1] for n in ('asm', 'asm-analysis', 'asm-commons', 'asm-tree', 'asm-util')]
    libs = [*asm, *[l for l in libs if 'ow2' not in str(l)]]
    game = mc / 'versions' / build.MC / f'{build.MC}.jar'
    work = Path(a.work).resolve() / a.side; run = work / 'run'; mods = work / 'mods'
    if run.exists() and not a.keep: shutil.rmtree(run)
    run.mkdir(parents=True, exist_ok=True); shutil.rmtree(mods, ignore_errors=True); mods.mkdir(parents=True)
    if a.pack:
        for d in ('shaderpacks', 'config'): (run / d).mkdir(exist_ok=True)
        shutil.copy(a.pack, run / 'shaderpacks'); (run / 'config/iris.properties').write_text(f'enableShaders=true\nshaderPack={Path(a.pack).name}\n')
    if a.only:
        r = subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--only', a.only], capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-3000:])
        if r.returncode: sys.exit(1)
        want = {'core', *a.only.replace(',', ' ').split()}; a.jar = ROOT / 'build/only' / '-'.join(m for m in build.ORDER if m in want) / f'hogwarts-saga-{build.VERSION}.jar'
    ours = Path(a.jar).resolve() if a.jar else ROOT / f'dist/hogwarts-saga-{build.VERSION}.jar'
    ours = Path(shutil.copy(ours, mods / 'saga.jar'))          # another build may replace the original meanwhile
    jars = [ours] + [build.find_dep(dirs, n) for n in ('fabric-api-', 'geckolib-', 'four_houses-')]
    if not a.no_hpww: jars.append(build.find_dep([*dirs, *[d.parents[1] / 'h26/mods' for d in dirs if len(d.parents) > 1]], 'harry-potter-wizarding-world-0.4'))
    if a.mods == 'all': jars += [j for d in dirs for j in d.glob('*.jar') if j not in jars and not j.name.startswith('replaymod')]
    out = work / 'classes'; shutil.rmtree(out, ignore_errors=True); out.mkdir()
    _, cp = build.classpath(a, ['core'])
    for src, dst in ((HERE / 'launch', out / 'launch'), (HERE / 'mod', out / 'mod')):
        subprocess.run([tool('javac'), '-proc:none', '-nowarn', '-d', str(dst), '-cp', os.pathsep.join(map(str, [*cp, ours])), *map(str, src.rglob('*.java')), *([str(lessonbot.make(out / 'made'))] if src.name == 'mod' and not a.only else [])]).returncode and sys.exit('test code does not compile')
    with zipfile.ZipFile(mods / 'saga-test.jar', 'w') as z:
        for f in [*(out / 'mod').rglob('*.class')]: z.write(f, f.relative_to(out / 'mod').as_posix())
        for f in (HERE / 'mod').glob('*.json'): z.write(f, f.name)
    jars.append(mods / 'saga-test.jar')
    vm = [tool('java'), '-Xmx' + a.mem, '--enable-native-access=ALL-UNNAMED', '--sun-misc-unsafe-memory-access=allow', '-Dfabric.addMods=' + os.pathsep.join(map(str, jars)), '-Dsagatest.plan=' + a.plan, '-Dsagatest.connect=' + a.connect, '-Dsaga.strict=true', f'-Dsagatest.modules={ROOT / "modules"}', f'-Dsagatest.keep={str(a.keep).lower()}', *['-D' + d for d in a.D], *([f'-XX:ActiveProcessorCount={a.cpus}'] if a.cpus else [])]
    log = work / 'out.txt'
    if a.side == 'server':
        cmd = [*vm, '-cp', os.pathsep.join(map(str, [out / 'launch', loader, mixin, *libs, game])), 'dev.sagalaunch.SagaTestLaunch', '--universe', 'worlds']
    else:
        osn = {'nt': 'windows'}.get(os.name) or ('macos' if sys.platform == 'darwin' else 'linux')
        meta = __import__('json').loads((mc / 'versions' / build.MC / f'{build.MC}.json').read_text('utf-8'))
        nat = [mc / 'libraries' / l['downloads']['artifact']['path'] for l in meta['libraries'] if f'natives-{osn}' in l['name'] and l['name'].endswith('natives-' + osn)]
        libs += [n for n in nat if n.exists()]
        opts = run / 'options.txt'
        if not opts.exists(): opts.write_text('fullscreen:false\nsoundCategory_master:0.0\nonboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nrenderDistance:8\nguiScale:' + str(a.gui) + '\nskipMultiplayerWarning:true\njoinedFirstServer:true\nnarrator:0\n')
        # the arguments and the Java the launcher would use: with a bare java about one client in three died natively in its first frames, without a crash file
        natives = work / 'natives'; natives.mkdir(exist_ok=True)
        for arg in meta['arguments']['jvm']:
            if isinstance(arg, str) and arg != '-cp' and '${classpath}' not in arg and arg not in vm: vm.append(arg.replace('${natives_directory}', str(natives)).replace('${launcher_name}', 'sagatest').replace('${launcher_version}', '1'))
        name = meta['javaVersion']['component']; theirs = next((mc / 'runtime' / name).glob(f'*/{name}/bin/java*'), None) if (mc / 'runtime' / name).exists() else None
        if theirs: vm[0] = theirs.with_name('java.exe' if os.name == 'nt' else 'java')
        cmd = [*vm, '-cp', os.pathsep.join(map(str, [loader, mixin, *libs, game])), 'net.fabricmc.loader.impl.launch.knot.KnotClient', '--username', a.name, '--uuid', '0' * 32, '--accessToken', '0', '--version', build.MC,
               '--gameDir', str(run), '--assetsDir', str(mc / 'assets'), '--assetIndex', meta['assetIndex']['id'], '--width', '1280', '--height', '720']
    with open(log, 'w', encoding='utf-8') as f:
        proc = subprocess.Popen(cmd, cwd=run, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **({'SHIM_MCCOMPAT': '0x800000001'} if a.nvidia else {})})
        try: code = proc.wait(a.seconds)
        except subprocess.TimeoutExpired: proc.kill(); code = 'stopped after the time limit'
    text = log.read_text('utf-8', 'replace'); lines = text.splitlines()
    for l in lines:
        if any(k in l for k in ('PASS ', 'FAIL ', 'SAGATEST', 'HAS ')): print(l[:300] if "HAS adv" not in l else l)
    print('exit', code, '- full log', build.rel(log))
if __name__ == '__main__': main()
