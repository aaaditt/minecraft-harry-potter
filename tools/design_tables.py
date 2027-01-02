"""More design tables, read by design_data.py. Rows are separated by |, "-" means none."""

# id | given on enter | needs (granted before, or on enter) | compass target marker, or - for the anchor | minutes | intensity 1-5 | longest walk s | time of day, or - to keep | sky mood
# | spoiler stages only: neutral advancement title | neutral icon | line shown before the stage starts
META = '''
c1_letter | - | - | - | 1 | 1 | 0 | - | clear | - | - | -
c1_wand | - | - | story.wand_counter | 2.5 | 2 | 15 | MORNING | clear | - | - | -
c1_station | - | - | story.hagrid_platform | 3 | 2 | 10 | NIGHT | lamplight | - | - | -
c1_crossing | - | spell:flipendo | path.crossing | 1.5 | 3 | 25 | NIGHT | lamplight | - | - | -
c1_sorting | - | - | story.hat | 2 | 2 | 40 | NIGHT | lamplight | - | - | -
c1_charms | - | - | lesson.charms.floor | 2.5 | 2 | 25 | MORNING | clear | - | - | -
c1_mirror | - | - | story.crane_desk | 2.5 | 2 | 40 | DUSK | lamplight | - | - | -
c1_troll | - | spell:wingardium_leviosa | story.troll_trail | 4 | 5 | 30 | NIGHT | storm | Pumpkins and Thunder | minecraft:carved_pumpkin | Sleep well. Tomorrow evening: the pumpkin feast in the Great Hall
c2_writing | - | - | story.writing | 1.5 | 2 | 35 | DUSK | damp | - | - | -
c2_defence | - | - | lesson.defence.floor | 2.5 | 3 | 20 | MORNING | damp | - | - | -
c2_clues | spell:revelio | spell:revelio | - | 4 | 2 | 40 | NOON | damp | - | - | -
c2_remedy | - | - | - | 2.5 | 2 | 35 | - | damp | - | - | -
c2_entrance | - | - | story.taps | 1 | 2 | 30 | NIGHT | damp | - | - | -
c2_descent | - | spell:lumos | story.snake_hall | 2 | 4 | 10 | - | damp | - | - | -
c2_basilisk | - | spell:diffindo | boss.basilisk | 4.5 | 5 | 0 | - | damp | - | - | -
c2_waking | - | item:hogwarts_saga:mandrake_restorative | story.hospital_bed | 1.5 | 1 | 35 | MORNING | clear | - | - | -
c2_flight | item:four_houses:shooting_star | item:four_houses:shooting_star | quidditch.centre | 2.5 | 3 | 40 | DUSK | festival | - | - | -
c3_match | - | item:four_houses:shooting_star | quidditch.centre | 3 | 4 | 0 | NOON | festival | - | - | -
c3_lights | spell:incendio | spell:incendio | story.street_lamps | 3 | 4 | 20 | DUSK | cold | - | - | -
c3_patronus | - | - | lesson.defence.wardrobe | 2.5 | 3 | 30 | NOON | cold | - | - | -
c3_map | - | - | story.filch_office | 3 | 3 | 25 | NIGHT | cold | - | - | -
c3_forest | - | item:hogwarts_saga:marauders_map | story.hippogriff | 3 | 3 | 40 | DUSK | cold | - | - | -
c3_willow | - | - | story.willow_knot | 1 | 4 | 20 | NIGHT | cold | - | - | -
c3_shack | - | item:hogwarts_saga:marauders_map | story.shack_room | 2 | 3 | 25 | NIGHT | cold | A Voice in the Shack | minecraft:lantern | Go through the tunnel. Somebody is upstairs
c3_lake | - | spell:patronus | boss.dementors | 4 | 5 | 20 | MIDNIGHT | cold | - | - | -
c3_truth | - | - | story.hospital_bed | 1.5 | 1 | 10 | DAWN | cold | Morning in the Hospital Wing | minecraft:white_bed | Sleep first. Then go to the hospital wing, first floor
c3_shore | - | spell:patronus, item:hogwarts_saga:time_turner | story.far_shore | 2 | 4 | 5 | MIDNIGHT | cold | One More Turn | hogwarts_saga:time_turner | Turn it once, at the lake
c4_names | - | - | story.goblet | 1.5 | 2 | 20 | NIGHT | festival | - | - | -
c4_flying | - | item:four_houses:shooting_star | quidditch.centre | 3 | 4 | 40 | MORNING | festival | - | - | -
c4_dragon | - | item:four_houses:nimbus_2000 | boss.dragon | 3 | 5 | 30 | NOON | festival | - | - | -
c4_ball | - | - | story.hat | 2.5 | 1 | 40 | NIGHT | festival | - | - | -
c4_lake | item:hogwarts_saga:gillyweed*2 | item:hogwarts_saga:gillyweed, item:hogwarts_saga:golden_egg | story.boathouse | 4 | 4 | 35 | MORNING | festival | - | - | -
c4_maze | spell:point_me | spell:point_me | path.maze | 1.5 | 4 | 30 | DUSK | festival | - | - | -
c4_graveyard | - | - | boss.voldemort_return | 3 | 5 | 0 | MIDNIGHT | grave | The Third Task | minecraft:gold_block | Take the cup, all of you
c4_return | - | - | story.gargoyle | 1.5 | 1 | 25 | DAWN | grave | - | - | -
c5_decree | - | - | story.decree | 2 | 2 | 30 | MORNING | decree | - | - | -
c5_lesson | - | - | lesson.transfiguration.floor | 2.5 | 3 | 20 | NOON | decree | - | - | -
c5_room | - | - | story.blank_wall | 1 | 2 | 35 | DUSK | decree | - | - | -
c5_recruit | - | - | - | 4.5 | 2 | 40 | - | decree | - | - | -
c5_club | - | - | lesson.duelling.strip2 | 2.5 | 3 | 30 | NIGHT | decree | - | - | -
c5_vision | - | spell:flipendo | story.vision | 3.5 | 4 | 30 | NIGHT | decree | - | - | -
c5_tournament | - | spell:expelliarmus | lesson.duelling.strip2 | 2 | 3 | 30 | DUSK | decree | - | - | -
c5_breach | - | spell:confringo | story.blank_wall | 2.5 | 5 | 0 | NIGHT | storm | After the Final | minecraft:cake | Celebrate. Something is knocking in the wall
c5_tower | - | spell:lumos | story.tower_curtain | 4.5 | 5 | 30 | MIDNIGHT | dark_mark | Up the Astronomy Tower | minecraft:spyglass | There is a green light over the Astronomy Tower. Climb
c6_bequest | - | spell:expelliarmus | story.gargoyle | 2 | 2 | 25 | MORNING | rust | - | - | -
c6_doe | - | spell:incendio | story.doe_path | 3 | 3 | 40 | NIGHT | rust | A Light Between the Trees | minecraft:white_dye | Something silver is waiting at the forest edge, at night
c6_relics | - | item:four_houses:godric_gryffindor_sword | - | 14 | 4 | 40 | - | rust | - | - | -
c6_memory | - | - | story.pensieve | 2 | 2 | 35 | DUSK | rust | - | - | -
c6_nagini | - | item:four_houses:godric_gryffindor_sword | boss.nagini | 4.5 | 5 | 30 | NIGHT | rust | A Voice You Know | minecraft:goat_horn | Somebody is calling from the Shrieking Shack
c6_mirror | - | item:hogwarts_saga:mirror_shard | boss.voldemort_final | 1 | 3 | 30 | DUSK | rust | One Line Crossed Out | minecraft:paper | Come back to the courtyard. Look at the windows
c7_bell | spell:sonorus, spell:protego_maxima | spell:sonorus | story.bell | 2 | 2 | 10 | MIDNIGHT | battle | - | - | -
c7_prepare | - | - | story.defences | 3.5 | 3 | 10 | MIDNIGHT | battle | - | - | -
c7_gates | - | spell:piertotum_locomotor | - | 6 | 5 | 15 | MIDNIGHT | battle | - | - | -
c7_truce | - | - | story.boathouse | 2 | 1 | 35 | MIDNIGHT | truce | A Light in the Boathouse | minecraft:soul_lantern | An hour of quiet. There is a light in the boathouse
c7_goodbye | - | - | story.goodbye | 2 | 2 | 30 | MIDNIGHT | truce | Nobody Asks | minecraft:lantern | He has sent a message. You know whom he wants
c7_forest | - | item:hogwarts_saga:sealed_snitch, item:hogwarts_saga:mirror_shard | story.stone_walk | 4 | 4 | 40 | MIDNIGHT | truce | The Quiet Walk | minecraft:dark_oak_sapling | Go to the edge of the forest
c7_station | - | - | story.kings_cross | 2 | 1 | 5 | NOON | white | Between Trains | minecraft:white_stained_glass | Wait
c7_final | - | spell:expelliarmus | boss.voldemort_final | 7.5 | 5 | 10 | MIDNIGHT | battle | - | - | -
c7_dawn | - | - | story.memorial | 3 | 1 | 15 | DAWN | dawn | - | - | -
c8_after | - | - | - | 0 | 1 | 0 | - | clear | - | - | -
'''

# Places inside the story where players may well stop for the day. A stretch between two rests stays below 25 minutes.
RESTS = ['c1_letter', 'c2_writing', 'c3_match', 'c4_names', 'c5_decree', 'c6_bequest', 'c6_memory', 'c7_bell', 'c7_truce', 'c8_after']

# stage | goal id | objective text | marker | count | reward per player. mode: all = every goal, any = one of them
GOALS = '''
c2_clues | page | Find the torn page in the library, first floor (Revelio) | story.clue_page | 1 | -
c2_clues | spiders | See what the spiders do at Hagrid's hut | story.clue_spiders | 1 | -
c2_clues | ghost | Listen to the ghost in the ruined bathroom, ground floor | story.clue_ghost | 1 | -
c2_remedy | potions | Brew with Snape in the Potions dungeon | lesson.potions.cauldrons | 1 | -
c2_remedy | herbology | Repot with Sprout in the greenhouse | lesson.herbology.start | 1 | -
c5_recruit | ottilie | Ottilie: carry her message past Umbridge's patrol | npc.ottilie.library | 1 | -
c5_recruit | bram | Bram: get his broom back from Umbridge's pink office, first floor | story.pink_office | 1 | -
c5_recruit | luna | Luna: find what she lost; she hears the mirror too | npc.luna.1 | 1 | -
c5_recruit | caspian | Caspian: he asks you not to tell his father (flag caspian_trusted) | npc.caspian.1 | 1 | -
c6_relics | locket | The locket, in the webbed hollow of the forest | story.relic_locket | 1 | bundle:relic
c6_relics | cup | The cup, in the vault below Gringotts in Hogsmeade | story.relic_cup | 1 | bundle:relic
c6_relics | diadem | The diadem, among the hidden things, seventh floor | story.relic_diadem | 1 | bundle:relic
c7_gates | bridge | Hold the bridge gate | story.gate_bridge | 3 | -
c7_gates | west | Hold the west gate | story.gate_west | 3 | -
'''
GOAL_MODE = {'c2_remedy': 'any'}

# id | type shown on the page | main colour | core | edge | shape in flight | motion | impact (Fx burst) | what stays behind
LOOKS = '''
flipendo | Jinx | FF9A3C | FFF1D0 | 8A3B00 | short hoop | tumbles end over end | shockring | dust ring 10 ticks
diffindo | Charm | F4F6FF | FFFFFF | 7C8CA8 | crescent | spins flat | cut_strokes | thin cut mark 20 ticks
expelliarmus | Charm | E0203A | FFD6D6 | 6E0014 | two strands | corkscrew | sparkle | item arcs with a scarlet thread
desmaius | Charm | F23B2E | FFFFFF | 5E0A08 | thick comet | straight, heavy | impact | red haze 15 ticks
protego | Charm | 9CCBFF | FFFFFF | 2E5D9E | hex plates on a dome | light only where hit | hex_flash | crack lines show time left
petrificus_totalus | Curse | A9D8F2 | F2FBFF | 4B6E86 | narrow bar | snaps straight | stone_creep | grey-blue from the feet up
patronus | Charm | DDE8F5 | FFFFFF | 8FA9C8 | your animal | runs, then circles | heal | silver mist 40 ticks
incendio | Charm | FF7A1F | FFF3B0 | 9E1C00 | ribbon | licks and curls | web_burn | embers 60 ticks
confringo | Curse | FFB020 | FFF8DC | 7A2A00 | bright seed | sinks slightly | explosion | smoke column 30 ticks
sectumsempra | Curse | 8E0F1E | F2C9C9 | 2B0004 | none, strokes appear | three slashes on the target | cut_strokes | dark drops 60 ticks
crucio | Curse | C2183A | FFFFFF | 3A0010 | jagged line | flickers | shock_web | none
imperio | Curse | C9C13A | FBFAD0 | 4E4A00 | thin smoke | drifts to the head | mist_ring | yellow-green eyes
avada_kedavra | Curse | 38E05A | E9FFE9 | 003B10 | full-width flash | instant | green_flash | silence for 1 s
lumos | Charm | FFE9B0 | FFFFFF | C99A3A | star at the tip | hangs, breathes | sparkle | none
wingardium_leviosa | Charm | F2C14E | FFFBE0 | 8A6410 | thread and motes | sways | feather_light | motes under the object
depulso | Charm | E8E8E8 | FFFFFF | 7D7D7D | flat disc | widens as it goes | shockring | grass bends 10 ticks
accio | Charm | 5AA0F0 | E8F4FF | 1F4C8A | streaks towards you | inward | sparkle | none
revelio | Charm | 3FD7DE | E8FFFF | 0C6E74 | sphere line | expands from you | revelio_wave | outlines 5 s
alohomora | Charm | D9A441 | FFF3CF | 6B4A0E | small key | turns once | key_click | none
colloportus | Charm | B98032 | FFE7B8 | 55350A | bars | slam across the door | dust | bars stay with the spell
silencio | Charm | 9AA0A8 | F0F2F4 | 3C4046 | band | closes at the mouth | mist_ring | band stays with the spell
finite_incantatem | Charm | F5F5EE | FFFFFF | 9C9A86 | coil | unwinds outwards | runes | threads fall 15 ticks
aguamenti | Charm | 4FA9D6 | F0FCFF | 1B5B7F | water ribbon | arcs and drops | water | drips 40 ticks
glacius | Charm | BFEFFF | FFFFFF | 4F93B0 | cone of shards | spreads low | frost | frost on blocks 60 ticks
immobulus | Charm | 6F86D8 | E9EDFF | 27357A | dotted sphere | stops everything inside it | dial | hanging dust 5 s
avis | Charm | F3E3B3 | FFFFFF | A98B45 | six birds | orbit, then dart | feather_light | feathers 40 ticks
flagrate | Charm | FF5A2A | FFE0A0 | 7A1500 | drawn line | follows the wand tip | web_burn | the mark, 5 min
sonorus | Charm | E7C66B | FFFFFF | 7A6120 | three arcs | swell from the throat | note_sparks | none
lumos_solem | Charm | FFD34D | FFFFFF | D07A00 | dome | bursts upward | sun | warm light 40 ticks
herbivicus | Charm | 6FCF4F | F0FFD8 | 2C6B18 | runners | creep along the ground | petals | flowers
orchideous | Charm | F08BB4 | FFF0F6 | 8E2F58 | petal spiral | opens at the tip | petals | bouquet
scourgify | Charm | D6F3F7 | FFFFFF | 6FA7B3 | foam | rolls outward | bubbles | shine 20 ticks
muffliato | Charm | B7A8C9 | F6F0FF | 5C4B73 | ripples at head height | slow, even | mist_ring | ripples stay with the spell
arresto_momentum | Charm | A66BE0 | F6EAFF | 4A1F78 | dial on the ground | hands slow down | dial | slow motes
ascendio | Charm | C8D2DC | FFFFFF | 6A7886 | spiral | rises under you | dust | ring on the ground
carpe_retractum | Charm | FF8A2B | FFF0D8 | 8C3D00 | whip | cracks, then tightens | sparkle | rope of light
disillusionment | Charm | C9E3D8 | FFFFFF | 6D8C80 | egg-white film | runs down from the head | glass_ripple | shimmer
apparate | Charm | 5B3A8C | E9D9FF | 1D0B33 | twist | folds inward | smoke_apparate | smoke at both ends 20 ticks
episkey | Healing | F6A15B | FFF6E8 | A4521A | single thread | sews | heal | stitch glint
vulnera_sanentur | Healing | E9C46A | FFFDF0 | 8A6A1F | script lines | circle the wound | heal | letters fade 40 ticks
rennervate | Healing | F0525A | FFFFFF | 7E1118 | double ring | beats like a heart | pulse | warm glow 20 ticks
point_me | Charm | 4C7BE0 | F0F5FF | 1B357A | needle | swings and settles | none | needle hovers 5 s
reparo | Charm | 45B8AE | F0FFFD | 15605A | shards | fly back in order | runes | seams glow 20 ticks
engorgio | Charm | F27AC0 | FFF0FA | 8A2463 | swelling bubble | grows, pops | bubble_pop | none
reducio | Charm | C45FA0 | FFE8F6 | 5E1C48 | shrinking frame | corners pull in | bubble_pop | none
obliviate | Charm | F2F4F0 | FFFFFF | A7ADA2 | soft fog | rolls over the head | mist_ring | fog 30 ticks
bombarda | Curse | C98A4A | FFF0DA | 5A3311 | heavy ball | bounces once | rubble | dust cloud 60 ticks
vera_verto | Transfiguration | 2FB59A | E6FFF8 | 0E5546 | cube net | turns inside out | cube_turn | none
duro | Transfiguration | 9A9A92 | EDEDE6 | 4B4B45 | stone teeth | push up from below | rubble | dust 20 ticks
geminio | Transfiguration | CFD6E2 | FFFFFF | 6D7688 | second outline | peels off sideways | glass_ripple | none
evanesco | Transfiguration | 7F8FA3 | F4F7FA | 2F3A48 | grid of holes | eats inward | hole_grid | empty outline 10 ticks
piertotum_locomotor | Charm | C9A548 | FFF6D8 | 5D4710 | cracks of light | run up the statue | rubble | gold seams stay
reducto | Curse | 3C7BFF | F2F7FF | 0B2A78 | needle, three chevrons | very fast, straight | chevrons | sparks 10 ticks
impedimenta | Jinx | 2FC9C0 | E6FFFD | 0B5F5A | glyph line | writes itself on the ground | glyph_line | line stays with the spell
incarcerous | Charm | B08A56 | F6E6C8 | 57401F | ropes | wrap from three sides | rope_wrap | ropes stay with the spell
relashio | Jinx | 9A3FD0 | F6E3FF | 40105E | sparks | snap outwards | shock_web | none
riddikulus | Charm | FF6FB0 | FFFFFF | 2F8FD0 | party streamer | loops | confetti | confetti 60 ticks
levicorpus | Jinx | 8FE3A0 | F3FFF5 | 2C7A40 | hook | jerks the ankle up | impact | dangling thread
tarantallegra | Jinx | F0C030 | FFFBE0 | 80600A | notes | hop along the ground | note_sparks | notes with the dance
serpensortia | Transfiguration | 3F8F4A | E2FFE0 | 123F1A | coil of smoke | lands and rises | smoke_apparate | green smoke 20 ticks
protego_maxima | Charm | 5F8FE8 | FFFFFF | 1C3C86 | lattice | grows from the ground up | hex_flash | lattice stays with the spell
'''

# name | sky | fog | stars 0-1 | in the air | sound bed | used for
MOODS = '''
clear | 78A7FF | C0D8FF | 1.0 | - | birds, bell every hour | chapter 1 by day, free play
lamplight | 141A3C | 1E2446 | 1.0 | fireflies near lamps | water, far owls | chapter 1 nights: indigo with amber
damp | 5C6B62 | 7C897C | 0.3 | mist over grass | drips, pipes | chapter 2: green-grey
cold | 8FA3B5 | B4C4D2 | 0.5 | snow in the village, breath | wind, no birds | chapter 3: desaturated ice
festival | 6FA0F0 | F0DCA8 | 1.0 | paper streamers | crowd far away | chapter 4 and the first flight: gold
grave | 24352B | 3A5140 | 0.1 | low green mist | one crow, silence | the graveyard and the morning after
decree | A9B4C0 | C9D0D6 | 0.4 | dust in light shafts | clock ticking | chapter 5: cold white and candles
storm | 2A3040 | 3C4454 | 0.0 | rain on glass, silent lightning | thunder | the feast, the breach
dark_mark | 16241C | 20382A | 0.0 | the mark (section 14) | low choir of wind | the tower
rust | 7A4A34 | A06A4C | 0.2 | ash | empty street, a loose shutter | chapter 6
battle | 2B1712 | 5C2A1A | 0.0 | embers, smoke columns | far impacts | chapter 7 fights
truce | 1A1C24 | 2A2D36 | 0.6 | ash that falls slowly | footsteps only | after the gates, the walk
white | FFFFFF | FFFFFF | 0.0 | nothing | one held note | the station between
dawn | F2A27C | FFD9B0 | 0.2 | dust in the sun | first birds | the last morning; the only fully saturated sky
'''

# boss | health | props: expected damage alone | open: share of the time it can be hit | fixed seconds (camera, tells you must survive, struggles) | planned seconds
BOSS_TIME = '''
troll | 120 | 70 | 0.55 | 90 | 150
basilisk | 180 | 120 | 0.40 | 170 | 240
nagini | 240 | 48 | 0.40 | 120 | 240
voldemort_final | 420 | 60 | 0.35 | 160 | 390
'''
# damage a second at rank 0 when every cooldown is used. bolt = the basic bolt: 2 damage every 15 ticks
DPS = {'bolt': 2 / .75, 'flipendo': 1 / 2, 'diffindo': 4 / 3, 'incendio': 3 / 2, 'confringo': 10 / 6, 'desmaius': .5 / 3}
AIM = 0.6

# boss | what blocks you | every way through; at least one must need nothing beyond the story
GATES = '''
troll | stands up again | prop:club, prop:chandelier, bolt
basilisk | skin turns bolts in phase 1 | prop:pipe mouth, bolt, spell:diffindo
basilisk | gaze | prop:pools, prop:sneaking
dementors | the Host | spell:patronus
dragon | fire | prop:rocks, spell:protego
voldemort_return | the chain | prop:friend, prop:Bram, spell:relashio
nagini | coils | prop:friend, prop:six taps, spell:relashio
nagini | end of the fight | item:four_houses:godric_gryffindor_sword
voldemort_final | shield | ward, bolt, spell:diffindo, spell:reducto
voldemort_final | fire snake | prop:fountains, spell:aguamenti
voldemort_final | end of the fight | spell:expelliarmus
'''

# camera shots that must look good: id | x y z | yaw | pitch | fov | time | mood | stage | what the eye must land on
SHOTS = '''
headland | 84 66 150 | 157 | -14 | 60 | NIGHT | lamplight | c1_crossing | the whole castle above the cliff, windows doubled in the lake
bridge | 0 84 128 | 180 | -14 | 65 | DUSK | festival | c1_sorting | gate, clock tower behind it, two depth planes at each side
entrance_hall | 0 83 34 | 180 | -8 | 75 | NIGHT | lamplight | c1_sorting | hourglasses, both stairs and the dungeon door in one view
great_hall_door | 40 83 8 | 180 | -10 | 70 | NIGHT | lamplight | c1_sorting | candles in depth, the dais window, real sky above
great_hall_dais | 40 84 -26 | 0 | -5 | 75 | DAWN | dawn | c7_dawn | long tables and the doors, sun through the ceiling
common_room | 70 113 -52 | 180 | 5 | 75 | NIGHT | storm | c1_mirror | the fire
library | 45 99 50 | 180 | 25 | 75 | DUSK | damp | c2_writing | three storeys of shelves with one bright desk
potions | -40 73 -22 | 180 | 0 | 75 | NOON | damp | c2_remedy | coloured bottle light on wet stone
chamber | 0 33 14 | 180 | -8 | 70 | - | damp | c2_basilisk | the face at the end, one shaft of green light
hogsmeade | -48 69 300 | 270 | 0 | 65 | DUSK | cold | c3_lights | crooked roofs in snow, the inn sign
forest_deep | -300 66 20 | 90 | -8 | 70 | NIGHT | rust | c6_doe | one silver light between trunks
willow | -128 66 -88 | 135 | -18 | 65 | DUSK | cold | c3_willow | the tree against the sky
pitch | 230 100 60 | 180 | 20 | 75 | NOON | festival | c3_match | hoops and house stands, castle behind
tower_mark | 94 143 6 | 210 | -40 | 70 | MIDNIGHT | dark_mark | c5_tower | the mark, green light on the parapet
clearing | -246 66 10 | 120 | -5 | 60 | MIDNIGHT | truce | c7_forest | four figures and the dark between them
courtyard_dawn | 0 84 86 | 180 | -12 | 65 | DAWN | dawn | c7_dawn | the bell arch, scaffolding, first sun on the roofs
'''

# castle outline: name | centre x z | footprint, r = round | wall top y | tip y | roof
MASSING = '''
Great Hall | 40 -10 | 28x44 | 100 | 112 | gable 2:1, six thin pinnacles
Clock tower | 0 24 | 13 | 120 | 138 | pyramid, copper cap, clock faces south
Headmaster's tower | 0 -70 | r17 | 134 | 158 | cone, three corbelled side turrets
Gryffindor Tower | 70 -60 | r19 | 128 | 150 | cone, one turret with an outside stair
Ravenclaw Tower | -70 -60 | r17 | 134 | 154 | slim cone, tall lancets
Owlery | -95 20 | 11 | 122 | 132 | open sides, pointed hat
Astronomy Tower | 90 0 | r19 | 141 | 168 | flat parapet, open iron crown to the tip, violet lamp
Library wing | 45 40 | 26x30 | 104 | 116 | hipped, dormers
West wing | -45 20 | 24x34 | 104 | 114 | gable, chimneys
'''

# Field Notes: note | module that calls Skills.note | exact trigger
NOTE_BY = '''
lumos_chamber | mastery | Lumos lit and position within 6 of story.diary
float_troll | mastery | SPELL_HIT wingardium_leviosa on a troll, or HAPPENED troll.club_lifted
push_ledge | magic | SPELL_HIT flipendo or depulso, target falls 3 blocks within 60 ticks
candles | magic | tenth candle lit by Incendio, counted in player stats
hidden_sign | magic | a marked sign first shown by Lumos
lift_friend | magic | Leviosa target is a player or student and ends 2 blocks higher
push_two | magic | one Depulso cast hits two targets
old_locks | magic | third saga lock opened, counted in player stats
drive_dementor | magic | HAPPENED dementor.fled
reflect | magic | HAPPENED ward.return
clean_duel | mastery | Death Eater killed by the player, no damage taken for 10 s before it and since its first hit
sidestep_slam | bosses | troll slam mark contained the player 10 ticks before the hit and not at the hit
patronus_save | magic | a dementor flees that was within 5 blocks of another player or saga person
into_water | magic | SPELL_HIT with knockback, target in water within 60 ticks
block_curse | magic | Protego stops avada_kedavra
shack_night | mastery | ANCHOR_REACHED shack while SchoolTime is 13000 to 23000
under_bridge | mastery | on a broom through the bridge gate of path.flying.circuit
tower_landing | mastery | dismount within 8 of astronomy
big_dive | mastery | broom loses 60 blocks of height without climbing, then climbs 5
win_match | mastery | HAPPENED quidditch.win.<house>
snitch | mastery | HAPPENED quidditch.snitch
shack_flight | mastery | ANCHOR_REACHED shack on a broom
lake_skim | mastery | 60 blocks on a broom, never more than 3 above water
wingman | mastery | 30 s on brooms within 8 blocks of a player or Hooch
brew_4 | mastery | POTION_BREWED, fourth kind
brew_8 | mastery | POTION_BREWED, eighth kind
brew_all | mastery | POTION_BREWED, fifteenth kind
heal_friend | magic | a healing bottle or splash restores health of another player or saga person
cure_fight | magic | a potion removes poison within 10 s of taking damage
double_blast | magic | one Exploding Fluid damages two enemies
own_herbs | mastery | POTION_BREWED while a bed harvest is newer than the last brew
hidden_page | mastery | HAPPENED secret.half_blood_page
harvest | mastery | own bed harvested
three_herbs | mastery | third kind grown
free_creature | magic | Relashio or Diffindo frees a creature marked as caught
willow | mastery | HAPPENED willow.frozen
mandrake_stun | mastery | thrown mandrake stuns an enemy
bowtruckle | mastery | HAPPENED secret.bowtruckle_tree
share_herb | mastery | herb used on a player or student
save_web | magic | Incendio burns a web within 2 blocks of a player or saga person
wild_trust | mastery | HAPPENED creature.hippogriff.friend in the forest
niffler_back | mastery | HAPPENED niffler.returned
feed_three | mastery | third kind fed, HAPPENED creature.<id>.fed
thestral | mastery | HAPPENED creature.seen.thestral
unicorn | mastery | HAPPENED creature.unicorn.friend
sketch_six | mastery | sixth sketch, HAPPENED sketch.<id>
ride_together | mastery | mounted 20 s within 10 blocks of a mounted player or Hagrid
spare_spider | mastery | acromantula below 30% health leaves the fight and the player does not hit it for 10 s
full_night | mastery | 60 s within astronomy, looking 30 degrees up, night
star_marks | magic | third marked star shown by Revelio or Lumos
shack_by_stars | mastery | from forest to shack at night with the compass switched off
dark_mark | mastery | crosshair on the mark 5 s during mood dark_mark
prophecy | mastery | HAPPENED secret.centaur_circle
cache | mastery | any secret found with the star chart active
chart | mastery | wrong chart in the library corrected
stargaze | mastery | 10 s beside a player or Luna on the tower, both looking up
bridge | magic | Reparo on a marked bridge
cut_rope | magic | Diffindo cuts a marked rope
five_creatures | magic | fifth kind changed by Vera Verto
stone_cover | magic | a Duro screen stops a spell aimed at its caster
fix_gear | magic | Reparo on an item of another player or student
living_statue | mastery | HAPPENED secret.statue_alive
gallery | mastery | exam.gallery finished
passage | mastery | HAPPENED passage.mirror
disarm_eater | mastery | SPELL_HIT expelliarmus on a Death Eater
return_spell | mastery | HAPPENED ward.return on a hostile caster's spell
beam | mastery | HAPPENED beam.won
only_disarm | mastery | bout or duel won with Expelliarmus alone
friend_duel | mastery | bout finished against a player or the club champion, or HAPPENED duel.friend
comeback | mastery | bout won against a rival who won before
petrify_cast | magic | Petrificus hits during a cast tell
untouched | mastery | bout won 3 to 0
'''

# side advancement | awarded by | exact moment
HOW = '''
houses/root | core | HOUSE_CHOSEN, and on join if a house is set
houses/first_100 | core | POINTS_CHANGED, own house at 100
houses/first_300 | core | POINTS_CHANGED, own house at 300
houses/cup | magic | house_cup given
houses/common_rooms | castle | HAPPENED common_room.<house>, criterion = house
spells/root | magic | SPELL_LEARNED, 5 known
spells/ten | magic | SPELL_LEARNED, 10 known
spells/twenty | magic | SPELL_LEARNED, 20 known
spells/thirty_five | magic | SPELL_LEARNED, 35 known
spells/all | magic | SPELL_LEARNED, every spell except the dark four
spells/bench | magic | HAPPENED wand.made
spells/combo | magic | HAPPENED combo
spells/beam | magic | HAPPENED beam.won
spells/dark | magic | cursed scroll picked up
brooms/root | magic | first ride
brooms/dive | magic | 1.6 times the broom's cruising speed for 20 ticks, measured on the server
brooms/nimbus | magic | first ride on a Nimbus 2000 or better
brooms/firebolt | magic | first ride on a Firebolt
brooms/match | magic | HAPPENED quidditch.finish
brooms/win | magic | HAPPENED quidditch.win.<house>
brooms/snitch | magic | HAPPENED quidditch.snitch
brooms/cup | magic | third different house beaten in full matches
potions/root | magic | POTION_BREWED
potions/five | magic | POTION_BREWED, 5 kinds
potions/fine | magic | HAPPENED potion.fine
potions/polyjuice | magic | polyjuice_potion drunk or brewed
potions/felix | magic | POTION_BREWED felix_felicis
creatures/root | creatures | HAPPENED creature.seen.<id>
creatures/hippogriff | creatures | HAPPENED creature.hippogriff.friend, then first ride
creatures/niffler | creatures | HAPPENED niffler.returned
creatures/unicorn | creatures | HAPPENED creature.unicorn.friend
creatures/thestral | creatures | HAPPENED creature.seen.thestral
creatures/centaur | creatures | HAPPENED secret.centaur_circle
creatures/fluffy | creatures | HAPPENED secret.fluffy_corridor
creatures/bestiary | creatures | 20 different HAPPENED sketch.<id>
relics/root | magic | item godric_gryffindor_sword in the inventory for the first time
relics/sword | magic | first boss kind counted by the Sword
relics/locket | magic | HAPPENED relic.locket.mended
relics/cup | magic | HAPPENED relic.cup.mended
relics/diadem | magic | HAPPENED relic.diadem.mended
relics/all | magic | criterion when each treasure is first owned clean
relics/cloak | magic | cloak picked up
relics/hallows | magic | cloak: picked up. stone: c7_forest, or found in the leaves later. wand: the choice after the final duel, whatever the player chooses
explore/root | core | 5 anchors unlocked
explore/fifteen | core | 15 anchors unlocked
explore/all | core | every anchor unlocked
explore/hogsmeade | magic | HAPPENED drink.butterbeer in Hogsmeade
explore/passages | magic | HAPPENED passage.<id>, criterion = id
explore/kitchens | magic | HAPPENED secret.kitchen_pear
explore/forest | magic | HAPPENED secret.<id> of the six places
secrets/root | magic | 1 secret
secrets/twenty | magic | 20 secrets
secrets/forty | magic | all secrets
secrets/cards | magic | HAPPENED card.<n>, all cards
secrets/post | magic | HAPPENED post.sent
side/root | story | HAPPENED sidequest.<id>
side/five | story | 5 side quests
side/all | story | all side quests
bosses/rematch | bosses | BOSS_DEFEATED in stage c8_after
bosses/all | bosses | the same, criterion = boss id
wandlore/root | magic | HPWW's Wand Crafting Table in the inventory
'''

# creature | height x length in blocks | silhouette | colours | the thing it does when nobody bothers it | signature move | voice
BODIES = '''
thestral | 2.6 x 3.2 | horse of bones under a tent of leather wings | 1C1A20 3A343C E8E8E0 | tail flicks at flies that are not there | folds its wings like an umbrella | dry breath, no neigh
centaur | 2.8 x 2.6 | wide chest, bow taller than you | 5A3A26 8C6A48 C9B28A 2A2F3A | looks up, not at you | nocks an arrow without looking | low hum, hooves on moss
unicorn | 2.2 x 2.6 | narrow deer-horse, one straight horn | F4F2EA D8D4E8 B9C7D8 | lights the grass it stands on | turns one ear to you, then all of itself | glass chime
bowtruckle | 0.4 x 0.2 | twig with elbows | 6B7A3A 8FA04E 3E2C1C | pretends to be a twig, badly | picks a lock with both arms | tiny creak
cornish_pixie | 0.5 x 0.6 | all ears and wings | 2F6FD6 6FA8F5 F5D24A | hangs upside down from lamps | pulls hats | giggle, too fast
boggart | 2.2 x 1.2 | cupboard smoke with joints that bend the wrong way | 14121A 3B3346 8A7FA0 | rattles its door | folds into a shape | wood knocking
phoenix | 1.0 x 1.8 | long tail, small head | D8341C F59A23 FFE08A 6E1010 | burns a feather and watches it | sings; light rises | three falling notes
house_elf | 1.0 x 0.5 | ears like sails, tea towel | B99B7E E6D9C0 6B5140 | polishes what is already clean | vanishes with a snap | squeaky courtesy
ghost | 1.9 x 0.6 | the person, slightly tilted | C9D6E6 8FA4BF | drifts through the same wall every hour | bows with the head in its hand (one of them) | voice from another room
peeves | 1.3 x 0.7 | upside-down jester with a bell tie | E8E2F0 E05A3C F2C14E 4A3A6A | sits on chandeliers | throws what is nearest | raspberry
owl | 0.6 x 0.5 | round, neckless | 8A6A48 E9DCC0 3A2A1C F0B030 | turns its head too far | lands on your arm | soft hoot
student | 1.7 x 0.6 | robe, scarf, one odd thing each | house colours | reads while walking | waves at house friends | murmurs
fang | 1.2 x 1.7 | huge, loose, sorry | 4A3A30 7A6450 1E1814 | drools | hides behind you | one deep bark
merperson | 2.4 x 2.8 | spear, long hair, eel tail | 4F6B5C 8FA58C C9B98A | combs a weed | circles, then points down | whale-like click
grindylow | 0.8 x 1.0 | horns and long fingers | 6F9A5A B8C88A 2E4A34 | peers over an edge | grabs an ankle | bubbles
blast_ended_skrewt | 1.0 x 2.6 | armoured, eyeless, too many legs | 8C8478 4A4238 FF7A2A | drags itself in the wrong direction | fires from the back, flies forward | hiss, bang
fire_crab | 0.9 x 1.2 | jewelled tortoise shell | 2F8C7A D0A030 E0503A | basks | turns its back on you: run | pilot light
aragog | 3.2 x 5.5 | blind white eyes, legs over the edge of the light | 2A221C 5C4A38 D8D8D0 | does not move at all | speaks; the web trembles | slow, dry, polite
fluffy | 3.4 x 4.0 | three heads that disagree | 3A2C24 6E5440 B03A2A | two sleep, one listens | all three yawn in turn | three growls, one lullaby
giant_squid | 3 x 14 | a shadow, then one arm | 5A3440 8C5A60 F0E0C8 | drifts past the green windows | lifts a boat gently | pressure, no voice
whomping_willow | 14 x 9 | fists on a post | 5A4A38 7C8A4A 2E241A | shakes off a bird | slams | wood groan, whip crack
knight_statue | 2.3 x 0.9 | full plate, chipped nose | 8A8A84 5C5C58 C9A548 | stands | salutes, then walks | stone on stone
conjured_serpent | 0.5 x 2.4 | S-curve, raised head | 2F5A34 A8C070 | tastes the air | strikes from the coil | hiss
'''

BOSS_BODIES = '''
troll | 3.6 x 1.8 | FH's troll, broader; club trails on the ground | 7A8574 A39A7C 4A3C30 | scratches with the club | looks at the club it just lost | FH troll design, repainted
basilisk | 2.5 x 26 | 13 linked segments that follow a path; blade crest | 1F3A28 4E7A48 D8D2A8 F2D038 | slides through its own coils | rises out of a pipe; after the blinding, milky scars | new
dementor | 2.8 x 1.0 | FH's dementor, longer sleeves, no feet | 14161C 2B3038 7A8690 | turns before you do | breathes in | FH dementor, repainted
dragon | 4.2 x 13, wings 18 | chained neck, torn wing | 5A3A22 8C5A2E F07A1E 2A1A14 | tests the chain | throat glows for the 24 ticks of the tell | new
nagini | 1.4 x 9 | thick patterned rope | 5C5A32 8A7A48 5A3A5C | lies across a doorway | speaks with somebody's voice, mouth shut | new
voldemort | 2.3 x 0.7 | very narrow, sleeves longer than the arms | D9D6CC 141A16 7A1E22 | feet never quite touch the floor | in the last phase he walks, and the robe stops moving | new
death_eater | 1.9 x 0.6 | FH's, plus three mask patterns | 18181C C9C4B4 5A5A66 | stands too still | smoke step | FH design, repainted
'''

# names for SagaEvents.HAPPENED: name | fired by
HAPPENED = '''
potion.fine | magic
broom.fly.<type> | magic
broom.dive | magic
quidditch.finish | magic
quidditch.win.<house> | magic
quidditch.snitch | magic
creature.seen.<id> | creatures
creature.<id>.friend | creatures
creature.<id>.fed | creatures
sketch.<id> | creatures
niffler.returned | creatures
dementor.fled | magic
ward.return | magic
ward.perfect | magic
fluffy.lulled | creatures
willow.frozen | forest
troll.club_lifted | bosses
duel.friend | magic
secret.<id> | magic
passage.<id> | magic
card.<n> | magic
post.sent | magic
wand.made | magic
combo | magic
beam.won | magic
relic.<id>.destroyed | story
relic.<id>.mended | magic
common_room.<house> | castle
drink.butterbeer | magic
sidequest.<id> | story
lesson.<subject>.<n> | mastery
exam.<subject>.<rank> | mastery
glass.whisper | story
letter.signed | core
forest.tunnel | forest
forest.<id> | forest
forest.hermit_page.<n> | forest
menu.last_scene | guide
dragon.egg_taken | bosses
boss.wand_taken | bosses
boss.chain_broken | bosses
death_eater.stunned | bosses
nagini.severed | bosses
elder_wand.chosen | bosses
cast.<spell> | mastery
'''

# words that give a spoiler stage away; no story advancement up to and including that stage may contain them
TWIST = {'c1_troll': 'troll ottilie', 'c3_shack': 'lupin crane', 'c3_truth': 'thale servant', 'c3_shore': 'yours', 'c4_graveyard': 'voldemort graveyard portkey', 'c5_breach': 'caspian cabinet attack',
         'c5_tower': 'dumbledore snape', 'c6_doe': 'snape sword', 'c6_nagini': 'nagini snake ottilie', 'c6_mirror': 'piece seventh', 'c7_truce': 'snape', 'c7_goodbye': 'toad', 'c7_forest': 'stone crane die', 'c7_station': 'boy'}
# storeys: words in player text -> height of the floor. The Odd Stair is a separate, moving, optional stairwell.
FLOORS = {'ground floor': 81, 'first floor': 91, 'third floor': 96, 'seventh floor': 101}
SEALED = ['story.brick_wall', 'story.wand_counter', 'story.pillar', 'story.train', 'story.kings_cross', 'story.memory']
# story XP: stage -> subject, FAV = the favourite chosen in c2_waking. 25 each
STORY_XP = {'c1_troll': 'charms', 'c2_basilisk': 'defence', 'c3_forest': 'FAV', 'c4_dragon': 'FAV', 'c4_graveyard': 'FAV', 'c5_vision': 'defence', 'c5_tournament': 'FAV', 'c6_relics': 'FAV', 'c6_nagini': 'FAV'}
