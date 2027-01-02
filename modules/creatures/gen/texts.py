"""Every sentence of the creatures module. All of it is ours. At most 95 letters: it has to fit under the picture."""
NAMES = dict(thestral='Thestral', centaur='Centaur', unicorn='Unicorn', bowtruckle='Bowtruckle', cornish_pixie='Cornish Pixie', boggart='Boggart', phoenix='Phoenix', house_elf='House-Elf', ghost='Ghost', owl='Owl', student='Student', merperson='Merperson',
             grindylow='Grindylow', fire_crab='Fire Crab', fluffy='Fluffy', giant_squid='Giant Squid', peeves='Peeves', fang='Fang', blast_ended_skrewt='Blast-Ended Skrewt', aragog='Aragog')
GHOST_NAMES = dict(nick='Nearly Headless Nick', baron='The Bloody Baron', friar='The Fat Friar', grey_lady='The Grey Lady', myrtle='Myrtle')
# per ghost: chapters 1 to 8, two lines each
GHOSTS = dict(
 nick=[('Welcome, welcome! Mind the third stair. It minds you.', 'I would take off my hat, but one never knows what comes with it.'),
       ('Writing on a wall. In my day one sent a letter, and it was signed.', 'Something is cold in the pipes. I walk through cold things all day; this one is new.'),
       ('They took the warmth out of the grounds and call it protection.', 'Those hooded ones do not greet a ghost. We have nothing left for them to take.'),
       ('Guests! Banners! Nobody has asked me to carry anything. Heads are a sore point.', 'Three schools, one cup, and not a single prize for the oldest wound.'),
       ('A decree against walking through walls. I read it from the other side.', 'I saw a door last night where there is none. I shall not say where. Seventh floor.'),
       ('It is very quiet. I have been dead for centuries and never heard it so quiet.', 'They took down the portraits that talked back. I talk twice as much to make up for it.'),
       ('I cannot hold a sword any more. I can hold a corridor, though. They hate walking through me.', 'Do not be in a hurry to join us. The food is terrible.'),
       ('You may tell the first-years about it. I shall only improve the details a little.', 'The bell again! It has a crack now. We are quite alike.')],
 baron=[('Slytherin is below. Fear is also below. Do not confuse them.', 'Peeves obeys me. Learn from Peeves.'),
        ('The old stones remember who built them. Some would rather not.', 'You hear a voice in the wall. I hear what it hopes for.'),
        ('Chains are not the worst thing one can carry. Ask the cold ones.', 'A guilty man walks at night. So do I. We nodded to each other.'),
        ('Glory is loud. Blood is not.', 'Four names, they said. The last one was written by another hand.'),
        ('That woman ordered me to rattle more softly. Once.', 'They practise behind a hidden door. I guard the stairs. You did not hear that from me.'),
        ('My house has lent its cellars to cruel men. I count them. I do not forget numbers.', 'There is a door in a mirror. Close it before it learns your name.'),
        ('I killed once for pride. Whoever comes through that gate tonight has done worse.', 'Stand straight. The dead are watching, and we are strict.'),
        ('Silence, at last. The good kind.', 'You did not run. I have said it once. I shall not say it again.')],
 friar=[('New faces! Lovely! Have you eaten? Do eat. I can only watch.', 'The kitchens are behind a bowl of fruit. One pear is ticklish. I said nothing.'),
        ('Never go alone, my dear. And never go hungry.', 'Forgive people early. It saves so much time later on.'),
        ('Chocolate! The nurse is right about chocolate. It works on nearly everything.', 'I once blessed a black dog. It thanked me. I have wondered about that ever since.'),
        ('A ball! I was a splendid dancer. The floor has never forgiven me.', 'Our house is glad about any badge that is worn kindly.'),
        ('One may forbid a club. Friends are harder to forbid.', 'She wants a list of cheerful people. I put my name at the top.'),
        ('I sit with the little ones at night. They sleep better when somebody hums.', 'Even now somebody leaves bread by the portrait. Hogwarts looks after its own.'),
        ('Whoever is afraid may stand behind me. It does not help, but it is meant well.', 'Mine is the house that stayed. I am so proud that I nearly glow.'),
        ('Seconds for everybody! Oh, I wish I could taste that pie.', 'Look at you. You came in through that door so small.')],
 grey_lady=[('You came to look at me. Most of them only look.', 'Knowing a thing and understanding it are two staircases.'),
            ('Books are missing. The right ones. Somebody reads faster than you.', 'A clever child wrote to a mirror. The mirror was cleverer.'),
            ('Joy is the hardest thing to remember exactly. That is why it protects you.', 'I ran from someone, once, into a forest. Running did not end it.'),
            ('A riddle asks what you are. A tournament asks only how fast.', 'Look at who is not surprised. That is where the answer stands.'),
            ('They tore pages out. They forget that I have read them.', 'A room that listens will give you what you need. Say it well.'),
            ('Something of his was hidden where I once hid something. Vain people think alike.', 'My mother valued wit beyond measure. I would rather have been asked how I was.'),
            ('Seventy steps, then left. The stair holds. I have tried it for a thousand years.', 'If you must be remembered, let it be by those who had breakfast with you.'),
            ('I watched the sun come up through the broken wall. It was well composed.', 'You solved it. No. You finished it. That is rarer.')],
 myrtle=[('Oh. Somebody came in on purpose. That is new.', 'Everybody walks past. Nobody asks how a tap feels.'),
         ('They ask about the night I died. Nobody asks about the days before it.', 'Two yellow eyes, over there, at the basin. Then I was very light.'),
         ('It is colder than usual. I like it. Nobody else does, so now it is mine.', 'I followed a boy to the lake. He never noticed. They never do.'),
         ('A golden egg! Put it under water, silly. Up here it only screams. I know the feeling.', 'The merpeople sing beautifully. They told me to stop joining in.'),
         ('A club? With a list? Is there a list for people who are dead?', 'She sealed my window. I flooded her office. It was a lovely afternoon.'),
         ('The new ones laugh at the crying. So I cry louder.', 'You look tired. You may cry here, if you like. The acoustics are good.'),
         ('If you die tonight you may share my basin. I have thought about it. I mean it kindly.', 'Bang, bang, bang. And they say that I am noisy.'),
         ('You came back. You could have forgotten me and you came back.', 'I have written "Myrtle was here" on the wall. It is still true.')])
FEAR = dict(troll='Who met a troll and lost his nose? You did! And both your shoes, he throws!', basilisk='A snake said boo, you turned to stone! Now pigeons claim you for their own!', dementors='It sucked your happy thoughts away, both of them, gone, in half a day!',
            dragon='The dragon sneezed, you lost your hair! It asked for more. There was none there!', voldemort_return='You went to see a grave, how brave! And nearly stayed there in the grave!', nagini='A house, a snake, a creaky floor, and you ran screaming for the door!',
            voldemort_final='He said two words, you said just one, and it was "Ow!", and he had won!')
STUDENT_ODD = ['My glasses are fine. The world is blurry on purpose.', 'I have nine books here and an essay due on a tenth.', 'The hat is regulation size. The regulation is mine.', 'Have you seen a toad? No, another one. I have two now.', 'Look, it glows! It has not stopped since Tuesday.', 'This bag is bigger inside. I have lost my lunch in there.',
               'I fell off a broom. And then off the bed in the hospital wing.', 'The flowers whisper at night. Mostly about each other.', 'It is not a race broom. It is a broom that has been in a race.', 'A book bit me. It was a cookery book.', 'Ear muffs. Greenhouse three. Do not ask. What? I said do not ask!', 'He is not just a rat. He is an old rat.']
STUDENT_CHAPTER = [('They say the staircases move when you are late. I am always late.', 'I saw myself in the big mirror. It waved first.', 'Something smells in the dungeons. Worse than the potions, I mean.'), ('Do not walk alone. A prefect said it and he was running.', 'Somebody wrote on the wall and nobody will tell us with what.', 'I look round corners with a hand mirror now. My roommate laughed. Then he bought one.'),
                   ('Why is it cold in the sun?', 'We have to go back before dusk, all of us, and be counted.', 'I dreamed about a dog. It looked as if it wanted to apologise.'), ('Three schools! One of them came out of the lake!', 'I have a robe with frills for the ball. Do not ask whose it was.', 'Four names. Everybody counted twice.'),
                   ('Shh. Decree number I-forget. No groups of three.', 'She smiles all the time. It is the worst part.', 'I know a door that is not there. Ask me again when nobody listens.'), ('Do not stop here. They count how long we stand.', 'My cousin has gone home. We say he has gone home.', 'Take the back stairs.'),
                   ('Is it over? Is it really over?', 'I carried water all night. My arms are still up there.', 'The sun is up. I had bet against it.'), ('The first-years want to know everything. I tell them to ask you.', 'Homework! We have homework again! I nearly cried.', 'The wall by the gate has a hole in it. We are planting flowers there.')]
LINES = {
 'thestral.friend': 'It takes the meat very gently. Then it turns its back to you, and waits.', 'thestral.shy': 'It steps back. It smells of rain. Raw meat might help.',
 'centaur.angry': 'Leave, foal, while the stars still speak for you.', 'centaur.warning': 'That arrow missed because I wished it. The next one has no wish.',
 'unicorn.friend': 'It lays its head on your shoulder for a moment. You forget to breathe.', 'unicorn.hurt': 'It looks at you, and you wish it had not.',
 'bowtruckle.friend': 'It climbs up your sleeve and sits down as if it had paid rent.', 'bowtruckle.twig': 'A twig. Definitely a twig. The twig is holding its breath.', 'bowtruckle.tired': 'It shows you ten tired fingers. One lock in ten minutes, not more.',
 'pixie.hat': 'Mine, mine, mine! It has your hat on. It looks rather good.',
 'boggart.beaten': 'You laughed. It did not know what to be after that, and burst.', 'boggart.hint': 'Your blow goes through it like smoke. It is only afraid of being funny.',
 'phoenix.friend': 'One clear note. Your shoulders drop by themselves.', 'phoenix.feather': 'It lays one of its own feathers down in front of you. A gift.', 'phoenix.mourns': 'It sings about somebody who is not in the room.',
 'elf.food.1': 'Sit, sit! No? Then eat it standing, but eat it!', 'elf.food.2': 'We made too much. We always make too much. It is no accident.', 'elf.food.3': 'So thin! Here. And one for the pocket.', 'elf.food.4': 'Still hot! Blow first. No, on the food.',
 'elf.wait.1': 'The oven needs five minutes. The oven is very strict.', 'elf.wait.2': 'Finish the first plate! We have seen the first plate.', 'elf.wait.3': 'Soon, soon. The pie is thinking.', 'elf.wait.4': 'No washing up! We heard you look at the sink.', 'elf.hurt': 'We feed you, and you do that. Good day.',
 'student.hit': 'Oi! That was my good robe!',
 'merperson.1': 'You breathe badly. Be quick.', 'merperson.2': 'Your boats are loud. The great one with ten arms likes them. We do not.', 'merperson.3': 'Weed hides hands. Look twice.', 'merperson.4': 'Down here a song is a map.', 'merperson.task': 'What was taken from you is there. One each. Take no more than your own.', 'merperson.angry': 'Spears!',
 'grindylow.grab': 'Something has your ankle! Relashio, or hit its fingers!', 'fire_crab.friend': 'It hums like a kettle and decides not to turn round.', 'skrewt.hint': 'It bounces off the armour. The underside looks soft. Turn it over.',
 'fluffy.warn': 'Six eyes find you. Three noses agree. The chain is not very long, but long enough.', 'fluffy.sleep': 'Six eyes close, one after the other. As long as nobody stops the music.',
 'squid.lift': 'Something enormous and careful takes you round the waist.', 'peeves.baron': 'Oh. Oh no. His Bloodiness! Peevesy was only dusting!', 'peeves.silenced': 'Mmmf! Mmm-mmf! He points at you, very rudely, and leaves.',
 'fang.friend': 'He has decided that you are the brave one. Now he goes where you go, just behind.', 'fang.stay': 'He sits down. A small lake forms around him.', 'fang.drool': 'He leans on you. You are now wet. A piece of meat would make him yours.',
 'aragog.again': 'You have had your answers. My children have had no supper.',
 'aragog.hello': 'I do not see you. I hear two hearts. Hagrid\'s friends may ask twice.',
 'aragog.ask.1': 'What lives in the school?', 'aragog.ask.2': 'Did you hurt the girl?', 'aragog.ask.3': 'Who opened it?', 'aragog.ask.4': 'How do we fight it?',
 'aragog.answer.1': 'We do not say its name. It is older than I am. Spiders leave when it wakes.', 'aragog.answer.2': 'I never left my cupboard. She died in a room with water. I never saw that room.',
 'aragog.answer.3': 'A clever boy, long ago. Now a boy again. The same voice in both. Ask who listens.', 'aragog.answer.4': 'Do not meet its eyes. What you see in water or glass can only hurt you half.', 'aragog.end': 'I like Hagrid. I cannot refuse my children fresh meat that walks in by itself. Goodbye.'}
for i, t in enumerate(['Red is bright tonight. You will not ask me why.', 'You count hours. The oak beside you counts summers and is not impressed.', 'A traveller comes who has two faces and only one of them is tired.', 'What was broken in two is not two things.', 'He who hides from the end walks towards it backwards.',
                       'The lake holds a star that the sky is missing.', 'You want a yes or a no. The night has neither.', 'Someone will give you a gift by leaving.', 'Follow what glows low. Fear what glows high.', 'We do not carry foals on our backs. We only watch where they fall.'], 1): LINES[f'centaur.riddle.{i}'] = t
for i, t in enumerate(['Never lost a fight? How dull, how neat! Then Peeves will help you off your feet!', 'Ickle firsties, short and slow, mind the bucket! Oops! Oh no!', 'Chalk for you and chalk for me, yours goes faster, one, two, three!', 'Caretaker\'s coming, tick, tick, tock! Guess who has glued his only sock!'], 1): LINES[f'peeves.none.{i}'] = t
for k, v in FEAR.items(): LINES['peeves.' + k] = v
for i, t in enumerate(STUDENT_ODD, 1): LINES[f'student.odd.{i}'] = t
for c, three in enumerate(STUDENT_CHAPTER, 1):
    for i, t in enumerate(three, 1): LINES[f'student.chapter.{c}.{i}'] = t
for g, chapters in GHOSTS.items():
    assert len(chapters) == 8, g
    for c, two in enumerate(chapters, 1):
        for i, t in enumerate(two, 1): LINES[f'ghost.{g}.{c}.{i}'] = t
SOUNDS = dict(thestral='Thestral calls', thestral_flap='Wings beat', snort='Snort', unicorn='Unicorn calls', centaur='Centaur hums', centaur_bow='Bow sings', bowtruckle='Bowtruckle chatters', pixie='Pixie giggles', pixie_buzz='Pixie wings buzz', boggart='Boggart rattles', boggart_change='Boggart changes', boggart_pop='Boggart bursts',
              phoenix_song='Phoenix sings', phoenix='Phoenix calls', house_elf='House-elf squeaks', elf_snap='Fingers snap', ghost='Ghost sighs', myrtle_sob='Myrtle sobs', owl='Owl hoots', owl_screech='Owl screeches', student='Student mumbles', merperson='Merperson croaks', grindylow='Grindylow gurgles', fuse='Fuse hisses', blast='Fire blasts',
              fluffy_growl='Three heads growl', fluffy_bark='Three heads bark', fluffy_snore='Three heads snore', fluffy_yawn='Three heads yawn', fang='Fang barks', fang_whine='Fang whines', squid='Something huge moves', squid_splash='Huge splash', peeves='Peeves cackles', peeves_raspberry='Peeves blows a raspberry', skrewt='Skrewt clicks', aragog='Old legs creak',
              whistle='Silver whistle', button='Button rings', sketch='Pencil scratches', friend='A friend made')
ITEMS = {'niffler_treat': ('Shiny Button', 'Throw it: nifflers cannot leave it alone'), 'creature_whistle': ('Silver Whistle', 'Calls a hippogriff or thestral that trusts you'), 'sketchbook': ('Creature Sketchbook', 'Hold it and watch a creature for five seconds')}
MESSAGES = {'toast.hogwarts_saga.sketch': 'New sketch', 'toast.hogwarts_saga.sketch.text': '%s of %s creatures drawn', 'message.hogwarts_saga.sketching': 'You draw: %s. Keep looking', 'message.hogwarts_saga.sketch_rank': 'You need the rank Student in Care of Magical Creatures to draw', 'message.hogwarts_saga.sketches': '%s of %s creatures drawn',
            'message.hogwarts_saga.whistle_rank': 'You need the rank Adept in Care of Magical Creatures', 'message.hogwarts_saga.whistle_sky': 'Whistle under the open sky, on the grounds of Hogwarts', 'message.hogwarts_saga.whistle_fight': 'No animal comes near this fight', 'message.hogwarts_saga.whistle_nobody': 'Nobody answers. Make friends with a hippogriff first',
            'message.hogwarts_saga.whistle_comes': 'Wings, somewhere above you'}
# danger, where, weakness or approach, text for the wizard's book. Thestral is left out: the book would name it before the tower.
BOOK = {
 'centaur': (3, 'Circle of stones in the forest', 'Respect', 'They read the sky and answer in riddles. Hit one and the first arrow misses you on purpose. The next ones come for twenty seconds.'),
 'unicorn': (0, 'Moonlit glade in the forest', 'Walk, stand still, wait', 'It runs from everybody who runs or rides. Walk up, stop, and let it come to a decision. Apples, carrots and sugar are good arguments. A hair hangs in the grass of its glade for whoever comes quietly.'),
 'bowtruckle': (0, 'Old trees for wand wood', 'A stick', 'Guards trees, looks like one. Give it a stick and it moves to your shoulder. Sneak and use an empty hand on a lock: it opens one every ten minutes.'),
 'cornish_pixie': (1, 'Eaves of the Astronomy Tower', 'Immobulus', 'Five at a time. They steal the hat from your head and give it back when they are frozen, hit, or bored after forty seconds. Immobulus stops the whole swarm.'),
 'boggart': (2, 'Wardrobe in the Defence classroom', 'Riddikulus, three times', 'It becomes what defeated you last. With two people it keeps changing its mind. Blows do nothing; laughter does.'),
 'phoenix': (0, 'Headmaster\'s office', 'Come hurt', 'Its tears heal you completely, once a day. It gives one feather to each friend.'),
 'house_elf': (0, 'Kitchens', 'Politeness', 'One warm plate every five minutes. Whoever hits an elf eats elsewhere: it snaps its fingers and is gone.'),
 'ghost': (0, 'Corridors, through every wall', 'None', 'Five ghosts, each with a road of its own. They say something new in every chapter of the year. Peeves is afraid of the Baron.'),
 'owl': (0, 'Owlery', 'An empty hand', 'It sits on your arm when you ask with an empty hand and flies home when you ask again.'),
 'merperson': (2, 'Bottom of the lake', 'Keep your wand down', 'Guards with spears. They point the way for a polite visitor and all turn on a rude one.'),
 'grindylow': (2, 'Weeds of the lake', 'Relashio', 'It grabs an ankle and pulls for up to eight seconds. Relashio, or two hits, and the fingers open.'),
 'fire_crab': (2, 'Pen at Hagrid\'s hut', 'Kelp or fish, or step aside', 'When it turns its back to you, do not feel ignored. One second later it fires. Do not run at it.'),
 'fluffy': (4, 'Locked corridor, third floor', 'Music', 'The harp beside it, a horn, a whistle, a note block or a record sends it to sleep for a minute and a half, and a record for as long as it turns. It reaches five and a half blocks from its post.'),
 'giant_squid': (0, 'The Black Lake', 'None', 'It carries up whoever is about to drown. Nobody has ever thanked it properly.'),
 'peeves': (1, 'The castle, now and then', 'Riddikulus, Silencio, the Baron', 'Throws water and chalk and rhymes about your last defeat. In the worst night he throws at the others.'),
 'fang': (0, 'Hagrid\'s hut', 'Meat', 'Comes along for five minutes for a piece of meat. When he hides behind you, look where he is looking.'),
 'blast_ended_skrewt': (4, 'The pen, from the fifth year; the maze', 'Turn it over', 'Its armour throws spells back. Flipendo, Depulso or any lifting charm shows you the soft side for five seconds.'),
 'aragog': (5, 'Webbed hollow', 'None: listen, then leave', 'Blind and polite. Two questions, then his children are allowed to eat you.')}
