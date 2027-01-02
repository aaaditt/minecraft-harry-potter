"""All English text of the guide that is not in design/*.json. Keys get the prefix guide.hogwarts_saga."""

CHAPTERS = ['The Letter', 'What the Walls Remember', 'The Cold', 'The Goblet Burns Twice', 'The Room That Was Needed', 'Seven Pieces', 'The Battle of Hogwarts', 'After']

# id: (title, giver, place, what to do, what is different afterwards, marker, nearest anchor)
QUESTS = {
 'restless_portrait': ('A Better Wall', 'Sir Osric Penhale, a portrait', 'Gallery, third floor', 'Carry the portrait to three better walls. He will tell you what is wrong with each.', 'Sir Osric hangs opposite his old rival. They bicker whenever you pass.', 'exam.gallery', 'hospital'),
 'sleepwalker': ('Do Not Wake Him', 'Imogen Vale, Head Girl', 'Ravenclaw stair, seventh floor', 'Bring a sleepwalking prefect back to bed. Open doors and clear the steps, but never touch him.', 'Filch has his keys back and greets you with suspicion.', 'door.ravenclaw', 'ravenclaw'),
 'light_fingers': ('Light Fingers at Flume\'s', 'Ambrosius Flume', 'Honeydukes, Hogsmeade', 'Three nifflers are loose in the sweet shop. Catch them, then decide who gets the loot.', 'Honeydukes is tidy again.', 'hogsmeade.honeydukes', 'hogsmeade'),
 'second_witness': ('The Second Witness', 'The Grey Lady and Sir Cadmus', 'Trophy room, third floor', 'Watch two ghosts fight their old duel and say who drew first.', 'The duel is over for good. The Grey Lady remembers who helped.', 'story.trophy_shield', 'hospital'),
 'stubborn_broom': ('A Broom with Opinions', 'Madam Hooch', 'Quidditch pitch', 'Ride a broom that refuses its owner. For one lap, do what it wants.', 'The broom bows when you walk by.', 'quidditch.centre', 'quidditch'),
 'midnight_menu': ('The Midnight Menu', 'Tansy, a house-elf', 'Kitchens, dungeon', 'Gather five dishes during the feast without being seen.', 'The kitchens feed you for free.', 'secret.kitchen_pear', 'kitchens'),
 'shy_letters': ('Two Shy Letters', 'Wendeline, post clerk', 'Owl post, Hogsmeade', 'Two letters were swapped. Read them and choose the words that go back.', 'Two villagers share a table in the Three Broomsticks.', 'hogsmeade.post', 'hogsmeade'),
 'missing_star': ('One Star Short', 'Orivane, a centaur', 'Centaur circle, forest', 'One star is missing from his chart. Look for it from the Astronomy Tower.', 'Orivane has told you something true.', 'exam.circle', 'forest'),
 'boggart_cupboard': ('What Rattles', 'Pim, the caretaker\'s assistant', 'Staff room, first floor', 'Something sits in the staff-room wardrobe. Find out what it is afraid of.', 'The wardrobe is only a wardrobe.', 'lesson.defence.wardrobe', 'dada'),
 'cleaning_day': ('Cleaning Day', 'Argus Filch', 'Trophy room, third floor', 'Clean what the nifflers and you left behind, before the hour is over.', 'Filch hums when he thinks nobody listens.', 'story.trophy_shield', 'hospital'),
 'hidden_page': ('Notes in the Margin', 'A page in small handwriting', 'Potions dungeon', 'Try three scribbled spells where they cannot hurt anybody.', 'Snape knows what you tried.', 'lesson.potions.cauldrons', 'potions'),
 'sprouts_bouquet': ('Say It with Flowers', 'Professor Sprout', 'Greenhouse, west lawn', 'Grow three flowers whose colours are a message.', 'Somebody in Transfiguration has fresh flowers on her desk.', 'lesson.herbology.start', 'greenhouse'),
 'wolfsbane': ('Before the Moon', 'Madam Pomfrey', 'Hospital wing, first floor', 'Brew a potion and bring it before the moon is up.', 'You stayed and talked through the door.', 'story.hospital_bed', 'hospital'),
 'bram_apology': ('The Hardest Word', 'Bram Ashdown', 'Quidditch pitch', 'Help Bram practise the one thing he cannot do.', 'Bram said it. He means to stand beside you.', 'quidditch.centre', 'quidditch'),
 'pixie_outbreak': ('Twenty Pixies', 'Luna Lovegood', 'Defence classroom, first floor', 'Twenty pixies are out. Freeze them in the air and put them back.', 'One pixie stayed on the lamp.', 'lesson.defence.floor', 'dada'),
}

CARDS = {
 'Merlin': 'Advised one king and was blamed for all of them.\nHis beard has a chair of its own in the archive.',
 'Morgan le Fay': 'Healer, half-sister, terrible dinner guest.\nCould turn into a bird, and did so during speeches.',
 'Godric Gryffindor': 'Asked every pupil one question: what would you do?\nNever wrote down the right answer.',
 'Helga Hufflepuff': 'Taught whoever was left standing at the door.\nHalf the kitchen recipes are still hers.',
 'Rowena Ravenclaw': 'Drew the plan of a staircase that would not keep still.\nShe called it a feature.',
 'Salazar Slytherin': 'Built one room more than he told the others about.\nLeft early, and in a mood.',
 'Albus Dumbledore': 'Headmaster. Collects warm socks and awkward silences.\nForgives everybody except himself.',
 'Nicolas Flamel': 'Made one stone and then six centuries of breakfast.\nSays the secret was the breakfast.',
 'Circe': 'Lived on an island with many well-fed pigs.\nVisitors were asked to wipe their feet.',
 'Paracelsus': 'Said that the dose makes the poison.\nTested it on himself, with notes.',
 'Cliodna': 'Kept three birds whose song cures the sick.\nThe birds never agreed on the tune.',
 'Agrippa': 'Was locked up for a book that nobody had read.\nIt sold very well after that.',
 'Ptolemy': 'Mapped the sky with the Earth in the middle.\nHis charts still work if you squint.',
 'Hengist of Woodcroft': 'Was chased from home and founded a village instead.\nNo one has chased anybody out of Hogsmeade since.',
 'Bowman Wright': 'Hammered a small gold ball that did not want to be caught.\nHe lost the first four.',
 'Newt Scamander': 'Never travelled with fewer than nine creatures.\nHis luggage had to be fed.',
 'Bertie Bott': 'Dropped a sock into the toffee by mistake.\nHe tasted it, nodded, and wrote it down.',
 'Wendelin the Weird': 'Found that a freezing charm makes fire tickle.\nWas caught, on purpose, forty-seven times.',
 'Uric the Oddball': 'Wore a jellyfish for a hat.\nThe jellyfish was the sensible one.',
 'Gunhilda of Gorsemoor': 'Cured dragon pox with one good eye.\nHer statue hides something behind the hump.',
 'Bridget Wenlock': 'Showed that seven is the strongest number.\nShe owned seven identical hats to prove it.',
 'Ignatia Wildsmith': 'Was tired of cold journeys and invented a warm one.\nGreen flames, very little soot.',
 'Glanmore Peakes': 'Fought a sea serpent and won on points.\nThe serpent asked for a rematch.',
 'Mirabella Plunkett': 'Loved a merman and moved in with him, as a fish.\nPostcards arrive damp, but often.',
}

BRANCHES = {'story': 'Story', 'classes': 'Classes', 'houses': 'Houses', 'spells': 'Spells', 'brooms': 'Brooms', 'potions': 'Potions', 'creatures': 'Creatures', 'relics': 'Relics',
            'explore': 'Places', 'secrets': 'Secrets', 'side': 'People', 'bosses': 'Rematches', 'wandlore': 'Wandlore'}

S = {
 'menu': 'Hogwarts Saga', 'menu.mode.follow': 'Follow the story', 'menu.mode.explore': 'Explore freely', 'menu.mode.follow.hint': 'The next step of the story appears again. What you learned on your own counts', 'menu.mode.explore.hint': 'The story waits for you as long as you like. Everything else stays open',
 'menu.exploring': 'You go where you like. The story waits, and everything outside it is open: classes, shops, brooms, creatures, people who need help.',
 'menu.company': 'With whom?', 'menu.company.hint': 'Play the story with friends, or one of your own. Everybody can be in another chapter', 'menu.company.there': 'You can choose this at Hogwarts',
 'menu.next': 'Next', 'menu.chapter': 'Chapter %s', 'menu.travel': 'Map and travel', 'menu.skills': 'Skills', 'menu.journal': 'Journal', 'menu.album': 'Album',
 'menu.spellbook': 'Spell book', 'menu.settings': 'Settings', 'menu.tree': 'Story guide', 'menu.after': 'After the story', 'menu.fights': 'Boss fights', 'menu.to_hogwarts': 'To Hogwarts', 'menu.leave': 'Leave Hogwarts',
 'menu.close': 'Close', 'menu.follow': 'Follow: %s', 'menu.nearest': 'nearest', 'menu.points': 'House points', 'menu.no_house': 'Not sorted yet', 'menu.missing': 'This page is not installed',
 'menu.tree.hint': 'Every advancement tells you what to do next', 'menu.leave.hint': 'Back to the exact place you came from', 'menu.to_hogwarts.hint': 'You keep your place in this world',
 'menu.untrack': 'Stop following: %s',
 'back': 'Back', 'previous': 'Previous', 'next_page': 'Next page', 'page': '%s / %s',
 'hud.outside': '%s, then "To Hogwarts"', 'hud.distance': '%s blocks', 'hud.here': 'You are there', 'hud.up': '%s blocks, %s up', 'hud.down': '%s blocks, %s down', 'hud.remembered': 'Remembered',
 'travel': 'Map and travel', 'travel.castle': 'Castle', 'travel.grounds': 'Grounds', 'travel.forest': 'Forest', 'travel.unknown': 'Not visited yet', 'travel.go': 'Travel here',
 'travel.refused': 'Not now. Finish the fight, lesson or scene first.', 'travel.outside': 'You are not at Hogwarts. Go there first.', 'travel.empty': 'You have not visited a place here yet.',
 'travel.hint': 'Places you have walked to can be travelled to.', 'travel.you': 'You', 'travel.goal': 'Your task',
 'journal': 'Journal', 'journal.story': 'Story', 'journal.quests': 'People', 'journal.album': 'Album', 'journal.cards': 'Cards', 'journal.words': 'Words', 'journal.next': 'Next',
 'journal.now': 'Now', 'journal.rest': 'A good place to stop', 'journal.minutes': 'About %s min', 'journal.unwritten': 'Not written yet', 'journal.done': 'Done',
 'quests.none': 'Nobody has asked you for anything yet. Talk to people in the castle, the village and the forest.', 'quests.giver': 'Ask: %s', 'quests.where': 'Where: %s', 'quests.show': 'Show the way', 'quests.hide': 'Stop showing the way',
 'quests.errand': 'Errand', 'quests.give_up': 'Give up this errand', 'quests.sure': 'Really give up?', 'quests.need': '%s: %s of %s',
 'album.empty': 'The mirror keeps six pictures. This one has not been taken yet.', 'album.given': 'Something you gave.', 'album.with': 'With %s',
 'album.c1_mirror': 'The first night', 'album.c2_flight': 'The first flight', 'album.c3_lights': 'Butterbeer in the snow', 'album.c3_shore': 'A silver light across the lake', 'album.c4_ball': 'The winter ball', 'album.c5_club': 'The club',
 'cards.count': '%s of %s cards', 'cards.unknown': 'An empty place. Chocolate frogs know more.', 'cards.pick': 'Choose a card to read it.',
 'words.none': 'Nobody has said anything in this chapter yet.',
 'next.count': '%s of %s', 'next.done': 'Everything here is done.', 'next.locked': 'Go on with the story to open this.', 'next.tree': 'Open the story guide',
 'settings': 'Settings', 'settings.on': 'on', 'settings.off': 'off', 'settings.reset': 'Back to normal',
 'settings.hud_size': 'Size of the task lines', 'settings.subtitle_size': 'Size of subtitles', 'settings.text_speed': 'Text speed', 'settings.text_speed.0': 'all at once', 'settings.text_speed.1': 'slow', 'settings.text_speed.2': 'normal', 'settings.text_speed.3': 'fast',
 'settings.waypoint': 'Marker in the world', 'settings.tasks_outside': 'Task lines in other worlds', 'settings.motion': 'Moving menus', 'settings.camera_roll': 'Camera roll on brooms', 'settings.camera_shake': 'Camera shake', 'settings.fov_change': 'Speed changes the view',
 'settings.flashes': 'Flashes', 'settings.blur': 'Blur', 'settings.particles': 'Amount of particles', 'settings.dread_screen': 'Darkness near Voldemort', 'settings.jump_scares': 'Sudden scares', 'settings.whispers': 'Whispers behind you', 'settings.struggle': 'Wand struggle', 'settings.struggle.tap': 'tap', 'settings.struggle.pulse': 'tap on the pulse', 'settings.struggle.hold': 'hold',
 'settings.hint.hud_size': 'Task lines, prompts and messages', 'settings.hint.subtitle_size': 'Words spoken while you play', 'settings.hint.text_speed': 'How fast people talk in conversations', 'settings.hint.waypoint': 'A small gold mark where your task is',
 'settings.hint.tasks_outside': 'Off: the task shows only at Hogwarts. The menu always has it', 'settings.hint.motion': 'Slides and fades in menus and cards', 'settings.hint.camera_roll': 'How far the view leans with the broom', 'settings.hint.camera_shake': 'Heavy steps, explosions', 'settings.hint.fov_change': 'The view widens when you fly fast',
 'settings.hint.flashes': 'Bright full-screen light', 'settings.hint.blur': 'Dreams, memories and visions', 'settings.hint.particles': 'Fewer is faster', 'settings.hint.dread_screen': 'How much light and colour he takes from the picture', 'settings.hint.jump_scares': 'Figures and words that are gone at the second look', 'settings.hint.whispers': 'Voices and breath close to your ear', 'settings.hint.struggle': 'How you push when two spells meet. All three can win',
 'dialogue.continue': 'Click or space', 'dialogue.skip': 'Esc: skip', 'dialogue.choose': 'Choose', 'dialogue.accept': 'I will do it', 'dialogue.decline': 'Not now', 'dialogue.follow': 'Go on',
 'ask.yes': 'Yes', 'ask.no': 'No', 'ask.key': '[%s] %s',
 'after': 'After the story', 'after.rematches': 'Rematches', 'fights': 'Boss fights', 'fights.pick': 'Choose an opponent. Your friends are asked, too.', 'after.pick': 'Choose what is different, then an opponent.', 'after.last_scene': 'One last scene', 'after.last_scene.hint': 'A sunny platform, and somebody who does not dare to open a letter',
 'after.left': 'Still to find', 'after.need_hogwarts': 'Go to Hogwarts first.',
 'mod.faster_tells': 'Faster', 'mod.no_second_wind': 'No second wind', 'mod.mixed_moves': 'Mixed moves', 'mod.bolt_only': 'Bolt only',
 'mod.hint.faster_tells': 'Warnings are shorter', 'mod.hint.no_second_wind': 'Whoever falls stays down', 'mod.hint.mixed_moves': 'Moves of two opponents', 'mod.hint.bolt_only': 'No spells but the bolt',
 'boss.troll': 'The troll', 'boss.basilisk': 'The basilisk', 'boss.dementors': 'The dementors', 'boss.dragon': 'The dragon', 'boss.voldemort_return': 'The graveyard', 'boss.nagini': 'Nagini', 'boss.voldemort_final': 'The last duel',
 'rematch.join': '%s wants to face %s again. Join?', 'rematch.later': 'Rematches open when the story is over.', 'rematch.scene': 'Others are playing their story there. Try again later.', 'rematch.missing': 'This fight cannot start now.', 'rematch.running': 'Another fight is still going on.', 'rematch.lesson': 'Finish your lesson first.',
}

# How to reach an advancement whose own description only speaks to somebody who already has it. Used by the journal page "Next".
# Ranks of the classes are not listed: for them the generator takes the "Next: ..." part of the rank before.
HOW = {
 'classes/root': 'Reach the first rank in any subject: take a lesson. Open the menu (H), then Skills, to see who teaches where.',
 'houses/root': 'Sit down under the Sorting Hat in the Great Hall.',
 'houses/first_100': 'Earn 100 points for your house: lessons, exams, quests, secrets and matches count.',
 'houses/first_300': 'Earn 300 points for your house: lessons, exams, quests, secrets and matches count.',
 'houses/cup': 'Be the house with the most points at the end of the story. Off the story, and after it, every 500 points win the cup.',
 'spells/ten': 'Learn 10 spells. Lessons teach most of them; Barnaby in Hogsmeade sells scrolls.',
 'spells/twenty': 'Learn 20 spells. Barnaby sells some, side quests give the odd ones.',
 'spells/thirty_five': 'Learn 35 spells. Look at lessons and exams, side quests and secrets.',
 'spells/all': 'Learn every spell that Hogwarts will teach: lessons, exams, side quests, scrolls and secrets.',
 'spells/dark': 'After the ending, look for a cursed scroll in the places where he used to be.',
 'brooms/root': 'Ride a broom: press B to call it.',
 'creatures/root': 'Look at a magical creature. The lake, the forest and Hagrid\'s hut are good places.',
 'relics/root': 'Follow the story of chapter 6 to the Sword of Gryffindor. Explorers cast Revelio at the still pool in the forest.',
 'relics/locket': 'Get the locket in chapter 6, or cast Revelio at its hiding place deep in the forest when you explore. Then mend it with Reparo.',
 'relics/cup': 'Get the cup in chapter 6, or cast Revelio at its hiding place in the deep vault when you explore. Then mend it with Reparo.',
 'relics/diadem': 'Get the diadem in chapter 6, or cast Revelio at its hiding place in the Room of Requirement when you explore. Then mend it with Reparo.',
 'relics/hallows': 'Hold the Cloak, the Stone and the Wand. Explorers find the Stone with Revelio in the clearing of the forest and win the Wand in the last duel (menu H, Boss fights).',
 'bosses/rematch': 'Beat a boss from the menu (H): after the story, or at any time when you explore.',
 'bosses/all': 'Beat all seven bosses from the menu (H): after the story, or at any time when you explore.',
 'secrets/root': 'Find a secret. Revelio and Lumos help, and so does Point Me.',
 'secrets/twenty': 'Find 20 secrets. Astronomy\'s star compass points to the next.',
 'secrets/forty': 'Find all 40 secrets. Astronomy\'s star compass points to the next.',
}

# order, icon, title, pages of the Wizard's Book. At most 500 characters a page, so nothing is cut.
BOOK = {
 'saga_first_steps': (11, 'hogwarts_saga:acceptance_letter', 'Hogwarts Saga', [
  ('Your story', 'It starts with a letter from an owl. Read it and say yes. From then on the line at the top left always tells you what to do next, where it is, and on which floor.\n\nLost the letter? Type /saga letter.'),
  ('Finding the way', 'A small gold needle beside the task points to it. A gold mark hangs in the air at the place itself.\n\nPress H for the menu. There you can choose which task the needle follows, and travel to any place you have already visited.'),
  ('Friends', 'Play the story alone, together, or each your own: H, With whom? One can be in chapter two while the others are in chapter five. Whoever joins later gets what the story has given so far.\n\nThe same page takes you to a friend, or to a friendly duel.\n\nPress Y to point at something. Everybody near sees the mark for eight seconds.'),
  ('Going home', 'Leave Hogwarts from the menu (H) or type /hogwarts. You return to the exact place you came from. Nothing you carry is ever lost at school, not even when you fall.')]),
 'saga_keys': (12, 'minecraft:oak_sign', 'Keys', [
  ('With a wand', 'Use: cast the chosen spell.\nAttack: a quick bolt.\nSneak and use: a ward that stops one hit from the front. In its first moment it throws a spell back.\n\nV: next spell. Hold V and press 1 to 4: cast that one at once.\nN: next set of spells.\nHold Z: the spell book.'),
  ('Everything else', 'H: menu.\nJ: journal.\nB: call your broom, or put it away.\nLeft Alt: sidestep, once you have learned it.\nY: point something out.\n\nEvery key can be changed in Options, Controls.')]),
 'saga_classes': (13, 'minecraft:lectern', 'Classes', [
  ('Getting better', 'Nine subjects, each with three lessons and an exam for every rank: Student, Adept, Expert, Master.\n\nLearn it in class, use it outside, prove it in the exam. Every rank gives you something new to do.'),
  ('What now?', 'Open the menu (H), then Skills. The page of a subject says which lesson comes next, who teaches it and where.\n\nThe story asks for a rank only twice. Any subject will do, and one of you is enough.')]),
 'saga_journal': (14, 'minecraft:writable_book', 'Your journal', [
  ('What it keeps', 'Press J.\n\nStory: where you are and what has happened.\nPeople: who needs help.\nAlbum: the pictures in the mirror.\nCards: famous wizards from chocolate frogs.\nWords: everything that was said to you.\nNext: one open step for every branch of the story guide.'),
  ('The story guide', 'Press L and choose the page with the letter. Each advancement says plainly what to do next. The middle line is the story; the branches are spells, brooms, creatures, potions, places and secrets.')]),
}
