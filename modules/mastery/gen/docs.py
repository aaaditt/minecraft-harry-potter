#!/usr/bin/env python3
"""docs-data.json for the wiki, taken from what ships: lesson files, texts and the numbers in Xp.java. Run after lang.py."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; TOP = ROOT.parent.parent; J = ROOT / 'java/dev/saga/mastery'
lang = json.loads((ROOT / 'assets/hogwarts_saga/lang/en_us.json').read_text('utf-8')); xp = (J / 'Xp.java').read_text('utf-8')
def nums(name): return [round(eval(x), 3) for x in re.search(rf'\b{name} = \{{([^}}]*)\}}', xp).group(1).split(',')]
def const(name): return int(re.search(rf'\b{name} = (\d+)', xp).group(1))
t = lambda k: lang[k.replace(':', '.hogwarts_saga.', 1)]
RANK = 'novice student adept expert master'.split()
teachers = dict(charms=['flitwick'], defence=['crane', 'lupin'], flying=['hooch'], potions=['snape'], herbology=['sprout'], creatures=['hagrid'], astronomy=['sinistra'], transfiguration=['mcgonagall'], duelling=['flitwick'])
notes = json.loads((TOP / 'design/notes.json').read_text('utf-8')); spells = json.loads((TOP / 'design/spells.json').read_text('utf-8'))
def lesson(p):
    d = json.loads(p.read_text('utf-8')); exam = d.get('exam', False); lim = d.get('lives')
    return {'id': p.stem, 'subject': d['subject'], 'kind': 'exam' if exam else 'story variant' if d.get('repeat') else 'lesson', 'number' if not exam else 'rank': d['number'] if not exam else RANK[d['number']], 'greeting': t(f'lesson:{p.stem}.intro'),
            'rounds': [{'game': r['game'], 'text': t(f'lesson:{p.stem}.r{i + 1}'), **({'seconds': r[k]} if (k := 'limit' if 'limit' in r else 'time') in r else {})} for i, r in enumerate(d['rounds'])], **({'mistakes_allowed': lim} if lim else {}),
            'teaches': d.get('teach', []), 'teaches_exceeds': d.get('teach_exceeds', []), 'teaches_outstanding': d.get('teach_outstanding', []), 'real_casts': [c['spell'] for c in d.get('casts', [])]}
data = {'module': 'mastery',
    'xp': {'needed_for_rank': dict(zip(RANK, nums('NEED'))), 'lesson_1_2_3': nums('LESSON')[1:], 'bonus_by_grade_from_lesson_2': dict(zip(('Acceptable', 'Exceeds Expectations', 'Outstanding'), nums('BONUS'))), 'field_note': const('NOTE'), 'practice_cap_per_rank': const('USE_CAP'), 'masteries_before_the_story_ends': const('MASTERIES'), 'lost_on_failure': 0},
    'factors_by_rank': {'cooldown': nums('COOLDOWN'), 'power': nums('POWER'), 'sidestep_cooldown': nums('SIDESTEP'), 'broom_speed': nums('FLY_SPEED'), 'broom_turning': nums('FLY_TURN'), 'boost_length': nums('FLY_LENGTH'), 'boost_refill': nums('FLY_REFILL'), 'potion_time': nums('BREW_TIME'), 'potion_healing': nums('BREW_HEAL'), 'curse_time': nums('CURSE'), 'bow_time': nums('BOW')},
    'subjects': [{'id': s, 'name': t('subject:' + s), 'opens': 'on the first visit to the teacher', 'teachers': [t('teacher:' + x) for x in teachers[s]], 'ranks': {RANK[r]: t(f'mastery:new.{s}.{r}') for r in range(1, 5)},
        'paths': [{'name': t(f'path:{s}.{i}'), 'expert': t(f'path:{s}.{i}.a'), 'master': t(f'path:{s}.{i}.b')} for i in (1, 2)], 'field_notes': [{'id': n, 'text': t(f'note:{s}.{n}'), 'counted_by': v.get('by')} for n, v in notes[s].items()], 'spells': [x['id'] for x in spells if x['subject'] == s]} for s in teachers],
    'lessons': [lesson(p) for p in sorted((ROOT / 'data/hogwarts_saga/lessons').glob('*.json'))],
    'items': [{'id': i, 'name': t('item:' + i), 'text': x} for i, x in {'gillyweed': 'Eat it: water breathing and fast swimming for 4 minutes', 'mandrake': 'Throw it: enemies within 4 blocks are stunned for 2 seconds (6 blocks for a Thornwarden). Carry 3', 'snare_seed': 'Throw it: enemies within 3 blocks are rooted for 4 seconds, once in 30 seconds. Carry 3', 'earmuffs': 'Worn on the head against the cry of a mandrake', 'star_chart': 'A star points to the nearest secret you have not found'}.items()],
    'screens': [{'id': 'skills', 'open_from': ['menu (H)', 'every teacher', 'first rank-up']}]}
(ROOT / 'docs-data.json').write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', 'utf-8'); print(len(data['lessons']), 'lessons,', len(data['subjects']), 'subjects')
