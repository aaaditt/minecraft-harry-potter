#!/usr/bin/env python3
"""lang/en_us.json: lesson texts (lessons.py), note texts (tables.py) and everything below. Fails on a key that another module already has."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lessons, tables
ROOT = Path(__file__).resolve().parent.parent
T = {}
def put(prefix, **k): T.update({f'{prefix}.{a.replace("__", ".")}': v for a, v in k.items()})
def group(prefix, d): T.update({f'{prefix}.{a}': v for a, v in d.items()})

put('subject.hogwarts_saga', charms='Charms', defence='Defence', flying='Flying', potions='Potions', herbology='Herbology', creatures='Creatures', astronomy='Astronomy', transfiguration='Transfiguration', duelling='Duelling')
put('rank.hogwarts_saga', novice='Novice', student='Student', adept='Adept', expert='Expert', master='Master')
group('grade.hogwarts_saga', {'0': 'Acceptable', '1': 'Exceeds Expectations', '2': 'Outstanding', 'short.0': 'A', 'short.1': 'E', 'short.2': 'O'})
put('teacher.hogwarts_saga', flitwick='Professor Flitwick', crane='Professor Crane', lupin='Professor Lupin', hooch='Madam Hooch', snape='Professor Snape', sprout='Professor Sprout', hagrid='Hagrid', sinistra='Professor Sinistra', mcgonagall='Professor McGonagall')
put('points.hogwarts_saga', lesson='a lesson passed', outstanding='outstanding work in class', exam='an exam passed')

# ---------------------------------------------------------------- the two paths of each subject: name, at Expert, at Master
PATH = {
 'charms': (('Lightbringer', 'You and friends within 8 blocks of your Lumos take 10% less damage', 'it is 20% less'), ('Conductor', 'Wingardium Leviosa and Depulso follow each other without a pause', 'the push also stuns for a second')),
 'defence': (('Guardian', 'Protego reaches 4 blocks instead of 3', 'it reaches 5 blocks'), ('Hunter', 'Your spells hurt dark creatures more', 'your Patronus hurts dementors as well')),
 'flying': (('Seeker', 'Your broom turns 10% tighter and the Snitch glows for you', 'your boost is ready again 30% sooner'), ('Stormrider', 'Spells rest 15% less while you fly', 'fast flight leaves a wake that knocks enemies away')),
 'potions': (('Healer', 'Bottles you carry also clear one bad effect, whoever drinks them', 'half of the healing reaches friends within 3 blocks'), ('Alchemist', 'Thrown potions leave a cloud for 3 seconds', 'the cloud stays 6 seconds')),
 'herbology': (('Grower', "Sprout's bed gives you six herbs instead of three", 'your herbs heal the party between fights'), ('Thornwarden', 'Mandrakes stun within 6 blocks instead of 4', 'snares also hurt what they hold')),
 'creatures': (('Rider', 'Spells rest 15% less while you ride', 'riding a hippogriff shields you once a minute'), ('Companion', 'Your niffler digs up a sickle whenever the story moves on', 'it also points to the nearest secret')),
 'astronomy': (('Navigator', 'The star chart shows two secrets at once', 'it shows three at once'), ('Seer', 'You see what an enemy is about to do a little earlier', 'your friend sees it too')),
 'transfiguration': (('Mender', 'Reparo also mends a tenth of everything you and friends nearby wear and hold', 'it mends a fifth'), ('Shaper', 'Your Duro wall throws enemies back as it rises', 'it also hurts and slows them')),
 'duelling': (('Duellist', 'After a perfect guard you can sidestep twice in a row', 'your next strike is 25% stronger'), ('Tactician', "A spell right after your friend's does 20% more. After two different spells of your own it is half", 'it does 35% more')),
}
for s, two in PATH.items():
    for i, (n, a, b) in enumerate(two): group(f'path.hogwarts_saga.{s}.{i + 1}', {'a': a, 'b': b}); T[f'path.hogwarts_saga.{s}.{i + 1}'] = n
# ---------------------------------------------------------------- one new thing per rank, with something to try it on
NEW = {
 'charms': ('Lumos and Wingardium Leviosa are yours. Lift something, right now', 'Lumos shows secrets within 8 blocks. Try it in a dark corridor', 'Spiders keep away from your Lumos, and a floating target takes more damage', 'Your charms reach further targets: lift two things with one spell'),
 'defence': ('You know the three poses. Step aside, ward, or strike', 'Your Patronus lasts longer and reaches further', 'A Protego at the last moment sends the spell back', 'Your Protego covers a friend beside you'),
 'flying': ('Tighter turns, and your boost is ready again in 6 seconds. Try a sharp corner', 'A second boost. Press it twice', 'Barrel roll with Left Alt, and a crash hurts half as much', 'A longer boost, and your broom comes at once when you call, even while you fall'),
 'potions': ('The spoon now shows the next turn. Brew something and watch it', 'A brew without a mistake is Fine: it lasts longer and heals more. You also drink twice as fast', 'A brew without a mistake fills four bottles', 'Your potions are Perfect, and thrown ones reach further'),
 'herbology': ("Professor Sprout keeps a bed for you in the greenhouse. Bring her a fern, berries or a poppy", 'Throw a mandrake: whatever stands near it is stunned for 2 seconds', 'Vines and webs hold you only half as much', 'Snare seeds root enemies to the ground for 4 seconds'),
 'creatures': ('Hippogriffs answer your bow sooner', 'Use the silver whistle under the open sky: your hippogriff comes', 'Your mount is stronger and faster, and spiders leave you alone unless you start it', 'A hippogriff joins your fights under the open sky'),
 'astronomy': ('Use the star chart: a star shows the way to the nearest secret', 'You see better under the night sky', 'Wait 10 seconds between spells and the next one is ready twice as fast', 'In a boss fight you get five seconds of clear sight, once'),
 'transfiguration': ('Reparo is yours. Mend something broken', 'Diffindo cuts two targets at once', 'Diffindo cuts through shields', 'You can become an animal: empty hand, hold sneak and use'),
 'duelling': ('Sidestep with Left Alt', "Expelliarmus brings the enemy's weapon to you", 'Expelliarmus staggers an enemy who holds nothing', 'You keep a disarmed weapon for five seconds'),
}
for s, l in NEW.items(): group(f'mastery.hogwarts_saga.new.{s}', {str(i + 1): t for i, t in enumerate(l)})

# ---------------------------------------------------------------- teachers
WELCOME = {
 'charms': "Ah, %s! Wand up, shoulders down. Shall we?", 'defence': '%s. Good. The next lesson is not difficult if you keep looking.', 'flying': '%s! Feet off the ground, that is where you belong.', 'potions': '%s. Do try to leave my ceiling as it is.',
 'herbology': 'Hello, %s dear. Mind the step, and mind the plants.', 'creatures': "All right, %s? Come and meet somebody.", 'astronomy': '%s. The sky is ready when you are.', 'transfiguration': '%s. Punctual. Let us begin.', 'duelling': 'On your guard, %s! Well, in a moment.'}
READY = {
 'charms': 'You are ready, %s. I would not say so if I were not sure.', 'defence': 'I think you can do this one alone, %s.', 'flying': 'I have watched you fly, %s. Time to prove it.', 'potions': 'Against my expectations, %s, you may sit the exam.',
 'herbology': 'You have green fingers, %s. Show me.', 'creatures': "Reckon yeh're ready, %s. They like yeh.", 'astronomy': 'Tonight is a good night for it, %s.', 'transfiguration': 'I have seen enough of your work, %s. The exam is open to you.', 'duelling': 'You have earned a real opponent, %s.'}
LATER = {
 'charms': 'Not today, %s. Practise what you have, use it, enjoy it!', 'defence': 'Come back later, %s. Until then: eyes open.', 'flying': 'Fly more, %s. The rest will come.', 'potions': 'There is nothing for you here yet, %s. Try patience.',
 'herbology': 'Some things need time to grow, %s dear. You too.', 'creatures': "Nothin' new today, %s. Have a look round the forest edge, but be careful.", 'astronomy': 'That part of the sky is not up yet, %s.', 'transfiguration': 'You are not yet prepared for the next step, %s. That is no reproach.', 'duelling': 'Rest your arm, %s. Then come back.'}
for k, d in (('welcome', WELCOME), ('ready', READY), ('later', LATER)): group(f'mastery.hogwarts_saga.talk.{k}', d)
put('mastery.hogwarts_saga.talk', lesson='Start Lesson %s', exam='Take the %s exam', trial='Take the Master trial', bed='My bed in the greenhouse', bout='A friendly bout with my friend', path='Choose or change my path', again='Practise a lesson again', tree='Show me my skills', repeat='Lesson %s (best: %s)',
    which='Which one would you like to practise?', fork='You are an Expert now, and here the road divides. You can change your mind with me at any time.', choose='%s: %s', think='Let me think about it')
M = 'mastery.hogwarts_saga'
put(M, memory='Which memory do you hold on to when it gets dark?', memory__1='A person', memory__2='A place', memory__3='The day I was brave', memory__4='Something that made me laugh',
    bout='%s asks you for a friendly bout. Three touches, nobody gets hurt.', join='%s starts a class in %s. Join in?', again='Try the exam again?', note='Field Note done', rankup='%s: new rank', lesson='%s, Lesson %s', passed='Exam passed', helped='You helped a friend', opens='New subject open',
    gain='+%s XP, %s', total='%s of %s XP', go='Go to %s', quill='%s: the enchanted quill knows this lesson')
put(M + '.bed', harvest='Harvest', plant='Plant: %s', bye='Goodbye', ripe='Look at that! Ready to be picked.', growing='Still growing. Come back when a bit more has happened.', empty='Your bed is free. One herb in, three out. What shall it be?', nothing='Your bed is free. Bring me a fern, sweet berries or a poppy.', ready='Your bed in the greenhouse is ready')
put(M + '.chart', rank='You cannot read it yet. Take Lesson 1 in Astronomy.', none='The chart stays dark. There is no secret left for it here.', above='The nearest secret is about %s blocks away, and higher than you.', below='The nearest secret is about %s blocks away, and deeper than you.', level='The nearest secret is about %s blocks away.')
put(M + '.no', busy='A class is already going on in this room.', away='Classes are only held at Hogwarts.', fight='Finish the fight first.', wand='You need your wand for this.', room='The classroom is not there yet.', fault='The lesson stopped because of an error. Nothing is lost; please start it again.', friend='There is no friend close enough.', refused='Your friend would rather not right now.', place='You have to be there: %s.',
    closed='%s: first go and see %s.', lesson_before='%s: take Lesson %s first.', rank='%s: one rank after the other, please.', xp='%s: %s XP are missing. Lessons, Field Notes and using what you know all count.', slots='%s: you hold three Masteries already. The limit falls after the story, or when you are an Expert in all nine subjects.', done='%s: you have this rank already.')
put(M + '.try', cast='Try it! Cast at the target.', fly='Try it! Through the ring.', touch='Try it! Go and take a look.')
put(M + '.bar', lesson='%s, Lesson %s', exam='%s exam')
put(M + '.end', left='You left the class. Nothing is lost.', idle='The class ended because nobody was there.', hurt='You were hurt, so the class stopped. Nothing is lost.')
put(M + '.ready', exam='Ready for the next exam', trial='Ready for the Master trial')
put(M + '.wrong', name='A Star Chart', ask='A chart of the sky, neatly drawn. One thing on it cannot be true. Which?', yes='You draw the moon where it belongs. The ink dries with a small, pleased sound.', no='No, that can be true. Look again.')
group(M + '.wrong', {'0': 'The north star stands alone', '1': 'A planet stands between two stars', '2': 'The full moon stands right beside the sun', '3': 'Some stars are drawn larger than others'})
S = M + '.screen'
put(S, title='Skills', masteries='Masteries: %s of %s', begin='Begin', track='Show the way', travel='Travel', leave='Leave the class', back='Back', foot='Click a seal to open it. Wheel or Tab: next subject.', open='Look closer', now='Now: %s', now__none='The first lesson is waiting for you.', lessons='Lessons', not__yet='not taken yet', then__rank='Then, as %s:', closed='Closed',
    next__trial='The Master trial waits, %s', next__exam='%s exam, %s', next__lesson='Lesson %s, %s', next__done='Mastered', next__opens='Go and see %s', next__xp='%s XP to the next exam', next__slots='Three Masteries held', next__before='Take the lesson before',
    xp='%s of %s XP', xp__done='%s XP', lesson='Lesson %s', notes='Notes %s/8', details='Details', how__1='Pass Lesson 1', how__2='Lesson %s, %s XP, exam', how__4='%2$s XP, Master trial', then='As a Master, %s', choose='Choose this path',
    numbers='Cooldown %s to %s, power %s to %s', numbers__flying='Speed %s to %s, turning %s to %s', numbers__potions='Effect time %s to %s, healing %s to %s', numbers__creatures='A bow takes %s s, then %s s')

# ---------------------------------------------------------------- said in lessons
put('lesson.hogwarts_saga',
    trace__yours='Now you.', trace__again='The shape breaks. Once more from the start.', trace__quiet='That one is asleep. On to the next.',
    cast__help='Open your spells, pick it, look at the target and press use. If you cannot find it, attack does the job.', cast__lumos='Now for real. Cast Lumos at the sign.', cast__wingardium_leviosa='Now for real. Cast Wingardium Leviosa at the feather.', cast__depulso='Now for real. Cast Depulso at the cushion.', cast__expelliarmus='Now for real. Cast Expelliarmus at the dummy.', cast__patronus='Now for real. Cast your Patronus towards the lantern.', cast__reparo='Now for real. Cast Reparo at the broken goblet.', cast__vera_verto='Now for real. Cast Vera Verto at the stone rat.',
    route__lumos='The sign is too dark to read. Lumos.', route__wingardium_leviosa='The gate weight has to go up. Wingardium Leviosa.', route__depulso='The bell hangs out of reach. Depulso.', sort__aim='Look at a basket first, then attack.',
    tell__ask='You cannot see its pose. Ask your friend!', tell__call="You see your friend's pose. Call it out!", tell__hint1='Pale ring: step off it, to the side.', tell__hint2='Blue glow: ward. Hold sneak and press use.', tell__hint3='Gold chest: attack.',
    herb__fern='Fern', herb__berries='Red berries', herb__root='Golden root', herb__scale='Blue scale', herb__crystal='Violet crystal', herb__mushroom='White mushroom',
    rush__fetch='You fetch. Your friend stirs.', rush__stir='You stir and mind the fire. Your friend fetches.', rush__cold='The fire is dying. Attack the cauldron with empty hands.', rush__hot='It is too hot. Press use on the cauldron to take wood out.',
    real__help='Empty hand, use on the cauldron. Choose Wiggenweld and follow the arrows. Take your time.', real__full='Your bag is full. Make room, then look again.',
    taste__bottle='Bottle %s', taste__stand0='Makes you light on your feet', taste__stand1='Closes a wound', taste__stand2='Lets you see in the dark', taste__stand3='Keeps the fire off', taste__stand4='Makes a good day better',
    taste__sip0='Your feet want to run.', taste__sip1='It is warm, and an old scratch stops hurting.', taste__sip2='The dark corners of the room look brighter.', taste__sip3='Your tongue is cold, and the candle does not feel hot.', taste__sip4='For a moment you are sure that everything will go well.',
    bottle='A filled bottle', order__ready='Both herbs are in. Attack or use the cauldron to fill a bottle.', order__full='There are two herbs in it already. Fill the bottle first.',
    creep__back='That is all of them. Back to the start, quietly.', creep__pulled='You have it. Bring it to the pot before it wakes. Use gives it water, once.', creep__stirs='It is waking up!', creep__water='It drinks and yawns. You have a little more time.',
    gather__moonpetal='Moonpetal: white petals, blue leaves.', gather__sunpetal='Sunpetal: white petals, yellow heart, green leaves.', gather__silverfern='Silver fern: pale, with a rolled tip.', gather__bellfern='Bell fern: pale, with small bells below the leaf.', gather__bloodroot='Bloodroot: a red root and one round leaf.', gather__honeyroot='Honeyroot: a red root and three pointed leaves.', gather__starcap='Starcap: a mushroom with white stars on its cap.', gather__dullcap='Dullcap: a mushroom with a plain cap and a ring.',
    bow__now='He has seen you. Hold sneak and look at him.', bow__feed='He bows back! Go close and press use to feed him.', bow__bark='The dog barks. Crouch, now!', bow__ride='Go round the four marks with him. On his back or on foot.',
    niffler__left='Coins left: %s', foal__1='Its head goes down. Kneel: hold sneak.', foal__2='Its ears go back. Turn away from it.', foal__3='It stretches its nose out. Offer food: use.', lure__next='They are eating. Go!',
    hover__land='Five seconds! Now down, gently, onto the carpet.', snitch__again='Got it! It gets away again. Once more.', post__1='First letter delivered.', post__2='Second letter delivered.', post__3='That was the last one.',
    orrery__ring30='Outer ring', orrery__ring31='Middle ring', orrery__ring32='Inner ring', orrery__ring50='Shared ring', orrery__ring51='Left, middle', orrery__ring52='Left, inner', orrery__ring53='Right, middle', orrery__ring54='Right, inner',
    orrery__eyes='You see the marks, your friend has the dials. Say what to turn.', orrery__hands='You have the dials, your friend sees the marks. Listen.', stars__next='Right. Here is another chart.',
    walk__star0='The red star stands over your next lamp.', walk__star1='The blue star stands over your next lamp.', walk__star2='The golden star stands over your next lamp.', walk__star3='The green star stands over your next lamp.',
    dials__place0='The first dial is where the books are.', dials__place1='The second dial is under the open sky, between the walls.', dials__place2='The third dial is where the letters come from.',
    dials__moon='It rules the night and changes its shape: set that sign.', dials__sun='It wakes everybody and nobody can look at it: set that sign.', dials__lion='It roars on a red banner: set that sign.', dials__ship='It carries you over water without getting its feet wet: set that sign.', dials__crown='It is heavy and is worn all the same: set that sign.', dials__tree='It stands still all its life and still grows: set that sign.', dials__key='It is small, and doors obey it: set that sign.', dials__swan='White, long neck, bad temper: set that sign.',
    pattern__go='Rebuild it.', pattern__mirror='Rebuild it as a mirror shows it.', pattern__knock='A knock! Wand down, look bored.', pattern__gone='She is gone. Go on.', pattern__half="That side is your friend's. The middle column belongs to both.",
    chess__rook='A rook: straight ahead or to the side, as far as you like.', chess__bishop='A bishop: only on the diagonals.', chess__knight='A knight: two squares, then one to the side. Stones do not stop you.', chess__king='A king: one square in any direction.', turning__soon='The room is about to turn!',
    bout__hint0='Blue: a strike is coming. Guard with sneak and use.', bout__hint1='Arms crossed: a guard. Feint with use.', bout__hint2='Gold chest: a feint. Strike with attack.', bout__touch='Touch! %s of %s.', bout__won='You win. Shake hands.', bout__lost='Your friend wins. Shake hands.', bout__wait='You are done. Cheer for your friend.', beam__pulse='Press attack on each pulse, not between.',
    miss__trace='You missed the light.', miss__cushion='That was a cushion. Step aside.', miss__basket='Wrong basket.', miss__tell1='Pale ring means: step aside.', miss__tell2='Blue glow means: ward.', miss__tell3='Gold chest means: attack.', miss__lie='That one was lying.',
    miss__stir='The other way round.', miss__late='Too slow. It wants the same thing still.', miss__fire='Mind the fire.', miss__herb='Wrong herb. Look at the smoke.', miss__ruined='The brew is ruined. Here is everything again.', miss__taste='Not that stand.', miss__cure='That was not the cure. Watch both signs.',
    miss__vine='Stand still while they listen.', miss__cry='It woke up and screamed.', miss__plant='It looks similar, but it is another one.', miss__turns='You need fewer turns. Look before you turn.', miss__star='That star is as it should be.', miss__slow='Time is up for this one.', miss__lost='You are losing your way. Look for the star.',
    miss__knock='Wand down while she is there!', miss__peek='I noticed that. Look again.', miss__move='This piece does not move like that.', miss__thorns='Thorns. Back you go.', miss__water='Wet feet. Back you go.', miss__touch0='A strike. Guard beats it.', miss__touch1='A guard. A feint beats it.', miss__touch2='A feint. A strike beats it.', miss__beam='Push with the pulse, not against it.',
    miss__niffler='Too close. It ran off.', miss__coins='No coins left. They look at you sadly. Here are more.', miss__spider='It touched you. Use the lure.', miss__foal1='Kneel when its head goes down.', miss__foal2='Turn away when its ears go back.', miss__foal3='Offer food when it stretches its nose out.', miss__sprint='Do not run. You frightened it.', miss__wait='She cannot see you any more. Go back for her.', miss__beast='Too fast. He does not like that.', miss__fright='Crouch when the dog barks.', miss__grass='You brushed the grass.', miss__track='That track is old.', miss__bludger='Hit! Turn sharply or boost.',
    fail__time='Time is up.', fail__lives='That was one mistake too many.', fail__again='Take a breath. We do this part again, a little easier.', fail__beam='The beam broke. Again.', fail__bout='They won this one. Again, a little slower.', fail__taste='Too many on the wrong stand.', fail__coins='No coins left. Again.', fail__ghost='I was faster. Do not take it to heart.')
put('item.hogwarts_saga', gillyweed='Gillyweed', mandrake='Mandrake', snare_seed='Snare Seed', earmuffs='Earmuffs', star_chart='Star Chart')
put('entity.hogwarts_saga', lesson_prop='Lesson Prop', lesson_actor='Practice Partner', thrown_plant='Thrown Plant')
put('subtitles.hogwarts_saga.mastery', applause='Class claps', bark='Dog barks', beast_alert='Beast calls', bell='Bell rings', bludger='Bludger hits', bubble='Brew bubbles', clash='Spells clash', cloth='Cloth rustles', coin='Coin lands', dial='Dial clicks', eat='Creature eats', fire='Fire flares', good='Bright chime', knock='Knock at the door', lash='Vine lashes', mandrake_cry='Mandrake screams', mandrake_pull='Mandrake is pulled', miss='Dull note',
    note='Note sounds', pick='Something is picked up', pulse='Beam pulses', rank_up='New rank', ring='Ring passed', room_turn='Room turns', round='Next part', splash='Splash', tell_guard='Guard goes up', tell_open='Bell: now attack', tell_step='Low creak: step aside', tell_ward='Rising hum: ward', touch='Touch', turn='Shape turns', vine_creak='Vines creak', vine_listen='Vines listen', vine_sleep='Vines rustle', whoosh='Something flies past', wind='Wind', wings='Wings beat')

def write():
    lang = {**lessons.write(), **tables.write(), **T}
    for f in ROOT.parent.glob('*/assets/hogwarts_saga/lang/en_us.json'):
        if f.parts[-5] != ROOT.name and (both := set(lang) & set(json.loads(f.read_text('utf-8')))): raise SystemExit(f'{f.parts[-5]} already has {sorted(both)[:5]}')
    out = ROOT / 'assets/hogwarts_saga/lang/en_us.json'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(dict(sorted(lang.items())), indent=1, ensure_ascii=False) + '\n', 'utf-8'); return lang
if __name__ == '__main__': print(len(write()), 'texts')
