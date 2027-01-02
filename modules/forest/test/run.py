"""Checks the willow in a bare JVM, without starting the game: python modules/forest/test/run.py [work folder]. Same settings as tools/build.py."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
work = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()).resolve(); work.mkdir(parents=True, exist_ok=True)
r = subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--print-classpath'], capture_output=True, text=True, check=True); cp = r.stdout.strip().splitlines()[-1]
dev = [p for p in cp.split(os.pathsep) if p]; mc = Path(os.environ.get('SAGA_MC') or Path(os.environ.get('APPDATA', Path.home())) / '.minecraft') / 'versions/26.3/26.3.jar'
cp = os.pathsep.join([str(work), *(str((ROOT / p).resolve()) for p in dev), str(mc)])
local = ROOT / 'build/local.json'; home = os.environ.get('SAGA_JDK') or (json.loads(local.read_text('utf-8')).get('jdk') if local.exists() else None) or os.environ.get('JAVA_HOME'); java = lambda n: str(Path(home) / 'bin' / n) if home else n
args = work / 'cp.args'; args.write_text('-cp "' + cp.replace('\\', '/') + '"', 'utf-8')
src = [*(HERE.parents[1] / 'core/java').rglob('*.java'), *(HERE.parent / 'java').rglob('*.java'), *HERE.glob('*.java')]; lst = work / 'src.args'; lst.write_text('\n'.join('"' + str(p).replace('\\', '/') + '"' for p in src), 'utf-8')
subprocess.run([java('javac'), '-proc:none', '-nowarn', '-encoding', 'UTF-8', '-d', str(work), f'@{args}', f'@{lst}'], check=True)
bad = 0
for name in ('WillowCheck', 'BlockCheck'):
    r = subprocess.run([java('java'), '--enable-native-access=ALL-UNNAMED', f'@{args}', name, str(HERE.parent)], cwd=work, capture_output=True, text=True); bad |= r.returncode
    print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'WARN' not in l)[-6000:])
sys.exit(bad)
