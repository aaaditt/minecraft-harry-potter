#!/usr/bin/env python3
"""Turns gen/text/*.txt into lang/en_us.json and data/.../story/lines.json, and checks them against the scripts in Java.

  key = value            a single text (task.<track>.<beat>, label.<prop>, card.<id>, ...)
  [scene]                then up to 4 lines  who/mood: text   and up to 4 choices  ? text
{name} = the player, {friend} = the other one, {names} = both. Narration is written as glass/neutral or narrator/neutral.
"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; MOD = HERE.parent; NS = 'hogwarts_saga'
MOODS = {'neutral', 'warm', 'stern', 'afraid', 'cold'}
bad = []
def fill(t): return t.replace('%', '%%').replace('{names}', '%3$s').replace('{name}', '%1$s').replace('{friend}', '%2$s')
def load():
    keys, scenes = {}, {}
    for f in sorted((HERE / 'text').glob('*.txt')):
        cur = None
        for i, l in enumerate(f.read_text('utf-8').splitlines(), 1):
            l = l.strip(); where = f'{f.name}:{i}'
            if not l: cur = None if cur is None else cur; continue
            if l.startswith('#'): continue
            if m := re.fullmatch(r'\[([a-z0-9_.]+)\]', l):
                if m[1] in scenes: bad.append(f'{where}: scene {m[1]} twice')
                cur = scenes[m[1]] = {'who': [], 'mood': [], 'text': [], 'choices': []}; continue
            if cur is not None and l.startswith('? '): cur['choices'].append(l[2:]); continue
            if cur is not None and (m := re.fullmatch(r'([a-z0-9_]+)/([a-z]+): (.+)', l)):
                who, mood, t = m.groups()
                if mood not in MOODS: bad.append(f'{where}: mood {mood}')
                if who == 'glass' and mood == 'neutral': who = 'narrator'
                cur['who'].append(who); cur['mood'].append(mood); cur['text'].append(t); continue
            if m := re.fullmatch(r'([a-z0-9_.]+) = (.+)', l):
                if m[1] in keys: bad.append(f'{where}: {m[1]} twice')
                keys[m[1]] = m[2]; continue
            bad.append(f'{where}: cannot read "{l[:60]}"')
    for s, x in scenes.items():
        while len(x['text']) < 4 and max(map(len, x['text']), default=0) > 90:      # long ones become two, cut at the end of a sentence
            i = max(range(len(x['text'])), key=lambda k: len(x['text'][k])); t = x['text'][i]
            cuts = [m.end() for m in re.finditer(r'[.!?]"? ' if len(t) <= 190 else r'[.!?:,]"? ', t) if 18 < m.end() < len(t) - 12]
            if not cuts: break
            c = min(cuts, key=lambda k: abs(k - len(t) / 2) + (25 if t[k - 2] in ',:' else 0)); x['text'][i:i + 1] = [t[:c].strip(), t[c:].strip()]
            x['who'].insert(i, x['who'][i]); x['mood'].insert(i, x['mood'][i])
        for t in x['text']:
            if len(t) > 110: bad.append(f'[{s}] {len(t)} characters: {t[:50]}')
        if not 1 <= len(x['text']) <= 4: bad.append(f'[{s}] has {len(x["text"])} lines')
        if len(x['choices']) > 4: bad.append(f'[{s}] has {len(x["choices"])} choices')
    return keys, scenes
def main():
    keys, scenes = load(); people = json.loads((MOD / f'data/{NS}/story/people.json').read_text('utf-8'))
    for s, x in scenes.items():
        for w in x['who']:
            if w not in people: bad.append(f'[{s}] unknown person {w}')
    lang = {f'story.{NS}.{k}': fill(v) for k, v in keys.items()}; lines = {}
    for s, x in scenes.items():
        for i, t in enumerate(x['text']): lang[f'story.{NS}.{s}.{i}'] = fill(t)
        for i, t in enumerate(x['choices']): lang[f'story.{NS}.{s}.c{i}'] = fill(t)
        lines[s] = {'who': x['who'], 'mood': x['mood'], 'len': [len(t) for t in x['text']], 'choices': len(x['choices'])}
    for w, p in people.items(): lang[f'person.{NS}.{w}'] = p['name']
    more = json.loads((HERE / 'names.json').read_text('utf-8')); lang.update(more)
    (MOD / f'assets/{NS}/lang').mkdir(parents=True, exist_ok=True)
    (MOD / f'assets/{NS}/lang/en_us.json').write_text(json.dumps(lang, ensure_ascii=False, indent=1) + '\n', 'utf-8', newline='\n')
    (MOD / f'data/{NS}/story/lines.json').write_text(json.dumps(dict(sorted(lines.items())), separators=(',', ':')).replace('},"', '},\n"') + '\n', 'utf-8', newline='\n')
    (MOD / f'data/{NS}/story/keys.json').write_text(json.dumps(sorted(keys), indent=0) + '\n', 'utf-8', newline='\n')
    # ---- scripts against texts
    java = ''.join(f.read_text('utf-8') for f in (MOD / 'java').rglob('*.java'))
    used = set(re.findall(r'"((?:c\d_\w+|side|wand|sort|half|favourite|picture|relic|last|hint|whisper|home|absent)\.[a-z0-9_.]+[a-z0-9_])"', java))
    known = set(scenes) | {k for k in keys}
    for u in sorted(used):
        if u not in known and not any(k.startswith(u) for k in known): bad.append(f'Java uses {u}, which has no text')
    n = sum(len(x['text']) for x in scenes.values())
    for b in bad: print('PROBLEM', b)
    print(f'{len(scenes)} scenes, {n} lines, {len(keys)} short texts, {len(people)} people'); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
