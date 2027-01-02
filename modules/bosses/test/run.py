"""Checks the bosses in a bare JVM, without starting the game: python modules/bosses/test/run.py [work folder]. Same settings as tools/build.py."""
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
for name in ("BossCheck",):
    r = subprocess.run([java('java'), '--enable-native-access=ALL-UNNAMED', f'@{args}', name, str(HERE.parent)], cwd=work, capture_output=True, text=True); bad |= r.returncode
    print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'WARN' not in l)[-6000:])
# every word, sound and picture that the code asks for exists, and nothing is written that nobody asks for
import re
A = HERE.parent / 'assets/hogwarts_saga'; code = {p.stem: p.read_text('utf-8') for p in (HERE.parent / 'java').rglob('*.java')}; lang = json.loads((A / 'lang/en_us.json').read_text('utf-8')); snd = json.loads((A / 'sounds.json').read_text('utf-8')); need = set(); B = 'bosses.hogwarts_saga.'
fights = {c: i.lower() for i, c in re.findall(r'fight\(BossId\.(\w+), (\w+)::new\)', code['SagaBosses'])}; need |= {B + 'who.' + w for t in code.values() for w in re.findall(r'say\([^;]*?, "(\w+)", "\w+"\)', t)} | {B + i for i in fights.values()} | {f'{B}{i}.joined' for i in fights.values()}
strings = lambda x: re.findall(r'"(\w+)"', x)
for c, i in fights.items():
    t = code[c]
    for x in re.findall(r'\bsay\(((?:[^(),]|\([^()]*\))+),', t):
        for k in strings(x): need |= {f'{B}{i}.{k}{n}' for n in range(3)} if k == 'shout' else {f'{B}{i}.{k}{w}' for w in re.findall(r'"(\w+)"', re.search(r'who = \{(.*?)\}', t)[1])} if k == 'call_' else {f'{B}{i}.{k}{w}' for w in ('bram', 'ottilie')} if k == 'saved_' else {f'{B}{i}.{k}'}
    for x in re.findall(r'\bword\("(\w+)"\)', t): need.add(f'{B}{i}.{x}')
for t in code.values():
    for x in re.findall(r'\bhint\(([^;]*?)\);', t): need |= {B + 'hint.' + k for k in strings(x)}
need |= {f'{B}troll.now{n}' for n in range(3)} | {B + 'hint.taps', B + 'dementors.silver'} | {f'{B}voldemort_final.{k}' for k in 'elder1 elder2 keep break return kept broken returned'.split()} | {f'{B}modifier.{m}' for m in strings(re.search(r'MODIFIERS = List\.of\((.*?)\)', code['Trophies'])[1])} | {B + k for k in 'raising kneel kneel_alone best time trophy'.split()}
need |= {B + 'who.' + w for w in re.findall(r'"(\w+)"', re.search(r'who = \{(.*?)\}', code['FinalFight'])[1])}; need.discard(B + 'hint.'); have = {k for k in lang if k.startswith(B)}
names = {'bosses.' + n for n in re.findall(r'= s\("(\w+)"\)', code['BossSounds'])} | {'bosses.music.' + n for n in strings(re.search(r'TRACKS = List\.of\((.*?)\)', code['BossSounds'])[1])}; files = {p.stem for p in (A / 'sounds/bosses').glob('*.ogg')}; used = {(x if isinstance(x, str) else x['name']).split('/')[-1] for e in snd.values() for x in e['sounds']}
for what, a_, b_ in (('texts missing', need, have), ('texts never used', have, need), ('sounds missing', names, set(snd)), ('sounds never used', set(snd), names), ('sound files missing', used, files), ('sound files unused', files, used), ('subtitles missing', {e['subtitle'] for e in snd.values() if 'subtitle' in e}, set(lang))):
    if a_ - b_: print('FAIL', what, sorted(a_ - b_)); bad = 1
print(len(need), 'texts,', len(names), 'sounds checked'); sys.exit(bad)
