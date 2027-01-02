#!/usr/bin/env python3
"""Hogwarts Saga build: javac + merge + jar. Python 3.9+ and JDK 25, nothing else.

  python tools/build.py                     full build -> dist/hogwarts-saga-1.0.0.jar
  python tools/build.py --only core,magic   a jar with only these modules (core is always in) -> build/only/, for tests while others are half done
  python tools/build.py --check magic       compile core/api + the named modules only, no jar (safe to run in parallel)
  python tools/build.py --data-only         validate and merge resources without compiling
  python tools/build.py --templates [DIR]   load every structure template with the game's own code (default: modules/)
  python tools/build.py --print-classpath   the compile classpath

Settings, first match wins: argument, environment variable, build/local.json, default.
  --mc    SAGA_MC    mc    game folder holding versions/26.3 and libraries   (default: the platform's .minecraft)
  --deps  SAGA_DEPS  deps  folder(s) with fabric-api, geckolib and four_houses jars, separated like PATH   (default: deps/)
  --jdk   SAGA_JDK   jdk   JDK 25 home                                       (default: JAVA_HOME, then javac on PATH)
"""
import argparse, hashlib, io, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODS, BUILD, DIST = ROOT / 'modules', ROOT / 'build', ROOT / 'dist'
MC, LOADER, VERSION, MODID = '26.3', '0.20.1', '1.0.0', 'hogwarts_saga'
# init order; dev.saga.core.api.SagaModules uses the same list
ORDER = ['core', 'vfx', 'castle', 'grounds', 'forest', 'magic', 'mastery', 'creatures', 'bosses', 'story', 'guide', 'score']
WIN = os.name == 'nt'
MERGED = re.compile(r'^(assets/[^/]+/(lang/[^/]+\.json|sounds\.json)|data/[^/]+/tags/.+\.json)$')
# parts of the design the game reads at runtime, copied unchanged so that they cannot drift apart
DESIGN_FILES = {'design/stages.json': f'data/{MODID}/saga/stages.json'}
IGNORED = {'.ds_store', 'thumbs.db'}
# one owner per global hook: (pattern, owner, what others use)
RESERVED = [(r'\bALLOW_DEATH\b', 'core', 'dev.saga.core.api.Lethal'), (r'\bregisterKeyMapping\b', 'core', 'SagaKeys'), (r'\bclockManager\(\)', 'core', 'SchoolTime')]
MAP_LIMIT = 8_000_000                                   # bytes of all map pieces in the jar, after packing
COLUMN = (16, 48, 16)                                   # largest map template; x and z of its origin lie on a chunk border

def die(msg):
    sys.exit('BUILD FAILED: ' + msg)

def rel(p):
    try: return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError: return str(p)

# ---------- settings and classpath

def settings(a):
    f = BUILD / 'local.json'
    loc = json.loads(f.read_text('utf-8')) if f.exists() else {}
    if WIN: mc = Path(os.environ.get('APPDATA', Path.home())) / '.minecraft'
    elif sys.platform == 'darwin': mc = Path.home() / 'Library/Application Support/minecraft'
    else: mc = Path.home() / '.minecraft'
    pick = lambda k, d: getattr(a, k) or os.environ.get('SAGA_' + k.upper()) or loc.get(k) or d
    jdk = pick('jdk', os.environ.get('JAVA_HOME'))
    exe = '.exe' if WIN else ''
    tool = lambda n: str(Path(jdk) / 'bin' / (n + exe)) if jdk else (shutil.which(n) or die(f'{n} not found; set SAGA_JDK to a JDK 25'))
    return Path(pick('mc', mc)), [Path(x) for x in pick('deps', str(ROOT / 'deps')).split(os.pathsep)], tool

def library_jars(mc):
    meta = mc / 'versions' / MC / f'{MC}.json'
    if not meta.exists(): die(f'{meta} not found. Install Minecraft {MC} once, or set SAGA_MC.')
    out, lib = [], mc / 'libraries'
    for l in json.loads(meta.read_text('utf-8'))['libraries']:
        p = ((l.get('downloads') or {}).get('artifact') or l.get('artifact') or {}).get('path')
        if p and 'natives' not in p and (lib / p).exists(): out.append(lib / p)
    loader = lib / f'net/fabricmc/fabric-loader/{LOADER}/fabric-loader-{LOADER}.jar'
    if not loader.exists(): die(f'fabric-loader {LOADER} not found in {lib}')
    mixin = sorted((lib / 'net/fabricmc/sponge-mixin').glob('0.17.5*/*.jar'))
    if not mixin: die('sponge-mixin 0.17.5 not found in libraries')
    return list(dict.fromkeys(out)), loader, mixin[-1]

def find_dep(dirs, *names):
    hits = [j for d in dirs if d.is_dir() for j in sorted(d.glob('*.jar')) if any(j.name.lower().startswith(n) for n in names)]
    if not hits: die(f'no {names[0]}*.jar in {", ".join(map(str, dirs))}. Set SAGA_DEPS.')
    return hits[-1]

def replace(tmp, dst):
    """Atomic publish; another build may have written (and be reading) the same content already."""
    try: os.replace(tmp, dst)
    except PermissionError:
        if not dst.exists(): raise
        os.unlink(tmp)

def nested(jar, out):
    """Extract META-INF/jars/*.jar once and return their paths."""
    res = []
    with zipfile.ZipFile(jar) as z:
        for n in z.namelist():
            if n.startswith('META-INF/jars/') and n.endswith('.jar'):
                dst = out / Path(n).name
                if not dst.exists() or dst.stat().st_size != z.getinfo(n).file_size:
                    tmp = dst.with_suffix(f'.{os.getpid()}.tmp'); tmp.write_bytes(z.read(n)); replace(tmp, dst)
                res.append(dst)
    return res

def tweakers(jars):
    out = []
    for j in jars:
        with zipfile.ZipFile(j) as z:
            if 'fabric.mod.json' in z.namelist():
                w = json.loads(z.read('fabric.mod.json').decode('utf-8'), strict=False).get('accessWidener')
                if w and w in z.namelist(): out.append(f'{j}!{w}')
    return out

def classpath(a, modules):
    mc, dirs, tool = settings(a)
    libs, loader, mixin = library_jars(mc)
    cp = BUILD / 'cp'; cp.mkdir(parents=True, exist_ok=True)
    fapi, gecko, fh = find_dep(dirs, 'fabric-api-'), find_dep(dirs, 'geckolib-'), find_dep(dirs, 'four_houses-')
    mods = [*nested(fapi, cp), fapi, gecko, fh, *nested(fh, cp)]
    game = mc / 'versions' / MC / f'{MC}.jar'
    own = [t for m in modules for t in sorted((MODS / m).glob('*.classtweaker'))]
    tw = tweakers(mods) + [str(t) for t in own]
    script = ROOT / 'tools/java/Tweak.java'
    h = hashlib.sha256(script.read_bytes() + str((game.stat().st_size, [Path(t).name for t in tw])).encode())
    for t in own: h.update(t.read_bytes())
    dev = cp / f'minecraft-{MC}-dev-{h.hexdigest()[:12]}.jar'
    if not dev.exists():
        for old in cp.glob(f'minecraft-{MC}-dev-*.jar'):
            try:
                import time
                if time.time() - old.stat().st_mtime > 6 * 3600: old.unlink()
            except OSError: pass
        print('preparing', dev.name)
        run([tool('java'), str(script), str(game), str(dev), *tw], 'class tweaks')
    return tool, [dev, *mods, *nested(loader, cp), loader, mixin, *libs]

def run(cmd, what):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    txt = (r.stdout + r.stderr).strip()
    if txt: print(txt)
    if r.returncode: die(what)

# ---------- compile

def compile_java(a, modules, api_only, out):
    srcs = []
    for m in modules:
        base = MODS / m / 'java'
        if m == 'core' and api_only: base = base / 'dev/saga/core/api'
        srcs += sorted(base.rglob('*.java')) if base.exists() else []
    if not srcs: die('no java sources for ' + ', '.join(modules))
    for s in srcs:                      # ownership: dev.saga.<module>
        p = s.relative_to(MODS).parts
        if p[1:5] != ('java', 'dev', 'saga', p[0]): die(f'{rel(s)} must be in package dev.saga.{p[0]}')
        text = s.read_text('utf-8'); code = re.sub(r'//[^\n]*|/\*.*?\*/', '', text, flags=re.S)
        for word, owner, instead in RESERVED:
            if p[0] != owner and re.search(word, code): die(f'{rel(s)}: only module {owner} may use {word}; use {instead}')
        other = {m for m in re.findall(r'\bdev\.saga\.(\w+)\.', code) if m in ORDER} - {p[0]}
        if other - {'core'} or ('core' in other and re.search(r'\bdev\.saga\.core\.(?!api\b)', code)): die(f'{rel(s)}: uses {sorted(other)}; modules may only use dev.saga.core.api')
    tool, cp = classpath(a, modules)
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    q = lambda p: '"' + str(p).replace('\\', '/') + '"'
    args = out.parent / (out.name + '.args')
    args.write_text('\n'.join(['-proc:none', '-parameters', '-g', '-encoding UTF-8', '--release 25', '-Xlint:-options', '-nowarn', '-Xmaxerrs 200',
                               '-d ' + q(out), '-cp ' + q(os.pathsep.join(str(c).replace('\\', '/') for c in cp)), *map(q, srcs)]), 'utf-8')
    run([tool('javac'), '@' + str(args)], 'javac')
    print(f'compiled {len(srcs)} files from {", ".join(modules)}')

# ---------- resources

def no_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d: raise ValueError(f'duplicate key "{k}"')
        d[k] = v
    return d

def load_json(p):
    try: return json.loads(p.read_text('utf-8'), object_pairs_hook=no_dupes)
    except (ValueError, UnicodeDecodeError) as e: die(f'{rel(p)}: {e}')

def merge(name, old, new, src):
    if '/tags/' in name:
        if old.get('replace') or new.get('replace'): die(f'{name}: "replace" is not allowed ({src})')
        return {'values': old.get('values', []) + [v for v in new.get('values', []) if v not in old.get('values', [])]}
    dup = sorted(set(old) & set(new))
    if dup: die(f'{name}: key defined by two modules: {dup[:5]} ({src})')
    return {**old, **new}

def resources(modules):
    files, owner, merged = {}, {}, {}
    for m in modules:
        for kind in ('data', 'assets'):
            base = MODS / m / kind
            for p in sorted(base.rglob('*')) if base.exists() else []:
                if not p.is_file() or p.name.lower() in IGNORED: continue
                n = f'{kind}/' + p.relative_to(base).as_posix()
                if n != n.lower() or ' ' in n: die(f'{rel(p)}: resource names must be lower case without spaces')
                js = load_json(p) if p.suffix in ('.json', '.mcmeta') else None
                if MERGED.match(n):
                    if not isinstance(js, dict): die(f'{rel(p)}: must be an object')
                    merged[n] = merge(n, merged[n], js, rel(p)) if n in merged else js
                elif n in files: die(f'{n} exists in both {owner[n]} and {m}')
                else: files[n], owner[n] = p, m
    clash = set(files) & set(merged)
    if clash: die(f'internal: {clash}')
    for src, dst in DESIGN_FILES.items():
        if (ROOT / src).exists(): files[dst] = ROOT / src; load_json(ROOT / src)
    count = check_map(files)
    if count[0]: print(f'map: {count[0]} columns, {count[1]} markers, {count[2] / 1e6:.2f} MB of templates')
    return files, merged

def nbt_size(p):
    """Size of a structure template, read without the game."""
    import gzip
    b = gzip.decompress(p.read_bytes()); i = b.find(b'\x09\x00\x04size\x03\x00\x00\x00\x03')
    if i < 0: die(f'{rel(p)}: no size tag')
    return tuple(int.from_bytes(b[i + 12 + 4 * k:i + 16 + 4 * k], 'big', signed=True) for k in range(3))

def check_map(files):
    """The map lists of castle, grounds and forest: every template exists, is one chunk column, lies on the chunk grid, and marker names are unique."""
    total, seen, marks = 0, {}, {}
    for n, p in files.items():
        if not re.fullmatch(rf'data/{MODID}/saga_map/\w+\.json', n): continue
        js, m = load_json(p), Path(n).stem
        for t in js.get('templates', []):
            f = files.get(f'data/{MODID}/structure/{t["template"].split(":")[-1]}.nbt')
            if not f: die(f'{n}: no template {t["template"]}')
            size, at = nbt_size(f), (t['x'], t['y'], t['z'])
            if any(s > c for s, c in zip(size, COLUMN)) or at[0] % 16 + size[0] > 16 or at[2] % 16 + size[2] > 16: die(f'{t["template"]}: {size} at {at} must stay inside one chunk and be at most {COLUMN[1]} high')
            # two map modules may share a column at their border (the later list wins where both have a block); one module must not
            if (m, at) in seen: die(f'{t["template"]} and {seen[m, at]} are both placed at {at}')
            seen[m, at] = t['template']; total += f.stat().st_size
        for k in js.get('markers', {}):
            if k in marks and not k.startswith('lamp.'): die(f'marker {k} is in both {marks[k]} and {m}')
            marks[k] = m
    return len(seen), len(marks), total

def pack_map(a, files):
    """Replaces the map's templates by the packed form that core reads (tools/java/Pack.java). Results are kept in build/pack by content, so only changed ones are done again."""
    names = [n for n in files if n.startswith(f'data/{MODID}/structure/') and n.endswith('.nbt')]
    used = {t['template'].split(':')[-1] for n, p in files.items() if re.fullmatch(rf'data/{MODID}/saga_map/\w+\.json', n) for t in load_json(p).get('templates', [])}
    names = [n for n in names if n[len(f'data/{MODID}/structure/'):-4] in used]       # anything else stays an ordinary structure
    if not names: return
    keep = BUILD / 'pack'; keep.mkdir(parents=True, exist_ok=True)
    salt = (ROOT / 'tools/java/Pack.java').read_bytes()
    dst = {n: keep / (hashlib.sha1(salt + files[n].read_bytes()).hexdigest() + '.nbt') for n in names}
    todo = {str(dst[n]): str(files[n]) for n in names if not dst[n].exists()}
    if todo:
        tool, cp = classpath(a, []); jobs = keep / f'jobs-{os.getpid()}.txt'
        jobs.write_text('\n'.join(f'{s}\t{d}' for d, s in todo.items()), 'utf-8')
        try: run([tool('java'), '-Xmx1500M', '-cp', os.pathsep.join(map(str, cp)), str(ROOT / 'tools/java/Pack.java'), str(jobs)], 'packing the map')
        finally: jobs.unlink()
    now = {p.name for p in dst.values()}; old = [p for p in keep.glob('*.nbt') if p.name not in now]
    for p in sorted(old, key=lambda p: p.stat().st_mtime)[:max(0, len(old) - 6000)]: p.unlink(missing_ok=True)
    for n in names: files[f'data/{MODID}/saga_map/' + n[len(f'data/{MODID}/structure/'):]] = dst[n]; del files[n]
    total = sum(p.stat().st_size for p in dst.values()); print(f'map in the jar: {total / 1e6:.2f} MB of {MAP_LIMIT / 1e6:.0f}')
    if total > MAP_LIMIT: die(f'the packed map takes {total / 1e6:.1f} MB, the limit is {MAP_LIMIT / 1e6:.0f}')

def mod_json(modules):
    mixins, tw, parts = [], [], {}
    for m in modules:
        for f in sorted((MODS / m).glob('*.mixins.json')):
            js, exp = load_json(f), f'{MODID}.{m}'
            if not f.name.startswith(exp): die(f'{rel(f)} must be named {exp}[.client].mixins.json')
            if not str(js.get('package', '')).startswith(f'dev.saga.{m}.'): die(f'{rel(f)}: package must start with dev.saga.{m}.')
            for c in js.get('mixins', []) + js.get('client', []) + js.get('server', []):
                src = MODS / m / 'java' / Path(*js['package'].split('.'), *c.split('.')).with_suffix('.java')
                if not src.exists() and '$' not in c: die(f'{rel(f)}: {c} has no source {rel(src)}')
            mixins.append({'config': f.name, 'environment': 'client'} if '.client.' in f.name else f.name); parts[f.name] = f
        tw += [f.read_text('utf-8').splitlines() for f in sorted((MODS / m).glob('*.classtweaker'))]
    js = {'schemaVersion': 1, 'id': MODID, 'version': VERSION, 'name': 'Hogwarts Saga',
          'description': 'A complete wizarding school story: castle, classes, brooms, bosses. Unofficial fan project.', 'authors': ['Hogwarts Saga contributors'],
          'license': 'MIT', 'environment': '*',
          'entrypoints': {'main': ['dev.saga.core.SagaCore::init'], 'client': ['dev.saga.core.client.SagaCoreClient::initClient']},
          'mixins': mixins,
          'depends': {'fabricloader': '>=' + LOADER, 'minecraft': '~' + MC, 'java': '>=25', 'fabric-api': '*', 'geckolib': '>=5.5.7', 'four_houses': '*'},
          'suggests': {'mr_harry_potterwizardingworld': '*'}, 'custom': {'saga:modules': modules}}
    extra = {}
    if tw:
        lines = ['classTweaker v1 official'] + sorted({l for t in tw for l in t[1:] if l.strip() and not l.startswith('#')})
        extra[f'{MODID}.classtweaker'] = '\n'.join(lines) + '\n'; js['accessWidener'] = f'{MODID}.classtweaker'
    return js, parts, extra

def package(modules, classes, dist=DIST):
    files, merged = resources(modules); pack_map(ARGS, files)
    js, parts, extra = mod_json(modules)
    # Entry classes are called by name at runtime, so prove they exist here.
    for m in modules:
        java = MODS / m / 'java/dev/saga' / m
        if any((MODS / m / 'java').rglob('*.java')) and not (java / f'Saga{m.capitalize()}.java').exists(): die(f'module {m} has no dev.saga.{m}.Saga{m.capitalize()}')
        if (java / 'client').is_dir() and not (java / f'client/Saga{m.capitalize()}Client.java').exists(): die(f'module {m} has client code but no client.Saga{m.capitalize()}Client')
    dist.mkdir(parents=True, exist_ok=True)
    jar = dist / f'hogwarts-saga-{VERSION}.jar'; tmp = jar.with_suffix(f'.{os.getpid()}.tmp')
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1).encode('utf-8')
    entries = {'fabric.mod.json': dump(js), **{k: v.encode('utf-8') for k, v in extra.items()}, **{k: dump(v) for k, v in merged.items()}}
    entries.update({k: v.read_bytes() for k, v in parts.items()})
    for f in ('LICENSE', 'LICENSE_four_houses', 'CREDITS.md'):
        if (ROOT / f).exists(): entries[f] = (ROOT / f).read_bytes()
        elif f == 'LICENSE_four_houses':
            with zipfile.ZipFile(find_dep(settings(ARGS)[1], 'four_houses-')) as z: entries[f] = z.read(f)
    for c in classes.rglob('*.class'): entries[c.relative_to(classes).as_posix()] = c.read_bytes()
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted([*entries, *files]):
            i = zipfile.ZipInfo(n, (1980, 2, 1, 0, 0, 0)); i.external_attr = 0o644 << 16
            i.compress_type = zipfile.ZIP_STORED if n.endswith(('.ogg', '.png', '.nbt')) else zipfile.ZIP_DEFLATED
            z.writestr(i, entries[n] if n in entries else files[n].read_bytes())
    os.replace(tmp, jar)
    print(f'{rel(jar)}: {len(entries) + len(files)} files, {jar.stat().st_size / 1e6:.2f} MB')

def templates(a, dirs):
    tool, cp = classpath(a, [])
    cp.append(settings(a)[0] / 'versions' / MC / f'{MC}.jar')      # the dev jar holds classes only
    work = BUILD / 'template-check'; work.mkdir(parents=True, exist_ok=True); report = work / f'report-{os.getpid()}.txt'
    r = subprocess.run([tool('java'), f'-Dreport={report}', '-cp', os.pathsep.join(map(str, cp)), str(ROOT / 'tools/java/TemplateCheck.java'), *(str(Path(d).resolve()) for d in dirs)],
                       cwd=work, capture_output=True, text=True, encoding='utf-8', errors='replace')   # the game writes logs/ into cwd
    if not report.exists(): die('template check did not run\n' + (r.stdout + r.stderr)[-3000:])
    print(report.read_text('utf-8'), end=''); report.unlink()
    if r.returncode: die('templates')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--check', nargs='+', metavar='MODULE'); p.add_argument('--only', metavar='MODULES'); p.add_argument('--data-only', action='store_true'); p.add_argument('--templates', nargs='*', metavar='DIR'); p.add_argument('--print-classpath', action='store_true')
    for o in ('mc', 'deps', 'jdk'): p.add_argument('--' + o)
    ARGS = p.parse_args()
    here = [m for m in ORDER if (MODS / m).is_dir()]
    unknown = [d.name for d in MODS.iterdir() if d.is_dir() and d.name not in ORDER] if MODS.is_dir() else []
    if unknown: die(f'unknown module folders {unknown}')
    if ARGS.print_classpath: print(os.pathsep.join(map(str, classpath(ARGS, here)[1])))
    elif ARGS.templates is not None: templates(ARGS, ARGS.templates or [MODS])
    elif ARGS.only:
        want = {'core', *re.split(r'[,\s]+', ARGS.only)}; bad = sorted(want - set(here))
        if bad: die(f'no such module {bad}')
        mods = [m for m in here if m in want]; tag = '-'.join(mods)
        compile_java(ARGS, mods, False, BUILD / f'only/{tag}-classes'); package(mods, BUILD / f'only/{tag}-classes', BUILD / 'only' / tag)
    elif ARGS.data_only: f, m = resources(here); pack_map(ARGS, f); mod_json(here); print(f'{len(f)} files and {len(m)} merged files are valid')
    elif ARGS.check:
        bad = [m for m in ARGS.check if m not in here]
        if bad: die(f'no such module {bad}')
        mods = [m for m in ORDER if m in ARGS.check or m == 'core']
        compile_java(ARGS, mods, 'core' not in ARGS.check, BUILD / ('check-' + '-'.join(ARGS.check)))
        resources(ARGS.check); mod_json(ARGS.check); print('OK')
    else:
        compile_java(ARGS, here, False, BUILD / 'classes'); package(here, BUILD / 'classes')
