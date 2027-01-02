#!/usr/bin/env python3
"""Proves that every item definition leads to a model that exists, that its textures exist and are readable, and that nothing a player can hold is a flat picture.
  python tools/items_check.py            files only, a few seconds
  python tools/items_check.py --game     also reads all of them with the parsers of the game (needs what tools/build.py needs)
Counts are printed; exit code 1 when something is wrong."""
import json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); import build, lint
MODS, ID = build.MODS, build.MODID
def main():
    class A: mc = deps = jdk = None
    mc, dirs, tool = build.settings(A); jars = [zipfile.ZipFile(j) for j in (mc / 'versions' / build.MC / f'{build.MC}.jar', build.find_dep(dirs, 'four_houses-'))]; bad, files, cache, used, tex, views, most = [], {}, {}, set(), set(), 0, (0, '')
    for f in MODS.glob('*/assets/**/*'):
        if f.is_file(): files['assets/' + f.as_posix().split('/assets/')[1]] = f
    def raw(p):
        if p in files: return files[p].read_bytes()
        return next((z.read(p) for z in jars if p in z.NameToInfo), None)
    def model(i):
        if i not in cache: ns, p = lint.ident(i).split(':'); b = raw(f'assets/{ns}/models/{p}.json'); cache[i] = json.loads(b) if b else None
        return cache[i]
    defs = sorted(k for k in files if k.startswith(f'assets/{ID}/items/'))
    for d in defs:
        j = json.loads(files[d].read_text('utf-8'))
        for v in lint.HELD_VIEWS:
            ids = lint.shown(j['model'], v); views += 1
            for i in ids:
                i = lint.ident(i); used.add(i); w = lint.flatness(i, model)
                if w: bad.append(f'{d} [{v}]: {i} is {w}')
    for i in sorted(used):
        T, el, q, n = {}, None, i, 0
        while q and n < 20:
            m = model(q); n += 1
            if m is None:
                if not q.split(':')[-1].startswith('builtin/'): bad.append(f'{i}: no model {q}')
                break
            T = {**m.get('textures', {}), **T}; el = el or m.get('elements'); q = lint.ident(m['parent']) if 'parent' in m else None
        def name(k):
            while isinstance(k, str) and k.startswith('#'): k = T.get(k[1:])
            return k['sprite'] if isinstance(k, dict) else k
        if not el: bad.append(f'{i}: no elements'); continue
        most = max(most, (len(el), i)); atlas = set()
        for k in {f['texture'] for e in el for f in e['faces'].values()} | ({'#particle'} if 'particle' in T else set()):
            t = name(k)
            if not t: bad.append(f'{i}: texture {k} is not set'); continue
            t = lint.ident(t); ns, p = t.split(':'); b = raw(f'assets/{ns}/textures/{p}.png'); tex.add(t); atlas.add(p.split('/')[0])
            if b is None: bad.append(f'{i}: no texture {t}')
            elif f'assets/{ns}/textures/{p}.png' in files:
                try: im = Image.open(files[f'assets/{ns}/textures/{p}.png']); im.load()
                except Exception as e: bad.append(f'{t}: {e}')
        if len(atlas) > 1: bad.append(f'{i}: textures of more than one atlas {atlas}')
    print(f'{len(defs)} definitions in {views} views -> {len(used)} models -> {len(tex)} textures; most boxes: {most[0]} in {most[1]}'); [print('BAD', b) for b in bad[:60]]; print(len(bad), 'problems')
    code = bool(bad)
    if '--game' in sys.argv:
        out = Path(tempfile.mkdtemp(dir=build.BUILD)); todo = out / 'list.txt'; mods = [p.name for p in MODS.iterdir() if p.is_dir()]
        todo.write_text('\n'.join(str(f) for k, f in sorted(files.items()) if k.endswith('.json') and (k.startswith(f'assets/{ID}/items/') or k.startswith(f'assets/{ID}/models/item/'))), 'utf-8')
        _, cp = build.classpath(A, mods); r = subprocess.run([tool('java'), '-Xmx900m', '-cp', os.pathsep.join(map(str, [*cp, mc / 'versions' / build.MC / f'{build.MC}.jar'])), str(Path(__file__).parent / 'java/ItemsCheck.java'), str(todo)], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=out)
        print('\n'.join(l for l in r.stdout.splitlines() if 'BAD' in l or 'game parsers' in l) or (r.stdout + r.stderr)[-3000:]); code |= r.returncode != 0
    sys.exit(code)
if __name__ == '__main__': main()
