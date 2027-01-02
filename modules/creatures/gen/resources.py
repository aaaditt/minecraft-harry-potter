"""Writes texts, item models and textures, the bestiary chapter and docs-data.json: python gen/resources.py (needs Pillow). Numbers for the wiki are read from the code."""
import json, re, sys
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode = True
from texts import *
M = Path(__file__).resolve().parents[1]; A, D, J = M / 'assets/hogwarts_saga', M / 'data', M / 'java/dev/saga/creatures'; S = 'hogwarts_saga:'
def write(p, o): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, indent=1, ensure_ascii=False) + '\n', 'utf-8', newline='\n')

# where the texture's most common colour is too dark to tell one egg from the next: shell, spots
SHELL = dict(aragog=('5C4A38', 'E8E8E0'), blast_ended_skrewt=('8C8478', 'FF7A2A'), boggart=('3B3346', 'E86FA0'), centaur=('8C6A48', '2A2F3A'), bowtruckle=('6B4A2C', '8FA04E'), fang=('7A6450', '8E2F2A'), fluffy=('4A342A', 'E8B030'), giant_squid=('8C5A60', 'F0E0C8'), house_elf=('B99B7E', 'F2EAD8'),
             merperson=('4F8C74', 'C9B98A'), owl=('8A6A48', 'F0B030'), peeves=('E05A3C', '4A3A6A'), phoenix=('D8341C', 'FFE08A'), student=('24242E', 'D8A830'), thestral=('3A343C', 'E8E8E0'), unicorn=('F4F2EA', 'D8B860'))
def palette(id):
    """Two colours that make this animal: the most common one, and the common one furthest from it."""
    im = Image.open(A / f'textures/entity/{ {"ghost": "ghost_nick"}.get(id, id) }.png').convert('RGBA'); small = im.convert('RGB').quantize(12); mask = im.getchannel('A').point(lambda a: 255 if a > 40 else 0)
    n = small.histogram(mask)[:12]; pal = small.getpalette(); col = [(n[i], tuple(pal[3 * i:3 * i + 3])) for i in range(min(12, len(pal) // 3)) if n[i] > sum(n) * .03]; col.sort(reverse=True); a = col[0][1]; b = max(col, key=lambda c: sum((x - y) ** 2 for x, y in zip(c[1], a)))[1]
    if id in SHELL: a, b = (tuple(bytes.fromhex(h)) for h in SHELL[id])
    k = lambda c, f: tuple(max(0, min(255, int(v * f + (18 if f > 1 else 0)))) for v in c); return dict(a=a, b=b, h=k(a, 1.25), d=k(a, .45))

def main():
    lang = {}
    for i, n in NAMES.items(): lang[f'entity.hogwarts_saga.{i}'] = n; lang[f'item.hogwarts_saga.{i}_spawn_egg'] = n + ' Spawn Egg'
    lang['entity.hogwarts_saga.peeves_missile'] = 'Something Peeves threw'
    lang |= {'item.hogwarts_saga.peeves_balloon': 'Water Balloon', 'item.hogwarts_saga.peeves_chalk': 'Stick of Chalk'}
    lang |= {f'entity.hogwarts_saga.ghost_{k}': v for k, v in GHOST_NAMES.items()} | {f'line.hogwarts_saga.{k}': v for k, v in LINES.items()} | {f'subtitles.hogwarts_saga.creatures.{k}': v for k, v in SOUNDS.items()} | MESSAGES
    for i, (n, t) in ITEMS.items(): lang[f'item.hogwarts_saga.{i}'] = n; lang[f'item.hogwarts_saga.{i}.tooltip'] = t
    long = [k for k, v in lang.items() if len(v) > 95]; assert not long, f'too long: {long}'
    write(A / 'lang/en_us.json', lang)
    for i in [*ITEMS, *(k + '_spawn_egg' for k in NAMES)]: write(A / f'items/{i}.json', {'model': {'type': 'minecraft:model', 'model': f'{S}item/{i}'}})
    plain = lambda n: {'type': 'minecraft:model', 'model': f'{S}item/{n}'}      # the sketchbook is open while its owner draws; Sketchbook.java sets the number
    write(A / 'items/sketchbook.json', {'model': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': 0, 'fallback': plain('sketchbook'), 'entries': [{'threshold': k, 'model': plain(f'sketchbook_open_{k}')} for k in (1, 2, 3)]}})
    for i in ('peeves_balloon', 'peeves_chalk'): write(A / f'items/{i}.json', {'model': plain(i)})      # what Peeves throws: no items, only models
    import items3d; items3d.main()
    src = {p.stem: p.read_text('utf-8') for p in J.glob('*.java')}
    stats = {m[0]: dict(health=int(m[1]), damage=int(m[2])) for m in re.findall(r'type\("(\w+)", .*?, (\d+), [\d.]+, (\d+)\);', src['Kinds'])}; assert set(stats) == set(NAMES), set(NAMES) ^ set(stats)
    en = lambda t: {'en': t}
    write(D / 'hogwarts_saga/wizard_book/saga_creatures.json', {'order': 71, 'icon': S + 'sketchbook', 'title': en('Creatures of Hogwarts'), 'pages': [{'type': 'text', 'text': en('Who lives in the castle, the lake and the forest. A page is written when you have seen the creature with your own eyes.\n\nWith the Creature Sketchbook in your hand, five quiet seconds make a drawing.')}] +
          [{'type': 'creature', 'entity': S + i, 'title': en(NAMES[i]), 'danger': d, 'health': stats[i]['health'], 'habitat': en(h), 'weakness': en(w), 'text': en(t)} for i, (d, h, w, t) in BOOK.items()]})
    cls = {m[1]: m[0] for m in re.findall(r'EntityType<(\w+)> \w+ = type\("(\w+)"', src['Kinds'])}; immortal = lambda i: 'boolean immortal() { return true; }' in src[cls[i]]
    say = lambda i: BOOK.get(i) or {'thestral': (1, 'Clearing in the forest; in front of the carriages', 'Raw meat', 'Nobody sees it before the night on the Astronomy Tower. Fed with raw meat it carries you, faster in the air than a hippogriff.'), 'student': (0, 'Corridors, halls and courtyard, by the timetable', 'None', 'Twelve faces. They look at spells, cheer for points of their house and wave at housemates.')}[i]
    num = lambda f, r: float(re.search(r, src[f]).group(1))
    write(M / 'docs-data.json', {'module': 'creatures',
        'entities': [{'id': S + i, 'name': n, 'health': stats[i]['health'], 'immortal': immortal(i), 'danger': say(i)[0], 'where': say(i)[1], 'approach': say(i)[2], 'text': say(i)[3]} for i, n in NAMES.items()],
        'items': [{'id': S + 'niffler_treat', 'name': 'Shiny Button', 'text': ITEMS['niffler_treat'][1]}, {'id': S + 'creature_whistle', 'name': 'Silver Whistle', 'text': ITEMS['creature_whistle'][1], 'needs': 'Creatures rank 2'}, {'id': S + 'sketchbook', 'name': 'Creature Sketchbook', 'text': ITEMS['sketchbook'][1], 'needs': 'Creatures rank 1'}],
        'mounts': [{'id': S + 'thestral', 'top_speed_blocks_per_tick': num('Thestral', r'TOP = ([\d.]+)')}], 'limits': {'creatures': int(num('Residents', r'MAX = (\d+)')), 'students': int(num('Students', r'MOST = (\d+)')), 'appear_within': int(num('Residents', r'NEAR = (\d+)')), 'gone_beyond': int(num('Residents', r'FAR = (\d+)'))},
        'ghosts': [{'name': n, 'lines': 16} for n in GHOST_NAMES.values()],
        'events': sorted({f'creature.seen.<id>', 'sketch.<id>'} | {f'creature.{i}.friend' for i in NAMES if re.search(rf'friend\(\w+, "{i}"', ''.join(src.values()))} | {f'creature.{i}.fed' for i in NAMES if f'fed(p, "{i}")' in ''.join(src.values())} | {'creature.hippogriff.friend'} | set(re.findall(r'happened\(\w+, "([a-z_.]+[a-z])"\)', ''.join(src.values())))),
        'tags': {'saga_scene': 'stands still, no behaviour', 'saga_foe': 'attacks people', 'saga_letter': 'owl: brings a letter'}, 'sounds': [f'{S}creatures.{k}' for k in SOUNDS]})
    print(len(lang), 'texts,', len(LINES), 'spoken lines,', len(BOOK), 'book pages')
if __name__ == '__main__': main()
