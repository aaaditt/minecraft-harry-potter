#!/usr/bin/env python3
"""Finds dangling names across all modules without starting the game.

  python tools/lint.py            errors (exit code 1) and, in short, what is still open because a module is unfinished
  python tools/lint.py -v         every open point
  python tools/lint.py --strict   open points count as errors: use this before a release
  python tools/lint.py --only forest,core    only messages about these modules

Checks: map markers, item icons, flat item models (everything a player holds, drops or frames must be solid), models, textures, sounds, text keys, spell and reward ids, field notes, advancements that nobody awards,
HAPPENED names, biome ids, forbidden key bindings, colour and tag, and personal data in shipped files.
Vanilla and Four Houses files are looked up in the jars that tools/build.py finds; without them those references are not checked.
Private words of your own (names, server addresses), one per line in build/private.txt, are searched as well; that file is never shipped."""
import argparse, getpass, json, re, subprocess, sys, zipfile
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import build
ROOT, MODS, ID = build.ROOT, build.MODS, build.MODID
ERR, OPEN = [], []

def err(m, text): ERR.append((m, text))
def todo(m, text): OPEN.append((m, text))
def read(p): return p.read_text('utf-8', 'replace')
def js(p):
    try: return json.loads(read(p))
    except ValueError as e: err(module(p), f'{build.rel(p)}: {e}'); return {}
def module(p):
    r = Path(p).resolve().relative_to(ROOT).parts
    return r[1] if r[0] == 'modules' and len(r) > 1 else r[0]
def design(n): return json.loads(read(ROOT / f'design/{n}.json'))
def ident(s, ns='minecraft'): return s if ':' in s else f'{ns}:{s}'
def walk(x):
    yield x
    for v in x.values() if isinstance(x, dict) else x if isinstance(x, list) else (): yield from walk(v)

NOTE = re.compile(r'//[^\n"]*$|/\*.*?\*/', re.M | re.S)
def load():
    mods = [m for m in build.ORDER if (MODS / m).is_dir()]
    java = {m: {f: NOTE.sub('', read(f)) for f in sorted((MODS / m / 'java').rglob('*.java'))} for m in mods}
    res = defaultdict(dict)                     # path in the jar -> {module: file}
    for m in mods:
        for part in ('assets', 'data'):
            for f in (MODS / m / part).rglob('*'):
                if f.is_file(): res[f.relative_to(MODS / m).as_posix()][m] = f
    return mods, java, res

def outside():
    """Names of all files in the vanilla and Four Houses jars."""
    class A: mc = deps = jdk = None
    try:
        mc, dirs, _ = build.settings(A); jars = [mc / 'versions' / build.MC / f'{build.MC}.jar', build.find_dep(dirs, 'four_houses-')]
        names = set()
        for j in jars:
            with zipfile.ZipFile(j) as z: names.update(z.namelist())
        return names
    except (SystemExit, OSError) as e: print('note: vanilla and Four Houses references are not checked:', e); return None

HELD_VIEWS = ('gui', 'ground', 'fixed', 'on_shelf', 'head', 'firstperson_righthand', 'thirdperson_righthand', 'none')
def shown(d, view):
    """Model ids an item definition can draw in one display context."""
    if isinstance(d, list): return [x for q in d for x in shown(q, view)]
    if not isinstance(d, dict): return []
    t = d.get('type', '').split(':')[-1]
    if t == 'model': return [d['model']]
    if t == 'special': return []
    if t == 'select' and d.get('property', '').split(':')[-1] == 'display_context':
        for c in d['cases']:
            if view in (c['when'] if isinstance(c['when'], list) else [c['when']]): return shown(c['model'], view)
        return shown(d.get('fallback'), view)
    return [x for k, v in d.items() if isinstance(v, (dict, list)) for x in shown(v, view)]
def flatness(id_, get):
    """Why a model is only a picture, or None. get(id): the parsed model file, or None when it cannot be read here."""
    seen = 0
    while id_ and seen < 20:
        i = ident(id_); seen += 1
        if i.split(':')[1] in ('item/generated', 'builtin/generated') or i.split(':')[1].startswith('item/handheld'): return 'drawn as a flat picture (' + i + ')'
        d = get(i)
        if d is None: return None
        if 'elements' in d: thick = [e for e in d['elements'] if min(abs(a - b) for a, b in zip(e['from'], e['to'])) > .01]; return None if thick else 'made of sheets without thickness'
        id_ = d.get('parent')
    return None

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('-v', action='store_true'); p.add_argument('--strict', action='store_true'); p.add_argument('--only', default='')
    a = p.parse_args(); mods, java, res = load(); jar = outside()
    text = {m: '\n'.join(java[m].values()) for m in mods}
    done = lambda m: bool(java.get(m))          # a module without Java has not been written yet
    def exists(kind, folder, id_, end):
        """None: cannot be known here."""
        ns, path = ident(id_).split(':', 1); f = f'{kind}/{ns}/{folder}/{path}{end}'
        if ns == ID or f in res: return f in res
        return f in jar if jar and ns in ('minecraft', 'four_houses') else None

    # ---- markers
    plan = {m['id']: m for m in design('markers')}; maps = {}
    for path, by in res.items():
        if re.fullmatch(rf'data/{ID}/saga_map/\w+\.json', path):
            for m, f in by.items(): maps[m] = js(f)
    placed = {n: m for m, x in maps.items() for n in x.get('markers', {})}
    for n, m in plan.items():
        if n not in placed: (err if m['owner'] in maps else todo)(m['owner'], f'marker {n} is not on the map')
        elif placed[n] != m['owner']: err(placed[n], f'marker {n} belongs to {m["owner"]}')
    for m in mods:
        for f, s in java[m].items():
            for n, tail in re.findall(r'Markers\.(?:pos|path|has)\(\s*"([^"]+)"\s*([+,)])', s):
                known = any(k.startswith(n) for k in {*plan, *placed}) if tail == '+' else n in plan or n in placed
                if not known: err(m, f'{build.rel(f)}: unknown marker {n}')

    # ---- biomes
    biomes = {f'{x[1]}:{x[2]}' for n in [*res, *(jar or ())] if (x := re.fullmatch(r'data/(\w+)/worldgen/biome/([\w/]+)\.json', n))}
    for m, x in maps.items():
        for b in x.get('biomes', []):
            i = ident(b['biome'])
            if i not in biomes and (jar or i.startswith(ID)): err(m, f'saga_map: unknown biome {i}')
    for path, by in res.items():
        if re.match(r'data/\w+/dimension/', path):
            for m, f in by.items():
                for x in walk(js(f)):
                    if isinstance(x, dict) and isinstance(x.get('biome'), str) and ident(x['biome']) not in biomes and (jar or x['biome'].startswith(ID)): err(m, f'{path}: unknown biome {x["biome"]}')

    # ---- items: an item exists once it has an item model definition
    items = {f'{x[1]}:{x[2]}' for n in [*res, *(jar or ())] if (x := re.fullmatch(r'assets/(\w+)/items/([\w/]+)\.json', n))}
    planned = {f'{ID}:{i["id"]}': i['module'] for i in design('items')}
    for i, m in planned.items():
        if i not in items: (err if any(k.startswith(f'assets/{ID}/items/') and m in v for k, v in res.items()) and done(m) and re.search(rf'"{i.split(":")[1]}"', text[m]) else todo)(m, f'item {i} has no assets/{ID}/items file')
    def item(m, where, i):
        i = ident(i)
        if i in items or i == 'minecraft:air': return
        if i in planned: return                 # reported once above
        if i.startswith(ID) or jar and i.startswith(('minecraft:', 'four_houses:')): err(m, f'{where}: unknown item {i}')
    for path, by in res.items():
        for m, f in by.items():
            if path.startswith(f'data/{ID}/recipe/') or path.startswith(f'data/{ID}/advancement/') or path.startswith(f'data/{ID}/loot_table/'):
                x = js(f)
                for k in walk(x):
                    if not isinstance(k, dict): continue
                    if path.startswith(f'data/{ID}/advancement/'):
                        if isinstance(k.get('icon'), dict): item(m, path, k['icon'].get('id', 'air'))
                    elif isinstance(k.get('result'), dict) and 'id' in k['result']: item(m, path, k['result']['id'])
                    elif k.get('type') in ('minecraft:item', 'item') and isinstance(k.get('name'), str): item(m, path, k['name'])

    # ---- no flat things: what a player holds, drops, wears or frames is a solid model
    ours = lambda i: next((js(f) for f in res.get(f'assets/{i.split(":")[0]}/models/{i.split(":")[1]}.json', {}).values()), None)
    for path, by in res.items():
        if re.fullmatch(rf'assets/{ID}/items/[\w/]+\.json', path):
            for m, f in by.items():
                d = js(f).get('model'); bad = {(x, w) for v in HELD_VIEWS for x in shown(d, v) if (w := flatness(x, ours))}
                for x, w in sorted(bad): err(m, f'{path}: {x} is {w}; make it solid with tools/itemkit.py')

    # ---- models, textures, sounds
    for path, by in res.items():
        parts = path.split('/')
        if parts[0] != 'assets' or not path.endswith('.json') or len(parts) < 4: continue
        for m, f in by.items():
            if parts[2] in ('items', 'blockstates'):
                for x in walk(js(f)):
                    if isinstance(x, dict) and isinstance(x.get('model'), str) and exists('assets', 'models', x['model'], '.json') is False: err(m, f'{path}: no model {x["model"]}')
                    if isinstance(x, dict) and isinstance(x.get('base'), str) and exists('assets', 'models', x['base'], '.json') is False: err(m, f'{path}: no model {x["base"]}')
            elif parts[2] == 'models':
                x = js(f); par = x.get('parent')
                if par and not ident(par).startswith('minecraft:builtin/') and exists('assets', 'models', par, '.json') is False: err(m, f'{path}: no parent model {par}')
                for v in x.get('textures', {}).values():
                    v = v.get('sprite') if isinstance(v, dict) else v
                    if isinstance(v, str) and not v.startswith('#') and exists('assets', 'textures', v, '.png') is False: err(m, f'{path}: no texture {v}')
            elif parts[2] == 'particles':
                for v in js(f).get('textures', []):
                    if exists('assets', 'textures/particle', v, '.png') is False: err(m, f'{path}: no particle texture {v}')
            elif parts[2] == 'sounds.json':
                for ev, x in js(f).items():
                    for s in x.get('sounds', []):
                        s = s if isinstance(s, dict) else {'name': s}
                        if s.get('type') != 'event' and ident(s['name']).startswith((ID, 'four_houses')) and exists('assets', 'sounds', s['name'], '.ogg') is False: err(m, f'sound {ev}: no file {s["name"]}.ogg')
    for m in mods:                              # texture paths written out in Java
        for f, s in java[m].items():
            for t in re.findall(r'(?:Saga\.)?\bid\(\s*"(textures/[^"]+\.png)"\s*\)', s):
                if f'assets/{ID}/{t}' not in res: err(m, f'{build.rel(f)}: no file {t}')

    # ---- text keys
    lang, owner = {}, {}
    for path, by in res.items():
        if re.fullmatch(r'assets/\w+/lang/en_us\.json', path):
            for m, f in by.items():
                for k, v in js(f).items(): lang[k] = v; owner[k] = m
    vanilla = json.loads(zipfile.ZipFile(build.settings(type('A', (), dict(mc=None, deps=None, jdk=None)))[0] / 'versions' / build.MC / f'{build.MC}.jar').read('assets/minecraft/lang/en_us.json')) if jar else {}
    ours = re.compile(rf'^({ID}\.|(item|block|entity|biome|advancements?|key|sound|subtitles|tag|itemGroup|death\.attack|effect)\.[\w.]*{ID})')
    def key(m, where, k, more):
        if not ours.match(k): return
        if (any(x.startswith(k) for x in lang) if more else k in lang or k in vanilla): return
        (err if m in owner.values() else todo)(m, f'{where}: no English text for {k}{"..." if more else ""}')
    for m in mods:
        for f, s in java[m].items():
            for k, tail in re.findall(r'(?:translatable|translatableWithFallback|I18n\.get|Language\.getInstance\(\)\.getOrDefault)\(\s*"([^"]+)"\s*([+,)])', s): key(m, build.rel(f), k, tail == '+')
    for path, by in res.items():
        if path.endswith('.json') and not path.startswith('assets'):
            for m, f in by.items():
                for x in walk(js(f)):
                    if isinstance(x, dict) and isinstance(x.get('translate'), str) and 'fallback' not in x: key(m, path, x['translate'], False)
    for i in items:                             # items/<folder>/... are models for displays only, nobody holds them
        if i.startswith(ID + ':') and '/' not in i:
            n = i.split(':')[1].replace('/', '.')
            if f'item.{ID}.{n}' not in lang and f'block.{ID}.{n}' not in lang:
                m = next(iter(res[f'assets/{ID}/items/{i.split(":")[1]}.json'])); (err if m in owner.values() else todo)(m, f'item {i} has no English name')
    for k, v in lang.items():
        # one loose % makes the game show the whole text raw, with its %s
        if re.search(r'\{\w*\}', v) or re.search(r'%(\d+\$)?s', v) and re.search(r'%(?!(\d+\$)?[s%])', v): err(owner[k], f'text {k}: strange placeholder in "{v[:60]}"')

    anchors = MODS / 'core/java/dev/saga/core/api/Anchors.java'
    for n, m in re.findall(r'\b([A-Z_]+)\("(castle|grounds|forest)"', read(anchors)):
        if f'anchor.{ID}.{n.lower()}' not in lang: todo(m, f'place {n} has no name (anchor.{ID}.{n.lower()})')

    # ---- spells and rewards
    spells = {x['id'] for x in design('spells')}
    stages = design('stages'); FORM = re.compile(r'((item|spell|bundle|look):[a-z0-9_:/]+|knuts|points)(\*[1-9]\d*)?')
    paid = defaultdict(set)
    for s in stages:
        for r in re.split(r',\s*', f'{s.get("reward", "-")}, {s.get("enter", "-")}'):
            if r and r != '-': paid[r.split('*')[0]].add(s['id'])
            if r and r != '-' and not FORM.fullmatch(r): err('design', f'stage {s["id"]}: reward "{r}" is not in the reward format')
    for m in mods:
        for f, s in java[m].items():
            for r in re.findall(r'"((?:item|spell|bundle|look):[a-z0-9_:/]+(?:\*\d+)?)"', s):
                kind, _, x = r.split('*')[0].partition(':')
                if kind == 'spell' and x.split(':')[-1] not in spells: err(m, f'{build.rel(f)}: unknown spell in reward {r}')
                if kind == 'item' and ':' in x and not x.endswith(':'): item(m, build.rel(f), x)
    known_rewards = {r for m in mods for r in re.findall(r'Rewards\.register(?:Prefix)?\(\s*"([^"]+)"', text[m])}
    for r, where in sorted(paid.items()):
        kind = r.split(':')[0]
        if kind == 'spell' and r[6:] not in spells: err('design', f'{r}: no such spell')
        elif kind == 'item': item('design', '/'.join(sorted(where)), r[5:])
        elif kind != 'points' and kind != 'spell' and not {r, kind, kind + ':'} & known_rewards: todo('magic', f'nobody registers the reward {r} ({", ".join(sorted(where)[:3])})')

    # ---- field notes, advancements, HAPPENED
    notes = {(s, n): x for s, l in design('notes').items() for n, x in l.items()}
    ids = {n for _, n in notes}
    for m in mods:
        for f, s in java[m].items():
            for sub, n in re.findall(r'Skills\.note\(\s*[^;"]*?Subject\.(\w+)\s*,\s*"([^"]+)"\s*\)', s):
                if (sub.lower(), n) not in notes: err(m, f'{build.rel(f)}: no field note {sub.lower()}/{n}')
    for (s, n), x in notes.items():
        if not re.search(rf'"{re.escape(n)}"', text.get(x['by'], '')): todo(x['by'], f'field note {s}/{n} is never given')
    adv = {x['id']: x for x in design('advancements')}
    data = {path[len(f'data/{ID}/advancement/'):-5] for path in res if path.startswith(f'data/{ID}/advancement/')}
    for n, x in adv.items():
        if n not in data: todo('guide', f'advancement {n} has no file')
        m = x['by'].split(':')[0]; t = text.get(m, ''); last = n.rsplit('/', 1)
        # either written out, or put together from its first part: "story/" + stage
        if not (f'"{n}"' in t or any(re.search(rf'"{re.escape(n[:i])}"\s*\+', t) for i in range(1, len(n) + 1) if n[i - 1] in '/_') or re.search(rf'\+\s*"/{re.escape(last[-1])}"', t)): todo(m, f'advancement {n} is never awarded')
    for m in mods:
        for f, s in java[m].items():
            for n, tail in re.findall(r'\b(?:advance|award|has)\(\s*\w+\s*,\s*"([a-z_0-9]+/[a-z_0-9/]+)"\s*([,)+])', s):
                if n not in adv and not (tail == '+' and any(k.startswith(n) for k in adv)): err(m, f'{build.rel(f)}: unknown advancement {n}')
    names = {x['id']: x['by'] for x in design('happened')}
    pat = {n: re.compile(re.sub(r'<\w+>', r'[\\w./]+', re.escape(n).replace(r'\<', '<').replace(r'\>', '>'))) for n in names}
    fired = set()
    for m in mods:
        for f, s in java[m].items():
            for n, tail in re.findall(r'(?:SagaEvents\.happened|\bhappened|HAPPENED\.invoker\(\)\.on)\(\s*[\w.()]+\s*,\s*"([^"]+)"\s*([,)+])', s):
                hit = [k for k, r in pat.items() if (k.split('<')[0].startswith(n) or n.startswith(k.split('<')[0]) and '<' in k if tail == '+' else r.fullmatch(n))]
                fired.update(hit)
                if not hit: todo(m, f'{build.rel(f)}: HAPPENED "{n}" is not in design/happened.json')
    for n, m in names.items():
        if n not in fired and not re.search(rf'"{re.escape(n.split("<")[0])}', text.get(m, '')): todo(m, f'HAPPENED {n} is never fired')

    # ---- rules of the house
    tracked = shipped()
    for f in tracked:
        if f.suffix.lower() not in TEXT: continue
        s = read(f); m = module(f); code = f.suffix in ('.java', '.json', '.mcfunction')
        if f.name != 'lint.py' and code and m not in ('editions',):
            if re.search(r'DD3D3D\b', s, re.I) and '/compat/' not in f.as_posix(): err(m, f'{build.rel(f)}: colour DD3D3D is reserved for HPWW')
            if 'cannot_be_dropped' in s and '/test/' not in f.as_posix(): err(m, f'{build.rel(f)}: the tag cannot_be_dropped deletes items under HPWW')
        if f.suffix == '.java' and m in mods:
            for k in re.findall(r'(?:GLFW_KEY_|InputConstants\.KEY_)([RGKOQCXLP])\b', s): err(m, f'{build.rel(f)}: key {k} is taken by another mod')
            if '/story/script/' in f.as_posix():
                for x in re.findall(r'(?:new Kind\("\w+", |\.prop\([^,]+, )"(minecraft:\w+)"', s): err(m, f'{build.rel(f)}: {x} is drawn flat in a scene; sculpt it in story/gen/props3d.py')
            if re.search(r'\b(?:sendOverlayMessage|setOverlayMessage|ClientboundSetActionBarTextPacket)\b', NOTE.sub('', s)): err(m, f'{build.rel(f)}: writes to the action bar, which belongs to HPWW')
        if not re.search(r'licen[cs]e|_ofl', f.name, re.I): personal(f, m, s)

    keep = set(filter(None, a.only.split(',')))
    for l in (ERR, OPEN): l[:] = [x for x in dict.fromkeys(l) if not keep or x[0] in keep]
    if a.strict: ERR.extend(OPEN); OPEN.clear()
    for m, t in sorted(ERR): print(f'ERROR [{m}] {t}')
    if a.v:
        for m, t in sorted(OPEN): print(f'open  [{m}] {t}')
    count = defaultdict(int)
    for m, _ in OPEN: count[m] += 1
    if count: print('open until the module is finished:', ', '.join(f'{m} {n}' for m, n in sorted(count.items())), '' if a.v else '(-v lists them)')
    print(f'{len(ERR)} errors, {len(OPEN)} open, {len(tracked)} files read')
    sys.exit(bool(ERR))

TEXT = {'.java', '.json', '.py', '.md', '.txt', '.mcfunction', '.bat', '.ps1', '.sh', '.toml', '.properties', '.html', '.svg', '.fsh', '.vsh', '.classtweaker', '.yml'}
def shipped():
    """Everything git would publish; without git, everything outside build/ and dist/."""
    try:
        r = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-co', '--exclude-standard', '-z'], capture_output=True)
        if r.returncode == 0 and r.stdout: return [f for n in r.stdout.decode('utf-8').split('\0') if n and (f := ROOT / n).is_file()]
    except OSError: pass
    skip = {l.strip().strip('/') for l in (ROOT / '.gitignore').read_text('utf-8').splitlines() if l.strip() and l[0] not in '#*'} if (ROOT / '.gitignore').exists() else set()
    skip |= {'build', 'dist', '.git', '__pycache__'}
    return [f for f in ROOT.rglob('*') if f.is_file() and not any(p in skip for p in f.relative_to(ROOT).parts) and f.relative_to(ROOT).as_posix() not in skip]

HOME = re.compile(r'(?:[A-Za-z]:[\\/]+Users[\\/]+|/home/|/Users/)(?!(?:you|name|user|username|me|public|runner)\b|[<%$\\{])[\w.-]+', re.I)
MAIL = re.compile(r'\b[\w.+-]+@(?!example\.|users\.noreply|anthropic)[\w-]+\.(?:com|org|net|me|io|edu|ae|in|ac|dev)\b')
TOKEN = re.compile(r'\b(?:gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[\w-]{10,}|AIza[\w-]{30,})')
HOST = re.compile(r'\b[\w-]+\.(?:exaroton\.me|aternos\.me|ngrok\.io|duckdns\.org)\b|\b(?!0\.|127\.|10\.|192\.168\.|255\.)(?:\d{1,3}\.){3}\d{1,3}:\d{4,5}\b')
def words():
    f = ROOT / 'build/private.txt'; w = {getpass.getuser().lower()} | ({x.strip().lower() for x in read(f).splitlines()} if f.exists() else set())
    return re.compile(r'(?<![a-z])(?:' + '|'.join(re.escape(x) for x in sorted(w) if len(x) > 3) + r')', re.I) if any(len(x) > 3 for x in w) else re.compile(r'(?!)')
WORDS = None
def personal(f, m, s):
    global WORDS
    WORDS = WORDS or words()
    for what, r in (('home folder', HOME), ('mail address', MAIL), ('secret token', TOKEN), ('server address', HOST), ('private word', WORDS)):
        if x := r.search(s): err(m, f'{build.rel(f)}:{s.count(chr(10), 0, x.start()) + 1}: {what}')
if __name__ == '__main__': main()
