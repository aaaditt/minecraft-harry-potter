#!/usr/bin/env python3
"""docs-data.json for the wiki, taken from the code and the shared design. Fails if an item, a spell or a broom has no way to get it in survival. Run after lang.py."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; TOP = ROOT.parent.parent; J = ROOT / 'java/dev/saga/magic'
rd = lambda p: Path(p).read_text('utf-8'); js = lambda p: json.loads(rd(p)); design = lambda n: js(TOP / f'design/{n}.json')
lang = {}
for f in sorted((TOP / 'modules').glob('*/assets/hogwarts_saga/lang/en_us.json')): lang.update(js(f))
items = sorted(p.stem for p in (ROOT / 'assets/hogwarts_saga/items').glob('*.json') if p.stem not in ('beater_bat', 'bench_wand', 'bludger', 'snitch_body', 'snitch_wing'))   # those five are only drawn, nobody holds them
how = {i: [] for i in items}; name = lambda i: lang.get(f'item.hogwarts_saga.{i}') or lang[f'block.hogwarts_saga.{i}']
# shops
shops = []; src = rd(J / 'shop/Shops.java'); unit = dict(G=493, S=29)
def price(s): m = re.fullmatch(r'(?:(\d+) \* )?([GS])', s.strip()); return int(m[1] or 1) * unit[m[2]]
def coins(k): return ' '.join(f'{n} {u}' for n, u in ((k // 493, 'G'), (k % 493 // 29, 'S'), (k % 29, 'K')) if n)
scrolls, brooms = {}, {}
for sid, marker, rest in re.findall(r'add\("(\w+)", "([\w.]+)"(.*?)\);\n', src, re.S):
    goods = []
    for i, p, st in re.findall(r'good\("(\w+)", ([^,)]+)(?:, (\d+))?\)', rest):
        goods.append({'item': i, 'price': coins(price(p)), **({'per_day': int(st)} if st else {})})
        if i in how: how[i].append(f"{lang['shop.hogwarts_saga.' + sid + '.title']}, {coins(price(p))}")
    for s, g, sub, rank in re.findall(r'scroll\("(\w+)", (\d+), ([\w.]+), (\d)\)', rest): goods.append({'spell': s, 'price': g + ' G', **({'subject': sub.split('.')[1].lower(), 'rank': int(rank)} if sub != 'null' else {})}); scrolls[s] = f'scroll, {g} G'
    for b, g in re.findall(r'broom\(BroomType\.(\w+), (\d+)\)', rest): goods.append({'broom': b.lower(), 'price': g + ' G'}); brooms[b.lower()] = g
    shops.append({'id': sid, 'name': lang[f'shop.hogwarts_saga.{sid}.title'], 'place': marker, 'goods': goods})
# recipes, story, bundles
for f in (TOP / 'modules/guide/data/hogwarts_saga/recipe').glob('*.json'):
    i = js(f)['result']['id'].split(':')[1]
    if i in how: how[i].append('crafting table')
gifts = rd(J / 'reward/Gifts.java'); given = {b: re.findall(r'S \+ "(\w+)', r) for b, r in re.findall(r'bundle\("(\w+)", \d+((?:, (?:[SF] \+ )?"[^"]*")*)\)', gifts)}
for st in design('stages'):
    r = json.dumps(st)
    for i in re.findall(r'item:hogwarts_saga:(\w+)', json.dumps([st.get('reward'), st.get('enter')])): how.get(i, []).append(f"story, {st['id']}")
    for b in re.findall(r'bundle:(\w+)', json.dumps([st.get('reward'), st.get('enter')])):
        for i in given.get(b, []): how.get(i, []).append(f"story, {st['id']}")
for i in re.findall(r'new New\("(\w+)"', rd(J / 'potion/SagaPotions.java')): how[i].append('cauldron')
# the rest, each with the line of code that gives it: if that line is gone, this fails
OTHER = {
    'golden_snitch': ('first won match', J / 'quidditch/Prize.java', 'SNITCH'), 'quaffle': ('after the first full match, or the locker at the pitch', J / 'quidditch/Prize.java', 'QUAFFLE'),
    'invisibility_cloak': ('secret: the mirror room', J / 'secret/Secrets.java', 'mirror_room" -> cloak(p)'), 'frog_card': ('inside a chocolate frog', J / 'secret/Cards.java', 'CARD'),
    'house_cup': ('every 500 house points, off the story or after it', J / 'reward/HouseCup.java', 'cup('), 'bouquet': ('spell Orchideous', J / 'spell/Conjured.java', 'BOUQUET'), **{i: ('plates in the Great Hall and the kitchens', TOP / 'modules/creatures/java/dev/saga/creatures/HouseElf.java', i) for i in ('porridge', 'sherry_trifle', 'sunday_roast', 'shepherds_pie', 'treacle_tart')}}
for i, (text, f, word) in OTHER.items():
    if word not in rd(f): sys.exit(f'{i}: "{word}" is not in {f.name} any more')
    how[i].append(text)
bad = [i for i, h in how.items() if not h]
# who really teaches each spell: lessons, story, side quests, secrets, scrolls in the castle, shops, the cursed scrolls
taught = set(scrolls) | set(re.findall(r'cursed\(p, "(\w+)"', rd(J / 'secret/Secrets.java')))
for f in (TOP / 'modules/mastery/data/hogwarts_saga/lessons').glob('*.json'): d = js(f); taught |= {x.removeprefix('spell:') for k in ('teach', 'teach_exceeds', 'teach_outstanding') for x in d.get(k, [])}
for st in design('stages'): taught |= set(re.findall(r'spell:(\w+)', json.dumps([st.get('reward'), st.get('enter')])))
for f in [J / 'secret/Secrets.java', *(TOP / 'modules/story/java').rglob('*.java')]: taught |= set(re.findall(r'"spell:(\w+)"[,);]', rd(f)))
for f in (TOP / 'modules').glob('*/data/hogwarts_saga/saga_map/*.json'): taught |= set(re.findall(r'"scroll\.(\w+)"', rd(f)))
spells = []
for s in design('spells'):
    ways = [s['learn']] + ([scrolls[s['id']]] if s['id'] in scrolls else []); spells.append({'id': s['id'], 'name': lang.get('spell.hogwarts_saga.' + s['id'], s['name']), 'about': lang.get(f"spell.hogwarts_saga.{s['id']}.desc", s['effect']), 'subject': s['subject'], 'from': s['by'], 'cooldown_s': s['cd'], 'better_with_rank': s['ranks'], 'learn': ways})
    if s['id'] not in taught: bad.append('spell ' + s['id'])
if bad: sys.exit('no source in survival: ' + ', '.join(bad))
game = rd(J / 'quidditch/Game.java'); con = lambda n: float(re.search(rf'\b{n} = ([\d.]+)', game)[1])
data = {'module': 'magic', 'items': [{'id': i, 'name': name(i), 'tip': lang.get(f'item.hogwarts_saga.{i}.tip', ''), 'get': list(dict.fromkeys(how[i]))} for i in items], 'spells': spells,
    'combinations': [{'first': b, 'then': a} for a, b in zip(*[iter(re.findall(r'"(\w+)"', re.search(r'PAIRS = Map\.of\((.*?)\);', rd(J / 'spell/Combos.java'))[1]))] * 2)],
    'potions': [{'id': i, 'name': name(i), 'potions_rank': int(r), 'ingredients': [f'{n} {x.lower()}' for x, n in re.findall(r'i\(Items\.(\w+), (\d)\)', rest)], 'stir': st} for i, st, r, rest in re.findall(r'new New\("(\w+)", \w+, "(\w+)", (\d), List\.of\((.*?)\), List\.of', rd(J / 'potion/SagaPotions.java'))],
    'quidditch': {'full_match_s': con('LENGTH') / 20, 'short_match_s': con('SHORT') / 20, 'snitch_after_s': con('SNITCH_AT') / 20, 'goal': con('GOAL'), 'snitch': con('SNITCH'), 'snitch_hold_s': con('CATCH_TICKS') / 20},
    'shops': shops, 'secrets': [{'id': s['id'], 'place': s['place'], 'how': s['how'], 'reward': s['reward']} for s in design('secrets')], 'cards': [lang[f'card.hogwarts_saga.{n}'] if f'card.hogwarts_saga.{n}' in lang else c for n, c in enumerate(design('cards'))],
    'looks': [{'id': k.split('.')[2], 'name': v, 'hint': lang[k + '.hint']} for k, v in lang.items() if re.fullmatch(r'look\.hogwarts_saga\.\w+', k)]}
(ROOT / 'docs-data.json').write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', 'utf-8'); print(f"docs: {len(items)} items, {len(spells)} spells, {len(shops)} shops, every item and spell has a source")
