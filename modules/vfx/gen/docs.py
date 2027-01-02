#!/usr/bin/env python3
"""Writes docs-data.json for the wiki from the code and data of this module."""
import json, re
from pathlib import Path
M = Path(__file__).resolve().parents[1]; ROOT = M.parents[1]; J = M / 'java/dev/saga/vfx'; load = lambda p: json.loads(p.read_text('utf-8'))
def names(file, start): t = (J / file).read_text('utf-8'); t = t[t.index(start):]; return re.findall(r'"([a-z_]+)"', t[:t.index(');')])
sounds = load(M / 'assets/hogwarts_saga/sounds.json'); lang = load(M / 'assets/hogwarts_saga/lang/en_us.json')
out = {'module': 'vfx',
       'spell_looks': [{'spell': s['id'], 'name': s['name'], 'colour': '#' + s['look']['main'], 'shape': s['look']['shape'], 'motion': s['look']['motion'], 'impact': s['look']['impact'], 'stays': s['look']['residue']} for s in load(ROOT / 'design/spells.json')],
       'effects': {'burst': names('engine/Bursts.java', 'NAMES = '), 'beam': names('engine/Beams.java', 'NAMES = '), 'attach': names('engine/Attachments.java', 'NAMES = '), 'screen': sorted(names('client/ScreenFx.java', 'NAMES = '))},
       'moods': [{k: m[k] for k in ('id', 'sky', 'fog', 'air', 'sound')} for m in load(ROOT / 'design/moods.json')],
       'sounds': [{'id': 'hogwarts_saga:' + k, 'subtitle': lang.get(v.get('subtitle', ''), ''), 'files': len(v['sounds'])} for k, v in sounds.items()]}
(M / 'docs-data.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', 'utf-8'); print({k: len(v) for k, v in out.items() if k != 'module'})
# the design's names must all exist
want = load(ROOT / 'design/effects.json'); print('missing:', {k: sorted(set(re.findall(r'[a-z_]+', ' '.join(v) if isinstance(v, list) else ' '.join(v.keys()) if isinstance(v, dict) else str(v))) - set(out['effects'].get(k, []))) for k, v in want.items() if k in out['effects']})
