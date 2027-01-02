#!/usr/bin/env python3
"""The people: name, where they stand when no scene needs them, how they look. Writes data/.../story/people.json (server) and assets/.../story/looks.json (client).
Spot: (first stage, last stage, marker). Look: skin, hair colour and shape, robe, trim, accent, extras."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; MOD = HERE.parent; NS = 'hogwarts_saga'
S, E = 'c1_letter', 'c8_after'
PALE, FAIR, TAN, BROWN, DARK, SALLOW, GREY = 'F1D3BE', 'E8BE9E', 'C99168', '9A6240', '6B422C', 'DCC79A', 'C9CDD2'
P = {}
def p(id, name, spots=(), skin=FAIR, hair='5A3A22', cut='short', robe='2A2A33', trim='8A8A96', accent='C9A24A', **kw):
    if isinstance(spots, str): spots = [(S, E, spots)]
    P[id] = dict(name=name, at=[list(x) for x in spots], look=dict(skin=skin, hair=hair, cut=cut, robe=robe, trim=trim, accent=accent, **kw))
def voice(id, name): P[id] = dict(name=name, at=[], look=None)
voice('narrator', ''); voice('glass', 'A voice in the glass'); voice('nobody', 'Passer-by'); voice('diary', 'The diary'); voice('merfolk', 'Merfolk'); voice('porter', 'Porter'); voice('passer', 'Passer-by'); voice('patient', 'A voice behind the door')
voice('door_gryffindor', 'The portrait'); voice('door_hufflepuff', 'The barrel'); voice('door_ravenclaw', 'The bronze eagle'); voice('door_slytherin', 'The wall'); voice('aragog', 'Aragog'); voice('nagini', 'Nagini'); voice('gargoyle', 'The gargoyle'); voice('osric', 'Sir Osric Penhale')
# ---- the friends
p('ottilie', 'Ottilie Finch', [('c1_charms', 'c2_flight', 'npc.ottilie.library'), ('c3_match', E, 'npc.ottilie.library')], PALE, 'B4562A', 'bun', '26304E', 'D9C7A0', 'B4562A', scarf='C96F3A', small=1, satchel=1)
p('caspian', 'Caspian Rook', [('c1_charms', 'c5_tower', 'npc.caspian.1'), ('c7_dawn', E, 'npc.caspian.1')], PALE, 'E6DDB8', 'neat', '14161A', 'C3C9CF', '2E6B4A', collar=1, small=1)
p('bram', 'Bram Ashdown', [(S, E, 'quidditch.centre#1')], TAN, '6A4526', 'messy', 'C99A2A', '5A4632', 'F2D27A')
p('imogen', 'Imogen Vale', [(S, 'c7_gates', 'npc.imogen.1')], BROWN, '1C1613', 'tied', '1C2A4E', 'C9A24A', 'E0B84E', badge=1)
p('luna', 'Luna Lovegood', [(S, E, 'npc.luna.1')], PALE, 'EBDD9C', 'long', '7FA6C9', 'F2EBC2', 'D0525A', earrings=1, small=1)
p('neville', 'Neville Longbottom', [(S, E, 'lesson.herbology.start')], FAIR, '4A3524', 'round', '3A3A40', 'A33A2E', '6E8A3A', small=1)
p('fred', 'Fred Weasley', [(S, E, 'npc.fred.1')], FAIR, 'C8501E', 'messy', 'A33A2E', 'E0B040', 'E0B040', letter='F')
p('george', 'George Weasley', [(S, E, 'npc.george.1')], FAIR, 'C8501E', 'messy', '7A2A5A', 'E0B040', 'E0B040', letter='G')
p('lee', 'Lee Jordan', [(S, E, 'npc.lee.1')], DARK, '15100D', 'locks', 'A33A2E', 'E0B040', 'F0E0C0')
p('toby', 'Toby Ashdown', [('c4_maze', E, 'npc.villager.inn')], TAN, '6A4526', 'messy', '6E8AA0', 'F2D27A', 'F2D27A', small=1)
# ---- the teachers
p('crane', 'Professor Crane', [(S, 'c3_lake', 'npc.crane.1')], 'E0CDB4', '8C8470', 'thin', '5F6B58', 'B9AE92', '4A3A2A', gloves='4A3A2A', cloak='4E5A4A', tall=1)
p('lupin', 'Remus Lupin', [('c4_names', E, 'npc.crane.1')], PALE, '8A7454', 'neat', '7A5A3C', '9C9484', 'E8C070', scar=1, patches=1)
p('snape', 'Severus Snape', [(S, 'c5_tower', 'npc.snape.1')], SALLOW, '0E0D10', 'curtain', '101014', '24242C', '3A3A48', cloak='0C0C10', tall=1)
p('mcgonagall', 'Professor McGonagall', 'npc.mcgonagall.1', PALE, '4A4642', 'tied', '1E4A36', '7A2E2E', 'C9A24A', hat='witch', glasses=1, cloak='1A3E2E')
p('flitwick', 'Professor Flitwick', 'npc.flitwick.1', FAIR, 'EDEAE2', 'short', '3E5A9A', 'E0C878', 'E0C878', beard='EDEAE2', small=2)
p('sprout', 'Professor Sprout', 'npc.sprout.1', FAIR, '9A938A', 'messy', '6E5A34', '7E9A3E', 'B06A3A', hat='witch', patches=1)
p('hooch', 'Madam Hooch', 'npc.hooch.1', FAIR, 'C4C8CC', 'spiky', '2C3440', 'E8E8EC', 'E0C040', eyes='E8C83A')
p('sinistra', 'Professor Sinistra', 'npc.sinistra.1', DARK, '14121E', 'tied', '2A2C66', 'C8C8F0', 'E8E0A0', stars=1, hat='witch')
p('hagrid', 'Hagrid', 'npc.hagrid.1', TAN, '2E2018', 'wild', '5A4028', '3A2A1C', '8A6A40', beard='2E2018', cloak='4A3422', tall=3)
p('dumbledore', 'Albus Dumbledore', [(S, 'c5_tower', 'npc.dumbledore.1')], PALE, 'E9E9EE', 'long', '5E3A72', 'C9C9D8', 'E8D27A', beard='E9E9EE', hat='witch', glasses=2, stars=1, tall=1)
p('umbridge', 'Dolores Umbridge', [('c5_decree', 'c5_tournament', 'npc.umbridge.1')], FAIR, '7A5A3C', 'curls', 'E07FA6', 'F6C2D6', 'C84A7A', bow=1, wide=1)
p('filch', 'Argus Filch', 'npc.filch.1', SALLOW, '8E8878', 'thin', '5A5040', '3C352A', '8A7A50', patches=1)
p('pomfrey', 'Madam Pomfrey', 'npc.pomfrey.1', FAIR, '8A8078', 'tied', 'A33A3A', 'F2F2F2', 'F2F2F2', apron='F2F2F2')
# ---- the village and the station
p('ollivander', 'Mr Ollivander', [(S, 'c1_wand', 'npc.ollivander.1'), ('c1_station', E, 'hogsmeade.ollivander')], PALE, 'DADADA', 'wild', '4A4458', '9A8AA8', 'C9A24A', eyes='C8D4DC')
p('rosmerta', 'Madam Rosmerta', 'npc.rosmerta.1', FAIR, 'D8A84A', 'curls', '2E7A6A', 'E8D8A0', 'C9A24A', apron='E8DCC0')
p('flume', 'Ambrosius Flume', 'npc.flume.1', FAIR, 'E8E2D8', 'thin', 'B8405A', 'F2D8A0', '7AC0A0', apron='F6E6EC', wide=1)
p('wendeline', 'Wendeline', 'npc.wendeline.1', BROWN, '2A1C14', 'bun', '6A7E94', 'E8E0D0', 'A88A5A', feathers=1)
p('gladrags', 'Mr Gladrags', 'npc.gladrags.1', TAN, '1A1410', 'neat', '7A3E8A', 'F0C8E0', 'E0C040', collar=1)
p('aberforth', 'Aberforth', 'npc.aberforth.1', PALE, 'B8B4AA', 'long', '5E5648', '8A8070', '6A6A6A', beard='B8B4AA', glasses=1)
p('stationmaster', 'Stationmaster', 'npc.stationmaster.1', FAIR, '6A5A4A', 'short', '1E2A44', 'C23A2E', 'E8C050', hat='cap', beard='6A5A4A')
p('trolley', 'Trolley witch', [], FAIR, 'A8A09A', 'bun', '8A4A3A', 'F2E6CC', 'E0C050', apron='F2E6CC')
p('clerk', 'Night clerk', [('c6_relics', 'c6_relics', 'hogsmeade.gringotts')], 'C9B07A', '3A3428', 'thin', '3A1E22', 'D8B24A', 'D8B24A', small=2, ears=1, collar=1)
p('tansy', 'Tansy', 'npc.house_elf.1', 'C8B49A', '000000', 'bald', 'E8E2D0', 'C96F8A', 'C96F8A', small=2, ears=2, eyes='7AB04A')
p('villager_a', 'Old Marten', 'npc.villager.street#0', TAN, 'A8A49C', 'short', '6A5236', 'B89A6A', '8A3A2A', beard='A8A49C')
p('villager_b', 'Hester Pell', 'npc.villager.street#1', PALE, '7A4A2A', 'bun', '4E6A5A', 'E0D8C0', 'E0D8C0', apron='E0D8C0')
p('villager_c', 'Gwil the baker', 'npc.villager.street#2', FAIR, 'D0A050', 'short', 'B8A890', 'F2F2EA', 'F2F2EA', apron='F2F2EA', wide=1)
p('villager_d', 'Mrs Quill', 'npc.villager.street#3', DARK, '8E8E92', 'curls', '6A3A5A', 'D8B8C8', 'E8D8A0')
# ---- the forest and the ghosts
p('orivane', 'Orivane', 'npc.orivane.1', BROWN, 'D8D4C8', 'long', '6A5236', '3A4A6A', 'E8E0A0', bare=1, stars=1, tall=2)
p('pim', 'Pim', [(S, E, 'lesson.defence.wardrobe#1')], FAIR, '8A6A3A', 'messy', '6A6A5A', '9A9A8A', 'B0A060', small=1, patches=1)
p('myrtle', 'Moaning Myrtle', [('c2_clues', E, 'story.clue_ghost')], GREY, '8E96A0', 'tied', '9AA6B2', 'C8D0D8', 'C8D0D8', glasses=1, ghost=1, small=1)
p('grey_lady', 'The Grey Lady', [(S, E, 'story.trophy_shield')], GREY, 'A0A8B2', 'long', 'A8B4C0', 'D0D8E0', 'D0D8E0', ghost=1)
p('cadmus', 'Sir Cadmus', [(S, E, 'story.trophy_shield#1')], GREY, '9098A2', 'curls', '8C98A6', 'C0CAD4', 'C0CAD4', ghost=1, beard='9098A2', collar=1)
p('ghost_dumbledore', 'Albus Dumbledore', [], GREY, 'E0E4EA', 'long', 'B0B8CC', 'D8DEE8', 'E8ECF4', beard='E0E4EA', glasses=2, ghost=1, tall=1)
p('ghost_snape', 'Severus Snape', [], GREY, '707884', 'curtain', '8A929E', 'A8B0BC', 'A8B0BC', ghost=1, tall=1)
p('ghost_imogen', 'Imogen Vale', [], GREY, '808894', 'tied', 'A0ACC0', 'D0D8E8', 'E8ECF4', badge=1, ghost=1)
# ---- the enemy
p('voldemort', 'Voldemort', [], 'D9DCD2', '000000', 'bald', '16201C', '26342E', '3E5A4A', eyes='B0281E', flat=1, tall=1)
p('lucan', 'Lucan Rook', [], PALE, 'D8D2BC', 'neat', '0E1012', 'B8BEC6', 'B8BEC6', collar=1, cloak='0A0C0E', tall=1)
p('eater', 'Death Eater', [], '0C0C10', '0C0C10', 'hood', '121216', '2A2A32', 'C8C2B0', mask='D8D2C0', cloak='0E0E12')
p('eater_2', 'Death Eater', [], '0C0C10', '0C0C10', 'hood', '121216', '2A2A32', 'C8C2B0', mask='D8D2C0', cloak='0E0E12')
p('eater_3', 'Death Eater', [], '0C0C10', '0C0C10', 'hood', '121216', '2A2A32', 'C8C2B0', mask='D8D2C0', cloak='0E0E12')
p('eater_4', 'Death Eater', [], '0C0C10', '0C0C10', 'hood', '121216', '2A2A32', 'C8C2B0', mask='D8D2C0', cloak='0E0E12')
p('duellist', 'Silver Mask', [], '0C0C10', '0C0C10', 'hood', '16121C', '3A2E4A', 'C8CCD4', mask='B8C0CC', cloak='140E1C', tall=1)
p('shade', 'Shade', [], '1A1C24', '1A1C24', 'hood', '14161E', '2A3040', '6AA0C0', ghost=1, eyes='9FD8F0')
# ---- memories and small parts
p('boy', 'A boy of eleven', [], PALE, '1A1612', 'neat', '3A3E44', '6A6E74', '8A8E94', small=1)
p('young_thale', 'Corvin', [], 'E8D8C2', '8A7A5A', 'messy', '5F6B58', 'B9AE92', 'B9AE92', small=1)
p('friend_thale', 'Corvin', [], 'E8D8C2', '8A7A5A', 'messy', 'C8D0C4', 'E8ECE4', 'E8ECE4', small=1)
p('echo_a', 'A small figure', [], FAIR, '3A2A1E', 'short', '2A2A33', '8A8A96', 'C9A24A', small=1)
p('echo_b', 'A small figure', [], TAN, '1E1814', 'short', '2A2A33', '8A8A96', 'C9A24A', small=1)
p('reflection', 'Your reflection', [], '9AB4C4', '5A7484', 'short', '4A6474', '8AB0C0', '8AB0C0', ghost=1)
p('rival_a', 'Rook\'s Chaser', [], TAN, '2A1E16', 'short', '2E6B4A', 'C3C9CF', 'C3C9CF')
p('rival_b', 'Rook\'s Beater', [], FAIR, '8A5A2A', 'messy', '2E6B4A', 'C3C9CF', 'C3C9CF', wide=1)
p('sleeper', 'A sleeping prefect', [], FAIR, '4A3A2A', 'messy', 'D8D4E8', '8A9AC8', '8A9AC8')
p('firstyear', 'A new first-year', [], BROWN, '1E1612', 'curls', '3A4A5A', 'C8B890', 'C8B890', small=1)
# ---- not people: their own shapes, drawn by the same renderer
p('hat', 'The Sorting Hat', [(S, E, 'story.hat')], '6A4A2E', '4A3220', 'bald', '6A4A2E', '4A3220', '8A6A40', shape='hat')
p('doe', 'The silver doe', [], 'DDEBFF', 'DDEBFF', 'bald', 'DDEBFF', 'FFFFFF', 'FFFFFF', shape='doe', ghost=1)
p('niffler', 'A niffler', [], '2A2622', '2A2622', 'bald', '2A2622', '8A6A50', 'D8B24A', shape='niffler')
STUDENT = [(PALE, 'C9A050', 'long'), (TAN, '3A2618', 'short'), (DARK, '17110E', 'curls'), (FAIR, 'A8481E', 'bun'), (BROWN, '241812', 'neat'), (PALE, '2A2420', 'messy'), (FAIR, '6A4A2A', 'round'), (DARK, '17110E', 'locks'), (TAN, '5A3A22', 'tied'), (PALE, '8A5A32', 'curtain'), (BROWN, '1C1410', 'long'), (FAIR, 'D8B86A', 'spiky')]
HOUSE = ['A33A2E', 'E0B040', '3A5FA8', '2E6B4A']
for i, (sk, ha, cu) in enumerate(STUDENT):
    p(f'student_{i+1}', 'Student', [], sk, ha, cu, '22222A', HOUSE[i % 4], HOUSE[i % 4], scarf=HOUSE[i % 4], small=1, **([dict(glasses=1), dict(satchel=1), dict(earrings=1), dict(plaster=1)][i % 4]))
def main():
    boxes = json.loads((HERE / 'boxes.json').read_text('utf-8')) if (HERE / 'boxes.json').exists() else {}      # width, height, eyes and label of every figure in blocks, measured by body.py
    dump = lambda x: '{\n' + ',\n'.join(json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in x.items()) + '\n}\n'
    (MOD / f'data/{NS}/story').mkdir(parents=True, exist_ok=True); (MOD / f'assets/{NS}/story').mkdir(parents=True, exist_ok=True)
    (MOD / f'data/{NS}/story/people.json').write_text(dump({k: dict(name=v['name'], at=v['at'], body=bool(v['look']), box=boxes.get(k, [.6, 1.9, 1.68, 2.1])) for k, v in P.items()}), 'utf-8', newline='\n')
    (MOD / f'assets/{NS}/story/looks.json').write_text(dump({k: v['look'] for k, v in P.items() if v['look']}), 'utf-8', newline='\n')
    print(len(P), 'people')
if __name__ == '__main__': main()
