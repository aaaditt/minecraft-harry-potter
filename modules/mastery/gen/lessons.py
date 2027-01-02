#!/usr/bin/env python3
"""Writes data/hogwarts_saga/lessons/*.json and the lesson texts (returned to lang.py). Tuning happens here."""
import json, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CH = dict(subject='charms', room='lesson.charms.floor', face='lesson.charms.board', radius=16, lanes=2)
DF = dict(subject='defence', room='lesson.defence.floor', face='lesson.defence.wardrobe', radius=16, lanes=2)
FL = dict(subject='flying', room='quidditch.centre', face='', radius=170)
PO = dict(subject='potions', room='anchor:potions', face='south', radius=15, lanes=2)
HE = dict(subject='herbology', room='lesson.herbology.start', face='lesson.herbology.pods', radius=36)
CR = dict(subject='creatures', room='lesson.creatures.pen', face='', radius=18)
# the marker lesson.astronomy.orrery is the ornament that hangs over the tower, so the floor is the anchor; north of it are the stairs
AS = dict(subject='astronomy', room='anchor:astronomy', face='south', radius=22)
TR = dict(subject='transfiguration', room='lesson.transfiguration.floor', face='lesson.transfiguration.stand', radius=16, lanes=2)
DU = dict(subject='duelling', room='duelling', face='', radius=18, lanes=1)
FAR = dict(radius=600)
def R(game, text, **k): return ({'game': game, **k}, text)
def cast(spell, model='cushion', **k): return {'spell': spell, 'model': model, **k}
L = {}
def lesson(id, base, number, intro, *rounds, **k): L[id] = ({**base, 'number': number, **k}, intro, rounds)
def exam(id, base, rank, intro, *rounds, **k): L[id] = ({**base, 'number': rank, 'exam': True, **k}, intro, rounds)

# ---------------------------------------------------------------- Charms
lesson('charms_1', CH, 1, 'A light runs from point to point. Let your crosshair meet it there, on the beat. Nothing else to press.',
  R('trace', 'Slowly first. Follow the light with your eyes.', points=5, beat=18, board=True), R('trace', 'Again, a little quicker. The feather goes up with you.', points=6, beat=15, board=True),
  R('trace', 'Now like you mean it. Seven points.', points=7, beat=12, board=True),
  casts=[cast('lumos', 'sign'), cast('wingardium_leviosa', 'feather', lift=True)], teach=['lumos', 'wingardium_leviosa'])
lesson('charms_2', CH, 2, 'This time the shape shows itself once and hides. Remember it, then draw it from memory.',
  R('trace', 'Four points. Watch first, then repeat.', points=4, beat=18, memory=True, board=True), R('trace', 'Five points. The notes help, if you listen.', points=5, beat=17, memory=True, board=True),
  R('trace', 'Six. Do not think about it too hard.', points=6, beat=16, memory=True, board=True), casts=[cast('depulso', 'cushion', push=True)], teach=['depulso', 'alohomora'])
lesson('charms_3', CH, 3, 'Trace while cushions fly at you. Step aside, but keep your eyes on the shape.',
  R('trace', 'One cushion now and then.', points=6, beat=16, cushions=40, board=True), R('trace', 'They are getting the idea.', points=6, beat=15, cushions=30, board=True),
  R('trace', 'All the cushions I have. Good luck!', points=7, beat=14, cushions=24, board=True), teach=['avis'])
exam('charms_exam_2', {**CH, 'room': 'exam.late_corridor', 'face': '', **FAR, 'lanes': 1}, 2, 'The Late Corridor. Three small jobs on the way, one real spell for each. Follow the sparks.',
  R('route', 'Light for the sign, a lift for the weight, a push for the bell.', path='exam.late_corridor', spells=['lumos', 'wingardium_leviosa', 'depulso'], models=['sign', 'weight', 'bell'], time=90), teach=['silencio', 'finite_incantatem'])
exam('charms_exam_3', {**CH, 'lanes': 1}, 3, 'Clean the Hall. Lift a thing with use, look at its basket and send it off with attack.',
  R('sort', 'Twelve things, three baskets, nine must land. The picture above a basket shows what it takes.', things=12, need=9, time=120))
exam('charms_exam_4', {**CH, 'lanes': 1}, 4, 'The Unruly Choir. Six instruments play on their own. Trace the phrase of each and it falls silent. You may slip three times.',
  R('trace', 'They will not hold still for you. Walk with them.', points=4, beat=15, shapes=6, stations=6, time=180), lives=3)
# ---------------------------------------------------------------- Defence
lesson('defence_1', DF, 1, 'Three poses, three answers. Pale ring and a creak: step off the ring. Blue glow and a hum: ward, sneak and use. Gold chest and a bell: attack.',
  R('tell', 'Take your time. Read it, then answer.', tells=6, window=36), R('tell', 'A little faster. Real ones do not wait.', tells=8, window=28), R('tell', 'Last set. You already know all of this.', tells=8, window=22, gap=12),
  teach=['protego', 'expelliarmus'], teach_exceeds=['desmaius'], teach_outstanding=['impedimenta'])
lesson('defence_2', DF, 2, 'This shade is cold. Keep your crosshair on the brightest light and hold on to it, whatever else comes. Three seconds each.',
  R('motes', 'One light. Answer the shade in between.', motes=1, window=36, gap=50), R('motes', 'It moves on when it is tired. Find it again.', motes=2, window=32, gap=40), R('motes', 'Once more. Think of something you would not give away.', motes=2, window=28, gap=32),
  casts=[cast('patronus', 'lantern')], teach=['patronus'], question=True)
lesson('defence_3', DF, 3, 'Two at once now, and one of them lies. The one that flickers is lying: answer the steady one.',
  R('tell', 'One flickers, one stands still. Only the still one means it.', tells=8, window=28, lies=50, open=True), R('tell', 'Two of them, one after the other.', tells=10, window=26, lies=35, overlap=2, gap=22, open=True), R('tell', 'Everything together.', tells=12, window=24, lies=40, overlap=2, gap=18, open=True))
exam('defence_exam_2', {**DF, 'room': 'exam.night_patrol', 'face': '', **FAR, 'lanes': 1}, 2, 'Night Patrol. Walk the dark corridor to its end. Something waits at every corner, and it uses the poses you know. Two hits, no more.',
  R('patrol', 'Follow the sparks. Quietly.', path='exam.night_patrol', window=28, time=120), lives=2)
exam('defence_exam_3', {**DF, 'lanes': 1}, 3, 'Hold the Light. They come from all sides and want the lantern. Turn to the one that comes and answer it. The lantern survives four mistakes.',
  R('guard', 'Listen: the sound tells you where.', tells=20, window=34, gap=18, look='eater'), R('motes', 'One of them is colder than the rest. Hold on to the light.', motes=2, window=32, gap=40), lives=4, teach=['bombarda'])
exam('defence_exam_4', {**DF, 'room': 'story.clearing_landing', 'face': '', 'radius': 40, 'lanes': 1}, 4, 'The Long Night. Three waves in the clearing: many, then liars, then the cold. Five mistakes and it is over.',
  R('guard', 'First wave.', tells=16, window=30, gap=12, look='eater'), R('tell', 'Second wave. Some of them lie.', tells=12, window=26, lies=45, overlap=2, gap=16, open=True, look='eater'), R('motes', 'Third wave. Keep the light.', motes=3, window=26, gap=30), lives=5)
# ---------------------------------------------------------------- Flying
lesson('flying_1', FL, 1, 'Up! Look where you want to go, walk forward to fly. First you stand still in the air, which is harder than it sounds.',
  R('hover', 'Stay in the ring for five seconds. Then put it down on the carpet.'), R('course', 'Eight rings. No hurry.', gates=8), R('course', 'The same eight. Now hurry.', gates=8, limit=45, slack=1.9))
lesson('flying_2', FL, 2, 'These two bludgers aim at where you just were. A sharp turn shakes them off, a dive or a boost loses them.',
  R('course', 'One ball, ten rings.', gates=10, bludgers=1), R('course', 'Two balls, twelve rings.', gates=12, bludgers=2), R('course', 'Fourteen rings, and look alive.', gates=14, bludgers=2, medals=True), teach=['arresto_momentum'])
lesson('flying_3', FL, 3, 'It is small, gold and rude. Stay beside it for a moment and it is yours. Below the red ribbon you brush the grass.',
  R('snitch', 'One catch. Dive to gain speed.', catches=1), R('snitch', 'Twice. It knows you now.', catches=2), radius=130)
exam('flying_exam_2', {**FL, 'room': 'anchor:courtyard', **FAR}, 2, 'Castle Circuit. Round the towers and under the bridge, fourteen gates.',
  R('course', 'Go!', path='path.flying.circuit', gates=14, limit=90, slack=1.5))
exam('flying_exam_3', {**FL, **FAR}, 3, 'Storm Post. Three letters, bad weather. Put each one down within three blocks of its light, and land properly.',
  R('post', 'The wind is only wind.', targets=['anchor:hagrid', 'anchor:courtyard', 'anchor:quidditch'], limit=120))
exam('flying_exam_4', {**FL, 'room': 'anchor:courtyard', **FAR}, 4, 'Three laps against me. I have done this for forty years, so do not feel bad.',
  R('course', 'Ready? No whistle. I am already gone.', path='path.flying.circuit', gates=14, laps=3, ghost=1.25))
# ---------------------------------------------------------------- Potions
lesson('potions_1', PO, 1, 'The smoke shows what the brew wants. Fetch it from the shelf, throw it in. Then follow the arrow round the rim with your eyes, slowly.',
  R('rush', 'Three herbs, two turns of the spoon.', adds=3, turns=2, seconds=14), R('rush', 'Again. This time as if you had been listening.', adds=3, turns=3, seconds=12),
  R('realbrew', 'Now the real thing. Empty hand, open the cauldron, choose the Wiggenweld and stir as it shows. What you need is in your bag.', recipe='wiggenweld_potion'))
lesson('potions_2', PO, 2, 'Fire has moods. When the bubbles stop, feed it: attack the cauldron with empty hands. When it spits, take wood out: use.',
  R('rush', 'Four herbs and a sulking fire.', adds=4, turns=2, seconds=13, heat=True), R('rush', 'Six. Do not look at me, look at the pot.', adds=6, turns=3, seconds=12, heat=True))
lesson('potions_3', PO, 3, 'Two cauldrons. Each can be left alone for a while. Neither can be left alone for long.',
  R('rush', 'Both must be finished.', brews=2, adds=3, turns=2, seconds=13), R('rush', 'And now with fire.', brews=2, adds=3, turns=3, seconds=12, heat=True))
exam('potions_exam_2', {**PO, 'lanes': 1}, 2, 'Blind Tasting. Five bottles without labels. A sip tells you more than the colour. Put each on its stand; one mistake is forgiven.',
  R('taste', 'Use takes a bottle and sips. Look at a stand and use again to put it down.', time=150, far=7.1, near=-1.6))
exam('potions_exam_3', {**PO, 'room': 'exam.forest_gathering', **FAR, 'lanes': 1}, 3, 'Field Kit. No shelves out here: the herbs grow round you. Two brews before the light goes.',
  R('rush', 'First brew.', adds=3, turns=2, seconds=40, shelves='exam.forest_gathering', cauldrons='exam.forest_gathering', field=True, time=150), R('rush', 'Second brew.', adds=3, turns=3, seconds=40, shelves='exam.forest_gathering', cauldrons='exam.forest_gathering', field=True, time=150), teach=['vulnera_sanentur'])
exam('potions_exam_4', {**PO, 'lanes': 1}, 4, 'The Bottled Order. Each patient shows two signs in turn. Both herbs into the pot, attack it to fill a bottle, bring it over. Three wrong cures and I take over.',
  R('order', 'Five patients. They are actors. Probably.', patients=5, time=200, far=7.1), lives=3)
# ---------------------------------------------------------------- Herbology
lesson('herbology_1', HE, 1, 'They rustle: walk. They creak: finish your step. They listen: do not move at all.',
  R('creep', 'Three pods, then back to me.', pods_wanted=3), R('creep', 'Four, a little further in.', pods_wanted=4, skip=1, move=42), R('mandrake', 'Earmuffs on. One mandrake, from its bed to this pot, before it wakes.', pods_wanted=1), teach=['herbivicus'])
lesson('herbology_2', HE, 2, 'Mandrakes, dears. You have eight seconds before one wakes. A little water, with use, calms it once.',
  R('mandrake', 'One.', pods_wanted=1, skip=1), R('mandrake', 'Two, one after the other.', pods_wanted=2, move=42), R('mandrake', 'Three. Mind your ears.', pods_wanted=3, move=40), teach=['relashio'])
lesson('herbology_3', HE, 3, 'At night they barely sleep. But they hate light: attack plants a lantern, and near it you may move. Four lanterns, six seconds each.',
  R('creep', 'One bed.', pods_wanted=3, move=30, spread=20, listen=60, lanterns=4), R('creep', 'The far bed.', pods_wanted=4, skip=2, move=28, spread=16, listen=70, lanterns=4), teach=['lumos_solem'])
exam('herbology_exam_2', {**HE, 'room': 'exam.forest_gathering', 'face': '', **FAR}, 2, 'Forest Gathering. I hold up a drawing beside you; bring me that plant. They come in pairs that look alike.',
  R('gather', 'Look at the leaves, not only at the colour.', wanted=4, time=150), lives=3)
exam('herbology_exam_3', {**HE, 'room': 'anchor:willow', 'face': 'story.willow_knot', 'radius': 60}, 3, 'The Willow. Touch the knot at its foot, or hit it with a bolt from ten blocks, and it will freeze.',
  R('willow', 'It swings at what runs in front of it.', time=180))
exam('herbology_exam_4', HE, 4, 'The Strangling Bed. One white flower at the far end. Some of the vines no longer sleep at all. Three lashes are allowed.',
  R('creep', 'In and out. I will put the kettle on.', pods_wanted=1, skip=7, flower=True, sweepers=3, move=38, spread=20, listen=34, time=180), lives=3)
# ---------------------------------------------------------------- Creatures
lesson('creatures_1', CR, 1, 'Proud, this one. Walk up slowly. When the head goes up, stop. Close enough, you bow: sneak, and look at him.',
  R('bow', 'Easy now.'), R('bow', 'He likes you. Give him something: use.', feed=True), R('bow', 'Climb up and take him round the four marks. Walking beside him counts.', lap=True))
lesson('creatures_2', CR, 2, 'Nifflers run to anything that shines. Throw a coin with attack and lead them into the ring. Stand too close and they bolt.',
  R('niffler', 'Two of them, six coins.', nifflers=2, coins=6), R('niffler', 'Three.', nifflers=3, coins=6), R('niffler', 'Four. Still six coins.', nifflers=4, coins=6))
lesson('creatures_3', CR, 3, 'Somebody frightened the little one. Lead it home, slowly. Head low: kneel down. Ears back: turn away. Nose out: offer food, with use.',
  R('foal', 'Never run. Not once.', legs=6))
exam('creatures_exam_2', {**CR, 'room': 'exam.tracks', **FAR}, 2, 'Tracks. Fresh prints show their toes and a broken twig. Old ones point back at you. Find who made them.',
  R('tracks', 'Eyes on the ground.', path='exam.tracks', time=180), lives=3)
exam('creatures_exam_3', {**CR, 'room': 'exam.sky_gates', **FAR}, 3, 'Sky Rider. He knows the way. You only have to stay on and point him at the gates.',
  R('course', 'Jump to climb. Ten gates.', path='exam.sky_gates', gates=10, mount='hippogriff', limit=120, slack=1.8))
exam('creatures_exam_4', {**CR, 'room': 'story.forest_tracks', **FAR}, 4, 'Beast Speaker. The spiders own this path. No spells. Throw them a lure with attack, and walk while they eat.',
  R('lure', 'They follow the smell, not you. Three touches and I come and fetch you.', path='story.forest_tracks', time=240), lives=3)
# ---------------------------------------------------------------- Astronomy
lesson('astronomy_1', AS, 1, 'Bring each planet over its mark. The outer ring moves the middle one too, the middle ring moves the inner one. Attack turns a dial right, use turns it left.',
  R('orrery', 'Two turns are enough.', turns=2), R('orrery', 'Three.', turns=3), R('orrery', 'Four. Begin with the outer ring.', turns=4))
lesson('astronomy_2', AS, 2, 'A small chart on your left, the sky ahead. One star is missing, too many, or has the wrong colour. Hold your crosshair on it in the sky.',
  R('stars', 'Two charts.', charts=2, stars=7, seconds=24), R('stars', 'Two more, fuller.', charts=2, stars=9, seconds=22), R('stars', 'The last one is unkind.', charts=1, stars=12, seconds=24))
lesson('astronomy_3', {**AS, 'room': 'story.tower_foot', **FAR}, 3, 'No compass tonight. I name a star; it always stands over your next lamp.',
  R('walk', 'Three lamps.', legs=['anchor:courtyard', 'anchor:great_hall', 'anchor:transfiguration']))
exam('astronomy_exam_2', {**AS, **FAR}, 2, 'Moon Door. Three dials are hidden in the castle. Each clue names the place and the sign to set.',
  R('dials', 'Attack turns right, use turns left.', places=['anchor:library', 'anchor:courtyard', 'anchor:owlery'], limit=240))
exam('astronomy_exam_3', {**AS, 'room': 'anchor:forest', **FAR}, 3, 'Centaur Circle. Find their stones by the stars, then set the stones as the sky stands.',
  R('walk', 'Trust the star, not the path.', legs=['exam.circle'], limit=150), R('orrery', 'The stones turn like the orrery does.', turns=5, here='exam.circle', time=150))
exam('astronomy_exam_4', AS, 4, 'The Conjunction. Two orreries, one outer ring between them. Turn it and both sides move.',
  R('conjunction', 'The shared ring first, or you will chase yourself.', turns=6, time=180))
# ---------------------------------------------------------------- Transfiguration
lesson('transfiguration_1', TR, 1, 'Look, remember, rebuild. Attack turns a shape on, sneak and attack turns it back. Use shows you the picture again, and I shall notice.',
  R('pattern', 'Four shapes are different.', cells=4), R('pattern', 'Six.', cells=6), R('pattern', 'All nine.', cells=9, look=8, seconds=45), casts=[cast('reparo', 'goblet_broken', up=1)], teach=['reparo'])
lesson('transfiguration_2', TR, 2, 'The same, as a mirror would show it. Left is right.',
  R('pattern', 'Six shapes, mirrored.', cells=6, mirror=True), R('pattern', 'Seven.', cells=7, mirror=True), R('pattern', 'Nine. Think of your own left hand.', cells=9, mirror=True, look=8, seconds=45), teach=['duro'], teach_exceeds=['evanesco'])
lesson('transfiguration_3', TR, 3, 'Living clay does not stay. When a shape is right, hold your crosshair on it for a second and it is sealed.',
  R('pattern', 'Five shapes, and one wanders now and then.', cells=5, clay=True, seconds=50), R('pattern', 'Nine.', cells=9, clay=True, look=8, seconds=70), casts=[cast('vera_verto', 'stone_rat', up=1)], teach=['vera_verto'])
exam('transfiguration_exam_2', {**TR, 'room': 'exam.gallery', 'face': '', **FAR, 'lanes': 1}, 2, 'Mend the Gallery. Five broken things; above each hangs a portrait that remembers how it was.',
  R('gallery', 'Quickly, before Mr Filch sees it.', path='exam.gallery', limit=120), teach=['geminio'])
exam('transfiguration_exam_3', {**TR, 'lanes': 1}, 3, 'Chess Step. You are the piece above your head. Only its moves carry you to the far side. Stand still on a square to make the move. Four slips.',
  R('chess', 'First crossing.', piece=0, blocks=12), R('chess', 'Second crossing.', piece=1, blocks=8), R('chess', 'Third crossing.', piece=2, blocks=12), lives=4)
exam('transfiguration_exam_4', {**TR, 'lanes': 1}, 4, 'The Changing Room. Thorns and water stop you. Turn one into a bridge and cross. Every twenty seconds the room turns.',
  R('turning', 'Do not fall in love with a bridge.', time=150), lives=5)
# ---------------------------------------------------------------- Duelling
lesson('duelling_1', DU, 1, 'Three moves. Strike, attack, beats a feint. Guard, sneak and use, beats a strike. Feint, use, beats a guard. Wait for the pose, then answer once.',
  R('bout', 'It tells you what it will do. To two touches.', to=2, wind=34, club=True), R('bout', 'To three.', to=3, wind=30, club=True), R('bout', 'Quicker. To three.', to=3, wind=25, club=True))
lesson('duelling_2', DU, 2, 'No bell and no colours any more. Watch the arm. A long step to the side makes a strike miss.',
  R('bout', 'This one likes to strike.', to=3, wind=30, quiet=True, habit='striker', rival='student0'), R('bout', 'This one hides behind a guard.', to=3, wind=28, quiet=True, habit='guarder', rival='student1'), R('bout', 'This one lies.', to=3, wind=26, quiet=True, habit='feinter', rival='student2'), teach=['carpe_retractum'])
lesson('duelling_3', DU, 3, 'When two wands meet, the beams lock. Push with the pulse, not against it.',
  R('beam', 'Slowly.', push=0.16), R('beam', 'Again, harder.', push=0.2), R('beam', 'One more.', push=0.24), casts=[cast('expelliarmus', 'dummy')], teach=['reducto'])
exam('duelling_exam_2', DU, 2, 'House Bout. Three touches. Your rival repeats what worked last, and does not know it.',
  R('bout', 'Bow, both of you.', to=3, wind=28, quiet=True, habit='sulker', rival='student0'), lives=2, teach=['tarantallegra'])
exam('duelling_exam_3', DU, 3, 'The Ladder. Three rivals, one after the other. Five touches in all may land on you.',
  R('bout', 'The hasty one.', to=3, wind=26, quiet=True, habit='striker', rival='student1'), R('bout', 'The careful one.', to=3, wind=25, quiet=True, habit='guarder', rival='student2'), R('bout', 'The clever one.', to=3, wind=24, quiet=True, habit='feinter', rival='student0'), lives=5, teach=['serpensortia'])
exam('duelling_exam_4', DU, 4, 'Champion. This one fights like you: it plays the move you have used most in the last minute. Five touches win.',
  R('bout', 'So who are you today?', to=5, wind=24, quiet=True, habit='mirror', rival='champion'), lives=4)
L['duelling_friend'] = ({**DU, 'number': 1, 'repeat': True, 'versus': True}, 'A friendly bout. Bell, one move each, three touches. Strike beats feint, guard beats strike, feint beats guard.', (R('bout', 'Bow. No, lower.', to=3, wind=40),))
# ---------------------------------------------------------------- second forms for story stages (DESIGN.md 7.2)
def again(id, base, n, intro, *rounds, **k): lesson(id, base, n, intro, *rounds, repeat=True, **k)
again('defence_1b', DF, 1, 'You know the poses already. Then spar with me. Five touches, and I promise not to be gentle.', R('bout', 'Whenever you are ready.', to=5, wind=30, habit='guarder', rival='teacher'))
again('potions_1b', PO, 1, 'You have done this before, so do it quickly. Madam Pomfrey is waiting for the cure.', R('rush', 'Four herbs, three turns, and the clock.', adds=4, turns=3, seconds=10, time=90))
again('herbology_1b', HE, 1, 'You know how they sleep. Madam Pomfrey needs this one at once.', R('mandrake', 'Two mandrakes, and hurry.', pods_wanted=2, move=42, time=120))
again('flying_1b', FL, 1, 'Miss Finch has never flown. Lead her through the rings, and stay where she can see you.', R('course', 'Not too fast. She closes her eyes in the turns.', gates=8, friend=True))
again('creatures_1b', CR, 1, 'Buckbeak is nervous tonight and Fang will not shut up. When the dog barks, crouch. When it is quiet, feed him.', R('bow', 'Three barks, I would guess.', feed=True, frights=3))
again('flying_2b', {**FL, **FAR}, 2, 'You can dodge. Now fly it in a storm, with both balls out.', R('course', 'Fourteen gates.', gates=14, bludgers=2, limit=100, slack=2.2))
again('transfiguration_1b', TR, 1, 'We are supposed to be reading. When it knocks, lower your wand and look bored until she has gone.', R('pattern', 'Nine shapes. Three visits, I fear.', cells=9, look=8, seconds=70, knocks=3))
again('transfiguration_1k', TR, 1, 'The door is locked, and we shall do this properly. Attack turns a shape on, sneak and attack turns it back. If it knocks, lower your wand and look bored.',
  R('pattern', 'Four shapes are different.', cells=4), R('pattern', 'Six.', cells=6), R('pattern', 'All nine. And quiet, please.', cells=9, look=8, seconds=60, knocks=1), casts=[cast('reparo', 'goblet_broken', up=1)], teach=['reparo'])
L['transfiguration_1k'][0]['repeat'] = False
again('duelling_1b', DU, 1, 'You call the moves, they copy you. Answer each pose so that the back row can see it.', R('bout', 'To four. Slowly, for Neville.', to=4, wind=32, club=True), R('bout', 'Again, and now they are awake.', to=4, wind=25, club=True))

def write():
    out = ROOT / 'data/hogwarts_saga/lessons'
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    lang = {}
    for id, (meta, intro, rounds) in L.items():
        (out / f'{id}.json').write_text(json.dumps({**meta, 'rounds': [r for r, _ in rounds]}, indent=1) + '\n', 'utf-8')
        lang[f'lesson.hogwarts_saga.{id}.intro'] = intro
        for i, (_, text) in enumerate(rounds): lang[f'lesson.hogwarts_saga.{id}.r{i + 1}'] = text
    return lang
if __name__ == '__main__': print(len(write()), 'texts,', len(L), 'lessons')
