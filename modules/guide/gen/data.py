#!/usr/bin/env python3
"""Writes this module's data from design/*.json and strings.py: advancements, recipes, unlocks, book chapters, story data, English texts, docs-data.json.
Run: python modules/guide/gen/data.py   (Python 3.9+, nothing else). Everything it writes is replaced on each run."""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from strings import BOOK, BRANCHES, CARDS, CHAPTERS, HOW, QUESTS, S

MOD = Path(__file__).resolve().parent.parent
ROOT = MOD.parent.parent
NS = 'hogwarts_saga'
DATA = MOD / 'data' / NS
load = lambda n: json.loads((ROOT / 'design' / f'{n}.json').read_text('utf-8'))
stages, advs, recipes, quests, items = load('stages'), load('advancements'), load('recipes'), load('sidequests'), load('items')
errors = []
lang = {}

def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + '\n', 'utf-8')

def say(key, text):
    if key in lang: errors.append(f'text twice: {key}')
    if not text or text == '-': errors.append(f'empty text: {key}')
    lang[key] = text

def known(kind):
    f = ROOT / 'build' / f'ids-{kind}.json'
    if not f.exists(): return None
    j = json.loads(f.read_text('utf-8'))
    return set(j['item'] if isinstance(j, dict) and 'item' in j else sum(j.values(), []) if isinstance(j, dict) else j)
ids = {'minecraft': known('minecraft'), 'four_houses': known('four_houses'), NS: {i['id'] for i in items}}
def item_ok(i, where):
    ns, p = i.split(':')
    if ids.get(ns) and p not in ids[ns] and i not in ids[ns]: errors.append(f'{where}: unknown item {i}')

for d in ('advancement', 'recipe', 'guide', 'wizard_book'): shutil.rmtree(DATA / d, ignore_errors=True)

# A single unknown item in an advancement or recipe stops every world from loading (26.3 treats both as registry entries). So each file names the
# items of other modules it needs, and is skipped, with only itself missing, if one is not registered.
def needs(*refs):
    own = sorted({r for r in refs if r.split(':')[0] in (NS, 'four_houses')})
    return [{'condition': 'fabric:registry_contains', 'registry': 'minecraft:item', 'values': own}] if own else []

# ---- advancements
have = {a['id'] for a in advs}
major = {s['id'] for s in stages if s['verb'] == 'boss'}
for a in advs:
    key = f'advancement.{NS}.' + a['id'].replace('/', '.')
    say(key, a['title']); say(key + '.desc', a['desc']); item_ok(a['icon'], a['id'])
    if a['parent'] and a['parent'] not in have: errors.append(f'{a["id"]}: no parent {a["parent"]}')
    leaf, plain = a['id'].split('/')[-1], a['id'].startswith('story/') and a['frame'] == 'task'
    # The task line already announces each step of the story, so only the great moments also raise a toast and a chat line.
    show = {'icon': {'id': a['icon']}, 'title': {'translate': key}, 'description': {'translate': key + '.desc'}, 'frame': a['frame'],
            'show_toast': not plain, 'announce_to_chat': a['frame'] != 'task'}
    out, cond = {}, needs(a['icon'])
    if a['id'].startswith('wandlore/'): cond.append({'condition': 'fabric:all_mods_loaded', 'values': ['mr_harry_potterwizardingworld']})
    if cond: out['fabric:load_conditions'] = cond
    if a['parent']: out['parent'] = f'{NS}:{a["parent"]}'
    else: show['background'] = 'hogwarts_saga:gui/advancements/backgrounds/castle'
    out['display'] = show
    out['criteria'] = {c: {'trigger': 'minecraft:impossible'} for c in a['crit']}
    out['requirements'] = [[c] for c in a['crit']]
    put(DATA / 'advancement' / f'{a["id"]}.json', out)
desc = {a['id']: a['desc'] for a in advs}
for i in HOW:
    if i not in have: errors.append(f'HOW names an unknown advancement {i}')
for a in advs:                      # what the journal says about a step that is still open
    i = a['id']
    if i.startswith('story/'): continue
    how = HOW.get(i, a['desc'])
    if re.fullmatch(r'classes/\w+/(student|adept|expert|master)', i):
        before = desc[a['parent']]
        how = before.split('Next: ', 1)[1] if 'Next: ' in before else before
        how = how[0].upper() + how[1:]
    elif i not in HOW and re.match(r'(Next: |You (have|found|own|know) )', a['desc']) and not i.endswith('/notes'): errors.append(f'{i}: needs a line in HOW')
    say(f'guide.{NS}.how.' + i.replace('/', '.'), how)
seen = set()
for a in advs:                      # parents first, so one pass can tell what is open
    if a['parent'] and a['parent'] not in seen: errors.append(f'{a["id"]} comes before its parent')
    seen.add(a['id'])
put(DATA / 'guide/tree.json', [{'id': a['id'], 'parent': a['parent'] or ''} for a in advs])
for b in {a['id'].split('/')[0] for a in advs}:
    if b not in BRANCHES: errors.append(f'no name for branch {b}')
for b, n in BRANCHES.items(): say(f'guide.{NS}.branch.{b}', n)

# ---- recipes and their unlocks
COMMON = {'minecraft:stick', 'minecraft:string', 'minecraft:paper', 'minecraft:sugar', 'minecraft:glass_bottle', '#minecraft:planks'}
for rid, r in recipes.items():
    parts = list(dict.fromkeys(r['key'].values() if 'key' in r else r['ingredients']))
    for i in parts:
        if not i.startswith('#'): item_ok(i, rid)
    item_ok(r['result']['id'], rid)
    cond = {'fabric:load_conditions': needs(r['result']['id'], *parts)}
    put(DATA / 'recipe' / f'{rid}.json', {**cond, **r})
    main = [i for i in parts if i not in COMMON] or parts
    crit = {'has_' + re.sub(r'.*[:/#]', '', i): {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': i}]}} for i in main}
    crit['has_the_recipe'] = {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipes': f'{NS}:{rid}'}}
    put(DATA / 'advancement/recipes' / f'{rid}.json', {**cond, 'parent': 'minecraft:recipes/root', 'criteria': crit, 'requirements': [list(crit)], 'rewards': {'recipes': [f'{NS}:{rid}']}})

# ---- story data for objectives and journal
info = {}
for s in stages:
    g = [{'id': x['id'], 'marker': x['marker'], 'count': int(x['count'])} for x in s['goals']]
    info[s['id']] = {'target': '' if s['target'] == '-' else s['target'], 'minutes': round(float(s['min']) + 0.25), 'rest': bool(s['rest']), 'any': s['goal_mode'] == 'any', **({'goals': g} if g else {})}
    say(f'stage.{NS}.{s["id"]}', s['title'])
    say(f'guide.{NS}.objective.{s["id"]}', s['tease'] if s['spoiler'] and s['tease'] != '-' else s['objective'])
    for x in s['goals']: say(f'guide.{NS}.goal.{s["id"]}.{x["id"]}', re.sub(r' \(flag \w+\)', '', x['text']))
marks = {m['id'] if isinstance(m, dict) else m for m in load('markers')} | {f'secret.{x["id"]}' for x in load('secrets')}
anchors = set(re.findall(r'\b([A-Z_]+)\("(?:castle|grounds|forest)"', (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text('utf-8')))
qout = {}
for q in quests:
    if q['id'] not in QUESTS: errors.append(f'no text for side quest {q["id"]}'); continue
    title, giver, place, what, after, marker, near = QUESTS[q['id']]
    if marker not in marks: errors.append(f'{q["id"]}: unknown marker {marker}')
    if near.upper() not in anchors: errors.append(f'{q["id"]}: unknown anchor {near}')
    qout[q['id']] = {**({} if q['opens'] == '-' else {'opens': q['opens']}), 'marker': marker, 'near': near}
    say(f'guide.{NS}.quest.{q["id"]}', title)
    for k, v in (('giver', giver), ('place', place), ('what', what), ('after', after)): say(f'guide.{NS}.quest.{q["id"]}.{k}', v)
put(DATA / 'guide/story.json', {'stages': info, 'quests': qout})

# ---- fixed texts
for i, c in enumerate(CHAPTERS, 1): say(f'guide.{NS}.chapter.{i}', c)
names = load('cards')
if set(names) != set(CARDS): errors.append(f'cards differ: {set(names) ^ set(CARDS)}')
for i, n in enumerate(names, 1): say(f'guide.{NS}.card.{i}', n); say(f'guide.{NS}.card.{i}.text', CARDS[n])
for k, v in S.items(): say(f'guide.{NS}.{k}', v)

# ---- Wizard's Book chapters (The Four Houses reads them)
for bid, (order, icon, title, pages) in BOOK.items():
    item_ok(icon, bid)
    for t, x in pages:
        if len(x) > 500: errors.append(f'{bid}: page "{t}" has {len(x)} characters')
    put(DATA / 'wizard_book' / f'{bid}.json', {'order': order, 'icon': icon, 'title': {'en': title}, 'pages': [{'type': 'text', 'title': {'en': t}, 'text': {'en': x}} for t, x in pages]})

# no name in the English texts may use the colour or characters the game reads as formatting
for k, v in lang.items():
    if '\u00a7' in v or '%%' in v: errors.append(f'{k}: formatting character')
    if v.replace('%s', '').count('%'): errors.append(f'{k}: stray % sign')
put(MOD / 'assets' / NS / 'lang/en_us.json', dict(sorted(lang.items())))

# ---- facts for the wiki
put(MOD / 'docs-data.json', {
    'module': 'guide',
    'advancements': [{'id': a['id'], 'parent': a['parent'], 'title': a['title'], 'text': a['desc'], 'icon': a['icon'], 'frame': a['frame'], 'criteria': a['crit']} for a in advs],
    'recipes': [{'id': k, **v} for k, v in recipes.items()],
    'chapters': [{'number': i, 'title': c, 'stages': [{'id': s['id'], 'title': s['title'], 'spoiler': s['spoiler'], 'objective': s['objective'], 'minutes': float(s['min']), 'rest': s['rest']} for s in stages if s['id'].startswith(f'c{i}_')]} for i, c in enumerate(CHAPTERS, 1)],
    'side_quests': [{'id': k, 'title': v[0], 'giver': v[1], 'place': v[2], 'task': v[3], 'opens_after': next(None if q['opens'] == '-' else q['opens'] for q in quests if q['id'] == k)} for k, v in QUESTS.items()],
    'cards': [{'number': i, 'name': n, 'text': CARDS[n]} for i, n in enumerate(names, 1)],
    'keys': [{'key': 'H', 'does': 'menu'}, {'key': 'J', 'does': 'journal'}, {'key': 'Y', 'does': 'point something out; yes, while a question is on screen'}, {'key': 'N', 'does': 'no, while a question is on screen'}],
    'settings': {'file': 'config/hogwarts_saga.json', 'options': [k[9:] for k in S if re.fullmatch(r'settings\.(?!on|off|reset|hint)\w+', k)]},
})
if errors: sys.exit('guide data:\n  ' + '\n  '.join(errors))
print(f'{len(advs)} advancements, {len(recipes)} recipes with unlocks, {len(stages)} stages, {len(qout)} side quests, {len(BOOK)} book chapters, {len(lang)} texts')
