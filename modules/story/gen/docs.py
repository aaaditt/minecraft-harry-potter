#!/usr/bin/env python3
"""docs-data.json for the wiki, taken from what ships: Quests.java, people.json, looks, texts, design/stages.json. Run after text.py."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; TOP = R.parent.parent
L = json.loads((R / 'assets/hogwarts_saga/lang/en_us.json').read_text('utf-8')); P = json.loads((R / 'data/hogwarts_saga/story/people.json').read_text('utf-8')); S = json.loads((TOP / 'design/stages.json').read_text('utf-8')); src = (R / 'java/dev/saga/story/side/Quests.java').read_text('utf-8')
T = lambda k: L.get('story.hogwarts_saga.' + k); worth = {n: int(v) for n, v in re.findall(r'(TWO|THREE) = "knuts\*(\d+)"', src)}
def tasks(id): return [v for k, v in L.items() if k.startswith(f'story.hogwarts_saga.task.{id}.') or k == f'story.hogwarts_saga.task.{id}']
at = [(m.start(), m) for m in re.finditer(r'\bquest\("(\w+)", "([\w:/]+)", (?:Stage\.\w+|null)', src)]; quests = []
for i, (p, m) in enumerate(at):
    body = src[p:at[i + 1][0] if i + 1 < len(at) else src.index('\n    }', p)]; tail = body.rstrip()[:body.rindex(');') + 1]; r = re.findall(r'"((?:spell|item|look|bundle):[\w:/]+(?:\*\d+)?)"', tail[-160:]); k = re.search(r'\b(TWO|THREE)\)\s*$', tail)
    giver = m[2].split('/')[0]; quests.append({'id': m[1], 'opens_after': None, 'giver': giver, 'giver_name': P[giver]['name'] if giver in P else T('label.' + giver.split(':')[-1]), 'tasks': tasks('side_' + m[1]), 'rewards': r + ([f'knuts*{worth[k[1]]}'] if k else [])})
people = [{'id': n, 'name': p['name'], 'size': round(p['box'][1] / 1.9, 2), 'where': [{'from': a, 'to': b, 'marker': c} for a, b, c in p['at']]} for n, p in P.items() if p['body'] and not re.fullmatch(r'eater_\d', n)]
items = [{'id': 'hogwarts_saga:' + k.split('.')[-1], 'name': v, 'text': L.get(k.replace('item.', 'tip.', 1))} for k, v in L.items() if k.startswith('item.')]
d = {'module': 'story', 'stages': [{'id': s['id'], 'title': s['title'], 'spoiler': s['spoiler'], 'tasks': tasks(s['id'])} for s in S], 'side_quests': quests, 'people': people, 'items': items, 'counts': {'scenes': len(json.loads((R / 'data/hogwarts_saga/story/lines.json').read_text('utf-8'))), 'side_quests': len(quests)}}
(R / 'docs-data.json').write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n', 'utf-8'); print(len(d['stages']), 'stages', len(quests), 'quests', len(people), 'people', len(items), 'items'); [print(q['id'], q['giver_name'], q['rewards'], len(q['tasks'])) for q in quests]
