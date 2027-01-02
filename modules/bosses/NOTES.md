# bosses: notes

The seven fights of the story, in chapter order: troll, basilisk, dementors, dragon, voldemort_return, nagini, voldemort_final. Everything was made here by scripts; nothing is borrowed.

## State, honestly
Checked: it compiles; Fabric loads core, vfx and bosses together; both entry points run; all models and animations load in GeckoLib; blows fall on the tick the animation shows; signs on the ground cover the same place as the blow; every text, sound and picture that the code asks for exists.
**Not checked: no fight has ever been played.** There was no world, no server and no second player. Movement, difficulty, length, camera, the look of sounds and signs in the world, damage from Four Houses and HPWW spells, and cleaning up after a crash are read from the code only. The music and the sounds were measured (level, spectrum), but nobody has listened to them.

## For other modules
- Start through core: `Bosses.start(id, level, players)`. Results: `BOSS_DEFEATED`, `BOSS_FAILED`. A fight ends by itself when everybody leaves; `Bosses.abortAll` cleans up.
- After the ending (`C8_AFTER`) a fight is a rematch: no story lines, best time kept. Modifiers are world flags `rematch.faster_tells`, `rematch.no_second_wind`, `rematch.mixed_moves`, `rematch.bolt_only`; trophies are flags `trophy.<boss>.<modifier>`. Best times: `SagaState.data("bosses")`, `best.<boss>` in ticks.
- Flags read: `helped_bram`, `bram_forgiven`, `wand_master` (player or world). Set: `elder_wand.kept`, `.broken` or `.returned`, and the counter `elder_wand` (1 to 3).
- `HAPPENED`: `troll.club_lifted`, `dementor.fled`, `dragon.egg_taken`, `boss.chain_broken`, `nagini.severed`, `death_eater.stunned`, `boss.wand_taken`, `elder_wand.chosen`. Field note: defence `sidestep_slam`.
- Items: `basilisk_fang`, `nagini_scale`, `dragon_scale`. The fang and the golden egg are given by the stage rewards, not by the fight.
- Bodies carry the tags `saga_boss` and `saga_fight_<id>`. The Sword and the broom are lent (`Lent`) and taken back.

## Asked of others
- tools/design: add all names above except `troll.club_lifted` and `dementor.fled` to `design/happened.json`; lint lists them as open.
- story: `Npcs` places used here: `crane` in the courtyard, `ottilie` in the shack, `bram` in the graveyard (the module places the first two itself). The real Ottilie is placed inside the shack door at her first shout in part 2, and hidden again if the fight is lost. Bram must stand within 18 blocks of the graveyard centre, or he draws no fire.
- magic: `BeamStruggle.start`. If it says no, a plain struggle (swing the wand) takes over.

## How it works
- `fight/FightBase`: who takes part, phases, kneeling, edge, damage both ways, borrowed things, changed blocks. `fight/Rules` holds the numbers. `fight/Ledger` writes changed blocks into the save before they change and puts them back, also at server start.
- Damage to a boss: Four Houses projectiles and effects, HPWW commands (`/damage` without a sender, 3 points; nobody is credited), the bolt, steel (2 a second), props. Other harm without a sender is ignored.
- Hints have an own strip under the boss bar (`Note`, `FightNotes`), because the action bar belongs to Four Houses.
- Health for n players: 1 + 0.6 x (n - 1)^0.8 (two 1.6, four 2.4, eight 3.8); one who leaves lowers it; the share that is left stays.
- Snakes: the server moves the head, `Chain` lays the body along its path on both sides.

## Making the assets
The model scripts give the same files every time. `gen/troll.py, robes.py (Dementor), eaters.py (Death Eaters), voldemort.py, beasts.py (snakes), dragon.py, knight.py, stag.py, things.py (props), items3d.py <preview folder>` (numba, Pillow); `gen/lineup.py <folder>` draws them all at one scale, `gen/sounds.py` (numpy, ffmpeg), `gen/resources.py [preview folder]` (texts, items, mark, docs-data.json; run after sounds.py). All texts live in resources.py; do not edit en_us.json.

- `gen/sculpt.py` paints and bakes, `gen/forms.py` builds round and bent shapes from turned boxes (`tube`, `shell`, `loft`, `ring`), `gen/itemkit.py` does the same for items. Boxes of bones named in `Sculpt.ghosts` (sparks, flames, smoke) throw no shade on the rest.
- Lights at the wand tip are bones `spark_<meaning>`; `forms.glow` lets one grow in a wind-up and flare three ticks before the hit, `forms.still` hides them everywhere else. Cream and green: step aside; blue: ward; bright green: the killing curse.
- Strike times are fixed by the fights; `test/BossCheck` compares them. `CLOTH` in voldemort.py must match `client/Cloth`.
- `voldemort_man` is a third body, shown when he is spent: no collar, mantle or cape. `Snake.gap` is the distance between links that are drawn, which may be smaller than a step of the chain.

## Tests
- `python modules/bosses/test/run.py [folder]`: bare JVM, models, timing, rules, texts, sounds.
- `python modules/bosses/test/load.py [--work folder]`: Fabric loads the mod; registries, packets, item models. No window, no world.

## Known gaps
- Balance is on paper (design section 9). Play each fight alone and with two, then change `Rules` and the numbers in the fight.
- Final fight, part 4 with two: pale curses fly at whoever holds the beam (about five in one struggle). The friend wards or stands in the way: three stopped wins the beam, three through breaks it. Never tried with two people.
- Conjured fighters (serpent, knights) now hurt bosses, all of them together 2 a second, and nobody gets the credit.
- The ending of a won fight waits up to 2 minutes if everybody disconnects, then counts as won.
- HPWW spells are nameless: they hurt, but bring nobody the credit, and special answers (lifting the club, Relashio, Aguamenti, Expelliarmus) need the Four Houses spell.
- Where a map marker is missing, fixed positions from the design are used.
