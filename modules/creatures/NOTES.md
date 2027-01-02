# creatures
Animals, ghosts, elves, students and ambient life of Hogwarts. Bosses are not here (module bosses), the willow is in forest, stone knight and conjured snake in magic.

## What exists
- 20 kinds: thestral, centaur (3 looks), unicorn, bowtruckle, cornish_pixie, boggart, phoenix, house_elf (3), ghost (5 people, own models), owl (3), student (12, each with its own body: `gen/pupils.py`, out of `gen/figure.py`, a copy of story's kit), merperson, grindylow, fire_crab, fluffy, giant_squid, peeves, fang, blast_ended_skrewt, aragog. Each has a GeckoLib model, texture, animations and sounds made by `gen/`.
- Items, all real 3D models (`gen/items3d.py`): Shiny Button (`niffler_treat`), Silver Whistle, Creature Sketchbook (opens in the hand while you draw, in three stages, by custom model data), a spawn egg for each kind. Bestiary chapter for FH's wizard book.
- `Residents`: who lives where. Appears within 60 blocks of a player, goes beyond 84, never saved in the world, 40 at most with students, none within 64 blocks of a boss fight. Only in our dimension. Category MISC, so vanilla never spawns them.
- `Spot`: whoever appears gets the nearest free place within four blocks of its marker, never through a wall; phoenix and owls prefer the top of furniture. Eggs and commands give a random look, and the look is saved.
- `Students`: at most 14, rounds from `npc.student.morning|noon|evening|gallery`; none at night, on chapter 5 evenings, in chapter 6 and in chapter 7 before the dawn.
- Ghost positions depend on the clock only. Peeves: once in 10 to 15 minutes. A thestral pulls every `hogwarts_saga:carriage` for those who may see it (after c5_tower).
- Peeves throws `Missile` (entity `peeves_missile`: balloon or chalk, the one his hand showed). It hurts only monsters, only in chapter 7, and now only when it hits. Its two item models are pictures, not registered items.
- Client: `GhostDepth` (ghosts are first drawn into the depth buffer, so you never see their insides), `HatLayer` (a stolen hat on the pixie's bone `hat`, armour or item), `MissileRenderer`. Eyes blink on the client only, every 3 to 6 seconds; aragog, skrewt and boggart have no lids. With Iris installed glow masks use vanilla's pipeline for spiders' eyes, because Iris leaves GeckoLib's out.
- Mixins: `HippogriffEntity.trust` (tail), `NifflerEntity.shake` (head) and `isShiny` (return value).

## For other modules
- Spawn by entity id. Entity tags: `saga_scene` = stands still, no behaviour; `saga_foe` or story's `hogwarts_saga.scene_foe` = attacks people; `saga_letter` (owl) = carries a letter, circles the nearest player, and loses the tag when the letter is taken.
- `HAPPENED`: `creature.seen.<id>`, `creature.<id>.friend`, `creature.<id>.fed`, `sketch.<id>`, `niffler.returned`. Awards all `creatures/*` advancements.
- Spells reach a creature through `SagaEvents.SPELL_HIT`; magic must fire it with the entity.
- The unicorn's hair comes from magic's secret `unicorn_glade`, not from the animal, so nobody gets two. The phoenix gives its feather here.
- A hat a pixie holds is noted in the player's own data and always comes back, also after a crash or logout.

## Tools (paths as in tools/build.py)
```
python gen/run.py [names] [--sheet FOLDER]   models, textures, animations; with pictures (needs numba, numpy, Pillow)
python gen/sounds.py                         sounds
python gen/resources.py                      texts, item art, bestiary, docs-data.json (needs Pillow)
python gen/items3d.py                        only the item models
python test/itemview.py OUT.png creatures/NAME  an item in every view, our own renderer
python test/run.py                           checks below
python test/view.py [--iris PACK.zip]        opens the real game, takes pictures, checks blinks, hat, throws, sketchbook
```

## Checked
- Compiles; lint has no open point for this module.
- `test/run.py` lets Fabric apply the mixins and builds one of every kind and look, without starting a world: every model, animation, skin, hidden bone, text and sound the code asks for exists; one-shot animations end; both mixins apply; client classes load; the bestiary passes FH's own codec.
- The same run reads the generated templates of castle, grounds and forest: every resident finds room (or water), every point and leg of the student rounds can be walked, doors counted as open. This is a walk of our own over the blocks, not the game's path finder.
- `test/run.py` also refuses cubes without thickness (only the thestral's wing membranes may) and flat item pictures.
- Seen in the real game 26.3 (`test/view.py`, flat test world, only core and creatures loaded), 1 Jan: every kind and look up close, big ones also at 10 and 20 blocks, beside FH's hippogriff and niffler; ghosts by day, by night and among torches; five hats on pixies; Peeves throwing both things; the owl's letter in flight; the sketchbook growing; the squid in water behind green glass. Most of it again with Iris and Complementary Unbound.
- All models looked at in rendered pictures from our own renderer; the twelve students one by one (`python gen/looks.py OUT.png`).

## Known gaps, honestly
- Not seen in the castle and grounds themselves: behaviour, riding, path finding and spawning at the real places, and sound levels are unproven. Tick cost is not measured; `/saga admin perf` lists it under creatures. Not tried with several players.
- The hats were put on the pixies by command; the theft itself and 3D hats of other modules were not tried. Shader packs other than Complementary are untested; ghosts throw no shadow there.
- The drawing in the sketchbook always shows the same winged beast, whatever you draw.
- The numbers (damage, times, thestral speed) are starting values.
- A boggart shows bosses' models as its shapes; if one is missing it keeps its own body.
- Places come from the map markers. A rebuilt castle, lake or forest can move them: run `test/run.py` again, it names every place without room or water and every student leg without a way on foot.
- Pixies live at the Astronomy Tower; the ones of the Defence class belong to story's side quest.
- The hippogriff of The Four Houses keeps its behaviour and gets our body (`griff`); the eye blink of that model is not used. Flight and the rider's seat were not looked at.
- Niffler, acromantula, troll and dementor in ordinary encounters are FH's own.
