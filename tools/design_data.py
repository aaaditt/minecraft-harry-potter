#!/usr/bin/env python3
"""Single source for the design tables. Writes design/*.json, core's Stage.java and the generated parts of DESIGN.md, and checks them.
usage: python tools/design_data.py [--check]"""
import json, re, sys
from pathlib import Path
import design_tables as T
ROOT = Path(__file__).resolve().parent.parent
def table(text, *cols):
    out = []
    for line in text.strip().splitlines():
        if not line.strip() or line.startswith('#'): continue
        p = [x.strip() for x in line.split('|')]
        assert len(p) == len(cols), f'{len(p)} fields, expected {len(cols)}: {line}'
        out.append(dict(zip(cols, p)))
    return out

LOOKS = table(T.LOOKS, 'id', 'type', 'main', 'core', 'edge', 'shape', 'motion', 'impact', 'residue')
MOODS = table(T.MOODS, 'id', 'sky', 'fog', 'stars', 'air', 'sound', 'use')
GOALS = table(T.GOALS, 'stage', 'id', 'text', 'marker', 'count', 'reward')
SHOTS = table(T.SHOTS, 'id', 'pos', 'yaw', 'pitch', 'fov', 'time', 'mood', 'stage', 'focus')
MASSING = table(T.MASSING, 'id', 'centre', 'size', 'wall', 'tip', 'roof')
BODIES, BOSS_BODIES = (table(x, 'id', 'size', 'shape', 'colours', 'idle', 'move', 'voice') for x in (T.BODIES, T.BOSS_BODIES))
BOSS_TIME = table(T.BOSS_TIME, 'id', 'hp', 'props', 'open', 'fixed', 'plan')
GATES = table(T.GATES, 'boss', 'gate', 'ways')
HAPPENED = table(T.HAPPENED, 'id', 'by')
NOTE_BY = {x['id']: x for x in table(T.NOTE_BY, 'id', 'by', 'when')}
HOW = {x['id']: x for x in table(T.HOW, 'id', 'by', 'when')}
META = {x['id']: x for x in table(T.META, 'id', 'enter', 'needs', 'target', 'min', 'int', 'walk', 'time', 'mood', 'tease_title', 'tease_icon', 'tease')}
listed = lambda s: [] if s == '-' else [x.strip() for x in s.split(',')]

CHAPTERS = {1: 'The Letter', 2: 'What the Walls Remember', 3: 'The Cold', 4: 'The Goblet Burns Twice', 5: 'The Room That Was Needed', 6: 'Seven Pieces', 7: 'The Battle of Hogwarts', 8: 'After'}

# id | anchor | what happens and how it completes | verb | reward | next-step line (objective text of this stage) | advancement title | icon
STAGES = table('''
c1_letter | - | An owl circles the player in the overworld and drops one letter (HPWW's own letter is swapped for ours). Completes when any player reads it and signs with "I will come"; the signature strip matters in chapter 4. The map builds unseen meanwhile. On arrival each player is asked once: follow the story, or explore freely. The menu changes it at any time | arrive | - | Read the letter the owl dropped (right-click it) | An Owl at the Window | hogwarts_saga:acceptance_letter
c1_wand | DIAGON | A brick wall in a back yard: tap three bricks, it folds open, Diagon Alley. Ollivander asks 4 questions; two wrong wands wreck his shelves, the right one lets you blast three falling boxes. Completes on WAND_CHOSEN, or at once for a player who already owns a wand | choose | spell:flipendo | Go through the brick wall and let Ollivander find your wand | The Wand Chooses | four_houses:phoenix_feather_wand
c1_station | STATION | Run at the pillar between platforms nine and ten. Night train, 100 s, skippable: Ottilie Finch asks for a seat and has lost her toad, Caspian Rook looks in, the trolley comes by. In one window your reflection turns its head a moment before you do. Nobody mentions it. At the village platform Hagrid collects the signed letters and hands them to a thin professor. Completes on talking to Hagrid. The toad is optional (flag toad_found) | talk | knuts*986, item:four_houses:wizard_book, item:hogwarts_saga:chocolate_frog | Catch the night train, then talk to Hagrid on the platform | Mind the Gap | minecraft:rail
c1_crossing | LAKE | Lantern boats, 75 s. Something large lifts the boat and the lamp goes out; grindylows climb the side: knock five off with Flipendo or the bolt. The mist opens at view.headland and the whole castle stands there, lit. Skippable on a replay | ride | - | Take a lantern boat across the lake | First Sight | minecraft:lantern
c1_sorting | GREAT_HALL | Great Hall under the open sky, candles, four tables. The Hat asks 4 questions and comments on what you just did (toad, grindylows). Caspian is sorted before you and is unkind to Ottilie. Dumbledore stops at your place and asks what you were afraid of today (saved as fear_answer) | feast | points*10, item:hogwarts_saga:house_scarf | Walk up to the Sorting Hat in the Great Hall | Better Be... | four_houses:sorting_hat
c1_charms | CHARMS | Flitwick's first lesson, Charms 1. Teaches Lumos, Wingardium Leviosa, the loadout and the spell book | lesson | spell:lumos, spell:wingardium_leviosa | Go to Charms: ground floor, west corridor, feathers on the carpet | Swish and Flick | minecraft:feather
c1_mirror | DADA | Professor Crane, kind and tired, gives the halves of a cracked mirror to two friends; alone, Ottilie gets the other half in front of you. It is useful and warm: it points to your friend and keeps pictures. Solve your common room's door, find your bed. A cold polite voice in the glass says your name | explore | item:hogwarts_saga:mirror_shard | Visit Professor Crane, then find your house's common room and your bed | A Gift for Two | hogwarts_saga:mirror_shard
c1_troll | GREAT_HALL | Pumpkin feast. The doors fly open: a troll. Ottilie is missing; she ran down to let Filch's trapped cat out. The glass tells you, correctly, which corridor. Follow the broken doors to the undercroft. She has barred one door already and shouts that the chandeliers are loose. BOSS troll | boss | bundle:chapter_1, spell:rennervate, points*50 | A troll is loose. Go down to the undercroft beside the Potions dungeon: Ottilie is there | Bigger Than It Smells | four_houses:troll_club

c2_writing | LIBRARY | Wet writing on the library corridor wall. Ottilie stands beside it, stone still: the one time she is a victim. Inspect the writing, the puddle and her hand mirror | inspect | - | Something happened outside the library, first floor. Look closely | Written in the Damp | minecraft:ink_sac
c2_defence | DADA | Crane insists that you learn to defend yourself: Defence 1. When he shows the ward his hand shakes; he hides it in his sleeve. He asks, lightly, whether the mirror has spoken | lesson | spell:protego, spell:expelliarmus | Take your first Defence lesson with Professor Crane, first floor | Tell and Answer | minecraft:shield
c2_clues | LIBRARY | Three clues in any order, made for splitting up. Flitwick teaches Revelio at the start and the torn library page is its practice target (Caspian left it there; he denies it) | search | - | Find three clues: library, Hagrid's hut and the ruined bathroom | Follow the Spiders | minecraft:spider_eye
c2_remedy | GREENHOUSE | Potions 1 with Snape, or Herbology 1 with Sprout: earmuffs on, repot one crying mandrake. Either makes the Mandrake Restorative for Ottilie | lesson | item:hogwarts_saga:mandrake_restorative, item:four_houses:wiggenweld_potion*2 | Help make a cure: Potions with Snape, or Herbology with Sprout | A Bitter Remedy | hogwarts_saga:mandrake
c2_entrance | CHAMBER | The bathroom taps hiss a tune of four notes: turn the four serpent taps in that order. After two misses the glass hums the tune for you, and says you owe it nothing. Or ask Myrtle, who has heard it before; she hums it gladly if you were kind to her | puzzle | - | Go to the ruined bathroom and repeat the tune of the taps | The Tune in the Pipes | minecraft:copper_trapdoor
c2_descent | CHAMBER | A hall of shed skin and stone snakes. Light by Lumos; look at the floor, not at the eyes. A lost pupil's satchel hangs in a web across the only way and holds Diffindo. The diary lies on the last step and offers a bargain in the mirror's voice | stealth | spell:diffindo | Cross the hall of snakes. Do not look into the eyes | Eyes Down | minecraft:snow_block
c2_basilisk | CHAMBER | BOSS basilisk. The Sword comes to whoever stands between the snake and somebody else; at the end a fang goes into the diary. The first crack runs across your mirror | boss | bundle:chapter_2, item:hogwarts_saga:basilisk_fang, points*60 | Defeat the basilisk. Watch its reflection in the dark pools | The King of Serpents | hogwarts_saga:basilisk_fang
c2_waking | HOSPITAL | On the stairs Snape sees you, wet and bleeding, and says nothing to anybody. Dumbledore sits by Ottilie's bed and shows you how he warms his hand before a spell. Give the Restorative; she wakes: she saw not the snake but a face behind it. Choose a favourite subject for the year | talk | spell:episkey, points*20 | Bring the cure to Ottilie in the hospital wing, first floor | Warm Hands | minecraft:golden_carrot
c2_flight | QUIDDITCH | Hooch waits with a Shooting Star for each of you: Flying 1, then one free lap round the towers at sunset. The glass takes a picture | fly | points*10 | Meet Madam Hooch at the Quidditch pitch before the sun is down | Up! | four_houses:shooting_star

c3_match | QUIDDITCH | Your first match, short form: first to 30 or 2 minutes, one role, no Snitch, against Caspian's side. Fred and George are the Beaters. Winning or losing both move on, with other lines | play | points*10 | Play your first match against Caspian's team | First to Thirty | hogwarts_saga:quaffle
c3_lights | HOGSMEADE | Butterbeer in the snow after the match; then the lamps die one by one. Rosmerta throws you a lit torch and the word for it: Incendio. Light four braziers and lead four villagers past them to the inn. Crane covers one with his own cloak and walks on without it | escort | item:hogwarts_saga:butterbeer*2 | Light the braziers and bring four villagers into the Three Broomsticks | Lights Out | hogwarts_saga:butterbeer
c3_patronus | DADA | Defence 2: the Patronus. Which memory do you hold on to? The answer, your house and your wand core choose your animal, for good. Crane teaches it with unusual urgency; his own wand gives only smoke | lesson | spell:patronus | Learn the Patronus from Professor Crane, first floor | Something Happy | minecraft:end_rod
c3_map | LIBRARY | Night. The way to Filch's office is the Night Patrol: whoever has the XP passes the Defence Adept exam on it. Steal the blank parchment past him and his cat, or ask Fred for a distraction and walk in. When Filch catches somebody, Crane says he sent them, and takes the blame | stealth | item:hogwarts_saga:marauders_map | Take the blank parchment from Filch's office, ground floor, unseen | Up to No Good | hogwarts_saga:marauders_map
c3_forest | FOREST | The map shows Corvin Thale walking into the forest. That name is on a shield in the trophy room and on a stone in the graveyard. Hagrid teaches Creatures 1, the bow, with Buckbeak; then ride after the name and land in the clearing | tame | points*10 | Meet Hagrid and win Buckbeak's trust, then follow the name on the map | The Dead Man's Name | minecraft:lead
c3_willow | WILLOW | The name went under the Whomping Willow. Fang hides behind you. Touch the knot and go in | dodge | - | Freeze the Whomping Willow: press the knot at its foot | It Hits Back | minecraft:pale_oak_sapling
c3_shack | SHACK | Remus Lupin, chained upstairs. He was hunting a dead man, the map saw him near the library on the night of the attack, and he will not explain the claw marks. Crane arrives and calls him the servant. Who stays unbound? (flag trusted_lupin.) Whoever opens the map in this room reads the truth: Lupin's dot says Lupin, Professor Crane's says Thale | choice | - | Search the Shrieking Shack | Two Stories | minecraft:iron_chain
c3_lake | LAKE | BOSS dementors. Whoever you believed stands free with a lamp, the other is tied in a worse place; Buckbeak lies hurt between them. At the end the Host comes, your light fails, and a silver animal charges from the far shore. If you believed Crane, he shields one of you before he runs | boss | bundle:chapter_3, points*60 | Protect everyone at the lake shore. Your Patronus is the only thing that works | Expecto | minecraft:white_dye
c3_truth | HOSPITAL | Lupin names him: Corvin Thale, recorded dead for eleven years, Voldemort's servant. The dementors had come for him, and you drove them off. The mirror was his gift. Lupin tests it: it will not burn, sink or stay lost; dropped, it lies on your pillow again. It hears you. Dumbledore lends you a Time-Turner: somebody is still missing at that lake | talk | item:hogwarts_saga:time_turner, item:hogwarts_saga:chocolate_frog*3 | Speak to Lupin in the hospital wing, first floor | What We Did | hogwarts_saga:chocolate_frog
c3_shore | LAKE | 90 s earlier, on the far shore. Two small figures in your colours are losing. Nobody comes. Cast it: the silver animal was yours. The Time-Turner breaks | rescue | points*20 | Nobody else is coming. Cast your Patronus across the lake | Somebody Has To | minecraft:clock

c4_names | GREAT_HALL | The Goblet gives Bram Ashdown's name, then a third name, then a fourth: yours, both. Nobody believes you. Bram least of all | watch | - | Go to the Great Hall for the choosing of the champions | We Did Not Put Them In | minecraft:soul_campfire
c4_flying | QUIDDITCH | Hooch's bludger dodge, Flying 2 (whoever has it already flies the storm course). Then Bram, still angry, races you round the towers. Finishing is enough | race | item:four_houses:nimbus_2000, spell:accio | Train with Madam Hooch at the pitch, then race Bram | Off the Ground | four_houses:nimbus_2000
c4_dragon | DRAGON | BOSS dragon: take the golden egg | boss | bundle:chapter_4, item:hogwarts_saga:golden_egg, points*50 | Enter the arena and take the golden egg from the dragon | The Egg | hogwarts_saga:golden_egg
c4_ball | GREAT_HALL | Winter ball: twelve firs, ice-blue banners, snow that vanishes above the tables. One dance, four directions to the music, with your friend, Ottilie or Luna; or say good night and go up, which also completes it. Bram thaws a little | dance | item:hogwarts_saga:dress_robe, points*10 | Go to the winter ball in the Great Hall, or wish everybody good night | One Dance | minecraft:snowball
c4_lake | LAKE | The egg only screams in air; open it under water at the boathouse. Then swim: merfolk hold Bram's little brother Toby and Caspian, whom nobody expected you to save. One each, 4 minutes | swim | spell:ascendio, points*20 | Open the egg under water, then free the two hostages in the lake | An Hour Underwater | hogwarts_saga:gillyweed
c4_maze | QUIDDITCH | 90 s in a hedge maze that closes behind you. Point Me is taught at the gate. One encounter: a blast-ended skrewt has Bram in a corner. Help him (flag helped_bram) or run past; he reaches the cup when you do, and all of you touch it | maze | - | Find the cup at the centre of the maze | Every Hedge Moves | minecraft:oak_leaves
c4_graveyard | GRAVEYARD | The cup is a Portkey. Crane waits with a cauldron and holds up a burnt strip of paper: your signature, torn from the letter you signed for the owl. Bram hears it and knows he was wrong. BOSS voldemort_return, with Bram beside you all the way. He uses your names and everything you told the glass | boss | points*60, item:hogwarts_saga:goblet_slip | Survive. When the cup glows, reach it | He Is Back | four_houses:voldemort_wand
c4_return | HEADMASTER | Nobody wants to believe it. Dumbledore does. He gives the mirror back and says why: he hears what you tell it, so choose what you tell it | talk | points*20 | Tell Dumbledore. The stair is behind the gargoyle, seventh floor | Believed by One | minecraft:amethyst_cluster

c5_decree | GREAT_HALL | Umbridge's first decree: no wands in class. Whom do you warn, Flitwick or Hagrid (flag warned_flitwick or warned_hagrid)? The other is marched out through the Great Hall in front of everybody. That night the mirror cracks by itself, and Dumbledore's hand is black | choice | - | Read the decree on the Great Hall door, then warn one teacher | By Order | minecraft:paper
c5_lesson | TRANSFIGURATION | A cat on the desk jumps, and lands as Professor McGonagall. The door is locked and she teaches Transfiguration 1 all the same. Umbridge knocks in the third round: everything must look like dull reading until she leaves | lesson | spell:reparo | Go to Transfiguration, ground floor, east side. Professor McGonagall teaches all the same | Behind a Locked Door | minecraft:goat_horn
c5_room | REQUIREMENT | Walk past the blank wall three times, thinking of what you need. A door grows | puzzle | - | On the seventh floor, walk past the blank wall three times | A Door That Was Not There | minecraft:dark_oak_door
c5_recruit | LIBRARY | Win four students in any order, each with a different small task. Bram's broom can be taken back from the pink office, or you lend him your own | errands | item:hogwarts_saga:da_coin | Recruit four students for the club | Four of Us Is an Army | hogwarts_saga:da_coin
c5_club | REQUIREMENT | Duelling 1, and you teach it: you call the moves, they copy you. Door: one subject at Adept in the party | teach | spell:petrificus_totalus, spell:confringo | Teach the club in the hidden room, seventh floor (one of you needs any subject at Adept) | Lesson Plan | minecraft:target
c5_vision | HOSPITAL | Through the mirror one player sees what a dark figure sees: Lupin cornered by three Death Eaters. The seer guides, the other fights; alone, the vision comes in flashes. Lupin is saved. The figure looked back, and saw the hidden door through your eyes | split | points*20 | Follow the vision to the dungeon and get Lupin out | Someone Else's Eyes | minecraft:ender_eye
c5_tournament | REQUIREMENT | Two-against-two final, Caspian and his partner, touches only. Luna keeps score wrongly and nobody minds | duel | item:hogwarts_saga:duelling_medal, points*20 | Win the club final in the hidden room, seventh floor | En Garde | hogwarts_saga:duelling_medal
c5_breach | REQUIREMENT | Caspian says it: his father made him mend a cabinet, and tonight it opens. (caspian_trusted: he says so in time and you get 20 s more.) The wall bursts. Hold the room 90 s while the others leave. Outside, Fred and George's fireworks drive Umbridge across the lawn towards the sound of hooves | hold | spell:desmaius, points*40 | Hold the hidden room until everybody is out | Ninety Seconds | minecraft:firework_rocket
c5_tower | ASTRONOMY | The dark mark stands over the tower. Fight up three landings beside a failing Dumbledore, who saves each of you once and then freezes you behind a curtain. Caspian, sent by his father, disarms him. Voldemort's order goes to Crane, who cannot do it. Snape can. Crane sees you, and closes the curtain. Below, the whole school stands round him: raise your wand. Light by light the green goes out | climb | bundle:chapter_5 | The dark mark is over the Astronomy Tower. Climb | The Longest Stair | minecraft:spyglass

c6_bequest | HEADMASTER | Caspian waits on the stair with his wand raised and shaking: take it from me, before I have to use it. Cast Expelliarmus. In the office: a sleeping portrait, a cracked ring, a parcel addressed in Snape's handwriting, a sealed Snitch, and a list: diary, ring, locket, cup, diadem, the snake, and one line crossed out | disarm | item:hogwarts_saga:deluminator, item:hogwarts_saga:sealed_snitch, spell:apparate | Go up to the headmaster's office: behind the gargoyle, seventh floor | What He Left | hogwarts_saga:deluminator
c6_doe | FOREST | A silver doe waits at the forest edge. Follow her without a light to the still pool. The Sword lies under the ice: melt it or cut it, then dive | follow | item:four_houses:godric_gryffindor_sword | Follow the silver doe from the forest edge. Put out your light | Whose Is She | minecraft:packed_ice
c6_relics | FOREST | Locket, cup and diadem in any order (section 6.6). Each listens; each answer empties a part of Hogsmeade. Whisper a false place into the mirror and the patrol goes there instead. Door for the third one: one subject at Expert | heist | - | Find and destroy the locket, the cup and the diadem, in any order | Three Bad Heirlooms | four_houses:slytherin_locket
c6_memory | HEADMASTER | Walk inside the silver memory: a boy, two halves of a mirror, a friend. Find three details that are wrong. As he breaks the glass the memory stops; the last seconds are torn out | observe | points*20 | Pour the silver memory into the pensieve in the headmaster's office | The Boy with the Glass | minecraft:light_blue_dye
c6_nagini | SHACK | BOSS nagini. She wears Ottilie's voice first; halfway through the real Ottilie arrives, furious, and shouts over it. Severed, the snake speaks the missing line: what I put in the glass I gave to two children | boss | bundle:chapter_6, points*60 | Someone is calling from the Shrieking Shack | Not Ottilie | hogwarts_saga:nagini_scale
c6_mirror | COURTYARD | Every window and puddle shows him. The halves pull towards each other; bring them together. Six cracks draw the dark mark, one stroke short. It does not break. Ottilie, quietly: it wants something back for everything it gave | join | - | Bring the two halves together in the courtyard | The Seventh Piece | hogwarts_saga:mirror_shard

c7_bell | GREAT_HALL | Midnight. McGonagall teaches you Sonorus and you wake the castle with it. Everybody you helped is here, and each absence is somebody you did not | gather | points*20 | Answer the bell: gather in the Great Hall | All Who Came | minecraft:bell
c7_prepare | COURTYARD | Choose three defences of nine. 4 minutes, or ring the bell early | prepare | spell:piertotum_locomotor | Set up three defences, then ring the courtyard bell | Every Lesson Counts | minecraft:iron_block
c7_gates | ARRIVAL | Three waves at two gates. Split or stay; the others hold the second gate less well. In wave 3 Lucan Rook leads the west attack and his son shuts the gate in his face. Imogen Vale does not come back from the bridge, whatever you did | defend | points*60 | Hold the bridge gate and the west gate | Not One Step | minecraft:iron_door
c7_truce | LAKE | One hour of truce. Snape is dying in the boathouse: Voldemort believes the wand obeys him. He gives you a silver thread; poured into the dark water it shows 60 s, skippable: who stood in the corridor every night since your first | listen | points*20 | Somebody left a light in the boathouse below the castle | What He Did Not Say | minecraft:string
c7_goodbye | GREAT_HALL | He wants the two with the mirror. The teachers would stop you, so do not tell them. Slip out past four people you know, busy with the wounded; you may stop at any of them for one line. Only Ottilie guesses: she gives you her toad, or, if you are alone, comes along | slip away | - | Leave the Great Hall quietly. You may stop on the way | Nobody Asks | minecraft:lantern
c7_forest | FOREST | Hold the Snitch: it opens, a small black stone. Dumbledore, Snape and Imogen walk beside you to the edge of the clearing. There each of you gives the glass one of its pictures, chosen alone, without seeing the other's choice. When both have, it breaks, and takes you with it. Voldemort sends Crane to look. He kneels, sees you breathe, and says: nothing left here | walk | item:hogwarts_saga:mirror_frame, item:hogwarts_saga:resurrection_stone | Walk into the forest. Hold the Snitch | The Quiet Walk | hogwarts_saga:mirror_frame
c7_station | STATION | White fog, no trains. On the bench the boy from the memory, half a mirror in his hand, waiting for the friend he betrayed; across the rails, that friend. Each of you hears one half. Give him your empty frame, or keep it. Dumbledore, at the way out, repeats your answer from the first night | reconcile | - | Sit down with the boy on the bench | Between Trains | minecraft:white_stained_glass
c7_final | COURTYARD | Voldemort learns of the lie. Crane steps in front of the first curse meant for you. BOSS voldemort_final. Only a man now, with a wand that hesitates | boss | bundle:chapter_7, points*150 | Finish it, in the courtyard | Only a Man | four_houses:elder_wand
c7_dawn | GREAT_HALL | Dawn through the open ceiling, breakfast among rubble. Each person has one line that depends on what you did. An empty chair with one thing of Imogen's: carry it to the memorial. Carve Crane's name there, or leave the space blank. House cup. Something pink hangs on a centaur's spear | remember | item:hogwarts_saga:order_medal, item:hogwarts_saga:house_cup | Go in to breakfast | Morning | hogwarts_saga:order_medal

c8_after | COURTYARD | Free play: rematches with modifiers, all lessons, Mastery limit lifted, festival in Hogsmeade, leftover secrets counted. The menu offers one last scene of 60 s: a sunny platform, everybody who is left, and a new first-year who does not dare to open a letter. You hand it over | free | - | The castle is yours. Open the menu to see what is left to find | And Then | minecraft:cake
''', 'id', 'anchor', 'what', 'verb', 'reward', 'objective', 'title', 'icon')

assert [s['id'] for s in STAGES] == list(META), 'META and STAGES differ: ' + str(set(META) ^ {s['id'] for s in STAGES})
for s in STAGES:
    s.update({k: v for k, v in META[s['id']].items() if k != 'id'}); s['spoiler'] = s['tease_title'] != '-'; s['rest'] = s['id'] in T.RESTS
    s['goals'] = [{k: v for k, v in g.items() if k != 'stage'} for g in GOALS if g['stage'] == s['id']]
    s['goal_mode'] = T.GOAL_MODE.get(s['id'], 'all') if s['goals'] else '-'

# id | name | subject whose rank improves it | provider | state | cd s | effect | learned from | rank upgrades: Adept / Expert / Master. Type and look: design_tables.LOOKS
SPELLS = table('''
flipendo | Flipendo | defence | FH | FH | 2 | Knocks the target back, 1 damage | c1_wand; Barnaby 3 G | wall hit +2 / interrupts a cast / 3-block cone
diffindo | Diffindo | transfiguration | FH | FH | 3 | Cutting bolt, 4 damage; cuts ropes, webs and vines | c2_descent; Barnaby 6 G | 2 targets / cuts through shields / returns at half
expelliarmus | Expelliarmus | duelling | FH | FH | 5 | Target drops its held item | c2_defence; Barnaby 5 G | item flies to you / stagger unarmed / holds weapon 5 s
desmaius | Stupefy | defence | FH | FH, renamed in English by lang | 3 | 0.5 damage, push, Slowness IV 5 s | c5_breach; Barnaby 8 G (Defence 1) or Defence lesson 1 Exceeds | drops guard / interrupts / pierces to a 2nd target
protego | Protego | defence | FH | FH | 20 | 8 s dome, Resistance III, reflects projectiles | c2_defence; Barnaby 6 G | stops HPWW trails / perfect ward refunds half / covers a friend
petrificus_totalus | Petrificus Totalus | duelling | FH | FH | 20 | Freezes 7 s | c5_club; Barnaby 10 G (Duelling 1) | first hit does not free / next hit +4 / spreads at half time
patronus | Expecto Patronum | defence | FH | FH, renamed in English by lang | 45 | Your own animal (section 7.3) charges, dementors flee. With no enemy near it runs to your friend and says your last ping | c3_patronus (Defence lesson 2); Barnaby 15 G (Defence 2) | 120 ticks, radius 8 / circles you first / radius 10, heals friends
incendio | Incendio | charms | FH | FH | 2 | 3 damage, burns 5 s, lights candles, burns webs | c3_lights; Barnaby 7 G | target glows / harmless embers 3 s / jumps to 1 more
confringo | Confringo | duelling | FH | FH | 6 | Explosion, 10 damage, radius 3, no block damage | c5_club; Barnaby 20 G (Duelling 2) | waits on a block 1.5 s, or until a foe is within 3 / no self damage / smoke 2 s
sectumsempra | Sectumsempra | none | FH | FH | 8 | 6 damage and bleeding 8 s | quest hidden_page | never improves
crucio | Crucio | none | FH | FH | 15 | Wither II, Slowness III 6 s | cursed scroll in Voldemort's old camp: Defence Expert, or after the story | never improves
imperio | Imperio | none | FH | FH | 30 | Controls a creature 60 s | cursed scroll in the Restricted Section vault: Defence Expert, or after the story | never improves
avada_kedavra | Avada Kedavra | none | FH | FH | 120 | Kills, bosses take 20 | cursed scroll in the graveyard crypt: Defence Expert, or after the story | never improves
lumos | Lumos | charms | ours | core | 1 | Light 14 that follows you until cast again (Nox); survives other casts | c1_charms (Charms lesson 1) | shows secrets within 8 / spiders keep 5 away / cast while lit: the light flies ahead for 30 s
wingardium_leviosa | Wingardium Leviosa | charms | ours | core | 3 | Lift a prop or creature you look at and carry it up to 10 s; scroll moves it nearer | c1_charms (Charms lesson 1) | 13 s / floating target takes +25% / lifts a 2nd
depulso | Depulso | charms | ours | core | 3 | Strong push; hurls what you are carrying (4 damage where it lands) | Charms lesson 2 | 2 s / wall hit 3 damage / cone, 3 targets
accio | Accio | charms | ours | core | 3 | Pulls items within 12, a held weapon off a rack, your broom, or a light creature | c4_flying; Barnaby 12 G (Charms 2) | 18 blocks / pulls you a dropped wand / pulls 3 creatures
revelio | Revelio | charms | ours | core | 8 | Pulse 16 blocks: outlines secrets, marked props, creatures through walls 5 s | c2_clues; Barnaby 5 G | 24 blocks / shows hidden enemies / marks stay for friends
alohomora | Alohomora | charms | ours | core | 2 | Opens saga locks of your Charms rank, iron doors and trapdoors | Charms lesson 2 | level 2 locks / level 3 locks / opens doors for friends within 8
colloportus | Colloportus | charms | ours | full | 12 | Holds a door shut 20 s; creatures cannot pass | scroll in the library | 30 s / door pushes back / 2 doors
silencio | Silencio | charms | ours | full | 15 | Target cannot cast for 4 s; breaks a cast in progress; creepers cannot explode, screamers go quiet | Charms exam Adept | 5 s / also slows / spreads to 1
finite_incantatem | Finite Incantatem | charms | ours | core | 6 | Ends magic on you or the target: slowness, levitation, sizes, webs; an enemy summoner loses its helpers | Charms exam Adept | also poison / also weakness / everyone within 4
aguamenti | Aguamenti | charms | ours | core | 4 | Water jet 1.5 s: puts out fire, fills cauldrons, pushes, slows burning foes; leaves no water | Barnaby 6 G | 2.5 s / hits 2 / soaked targets take +2 from cold
glacius | Glacius | charms | ours | full | 8 | Frost cone: Slowness III 3 s, freezes water into a path that melts after 20 s | quest light_fingers | 4 s / 5 s and brittle +2 / freezes 1 solid
lumos_solem | Lumos Solem | herbology | ours | full | 20 | Sunburst radius 6: 6 damage to undead, vines and dark creatures let go | Herbology lesson 3 | radius 7 / 8 damage / blinds 2 s
herbivicus | Herbivicus | herbology | ours | full | 10 | Grows plants in 3x3 one stage; flowers open along the ray | Herbology lesson 1 | 2 stages / 5x5 / also heals friends standing there 2
orchideous | Orchideous | herbology | ours | full | 10 | Conjures a bouquet; a gift that saga people remember | quest sprouts_bouquet | more kinds / bees follow 10 s / never wilts
scourgify | Scourgify | charms | ours | full | 6 | Cleans webs, slime, dye, stench and nausea in 3 blocks | quest cleaning_day | 4 blocks / 5 / also polishes: gear repairs 2%
muffliato | Muffliato | charms | ours | full | 25 | 15 s: creatures notice you only within 3 blocks | scroll in the dungeon | 20 s / covers friend / 25 s
arresto_momentum | Arresto Momentum | charms | ours | core | 12 | 3 s of slow fall for everyone within 6; arrows and spells inside slow to a crawl | Flying lesson 2 | 4 s / 8 blocks / drops projectiles
ascendio | Ascendio | charms | ours | full | 8 | Launches you 9 blocks up, no fall damage from it; out of water 14 | c4_lake; Barnaby 8 G (Charms 1) | 11 / steer while rising / takes a friend
carpe_retractum | Carpe Retractum | charms | ours | full | 6 | Rope of light: pulls you to a solid block or a light target to you, 16 blocks | Duelling lesson 2 | 20 / 24 / swing
disillusionment | Disillusionment | charms | ours | full | 40 | You shimmer 10 s; creatures lose you unless you attack | secret moody_trunk | 12 s / 15 s / friend too
apparate | Apparate | charms | ours | full | 20 | Vanish and appear up to 24 blocks away where you look; not in fights with a Closed Gate rune | c6_bequest; Barnaby 40 G (Charms 3) | 32 / 15 s cooldown / takes a friend
point_me | Point Me | astronomy | ours | core | 1 | Wand tip points to the current objective for 5 s; cast again while it shows: to the nearest undiscovered secret | c4_maze; Barnaby 7 G (Astronomy 1) | distance shown / two secrets / 3 s trail to follow
reparo | Reparo | transfiguration | ours | core | 20 | Rebuilds marked broken things; repairs a held item by 15% | c5_lesson (Transfiguration lesson 1) | 20% / 25% / 35% and friend's armour
vera_verto | Vera Verto | transfiguration | ours | full | 30 | Non-boss creature under 20 max health becomes a small animal 5 s | Transfiguration lesson 3 | 6 s / 8 s / 10 s
duro | Duro | transfiguration | ours | full | 15 | A 3x2 stone screen rises before you for 6 s | Transfiguration lesson 2 | 8 s / 4x3 / can be pushed (Shaper)
geminio | Geminio | transfiguration | ours | full | 30 | A copy of you stands 6 s and draws attacks | Transfiguration exam Adept | 8 s / bursts for 3 / two copies
engorgio | Engorgio | charms | ours | full | 20 | Target 1.6x size and +20% damage for 10 s; on you or friends | Barnaby 12 G | 12 s / 1.8x / +2 hearts
reducio | Reducio | charms | ours | full | 20 | Target half size, -30% damage 8 s; you fit through small gaps | Barnaby 12 G | 10 s / -40% / 12 s
bombarda | Bombarda | transfiguration | ours | core | 10 | Breaks marked weak walls and rubble; else 5 damage, big knockback, radius 4 | quest bram_apology or Defence exam Expert | 6 / 7 / two charges
reducto | Reducto | duelling | ours | full | 7 | Narrow bolt, 7 damage, ignores shields, breaks conjured things | Duelling lesson 3 | 8 / pierces 2 / breaks boss armour marks
impedimenta | Impedimenta | defence | ours | full | 10 | Lays a line; the first 3 foes to cross it move at 30% for 4 s; stops a runner at once | Defence lesson 1 Outstanding or Barnaby 9 G | 5 foes / trips them / 2 lines
incarcerous | Incarcerous | defence | ours | full | 18 | Ropes root one target 4 s; it can still cast | quest wolfsbane; Barnaby 12 G (Duelling 2) | 5 s / also silences / ropes 2
relashio | Relashio | defence | ours | core | 8 | Breaks any grip (vines, coils, webs, ropes, willow) on you or a friend; attackers let go | Herbology lesson 2 | throws them back / 5 s immunity / all within 4
riddikulus | Riddikulus | defence | ours | core | 4 | Turns a boggart into something silly; other foes stop to laugh 1 s | quest boggart_cupboard | 1.5 s / 2 s / whole group
obliviate | Obliviate | charms | ours | full | 25 | Non-boss creature forgets you for 20 s | quest restless_portrait | 30 s / 2 targets / it wanders off
levicorpus | Levicorpus | duelling | ours | full | 14 | Hangs a target upside down 2.5 s; a brute shows its weak spot: next hit +4 | quest hidden_page | 3 s / +25% damage / items fall out
tarantallegra | Tarantallegra | duelling | ours | full | 14 | Target dances 3 s and cannot attack | Duelling exam Adept | 4 s / spreads / music
serpensortia | Serpensortia | duelling | ours | full | 30 | Conjures a snake that fights for you 15 s | Caspian (if trusted) or Duelling exam Expert | 20 s / poison / two snakes
protego_maxima | Protego Maxima | defence | ours | full | 60 | Plants a ward radius 5 for 12 s; enemy spells and arrows stop at it | c7_bell; Barnaby 30 G (Defence 3) | 14 s / 6 blocks / foes slowed at the edge
piertotum_locomotor | Piertotum Locomotor | transfiguration | ours | full | 90 | Two stone knights fight beside you for 30 s | c7_prepare; Barnaby 30 G (Transfiguration 3) | 40 s / three / shields for friends
episkey | Episkey | potions | ours | core | 12 | Heals 5 health on a friend you look at or yourself | c2_waking (Madam Pomfrey); Barnaby 8 G (Potions 1) | 6 / also stops bleeding / 8
vulnera_sanentur | Vulnera Sanentur | potions | ours | full | 45 | Heals 14 over 6 s, stops bleeding, both must stand still | Potions exam Expert | 5 s / may walk / 18
rennervate | Rennervate | potions | ours | core | 15 | Raises a downed friend at 12 blocks or clears stun | c1_troll; Barnaby 6 G | 16 blocks / with 6 health / two friends
immobulus | Immobulus | charms | ours | full | 14 | Everything small and flying within 8 hangs still for 5 s: pixies, bats, arrows, thrown things | quest pixie_outbreak | 6 s / 10 blocks / also enemy spells for 1 s
avis | Avis | charms | ours | full | 16 | Six birds circle you, each stops one projectile; cast again (Oppugno) and they attack, 1 damage each | Charms lesson 3 | 7 birds / they blind 1 s / 9 birds
flagrate | Flagrate | charms | ours | full | 3 | Draw a burning sign on a wall for 5 min; your friend sees it through walls within 32 | Barnaby 5 G | 10 min / 3 signs / choose the colour
sonorus | Sonorus | charms | ours | full | 30 | Your next chat line stands in large letters before everybody within 100 blocks; sleepers wake | c7_bell; Barnaby 5 G | 150 blocks / it echoes / whole castle
evanesco | Evanesco | transfiguration | ours | full | 10 | Removes a conjured thing, a barricade or a spilled potion you look at, 8 blocks | Transfiguration lesson 2 Exceeds or Barnaby 8 G | 12 blocks / conjured enemies too / all within 4
''', 'id', 'name', 'subject', 'by', 'tier', 'cd', 'effect', 'learn', 'ranks')

# id | module | name | source | recipe (rows/key) or - | use
ITEMS = table('''
acceptance_letter | core | Acceptance Letter | owl on first join; /saga letter | - | read: travel to Hogwarts, start of the story
mirror_shard | story | Half of a Cracked Mirror | c1_mirror | - | shows your friend's direction; keeps six pictures; cracks once for each destroyed piece; soulbound until c7_forest
mirror_frame | story | Empty Mirror Frame | c7_forest | - | keepsake, wall-placeable
basilisk_fang | bosses | Basilisk Fang | basilisk | - | destroys relics; does not wear out
nagini_scale | bosses | Nagini Scale | Nagini | - | ingredient; wall trophy
dragon_scale | bosses | Dragon Scale | chapter_4 bundle, secret dragon_eggshell, dragon rematch | - | ingredient for the dragonhide coat
golden_egg | story | Golden Egg | c4_dragon | - | screams in air, sings under water
da_coin | story | Club Coin | c5_recruit | - | right-click: calls your friend (join prompt)
duelling_medal | story | Duelling Medal | c5_tournament | - | trophy
order_medal | story | Order Medal | c7_dawn | - | trophy, wearable pin
house_cup | magic | House Cup | c7_dawn; every 500 house points after it, or off the story | - | block, shows the winning colours
portkey | core | Old Boot | craft; c1_station | L_L/LEL/LLL L=minecraft:leather E=minecraft:ender_pearl | hold 2 s: same as /hogwarts, both ways
wandmakers_bench | magic | Wandmaker's Bench | craft; Ollivander 2 G | SAS/WWW/P_P S=minecraft:stick A=minecraft:amethyst_shard W=#minecraft:planks P=minecraft:dark_oak_log | block: wood + core + 3 sanding strokes = FH wand with its own look
wand_core_unicorn_hair | magic | Unicorn Tail Hair | unicorn glade (gift), Ollivander 4 G; craft | _S_/SGS/_S_ S=minecraft:string G=minecraft:ghast_tear | wand core
wand_core_dragon_heartstring | magic | Dragon Heartstring | dragon rematch, Ollivander 4 G; craft | _B_/BMB/_B_ B=minecraft:blaze_powder M=minecraft:magma_cream | wand core
wand_core_phoenix_feather | magic | Phoenix Tail Feather | headmaster's phoenix (gift), Ollivander 4 G; craft | _G_/GFG/_G_ G=minecraft:gold_nugget F=minecraft:feather | wand core
broom_twigs | magic | Broom Twigs | craft; forest | TTT/TST T=minecraft:stick S=minecraft:string | broom repair and recipes
broom_kit | magic | Broom Servicing Kit | craft; Mirabel 1 G | _H_/LTL H=minecraft:honeycomb L=minecraft:leather T=hogwarts_saga:broom_twigs | +10% boost length for 10 minutes
house_scarf | magic | House Scarf | c1_sorting; craft | WWW/W_W W=#minecraft:wool | head-slot scarf in your house colours, rank glow
school_robe | magic | School Robe | Gladrags 1 G; craft | B_B/BWB/BBB B=minecraft:black_wool W=#minecraft:wool | chest slot, house lining, trim shows Masteries
invisibility_cloak | magic | Cloak of Invisibility | secret mirror_room | - | hold use: creatures and players cannot see you; drains a 30 s meter
marauders_map | magic | The Marauder's Map | c3_map | - | section 12.5
chocolate_frog | magic | Chocolate Frog | Honeydukes 5 S; c3_truth | - | hops away once, then food and a card; ends dementor chill
frog_card | magic | Famous Wizard Card | chocolate frogs | - | 24 cards, album page in the journal, no duplicates until complete
butterbeer | magic | Butterbeer | Three Broomsticks 3 S | - | 4 food, warmth 60 s: slower dementor drain
pumpkin_juice | magic | Pumpkin Juice | Great Hall tables; craft | shapeless minecraft:pumpkin minecraft:sugar minecraft:glass_bottle | 5 food
every_flavour_beans | magic | Every-Flavour Beans | Honeydukes 2 S | - | random tiny effect with a comment
gillyweed | mastery | Gillyweed | greenhouse; c4_lake | - | water breathing and swim speed 4 min
mandrake | mastery | Mandrake | greenhouse pot, Herbology 2 | - | thrown: stuns 2 s in 4 blocks
snare_seed | mastery | Snare Seed | Herbology rank 4 | - | roots enemies 4 s
earmuffs | mastery | Earmuffs | greenhouse; craft | WIW/W_W W=minecraft:pink_wool I=minecraft:iron_ingot | protects from mandrake cry and banshee
star_chart | mastery | Star Chart | Astronomy 1 | - | shows the next secret's direction, 60 s cooldown
remembrall | magic | Remembrall | Hogsmeade 2 G | - | glows red when a finished lesson, note or reward is waiting
time_turner | story | Time-Turner | c3_truth (lent); broken after c3_shore | - | used once in c3_shore; the broken one replays any chapter's boss or scene as a memory after the ending
deluminator | magic | Deluminator | c6_bequest parcel | - | takes the light of lamps within 12 and gives it back
quaffle | magic | Quaffle | Quidditch shed | - | match ball
golden_snitch | magic | Golden Snitch | first match win | - | trophy; shows your best flying time
quidditch_crate | magic | Quidditch Crate | pitch; craft | LLL/LQL/LLL L=minecraft:oak_log Q=minecraft:leather | block: starts a match anywhere on the pitch
owl_post_box | magic | Owl Post Box | craft; owlery | _F_/PCP/PPP F=minecraft:feather P=#minecraft:planks C=minecraft:chest | block: send letters and up to 9 stacks to a friend; holds undelivered rewards
enchanted_letter | magic | Letter | craft | shapeless minecraft:paper minecraft:feather minecraft:ink_sac | write, address, give to an owl
howler | magic | Howler | Zonko's 1 S | - | a letter that shouts
extendable_ears | magic | Extendable Ears | Zonko's 5 S | - | hear talk behind a door, marks people through walls 10 s
dungbomb | magic | Dungbomb | Zonko's 2 S | - | cloud that lures and distracts, NPCs complain
decoy_detonator | magic | Decoy Detonator | Zonko's 5 S | - | runs off making noise, draws guards
polyjuice_potion | magic | Polyjuice Potion | c6_relics (cup); brew | cauldron | look like a chosen saga person for 5 min
felix_felicis | magic | Felix Felicis | Potions Master | cauldron | 3 min: windows in lessons and fights are wider, one deadly blow misses
amortentia | magic | Amortentia | brew | cauldron | creatures follow you 60 s; the smell line is personal
veritaserum | magic | Veritaserum | brew | cauldron | one extra honest line from a saga person
draught_of_peace | magic | Draught of Peace | brew | cauldron | clears dementor chill and calms creatures 60 s
dragonhide_coat | magic | Dragonhide Coat | craft | SLS S=hogwarts_saga:dragon_scale L=minecraft:leather_chestplate | armour; dragon, fire and spell damage -20%, in boss fights too
pensieve | castle | Pensieve | headmaster office; after the ending | - | block: watch seen scenes again
floating_candle | castle | Floating Candle | craft 8 | _C_/_G_ C=minecraft:candle G=minecraft:glowstone_dust | block, hangs in the air
house_banner_gryffindor | castle | Gryffindor Banner | craft | WWW/WGW/_S_ W=minecraft:red_wool G=minecraft:gold_nugget S=minecraft:stick | block
house_banner_hufflepuff | castle | Hufflepuff Banner | craft | WWW/WGW/_S_ W=minecraft:yellow_wool G=minecraft:gold_nugget S=minecraft:stick | block
house_banner_ravenclaw | castle | Ravenclaw Banner | craft | WWW/WGW/_S_ W=minecraft:blue_wool G=minecraft:gold_nugget S=minecraft:stick | block
house_banner_slytherin | castle | Slytherin Banner | craft | WWW/WGW/_S_ W=minecraft:green_wool G=minecraft:gold_nugget S=minecraft:stick | block
niffler_treat | creatures | Shiny Button | craft 4 | shapeless minecraft:gold_nugget minecraft:iron_nugget | lures nifflers without a coin
creature_whistle | creatures | Silver Whistle | Creatures rank 2 | - | calls your hippogriff
sketchbook | creatures | Creature Sketchbook | Creatures 1 | - | watch a creature 5 s to sketch it; opens FH's bestiary page
goblet_slip | story | Burnt Signature | c4_graveyard | - | the strip from your own letter; journal page
mandrake_restorative | story | Mandrake Restorative | c2_remedy | - | wakes Ottilie; then used up
sealed_snitch | story | Sealed Snitch | c6_bequest | - | will not open; warm in the hand near the forest edge; opens in c7_forest
resurrection_stone | story | The Stone | c7_forest; afterwards in the leaves of the clearing | - | hold: a pale figure stands beside you for 10 s, once a day
dress_robe | magic | Dress Robe | c4_ball; Gladrags 1 G | - | chest slot, cosmetic, house lining
treacle_tart | magic | Treacle Tart | Great Hall plates | - | 6 food
shepherds_pie | magic | Shepherd's Pie | Great Hall plates | - | 8 food
sunday_roast | magic | Sunday Roast | Great Hall plates | - | 10 food
sherry_trifle | magic | Trifle | Great Hall plates | - | 6 food
porridge | magic | Porridge | Great Hall plates | - | 5 food
pumpkin_pasty | magic | Pumpkin Pasty | Honeydukes 2 S; trolley | - | 6 food
enchanted_ceiling | castle | Enchanted Ceiling | craft 8 | GGG/GEG/GGG G=minecraft:glass E=minecraft:ender_eye | block: a roof from outside, open sky from inside
portrait | castle | Moving Portrait | Zonko's 10 S | - | block, three sizes; heads follow you, sleep at night
school_trunk | castle | School Trunk | dormitory; craft | LLL/LCL/III L=minecraft:leather C=minecraft:chest I=minecraft:iron_ingot | block, 27 slots of your own, the same content in every trunk you own
''', 'id', 'module', 'name', 'source', 'recipe', 'use')

CREATURES = table('''
thestral | creatures | 40 hp, tame | forest thestral clearing | nobody sees it before c5_tower; then second flying mount
centaur | creatures | 60 hp, neutral | centaur circle | answers in riddles, shoots a warning arrow first
unicorn | creatures | 50 hp, shy | unicorn glade | flees sprinting players; gives a tail hair once per player
bowtruckle | creatures | 6 hp | bowtruckle tree, wand-wood trees | sits on your shoulder, picks one lock per 10 min
cornish_pixie | creatures | 6 hp | Defence class, tower eaves | steals hats, lifts items; swarm of 5; Immobulus
boggart | creatures | 30 hp | wardrobes, maze | takes the shape of the last boss that beat you; Riddikulus
phoenix | creatures | immortal | headmaster office | heals once a day; song in c6
house_elf | creatures | 20 hp | kitchens | cooks, gives food, clean lines
ghost | creatures | immortal | castle corridors | Nearly Headless Nick, the Bloody Baron, the Fat Friar, the Grey Lady, Myrtle: each two lines per chapter, set paths through walls
owl | creatures | 6 hp | owlery, post | carries letters, lands on the arm
student | creatures | 20 hp, immortal | corridors, halls | 12 looks, walk timetables, react to spells and house points
merperson | creatures | 30 hp | lake | guards in c4_lake
grindylow | creatures | 10 hp | lake | grabs ankles, Relashio
fire_crab | creatures | 24 hp | Hagrid's pen, rocky forest edge | jumps back by its own blast
fluffy | creatures | 150 hp | locked third-floor corridor (secret) | sleeps to music
giant_squid | creatures | scenery | lake | lifts the boat at c1_crossing; passes the Slytherin windows; rescues who drowns
whomping_willow | forest | immortal | willow | see section 5.5
knight_statue | magic | 40 hp | Piertotum Locomotor, castle niches | allied construct
conjured_serpent | magic | 12 hp | Serpensortia | allied or enemy
peeves | creatures | immortal | corridors, at most once in 10 min | drops water and chalk, sings a new rude couplet about your last failure; flees from the Baron, Riddikulus or Silencio; fights for you in c7
fang | creatures | 40 hp, immortal | Hagrid's hut, forest | drools, hides behind you; shows where not to go
blast_ended_skrewt | creatures | 40 hp | maze, Hagrid's pen later | fires backwards, flies forwards; only its underside is soft
aragog | creatures | cannot be fought | webbed hollow | blind; answers two questions, then allows his children to eat you
''', 'id', 'module', 'stats', 'where', 'idea')

SUBJECTS = {
 'charms': ('Charms', 'Professor Flitwick', 'Charms classroom, ground floor', 'minecraft:feather'),
 'defence': ('Defence Against the Dark Arts', 'the Defence teacher', 'Defence classroom, first floor', 'minecraft:shield'),
 'flying': ('Flying', 'Madam Hooch', 'Quidditch pitch', 'four_houses:shooting_star'),
 'potions': ('Potions', 'Professor Snape', 'Potions dungeon', 'four_houses:cauldron'),
 'herbology': ('Herbology', 'Professor Sprout', 'greenhouse on the west lawn, ground level', 'hogwarts_saga:mandrake'),
 'creatures': ('Care of Magical Creatures', 'Hagrid', "paddock at Hagrid's hut", 'hogwarts_saga:sketchbook'),
 'astronomy': ('Astronomy', 'Professor Sinistra', 'Astronomy Tower', 'hogwarts_saga:star_chart'),
 'transfiguration': ('Transfiguration', 'Professor McGonagall', 'Transfiguration classroom, ground floor, east side', 'minecraft:goat_horn'),
 'duelling': ('Duelling', 'Professor Flitwick', 'Great Hall stage, later the hidden room', 'hogwarts_saga:duelling_medal'),
}
RANK_WHAT = {
 'charms': ('Lumos and Wingardium Leviosa are yours', 'Lumos now shows secrets', 'choose Lightbringer or Conductor', 'charms reach more targets'),
 'defence': ('spells hit a little harder', 'your Patronus is stronger', 'choose Guardian or Hunter', 'Protego covers your friend'),
 'flying': ('tighter turns and a quicker boost', 'a second boost', 'barrel roll (Left Alt)', 'a longer boost, and your broom comes at once'),
 'potions': ('the spoon shows the next turn', 'your potions are Fine', 'four bottles from a clean brew', 'your potions are Perfect'),
 'herbology': ('Sprout keeps a bed for you', 'mandrakes to throw', 'vines and webs hold you less', 'snare seeds'),
 'creatures': ('hippogriffs bow sooner', 'a whistle for your hippogriff', 'stronger mounts', 'a companion joins fights'),
 'astronomy': ('the star compass', 'you see better at night', 'Aligned: a quick next spell', 'clear sight in boss fights'),
 'transfiguration': ('Reparo is yours', 'wider Diffindo', 'choose Mender or Shaper', 'you can become an animal (empty hand, hold sneak and use)'),
 'duelling': ('sidestep (Left Alt)', 'your disarm brings you the weapon', 'choose Duellist or Tactician', 'you hold a disarmed weapon'),
}
NOTES = {
 'charms': 'lumos_chamber: light the bottom of the Chamber | float_troll: float a troll or its club | push_ledge: push an enemy off a ledge | candles: light 10 candles with Incendio | hidden_sign: find a hidden sign with Lumos | lift_friend: lift a friend or a student over a wall | push_two: push two enemies at once | old_locks: open three old locks in the castle',
 'defence': 'drive_dementor: drive off a dementor | reflect: reflect a projectile | clean_duel: beat a Death Eater unhurt | sidestep_slam: step out of a troll slam | patronus_save: save someone with a Patronus | into_water: knock an enemy into water | block_curse: stop the Killing Curse with Protego | shack_night: search the shack at night',
 'flying': 'under_bridge: fly under the bridge | tower_landing: land on the Astronomy Tower | big_dive: dive 60 blocks and pull up | win_match: win a Quidditch match | snitch: catch the Snitch | shack_flight: fly to the shack | lake_skim: cross the lake within 3 blocks of the water | wingman: fly beside a friend or Hooch for 30 s',
 'potions': 'brew_4: brew 4 kinds | brew_8: brew 8 kinds | brew_all: brew all 15 kinds | heal_friend: heal a friend or an NPC with a bottle | cure_fight: cure a poison in a fight | double_blast: hit two enemies with one Exploding Fluid | own_herbs: brew with herbs you grew | hidden_page: find Snape\'s hidden page',
 'herbology': 'harvest: harvest your bed | three_herbs: grow fern, berries and poppy | free_creature: free a creature from vines | willow: freeze the willow | mandrake_stun: stun with a mandrake | bowtruckle: find the bowtruckle tree | share_herb: feed a friend or a student a herb | save_web: burn a web to free someone',
 'creatures': 'wild_trust: earn a wild hippogriff\'s trust | niffler_back: get loot back from a niffler | feed_three: feed three kinds | thestral: see a thestral | unicorn: meet the unicorn without running | sketch_six: sketch six kinds | ride_together: ride beside a friend or Hagrid | spare_spider: let a fleeing acromantula go',
 'astronomy': 'full_night: watch the sky from the tower for a minute | star_marks: find 3 star marks | shack_by_stars: find the shack from the forest by stars | dark_mark: trace the dark mark | prophecy: hear the centaur\'s prophecy | cache: open a hidden cache | chart: correct the wrong chart in the library | stargaze: stargaze with a friend or Luna',
 'transfiguration': 'bridge: mend a broken bridge | cut_rope: drop something by cutting its rope | five_creatures: transform 5 kinds | stone_cover: hide from a spell behind stone | fix_gear: repair a friend\'s or student\'s gear | living_statue: find the statue that was once alive | gallery: mend the gallery portraits | passage: open the caved-in passage',
 'duelling': 'disarm_eater: disarm a Death Eater | return_spell: return a spell in a real fight | beam: win a beam lock | only_disarm: win with only Expelliarmus | friend_duel: duel a friend or the club champion | comeback: beat a rival after losing first | petrify_cast: petrify an enemy in mid-cast | untouched: win without being touched',
}

# side branches: id | parent | title | description (says what to do next) | icon | criterion | frame
SIDE = table('''
houses/root | story/root | House Colours | You have a house. Earn it points: lessons, quests and kindness count. See the hourglasses in the entrance hall | hogwarts_saga:house_scarf | done | task
houses/first_100 | houses/root | A Good Term | Your house has 100 points. Next: 300 | minecraft:gold_nugget | done | task
houses/first_300 | houses/first_100 | The Hourglass Fills | 300 points. Off the story, and after its ending, every 500 points win the cup | minecraft:gold_ingot | done | goal
houses/cup | houses/first_300 | House Cup | Your house won the cup. Put it where everybody can see it | hogwarts_saga:house_cup | done | challenge
houses/common_rooms | houses/root | A Knock at Every Door | Enter all four common rooms: a password, a riddle, a rhythm and a wall | minecraft:oak_door | gryffindor,hufflepuff,ravenclaw,slytherin | goal
spells/root | story/root | A Spellbook of Your Own | Hold Z for the spell book. Learn 5 spells from lessons, scrolls and people | four_houses:spell_scroll | done | task
spells/ten | spells/root | Ten Incantations | Next: 20 spells. Barnaby sells some, side quests give the odd ones | minecraft:book | done | task
spells/twenty | spells/ten | Well Read | Next: 35 spells. Ask the portraits | minecraft:writable_book | done | goal
spells/thirty_five | spells/twenty | Walking Library | Next: all {teach} spells that Hogwarts will teach | minecraft:enchanted_book | done | goal
spells/all | spells/thirty_five | Every Word There Is | You know every spell except the ones nobody should | hogwarts_saga:time_turner | done | challenge
spells/bench | spells/root | Wandmaker | Make a wand at the Wandmaker's Bench: any wood, one core, three strokes | hogwarts_saga:wandmakers_bench | done | task
spells/combo | spells/root | Two Wands, One Idea | Land a pair spell within 3 s: the spell book marks which spells fit together | minecraft:fire_charge | done | goal
spells/beam | spells/combo | Priori | Win a beam struggle | minecraft:blaze_rod | done | goal
spells/dark | spells/all | The Ones Nobody Should | You found a cursed scroll. You may put it back | minecraft:wither_rose | done | challenge
brooms/root | story/root | A Broom of Your Own | You own a broom. Press B to call it, W to fly, look down to dive, sprint to boost. Hooch has more to teach at the pitch | four_houses:shooting_star | done | task
brooms/dive | brooms/root | Out of the Sun | Dive to 1.6 times your broom's cruising speed for a second. Next: a full match at the pitch | minecraft:feather | done | task
brooms/nimbus | brooms/root | A Better Broom | Fly a Nimbus 2000 or better. Mirabel in Hogsmeade sells them | four_houses:nimbus_2001 | done | task
brooms/firebolt | brooms/nimbus | The Fastest There Is | Fly a Firebolt. Save 80 galleons, or win the Quidditch cup: it is the prize | four_houses:firebolt | done | challenge
brooms/match | brooms/dive | Quidditch Player | Finish a full match. Start one at the crate on the pitch. Next: win | hogwarts_saga:quaffle | done | task
brooms/win | brooms/match | Ten Points at a Time | Win a match. Next: catch the Snitch yourself | hogwarts_saga:quidditch_crate | done | goal
brooms/snitch | brooms/match | Seeker | Catch the Golden Snitch | hogwarts_saga:golden_snitch | done | goal
brooms/cup | brooms/win | The Quidditch Cup | Beat all three other houses in full matches. The prize is a Firebolt | four_houses:hogwarts_badge | done | challenge
potions/root | story/root | Bubble | Brew any potion in a cauldron: water, fire, ingredients, then stir as the screen shows | four_houses:cauldron | done | task
potions/five | potions/root | Shelf Space | Brew 5 kinds. The Wizard's Book lists the recipes | four_houses:essence_of_dittany | done | task
potions/fine | potions/five | Clear to the Bottom | Brew a Fine potion (Potions Adept) | four_houses:wit_sharpening_potion | done | goal
potions/polyjuice | potions/five | Not Yourself Today | Brew or drink Polyjuice | hogwarts_saga:polyjuice_potion | done | goal
potions/felix | potions/fine | Liquid Luck | Brew Felix Felicis (Potions Master) | hogwarts_saga:felix_felicis | done | challenge
creatures/root | story/root | Something in the Water | You have seen a magical creature. Look at more: the Wizard's Book keeps a page for each | hogwarts_saga:sketchbook | done | task
creatures/hippogriff | creatures/root | Manners | Bow to a hippogriff (sneak and look) and ride it. Next: find the forest's shy ones | minecraft:lead | done | task
creatures/niffler | creatures/root | Light Fingers | Get your gold back from a niffler | hogwarts_saga:niffler_treat | done | task
creatures/unicorn | creatures/hippogriff | Slowly, Slowly | Walk, never run, up to the unicorn in its glade | minecraft:white_dye | done | goal
creatures/thestral | creatures/hippogriff | Now You See Them | Something pulls the carriages. Look at the harness between the gate and the station | minecraft:bone | done | goal
creatures/centaur | creatures/unicorn | Mars Is Bright | Hear the centaurs out at their circle | minecraft:bow | done | goal
creatures/fluffy | creatures/niffler | Three Heads, One Lullaby | Put the third-floor guard to sleep with music | minecraft:note_block | done | challenge
creatures/bestiary | creatures/centaur | Fantastic, All of Them | Sketch 20 kinds of creature | minecraft:spyglass | done | challenge
relics/root | story/c6_doe | Founders' Things | The Sword is yours for good. Four founders left four treasures. The headmaster's office has a book about them | four_houses:godric_gryffindor_sword | done | task
relics/sword | relics/root | Worthy | Carry the Sword: it takes in what makes it stronger | four_houses:godric_gryffindor_sword | done | goal
relics/locket | relics/root | A Quiet Locket | Destroy the locket, then mend it with Reparo to wear it safely | four_houses:slytherin_locket | done | goal
relics/cup | relics/root | A Clean Cup | Destroy the cup, then mend it: a drink from it heals once a day | four_houses:helga_hufflepuff_cup | done | goal
relics/diadem | relics/root | A Clear Head | Destroy the diadem, then mend it: spells recover faster | four_houses:ravenclaw_diadem | done | goal
relics/all | relics/diadem | Four Founders | Hold all four treasures, clean | minecraft:nether_star | sword,locket,cup,diadem | challenge
relics/hallows | story/c7_dawn | Master of Nothing Much | Three things people die for: the Cloak, the Stone and the Wand. Having held them is enough | four_houses:elder_wand | cloak,stone,wand | challenge
explore/root | story/root | Wander | Visit 5 places. Each place you reach can be travelled to from the menu (H) | minecraft:map | done | task
relics/cloak | explore/root | Hidden in Plain Sight | Find the Cloak. The tall mirror on the fifth floor of the Odd Stair knows | hogwarts_saga:invisibility_cloak | done | goal
explore/fifteen | explore/root | Knows the Way | Visit 15 places | minecraft:compass | done | task
explore/all | explore/fifteen | Every Stone | Visit every place, the Chamber too | minecraft:recovery_compass | done | goal
explore/hogsmeade | explore/root | Butterbeer Weather | Have a butterbeer in the Three Broomsticks. Next: Honeydukes, and its cellar | hogwarts_saga:butterbeer | done | task
explore/passages | explore/hogsmeade | Mischief Managed | Use four secret passages: behind the witch, behind the mirror, under the willow, behind Gregory | hogwarts_saga:marauders_map | witch,mirror,willow,gregory | goal
explore/kitchens | explore/root | Tickle the Pear | Find the kitchens under the Great Hall | minecraft:bowl | done | task
explore/forest | explore/root | Off the Path | Find six places in the Forbidden Forest: car, circle, glade, thestrals, hollow, still pool | minecraft:dark_oak_sapling | car,circle,glade,thestrals,hollow,pool | goal
secrets/root | explore/root | Something Behind It | You found a secret. There are {secrets} in all. Revelio and Lumos help | minecraft:lantern | done | task
secrets/twenty | secrets/root | Curious | 20 secrets. Astronomy's star compass points to the next | minecraft:clock | done | goal
secrets/forty | secrets/twenty | Nothing Left to Hide | All {secrets} secrets | minecraft:end_crystal | done | challenge
secrets/cards | secrets/root | Collector | Fill the album: 24 famous wizard cards from chocolate frogs | hogwarts_saga:frog_card | done | goal
secrets/post | secrets/root | Owl Post | Send a letter. The owlery is up the west tower | hogwarts_saga:enchanted_letter | done | task
side/root | story/root | People Have Lives | Help somebody. A quill over a head means they need something | minecraft:feather | done | task
side/five | side/root | Good Neighbour | Finish 5 side quests | minecraft:cookie | done | task
side/all | side/five | Everybody Knows You | Finish all {sides} side quests | minecraft:cake | done | challenge
bosses/rematch | story/c7_dawn | Once More | Beat any boss again from the menu. Next: all seven | minecraft:iron_sword | done | goal
bosses/all | bosses/rematch | Undefeated | Beat all seven bosses again after the ending | minecraft:netherite_sword | troll,basilisk,dementors,dragon,voldemort_return,nagini,voldemort_final | challenge
wandlore/root | spells/bench | The Other Wandmakers | Only with the Wizarding World mod: craft its Wand Crafting Table (diamond, amethyst, book, planks) | minecraft:amethyst_shard | done | task
''', 'id', 'parent', 'title', 'desc', 'icon', 'crit', 'frame')


# name | owner | near | what stands there
MARKERS = table('''
story.arrival | castle | 0 81 110 | where travel puts new arrivals
story.train_stop | grounds | 90 64 330 | village platform, where the train ride ends
story.hagrid_platform | grounds | 94 64 330 | Hagrid with a lantern
story.toad | grounds | 100 63 334 | gap under the train, reachable
story.wand_counter | grounds | 0 12 212 | Ollivander's counter in Diagon Alley, 3x3 clear in front, shelves that can fall
path.crossing | grounds | lake jetty to boathouse | 12 to 20 points for the guided boat, 45 s at 0.25 blocks a tick
story.boathouse | grounds | 60 64 130 | where the boat lands; dark basin 5x5 and 3 deep beside it; bench for c7_truce; stairs lead up to the castle
story.hat | castle | 40 82 -24 | Sorting Hat stool on the dais
story.goblet | castle | 40 82 -22 | goblet pedestal
story.decree | castle | 40 82 8 | board beside the Great Hall door
story.crane_desk | castle | -45 91 13 | Defence teacher's desk
story.common.gryffindor | castle | 70 111 -60 | fireside seat
story.common.hufflepuff | castle | 70 71 0 | fireside seat
story.common.ravenclaw | castle | -70 111 -60 | fireside seat
story.common.slytherin | castle | -70 66 0 | fireside seat
story.troll_trail | castle | 0 81 50 to -40 71 -40 | 5 points with breakable doors and claw marks
story.ottilie_undercroft | castle | -40 71 -52 | behind bars or barrels, visible from the arena
story.writing | castle | 45 91 28 | wall 5 wide; three inspect points 1 to 3 blocks apart
story.clue_page | castle | 52 91 48 | hidden shelf gap in the library
story.clue_spiders | grounds | -150 64 72 | line of 4 points leaving Hagrid's hut
story.clue_ghost | castle | 20 81 -44 | ruined bathroom, ground floor, by the window
story.taps | castle | 20 82 -48 | four sinks in a row, 1 point each
story.pipe_top | castle | 20 81 -50 | hole that opens
story.pipe_bottom | castle | 20 31 -18 | landing on sand, water or slime
story.snake_hall | castle | 18 30 -18 to 0 30 -18 | 4 points, stone snakes either side
story.diary | castle | 6 30 -19 | last step before the arena doors
story.hospital_bed | castle | 0 91 6 | bed with standing space on both sides
story.street_lamps | grounds | 60 67 300 to -45 67 300 | 10 lamps, light goes out one by one
story.broomsticks_door | grounds | 0 64 292 | door of the Three Broomsticks
story.filch_office | castle | 0 81 -20 | 9x9 room, ground floor, two doors, drawer block
path.filch | castle | round that office | loop of 6 to 10 points
story.forest_tracks | forest | -170 64 40 to -260 64 0 | 8 points
story.hippogriff | grounds | -150 64 48 | where the hippogriff waits
story.clearing_landing | forest | -260 64 0 | 9x9 clear of trees up to y 110
story.willow_trunk | forest | -150 64 -120 | centre of the trunk
story.willow_knot | forest | -147 65 -117 | the knot, visible and pressable
story.tunnel_a | forest | -150 60 -120 | squeeze point at the willow end
story.tunnel_b | grounds | 150 58 262 | squeeze point at the shack end
story.shack_room | grounds | 150 70 270 | upstairs room, at least 9x9
story.shore_patients | grounds | 165 64 146 | three spots: the free lamp holder, the bound one, Buckbeak
secret.prefects_bath | castle | Odd Stair, fifth floor | bath with water 3 deep; the egg can be opened here too
story.hostages | grounds | 200 44 150 | two spots on the lake floor, lake at least 18 deep here
path.maze | grounds | on the pitch | entry, 3 encounter rooms, cup. Hedges are display and blocks placed for the scene and removed after it
story.cup | grounds | 230 64 -40 | cup pedestal inside the maze
story.gargoyle | castle | 0 101 -58 | seventh floor, foot of the spiral stair that turns up to the headmaster's office
story.blank_wall | castle | -20 101 -56 | seventh floor corridor 12 long in front of a wall 5 wide
story.vision | castle | -45 71 -52 | corridor for the c5 vision fight, 5 wide, 20 long
story.tower_curtain | castle | 86 141 -4 | hiding place with a view of the parapet
story.parapet | castle | 94 141 0 | Dumbledore's last place; drop outside
story.pensieve | castle | 6 121 -74 | pensieve stand
story.portrait | castle | 0 124 -79 | wall for a 2x3 portrait
story.relic_locket | forest | -330 64 -60 | webbed hollow heart, outside Aragog's clearing
story.relic_cup | grounds | 45 58 312 | vault under the Gringotts counter
story.relic_diadem | castle | -20 101 -84 | hidden-things side of the Room
story.bell | castle | 0 85 38 | bell in a free-standing arch, north side of the courtyard, on the axis of the castle doors; pressable
story.gate_bridge | castle | 0 81 100 | centre of the bridge gate, 9 wide
story.gate_west | castle | -60 81 90 | centre of the west lawn gate, 9 wide
story.defences | castle | courtyard | 9 points in Subject order
story.waves | grounds | 0 64 160, -110 64 130 | spawn points outside the two gates
story.kings_cross | grounds | 90 12 330 | white platform room, sealed, 31x15x9, bench and a second platform across the rails
story.memorial | castle | 22 81 60 | east cloister; the stone appears in c7_dawn
boss.troll | castle | -40 71 -44 | undercroft 21x21x9, 4 pillars, 3 chandelier marks
boss.troll.chandelier | castle | in the undercroft | 3 points, hanging 6 above the floor
boss.basilisk | castle | 0 30 -20 | centre of the hall, radius 28
boss.basilisk.pool | castle | in the hall | 4 dark basins 5x5, water one deep over black floor: Fx.reflect draws here
boss.basilisk.pipe | castle | round the hall | 6 pipe mouths, 5 wide
boss.dementors | grounds | 165 64 140 | shore, flat radius 20
boss.dragon | grounds | 330 64 200 | arena centre, 8 rocks 4 wide and 4 high as cover
boss.dragon.nest | grounds | 330 64 178 | egg
boss.voldemort_return | grounds | -250 64 260 | between the graves, radius 20
boss.voldemort_return.cup | grounds | -262 64 272 | where the cup lies
boss.nagini | grounds | 150 64 270 | shack ground floor
boss.nagini.hole | grounds | in the shack | 4 to 6 points, 2 wide and 2 high
boss.voldemort_final | castle | 0 81 60 | courtyard centre, radial paving 41 wide, flat, radius 25; two fountains at story.fountain
lesson.charms.board | castle | -45 83 13 | centre of the 5x4 point plane; pupil stands 6 south
lesson.charms.floor | castle | -45 81 20 | centre of 15x15 clear floor
lesson.defence.wardrobe | castle | -45 91 13 | wardrobe
lesson.defence.floor | castle | -45 91 20 | centre of 15x15 clear floor
lesson.potions.cauldrons | castle | -40 71 -30 | 4 FH cauldrons, 3 apart
lesson.potions.shelves | castle | -48 72 -30 | 6 labelled shelf spots
lesson.transfiguration.stand | castle | 55 82 14 | centre of the 3x3 pattern stand
lesson.transfiguration.floor | castle | 55 81 20 | centre of 15x15 clear floor
lesson.herbology.start | castle | -85 81 70 | south end of an 11x24 greenhouse
lesson.herbology.pods | castle | in the greenhouse | 8 points
lesson.astronomy.orrery | castle | 90 141 0 | orrery 7x7
lesson.duelling.strip | castle | 40 81 -10 | two ends of a 3x15 strip
lesson.duelling.strip2 | castle | -20 101 -70 | the same in the Room of Requirement
lesson.creatures.pen | grounds | -158 64 60 | 13x13 fenced pen
path.flying.rings | grounds | round the pitch | 14 points for lesson rings
path.flying.circuit | castle | round the towers | 14 gates, one under the bridge
exam.late_corridor | castle | charms wing | 6 points
exam.night_patrol | castle | ground floor to Filch | 6 points, 60 blocks
exam.gallery | castle | third floor | 5 broken things
exam.forest_gathering | forest | edge | 8 plant spots, 4 used
exam.tracks | forest | edge | 10 points over 80 blocks
exam.circle | forest | -230 64 -90 | centaur stone circle
exam.sky_gates | forest | above the canopy | 10 gates
quidditch.centre | grounds | 230 65 0 | crate spot
quidditch.hoops_north | grounds | 230 73 -46 | 3 hoops, 3 inner radius, heights 7, 10, 7
quidditch.hoops_south | grounds | 230 73 46 | the same
quidditch.stands | grounds | round the pitch | 12 seats points for spectators
hogsmeade.ollivander | grounds | 20 64 300 | FH wand shop NPC spot: Ollivander's village branch
hogsmeade.broomsticks | grounds | 0 64 286 | bar counter
hogsmeade.honeydukes | grounds | 18 64 314 | counter
hogsmeade.zonko | grounds | -12 64 314 | counter
hogsmeade.gladrags | grounds | 44 64 314 | counter
hogsmeade.post | grounds | -34 64 286 | owl post counter
hogsmeade.brooms | grounds | 62 64 300 | Mirabel
hogsmeade.scrolls | grounds | 36 64 286 | Barnaby
hogsmeade.gringotts | grounds | 45 64 314 | exchange counter
passage.witch.a | castle | third floor | behind the one-eyed witch
passage.witch.b | grounds | Honeydukes cellar | trapdoor
passage.mirror.a | castle | Odd Stair, fourth floor | behind the mirror
passage.mirror.b | grounds | cave-in nook | treasure nook
passage.gregory.a | castle | east wing | behind the statue
passage.gregory.b | castle | outer east wall | postern
scroll.colloportus | castle | 60 91 30 | lectern with the scroll
scroll.muffliato | castle | -30 71 -10 | half-burnt note
scroll.diffindo | castle | 14 30 -14 | satchel of a lost pupil
safe.castle | castle | 0 91 10 | hospital wing bed: return point after death in the castle
safe.grounds | grounds | -140 64 60 | Hagrid's fire: return point after death outside
story.brick_wall | grounds | 0 12 236 | yard with the wall of bricks; a 5x5 part opens (block displays)
story.pillar | grounds | 86 12 222 | brick pillar you run through; fades to story.train
story.train | grounds | 80 12 208 | carriage set 7x40, sealed, 4 compartments, scrolling windows, one is the late mirror
story.troll_door | castle | 40 81 8 | Great Hall doors that burst open
view.headland | grounds | 84 64 150 | lake point where a cliff stops hiding the castle; the boat slows for 6 s
view.reveal_end | grounds | 70 64 138 | end of the slow part
story.trophy_shield | castle | third floor | shield with the name Corvin Thale
story.thale_stone | grounds | -240 64 252 | gravestone, the same name
story.braziers | grounds | 40 64 300 to -30 64 300 | 4 braziers on the street
story.far_shore | grounds | 205 64 172 | flat ledge opposite boss.dementors, line of sight over water
story.ball_floor | castle | 40 81 -8 | 11x11 dance floor when the tables are away
story.pink_office | castle | -58 91 20 | Umbridge's office behind the Defence classroom; confiscated brooms
story.cabinet | castle | -30 101 -84 | the vanishing cabinet
story.tower_landings | castle | 90 111 0 to 90 131 0 | three landings, 7 wide
story.tower_foot | castle | 90 81 26 | lawn below the tower, room for 14 people in a ring
story.white_tomb | grounds | 110 65 150 | white tomb on the shore, appears after c5_tower
story.doe_path | forest | -195 64 20 to -300 64 40 | 12 points
story.still_pool | forest | -300 64 40 | pool 7x7, 4 deep, ice, Sword at the bottom
story.memory | grounds | 140 12 330 | sealed stage 21x21 for memories, dressed per scene
story.fountain | castle | -14 81 60, 14 81 60 | two courtyard fountains
story.goodbye | castle | 40 81 -20 to 0 81 90 | 4 people and the side door
story.stone_walk | forest | -200 64 0 to -250 64 0 | 60 blocks of quiet path
story.crane_kneel | forest | -258 64 2 | where the two lie and he kneels
story.umbridge_run | grounds | 0 64 128 to -190 64 60 | 8 points across the lawn to the forest edge
door.gryffindor | castle | 62 101 -52 | portrait hole, seventh floor, stair up to the common room
door.ravenclaw | castle | -62 101 -52 | eagle knocker, seventh floor, stair up
door.hufflepuff | castle | 62 71 -4 | barrels beside the kitchens
door.slytherin | castle | -62 66 4 | damp wall
dorm.gryffindor | castle | above the common room | beds with name plates, trunks
dorm.hufflepuff | castle | beside the common room | the same
dorm.ravenclaw | castle | above the common room | the same
dorm.slytherin | castle | beside the common room | the same
path.carriage | grounds | station to castle gate | 20 points for the horseless carriages
path.odd_stair | castle | the moving stair | its four landings: second, fourth, fifth, sixth floor
''', 'id', 'owner', 'near', 'what')

# id | owner | place | how it is found | reward
SECRETS = table('''
kitchen_pear | castle | under the Great Hall | tickle the pear in the painting | food table, look:trim_kitchen
trophy_room | castle | third floor | Alohomora 2 | card, a cup with your name after the first Quidditch win
prefects_bath | castle | Odd Stair, fifth floor | password heard from a portrait | gillyweed*2
vanishing_cabinet | castle | seventh floor | put things in: joke answers come back, less funny each chapter; the last one is in a stranger's hand | after c5_tower: shortcut to its twin in Diagon Alley
one_eyed_witch | castle | third floor | Point Me or the map; say the word in the hump | passage
fourth_mirror | castle | Odd Stair, fourth floor | your reflection arrives half a second late | passage, cloak trail
gregory | castle | east wing | the statue's shadow falls the wrong way | passage
fluffy_corridor | castle | third floor | play the harp, a horn or a whistle | trapdoor room with three mini traps, card
snape_cupboard | castle | dungeon | Alohomora 2 while nobody looks | ingredients
half_blood_page | castle | dungeon | Revelio on the oldest desk | starts side quest hidden_page
giant_chess | castle | below the fluffy corridor | play a real 3-move puzzle | look:trophy_chess, card
mirror_room | castle | Odd Stair, fifth floor | stand 10 s before the tall mirror | shows you with your house's cup, the Cloak behind it
moody_trunk | castle | Defence office | seven locks: Alohomora 3 or seven clicks in rhythm | spell:disillusionment
headmaster_shelf | castle | headmaster's office | Revelio | book on the four treasures
owl_nest | castle | owlery | climb to the top beam | a lost letter for side quest shy_letters
clock_face | castle | clock tower | Arresto Momentum on the pendulum, jump through | look:twigs_gold
statue_alive | castle | Odd Stair, second floor | Finite on the statue that blinks | card, Transfiguration note
hourglass_room | castle | entrance hall | Reducio through the vent behind the hourglasses | look:trim_gems
restricted_section | castle | library | Alohomora 3 or by night with the Cloak | dark vault; the cursed scroll in it asks for a Defence Expert or the ending
star_dome | castle | Astronomy Tower | set the brass dial to your birth month | star chart ink, card
lake_grotto | grounds | under the lake | swim through the weed gap | gillyweed*3, look:trail_lake
boathouse_boat | grounds | boathouse | Reparo the broken boat | own lantern boat
hagrid_garden | grounds | pumpkin patch | Engorgio a pumpkin | pumpkin seat, card
pitch_locker | grounds | Quidditch changing room | Alohomora 1 | old Quidditch jersey trim
shack_wallpaper | grounds | Shrieking Shack | Revelio upstairs | four nicknames, which then stand on the cover of the map; card
hogs_head_portrait | grounds | Hog's Head | buy the barman a butterbeer | girl in the portrait waves, passage in chapter 7
honeydukes_cellar | grounds | Honeydukes | through the passage | chocolate_frog*2
graveyard_crypt | grounds | graveyard | Lumos on the darkest name | after the ending: cursed scroll
station_platform | grounds | station | walk into the fourth pillar | the empty night train and its lost-property box: look:trail_steam
dragon_eggshell | grounds | dragon arena | after the fight, under the third rock | dragon_scale
flying_car | forest | -215 64 60 | feed it: the headlights follow you | it rescues you once from spiders
centaur_circle | forest | -230 64 -90 | set three stones by the stars | prophecy, card
unicorn_glade | forest | -280 64 90 | come without sprinting | wand_core_unicorn_hair
thestral_clearing | forest | -240 64 -40 | after c5_tower, or with Creatures Adept: they are simply there; Luna feeds them | second mount
bowtruckle_tree | forest | -200 64 -30 | offer woodlice (a stick) | bowtruckle friend
webbed_hollow | forest | -330 64 -60 | follow the spiders. Aragog answers two questions about the Chamber, then lets his children come; the flying car fetches you out once | look:trail_web, card
still_pool | forest | -300 64 40 | the reflection shows a bridge that is not there: walk on it | card; the place matters again in c6_doe
hermit_camp | forest | -350 64 120 | follow burnt runes. The notes change: up to c3_truth a drawing of two halves and "do not answer it"; from chapter 4 who he was: the friend with the other half; after c6_mirror the last page | journal pages
giant_nest | forest | -360 64 -140 | climb the torn trees | giant's marble collection, card
hollow_oak | forest | -190 64 130 | Reducio and crawl in | mandrake*2, card
''', 'id', 'owner', 'place', 'how', 'reward')

# id | giver | place | opens after this stage, - from the first day | what you do (verb) | surprise | reward and what changes
SIDEQUESTS = table('''
restless_portrait | portrait of Sir Osric Penhale | third-floor gallery | - | Carry a complaining portrait to three better walls (carry) | it only wanted to hang opposite its old rival | spell:obliviate, 2 G; the two bicker whenever you pass
sleepwalker | Head Girl Imogen Vale | Ravenclaw stair | - | Guide a sleepwalking prefect to bed: open doors, clear steps, never touch (escort) | he is carrying Filch's keys | 3 G; Filch greets you with suspicion
light_fingers | Ambrosius Flume | Honeydukes | - | Three nifflers rob the shop: catch them (chase) | the loot was stolen before the nifflers came | choice: repay Flume or the owner; 3 G, spell:glacius from a grateful Flitwick if honest
second_witness | the Grey Lady and Sir Cadmus | third floor | - | Witness a ghost duel: watch and say who drew first (observe) | both lie | 2 G; the duel ends for good; in c6 the Grey Lady tells where the diadem lies
stubborn_broom | Madam Hooch | pitch | - | Ride a broom that refuses its owner; do what it wants for a lap (fly) | it wants to see the sea; the lake will do | 3 G; the broom bows to you
midnight_menu | house-elf Tansy | kitchens | - | Gather five dishes during a feast unseen (stealth) | the secret guest is Snape | pumpkin_juice*4; free food for ever
shy_letters | post clerk Wendeline | owl post | - | Swapped letters of two shy villagers (read and choose) | your choice of words decides how they meet | 3 G; they sit together in the Three Broomsticks
missing_star | centaur Orivane | centaur circle | - | One star is missing from his chart: find it from the tower (observe) | it is not in the sky but in the lake | 3 G; he gives a true prophecy
boggart_cupboard | caretaker's assistant Pim | staff room | - | Something in the staff-room wardrobe (riddle, cast) | it fears you | spell:riddikulus, 2 G
cleaning_day | Argus Filch | trophy room | - | Clean what the nifflers and you left (tidy race) | Filch hums | spell:scourgify, 2 G
hidden_page | a page in handwriting | dungeon | - | Test three scribbled spells safely (experiment) | Snape asks for the page back and knows what you tried | spell:levicorpus; spell:sectumsempra only if you keep the page
sprouts_bouquet | Professor Sprout | greenhouse | - | Grow three flowers whose colours are a message (grow) | the message is for McGonagall | spell:orchideous, 2 G
wolfsbane | Madam Pomfrey, later Remus Lupin | shack or hospital | - | Brew and bring a potion before the moon scene (brew, race) | he asks you to stay and talk through the door | spell:incarcerous, 3 G; Lupin's c7 line
bram_apology | Bram Ashdown | pitch | - | Help him practise the one thing he cannot do (teach) | it is saying sorry | spell:bombarda, 3 G; Bram fights beside you in c7
pixie_outbreak | Luna Lovegood | Defence classroom | - | Twenty pixies are out: freeze them in the air, put them back in the cage (chase) | they only wanted the window open | spell:immobulus, 2 G; one pixie stays on the lamp
''', 'id', 'giver', 'place', 'opens', 'what', 'surprise', 'reward')
CARDS = 'Merlin, Morgan le Fay, Godric Gryffindor, Helga Hufflepuff, Rowena Ravenclaw, Salazar Slytherin, Albus Dumbledore, Nicolas Flamel, Circe, Paracelsus, Cliodna, Agrippa, Ptolemy, Hengist of Woodcroft, Bowman Wright, Newt Scamander, Bertie Bott, Wendelin the Weird, Uric the Oddball, Gunhilda of Gorsemoor, Bridget Wenlock, Ignatia Wildsmith, Glanmore Peakes, Mirabella Plunkett'.split(', ')
EFFECTS = {
 'burst': 'impact, sparkle, shockring, explosion, frost, water, petals, bubbles, smoke_apparate, dust, runes, heal, revelio_wave, sun, confetti, web_burn, feather_light, rank_up, points, relic_scream, mirror_crack, cut_strokes, hex_flash, stone_creep, shock_web, mist_ring, green_flash, key_click, dial, note_sparks, glass_ripple, pulse, bubble_pop, rubble, cube_turn, hole_grid, chevrons, glyph_line, rope_wrap, firework, clang',
 'beam': 'spell, struggle, rope, thread, lightning, patronus_link, look_trace',
 'attach': 'lumos, patronus_glow, shield, frozen, bleeding, shimmer, levitate, dance, silence, dark_carrier, companion_heart, boss_stagger, ward, birds, seams, pale, breath',
 'screen': 'cold, petrify, vision, dream, hurt_magic, victory, fade, low_light, shock, felix, frost_edge, mirror_break, memory',
}

def advancements():
    out, prev, st = [], None, STAGES
    how = lambda by, when: {'by': by, 'when': when}
    nums = {'teach': len(SPELLS) - 4, 'secrets': len(SECRETS), 'sides': len(SIDEQUESTS)}
    out.append(dict(id='story/root', parent=None, title='Hogwarts Saga', desc=st[0]['objective'], icon='hogwarts_saga:acceptance_letter', crit=['done'], frame='task', **how('core', 'joining the world')))
    for i, s in enumerate(st):
        if s['id'] == 'c8_after': continue
        n = st[i + 1]
        nxt = n['tease'] if n['spoiler'] else 'Next: ' + n['objective'].rstrip('.')
        frame = 'challenge' if s['id'] in ('c7_final', 'c7_dawn') else 'goal' if 'BOSS' in s['what'] else 'task'
        out.append(dict(id='story/' + s['id'], parent=prev or 'story/root', title=s['tease_title'] if s['spoiler'] else s['title'], desc=nxt, icon=s['tease_icon'] if s['spoiler'] else s['icon'], crit=['done'], frame=frame, **how('story', 'stage completed')))
        prev = 'story/' + s['id']
    out.append(dict(id='classes/root', parent='story/root', title='Nine Subjects', desc='Learn it in class, use it outside, prove it in the exam. Open the menu (H), then Skills', icon='minecraft:lectern', crit=['done'], frame='task', **how('mastery', 'first RANK_UP')))
    for k, (name, who, where, icon) in SUBJECTS.items():
        w = [x[0].upper() + x[1:] for x in RANK_WHAT[k]]; b = f'classes/{k}'
        rows = [('open', 'classes/root', name, f'Visit {who} ({where}) and take Lesson 1', 'task', 'the subject opens for the player'),
                ('student', f'{b}/open', f'{name}: Student', f'{w[0]}. Next: Lesson 2 with {who}, then the Adept exam', 'task', 'RANK_UP to 1'),
                ('adept', f'{b}/student', f'{name}: Adept', f'{w[1]}. Next: Lesson 3 with {who}, then the Expert exam', 'task', 'RANK_UP to 2'),
                ('expert', f'{b}/adept', f'{name}: Expert', f'{w[2]}. Next: the Master trial. You can hold three Masteries', 'goal', 'RANK_UP to 3'),
                ('master', f'{b}/expert', f'{name}: Master', f'{w[3]}. With Expert in all nine, or after the story, every subject can be mastered', 'challenge', 'RANK_UP to 4')]
        out += [dict(id=f'{b}/{i}', parent=p, title=x, desc=d, icon=icon, crit=['done'], frame=f, **how('mastery', m)) for i, p, x, d, f, m in rows]
        ids = [n.split(':')[0].strip() for n in NOTES[k].split('|')]
        out.append(dict(id=f'{b}/notes', parent=f'{b}/student', title=f'{name}: Field Notes', desc='Eight things to try outside class. The list is on the subject\'s page in Skills', icon='minecraft:writable_book', crit=ids, frame='goal', **how('mastery', 'Skills.note, criterion = note id; triggers in design/notes.json')))
    for s in SIDE: out.append(dict(id=s['id'], parent=s['parent'], title=s['title'], desc=s['desc'].format(**nums), icon=s['icon'], crit=s['crit'].split(','), frame=s['frame'], **how(HOW[s['id']]['by'], HOW[s['id']]['when']) if s['id'] in HOW else {}))
    return out

def boss_seconds(b, players=1):
    """Paper estimate of a fight's length with story spells only, rank 0. DESIGN.md 9 explains the model."""
    have = {'bolt'}
    for s in STAGES:
        have |= {x[6:] for x in listed(s['enter']) if x.startswith('spell:')}
        if s['anchor'] != '-' and BOSS_STAGE[b['id']] == s['id']: break
        have |= {x[6:] for x in listed(s['reward']) if x.startswith('spell:')}
    dps = sum(v for k, v in T.DPS.items() if k in have) * T.AIM * float(b['open']) * players
    scale = 1.6 if players == 2 else 1
    return float(b['fixed']) + max(0, float(b['hp']) - float(b['props'])) * scale / dps
BOSS_STAGE = {'troll': 'c1_troll', 'basilisk': 'c2_basilisk', 'dementors': 'c3_lake', 'dragon': 'c4_dragon', 'voldemort_return': 'c4_graveyard', 'nagini': 'c6_nagini', 'voldemort_final': 'c7_final'}

def check_design(err, warn, adv):
    """Rules of DESIGN.md that a script can hold the data to."""
    mark = {m['id']: m for m in MARKERS}
    named = lambda m: m in mark or re.fullmatch(r'npc\.\w+(\.\w+)?', m)
    time_java = (ROOT / 'modules/core/java/dev/saga/core/api/SchoolTime.java').read_text('utf-8')
    times = dict(re.findall(r'\b([A-Z]+) = (\d+)', time_java)); moods = {m['id'] for m in MOODS}
    anchor_y = dict(re.findall(r'\b([A-Z_]+)\("\w+", -?\d+, (\d+)', (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text('utf-8')))
    def height(m):
        x = re.match(r'-?\d+ (\d+) -?\d+', mark[m]['near']) if m in mark else None
        return int(x[1]) if x else None
    form = re.compile(r'((item|spell|bundle):[a-z0-9_:/]+|knuts|points)(\*[1-9]\d*)?')
    have, words = set(), lambda s: set(re.findall(r'[a-z]+', s.lower()))
    for i, s in enumerate(STAGES):
        w = s['id']; have |= {x.split('*')[0] for x in listed(s['enter'])}
        for x in listed(s['enter']) + listed(s['reward']) + [x for g in s['goals'] for x in listed(g['reward'])]:
            if not form.fullmatch(x): err.append(f'{w}: reward "{x}" is not in the form the game reads')
        for x in listed(s['needs']):
            if x not in have: err.append(f'{w}: needs {x}, but no earlier stage and not its own start gives it')
        have |= {x.split('*')[0] for x in listed(s['reward'])}
        if s['target'] != '-' and not named(s['target']): err.append(f'{w}: no marker {s["target"]}')
        for g in s['goals']:
            if not named(g['marker']): err.append(f'{w}/{g["id"]}: no marker {g["marker"]}')
        if len(s['goals']) > 4: err.append(f'{w}: more than 4 goals')
        if s['time'] != '-' and s['time'] not in times: err.append(f'{w}: no time {s["time"]} in SchoolTime')
        if s['mood'] not in moods: err.append(f'{w}: no mood {s["mood"]}')
        for text, y in [(s['objective'], height(s['target']) or int(anchor_y.get(s['anchor'], 0)))] + [(g['text'], height(g['marker'])) for g in s['goals']]:
            for word, floor in T.FLOORS.items():
                if word in text and y and not floor <= y < floor + 5: err.append(f'{w}: "{word}" is y {floor}, but the target is at y {y}')
        if len(s['objective']) > 95: err.append(f'{w}: objective line longer than 95')
        if s['spoiler']:
            # the advancement tab shows title and description up to two steps ahead (AdvancementVisibilityEvaluator, depth 2)
            near = {'story/' + q['id'] for q in STAGES[max(0, i - 2):i + 2]}
            for a in adv:
                bad = words(a['title'] + ' ' + a['desc']) & set(T.TWIST.get(w, '').split()) if a['id'] in near else ()
                if bad: err.append(f'{a["id"]}: gives away {w} ({", ".join(sorted(bad))})')
        if i and STAGES[i - 1]['verb'] == s['verb']: warn.append(f'{w}: same verb twice, {s["verb"]}')
        if i > 1 and all(int(x['int']) < 2 for x in (s, STAGES[i - 1])) and w != 'c8_after': warn.append(f'{w}: two quiet stages in a row')
        if int(s['walk']) > 45: warn.append(f'{w}: {s["walk"]} s of walking')
    part, since = 0, STAGES[0]['id']
    for s in STAGES:
        if s['rest']: part, since = 0, s['id']
        part += float(s['min'])
        if part > 25: warn.append(f'{s["id"]}: {part:g} minutes since the last resting point ({since})')
    ids = [s['id'] for s in SPELLS]
    err += [f'spell {x}: look and spell table differ' for x in set(ids) ^ {k['id'] for k in LOOKS}]
    bursts, seen = set(EFFECTS['burst'].split(', ')) | {'none'}, {}
    for k in LOOKS:
        if k['impact'] not in bursts: err.append(f'look {k["id"]}: no burst {k["impact"]}')
        if k['type'] not in ('Charm', 'Jinx', 'Hex', 'Curse', 'Transfiguration', 'Healing'): err.append(f'look {k["id"]}: type {k["type"]}')
        if any(not re.fullmatch('[0-9A-F]{6}', k[c]) for c in ('main', 'core', 'edge')): err.append(f'look {k["id"]}: colour')
        for c in ('shape', 'motion'):
            if seen.setdefault((c, k[c]), k['id']) != k['id']: err.append(f'look {k["id"]}: same {c} as {seen[c, k[c]]}')
    owners = set(CORE_ORDER)
    note_ids = {x.split(':')[0].strip() for v in NOTES.values() for x in v.split('|')}
    err += [f'note {x}: no trigger, or a trigger without a note' for x in note_ids ^ set(NOTE_BY)]
    err += [f'advancement {x}: no line in HOW, or a line without one' for x in {s['id'] for s in SIDE} ^ set(HOW)]
    known = [re.compile(re.sub(r'<\w+>', r'[\\w<>]+', re.escape(h['id']).replace('\\<', '<').replace('\\>', '>'))) for h in HAPPENED]
    for x in [*NOTE_BY.values(), *HOW.values(), *HAPPENED]:
        if x['by'] not in owners: err.append(f'{x["id"]}: no module {x["by"]}')
        for e in re.findall(r'HAPPENED ([a-z_.<>]+[a-z>])', x.get('when', '')):
            if not any(k.fullmatch(e) for k in known): err.append(f'{x["id"]}: nobody fires HAPPENED {e}')
    err += [f'creature {x}: body and creature table differ' for x in {c['id'] for c in CREATURES} ^ {b['id'] for b in BODIES}]
    for m in T.SEALED:
        if height(m) is None or height(m) > 40: err.append(f'{m} must lie below y 40')
    for b in BOSS_TIME:
        for n in (1, 2):
            sec = boss_seconds(b, n)
            if not .75 <= sec / float(b['plan']) <= 1.25: err.append(f'boss {b["id"]}, {n} player(s): about {sec:.0f} s, planned {b["plan"]}')
    for g in GATES:
        before = set()
        for s in STAGES:
            before |= {x.split('*')[0] for x in listed(s['enter'])}
            if s['id'] == BOSS_STAGE[g['boss']]: break
            before |= {x.split('*')[0] for x in listed(s['reward'])}
        if not any(x in ('bolt', 'ward') or x.startswith('prop:') or x in before for x in listed(g['ways'])): err.append(f'{g["boss"]}: {g["gate"]} cannot be passed with what the story gives')
    tips = sorted((int(m['tip']), m['id']) for m in MASSING)
    err += [f'towers {a[1]} and {b[1]}: tips closer than 4' for a, b in zip(tips, tips[1:]) if b[0] - a[0] < 4 and b[0] > 120]
    if sum((int(m['tip']) - 81) / int(re.search(r'\d+', m['size'])[0]) >= 3 for m in MASSING) < 3: err.append('fewer than three slender towers')
    for s in SHOTS:
        if s['stage'] not in META or s['mood'] not in moods or s['time'] not in {*times, '-'}: err.append(f'shot {s["id"]}: stage, mood or time')
    for sub in SUBJECTS:                       # doors: 100 + 100 lessons, 120 for the third, thresholds 220 and 370 (classes-mastery.md 3)
        for fav in (True, False):
            if not fav and sub != 'defence': continue
            xp = lambda stop: sum(25 for k, v in T.STORY_XP.items() if list(META).index(k) < list(META).index(stop) and (v == sub or v == 'FAV' and fav))
            if 200 + xp('c5_club') < 220: err.append(f'{sub}: no Adept before c5_club')
            if 320 + xp('c6_relics') < 370: err.append(f'{sub}: no Expert before c6_relics')
CORE_ORDER = re.findall(r"'(\w+)'", re.search(r'^ORDER = \[(.*?)\]', (ROOT / 'tools/build.py').read_text('utf-8'), re.M)[1])

def check(adv):
    err, warn = [], []
    check_design(err, warn, adv)
    mc, fh = ROOT / 'build/ids-minecraft.json', ROOT / 'build/ids-four_houses.json'
    known = {f'hogwarts_saga:{i["id"]}' for i in ITEMS}
    for f in (mc, fh):
        if f.exists(): known |= set(json.loads(f.read_text()))
        else: print('note: no', f.name, '- icons of that mod are not checked')
    icon = lambda i, w: err.append(f'{w}: unknown item {i}') if i not in known and (mc.exists() and i.startswith('minecraft:') or fh.exists() and i.startswith('four_houses:') or i.startswith('hogwarts_saga:')) else None
    ids = [a['id'] for a in adv]
    err += [f'duplicate advancement {i}' for i in set(ids) if ids.count(i) > 1]
    for a in adv:
        if a['parent'] and a['parent'] not in ids: err.append(f'{a["id"]}: no parent {a["parent"]}')
        icon(a['icon'], a['id'])
        if len(a['desc']) > 190: err.append(f'{a["id"]}: description too long')
    sp = {s['id'] for s in SPELLS}
    anchors = set(re.findall(r'\b([A-Z_]+)\("(?:castle|grounds|forest)"', (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text()))
    for s in STAGES:
        icon(s['icon'], s['id'])
        if s['anchor'] != '-' and s['anchor'] not in anchors: err.append(f'{s["id"]}: no anchor {s["anchor"]}')
        for r in listed(s['reward']) + listed(s['enter']):
            r = r.split('*')[0]
            if r.startswith('spell:') and r[6:] not in sp: err.append(f'{s["id"]}: no spell {r}')
            if r.startswith('item:'): icon(r[5:], s['id'])
    for i in ITEMS:
        r = i['recipe']
        if ' ' in r and '/' not in r.split(' ')[0] and not r.startswith('shapeless') and len(r.split(' ')[0]) > 3: err.append(f'recipe {i["id"]}: row too long')
        if r in ('-', 'cauldron'): continue
        for x in re.findall(r'(#?[a-z_]+:[a-z_/]+)', r):
            if not x.startswith('#'): icon(x, 'recipe ' + i['id'])
        if not r.startswith('shapeless'):
            rows, keys = r.split(' ')[0].split('/'), set(re.findall(r'\b([A-Z])=', r))
            if len({len(x) for x in rows}) != 1: err.append(f'recipe {i["id"]}: rows differ in length')
            if set(''.join(rows)) - {'_'} != keys: err.append(f'recipe {i["id"]}: keys {keys}')
    owners = {m.name for m in (ROOT / 'modules').iterdir()} | {'castle', 'grounds', 'forest'}
    for t, n in ((MARKERS, 'marker'), (SECRETS, 'secret'), (SIDEQUESTS, 'side quest'), (ITEMS, 'item'), (SPELLS, 'spell'), (CREATURES, 'creature')):
        seen = [r['id'] for r in t]; err += [f'duplicate {n} {i}' for i in set(seen) if seen.count(i) > 1]
    if len(SECRETS) != 40: err.append(f'{len(SECRETS)} secrets, the advancements say 40')
    if len(CARDS) != 24: err.append(f'{len(CARDS)} cards, the advancements say 24')
    stage_ids = {s['id'] for s in STAGES}
    paid = {s['id']: s['reward'] + ', ' + s['enter'] for s in STAGES} | {'quest ' + q['id']: q['reward'] for q in SIDEQUESTS} | {'secret ' + q['id']: q['reward'] for q in SECRETS}
    for x in SPELLS:
        m = re.match(r'(quest \w+|secret \w+|c\d_\w+)', x['learn'])
        if m and 'spell:' + x['id'] not in paid.get(m[1], ''): err.append(f'spell {x["id"]}: {m[1]} does not give it')
    for k, v in paid.items():
        for i in re.findall(r'spell:(\w+)', v):
            if not any(x['id'] == i and k in x['learn'] for x in SPELLS): err.append(f'{k} gives {i}, but the spell table does not say so')
    err += [f'side quest {q["id"]}: no stage {q["opens"]}' for q in SIDEQUESTS if q['opens'] != '-' and q['opens'] not in stage_ids]
    for r in SECRETS + SIDEQUESTS:
        err += [f'{r["id"]}: no spell {x}' for x in re.findall(r'spell:(\w+)', r['reward']) if x not in sp]
    f = ROOT / 'CONTRACT.md'              # internal file, not in the public repository
    contract = f.read_text('utf-8') if f.exists() else '## Anchors## Java'; java = (ROOT / 'modules/core/java/dev/saga/core/api/Anchors.java').read_text()
    for name, x, y, z in re.findall(r'\b([a-z_]+) (-?\d+) (\d+) (-?\d+)', contract.split('## Anchors')[1].split('## Java')[0]):
        if name.upper() in anchors and not re.search(rf'\b{name.upper()}\("\w+", {x}, {y}, {z},', java): err.append(f'anchor {name} differs from CONTRACT.md')
    for w in warn: print('pacing:', w)
    if err: sys.exit('DESIGN DATA ERRORS\n' + '\n'.join(sorted(err)))

def md(rows, heads, keys): return '\n'.join(['| ' + ' | '.join(heads) + ' |', '|' + '---|' * len(heads)] + ['| ' + ' | '.join(str(r[k]) for k in keys) + ' |' for r in rows])

def recipe_json(i):
    r, n = i['recipe'], int((re.search(r'craft (\d+)', i['source']) or [0, 1])[1])
    res = {'id': 'hogwarts_saga:' + i['id'], **({'count': n} if n > 1 else {})}
    if r.startswith('shapeless'): return {'type': 'minecraft:crafting_shapeless', 'ingredients': r.split()[1:], 'result': res}
    p = r.split(' '); return {'type': 'minecraft:crafting_shaped', 'key': dict(x.split('=') for x in p[1:]), 'pattern': [x.replace('_', ' ') for x in p[0].split('/')], 'result': res}

def main():
    adv = advancements(); check(adv)
    ch = lambda s: int(s['id'][1])
    java = ['package dev.saga.core.api;', '', '/** Story stages in order. GENERATED by tools/design_data.py: do not edit. */', 'public enum Stage {']
    java += [f'    {s["id"].upper()}({ch(s)}, {"null" if s["anchor"] == "-" else "Anchors." + s["anchor"]}, "{s["verb"]}", {"-1" if s["time"] == "-" else "SchoolTime." + s["time"]}, "{s["mood"]}", {str(s["spoiler"]).lower()})' + (';' if s is STAGES[-1] else ',') for s in STAGES]
    java += ['', '    public final int chapter; public final Anchors anchor; public final String verb;', '    /** Time of day at the start (SchoolTime), or -1 to let the clock be; sky mood for Fx.sky. */', '    public final int time; public final String mood;',
             '    /** The advancement shows a neutral title; show the real one (lang key stage.hogwarts_saga.&lt;id&gt;) on a card and in the journal afterwards. */', '    public final boolean spoiler;',
             '    Stage(int chapter, Anchors anchor, String verb, int time, String mood, boolean spoiler) { this.chapter = chapter; this.anchor = anchor; this.verb = verb; this.time = time; this.mood = mood; this.spoiler = spoiler; }',
             '    public String id() { return name().toLowerCase(java.util.Locale.ROOT); }', '    /** The next stage, or this one at the end. */', '    public Stage next() { return values()[Math.min(ordinal() + 1, values().length - 1)]; }',
             '    public static Stage firstOf(int chapter) { for (Stage s : values()) if (s.chapter == chapter) return s; throw new IllegalArgumentException("chapter " + chapter); }',
             '    public static Stage byId(String id) { for (Stage s : values()) if (s.id().equals(id)) return s; return null; }', '}', '']
    out = {ROOT / 'modules/core/java/dev/saga/core/api/Stage.java': '\n'.join(java)}
    out[ROOT / 'modules/core/java/dev/saga/core/api/SpellPalette.java'] = '\n'.join(['package dev.saga.core.api;', '', 'import java.util.Map;', '',
        '/** Colours of every spell: the spell\'s own colour always wins in the world. GENERATED by tools/design_data.py: do not edit. */', 'public final class SpellPalette {', '    private SpellPalette() {}',
        '    public record Colors(int main, int core, int edge) {}', '    private static final Colors BOLT = new Colors(0xFFE8DCC0, 0xFFFFFFFF, 0xFF8A7A5A);', '    private static final Map<String, Colors> ALL = Map.ofEntries(',
        ',\n'.join(f'            Map.entry("{k["id"]}", new Colors(0xFF{k["main"]}, 0xFF{k["core"]}, 0xFF{k["edge"]}))' for k in LOOKS) + ');',
        '    /** The basic bolt for an unknown id. */', '    public static Colors of(String spellId) { return ALL.getOrDefault(spellId, BOLT); }', '}', ''])
    D = ROOT / 'design'
    dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False) + '\n'
    out[D / 'advancements.json'] = dump(adv); out[D / 'stages.json'] = dump(STAGES); out[D / 'spells.json'] = dump([{**s, 'look': {k: v for k, v in next(l for l in LOOKS if l['id'] == s['id']).items() if k != 'id'}} for s in SPELLS]); out[D / 'items.json'] = dump(ITEMS); out[D / 'creatures.json'] = dump([{**c, 'body': {k: v for k, v in next(b for b in BODIES if b['id'] == c['id']).items() if k != 'id'}} for c in CREATURES])
    out[D / 'moods.json'] = dump(MOODS); out[D / 'shots.json'] = dump(SHOTS); out[D / 'massing.json'] = dump(MASSING); out[D / 'bosses.json'] = dump({'bodies': BOSS_BODIES, 'time': BOSS_TIME, 'gates': GATES}); out[D / 'happened.json'] = dump(HAPPENED)
    out[D / 'markers.json'] = dump(MARKERS); out[D / 'secrets.json'] = dump(SECRETS); out[D / 'sidequests.json'] = dump(SIDEQUESTS); out[D / 'cards.json'] = dump(CARDS); out[D / 'effects.json'] = dump({k: v.split(', ') for k, v in EFFECTS.items()})
    out[D / 'notes.json'] = dump({k: {(i := x.split(':')[0].strip()): {'text': x.split(':', 1)[1].strip(), 'by': NOTE_BY[i]['by'], 'when': NOTE_BY[i]['when']} for x in v.split('|')} for k, v in NOTES.items()})
    out[D / 'recipes.json'] = dump({i['id']: recipe_json(i) for i in ITEMS if i['recipe'] not in ('-', 'cauldron')})
    parts = {
      'stages': '\n\n'.join(f'**Chapter {c}: {t}**\n\n' + md([{**s, 'adv': f'{s["title"]}'} for s in STAGES if ch(s) == c], ['Stage', 'Anchor', 'What happens, and what completes it', 'Verb', 'Given at the start', 'Reward', 'Objective line'], ['id', 'anchor', 'what', 'verb', 'enter', 'reward', 'objective']) for c, t in CHAPTERS.items()),
      'spells': md(SPELLS, ['Id', 'Name', 'Subject', 'By', 'Tier', 'CD s', 'Effect', 'Learned', 'Adept / Expert / Master'], ['id', 'name', 'subject', 'by', 'tier', 'cd', 'effect', 'learn', 'ranks']),
      'looks': md([{**k, 'col': f'{k["main"]} {k["core"]} {k["edge"]}'} for k in LOOKS], ['Id', 'Type', 'Main, core, edge', 'Shape', 'Motion', 'Impact burst', 'Stays'], ['id', 'type', 'col', 'shape', 'motion', 'impact', 'residue']),
      'goals': md(GOALS, ['Stage', 'Goal', 'Line', 'Marker', 'Count', 'Reward each'], ['stage', 'id', 'text', 'marker', 'count', 'reward']),
      'moods': md(MOODS, ['Mood', 'Sky', 'Fog', 'Stars', 'In the air', 'Sound', 'Used for'], ['id', 'sky', 'fog', 'stars', 'air', 'sound', 'use']),
      'shots': md(SHOTS, ['Shot', 'Position', 'Yaw', 'Pitch', 'FOV', 'Time', 'Mood', 'Stage', 'The eye lands on'], ['id', 'pos', 'yaw', 'pitch', 'fov', 'time', 'mood', 'stage', 'focus']),
      'massing': md(MASSING, ['Part', 'Centre x z', 'Footprint', 'Wall top y', 'Tip y', 'Roof'], ['id', 'centre', 'size', 'wall', 'tip', 'roof']),
      'bodies': md(BODIES + BOSS_BODIES, ['Id', 'Height x length', 'Silhouette', 'Colours', 'Idle', 'Signature', 'Voice, or origin for bosses'], ['id', 'size', 'shape', 'colours', 'idle', 'move', 'voice']),
      'gates': md(GATES, ['Boss', 'What blocks you', 'Ways through'], ['boss', 'gate', 'ways']),
      'bosstime': md([{**b, 'one': round(boss_seconds(b)), 'two': round(boss_seconds(b, 2))} for b in BOSS_TIME], ['Boss', 'Health', 'From props', 'Open', 'Fixed s', 'Planned s', 'Computed, one', 'Computed, two'], ['id', 'hp', 'props', 'open', 'fixed', 'plan', 'one', 'two']),
      'happened': ', '.join(f'`{h["id"]}` {h["by"]}' for h in HAPPENED) + '.',
      'timeline': md([{**s, 'spo': 'yes' if s['spoiler'] else '', 'r': 'rest' if s['rest'] else ''} for s in STAGES], ['Stage', 'Minutes', 'Intensity', 'Longest walk s', 'Time', 'Mood', 'Hidden title', 'Resting point'], ['id', 'min', 'int', 'walk', 'time', 'mood', 'spo', 'r']),
      'minutes': '; '.join(f'chapter {c}: {sum(float(s["min"]) for s in STAGES if ch(s) == c):g}' for c in range(1, 8)) + f'; together {sum(float(s["min"]) for s in STAGES):g}',
      'items': md(ITEMS, ['Id', 'Owner', 'Name', 'Source', 'Recipe', 'Use'], ['id', 'module', 'name', 'source', 'recipe', 'use']),
      'creatures': md(CREATURES, ['Id', 'Owner', 'Stats', 'Where', 'Idea'], ['id', 'module', 'stats', 'where', 'idea']),
      'advancements': md([{**a, 'parent': a['parent'] or '(root)', 'crit': ', '.join(a['crit']), 'how': f'{a["by"]}: {a["when"]}'} for a in adv], ['Id', 'Parent', 'Title', 'Icon', 'Frame', 'Criteria', 'Description', 'Awarded by, when'], ['id', 'parent', 'title', 'icon', 'frame', 'crit', 'desc', 'how']),
      'markers': md(MARKERS, ['Marker', 'Owner', 'Near', 'What'], ['id', 'owner', 'near', 'what']),
      'secrets': md(SECRETS, ['Id', 'Owner', 'Place', 'Found by', 'Reward'], ['id', 'owner', 'place', 'how', 'reward']),
      'sidequests': md(SIDEQUESTS, ['Id', 'Giver', 'Place', 'Opens after', 'You do', 'Surprise', 'Reward, change'], ['id', 'giver', 'place', 'opens', 'what', 'surprise', 'reward']),
      'cards': ', '.join(CARDS) + '.',
      'effects': '\n'.join(f'- `{k}`: {v}' for k, v in EFFECTS.items()),
      'notes': '\n'.join(f'- **{k}**: ' + '; '.join(f'`{x.split(":")[0].strip()}` {x.split(":", 1)[1].strip()}' for x in v.split('|')) for k, v in NOTES.items()),
      'counts': f'{len(STAGES)} stages, {len(SPELLS)} spells ({sum(s["by"] == "FH" for s in SPELLS)} FH, {sum(s["by"] == "ours" for s in SPELLS)} ours, of which {sum(s["tier"] == "core" for s in SPELLS)} core tier), {len(ITEMS)} items of ours, {len(CREATURES)} creatures, {len(adv)} advancements.'}
    f = ROOT / 'DESIGN.md'
    if f.exists():
        t = f.read_text('utf-8')
        for k, v in parts.items():
            t, n = re.subn(rf'(<!-- gen:{k} -->\n).*?(<!-- /gen:{k} -->)', lambda m: m[1] + v + '\n' + m[2], t, flags=re.S)
            if n != 1: sys.exit(f'DESIGN.md: marker {k} found {n} times')
        out[f] = t
    stale = [p for p, v in out.items() if not p.exists() or p.read_text('utf-8') != v]
    if '--check' in sys.argv:
        if stale: sys.exit('out of date: ' + ', '.join(p.name for p in stale))
    else:
        for p in stale: p.parent.mkdir(parents=True, exist_ok=True); p.write_text(out[p], 'utf-8', newline='\n')
    print(parts['counts'])
if __name__ == '__main__': main()
