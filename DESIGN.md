# Hogwarts Saga: design

This is the plan every module builds from. `CONTRACT.md` wins if the two differ. The files in `research/` hold the long detail (working notes, not in the public repository); this file decides. What was changed after review, and what was turned down, is in `research/design-decisions.md`.

**How sure is it?** *Checked* means read in the real jar, compiled, or run through the game's own loader, as stated. Everything about feel, balance, length and looks is a starting value: **nothing here has been played**. No mixin named here has been applied in a running game yet.

**Tables marked "generated"** come from `tools/design_data.py` and `tools/design_tables.py`. Change the data there and run the first one; it checks ids, icons, rewards, needs, floors, spoilers, fight lengths and counts, then rewrites this file, `design/*.json`, `Stage.java` and `SpellPalette.java`. Builders read the JSON, not the tables.

<!-- gen:counts -->
60 stages, 61 spells (13 FH, 48 ours, of which 16 core tier), 73 items of ours, 23 creatures, 176 advancements.
<!-- /gen:counts -->

## 1. The experience in one page

An owl brings a letter into an ordinary Minecraft world. A brick wall folds open, a wand chooses you, a night train takes you and your friend to a school that is a real place: 760 by 600 blocks, one castle, one village, one forest. You learn magic by playing in class, use it outside, and prove it. A mirror in two halves, given to two friends, points to the other one and keeps their pictures. A polite voice in it knows your name from the first night. Seven chapters later you understand why, and what breaking it costs. Or you leave all that alone for as long as you like: the school, the village and the forest are open from the first minute (1.1).

Five promises, used to settle every argument:
1. **You always know what to do next, if you want to know.** One line per task, one compass target, and the floor in words for whoever follows the story; nothing at all for whoever explores.
2. **Classes make you stronger, and you can see it.** Every rank adds a behaviour and a visible sign. What you press in class is what you press in a fight.
3. **Everybody matters.** One player can finish everything. Two get roles, and secrets from each other.
4. **The villain is personal.** Voldemort is present in every chapter, takes something in every chapter, and never explains himself at length.
5. **Nothing you made or earned is ever lost.** No item, no build, no inventory, no home position, no rank. **One exception, on purpose:** in chapter 7 you give the mirror one of the pictures it kept for you. That page of the album stays blank.

### 1.1 An open world with a story in it
The story is something you walk into, not something that happens to you. This section wins over everything below.

**The choice.** On arrival each player is asked once: *follow the story* or *explore freely*. The button in the menu (H) changes it at any time, in both directions, without losing anything. It is personal (`StoryMode`, player flag `explore`).
| | Follows | Explores |
|---|---|---|
| Objective line, compass, chapter cards, story lines, camera | yes | no |
| Counted when the story asks "is everybody here?" | yes | no |
| Everything else in this document | yes | yes |

**What waits.** Without a follower no stage moves, no clock is held and no sky changes, for ever. A scene has a place: it begins when a follower comes to it, stands still when all of them walk away, and shows *Back to ...* as its only line. No scene fetches anybody. If a scene moves people on (a train, a boat, a fall down a pipe), it moves those who stand in it.

**What is open.** Everything that is not a story scene works from the first day: wand at Ollivander's branch, sorting at the hat, nine subjects, exams, every shop, brooms, Quidditch, potions, creatures, secrets, all 15 side quests (Lupin's potion and Bram's apology have a form of their own for whoever has not met them in the story). Danger, a puzzle, money or a rank may stand in the way; a chapter may not. Two exceptions protect a twist or the world itself: a place that would give something away looks ordinary until its scene, and the carriages stand still during the siege.

**Sealed places** (yard, platform, train, Chamber, vault) lie below the ground and are entered by a light at their door (`Doors`). The Chamber, the vault and the train join the free map after their scene. The memory and the white station exist only inside theirs.

**Learnt early is learnt.** A lesson, spell, rank, broom, wand or house from before counts when the story asks. A lesson stage then offers: take it again with something new in it, or go straight on. What only the story used to teach can also be bought from Barnaby, dearer or for a rank.

**Several friends, any speed (1 to 8).** Players who share a story are a *company* (`Company`): stage, goals, flags, choices and story data are its own; house, skills, points and everything outside the story are not. Everybody is in exactly one, also who explores. The menu (*With whom?*) joins another one, begins a new one from the first day, or splits off from where the company is. Several companies play at the same time: each has its own story people and props, seen only by its members; sky and hour are personal while more than one company is at school. Blocks of the world changed by scenes are shared (`SharedBlocks`). A boss has one fight: a second company that starts it joins it, and each gets it counted in its own story. Lessons run in pairs, two pairs to a room; more of them run as copies that only their pupils see. Quidditch asks everybody at the pitch, up to ten.
One follows, one roams: the scenes then run in their form for those who follow; the others can come and fight along, are asked nothing, and get the rewards of the stages later if they join (`Catchup`). A side quest belongs to those of a company who took it; a friend of it can join, and each can do it once.
**Nobody is waited for.** Whoever stands still, leaves or falls holds nobody up: every "everybody" has a limit of 40 to 90 seconds, a friend who falls stands up again while another one still stands, only the one who was seen goes back past a guard. Friends visit each other from the menu (the other one is asked) and duel by consent, by touches, without damage.

**Balance.** Health of bosses and scene enemies is multiplied by `Skills.strength`: average ranks against what the chapter expects, between 0.75 for somebody who never trained and 1.5 for somebody who trained for ten hours. Tells and damage stay the same, so whoever trained still wins more easily; the fight just does not end in the first second. How it feels has to be played.

**More than one way.** c2_entrance: play the tune, or ask Myrtle. c3_map: sneak past Filch, or have Fred make a noise. c5_recruit: fetch Bram's broom from the pink office, or lend him yours; he remembers which. Also open: whom to visit in c2_remedy, what to believe in c3, the order of goals wherever a stage has several, three ways to each relic, three of nine defences.

**The world lives by itself.** Students follow the timetable, teachers and shopkeepers keep their places, ghosts, owls and creatures theirs. Every six to ten minutes something small lies, flies or hops near a player, away from scenes: a lost letter, a frog, a toad, a page (`Encounters`, 15 kinds, some of them with people). It has no window and no task line; who walks on misses nothing.

## 2. Decisions about the three mods

### 2.1 One wand
| Question | Decision |
|---|---|
| Which wand casts? | The Four Houses (FH) wands. All our spells live in FH's `SpellRegistry` |
| How do you get one? | Ollivander's ceremony in chapter 1. Later the Wandmaker's Bench |
| Wandmaker's Bench | 9 woods x 3 cores. The core picks the FH wand item; the wood is our component `hogwarts_saga:wand_wood` plus vanilla `minecraft:item_model` pointing at our own model. HPWW cores are accepted too |
| HPWW wands and wheel | An optional curiosity in the creative tab and the "wandlore" branch. No lesson, quest or boss needs them |
| Lumos, Leviosa, Depulso | Rebuilt by us in FH's registry. The HPWW versions are not taught |
| Same names (Expelliarmus, Protego) | FH's are the real ones. Our Protego also stops HPWW trails from Defence Adept |
| Wand limits | Our spells are added to every wand. The dark four stay on the wands FH gave them |
| Two health systems | HPWW duel health is never used. Our duels count touches |

### 2.2 One letter
HPWW gives a letter on first join. Core lets that function run, then replaces that one stack, in the same slot, with `hogwarts_saga:acceptance_letter`. If HPWW is missing or failed, core gives ours 100 ticks after join. Flag `letter_given` per player prevents a second one, and no stage gives the letter as a reward. `/saga letter` replaces a lost letter. The HPWW letter and Field Guide remain in the creative tab.

### 2.3 Keys and clicks
The same three wand inputs work in class, in the forest and against Voldemort.

| Input | Action | Owner |
|---|---|---|
| **Use**, wand in hand | cast the selected spell; on a saga person: talk | FH, story |
| **Attack**, wand in hand | **basic bolt**: 2 damage, every 15 ticks, 24 blocks, needs no slot and no lesson. In class it is the practice bolt | magic |
| **Sneak + use** | **ward**: blocks one hit from the front for 12 ticks, 3 s cooldown. In the first 5 ticks it is perfect and returns a spell. Protego stays the big dome for two | magic |
| Hold V, press 1 to 4 | cast that slot of your loadout at once | magic |
| Tap V | select the next slot of the loadout | magic |
| N | next loadout: duel, explore, friend (names can be changed) | magic |
| Hold Z | our spell book: the 4 slots, the other loadouts, then pages by subject; drag a spell to a slot, or point and press 1 to 4 | magic (FH key kept) |
| J | journal: story, side quests, pictures, FH errands | guide (opens over FH's key) |
| H | saga menu: objective, map and travel, skills, journal, album, settings | guide |
| B | take out or put away your broom | magic |
| Left Alt | sidestep on foot (Duelling 1), roll on a broom (Flying 3) | magic |
| Y | ping: marks what you look at for your friend, 8 s | guide |
| Broom: W S, look, Space, Ctrl | faster, brake, steer, rise, boost | magic |

- The bolt starts from `ClientPreAttackCallback` (checked) and one payload; the server checks wand, rate and range. Outside Hogwarts it fires only when no block is within reach of the crosshair, so a wand in hand does not stop you from digging. It is off while FH's duel or a beam struggle runs, because both count clicks.
- A spell that used to need sneak + use has another trigger (section 8), since that input is the ward.
- New spells fill free slots by themselves. Before a boss the prompt offers a loadout from what you know. Slots are saved in `SagaState.Player.data("magic")`; the server accepts only known spells the held wand can cast. While V is held, number keys do not change the hotbar.
- FH's own "next/previous spell" keys are left unbound: they step through every known spell in registry order (checked), which is useless with this many.

Never bind R, G, K, O, Q, C, X, L, P. Iris uses R, K, O; HPWW uses Q. All saga keys are in `SagaKeys`; no module registers its own (the build refuses it).

### 2.4 HUD space (GUI pixels)
| Area | Owner |
|---|---|
| top left, 8,8, up to 150 x 58 | objective: one line, or up to four short ones with ticks (guide) |
| top centre, under the boss bar at y 24 to 40 | title cards, rank-up line (guide) |
| top right, 104 x 40 | toasts, XP, the small quill "this was remembered" (guide) |
| bottom right, x width-112 to -12, y height-46 to -14 | FH spell box. magic replaces the element with the same size: the 4 slots with cooldowns, selected one larger, bolt and ward as two dots |
| right of the hotbar, 60 x 8 | broom stamina (magic) |
| action bar | FH messages only. We never write there |

Every element starts with `if (ClientSaga.hudHidden()) return;`. Over the world: light text with shadow on a 40% dark strip (`Ui.strip`), never a parchment slab. Never use text colour `#DD3D3D` (HPWW's shader lifts it) or item tag `cannot_be_dropped` (HPWW deletes such items).

### 2.5 Conflicts and who solves them
| Conflict | Solution | Owner |
|---|---|---|
| HPWW's text shader turns the screen black | `ShaderManagerMixin`, `TextShaderPatch` from research/hpww-port.md section 4 | core |
| HPWW's 26.2 JSON stops worlds from loading, or loads wrong items | `PendingRegistrationMixin`, `LegacyDataUpgrader`, `ServerFunctionLibraryMixin`, same section | core |
| HPWW wheel can lose the hotbar | Before death, disconnect, travel, duel, boss, lesson, reward: run `hpww:main/spellwheel/wheel/function/close_wheel` **only if** score `SpellWheelStatus` is 1 | core |
| HPWW spells locked for late joiners | Grant the four `hpww:spells/unlocked/*_unlocked` advancements on join | core |
| FH gives Voldemort duels that kill | Bosses use our own entity and `BeamStruggle`. FH's duel is never started by us | bosses, magic |
| FH quests cannot ship in data and know 6 objectives | Our story system. FH quests are not used | story |
| FH NPCs spawned by code have no id | Our people carry the attachment `hogwarts_saga:npc_id`, and we also call `setNpcId` | story |
| FH zones cover only part of protection | FH zones for spell and spawn rules, plus our own handler (section 5.6) | core |
| FH shop titles are Spanish; two spell names are odd | `assets/four_houses/lang/en_us.json` with only the changed keys. Our id sorts after `four_houses`, so ours should win: **test first** | magic |

## 3. Architecture

### 3.1 Modules and boundaries
Load order: core, vfx, castle, grounds, forest, magic, mastery, creatures, bosses, story, guide. The order is in `SagaModules` and `tools/build.py`.

- A module may use only `dev.saga.core.api.*`, its own package, Minecraft, Fabric API, GeckoLib and FH. **Never** another module's package. The build enforces the package name, and `--check` compiles each module against the api alone.
- Each has `dev.saga.<m>.Saga<M>.init()`; client code sits in `dev.saga.<m>.client` with `Saga<M>Client.initClient()`. Common code must never name a client class.
- Services are facades with a safe default (`Skills`, `Fx`, `Dialogue`, `Travel`, `Npcs`, ...). The owner calls `provide(...)` in `init()`. So a missing module makes things plain, not broken.
- Mixin files: `modules/<m>/hogwarts_saga.<m>.mixins.json` and `hogwarts_saga.<m>.client.mixins.json`, package `dev.saga.<m>.mixin...`, `"defaultRequire": 1`. Wideners: `modules/<m>/<m>.classtweaker`, first line `classTweaker v1 official`.

### 3.2 The api (`modules/core/java/dev/saga/core/api`)
| Class | Use | Provided by |
|---|---|---|
| `Saga` | ids, log, dimension key, party, `advance(player, advancement[, criterion])` | - |
| `Anchors`, `Markers` | fixed places; exact spots from map JSON | core loads the JSON |
| `StoryMode` | who follows the story and who explores, `choose`, `followers`, `sceneAt(place)` | core; story provides the scenes |
| `Stage`, `SagaState` | story position, goals inside a stage, flags, counters, points, per-player data, received rewards by id | core |
| `SagaEvents` | see 3.3. A listener that throws is logged and skipped; order: `STATE`, `REWARD`, default, `SHOW` | see 3.3 |
| `Lethal` | who deals with a deadly hit: `SCENE`, `BOSS`, `LESSON`, else the hospital | core asks, others register |
| `SchoolTime` | the school's own clock | core |
| `Protection` | `bypass(..)` for our own block changes | core |
| `SagaTick` | `every(module, name, interval, task)`: spread out and timed | core runs it |
| `Bosses`, `BossId` | `register`, `start`, `running`, `near`, `abortAll` | bosses |
| `Subject`, `Skills` | ranks, XP, notes, factors, lessons, exams, party checks | mastery |
| `Rewards` | `give(player, "item:..*2")`, `deliver(player, stack)`, `problems(..)` | magic registers, core delivers and checks at server start |
| `Creative` | the one tab | everybody adds |
| `Travel` | menu travel, story travel, leave, hidden hop | core |
| `Npcs` | place, hide and look up people | story |
| `Dialogue`, `Objectives` | lines, choices, subtitles (also different ones per player), cards, prompts, objective lines | guide |
| `Fx` | all visual and sound effects, camera, sky, reflections | vfx |
| `SpellPalette` | the three colours of each spell (generated) | - |
| `BeamStruggle` | wand against wand | magic |
| `client.ClientSaga`, `client.Screens`, `client.SagaKeys`, `client.Ui` | synced copy, opening screens by name, keys, colours and shared sprites | core; guide draws the sprites |

If a builder needs a change in the api, they ask for it in `NOTES.md`; only the core owner edits these files.

### 3.3 Who fires what
| Event | Fired by |
|---|---|
| `STAGE_CHANGED`, `GOAL_DONE`, `POINTS_CHANGED`, `ANCHOR_REACHED`, `ENTERED`, `MAP_READY`, `ALLOW_DRINK` | core |
| `ALLOW_CAST` (use, bolt and ward), `SPELL_CAST`, `SPELL_HIT`, `SPELL_LEARNED`, `POTION_BREWED`, `WAND_CHOSEN`, `HOUSE_CHOSEN` | magic |
| `RANK_UP` | mastery |
| `BOSS_DEFEATED`, `BOSS_FAILED` | bosses |
| `NPC_TALK` | story |

`ALLOW_CAST` is the one gate for wands: story answers `DENY` in a camera scene, mastery answers `CONSUMED` and shoots its practice bolt, and lets real spells through in rounds that ask for them. Bosses limits bottles through `ALLOW_DRINK`.

Names for `HAPPENED` (generated; the check fails if a note or advancement waits for a name nobody fires):
<!-- gen:happened -->
`potion.fine` magic, `broom.fly.<type>` magic, `broom.dive` magic, `quidditch.finish` magic, `quidditch.win.<house>` magic, `quidditch.snitch` magic, `creature.seen.<id>` creatures, `creature.<id>.friend` creatures, `creature.<id>.fed` creatures, `sketch.<id>` creatures, `niffler.returned` creatures, `dementor.fled` magic, `ward.return` magic, `ward.perfect` magic, `fluffy.lulled` creatures, `willow.frozen` forest, `troll.club_lifted` bosses, `duel.friend` magic, `secret.<id>` magic, `passage.<id>` magic, `card.<n>` magic, `post.sent` magic, `wand.made` magic, `combo` magic, `beam.won` magic, `relic.<id>.destroyed` story, `relic.<id>.mended` magic, `common_room.<house>` castle, `drink.butterbeer` magic, `sidequest.<id>` story, `lesson.<subject>.<n>` mastery, `exam.<subject>.<rank>` mastery, `glass.whisper` story, `letter.signed` core, `forest.tunnel` forest, `forest.<id>` forest, `forest.hermit_page.<n>` forest, `menu.last_scene` guide, `dragon.egg_taken` bosses, `boss.wand_taken` bosses, `boss.chain_broken` bosses, `death_eater.stunned` bosses, `nagini.severed` bosses, `elder_wand.chosen` bosses, `cast.<spell>` mastery.
<!-- /gen:happened -->

### 3.4 Saving, threads, network, cost
- World data: one `SavedData` `hogwarts_saga:state` in the overworld's storage. Personal data: attachment `hogwarts_saga:player`, persistent, `copyOnDeath`. Both carry an integer `v`. Unknown stage id: fall back to the first stage of the saved chapter.
- Received rewards are a set of ids (`c4_dragon`, `c6_relics/cup`), never an ordinal, so stages may be added or cut between versions. Mark in the same tick as the delivery. Setting the stage back never pays twice, except with `/saga admin setstage <id> rewards`.
- `setStage` called inside `STAGE_CHANGED` waits until that event is over.
- All api calls are for the server thread. Client code uses `ClientSaga`.
- Payload ids are `hogwarts_saga:<module>/<name>`. Every serverbound payload is checked: range, rate, session, and what the player may do. The client never states a result ("I passed"), only an input.
- **Budget:** whole mod under 5 ms a tick on average on the 3-core server with two players, and well under the tick with eight (measured: 5.8 ms with eight in five stories, all over the map). Shares: bosses 1.5, creatures 1.2, magic 1.0 (Quidditch bots included), core 0.4, story 0.4, mastery 0.3, forest 0.1, vfx 0.1. Repeated work goes through `SagaTick.every`; `/saga admin perf` prints the average and the worst task per module. Measure HPWW alone first and write it down as the baseline.
- At most 40 of our creatures alive. Students and ambient spawns pause within 64 blocks of a fight (`Bosses.near`) or match. Anchor and marker checks every 10 ticks per player. No unbounded entity search: inside a box no larger than an arena, at most every 5 ticks.

### 3.5 Building
```
python tools/build.py --check magic      compile core/api + magic, validate its JSON. Safe to run in parallel
python tools/build.py --data-only        all resources, all modules, map lists and sizes
python tools/build.py --templates        every structure template through the game's own loader
python tools/build.py                    dist/hogwarts-saga-1.0.0.jar
python tools/design_data.py --check      this document and its data agree
```
Paths come from arguments, `SAGA_MC`, `SAGA_DEPS`, `SAGA_JDK` or `build/local.json`. javac sees Fabric's injected interfaces and all access wideners, because the script prepares a tweaked game jar; the "compile traps" 1 and 2 in research/craft.md no longer apply inside the build.
The build also refuses: `ALLOW_DEATH`, key registration and `clockManager()` outside core, use of another module's package, map templates that leave their chunk, doubled markers, and more than 8 MB of map.

## 4. Verified facts builders need

Long lists stay in research: FH signatures in `four-houses.md` (appendix), HPWW fixes in `hpww-port.md`, 26.x renames, rendering, HUD, sound and post effects in `craft.md`.

### 4.1 Corrections to the research files
1. **Structure templates use palette keys `id` and `properties`, lower case.** `Name`/`Properties` load without any error, **as air**. Checked with `NbtUtils.readBlockState`. Use `tools/nbt.py` to write and `--templates` to verify; the old generator, checker and text are fixed.
2. `minecraft:chain` is now `minecraft:iron_chain`; there are copper chains too.
3. An unknown biome in a flat generator is only one log line ("defaulting to plains"), not an error. Lint must check it.
4. `Inventory.placeItemBackInInventory` and `ServerPlayer.drop` take a third argument, `net.minecraft.util.Prediction` (`SERVER_ONLY` for our use).
5. Whether `Spell.cooldownTicks()` follows a scaled `stats()`: it does not, it reads the field. Scale cooldown separately.
6. FH's broom item never leaves the inventory while you ride: `BroomItem.use` only creates the entity, and dismounting only discards it. Never give a broom back.
7. `StructureTemplateManager.get` keeps every template in memory until `remove(id)` or a reload, and `placeInWorld` cannot be paused. See 5.6.
8. The advancement tab shows title **and description** up to two steps ahead of what is done.

### 4.2 26.3 formats that the real loader accepted
`design/reference/data` holds the dimension, its type, clock, two timelines with their tag, the biomes and two damage types. They were loaded with the game's registry loader together with all advancements and all recipes of this document. Core copies them as they are.

| Thing | Form |
|---|---|
| Dimension | `minecraft:flat`: 1 bedrock, 63 deepslate, 60 stone, 3 dirt, 1 grass = top grass y 63 |
| Clock | `world_clock/school.json` is `{}`; copies of vanilla's day and moon timelines with `"clock": "hogwarts_saga:school"`; tag `timeline/in_hogwarts`; the dimension type names both |
| Advancement | `display.icon` `{"id":..}`, root `background` `minecraft:gui/advancements/backgrounds/stone`, criteria `{"trigger":"minecraft:impossible"}`, `requirements` one list per criterion |
| Recipe | `minecraft:crafting_shaped` with plain string keys, `result` `{"id","count"}`. See `design/recipes.json` |
| Beds | dimension type sets `can_set_spawn: never`, so a nap at school never moves your home. `ServerLevel.tick` moves the **dimension's own** default clock after sleep, so with our clock the overworld keeps its time |

### 4.3 Signatures used across modules (checked with javap)
```java
new SavedDataType<>(Identifier, Supplier<T>, Codec<T>, DataFixTypes)          // server.getDataStorage().computeIfAbsent(type)
AttachmentRegistry.create(id, b -> b.persistent(codec).copyOnDeath().initializer(..).syncWith(streamCodec, predicate))
player.level()                      // ServerLevel;  level.dimension() == Saga.HOGWARTS
player.teleportTo(ServerLevel, x, y, z, Set<Relative>, yaw, pitch, boolean)
player.addPostEffect(id) / removePostEffect(id)      // vanilla full-screen effects, per player
server.getStructureTemplateManager()
server.getCommands().performPrefixedCommand(source, "...")
ServerLivingEntityEvents.ALLOW_DAMAGE / AFTER_DAMAGE / ALLOW_DEATH / AFTER_DEATH;  ServerPlayerEvents.JOIN / LEAVE / COPY_FROM / AFTER_RESPAWN
EntityType.Builder.of(..).build(ResourceKey);  new Item.Properties().setId(ResourceKey)
FabricCreativeModeTab.builder().title(..).icon(..).displayItems((params, out) -> ..)
CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) -> ..);  Commands.hasPermission(Commands.LEVEL_GAMEMASTERS)
com.geckolib: GeoEntityRenderer, GeoItemRenderer, GeoBlockRenderer, DefaultedEntityGeoModel, GeoItem
```

### 4.4 FH hooks: one owner, module magic
`research/samples/java/MagicHooks.java` compiles against the real jars and the api. `Mixins.java` beside it has the flight model. They are starting points: the table below is newer (the sample still puts FH's spell keys on V and N, and does not wrap `ejectPassengers`). **No other module mixes into** FH's spell, wand, broom, projectile, cauldron, hat, ceremony or key classes; guide may replace `OpenDialogPayload`'s screen, creatures may hook `HippogriffEntity`'s trust, core touches nothing in FH.

First milestone of magic, before any new spell: a jar with only these hooks, started once on a client and once on a dedicated server.

| Need | FH place (names checked) | How | Gives |
|---|---|---|---|
| gate and context for casting | `MagicManager.castSelected(ServerPlayer)` | `@WrapMethod`: spell id from `selectedSpell()`, else the first known one, as FH does; ask `ALLOW_CAST`; sneaking on foot = ward | `ALLOW_CAST`, caster context |
| cooldown by rank | the one `Spell.cooldownTicks()` call there | `@ModifyExpressionValue`, floor x0.45 with Sharp Wit | - |
| successful cast | `QuestService.onCast` | `@Inject` HEAD | `SPELL_CAST` |
| hit, and stats by rank | `SpellProjectileEntity.onHit`, `onHitEntity`; `Spell.stats()` | wrap; scale the returned copy | `SPELL_HIT` |
| learned | `MagicManager.learn` | RETURN, only when true | `SPELL_LEARNED` |
| new spells on wands | `WandData.reload`, `resetToDefaults` | TAIL | - |
| wand chosen | private `WandCeremony.finish(ServerPlayer, WizardEntity, String)` | TAIL | `WAND_CHOSEN` |
| 4 questions instead of 7 | our own ceremony in `CeremonyRegistry` with `count` 4, set on Ollivander's role; for the hat `questionsPerSort` in FH's sorting config, else a mixin on `SortingSessions` | data first | - |
| house chosen | `HouseManager.set(ServerPlayer, House)` | TAIL | `HOUSE_CHOSEN` |
| brewed, strikes, fourth bottle | private `CauldronService.finish(ServerPlayer, Session)` HEAD, `turn`, `CauldronBlock.useItemOn` | inject; quality is a component on the bottle | `POTION_BREWED` |
| Patronus length, radius, animal | `PatronusEntity`: the numbers are compile-time constants, so change them where they are used; `setup(player, animal)` | `@ModifyConstant` in `tick`; our own renderer for our animals | `dementor.fled` |
| Protego: friend cover, HPWW trails | `ProtegoSpell`, `ActiveSpells` | magic notes the exact place before building | `ward.return` |
| broom flight, crash, server check | `BroomEntity.fly`, `applyCrash`, and `ejectPassengers` in `serverValidateAndEffects` | see 11.1 | `broom.*` |
| FH's own particles | `SpellProjectileEntity.trail`, `BroomEntity.trailParticle`, bursts in the 13 spell classes | off while vfx is installed | - |
| keys and wheel | `ModKeys` constructor calls 0 and 1, `openMenuOnFreshPress` | unbound; our book | - |

- Changes to FH's `MAGIC` attachment inside `Spell.cast` are lost. Do them on `SPELL_CAST`.
- `MagicData.selected` is an index: register our spells in the order of `design/spells.json`, only ever append.
- Bosses carry the entity tag `saga_boss`; then control spells only stagger them.
- New potions: build a `PotionRecipe`, put **our own** item under its id into the private map `PotionRecipes.ITEMS`, and append the recipe to `builtIn` and `recipes`, all by accessor, on both sides. `reload` and `applySynced` rebuild from `builtIn`, so they survive `/reload` (read in the code, not run).
- Annotation targets are strings that javac does not check. The names above exist; that they apply is unproven.

## 5. World

### 5.1 Anchors
In `Anchors.java`; checked against the contract by script. Added by this document: diagon 0 12 220, transfiguration 55 81 20, greenhouse -85 81 60, hospital 0 91 10, kitchens 40 71 -10, owlery -95 111 20, willow -135 64 -100 (standing point; the trunk is at -150 -120, which keeps its 13-block reach off the castle). Same-floor rooms do not overlap at the given radii.

### 5.2 Markers (generated)
Map modules put exact spots into their `saga_map/<module>.json` under `"markers"`. All names below must exist; `lint.py` fails if one is missing. Coordinates are proposals: the builder may move them within the same room and storey. A marker is a feet position unless it says otherwise.
<!-- gen:markers -->
| Marker | Owner | Near | What |
|---|---|---|---|
| story.arrival | castle | 0 81 110 | where travel puts new arrivals |
| story.train_stop | grounds | 90 64 330 | village platform, where the train ride ends |
| story.hagrid_platform | grounds | 94 64 330 | Hagrid with a lantern |
| story.toad | grounds | 100 63 334 | gap under the train, reachable |
| story.wand_counter | grounds | 0 12 212 | Ollivander's counter in Diagon Alley, 3x3 clear in front, shelves that can fall |
| path.crossing | grounds | lake jetty to boathouse | 12 to 20 points for the guided boat, 45 s at 0.25 blocks a tick |
| story.boathouse | grounds | 60 64 130 | where the boat lands; dark basin 5x5 and 3 deep beside it; bench for c7_truce; stairs lead up to the castle |
| story.hat | castle | 40 82 -24 | Sorting Hat stool on the dais |
| story.goblet | castle | 40 82 -22 | goblet pedestal |
| story.decree | castle | 40 82 8 | board beside the Great Hall door |
| story.crane_desk | castle | -45 91 13 | Defence teacher's desk |
| story.common.gryffindor | castle | 70 111 -60 | fireside seat |
| story.common.hufflepuff | castle | 70 71 0 | fireside seat |
| story.common.ravenclaw | castle | -70 111 -60 | fireside seat |
| story.common.slytherin | castle | -70 66 0 | fireside seat |
| story.troll_trail | castle | 0 81 50 to -40 71 -40 | 5 points with breakable doors and claw marks |
| story.ottilie_undercroft | castle | -40 71 -52 | behind bars or barrels, visible from the arena |
| story.writing | castle | 45 91 28 | wall 5 wide; three inspect points 1 to 3 blocks apart |
| story.clue_page | castle | 52 91 48 | hidden shelf gap in the library |
| story.clue_spiders | grounds | -150 64 72 | line of 4 points leaving Hagrid's hut |
| story.clue_ghost | castle | 20 81 -44 | ruined bathroom, ground floor, by the window |
| story.taps | castle | 20 82 -48 | four sinks in a row, 1 point each |
| story.pipe_top | castle | 20 81 -50 | hole that opens |
| story.pipe_bottom | castle | 20 31 -18 | landing on sand, water or slime |
| story.snake_hall | castle | 18 30 -18 to 0 30 -18 | 4 points, stone snakes either side |
| story.diary | castle | 6 30 -19 | last step before the arena doors |
| story.hospital_bed | castle | 0 91 6 | bed with standing space on both sides |
| story.street_lamps | grounds | 60 67 300 to -45 67 300 | 10 lamps, light goes out one by one |
| story.broomsticks_door | grounds | 0 64 292 | door of the Three Broomsticks |
| story.filch_office | castle | 0 81 -20 | 9x9 room, ground floor, two doors, drawer block |
| path.filch | castle | round that office | loop of 6 to 10 points |
| story.forest_tracks | forest | -170 64 40 to -260 64 0 | 8 points |
| story.hippogriff | grounds | -150 64 48 | where the hippogriff waits |
| story.clearing_landing | forest | -260 64 0 | 9x9 clear of trees up to y 110 |
| story.willow_trunk | forest | -150 64 -120 | centre of the trunk |
| story.willow_knot | forest | -147 65 -117 | the knot, visible and pressable |
| story.tunnel_a | forest | -150 60 -120 | squeeze point at the willow end |
| story.tunnel_b | grounds | 150 58 262 | squeeze point at the shack end |
| story.shack_room | grounds | 150 70 270 | upstairs room, at least 9x9 |
| story.shore_patients | grounds | 165 64 146 | three spots: the free lamp holder, the bound one, Buckbeak |
| secret.prefects_bath | castle | Odd Stair, fifth floor | bath with water 3 deep; the egg can be opened here too |
| story.hostages | grounds | 200 44 150 | two spots on the lake floor, lake at least 18 deep here |
| path.maze | grounds | on the pitch | entry, 3 encounter rooms, cup. Hedges are display and blocks placed for the scene and removed after it |
| story.cup | grounds | 230 64 -40 | cup pedestal inside the maze |
| story.gargoyle | castle | 0 101 -58 | seventh floor, foot of the spiral stair that turns up to the headmaster's office |
| story.blank_wall | castle | -20 101 -56 | seventh floor corridor 12 long in front of a wall 5 wide |
| story.vision | castle | -45 71 -52 | corridor for the c5 vision fight, 5 wide, 20 long |
| story.tower_curtain | castle | 86 141 -4 | hiding place with a view of the parapet |
| story.parapet | castle | 94 141 0 | Dumbledore's last place; drop outside |
| story.pensieve | castle | 6 121 -74 | pensieve stand |
| story.portrait | castle | 0 124 -79 | wall for a 2x3 portrait |
| story.relic_locket | forest | -330 64 -60 | webbed hollow heart, outside Aragog's clearing |
| story.relic_cup | grounds | 45 58 312 | vault under the Gringotts counter |
| story.relic_diadem | castle | -20 101 -84 | hidden-things side of the Room |
| story.bell | castle | 0 85 38 | bell in a free-standing arch, north side of the courtyard, on the axis of the castle doors; pressable |
| story.gate_bridge | castle | 0 81 100 | centre of the bridge gate, 9 wide |
| story.gate_west | castle | -60 81 90 | centre of the west lawn gate, 9 wide |
| story.defences | castle | courtyard | 9 points in Subject order |
| story.waves | grounds | 0 64 160, -110 64 130 | spawn points outside the two gates |
| story.kings_cross | grounds | 90 12 330 | white platform room, sealed, 31x15x9, bench and a second platform across the rails |
| story.memorial | castle | 22 81 60 | east cloister; the stone appears in c7_dawn |
| boss.troll | castle | -40 71 -44 | undercroft 21x21x9, 4 pillars, 3 chandelier marks |
| boss.troll.chandelier | castle | in the undercroft | 3 points, hanging 6 above the floor |
| boss.basilisk | castle | 0 30 -20 | centre of the hall, radius 28 |
| boss.basilisk.pool | castle | in the hall | 4 dark basins 5x5, water one deep over black floor: Fx.reflect draws here |
| boss.basilisk.pipe | castle | round the hall | 6 pipe mouths, 5 wide |
| boss.dementors | grounds | 165 64 140 | shore, flat radius 20 |
| boss.dragon | grounds | 330 64 200 | arena centre, 8 rocks 4 wide and 4 high as cover |
| boss.dragon.nest | grounds | 330 64 178 | egg |
| boss.voldemort_return | grounds | -250 64 260 | between the graves, radius 20 |
| boss.voldemort_return.cup | grounds | -262 64 272 | where the cup lies |
| boss.nagini | grounds | 150 64 270 | shack ground floor |
| boss.nagini.hole | grounds | in the shack | 4 to 6 points, 2 wide and 2 high |
| boss.voldemort_final | castle | 0 81 60 | courtyard centre, radial paving 41 wide, flat, radius 25; two fountains at story.fountain |
| lesson.charms.board | castle | -45 83 13 | centre of the 5x4 point plane; pupil stands 6 south |
| lesson.charms.floor | castle | -45 81 20 | centre of 15x15 clear floor |
| lesson.defence.wardrobe | castle | -45 91 13 | wardrobe |
| lesson.defence.floor | castle | -45 91 20 | centre of 15x15 clear floor |
| lesson.potions.cauldrons | castle | -40 71 -30 | 4 FH cauldrons, 3 apart |
| lesson.potions.shelves | castle | -48 72 -30 | 6 labelled shelf spots |
| lesson.transfiguration.stand | castle | 55 82 14 | centre of the 3x3 pattern stand |
| lesson.transfiguration.floor | castle | 55 81 20 | centre of 15x15 clear floor |
| lesson.herbology.start | castle | -85 81 70 | south end of an 11x24 greenhouse |
| lesson.herbology.pods | castle | in the greenhouse | 8 points |
| lesson.astronomy.orrery | castle | 90 141 0 | orrery 7x7 |
| lesson.duelling.strip | castle | 40 81 -10 | two ends of a 3x15 strip |
| lesson.duelling.strip2 | castle | -20 101 -70 | the same in the Room of Requirement |
| lesson.creatures.pen | grounds | -158 64 60 | 13x13 fenced pen |
| path.flying.rings | grounds | round the pitch | 14 points for lesson rings |
| path.flying.circuit | castle | round the towers | 14 gates, one under the bridge |
| exam.late_corridor | castle | charms wing | 6 points |
| exam.night_patrol | castle | ground floor to Filch | 6 points, 60 blocks |
| exam.gallery | castle | third floor | 5 broken things |
| exam.forest_gathering | forest | edge | 8 plant spots, 4 used |
| exam.tracks | forest | edge | 10 points over 80 blocks |
| exam.circle | forest | -230 64 -90 | centaur stone circle |
| exam.sky_gates | forest | above the canopy | 10 gates |
| quidditch.centre | grounds | 230 65 0 | crate spot |
| quidditch.hoops_north | grounds | 230 73 -46 | 3 hoops, 3 inner radius, heights 7, 10, 7 |
| quidditch.hoops_south | grounds | 230 73 46 | the same |
| quidditch.stands | grounds | round the pitch | 12 seats points for spectators |
| hogsmeade.ollivander | grounds | 20 64 300 | FH wand shop NPC spot: Ollivander's village branch |
| hogsmeade.broomsticks | grounds | 0 64 286 | bar counter |
| hogsmeade.honeydukes | grounds | 18 64 314 | counter |
| hogsmeade.zonko | grounds | -12 64 314 | counter |
| hogsmeade.gladrags | grounds | 44 64 314 | counter |
| hogsmeade.post | grounds | -34 64 286 | owl post counter |
| hogsmeade.brooms | grounds | 62 64 300 | Mirabel |
| hogsmeade.scrolls | grounds | 36 64 286 | Barnaby |
| hogsmeade.gringotts | grounds | 45 64 314 | exchange counter |
| passage.witch.a | castle | third floor | behind the one-eyed witch |
| passage.witch.b | grounds | Honeydukes cellar | trapdoor |
| passage.mirror.a | castle | Odd Stair, fourth floor | behind the mirror |
| passage.mirror.b | grounds | cave-in nook | treasure nook |
| passage.gregory.a | castle | east wing | behind the statue |
| passage.gregory.b | castle | outer east wall | postern |
| scroll.colloportus | castle | 60 91 30 | lectern with the scroll |
| scroll.muffliato | castle | -30 71 -10 | half-burnt note |
| scroll.diffindo | castle | 14 30 -14 | satchel of a lost pupil |
| safe.castle | castle | 0 91 10 | hospital wing bed: return point after death in the castle |
| safe.grounds | grounds | -140 64 60 | Hagrid's fire: return point after death outside |
| story.brick_wall | grounds | 0 12 236 | yard with the wall of bricks; a 5x5 part opens (block displays) |
| story.pillar | grounds | 86 12 222 | brick pillar you run through; fades to story.train |
| story.train | grounds | 80 12 208 | carriage set 7x40, sealed, 4 compartments, scrolling windows, one is the late mirror |
| story.troll_door | castle | 40 81 8 | Great Hall doors that burst open |
| view.headland | grounds | 84 64 150 | lake point where a cliff stops hiding the castle; the boat slows for 6 s |
| view.reveal_end | grounds | 70 64 138 | end of the slow part |
| story.trophy_shield | castle | third floor | shield with the name Corvin Thale |
| story.thale_stone | grounds | -240 64 252 | gravestone, the same name |
| story.braziers | grounds | 40 64 300 to -30 64 300 | 4 braziers on the street |
| story.far_shore | grounds | 205 64 172 | flat ledge opposite boss.dementors, line of sight over water |
| story.ball_floor | castle | 40 81 -8 | 11x11 dance floor when the tables are away |
| story.pink_office | castle | -58 91 20 | Umbridge's office behind the Defence classroom; confiscated brooms |
| story.cabinet | castle | -30 101 -84 | the vanishing cabinet |
| story.tower_landings | castle | 90 111 0 to 90 131 0 | three landings, 7 wide |
| story.tower_foot | castle | 90 81 26 | lawn below the tower, room for 14 people in a ring |
| story.white_tomb | grounds | 110 65 150 | white tomb on the shore, appears after c5_tower |
| story.doe_path | forest | -195 64 20 to -300 64 40 | 12 points |
| story.still_pool | forest | -300 64 40 | pool 7x7, 4 deep, ice, Sword at the bottom |
| story.memory | grounds | 140 12 330 | sealed stage 21x21 for memories, dressed per scene |
| story.fountain | castle | -14 81 60, 14 81 60 | two courtyard fountains |
| story.goodbye | castle | 40 81 -20 to 0 81 90 | 4 people and the side door |
| story.stone_walk | forest | -200 64 0 to -250 64 0 | 60 blocks of quiet path |
| story.crane_kneel | forest | -258 64 2 | where the two lie and he kneels |
| story.umbridge_run | grounds | 0 64 128 to -190 64 60 | 8 points across the lawn to the forest edge |
| door.gryffindor | castle | 62 101 -52 | portrait hole, seventh floor, stair up to the common room |
| door.ravenclaw | castle | -62 101 -52 | eagle knocker, seventh floor, stair up |
| door.hufflepuff | castle | 62 71 -4 | barrels beside the kitchens |
| door.slytherin | castle | -62 66 4 | damp wall |
| dorm.gryffindor | castle | above the common room | beds with name plates, trunks |
| dorm.hufflepuff | castle | beside the common room | the same |
| dorm.ravenclaw | castle | above the common room | the same |
| dorm.slytherin | castle | beside the common room | the same |
| path.carriage | grounds | station to castle gate | 20 points for the horseless carriages |
| path.odd_stair | castle | the moving stair | its four landings: second, fourth, fifth, sixth floor |
<!-- /gen:markers -->
Also needed: `secret.<id>` for each row of section 13, `npc.<id>.<n>` for standing spots of teachers, students and villagers, `npc.student.<route>` for timetables, `lamp.<n>` along paths for story light changes.

**Hidden sets** (Diagon Alley, train, white station, memory stage) lie in the solid stone below y 40, sealed, with their own light and biome box. Nothing of the story may hang in the sky where a broom can find it.

### 5.3 Castle

**Storeys.** The contract fixes the heights of the rooms, so the names follow them:
| Say | y | What is there |
|---|---|---|
| dungeon | 66 to 71 | Potions, kitchens, Slytherin, Hufflepuff |
| ground floor | 81 | halls, Charms, Transfiguration, Filch, the ruined bathroom |
| first floor | 91 | Defence, hospital, library |
| third floor | 96 | a low storey (4 high) over parts of the first: gallery, trophy room, the locked corridor |
| seventh floor | 101 | Room of Requirement, gargoyle, portrait hole, eagle knocker |
| tower rooms | 111 and up | Gryffindor and Ravenclaw, headmaster 121, Astronomy 141 |

Where are the others? A brass sign on the main stair says: *Second, fourth, fifth and sixth floor: please wait.* They hang on the **Odd Stair**, one separate stairwell that really moves and stops at each in turn. Only secrets are there, never a required step. The check compares every floor word in an objective with the height of its target.

**Outline** (generated, binding). The outline is what players remember.
<!-- gen:massing -->
| Part | Centre x z | Footprint | Wall top y | Tip y | Roof |
|---|---|---|---|---|---|
| Great Hall | 40 -10 | 28x44 | 100 | 112 | gable 2:1, six thin pinnacles |
| Clock tower | 0 24 | 13 | 120 | 138 | pyramid, copper cap, clock faces south |
| Headmaster's tower | 0 -70 | r17 | 134 | 158 | cone, three corbelled side turrets |
| Gryffindor Tower | 70 -60 | r19 | 128 | 150 | cone, one turret with an outside stair |
| Ravenclaw Tower | -70 -60 | r17 | 134 | 154 | slim cone, tall lancets |
| Owlery | -95 20 | 11 | 122 | 132 | open sides, pointed hat |
| Astronomy Tower | 90 0 | r19 | 141 | 168 | flat parapet, open iron crown to the tip, violet lamp |
| Library wing | 45 40 | 26x30 | 104 | 116 | hipped, dormers |
| West wing | -45 20 | 24x34 | 104 | 114 | gable, chimneys |
<!-- /gen:massing -->
One highest point; tips at least 4 apart; upper storeys corbelled out 1 to 2; 6 to 10 small turrets and bridges at different heights; from the south at least 4 depth planes. **First delivery of castle:** front, side and three-quarter silhouettes as solid black PNGs. The lead approves them before any detail.

**Surfaces by rule, not by percentage.** Shared generator functions `wall`, `tower`, `roof`, `window` in `modules/castle/gen/kit.py`; grounds copies the file for bridge and station.
| Part | Rule |
|---|---|
| Base, 4 high | deepslate tiles and cobblestone, mossy in shade and near water |
| Middle | quiet stone brick fields of at least 5 x 5; andesite in clusters of 3 to 9 at corners |
| Top, 6 high | lighter: polished andesite, a little calcite |
| Lines and caps | tuff bricks only as string courses and on buttresses, one buttress every 7 |
| Age | cracked bricks only below windows and at joins, never scattered |
| Roofs, 2:1 | from ridge to eave deepslate tiles, blackstone, dark prismarine, so it reads as blue slate; stairs and slabs on every edge |
| The one strong accent | oxidised copper: finials, gutters, clock cap |
| Windows | lancets 1 to 3 wide, recessed; at night 60% lit in amber, never all, never none |
| Wood | dark oak and spruce, beams every 5 |
| Light | floating candles, lanterns; soul lanterns only in the dungeon. Nowhere below light 8 on a required route, except where the story wants dark |

**Finding the way.** Each wing has a pattern and a sign, not only a colour: a border one wide along both walls, and a plaque at every junction. Charms saffron, feather; Defence rust, shield; Transfiguration teal, cube; Potions violet, flask; Astronomy indigo, star; Hospital white, cross-stitch; Library brown, key. Full-width carpets in two house colours only near common rooms. Corridors at least 4 wide and 4 high.

**Rooms**
| Room | Shape and height | Light | Blocks, accent | Only here | Moves |
|---|---|---|---|---|---|
| Entrance hall | between courtyard and Great Hall; both stairs and the dungeon door seen without turning | tall windows south | stone, smooth stone chequer | four hourglasses: rubies, sapphires, emeralds, yellow diamonds, as high as the points | gems fall |
| Great Hall | 24 x 40, 18 high, hammer-beam trusses every 5, four tables | about 120 candles between y 88 and 94, denser over the tables; dais window 9 wide | dark oak, house runners | the open sky (below) | candles bob 0.1, plates fill |
| Gryffindor | round, 17, two levels | hearth, low sun | red, dark oak | a lion rug that turns its head | fire |
| Hufflepuff | low barrel vault, round doors | honey lamps | copper, plants | barrels to drum on | vines sway |
| Ravenclaw | dome 14 high, tall arches | sky on three sides | blue, pale stone | star ceiling, eagle with 12 riddles | stars |
| Slytherin | long and low | green glass wall to the lake | dark prismarine ribs | squid shadow behind the glass | fish |
| Library | well of 3 storeys, aisles 1 wide, ladders | desk lamps | spruce, brown leather | chained dark vault | books reshelve |
| Headmaster | three round tiers | instruments, moon | silver, plum | phoenix perch | instruments whirr |
| Charms | steps like a small theatre | saffron windows | spruce | cushions on the ceiling | feathers |
| Defence | long, dark, high beams | one shaft | dark oak, rust | small dragon skeleton | the wardrobe shakes |
| Potions | vault, wet | coloured bottles only | deepslate | wall of 200 jars | steam, drips |
| Transfiguration | strict square, cat on the desk | even, cool | polished andesite, teal | cages of half-changed things | one goblet has a tail |
| Hospital | long, tall cold windows | white curtains | calcite, birch | screens | curtains |
| Seventh floor, Room | 21 x 21, becomes a duelling hall or a cathedral of lost things | lanterns | plain, then everything | the door itself | - |
| Chamber | nave 25 high, paired serpent columns, black water at both sides | one green shaft | prismarine, deepslate | a face 20 high at the end (`boss.basilisk.statue`) whose mouth opens | ripples |

**The ceiling of the Great Hall** is the real sky. Our block `enchanted_ceiling` is a roof tile whose model has outward and upward faces only. Terrain pipelines cull back faces (checked: default on, and the terrain pipelines do not turn it off), so from inside you should look through it, and from outside see a roof. Rain stops at it because it has collision. Moods, storm, dark mark and the last dawn then come for free. vfx adds candles and snowflakes that vanish 4 above the tables. **Test a 5 x 5 sample first**, with light, rain and Iris shadows. Fallback: two scrolling layers drawn by vfx that follow the mood.

**Living there.** Each common room has a door ritual (new password each chapter from a Fat Lady who refuses after midnight; 12 original riddles; a barrel rhythm, vinegar if wrong; a wall that wants to hear its word), a dormitory with a bed that bears your name, a `school_trunk`, a noticeboard with side quests. After sorting you pick owl, cat or toad. Umbridge's pink office (`story.pink_office`) hides behind Defence.

**Movers**, client side, animated within 24 blocks, at most 12 animated block entities at once, no server ticks: about 40 portraits in 3 sizes (24 original paintings, 2 to 4 frames; heads follow you, some leave the frame, all sleep at night), armour that turns its helmet once, owls over the courtyard, hourglass gems, dust in light shafts, banners.

### 5.4 Land, grounds and Hogsmeade
**Land** (owner grounds). No flat horizon and no square plateau.
- South and east side of the plateau: cliffs in 3 stepped shelves, stone, andesite and tuff, grass and moss on the ledges, 3 waterfalls. West side a gentle lawn. No straight edge longer than 12.
- Rolling ground of 1 to 6 blocks outside paths and anchor circles, from a fixed noise seed. Lake shore irregular, with reeds, gravel, boulders and two headlands; 18 deep in the middle.
- A ring of hills 40 to 90 high just outside the playable area: a hollow shell 3 thick, few block types. Measure its size first. If it does not fit into the 8 MB, use a coarser shell. A soft wind turns brooms back.
- vfx owns an **impostor**: a low dark castle shape with lit window dots, drawn beyond the loaded chunks and fading out as real ones load. It serves the lake, Hogsmeade, the pitch and the forest edge. Without it a server at 10 chunks shows only 160 blocks: from the headland that is the front of the castle, not the rear towers.

**The reveal** is designed as a shot, then the route is laid: a cliff hides the castle until `view.headland`; the boat drops to half speed for 6 s, the camera looks up, warm glints of the windows lie on the water. Minimum supported view distance: 10 chunks. Test at 10.

**Hogsmeade** (biome `village`, snow all year). House kit: stone below, upper floor jettied out by 1 over the street, roof 2:1 to 3:1 with a ridge that sags or shifts by one block, chimneys crooked by one, 7 to 11 wide, no two neighbours with the same ridge. Street along z 300, 7 wide, slightly curved, rising 3 towards the inn. One giant sign per shop, readable from 20 blocks: quill, sweet jar, top hat, teapot, three broomsticks. All brown, so that Honeydukes (pink and mint) and Zonko's (orange and violet, Fred and George behind the counter) stand out. Smoke from lit chimneys.
FH's four shops are 13 wide and 11 to 12 deep and face west; **turn them** (`Rotation.CLOCKWISE_90` or the reverse), keep the inside, give them our fronts and roofs, replace the jigsaw. Their item displays are entities: place once. Do not reuse FH's shopkeepers' ids for ours. Real interiors: Three Broomsticks, Honeydukes, Zonko's, Gladrags, Ollivander's branch, post office, plus FH's broom shop, scroll shop and Gringotts. Others have a lit window and a closed sign. Streets go dark one by one in chapter 6 (section 6.6).

**Diagon Alley** (sealed, 60 x 30, painted sky, leaning fronts): the folding brick wall, Ollivander, a Gringotts front with FH's goblin and exchange, one shop with owls and brooms in the window, the twin of the vanishing cabinet. Later a travel target.

**Between the places.** Something to look at every 40 to 60 blocks of path. Horseless carriages run from gate to station, except during the siege: a slow ride, free travel without a broom. Breath and hoof prints, nothing else, until c5_tower or Creatures Adept; after that the thestrals are simply there, per player (hide the tracked entity from the others). The white tomb stands on the shore after chapter 5.

### 5.5 Forest and willow
Three rings as in world-story.md section 5, each with its own biome: `forest_edge` (x > -190; fog 24 to 150, warm green, falling leaves), `forest_middle` (fog 10 to 80, blue-green), `forest_deep` (x < -280; fog 3 to 38, almost no colour, pale spores). Painted in 32-block boxes. Fog under Iris is untested: look at it early.
**Trees:** 12 hand-made templates in 3 classes: understory 8 to 12 high, canopy 22 to 28, giants 34 to 42 with buttress roots 7 to 11 wide, leaning a little, bare below y 80. Canopy underside at y 82, closed to 85% in the middle ring, with 6 planned shafts of light over places to find. Dark oak, spruce, pale oak, mangrove roots; ferns, moss, rooted dirt, podzol.
**Reading the forest:** the safe path has a pale mushroom every 7 to 10 blocks. Every place has its own light: centaur circle cold blue, unicorn glade silver, hollow sickly green, car yellow headlights.
**Willow** (forest owns entity, attacks, knot): GeckoLib model, 14 tall, 9 branches. Slam 20 ticks of warning, sweep 18, root tremble 24; damage 3, knock 1.4, reach 13. A slammed branch stays down 40 ticks: run in along it. The knot freezes it 400 ticks; a spell at the knot works from 10 blocks with Herbology or Charms Adept. It swats brooms without hurting. It never breaks blocks.
**Tunnel:** 45 blocks at the willow end, a squeeze point, `Travel.hop` to `story.tunnel_b`, 40 blocks to the shack. A straight tunnel would cut through the Chamber.

### 5.6 Placing, protecting, dying, time

**Placing** (`core/world/MapPlacer`). Vanilla places a template in one uninterruptible call and caches it for good, so we do it ourselves:
1. Generators cut the map into templates that stay inside one chunk column and are at most 48 high (the build checks it). Leave air out where the flat world already has air.
2. A worker thread reads and parses the next few files with our own reader. If vanilla's manager is used anywhere, call `remove(id)` straight after.
3. The server thread walks our block array with a cursor, looks at `System.nanoTime()` every 256 blocks and stops at 25 ms per tick. The cursor (template, block) is saved.
4. A small moving window of chunks is held with `ServerChunkCache.addTicketAndLoadWithRadius` and released behind it.
5. Block entities and entities come last in a column, after a saved "done" mark, so that a restart never doubles them. Then biomes, then `MAP_READY`.
6. Order: Diagon Alley, train, station, lake, castle front, Great Hall, then the rest. The first two scenes happen in sealed sets, so they hide most of the building. The boat waits, with Hagrid talking, if the castle is not there yet.

**First milestone:** one dense castle column and one full chunk window on a 3-core, 4 GB server, with times written down, before castle builds detail. On a fast desktop the review measured 108 ms to unpack and parse one dense 48^3 template and 5.6 MB of heap for it; nothing is known yet about the small server. A map version number lets later updates place new templates without touching players' chests.

**Protection** (`core/world/Protection`), for players without operator rights, in our dimension only:
| Against | Hook |
|---|---|
| breaking | `PlayerBlockBreakEvents.BEFORE` |
| placing, wrong use | `UseBlockCallback`: a block in `#hogwarts_saga:usable` keeps its own use, the item in hand is not placed |
| buckets, flint, fire charges | `UseItemCallback` |
| frames, stands, displays | `AttackEntityCallback`, `UseEntityCallback` |
| explosions | mixin on private `ServerExplosion.interactWithBlocks`: empty list |
| fire, trampling | mixins on `FireBlock.tick`, `FarmlandBlock.fallOn` |
| mobs | a check limited to our level, never the game rule |

Do not use `ServerLevel.mayInteract`: vanilla also asks it before doors, levers and chests. Our own changes run inside `Protection.bypass(..)`. `/saga admin selftest` tries each action. FH's zones handle spells and spawns. Own building is possible on one plot at Hagrid's (20 x 20).

**Dying in Hogwarts.** Core has the only `ALLOW_DEATH` listener for players and asks `Lethal`: scene, boss, lesson. If nobody answers: health to half, effects cleared, wake at `safe.castle` or `safe.grounds`. No drops, no lost XP, no game rule. This also catches `genericKill` from FH's duel, which does call `hurtServer` (checked).

**Time and weather of the story.** The dimension has its own clock. Story sets `Stage.time` with a fade that runs the clock forward, holds it during scenes, and lets it run in free play. The mood (section 14) colours sky and fog per client and never touches the clock.

Hunger does not fall below 6 in Hogwarts. Mobs of other mods do not spawn there: the biomes have no natural spawns.

## 6. Story

### 6.1 What is really going on (for writers)

**The frame, binding.** This is a retelling. The players stand where the famous three once stood. Voldemort never chose a baby, nobody has a scar, and Harry, Ron and Hermione do not exist here; no line hints at them. Everybody else is in the job a fan expects. The year is never named.

**The secret.** Voldemort hid seven pieces of his soul. Six are the known ones. The seventh he put as a boy of eleven into half a mirror, whose other half he had given to his only friend, and then betrayed him. A piece grows by being trusted. His servant **Professor Crane**, really **Corvin Thale**, eleven years "dead", gives the halves to the two newcomers. So the voice always knows where they are, and it learns what they say.

| Piece | Where | Destroyed by | Stage | The mirror |
|---|---|---|---|---|
| diary | Chamber | you, with the fang | c2_basilisk | first crack |
| ring | - | Dumbledore, alone; it costs him his hand | before c5_decree | second crack, by itself, unexplained |
| locket, cup, diadem | hollow, vault, hidden things | you | c6_relics | third to fifth |
| Nagini | shack | you, with the Sword | c6_nagini | sixth |
| mirror | your pocket | you, by giving something up | c7_forest | breaks |

The six cracks draw the dark mark, one stroke short: a sharp player sees it coming. What is left afterwards is the remnant in the man himself.

**What the mirror gives.** It is useful and warm from the first day: it points to your friend, and it keeps **six pictures** of shared moments: first night (c1_mirror), first flight (c2_flight), butterbeer in the snow (c3_lights), your Patronus across the lake (c3_shore), the dance or the race (c4_ball), the club (c5_club). They are painted plates with the players' own faces and house colours, in the journal's album. In c7_forest each player gives one of them back, chosen alone. It goes blank for good, and breakfast lists it as "something you gave". The pointing is gone too.

**The secret has two halves.** That the mirror listens is said openly in c3_truth, and Dumbledore gives it back in c4_return with a reason. From then on it is also a tool: whisper a false place in c6_relics and the patrol goes there. That it is a piece of him stays hidden until c6_mirror.

**Who holds the second half?** World flag `second_half_holder`. Two players: one each. Alone: Crane gives it to Ottilie in front of you, which is why she was near the pipes and saw a face. When a second player joins, she hands it over: "It never liked me. You try." When a player stays away for a whole chapter she keeps it for them. Handled in `Catchup`.

**The voice climbs a ladder, one step a chapter:** 1 it helps, and is right about the troll. 2 it helps again with the taps; then the diary offers a bargain. 3 it tells you where Lupin is, and following it is what brings the dementors; one laugh. 4 he uses your names and what you told the glass. 5 through your vision he finds the hidden door: the breach is your fault. 6 he answers every relic with one dark street in Hogsmeade. 7 he offers to spare your friend, by name.
From chapter 2 the players sometimes hear **different** lines ("Your friend told me where you sleep"). `Dialogue.subtitle` takes a list of players; use it.

**People**
| Person | Want | Plant, turn, pay-off | Never |
|---|---|---|---|
| Ottilie Finch, first-year, curious, talks too fast | to be useful | loses a toad; bars a door and finds the chandelier hint; stone in c2, the only time; holds a lamp on the shore; plans from c5; out-shouts Nagini; knows in c7_goodbye | a victim twice |
| Caspian Rook, proud, funny, afraid of his father | respect | unkind in c1; leaves the torn page; loses the match badly; hostage nobody expected you to save; recruited; mended the cabinet and says so; disarms Dumbledore; asks you to take his wand; shuts the gate on Lucan Rook | redeemed by a speech |
| Bram Ashdown, champion, sulks, generous | to win something himself | hates you for the goblet; learns in the graveyard that he was wrong and fights beside you; bram_apology | the traitor |
| Crane / Corvin Thale, gentle, precise | to stop being afraid | shaking hand; takes the blame in c3_map; gives his cloak away; runs; closes the curtain; kneels and lies; steps in front | cackling |
| Imogen Vale, Head Girl, dry, tired, kind | everybody in bed by ten | holds the door in c1_troll; sleepwalker; hides the club's list; dies at the bridge | warned about |
| Lupin | to be believed | chained; Defence post; one honest talk (wolfsbane) | explaining the claw marks early |
| Snape | to have it over with | sees you wet and says nothing; the kitchen guest; hidden_page; the tower; the parcel in his handwriting; the doe; the boathouse | kind in words |
| Dumbledore | to be forgiven | asks what you were afraid of; warms his hand; believes you; black hand; the tower; the bench | answers a question fully |
| Luna | somebody who believes her | pixies; hears the mirror too; the thestrals; the ball | wrong |
| Neville | not to be sent home | helps Sprout; holds a gate in c7 | the joke |
| Fred and George | a good bang | Beaters; Zonko's; fireworks for Umbridge | sad |
| Umbridge | order | a numbered decree on the wall for every finished stage of chapter 5, each answering what you did ("No riding of brooms indoors, however slowly"); the pink office; hooves; a pink bow on a spear | a boss fight |
| Voldemort | to be let in | see the ladder | shouting. Short, polite, cold |
| Hagrid, McGonagall, Flitwick, Sprout, Hooch, Sinistra, Filch, Madam Pomfrey, Rosmerta | as known | each one line in c7 that depends on you | lines from books or films |

**What a fan cannot predict**, one per chapter: 1 the villain helps you win. 2 the bully left the clue. 3 the kind teacher is the dead man, and the map can prove it. 4 your name was in the goblet because you signed a letter. 5 they came through a door you showed them. 6 he answers, street by street, and his snake tells you the truth. 7 the traitor lies for you, and on the bench sits a boy.

**Writing rules.** All text is new. At most 4 lines of 90 characters before control returns. Every line can be skipped and read again in the journal. Quiet scenes stay quiet: no music in c7_goodbye and on the walk.

### 6.2 How stages work
- `design/stages.json` is the list; `Stage` the enum. story owns one class per chapter with a handler per stage: `enter`, `tick` (every 2 ticks, only while a follower is in it), `complete`, `resume` after a restart.
- **Given at the start** and **reward** are different columns. What a stage needs, an earlier stage or its own start provides (the script checks it). Things given at the start are refilled on every retry.
- **Shared:** stage, goals, world changes, boss results. **Personal:** rewards, advancement, wand, house, Patronus, pictures.
- When a stage or goal completes, everyone who follows the story gets reward and advancement; players who are offline, elsewhere or exploring get them at next `ENTERED`: core goes through all stages before the current one that `rewarded(..)` does not list, and shows a "while you were away" page of at most 5 lines. `points` wait until the player has a house.
- Personal stages (wand, sorting) finish when all **present followers** are done. Story also tests the state itself when it enters and in its tick (has a wand, `HouseManager.get` is not null), so a player sorted earlier is never stuck. A late friend can do them any time; Ollivander's village branch and the hat stay.
- **Lesson stages have two forms.** Lesson not yet taken: the lesson. Already taken: a scene of 60 to 90 s with another verb (section 7.2). Never an empty "done".
- Two-person beats check the followers in the scene when they start and when somebody joins or leaves, and switch to the solo form: longer timer, a helper, or an object holding the second place.
- Set pieces never pull a player. A passage inside a scene moves those who stand in it; everybody else finds a light at the door (`Doors`).
- A stage may offer several ways to its end (`Acts.Or`). All are listed, the first one finished counts.
- Failing any scene restarts that scene within 5 s. After 2 failures a hint, after 4 a quiet assist (25% more time or health).
- When the task inside a stage changes, the objective line changes with it.
- **Spoiler stages** (`Stage.spoiler`) have a neutral title and icon in the advancement tab, because the tab shows title and description two steps ahead. The true title appears on the card and in the journal afterwards.

### 6.3 The stages (generated)
<!-- gen:stages -->
**Chapter 1: The Letter**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c1_letter | - | An owl circles the player in the overworld and drops one letter (HPWW's own letter is swapped for ours). Completes when any player reads it and signs with "I will come"; the signature strip matters in chapter 4. The map builds unseen meanwhile. On arrival each player is asked once: follow the story, or explore freely. The menu changes it at any time | arrive | - | - | Read the letter the owl dropped (right-click it) |
| c1_wand | DIAGON | A brick wall in a back yard: tap three bricks, it folds open, Diagon Alley. Ollivander asks 4 questions; two wrong wands wreck his shelves, the right one lets you blast three falling boxes. Completes on WAND_CHOSEN, or at once for a player who already owns a wand | choose | - | spell:flipendo | Go through the brick wall and let Ollivander find your wand |
| c1_station | STATION | Run at the pillar between platforms nine and ten. Night train, 100 s, skippable: Ottilie Finch asks for a seat and has lost her toad, Caspian Rook looks in, the trolley comes by. In one window your reflection turns its head a moment before you do. Nobody mentions it. At the village platform Hagrid collects the signed letters and hands them to a thin professor. Completes on talking to Hagrid. The toad is optional (flag toad_found) | talk | - | knuts*986, item:four_houses:wizard_book, item:hogwarts_saga:chocolate_frog | Catch the night train, then talk to Hagrid on the platform |
| c1_crossing | LAKE | Lantern boats, 75 s. Something large lifts the boat and the lamp goes out; grindylows climb the side: knock five off with Flipendo or the bolt. The mist opens at view.headland and the whole castle stands there, lit. Skippable on a replay | ride | - | - | Take a lantern boat across the lake |
| c1_sorting | GREAT_HALL | Great Hall under the open sky, candles, four tables. The Hat asks 4 questions and comments on what you just did (toad, grindylows). Caspian is sorted before you and is unkind to Ottilie. Dumbledore stops at your place and asks what you were afraid of today (saved as fear_answer) | feast | - | points*10, item:hogwarts_saga:house_scarf | Walk up to the Sorting Hat in the Great Hall |
| c1_charms | CHARMS | Flitwick's first lesson, Charms 1. Teaches Lumos, Wingardium Leviosa, the loadout and the spell book | lesson | - | spell:lumos, spell:wingardium_leviosa | Go to Charms: ground floor, west corridor, feathers on the carpet |
| c1_mirror | DADA | Professor Crane, kind and tired, gives the halves of a cracked mirror to two friends; alone, Ottilie gets the other half in front of you. It is useful and warm: it points to your friend and keeps pictures. Solve your common room's door, find your bed. A cold polite voice in the glass says your name | explore | - | item:hogwarts_saga:mirror_shard | Visit Professor Crane, then find your house's common room and your bed |
| c1_troll | GREAT_HALL | Pumpkin feast. The doors fly open: a troll. Ottilie is missing; she ran down to let Filch's trapped cat out. The glass tells you, correctly, which corridor. Follow the broken doors to the undercroft. She has barred one door already and shouts that the chandeliers are loose. BOSS troll | boss | - | bundle:chapter_1, spell:rennervate, points*50 | A troll is loose. Go down to the undercroft beside the Potions dungeon: Ottilie is there |

**Chapter 2: What the Walls Remember**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c2_writing | LIBRARY | Wet writing on the library corridor wall. Ottilie stands beside it, stone still: the one time she is a victim. Inspect the writing, the puddle and her hand mirror | inspect | - | - | Something happened outside the library, first floor. Look closely |
| c2_defence | DADA | Crane insists that you learn to defend yourself: Defence 1. When he shows the ward his hand shakes; he hides it in his sleeve. He asks, lightly, whether the mirror has spoken | lesson | - | spell:protego, spell:expelliarmus | Take your first Defence lesson with Professor Crane, first floor |
| c2_clues | LIBRARY | Three clues in any order, made for splitting up. Flitwick teaches Revelio at the start and the torn library page is its practice target (Caspian left it there; he denies it) | search | spell:revelio | - | Find three clues: library, Hagrid's hut and the ruined bathroom |
| c2_remedy | GREENHOUSE | Potions 1 with Snape, or Herbology 1 with Sprout: earmuffs on, repot one crying mandrake. Either makes the Mandrake Restorative for Ottilie | lesson | - | item:hogwarts_saga:mandrake_restorative, item:four_houses:wiggenweld_potion*2 | Help make a cure: Potions with Snape, or Herbology with Sprout |
| c2_entrance | CHAMBER | The bathroom taps hiss a tune of four notes: turn the four serpent taps in that order. After two misses the glass hums the tune for you, and says you owe it nothing. Or ask Myrtle, who has heard it before; she hums it gladly if you were kind to her | puzzle | - | - | Go to the ruined bathroom and repeat the tune of the taps |
| c2_descent | CHAMBER | A hall of shed skin and stone snakes. Light by Lumos; look at the floor, not at the eyes. A lost pupil's satchel hangs in a web across the only way and holds Diffindo. The diary lies on the last step and offers a bargain in the mirror's voice | stealth | - | spell:diffindo | Cross the hall of snakes. Do not look into the eyes |
| c2_basilisk | CHAMBER | BOSS basilisk. The Sword comes to whoever stands between the snake and somebody else; at the end a fang goes into the diary. The first crack runs across your mirror | boss | - | bundle:chapter_2, item:hogwarts_saga:basilisk_fang, points*60 | Defeat the basilisk. Watch its reflection in the dark pools |
| c2_waking | HOSPITAL | On the stairs Snape sees you, wet and bleeding, and says nothing to anybody. Dumbledore sits by Ottilie's bed and shows you how he warms his hand before a spell. Give the Restorative; she wakes: she saw not the snake but a face behind it. Choose a favourite subject for the year | talk | - | spell:episkey, points*20 | Bring the cure to Ottilie in the hospital wing, first floor |
| c2_flight | QUIDDITCH | Hooch waits with a Shooting Star for each of you: Flying 1, then one free lap round the towers at sunset. The glass takes a picture | fly | item:four_houses:shooting_star | points*10 | Meet Madam Hooch at the Quidditch pitch before the sun is down |

**Chapter 3: The Cold**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c3_match | QUIDDITCH | Your first match, short form: first to 30 or 2 minutes, one role, no Snitch, against Caspian's side. Fred and George are the Beaters. Winning or losing both move on, with other lines | play | - | points*10 | Play your first match against Caspian's team |
| c3_lights | HOGSMEADE | Butterbeer in the snow after the match; then the lamps die one by one. Rosmerta throws you a lit torch and the word for it: Incendio. Light four braziers and lead four villagers past them to the inn. Crane covers one with his own cloak and walks on without it | escort | spell:incendio | item:hogwarts_saga:butterbeer*2 | Light the braziers and bring four villagers into the Three Broomsticks |
| c3_patronus | DADA | Defence 2: the Patronus. Which memory do you hold on to? The answer, your house and your wand core choose your animal, for good. Crane teaches it with unusual urgency; his own wand gives only smoke | lesson | - | spell:patronus | Learn the Patronus from Professor Crane, first floor |
| c3_map | LIBRARY | Night. The way to Filch's office is the Night Patrol: whoever has the XP passes the Defence Adept exam on it. Steal the blank parchment past him and his cat, or ask Fred for a distraction and walk in. When Filch catches somebody, Crane says he sent them, and takes the blame | stealth | - | item:hogwarts_saga:marauders_map | Take the blank parchment from Filch's office, ground floor, unseen |
| c3_forest | FOREST | The map shows Corvin Thale walking into the forest. That name is on a shield in the trophy room and on a stone in the graveyard. Hagrid teaches Creatures 1, the bow, with Buckbeak; then ride after the name and land in the clearing | tame | - | points*10 | Meet Hagrid and win Buckbeak's trust, then follow the name on the map |
| c3_willow | WILLOW | The name went under the Whomping Willow. Fang hides behind you. Touch the knot and go in | dodge | - | - | Freeze the Whomping Willow: press the knot at its foot |
| c3_shack | SHACK | Remus Lupin, chained upstairs. He was hunting a dead man, the map saw him near the library on the night of the attack, and he will not explain the claw marks. Crane arrives and calls him the servant. Who stays unbound? (flag trusted_lupin.) Whoever opens the map in this room reads the truth: Lupin's dot says Lupin, Professor Crane's says Thale | choice | - | - | Search the Shrieking Shack |
| c3_lake | LAKE | BOSS dementors. Whoever you believed stands free with a lamp, the other is tied in a worse place; Buckbeak lies hurt between them. At the end the Host comes, your light fails, and a silver animal charges from the far shore. If you believed Crane, he shields one of you before he runs | boss | - | bundle:chapter_3, points*60 | Protect everyone at the lake shore. Your Patronus is the only thing that works |
| c3_truth | HOSPITAL | Lupin names him: Corvin Thale, recorded dead for eleven years, Voldemort's servant. The dementors had come for him, and you drove them off. The mirror was his gift. Lupin tests it: it will not burn, sink or stay lost; dropped, it lies on your pillow again. It hears you. Dumbledore lends you a Time-Turner: somebody is still missing at that lake | talk | - | item:hogwarts_saga:time_turner, item:hogwarts_saga:chocolate_frog*3 | Speak to Lupin in the hospital wing, first floor |
| c3_shore | LAKE | 90 s earlier, on the far shore. Two small figures in your colours are losing. Nobody comes. Cast it: the silver animal was yours. The Time-Turner breaks | rescue | - | points*20 | Nobody else is coming. Cast your Patronus across the lake |

**Chapter 4: The Goblet Burns Twice**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c4_names | GREAT_HALL | The Goblet gives Bram Ashdown's name, then a third name, then a fourth: yours, both. Nobody believes you. Bram least of all | watch | - | - | Go to the Great Hall for the choosing of the champions |
| c4_flying | QUIDDITCH | Hooch's bludger dodge, Flying 2 (whoever has it already flies the storm course). Then Bram, still angry, races you round the towers. Finishing is enough | race | - | item:four_houses:nimbus_2000, spell:accio | Train with Madam Hooch at the pitch, then race Bram |
| c4_dragon | DRAGON | BOSS dragon: take the golden egg | boss | - | bundle:chapter_4, item:hogwarts_saga:golden_egg, points*50 | Enter the arena and take the golden egg from the dragon |
| c4_ball | GREAT_HALL | Winter ball: twelve firs, ice-blue banners, snow that vanishes above the tables. One dance, four directions to the music, with your friend, Ottilie or Luna; or say good night and go up, which also completes it. Bram thaws a little | dance | - | item:hogwarts_saga:dress_robe, points*10 | Go to the winter ball in the Great Hall, or wish everybody good night |
| c4_lake | LAKE | The egg only screams in air; open it under water at the boathouse. Then swim: merfolk hold Bram's little brother Toby and Caspian, whom nobody expected you to save. One each, 4 minutes | swim | item:hogwarts_saga:gillyweed*2 | spell:ascendio, points*20 | Open the egg under water, then free the two hostages in the lake |
| c4_maze | QUIDDITCH | 90 s in a hedge maze that closes behind you. Point Me is taught at the gate. One encounter: a blast-ended skrewt has Bram in a corner. Help him (flag helped_bram) or run past; he reaches the cup when you do, and all of you touch it | maze | spell:point_me | - | Find the cup at the centre of the maze |
| c4_graveyard | GRAVEYARD | The cup is a Portkey. Crane waits with a cauldron and holds up a burnt strip of paper: your signature, torn from the letter you signed for the owl. Bram hears it and knows he was wrong. BOSS voldemort_return, with Bram beside you all the way. He uses your names and everything you told the glass | boss | - | points*60, item:hogwarts_saga:goblet_slip | Survive. When the cup glows, reach it |
| c4_return | HEADMASTER | Nobody wants to believe it. Dumbledore does. He gives the mirror back and says why: he hears what you tell it, so choose what you tell it | talk | - | points*20 | Tell Dumbledore. The stair is behind the gargoyle, seventh floor |

**Chapter 5: The Room That Was Needed**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c5_decree | GREAT_HALL | Umbridge's first decree: no wands in class. Whom do you warn, Flitwick or Hagrid (flag warned_flitwick or warned_hagrid)? The other is marched out through the Great Hall in front of everybody. That night the mirror cracks by itself, and Dumbledore's hand is black | choice | - | - | Read the decree on the Great Hall door, then warn one teacher |
| c5_lesson | TRANSFIGURATION | A cat on the desk jumps, and lands as Professor McGonagall. The door is locked and she teaches Transfiguration 1 all the same. Umbridge knocks in the third round: everything must look like dull reading until she leaves | lesson | - | spell:reparo | Go to Transfiguration, ground floor, east side. Professor McGonagall teaches all the same |
| c5_room | REQUIREMENT | Walk past the blank wall three times, thinking of what you need. A door grows | puzzle | - | - | On the seventh floor, walk past the blank wall three times |
| c5_recruit | LIBRARY | Win four students in any order, each with a different small task. Bram's broom can be taken back from the pink office, or you lend him your own | errands | - | item:hogwarts_saga:da_coin | Recruit four students for the club |
| c5_club | REQUIREMENT | Duelling 1, and you teach it: you call the moves, they copy you. Door: one subject at Adept in the party | teach | - | spell:petrificus_totalus, spell:confringo | Teach the club in the hidden room, seventh floor (one of you needs any subject at Adept) |
| c5_vision | HOSPITAL | Through the mirror one player sees what a dark figure sees: Lupin cornered by three Death Eaters. The seer guides, the other fights; alone, the vision comes in flashes. Lupin is saved. The figure looked back, and saw the hidden door through your eyes | split | - | points*20 | Follow the vision to the dungeon and get Lupin out |
| c5_tournament | REQUIREMENT | Two-against-two final, Caspian and his partner, touches only. Luna keeps score wrongly and nobody minds | duel | - | item:hogwarts_saga:duelling_medal, points*20 | Win the club final in the hidden room, seventh floor |
| c5_breach | REQUIREMENT | Caspian says it: his father made him mend a cabinet, and tonight it opens. (caspian_trusted: he says so in time and you get 20 s more.) The wall bursts. Hold the room 90 s while the others leave. Outside, Fred and George's fireworks drive Umbridge across the lawn towards the sound of hooves | hold | - | spell:desmaius, points*40 | Hold the hidden room until everybody is out |
| c5_tower | ASTRONOMY | The dark mark stands over the tower. Fight up three landings beside a failing Dumbledore, who saves each of you once and then freezes you behind a curtain. Caspian, sent by his father, disarms him. Voldemort's order goes to Crane, who cannot do it. Snape can. Crane sees you, and closes the curtain. Below, the whole school stands round him: raise your wand. Light by light the green goes out | climb | - | bundle:chapter_5 | The dark mark is over the Astronomy Tower. Climb |

**Chapter 6: Seven Pieces**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c6_bequest | HEADMASTER | Caspian waits on the stair with his wand raised and shaking: take it from me, before I have to use it. Cast Expelliarmus. In the office: a sleeping portrait, a cracked ring, a parcel addressed in Snape's handwriting, a sealed Snitch, and a list: diary, ring, locket, cup, diadem, the snake, and one line crossed out | disarm | - | item:hogwarts_saga:deluminator, item:hogwarts_saga:sealed_snitch, spell:apparate | Go up to the headmaster's office: behind the gargoyle, seventh floor |
| c6_doe | FOREST | A silver doe waits at the forest edge. Follow her without a light to the still pool. The Sword lies under the ice: melt it or cut it, then dive | follow | - | item:four_houses:godric_gryffindor_sword | Follow the silver doe from the forest edge. Put out your light |
| c6_relics | FOREST | Locket, cup and diadem in any order (section 6.6). Each listens; each answer empties a part of Hogsmeade. Whisper a false place into the mirror and the patrol goes there instead. Door for the third one: one subject at Expert | heist | - | - | Find and destroy the locket, the cup and the diadem, in any order |
| c6_memory | HEADMASTER | Walk inside the silver memory: a boy, two halves of a mirror, a friend. Find three details that are wrong. As he breaks the glass the memory stops; the last seconds are torn out | observe | - | points*20 | Pour the silver memory into the pensieve in the headmaster's office |
| c6_nagini | SHACK | BOSS nagini. She wears Ottilie's voice first; halfway through the real Ottilie arrives, furious, and shouts over it. Severed, the snake speaks the missing line: what I put in the glass I gave to two children | boss | - | bundle:chapter_6, points*60 | Someone is calling from the Shrieking Shack |
| c6_mirror | COURTYARD | Every window and puddle shows him. The halves pull towards each other; bring them together. Six cracks draw the dark mark, one stroke short. It does not break. Ottilie, quietly: it wants something back for everything it gave | join | - | - | Bring the two halves together in the courtyard |

**Chapter 7: The Battle of Hogwarts**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c7_bell | GREAT_HALL | Midnight. McGonagall teaches you Sonorus and you wake the castle with it. Everybody you helped is here, and each absence is somebody you did not | gather | spell:sonorus, spell:protego_maxima | points*20 | Answer the bell: gather in the Great Hall |
| c7_prepare | COURTYARD | Choose three defences of nine. 4 minutes, or ring the bell early | prepare | - | spell:piertotum_locomotor | Set up three defences, then ring the courtyard bell |
| c7_gates | ARRIVAL | Three waves at two gates. Split or stay; the others hold the second gate less well. In wave 3 Lucan Rook leads the west attack and his son shuts the gate in his face. Imogen Vale does not come back from the bridge, whatever you did | defend | - | points*60 | Hold the bridge gate and the west gate |
| c7_truce | LAKE | One hour of truce. Snape is dying in the boathouse: Voldemort believes the wand obeys him. He gives you a silver thread; poured into the dark water it shows 60 s, skippable: who stood in the corridor every night since your first | listen | - | points*20 | Somebody left a light in the boathouse below the castle |
| c7_goodbye | GREAT_HALL | He wants the two with the mirror. The teachers would stop you, so do not tell them. Slip out past four people you know, busy with the wounded; you may stop at any of them for one line. Only Ottilie guesses: she gives you her toad, or, if you are alone, comes along | slip away | - | - | Leave the Great Hall quietly. You may stop on the way |
| c7_forest | FOREST | Hold the Snitch: it opens, a small black stone. Dumbledore, Snape and Imogen walk beside you to the edge of the clearing. There each of you gives the glass one of its pictures, chosen alone, without seeing the other's choice. When both have, it breaks, and takes you with it. Voldemort sends Crane to look. He kneels, sees you breathe, and says: nothing left here | walk | - | item:hogwarts_saga:mirror_frame, item:hogwarts_saga:resurrection_stone | Walk into the forest. Hold the Snitch |
| c7_station | STATION | White fog, no trains. On the bench the boy from the memory, half a mirror in his hand, waiting for the friend he betrayed; across the rails, that friend. Each of you hears one half. Give him your empty frame, or keep it. Dumbledore, at the way out, repeats your answer from the first night | reconcile | - | - | Sit down with the boy on the bench |
| c7_final | COURTYARD | Voldemort learns of the lie. Crane steps in front of the first curse meant for you. BOSS voldemort_final. Only a man now, with a wand that hesitates | boss | - | bundle:chapter_7, points*150 | Finish it, in the courtyard |
| c7_dawn | GREAT_HALL | Dawn through the open ceiling, breakfast among rubble. Each person has one line that depends on what you did. An empty chair with one thing of Imogen's: carry it to the memorial. Carve Crane's name there, or leave the space blank. House cup. Something pink hangs on a centaur's spear | remember | - | item:hogwarts_saga:order_medal, item:hogwarts_saga:house_cup | Go in to breakfast |

**Chapter 8: After**

| Stage | Anchor | What happens, and what completes it | Verb | Given at the start | Reward | Objective line |
|---|---|---|---|---|---|---|
| c8_after | COURTYARD | Free play: rematches with modifiers, all lessons, Mastery limit lifted, festival in Hogsmeade, leftover secrets counted. The menu offers one last scene of 60 s: a sunny platform, everybody who is left, and a new first-year who does not dare to open a letter. You hand it over | free | - | - | The castle is yours. Open the menu to see what is left to find |
<!-- /gen:stages -->

**Goals inside a stage.** All must be done, except in c2_remedy, where one is enough. The menu can switch the compass between them.
<!-- gen:goals -->
| Stage | Goal | Line | Marker | Count | Reward each |
|---|---|---|---|---|---|
| c2_clues | page | Find the torn page in the library, first floor (Revelio) | story.clue_page | 1 | - |
| c2_clues | spiders | See what the spiders do at Hagrid's hut | story.clue_spiders | 1 | - |
| c2_clues | ghost | Listen to the ghost in the ruined bathroom, ground floor | story.clue_ghost | 1 | - |
| c2_remedy | potions | Brew with Snape in the Potions dungeon | lesson.potions.cauldrons | 1 | - |
| c2_remedy | herbology | Repot with Sprout in the greenhouse | lesson.herbology.start | 1 | - |
| c5_recruit | ottilie | Ottilie: carry her message past Umbridge's patrol | npc.ottilie.library | 1 | - |
| c5_recruit | bram | Bram: get his broom back from Umbridge's pink office, first floor | story.pink_office | 1 | - |
| c5_recruit | luna | Luna: find what she lost; she hears the mirror too | npc.luna.1 | 1 | - |
| c5_recruit | caspian | Caspian: he asks you not to tell his father (flag caspian_trusted) | npc.caspian.1 | 1 | - |
| c6_relics | locket | The locket, in the webbed hollow of the forest | story.relic_locket | 1 | bundle:relic |
| c6_relics | cup | The cup, in the vault below Gringotts in Hogsmeade | story.relic_cup | 1 | bundle:relic |
| c6_relics | diadem | The diadem, among the hidden things, seventh floor | story.relic_diadem | 1 | bundle:relic |
| c7_gates | bridge | Hold the bridge gate | story.gate_bridge | 3 | - |
| c7_gates | west | Hold the west gate | story.gate_west | 3 | - |
<!-- /gen:goals -->

**Pace.** Planned minutes, to be replaced by measured ones: <!-- gen:minutes -->
chapter 1: 19; chapter 2: 22; chapter 3: 25; chapter 4: 20; chapter 5: 25; chapter 6: 26.5; chapter 7: 32; together 169.5
<!-- /gen:minutes -->
Chapters 1 and 4 fit the contract's 10 to 20 minutes; the others run a little over it, 6 and 7 clearly. So the saga has more places to stop than chapters: no stretch between two resting points is longer than 25 minutes, no verb comes twice in a row, and no walk is longer than 45 s.
<!-- gen:timeline -->
| Stage | Minutes | Intensity | Longest walk s | Time | Mood | Hidden title | Resting point |
|---|---|---|---|---|---|---|---|
| c1_letter | 1 | 1 | 0 | - | clear |  | rest |
| c1_wand | 2.5 | 2 | 15 | MORNING | clear |  |  |
| c1_station | 3 | 2 | 10 | NIGHT | lamplight |  |  |
| c1_crossing | 1.5 | 3 | 25 | NIGHT | lamplight |  |  |
| c1_sorting | 2 | 2 | 40 | NIGHT | lamplight |  |  |
| c1_charms | 2.5 | 2 | 25 | MORNING | clear |  |  |
| c1_mirror | 2.5 | 2 | 40 | DUSK | lamplight |  |  |
| c1_troll | 4 | 5 | 30 | NIGHT | storm | yes |  |
| c2_writing | 1.5 | 2 | 35 | DUSK | damp |  | rest |
| c2_defence | 2.5 | 3 | 20 | MORNING | damp |  |  |
| c2_clues | 4 | 2 | 40 | NOON | damp |  |  |
| c2_remedy | 2.5 | 2 | 35 | - | damp |  |  |
| c2_entrance | 1 | 2 | 30 | NIGHT | damp |  |  |
| c2_descent | 2 | 4 | 10 | - | damp |  |  |
| c2_basilisk | 4.5 | 5 | 0 | - | damp |  |  |
| c2_waking | 1.5 | 1 | 35 | MORNING | clear |  |  |
| c2_flight | 2.5 | 3 | 40 | DUSK | festival |  |  |
| c3_match | 3 | 4 | 0 | NOON | festival |  | rest |
| c3_lights | 3 | 4 | 20 | DUSK | cold |  |  |
| c3_patronus | 2.5 | 3 | 30 | NOON | cold |  |  |
| c3_map | 3 | 3 | 25 | NIGHT | cold |  |  |
| c3_forest | 3 | 3 | 40 | DUSK | cold |  |  |
| c3_willow | 1 | 4 | 20 | NIGHT | cold |  |  |
| c3_shack | 2 | 3 | 25 | NIGHT | cold | yes |  |
| c3_lake | 4 | 5 | 20 | MIDNIGHT | cold |  |  |
| c3_truth | 1.5 | 1 | 10 | DAWN | cold | yes |  |
| c3_shore | 2 | 4 | 5 | MIDNIGHT | cold | yes |  |
| c4_names | 1.5 | 2 | 20 | NIGHT | festival |  | rest |
| c4_flying | 3 | 4 | 40 | MORNING | festival |  |  |
| c4_dragon | 3 | 5 | 30 | NOON | festival |  |  |
| c4_ball | 2.5 | 1 | 40 | NIGHT | festival |  |  |
| c4_lake | 4 | 4 | 35 | MORNING | festival |  |  |
| c4_maze | 1.5 | 4 | 30 | DUSK | festival |  |  |
| c4_graveyard | 3 | 5 | 0 | MIDNIGHT | grave | yes |  |
| c4_return | 1.5 | 1 | 25 | DAWN | grave |  |  |
| c5_decree | 2 | 2 | 30 | MORNING | decree |  | rest |
| c5_lesson | 2.5 | 3 | 20 | NOON | decree |  |  |
| c5_room | 1 | 2 | 35 | DUSK | decree |  |  |
| c5_recruit | 4.5 | 2 | 40 | - | decree |  |  |
| c5_club | 2.5 | 3 | 30 | NIGHT | decree |  |  |
| c5_vision | 3.5 | 4 | 30 | NIGHT | decree |  |  |
| c5_tournament | 2 | 3 | 30 | DUSK | decree |  |  |
| c5_breach | 2.5 | 5 | 0 | NIGHT | storm | yes |  |
| c5_tower | 4.5 | 5 | 30 | MIDNIGHT | dark_mark | yes |  |
| c6_bequest | 2 | 2 | 25 | MORNING | rust |  | rest |
| c6_doe | 3 | 3 | 40 | NIGHT | rust | yes |  |
| c6_relics | 14 | 4 | 40 | - | rust |  |  |
| c6_memory | 2 | 2 | 35 | DUSK | rust |  | rest |
| c6_nagini | 4.5 | 5 | 30 | NIGHT | rust | yes |  |
| c6_mirror | 1 | 3 | 30 | DUSK | rust | yes |  |
| c7_bell | 2 | 2 | 10 | MIDNIGHT | battle |  | rest |
| c7_prepare | 3.5 | 3 | 10 | MIDNIGHT | battle |  |  |
| c7_gates | 6 | 5 | 15 | MIDNIGHT | battle |  |  |
| c7_truce | 2 | 1 | 35 | MIDNIGHT | truce | yes | rest |
| c7_goodbye | 2 | 2 | 30 | MIDNIGHT | truce | yes |  |
| c7_forest | 4 | 4 | 40 | MIDNIGHT | truce | yes |  |
| c7_station | 2 | 1 | 5 | NOON | white | yes |  |
| c7_final | 7.5 | 5 | 10 | MIDNIGHT | battle |  |  |
| c7_dawn | 3 | 1 | 15 | DAWN | dawn |  |  |
| c8_after | 0 | 1 | 0 | - | clear |  | rest |
<!-- /gen:timeline -->

### 6.4 Story and classes
| Where | Rule |
|---|---|
| Favourite subject | chosen in c2_waking, can be changed at any teacher. Story XP goes there |
| Story XP, 25 each | c1_troll Charms; c2_basilisk and c5_vision Defence; favourite: c3_forest, c4_dragon, c4_graveyard, c5_tournament, c6_relics, c6_nagini |
| First Adept, chapter 3 | Defence has 100 + 100 + 25 = 225 of 220 XP after c3_patronus, so the walk in c3_map can be the exam |
| c5_club door | one subject at Adept. Any favourite with two lessons has 275 of 220 |
| c6_relics door | one subject at Expert, only for the third relic. Favourite: 320 + 100 = 420 of 370; Defence alone: 370 of 370, then the exam |
| Everything else | no door. Chapter 4 and chapter 7 ask for nothing. No subject, lesson or exam waits for a chapter |
| Objective text for a door | names the quickest option for that party first, with a button to go there |

### 6.5 Choices and echoes
A small quill at the top right shows that something was remembered, not what it does. Each choice is seen twice: within ten minutes, and in chapter 7.
| Flag | Set in | Soon | Chapter 7 |
|---|---|---|---|
| toad_found | c1_station | the Hat mentions it; the toad sits on Ottilie's windowsill | in c7_goodbye she can give it to you |
| trusted_lupin | c3_shack | who stands free on the shore; if it was Crane, he shields one of you | Lupin's last line, or Crane's |
| helped_bram | c4_maze | he starts the graveyard unhurt and takes a curse for you | he holds the second gate better |
| warned_flitwick / warned_hagrid | c5_decree | the other is marched out: Flitwick, and the Charms carpet is rolled up; or Hagrid, his hut dark and Buckbeak at your door | the warned one hid a chest for c7_prepare; the other returns at c7_bell through a window, or with a giant's footprint |
| caspian_trusted | c5_recruit | 20 s more before the breach | he shuts the west gate in wave 3; otherwise he comes late, over the bridge |
| wand_master | c6_bequest | the player who disarmed Caspian | the Elder Wand hesitates before that player; the other holds the ward |
| relic_first | c6_relics | the street near that relic goes dark first | it stands dark in the last battle; colour of the sky |
| relic_kept_quiet | c6_relics | a private offer to the carrier, told to the other afterwards | one line of Voldemort's |
| gate_first | c7_gates | the guard at the other gate is hurt | speaks at breakfast |
| frame_given | c7_station | the boy looks up | Voldemort's last line |
| crane_named | c7_dawn | his name, or a blank space on the stone | the hermit camp's last page |

Never: a locked chapter, less power, or a lost item.

### 6.6 Chapter 6: three relics
One stage, three goals, each with its own saved step, card, reward and answer from him. Any order. Each has **one** approach built well, a middle of 2 to 3 minutes in three versions, and one shared end. On arrival the three ways stand visibly in the room, and the one that fits the party's ranks best glows a little. Every way works at rank 0; Adept makes it shorter.

**The shared end.** The carrier hears it (`dark_carrier`): vision narrows, and after 40 s it speaks, to them alone. It offers something small and real (3 galleons, or a bottle) for waiting 20 s: then the partner fights a shade alone. The game says afterwards what was chosen. The partner frees a carrier who stands still too long with Finite or any spell; alone, dropping it for 3 s does. Then one hit with Sword or fang. The scream, the crack in the mirror, the card, and in Hogsmeade a street goes dark: Flume, then the post office, then the inn. Destroyed relics can be mended with Reparo into harmless ones.

| | Locket, webbed hollow | Cup, Gringotts vault | Diadem, hidden things |
|---|---|---|---|
| Approach, 90 s | in from the flying car's clearing at night, by Lumos, past Aragog, who lets you by for a truthful answer | into the bank after hours: the clerk's bell, a cart ride down (`Travel.hop`), a door that breathes on your hand | the Room as a cathedral of lost things; the Grey Lady tells the aisle if you settled her quarrel |
| Way 1 | **Defence:** a shade shows three tells, one is a lie | **Potions:** brew and drink Polyjuice, answer the clerk as somebody else | **Astronomy:** an orrery lock whose stars are the lamps of the hall |
| Way 2 | **Herbology:** walk between vines that sleep and wake | **Charms:** a weight puzzle: float the right things onto the scale | **Flying:** up a shaft of falling furniture |
| Way 3 | **Duelling:** a bout with your reflection in the water, which knows your last move | **Transfiguration:** rebuild the broken cart track from the pieces | **Creatures:** follow a niffler, whose taste is excellent |
| Twist | it shows your friend saying what you fear | everything you touch doubles and burns; only the true cup is cold | somebody set fire to the hall: Fiendfyre, 45 s out by broom, over the wardrobes |

**Whisper:** from the menu or by using the mirror, choose one of the three places to name. If you name a place you are not going to, the patrol of four Death Eaters stands there. Once per relic.

### 6.7 Chapter 7: nine defences
Charms: lamps show enemies through walls. Defence: ward on a gate. Flying: scouts mark spawns. Potions: table with 6 bottles. Herbology: snares, set by Neville. Creatures: hippogriff swoop every 25 s. Astronomy: warning 8 s before each wave. Transfiguration: barricades that Reparo restores. Duelling: two more defenders. They stand in nine bays of the cloister. Three may be chosen; Expert in the party doubles its strength. Waves: 8, 10, 12 enemies for one player, x1.4 for two, at most 14 alive. Peeves drops snare pods on whoever is losing.

### 6.8 Side quests (generated)
Story owns them. No "collect ten". Each is 3 to 6 minutes.
<!-- gen:sidequests -->
| Id | Giver | Place | Opens after | You do | Surprise | Reward, change |
|---|---|---|---|---|---|---|
| restless_portrait | portrait of Sir Osric Penhale | third-floor gallery | - | Carry a complaining portrait to three better walls (carry) | it only wanted to hang opposite its old rival | spell:obliviate, 2 G; the two bicker whenever you pass |
| sleepwalker | Head Girl Imogen Vale | Ravenclaw stair | - | Guide a sleepwalking prefect to bed: open doors, clear steps, never touch (escort) | he is carrying Filch's keys | 3 G; Filch greets you with suspicion |
| light_fingers | Ambrosius Flume | Honeydukes | - | Three nifflers rob the shop: catch them (chase) | the loot was stolen before the nifflers came | choice: repay Flume or the owner; 3 G, spell:glacius from a grateful Flitwick if honest |
| second_witness | the Grey Lady and Sir Cadmus | third floor | - | Witness a ghost duel: watch and say who drew first (observe) | both lie | 2 G; the duel ends for good; in c6 the Grey Lady tells where the diadem lies |
| stubborn_broom | Madam Hooch | pitch | - | Ride a broom that refuses its owner; do what it wants for a lap (fly) | it wants to see the sea; the lake will do | 3 G; the broom bows to you |
| midnight_menu | house-elf Tansy | kitchens | - | Gather five dishes during a feast unseen (stealth) | the secret guest is Snape | pumpkin_juice*4; free food for ever |
| shy_letters | post clerk Wendeline | owl post | - | Swapped letters of two shy villagers (read and choose) | your choice of words decides how they meet | 3 G; they sit together in the Three Broomsticks |
| missing_star | centaur Orivane | centaur circle | - | One star is missing from his chart: find it from the tower (observe) | it is not in the sky but in the lake | 3 G; he gives a true prophecy |
| boggart_cupboard | caretaker's assistant Pim | staff room | - | Something in the staff-room wardrobe (riddle, cast) | it fears you | spell:riddikulus, 2 G |
| cleaning_day | Argus Filch | trophy room | - | Clean what the nifflers and you left (tidy race) | Filch hums | spell:scourgify, 2 G |
| hidden_page | a page in handwriting | dungeon | - | Test three scribbled spells safely (experiment) | Snape asks for the page back and knows what you tried | spell:levicorpus; spell:sectumsempra only if you keep the page |
| sprouts_bouquet | Professor Sprout | greenhouse | - | Grow three flowers whose colours are a message (grow) | the message is for McGonagall | spell:orchideous, 2 G |
| wolfsbane | Madam Pomfrey, later Remus Lupin | shack or hospital | - | Brew and bring a potion before the moon scene (brew, race) | he asks you to stay and talk through the door | spell:incarcerous, 3 G; Lupin's c7 line |
| bram_apology | Bram Ashdown | pitch | - | Help him practise the one thing he cannot do (teach) | it is saying sorry | spell:bombarda, 3 G; Bram fights beside you in c7 |
| pixie_outbreak | Luna Lovegood | Defence classroom | - | Twenty pixies are out: freeze them in the air, put them back in the cage (chase) | they only wanted the window open | spell:immobulus, 2 G; one pixie stays on the lamp |
<!-- /gen:sidequests -->

## 7. Classes and mastery

`research/classes-mastery.md` is the specification: ranks and XP (section 3), lesson rules (4), all 27 lessons, 27 exams and trials (5), rank effects (6), specialisations (7), screen (8), introduction (10), engine (11). These points replace what it says:

### 7.1 Changes to that file
1. **Inputs.** The practice bolt is on **attack**, the ward on sneak + use, as everywhere (2.3). Transfiguration: attack turns a form on, sneak + attack turns it back. Duelling: strike = attack, guard = ward, feint and disarm = use. mastery receives them through `ALLOW_CAST` and answers `CONSUMED`.
2. **One language of tells** in lessons and in all fights: pale ring and a low creak = step aside; blue glow and a rising hum = ward; gold chest and a bell = open, hit now. Each boss's first move is one the player has answered in class.
3. Real casts in lessons use **our** spells: Lumos, Wingardium Leviosa, Depulso. "Levioso" reads Wingardium Leviosa, "Transmute" reads Vera Verto. Ignore its HPWW columns. Section 8 below wins over its tables in 6.3 and 6.4.
4. mastery owns the skill tree screen; guide's menu opens it with `Screens.open("skills", subjectId)`. Cards have an ink frame with the subject's **ink** colour on a wax seal, because the light colours cannot be read on parchment (Charms 1.2, Duelling 1.05 to 1).
5. Positions come from the `lesson.*` and `exam.*` markers. A subject opens on the first visit to its teacher; lesson n needs lesson n - 1, an exam its XP. Three Masteries until the story is over or all nine subjects are at Expert.
6. **Flying:** boost and safe dismount are for everybody (11.1 wins over 6.5). Ranks give: Student, tighter turns, boost refill 6 s; Adept, a second boost; Expert, roll, half crash damage; Master, 2.5 s boost and a broom that comes at once.
7. Potions Notes: there are 15 potions, so "all" is 15. "Mend the cracked mirror" is not a note.
8. The sidestep belongs to magic (`Left Alt`), 2.5 blocks, 5 ticks without spell damage, 4 / 3.5 / 3 / 2.5 s.
9. **A rank-up says one thing:** the new behaviour, with a target to try it on at once. Percentages stay in the skill screen. The wand handle gets an engraved ring per Adept subject that lights during a cast; the robe a hem band per Mastery; the scarf a stripe per five ranks.
10. Herbology 1 repots one crying mandrake with earmuffs in its last round and makes the Mandrake Restorative in c2_remedy.

### 7.2 Lessons inside the story
| Stage | Lesson | If it was taken before |
|---|---|---|
| c1_charms | Charms 1 | counts; or once more, by choice |
| c2_defence | Defence 1 | spar with Crane to 5 touches; he loses on purpose, once too clearly |
| c2_remedy | Potions 1 or Herbology 1 | the same cure against the clock for Pomfrey |
| c2_flight | Flying 1 | lead Ottilie, who has never flown, through the rings |
| c3_patronus | Defence 2 | counts; or once more, by choice |
| c3_map | Defence Adept exam, Night Patrol | the walk without the exam |
| c3_forest | Creatures 1, the bow | calm Buckbeak while Fang barks |
| c4_flying | Flying 2 | the storm course |
| c5_lesson | Transfiguration 1 | keep the class looking dull while Umbridge watches |
| c5_club | Duelling 1, taught by you | the same: you call the moves |

Astronomy has no stage of its own: chapter 3 is full. It is a favourite like any other, a way to the diadem, and one of the nine defences.

### 7.3 Your Patronus
Defence 2 ends with one question: which memory do you hold on to? Each answer has four animals; house and wand core pick one: `(house + core) % 4`. If your friend already has it, you get the next.
| Memory | Animals (bold: FH has the model) |
|---|---|
| a person | **lion**, horse, swan, wolf |
| a place | **badger**, otter, hare, bear |
| the day you were brave | **stag**, **eagle**, phoenix, lynx |
| something that made you laugh | **serpent**, fox, cat, dolphin |

The doe is Snape's and is never given out. First cast: 3 s of slow camera and a card with the animal's name. Stored per player and shown in the journal. One silver translucent look for all, 11 low-poly models of ours. McGonagall's cat reuses one.

### 7.4 Animagus
The visible Master reward of Transfiguration. A ritual in three steps (a mandrake leaf kept for one night, a star chart moment, a word in a thunderstorm at the tower), then one animal for good: cat, dog, hare, owl or beetle. **Empty hand, hold sneak + use** for 1 s to change. One-block gaps, quiet steps, students and guards do not react, no casting, no fighting; any damage changes you back. The owl only glides, so brooms keep their worth. Not in boss fights.

### 7.5 Field Notes (generated)
Used as criteria of `classes/<subject>/notes`. `design/notes.json` holds for each one the module that calls `Skills.note` and the exact trigger; the check fails if one is missing.
<!-- gen:notes -->
- **charms**: `lumos_chamber` light the bottom of the Chamber; `float_troll` float a troll or its club; `push_ledge` push an enemy off a ledge; `candles` light 10 candles with Incendio; `hidden_sign` find a hidden sign with Lumos; `lift_friend` lift a friend or a student over a wall; `push_two` push two enemies at once; `old_locks` open three old locks in the castle
- **defence**: `drive_dementor` drive off a dementor; `reflect` reflect a projectile; `clean_duel` beat a Death Eater unhurt; `sidestep_slam` step out of a troll slam; `patronus_save` save someone with a Patronus; `into_water` knock an enemy into water; `block_curse` stop the Killing Curse with Protego; `shack_night` search the shack at night
- **flying**: `under_bridge` fly under the bridge; `tower_landing` land on the Astronomy Tower; `big_dive` dive 60 blocks and pull up; `win_match` win a Quidditch match; `snitch` catch the Snitch; `shack_flight` fly to the shack; `lake_skim` cross the lake within 3 blocks of the water; `wingman` fly beside a friend or Hooch for 30 s
- **potions**: `brew_4` brew 4 kinds; `brew_8` brew 8 kinds; `brew_all` brew all 15 kinds; `heal_friend` heal a friend or an NPC with a bottle; `cure_fight` cure a poison in a fight; `double_blast` hit two enemies with one Exploding Fluid; `own_herbs` brew with herbs you grew; `hidden_page` find Snape's hidden page
- **herbology**: `harvest` harvest your bed; `three_herbs` grow fern, berries and poppy; `free_creature` free a creature from vines; `willow` freeze the willow; `mandrake_stun` stun with a mandrake; `bowtruckle` find the bowtruckle tree; `share_herb` feed a friend or a student a herb; `save_web` burn a web to free someone
- **creatures**: `wild_trust` earn a wild hippogriff's trust; `niffler_back` get loot back from a niffler; `feed_three` feed three kinds; `thestral` see a thestral; `unicorn` meet the unicorn without running; `sketch_six` sketch six kinds; `ride_together` ride beside a friend or Hagrid; `spare_spider` let a fleeing acromantula go
- **astronomy**: `full_night` watch the sky from the tower for a minute; `star_marks` find 3 star marks; `shack_by_stars` find the shack from the forest by stars; `dark_mark` trace the dark mark; `prophecy` hear the centaur's prophecy; `cache` open a hidden cache; `chart` correct the wrong chart in the library; `stargaze` stargaze with a friend or Luna
- **transfiguration**: `bridge` mend a broken bridge; `cut_rope` drop something by cutting its rope; `five_creatures` transform 5 kinds; `stone_cover` hide from a spell behind stone; `fix_gear` repair a friend's or student's gear; `living_statue` find the statue that was once alive; `gallery` mend the gallery portraits; `passage` open the caved-in passage
- **duelling**: `disarm_eater` disarm a Death Eater; `return_spell` return a spell in a real fight; `beam` win a beam lock; `only_disarm` win with only Expelliarmus; `friend_duel` duel a friend or the club champion; `comeback` beat a rival after losing first; `petrify_cast` petrify an enemy in mid-cast; `untouched` win without being touched
<!-- /gen:notes -->

## 8. Spells (generated)

Effects are for rank 0 and 1. "Tier core" is built first and completely; "full" follows. Every spell has its own look, sound and behaviour, or it is cut and listed as a gap. *Subject* is the class whose rank improves the spell; what kind of magic it is (charm, curse, ...) stands in the second table and on the spell's page: "Charm. Practised in Transfiguration".
<!-- gen:spells -->
| Id | Name | Subject | By | Tier | CD s | Effect | Learned | Adept / Expert / Master |
|---|---|---|---|---|---|---|---|---|
| flipendo | Flipendo | defence | FH | FH | 2 | Knocks the target back, 1 damage | c1_wand; Barnaby 3 G | wall hit +2 / interrupts a cast / 3-block cone |
| diffindo | Diffindo | transfiguration | FH | FH | 3 | Cutting bolt, 4 damage; cuts ropes, webs and vines | c2_descent; Barnaby 6 G | 2 targets / cuts through shields / returns at half |
| expelliarmus | Expelliarmus | duelling | FH | FH | 5 | Target drops its held item | c2_defence; Barnaby 5 G | item flies to you / stagger unarmed / holds weapon 5 s |
| desmaius | Stupefy | defence | FH | FH, renamed in English by lang | 3 | 0.5 damage, push, Slowness IV 5 s | c5_breach; Barnaby 8 G (Defence 1) or Defence lesson 1 Exceeds | drops guard / interrupts / pierces to a 2nd target |
| protego | Protego | defence | FH | FH | 20 | 8 s dome, Resistance III, reflects projectiles | c2_defence; Barnaby 6 G | stops HPWW trails / perfect ward refunds half / covers a friend |
| petrificus_totalus | Petrificus Totalus | duelling | FH | FH | 20 | Freezes 7 s | c5_club; Barnaby 10 G (Duelling 1) | first hit does not free / next hit +4 / spreads at half time |
| patronus | Expecto Patronum | defence | FH | FH, renamed in English by lang | 45 | Your own animal (section 7.3) charges, dementors flee. With no enemy near it runs to your friend and says your last ping | c3_patronus (Defence lesson 2); Barnaby 15 G (Defence 2) | 120 ticks, radius 8 / circles you first / radius 10, heals friends |
| incendio | Incendio | charms | FH | FH | 2 | 3 damage, burns 5 s, lights candles, burns webs | c3_lights; Barnaby 7 G | target glows / harmless embers 3 s / jumps to 1 more |
| confringo | Confringo | duelling | FH | FH | 6 | Explosion, 10 damage, radius 3, no block damage | c5_club; Barnaby 20 G (Duelling 2) | waits on a block 1.5 s, or until a foe is within 3 / no self damage / smoke 2 s |
| sectumsempra | Sectumsempra | none | FH | FH | 8 | 6 damage and bleeding 8 s | quest hidden_page | never improves |
| crucio | Crucio | none | FH | FH | 15 | Wither II, Slowness III 6 s | cursed scroll in Voldemort's old camp: Defence Expert, or after the story | never improves |
| imperio | Imperio | none | FH | FH | 30 | Controls a creature 60 s | cursed scroll in the Restricted Section vault: Defence Expert, or after the story | never improves |
| avada_kedavra | Avada Kedavra | none | FH | FH | 120 | Kills, bosses take 20 | cursed scroll in the graveyard crypt: Defence Expert, or after the story | never improves |
| lumos | Lumos | charms | ours | core | 1 | Light 14 that follows you until cast again (Nox); survives other casts | c1_charms (Charms lesson 1) | shows secrets within 8 / spiders keep 5 away / cast while lit: the light flies ahead for 30 s |
| wingardium_leviosa | Wingardium Leviosa | charms | ours | core | 3 | Lift a prop or creature you look at and carry it up to 10 s; scroll moves it nearer | c1_charms (Charms lesson 1) | 13 s / floating target takes +25% / lifts a 2nd |
| depulso | Depulso | charms | ours | core | 3 | Strong push; hurls what you are carrying (4 damage where it lands) | Charms lesson 2 | 2 s / wall hit 3 damage / cone, 3 targets |
| accio | Accio | charms | ours | core | 3 | Pulls items within 12, a held weapon off a rack, your broom, or a light creature | c4_flying; Barnaby 12 G (Charms 2) | 18 blocks / pulls you a dropped wand / pulls 3 creatures |
| revelio | Revelio | charms | ours | core | 8 | Pulse 16 blocks: outlines secrets, marked props, creatures through walls 5 s | c2_clues; Barnaby 5 G | 24 blocks / shows hidden enemies / marks stay for friends |
| alohomora | Alohomora | charms | ours | core | 2 | Opens saga locks of your Charms rank, iron doors and trapdoors | Charms lesson 2 | level 2 locks / level 3 locks / opens doors for friends within 8 |
| colloportus | Colloportus | charms | ours | full | 12 | Holds a door shut 20 s; creatures cannot pass | scroll in the library | 30 s / door pushes back / 2 doors |
| silencio | Silencio | charms | ours | full | 15 | Target cannot cast for 4 s; breaks a cast in progress; creepers cannot explode, screamers go quiet | Charms exam Adept | 5 s / also slows / spreads to 1 |
| finite_incantatem | Finite Incantatem | charms | ours | core | 6 | Ends magic on you or the target: slowness, levitation, sizes, webs; an enemy summoner loses its helpers | Charms exam Adept | also poison / also weakness / everyone within 4 |
| aguamenti | Aguamenti | charms | ours | core | 4 | Water jet 1.5 s: puts out fire, fills cauldrons, pushes, slows burning foes; leaves no water | Barnaby 6 G | 2.5 s / hits 2 / soaked targets take +2 from cold |
| glacius | Glacius | charms | ours | full | 8 | Frost cone: Slowness III 3 s, freezes water into a path that melts after 20 s | quest light_fingers | 4 s / 5 s and brittle +2 / freezes 1 solid |
| lumos_solem | Lumos Solem | herbology | ours | full | 20 | Sunburst radius 6: 6 damage to undead, vines and dark creatures let go | Herbology lesson 3 | radius 7 / 8 damage / blinds 2 s |
| herbivicus | Herbivicus | herbology | ours | full | 10 | Grows plants in 3x3 one stage; flowers open along the ray | Herbology lesson 1 | 2 stages / 5x5 / also heals friends standing there 2 |
| orchideous | Orchideous | herbology | ours | full | 10 | Conjures a bouquet; a gift that saga people remember | quest sprouts_bouquet | more kinds / bees follow 10 s / never wilts |
| scourgify | Scourgify | charms | ours | full | 6 | Cleans webs, slime, dye, stench and nausea in 3 blocks | quest cleaning_day | 4 blocks / 5 / also polishes: gear repairs 2% |
| muffliato | Muffliato | charms | ours | full | 25 | 15 s: creatures notice you only within 3 blocks | scroll in the dungeon | 20 s / covers friend / 25 s |
| arresto_momentum | Arresto Momentum | charms | ours | core | 12 | 3 s of slow fall for everyone within 6; arrows and spells inside slow to a crawl | Flying lesson 2 | 4 s / 8 blocks / drops projectiles |
| ascendio | Ascendio | charms | ours | full | 8 | Launches you 9 blocks up, no fall damage from it; out of water 14 | c4_lake; Barnaby 8 G (Charms 1) | 11 / steer while rising / takes a friend |
| carpe_retractum | Carpe Retractum | charms | ours | full | 6 | Rope of light: pulls you to a solid block or a light target to you, 16 blocks | Duelling lesson 2 | 20 / 24 / swing |
| disillusionment | Disillusionment | charms | ours | full | 40 | You shimmer 10 s; creatures lose you unless you attack | secret moody_trunk | 12 s / 15 s / friend too |
| apparate | Apparate | charms | ours | full | 20 | Vanish and appear up to 24 blocks away where you look; not in fights with a Closed Gate rune | c6_bequest; Barnaby 40 G (Charms 3) | 32 / 15 s cooldown / takes a friend |
| point_me | Point Me | astronomy | ours | core | 1 | Wand tip points to the current objective for 5 s; cast again while it shows: to the nearest undiscovered secret | c4_maze; Barnaby 7 G (Astronomy 1) | distance shown / two secrets / 3 s trail to follow |
| reparo | Reparo | transfiguration | ours | core | 20 | Rebuilds marked broken things; repairs a held item by 15% | c5_lesson (Transfiguration lesson 1) | 20% / 25% / 35% and friend's armour |
| vera_verto | Vera Verto | transfiguration | ours | full | 30 | Non-boss creature under 20 max health becomes a small animal 5 s | Transfiguration lesson 3 | 6 s / 8 s / 10 s |
| duro | Duro | transfiguration | ours | full | 15 | A 3x2 stone screen rises before you for 6 s | Transfiguration lesson 2 | 8 s / 4x3 / can be pushed (Shaper) |
| geminio | Geminio | transfiguration | ours | full | 30 | A copy of you stands 6 s and draws attacks | Transfiguration exam Adept | 8 s / bursts for 3 / two copies |
| engorgio | Engorgio | charms | ours | full | 20 | Target 1.6x size and +20% damage for 10 s; on you or friends | Barnaby 12 G | 12 s / 1.8x / +2 hearts |
| reducio | Reducio | charms | ours | full | 20 | Target half size, -30% damage 8 s; you fit through small gaps | Barnaby 12 G | 10 s / -40% / 12 s |
| bombarda | Bombarda | transfiguration | ours | core | 10 | Breaks marked weak walls and rubble; else 5 damage, big knockback, radius 4 | quest bram_apology or Defence exam Expert | 6 / 7 / two charges |
| reducto | Reducto | duelling | ours | full | 7 | Narrow bolt, 7 damage, ignores shields, breaks conjured things | Duelling lesson 3 | 8 / pierces 2 / breaks boss armour marks |
| impedimenta | Impedimenta | defence | ours | full | 10 | Lays a line; the first 3 foes to cross it move at 30% for 4 s; stops a runner at once | Defence lesson 1 Outstanding or Barnaby 9 G | 5 foes / trips them / 2 lines |
| incarcerous | Incarcerous | defence | ours | full | 18 | Ropes root one target 4 s; it can still cast | quest wolfsbane; Barnaby 12 G (Duelling 2) | 5 s / also silences / ropes 2 |
| relashio | Relashio | defence | ours | core | 8 | Breaks any grip (vines, coils, webs, ropes, willow) on you or a friend; attackers let go | Herbology lesson 2 | throws them back / 5 s immunity / all within 4 |
| riddikulus | Riddikulus | defence | ours | core | 4 | Turns a boggart into something silly; other foes stop to laugh 1 s | quest boggart_cupboard | 1.5 s / 2 s / whole group |
| obliviate | Obliviate | charms | ours | full | 25 | Non-boss creature forgets you for 20 s | quest restless_portrait | 30 s / 2 targets / it wanders off |
| levicorpus | Levicorpus | duelling | ours | full | 14 | Hangs a target upside down 2.5 s; a brute shows its weak spot: next hit +4 | quest hidden_page | 3 s / +25% damage / items fall out |
| tarantallegra | Tarantallegra | duelling | ours | full | 14 | Target dances 3 s and cannot attack | Duelling exam Adept | 4 s / spreads / music |
| serpensortia | Serpensortia | duelling | ours | full | 30 | Conjures a snake that fights for you 15 s | Caspian (if trusted) or Duelling exam Expert | 20 s / poison / two snakes |
| protego_maxima | Protego Maxima | defence | ours | full | 60 | Plants a ward radius 5 for 12 s; enemy spells and arrows stop at it | c7_bell; Barnaby 30 G (Defence 3) | 14 s / 6 blocks / foes slowed at the edge |
| piertotum_locomotor | Piertotum Locomotor | transfiguration | ours | full | 90 | Two stone knights fight beside you for 30 s | c7_prepare; Barnaby 30 G (Transfiguration 3) | 40 s / three / shields for friends |
| episkey | Episkey | potions | ours | core | 12 | Heals 5 health on a friend you look at or yourself | c2_waking (Madam Pomfrey); Barnaby 8 G (Potions 1) | 6 / also stops bleeding / 8 |
| vulnera_sanentur | Vulnera Sanentur | potions | ours | full | 45 | Heals 14 over 6 s, stops bleeding, both must stand still | Potions exam Expert | 5 s / may walk / 18 |
| rennervate | Rennervate | potions | ours | core | 15 | Raises a downed friend at 12 blocks or clears stun | c1_troll; Barnaby 6 G | 16 blocks / with 6 health / two friends |
| immobulus | Immobulus | charms | ours | full | 14 | Everything small and flying within 8 hangs still for 5 s: pixies, bats, arrows, thrown things | quest pixie_outbreak | 6 s / 10 blocks / also enemy spells for 1 s |
| avis | Avis | charms | ours | full | 16 | Six birds circle you, each stops one projectile; cast again (Oppugno) and they attack, 1 damage each | Charms lesson 3 | 7 birds / they blind 1 s / 9 birds |
| flagrate | Flagrate | charms | ours | full | 3 | Draw a burning sign on a wall for 5 min; your friend sees it through walls within 32 | Barnaby 5 G | 10 min / 3 signs / choose the colour |
| sonorus | Sonorus | charms | ours | full | 30 | Your next chat line stands in large letters before everybody within 100 blocks; sleepers wake | c7_bell; Barnaby 5 G | 150 blocks / it echoes / whole castle |
| evanesco | Evanesco | transfiguration | ours | full | 10 | Removes a conjured thing, a barricade or a spilled potion you look at, 8 blocks | Transfiguration lesson 2 Exceeds or Barnaby 8 G | 12 blocks / conjured enemies too / all within 4 |
<!-- /gen:spells -->

Rules for all of ours:
- Extend FH `Spell` or `ProjectileSpell`; override `displayName()` and `icon()` to our namespace; define `spell.four_houses.<id>.desc` too, because FH's wheel hard-codes it.
- Test every target with FH `SpellRules.canAffect`. Nothing works on other players outside a duel except help.
- Blocks changed by a spell are temporary and remembered in saved data, so a restart restores them; change them inside `Protection.bypass`. Bombarda, Reparo and Glacius act on `#hogwarts_saga:fragile` and marked spots only.
- `cast` returns false when there is nothing to act on, so no cooldown is spent.
- The four dark spells are never taught, never improved, and need `spells/dark`, after the ending.
- **A bought scroll is never a mistake:** if a lesson or stage later teaches the spell, the price comes back with a small colour variant. The shop marks such scrolls "also taught in class".
- Pair spells within 3 s, by one or two casters: Leviosa then Confringo (+50% knock and +4), Incendio then Depulso (fire cone), Petrificus then Diffindo (shatter +5), Aguamenti then Glacius (freezes solid 3 s), Lumos then Patronus (double radius). The spell book marks partners.
- Enemy only: Fiendfyre (diadem) and Morsmordre (the mark).
- **Beam struggle:** starts at 50; each accepted tap adds 2.0 to 2.5 by Duelling rank; the rival pushes `push + growth x seconds`. Options in the settings: tap, tap on the pulse (each worth 4 taps, at most 2 a second), or hold (equal to 6.8 taps a second). By sum, all three can win FINAL at rank 0. Loss: 6 damage and thrown back, never death.

**Why carry more than two spells.** Ordinary enemies come in six kinds, each with one clear answer; everything else still works, only slower. Use them mixed in the maze, the vision, the gates and on patrols.
| Kind | Seen as | Clear answer |
|---|---|---|
| shielded duellist | Death Eater with a raised arm | Reducto, or disarm |
| caster | long wind-up | Silencio breaks it |
| runner | snatcher, spiderling | Impedimenta's line |
| swarm | pixies, spiders | Glacius; Immobulus in the air |
| brute | troll, skrewt | Levicorpus shows the weak spot |
| summoner | hooded, stands behind | Finite takes the helpers away |

On bosses, control lasts a quarter; size, animal and hanging spells stagger 10 ticks, at most every 5 s. But once per phase each boss has a marked moment (gold tell) in which the right control spell opens it for 30 ticks.

**How they look** (generated; `SpellPalette` has the colours). The spell's own colour always wins in the world. The subject's colour is only a thin second thread in the trail from Student on, and in the UI. A cast has four parts: pose and flash at the tip (4 to 6 ticks), flight, impact, what stays. Family before colour: bolts, blades, fields, threads, marks on the ground, effects on a body. **Test:** vfx makes one contact sheet of all impacts in grey at 16 blocks; any two fighting spells must be told apart on it.
<!-- gen:looks -->
| Id | Type | Main, core, edge | Shape | Motion | Impact burst | Stays |
|---|---|---|---|---|---|---|
| flipendo | Jinx | FF9A3C FFF1D0 8A3B00 | short hoop | tumbles end over end | shockring | dust ring 10 ticks |
| diffindo | Charm | F4F6FF FFFFFF 7C8CA8 | crescent | spins flat | cut_strokes | thin cut mark 20 ticks |
| expelliarmus | Charm | E0203A FFD6D6 6E0014 | two strands | corkscrew | sparkle | item arcs with a scarlet thread |
| desmaius | Charm | F23B2E FFFFFF 5E0A08 | thick comet | straight, heavy | impact | red haze 15 ticks |
| protego | Charm | 9CCBFF FFFFFF 2E5D9E | hex plates on a dome | light only where hit | hex_flash | crack lines show time left |
| petrificus_totalus | Curse | A9D8F2 F2FBFF 4B6E86 | narrow bar | snaps straight | stone_creep | grey-blue from the feet up |
| patronus | Charm | DDE8F5 FFFFFF 8FA9C8 | your animal | runs, then circles | heal | silver mist 40 ticks |
| incendio | Charm | FF7A1F FFF3B0 9E1C00 | ribbon | licks and curls | web_burn | embers 60 ticks |
| confringo | Curse | FFB020 FFF8DC 7A2A00 | bright seed | sinks slightly | explosion | smoke column 30 ticks |
| sectumsempra | Curse | 8E0F1E F2C9C9 2B0004 | none, strokes appear | three slashes on the target | cut_strokes | dark drops 60 ticks |
| crucio | Curse | C2183A FFFFFF 3A0010 | jagged line | flickers | shock_web | none |
| imperio | Curse | C9C13A FBFAD0 4E4A00 | thin smoke | drifts to the head | mist_ring | yellow-green eyes |
| avada_kedavra | Curse | 38E05A E9FFE9 003B10 | full-width flash | instant | green_flash | silence for 1 s |
| lumos | Charm | FFE9B0 FFFFFF C99A3A | star at the tip | hangs, breathes | sparkle | none |
| wingardium_leviosa | Charm | F2C14E FFFBE0 8A6410 | thread and motes | sways | feather_light | motes under the object |
| depulso | Charm | E8E8E8 FFFFFF 7D7D7D | flat disc | widens as it goes | shockring | grass bends 10 ticks |
| accio | Charm | 5AA0F0 E8F4FF 1F4C8A | streaks towards you | inward | sparkle | none |
| revelio | Charm | 3FD7DE E8FFFF 0C6E74 | sphere line | expands from you | revelio_wave | outlines 5 s |
| alohomora | Charm | D9A441 FFF3CF 6B4A0E | small key | turns once | key_click | none |
| colloportus | Charm | B98032 FFE7B8 55350A | bars | slam across the door | dust | bars stay with the spell |
| silencio | Charm | 9AA0A8 F0F2F4 3C4046 | band | closes at the mouth | mist_ring | band stays with the spell |
| finite_incantatem | Charm | F5F5EE FFFFFF 9C9A86 | coil | unwinds outwards | runes | threads fall 15 ticks |
| aguamenti | Charm | 4FA9D6 F0FCFF 1B5B7F | water ribbon | arcs and drops | water | drips 40 ticks |
| glacius | Charm | BFEFFF FFFFFF 4F93B0 | cone of shards | spreads low | frost | frost on blocks 60 ticks |
| immobulus | Charm | 6F86D8 E9EDFF 27357A | dotted sphere | stops everything inside it | dial | hanging dust 5 s |
| avis | Charm | F3E3B3 FFFFFF A98B45 | six birds | orbit, then dart | feather_light | feathers 40 ticks |
| flagrate | Charm | FF5A2A FFE0A0 7A1500 | drawn line | follows the wand tip | web_burn | the mark, 5 min |
| sonorus | Charm | E7C66B FFFFFF 7A6120 | three arcs | swell from the throat | note_sparks | none |
| lumos_solem | Charm | FFD34D FFFFFF D07A00 | dome | bursts upward | sun | warm light 40 ticks |
| herbivicus | Charm | 6FCF4F F0FFD8 2C6B18 | runners | creep along the ground | petals | flowers |
| orchideous | Charm | F08BB4 FFF0F6 8E2F58 | petal spiral | opens at the tip | petals | bouquet |
| scourgify | Charm | D6F3F7 FFFFFF 6FA7B3 | foam | rolls outward | bubbles | shine 20 ticks |
| muffliato | Charm | B7A8C9 F6F0FF 5C4B73 | ripples at head height | slow, even | mist_ring | ripples stay with the spell |
| arresto_momentum | Charm | A66BE0 F6EAFF 4A1F78 | dial on the ground | hands slow down | dial | slow motes |
| ascendio | Charm | C8D2DC FFFFFF 6A7886 | spiral | rises under you | dust | ring on the ground |
| carpe_retractum | Charm | FF8A2B FFF0D8 8C3D00 | whip | cracks, then tightens | sparkle | rope of light |
| disillusionment | Charm | C9E3D8 FFFFFF 6D8C80 | egg-white film | runs down from the head | glass_ripple | shimmer |
| apparate | Charm | 5B3A8C E9D9FF 1D0B33 | twist | folds inward | smoke_apparate | smoke at both ends 20 ticks |
| episkey | Healing | F6A15B FFF6E8 A4521A | single thread | sews | heal | stitch glint |
| vulnera_sanentur | Healing | E9C46A FFFDF0 8A6A1F | script lines | circle the wound | heal | letters fade 40 ticks |
| rennervate | Healing | F0525A FFFFFF 7E1118 | double ring | beats like a heart | pulse | warm glow 20 ticks |
| point_me | Charm | 4C7BE0 F0F5FF 1B357A | needle | swings and settles | none | needle hovers 5 s |
| reparo | Charm | 45B8AE F0FFFD 15605A | shards | fly back in order | runes | seams glow 20 ticks |
| engorgio | Charm | F27AC0 FFF0FA 8A2463 | swelling bubble | grows, pops | bubble_pop | none |
| reducio | Charm | C45FA0 FFE8F6 5E1C48 | shrinking frame | corners pull in | bubble_pop | none |
| obliviate | Charm | F2F4F0 FFFFFF A7ADA2 | soft fog | rolls over the head | mist_ring | fog 30 ticks |
| bombarda | Curse | C98A4A FFF0DA 5A3311 | heavy ball | bounces once | rubble | dust cloud 60 ticks |
| vera_verto | Transfiguration | 2FB59A E6FFF8 0E5546 | cube net | turns inside out | cube_turn | none |
| duro | Transfiguration | 9A9A92 EDEDE6 4B4B45 | stone teeth | push up from below | rubble | dust 20 ticks |
| geminio | Transfiguration | CFD6E2 FFFFFF 6D7688 | second outline | peels off sideways | glass_ripple | none |
| evanesco | Transfiguration | 7F8FA3 F4F7FA 2F3A48 | grid of holes | eats inward | hole_grid | empty outline 10 ticks |
| piertotum_locomotor | Charm | C9A548 FFF6D8 5D4710 | cracks of light | run up the statue | rubble | gold seams stay |
| reducto | Curse | 3C7BFF F2F7FF 0B2A78 | needle, three chevrons | very fast, straight | chevrons | sparks 10 ticks |
| impedimenta | Jinx | 2FC9C0 E6FFFD 0B5F5A | glyph line | writes itself on the ground | glyph_line | line stays with the spell |
| incarcerous | Charm | B08A56 F6E6C8 57401F | ropes | wrap from three sides | rope_wrap | ropes stay with the spell |
| relashio | Jinx | 9A3FD0 F6E3FF 40105E | sparks | snap outwards | shock_web | none |
| riddikulus | Charm | FF6FB0 FFFFFF 2F8FD0 | party streamer | loops | confetti | confetti 60 ticks |
| levicorpus | Jinx | 8FE3A0 F3FFF5 2C7A40 | hook | jerks the ankle up | impact | dangling thread |
| tarantallegra | Jinx | F0C030 FFFBE0 80600A | notes | hop along the ground | note_sparks | notes with the dance |
| serpensortia | Transfiguration | 3F8F4A E2FFE0 123F1A | coil of smoke | lands and rises | smoke_apparate | green smoke 20 ticks |
| protego_maxima | Charm | 5F8FE8 FFFFFF 1C3C86 | lattice | grows from the ground up | hex_flash | lattice stays with the spell |
<!-- /gen:looks -->

## 9. Bosses

Common rules (module bosses):
- Real damage to players uses damage type `hogwarts_saga:boss`, which ignores armour and enchantments, so a player from a rich world and a new one have the same fight. Resistance, Protego and the ward count; the Dragonhide Coat takes 20% off dragon fire and spells.
- **Wands beat swords.** Damage that is neither spell, bolt nor prop is limited to 2 per second per player, with a dull clang, a spark (`clang`) and one hint. The Sword of Gryffindor's marked moments are props and stand outside the limit. No hit takes more than 15% of a boss's health, props excepted.
- Health is 1.0 for one player, 1.6 for two, plus one more thing to attend to. Damage is the same.
- Tells speak the language of the lessons (7.1) and are never shorter than 16 ticks in chapters 1 to 3, 13 in 4 and 5, 11 in 6 and 7. Each has a pose, a sound and a ground mark. Damage is applied on the server tick that matches the animation.
- **Downed:** bosses registers with `Lethal` as `BOSS`. At 0 health you kneel 20 s; a friend holds use for 3 s or casts Rennervate. Alone: one second wind per attempt. All down: restart at the phase, 5 s later, items and drinks back.
- Drinking is limited to 3 bottles per attempt (`ALLOW_DRINK`). Food heals as usual.
- The arena closes softly (mist), opens on fail, win or leaving. Everything spawned carries the fight id and is removed by `abort()` and on server start.
- A camera moment of at most 6 s opens and closes each fight, skippable. A rematch has no story lines and runs from the menu.

| Boss | Health, length | Lesson | Phases and moves (damage) | Two players / alone | Reward |
|---|---|---|---|---|---|
| **troll** | 120, 2 to 3 min | read a wind-up, use the room | 1: slam (6), sweep (5), barrel throw (4). 2 at 60%: charges, breaks pillars (props). Leviosa on the club in its wind-up, then let go: 30. Lure under a chandelier and lift or cut the chain: 40; Ottilie shouts when it stands right | one lures, one lifts / the troll stands still 30 ticks after a miss | 3 G, troll club trophy |
| **basilisk** | 180, 4 min | do not look, listen | Gaze: looking at its open eyes for 1 s petrifies 3 s; its picture in the dark pools is safe. 1: rises from a pipe (bubbles first), bite (7), tail (5); lure the lunge into a pipe mouth: 20. At 60% the phoenix blinds it: it hunts by sound, sneaking hides you. The Sword comes when a player stands between the snake and the friend or the phoenix, or raises the friend; at the latest after 40 s. 2: venom pools (2 a second), lunge into the wall: stuck 60 ticks, Sword 20 each. End: fang into the diary | one watches the pool and pings, one strikes / the pool shows the next pipe | fang, 5 G |
| **dementors** | no health: 3 waves of 4, 6, 8, then the Host | protection first | Each has "hold"; Patronus fills it. Cold drains 1 a second within 5 blocks; three patients lose warmth. Two lamps recharge the Patronus twice as fast: Ottilie holds one, whoever you believed the other. The Host cannot be won here: the silver animal comes after 20 s | each guards a lamp / the lamp holders shout | 6 G, chocolate |
| **dragon** | not killed: three attempts at the egg | cover and movement | Chained radius 22. Fire cone (7, 24-tick tell, the throat glows; rock stops it), tail (6), wing gust, stamp. Rocks burn down after two fires. Lure with a thrown roast or a decoy. The third attempt opens only for a broom pass; Hooch lends one if needed | one on the broom as bait, one takes the egg / the decoy lasts 12 s | golden egg, 8 G, scale in rematch |
| **voldemort_return** | cannot be beaten; 150 s | survive | 1: green bolts from behind graves (8), Death Eaters watch. 2: Crucio chain (3 a second, broken by a friend, Bram or Relashio). 3: beam struggle NORMAL. Then the cup glows for 40 s | lines of fire split / Bram draws one line | - |
| **nagini** | 240, 4 min | be hunted | 1 as Ottilie: notice what is wrong. 2: moves in the walls, strikes from holes (6 and poison 3 s); light and dust show where; the real Ottilie arrives and her shout makes it flinch. 3: coils one player (break with Relashio, a friend, or 6 taps). Severed by the Sword at the end | the free one cuts the coil / Lumos makes her flinch once every 20 s | scale, 12 G |
| **voldemort_final** | 420, 6 to 7 min | everything | Opening: Crane falls. 1 duel: triple bolts (4), shield (below), smoke steps. 2 school: statues and a fire snake; friends call out. 3 anger: Avada line with a 26-tick tell; only cover, sidestep, ward in the first 5 ticks or Protego; a hit downs you. Every fourth curse curves away from the wand's true master. 4: he walks; struggle FINAL; the wand turns; disarm him with Expelliarmus while he staggers | roles swap when he marks one of you / the friend you helped most shields once | Elder Wand choice (keep, break, return to the white tomb), 25 G |

**Every gate has a way that the story itself gave you** (generated, checked).
<!-- gen:gates -->
| Boss | What blocks you | Ways through |
|---|---|---|
| troll | stands up again | prop:club, prop:chandelier, bolt |
| basilisk | skin turns bolts in phase 1 | prop:pipe mouth, bolt, spell:diffindo |
| basilisk | gaze | prop:pools, prop:sneaking |
| dementors | the Host | spell:patronus |
| dragon | fire | prop:rocks, spell:protego |
| voldemort_return | the chain | prop:friend, prop:Bram, spell:relashio |
| nagini | coils | prop:friend, prop:six taps, spell:relashio |
| nagini | end of the fight | item:four_houses:godric_gryffindor_sword |
| voldemort_final | shield | ward, bolt, spell:diffindo, spell:reducto |
| voldemort_final | fire snake | prop:fountains, spell:aguamenti |
| voldemort_final | end of the fight | spell:expelliarmus |
<!-- /gen:gates -->
The final shield breaks at 8 points: Reducto 8, a perfect ward's return 8, a pair spell 8, Diffindo 4, the bolt 1.

**Length on paper** (generated). A story-only player: rank 0, bolt plus story spells on cooldown, 60% hits, times the share of the fight in which the boss is open. The check fails beyond 25% off the plan. It says nothing about fun, and must be replaced by measured times.
<!-- gen:bosstime -->
| Boss | Health | From props | Open | Fixed s | Planned s | Computed, one | Computed, two |
|---|---|---|---|---|---|---|---|
| troll | 120 | 70 | 0.55 | 90 | 150 | 138 | 128 |
| basilisk | 180 | 120 | 0.40 | 170 | 240 | 226 | 214 |
| nagini | 240 | 48 | 0.40 | 120 | 240 | 222 | 202 |
| voldemort_final | 420 | 60 | 0.35 | 160 | 390 | 379 | 335 |
<!-- /gen:bosstime -->

**Dark pools.** Water does not reflect entities. `Fx.reflect` draws the snake a second time, mirrored in height about the surface, colder and rippled, clipped to the 5 x 5 basins, within 24 blocks. vfx builds this prototype before bosses builds the fight. Where it cannot be drawn, a glyph of eye and coil slides over the pool with the same place and facing.

**Voldemort's end.** No noise in the last phase except wind. He falls like a man, with a card that says nothing. Why he loses is said in one line of ours: the wand remembers who took it from Caspian, who took it from Dumbledore. Dumbledore's portrait has explained that rule in c6_bequest.

**After the ending:** rematches take modifiers from a list (faster tells, no second wind, moves of two bosses mixed, bolt only), each with a trophy and the pair's best time. The Room builds five short chambers from pieces of lessons, enemies and puzzles in three difficulties. Once in seven Minecraft days a rival waits in the club with a new habit. The rewards are looks, titles and things for the Room, never power.

## 10. Creatures (generated)
<!-- gen:creatures -->
| Id | Owner | Stats | Where | Idea |
|---|---|---|---|---|
| thestral | creatures | 40 hp, tame | forest thestral clearing | nobody sees it before c5_tower; then second flying mount |
| centaur | creatures | 60 hp, neutral | centaur circle | answers in riddles, shoots a warning arrow first |
| unicorn | creatures | 50 hp, shy | unicorn glade | flees sprinting players; gives a tail hair once per player |
| bowtruckle | creatures | 6 hp | bowtruckle tree, wand-wood trees | sits on your shoulder, picks one lock per 10 min |
| cornish_pixie | creatures | 6 hp | Defence class, tower eaves | steals hats, lifts items; swarm of 5; Immobulus |
| boggart | creatures | 30 hp | wardrobes, maze | takes the shape of the last boss that beat you; Riddikulus |
| phoenix | creatures | immortal | headmaster office | heals once a day; song in c6 |
| house_elf | creatures | 20 hp | kitchens | cooks, gives food, clean lines |
| ghost | creatures | immortal | castle corridors | Nearly Headless Nick, the Bloody Baron, the Fat Friar, the Grey Lady, Myrtle: each two lines per chapter, set paths through walls |
| owl | creatures | 6 hp | owlery, post | carries letters, lands on the arm |
| student | creatures | 20 hp, immortal | corridors, halls | 12 looks, walk timetables, react to spells and house points |
| merperson | creatures | 30 hp | lake | guards in c4_lake |
| grindylow | creatures | 10 hp | lake | grabs ankles, Relashio |
| fire_crab | creatures | 24 hp | Hagrid's pen, rocky forest edge | jumps back by its own blast |
| fluffy | creatures | 150 hp | locked third-floor corridor (secret) | sleeps to music |
| giant_squid | creatures | scenery | lake | lifts the boat at c1_crossing; passes the Slytherin windows; rescues who drowns |
| whomping_willow | forest | immortal | willow | see section 5.5 |
| knight_statue | magic | 40 hp | Piertotum Locomotor, castle niches | allied construct |
| conjured_serpent | magic | 12 hp | Serpensortia | allied or enemy |
| peeves | creatures | immortal | corridors, at most once in 10 min | drops water and chalk, sings a new rude couplet about your last failure; flees from the Baron, Riddikulus or Silencio; fights for you in c7 |
| fang | creatures | 40 hp, immortal | Hagrid's hut, forest | drools, hides behind you; shows where not to go |
| blast_ended_skrewt | creatures | 40 hp | maze, Hagrid's pen later | fires backwards, flies forwards; only its underside is soft |
| aragog | creatures | cannot be fought | webbed hollow | blind; answers two questions, then allows his children to eat you |
<!-- /gen:creatures -->
FH's troll, dementor, acromantula, hippogriff, niffler and Death Eaters are used as they are for ordinary encounters. Hagrid's hippogriff is Buckbeak; `creature.hippogriff.friend` fires from FH's own trust. Creatures also owns the students: routes `npc.student.<route>`, at most 14, timetable by `SchoolTime`, away in fights and in chapter 5's evenings.

**Bodies** (generated; heights and lengths in blocks).
<!-- gen:bodies -->
| Id | Height x length | Silhouette | Colours | Idle | Signature | Voice, or origin for bosses |
|---|---|---|---|---|---|---|
| thestral | 2.6 x 3.2 | horse of bones under a tent of leather wings | 1C1A20 3A343C E8E8E0 | tail flicks at flies that are not there | folds its wings like an umbrella | dry breath, no neigh |
| centaur | 2.8 x 2.6 | wide chest, bow taller than you | 5A3A26 8C6A48 C9B28A 2A2F3A | looks up, not at you | nocks an arrow without looking | low hum, hooves on moss |
| unicorn | 2.2 x 2.6 | narrow deer-horse, one straight horn | F4F2EA D8D4E8 B9C7D8 | lights the grass it stands on | turns one ear to you, then all of itself | glass chime |
| bowtruckle | 0.4 x 0.2 | twig with elbows | 6B7A3A 8FA04E 3E2C1C | pretends to be a twig, badly | picks a lock with both arms | tiny creak |
| cornish_pixie | 0.5 x 0.6 | all ears and wings | 2F6FD6 6FA8F5 F5D24A | hangs upside down from lamps | pulls hats | giggle, too fast |
| boggart | 2.2 x 1.2 | cupboard smoke with joints that bend the wrong way | 14121A 3B3346 8A7FA0 | rattles its door | folds into a shape | wood knocking |
| phoenix | 1.0 x 1.8 | long tail, small head | D8341C F59A23 FFE08A 6E1010 | burns a feather and watches it | sings; light rises | three falling notes |
| house_elf | 1.0 x 0.5 | ears like sails, tea towel | B99B7E E6D9C0 6B5140 | polishes what is already clean | vanishes with a snap | squeaky courtesy |
| ghost | 1.9 x 0.6 | the person, slightly tilted | C9D6E6 8FA4BF | drifts through the same wall every hour | bows with the head in its hand (one of them) | voice from another room |
| peeves | 1.3 x 0.7 | upside-down jester with a bell tie | E8E2F0 E05A3C F2C14E 4A3A6A | sits on chandeliers | throws what is nearest | raspberry |
| owl | 0.6 x 0.5 | round, neckless | 8A6A48 E9DCC0 3A2A1C F0B030 | turns its head too far | lands on your arm | soft hoot |
| student | 1.7 x 0.6 | robe, scarf, one odd thing each | house colours | reads while walking | waves at house friends | murmurs |
| fang | 1.2 x 1.7 | huge, loose, sorry | 4A3A30 7A6450 1E1814 | drools | hides behind you | one deep bark |
| merperson | 2.4 x 2.8 | spear, long hair, eel tail | 4F6B5C 8FA58C C9B98A | combs a weed | circles, then points down | whale-like click |
| grindylow | 0.8 x 1.0 | horns and long fingers | 6F9A5A B8C88A 2E4A34 | peers over an edge | grabs an ankle | bubbles |
| blast_ended_skrewt | 1.0 x 2.6 | armoured, eyeless, too many legs | 8C8478 4A4238 FF7A2A | drags itself in the wrong direction | fires from the back, flies forward | hiss, bang |
| fire_crab | 0.9 x 1.2 | jewelled tortoise shell | 2F8C7A D0A030 E0503A | basks | turns its back on you: run | pilot light |
| aragog | 3.2 x 5.5 | blind white eyes, legs over the edge of the light | 2A221C 5C4A38 D8D8D0 | does not move at all | speaks; the web trembles | slow, dry, polite |
| fluffy | 3.4 x 4.0 | three heads that disagree | 3A2C24 6E5440 B03A2A | two sleep, one listens | all three yawn in turn | three growls, one lullaby |
| giant_squid | 3 x 14 | a shadow, then one arm | 5A3440 8C5A60 F0E0C8 | drifts past the green windows | lifts a boat gently | pressure, no voice |
| whomping_willow | 14 x 9 | fists on a post | 5A4A38 7C8A4A 2E241A | shakes off a bird | slams | wood groan, whip crack |
| knight_statue | 2.3 x 0.9 | full plate, chipped nose | 8A8A84 5C5C58 C9A548 | stands | salutes, then walks | stone on stone |
| conjured_serpent | 0.5 x 2.4 | S-curve, raised head | 2F5A34 A8C070 | tastes the air | strikes from the coil | hiss |
| troll | 3.6 x 1.8 | FH's troll, broader; club trails on the ground | 7A8574 A39A7C 4A3C30 | scratches with the club | looks at the club it just lost | FH troll design, repainted |
| basilisk | 2.5 x 26 | 13 linked segments that follow a path; blade crest | 1F3A28 4E7A48 D8D2A8 F2D038 | slides through its own coils | rises out of a pipe; after the blinding, milky scars | new |
| dementor | 2.8 x 1.0 | FH's dementor, longer sleeves, no feet | 14161C 2B3038 7A8690 | turns before you do | breathes in | FH dementor, repainted |
| dragon | 4.2 x 13, wings 18 | chained neck, torn wing | 5A3A22 8C5A2E F07A1E 2A1A14 | tests the chain | throat glows for the 24 ticks of the tell | new |
| nagini | 1.4 x 9 | thick patterned rope | 5C5A32 8A7A48 5A3A5C | lies across a doorway | speaks with somebody's voice, mouth shut | new |
| voldemort | 2.3 x 0.7 | very narrow, sleeves longer than the arms | D9D6CC 141A16 7A1E22 | feet never quite touch the floor | in the last phase he walks, and the robe stops moving | new |
| death_eater | 1.9 x 0.6 | FH's, plus three mask patterns | 18181C C9C4B4 5A5A66 | stands too still | smoke step | FH design, repainted |
<!-- /gen:bodies -->
FH's design is the body design: our boss troll, dementors and Death Eaters are the same people, larger and more detailed; FH textures that appear beside ours are repainted with the ramp of section 14, under its MIT notice. Always 16 pixels to a block. Texture width: 128 up to 2 blocks, 256 up to 6, 512 for dragon, basilisk and willow (split into parts if a box does not fit). Every model comes with rendered pictures from the front, the side and in its signature pose.

**People.** `SagaNpc` (story) extends FH's `WizardEntity`, which the wand ceremony needs, but has its own entity type and our renderer with skins from our jar; never FH's skin field, which downloads from the internet. One shared rig with extra bones for hair, collar and one prop.
| Person | Seen at 20 blocks | Colours | Habit |
|---|---|---|---|
| Ottilie | scarf too long, satchel, untidy bun, toad | copper, ink blue, oat | leans forward; counts on her fingers |
| Caspian | high collar, silver pin, very straight | black, silver, green | arms folded; looks at the door |
| Bram | broad, jersey over the shirt, plaster on his nose | yellow or house colour, mud | throws and catches something |
| Crane | tall, stooped, grey-green coat, gloves he never takes off | lichen, bone, brown | hand to his wrist when he lies |
| Imogen | keys, badge, tired eyes, very upright | navy, brass | ticks people off a list |
| Luna | radish earrings, no shoes | pale yellow, sky | looks beside you |
| Lupin | patched cardigan, one lantern | brown, grey | rubs his eyes |
| Snape | a black column | black, sallow | turns, and the cloak follows late |
| McGonagall | tall hat, square glasses | bottle green, tartan | eyebrow |
| Dumbledore | long beard, moon spectacles; from chapter 5 one black hand | plum, silver | hums |
| Umbridge | small, round, bow | pink on pink | small cough |
| Lucan Rook | Caspian, thirty years colder; mask in his hand | black, silver | never raises his voice |
| Voldemort | see above; frost creeps in from the edges of his subtitles | bone on black-green | too still |
Students: 12 looks from 6 hair shapes, 4 skin tones, house scarf and one odd thing each.

## 11. Brooms and Quidditch

### 11.1 Flight
Rider's client moves, server checks, as in FH. Base: the sample mixin, tuned by a simulator (maths only):

| Broom | Cruise | 60 degree dive | 45 degree climb | Coast |
|---|---|---|---|---|
| Shooting Star | 9 m/s | 16 | 6 | 15 blocks |
| Nimbus 2000 | 14 | 25 | 9 | 24 |
| Nimbus 2001 | 19 | 34 | 13 | 33 |
| Firebolt | 26 | 46 | 18 | 45 |

- The broom follows your look at 35% of the error, at most 9 degrees a tick; velocity follows the broom at 25%. Bank up to 42 degrees, camera takes 35% of it, field of view up to +10. Both can be switched off.
- Boost (Ctrl), for everybody: x1.35 for 1.5 s, refill 8 s; speed limit x1.8 of the broom always.
- Hover: no input for 10 ticks: drift under 0.02, gentle bob. Space rises, sneak dismounts.
- Landing: below 4 blocks and under half speed the nose lifts and you settle. Dismount below 10 blocks, for everybody: slow fall until you touch the ground, no damage, set on the server. Higher: Arresto or a normal fall.
- **The item never leaves the inventory.** Dismounting only removes the entity. Never give an item on dismount, crash, death or logout. B looks for a broom item in the inventory, the last ridden kind first, and runs FH's own spawn-and-ride; again puts it away. It refuses, with a reason, when there is none, when you already ride, in a lesson that does not fly, in a fight without broom, or indoors. A Master's broom comes at once, even while falling. **Test:** 20 rides, a crash, a logout in the air: exactly one broom.
- Crash: FH's rule, halved from Flying Expert.
- **Server check.** FH compares one tick's movement with `maxSpeed x 3 + 1` and calls `ejectPassengers` at once. Ours: the limit uses `maxSpeed x 2.5`, and a `@WrapOperation` on that call counts instead: fewer than three violations in 20 ticks do nothing, three put the broom back to its last good place with `ClientboundMoveVehiclePacket`. Never throw a rider off. Keep FH's no-gravity flag, or vanilla's floating check bites. Test on a dedicated server with 150 ms delay and a 500 ms freeze; single player skips part of the check.
- Flying ranks change the turn cap (9, 9.5, 10, 10.5, 11) and the boost (7.1), and give +3, 6, 10, 15% cruise.
- Look: wind streaks from 60% of cruise, vapour from the twigs in a dive, wind loop (replaces FH's), leaves near trees, water spray within 3 blocks of the lake. FH's four broom models are kept and repainted.

### 11.2 Quidditch
4 minutes, or the Snitch. Field: x 200 to 260, z -50 to 50, ceiling y 110. Teams of **5**: Seeker, Keeper, Beater and two Chasers, because passing is what Chasers do. Seven is the full side; the board says why we play small. Empty places are bots, so one player is enough and two may play together or against each other. If nine bots cost more than their share of the tick, a server falls back to 4 a side. Choose the role at the crate, change it at each goal.

| Ball | Rule |
|---|---|
| Quaffle | touch to take, use to throw (0.9 to 1.6 blocks a tick by charge), Y passes to your fellow Chaser with a lead mark, steal by flying into the carrier within 1.5 blocks. Goal 10 |
| Bludgers (2) | home on the leading team's nearest player; hit: 1.5 s without control and Quaffle lost, no damage. Beaters strike them with use |
| Snitch | appears after 75 s, visible 24 blocks (glow for the Seeker path). Stay within 2 blocks for 1.2 s in total. 150 points, ends the match |

To keep the Snitch from deciding every match, bots play at a level that keeps scores within 60, and the rival Seeker needs 60 to 120 s after it appears. Bots use the same flight function on the server with simple targets.
**The short form** in c3_match: first to 30 or 2 minutes, no Snitch, one role.
**The feeling:** tunnel, whistle, banners in both house colours; stands with card crowds that jump at goals (display models, no ticking entities); Lee Jordan as text and mumbling, about 60 original lines tied to events, partial to your house and stopped by McGonagall; 2 s of slow camera for whoever catches the Snitch, on their own client only.
**Prizes:** house points 20 for a win, 5 for a played match. The ladder on the changing-room wall shows the three houses, how they play and your record. Beat each once in full matches: the cup, and **a Firebolt**, once per player.

## 12. Items and economy

### 12.1 Items (generated)
<!-- gen:items -->
| Id | Owner | Name | Source | Recipe | Use |
|---|---|---|---|---|---|
| acceptance_letter | core | Acceptance Letter | owl on first join; /saga letter | - | read: travel to Hogwarts, start of the story |
| mirror_shard | story | Half of a Cracked Mirror | c1_mirror | - | shows your friend's direction; keeps six pictures; cracks once for each destroyed piece; soulbound until c7_forest |
| mirror_frame | story | Empty Mirror Frame | c7_forest | - | keepsake, wall-placeable |
| basilisk_fang | bosses | Basilisk Fang | basilisk | - | destroys relics; does not wear out |
| nagini_scale | bosses | Nagini Scale | Nagini | - | ingredient; wall trophy |
| dragon_scale | bosses | Dragon Scale | chapter_4 bundle, secret dragon_eggshell, dragon rematch | - | ingredient for the dragonhide coat |
| golden_egg | story | Golden Egg | c4_dragon | - | screams in air, sings under water |
| da_coin | story | Club Coin | c5_recruit | - | right-click: calls your friend (join prompt) |
| duelling_medal | story | Duelling Medal | c5_tournament | - | trophy |
| order_medal | story | Order Medal | c7_dawn | - | trophy, wearable pin |
| house_cup | magic | House Cup | c7_dawn; every 500 house points after it, or off the story | - | block, shows the winning colours |
| portkey | core | Old Boot | craft; c1_station | L_L/LEL/LLL L=minecraft:leather E=minecraft:ender_pearl | hold 2 s: same as /hogwarts, both ways |
| wandmakers_bench | magic | Wandmaker's Bench | craft; Ollivander 2 G | SAS/WWW/P_P S=minecraft:stick A=minecraft:amethyst_shard W=#minecraft:planks P=minecraft:dark_oak_log | block: wood + core + 3 sanding strokes = FH wand with its own look |
| wand_core_unicorn_hair | magic | Unicorn Tail Hair | unicorn glade (gift), Ollivander 4 G; craft | _S_/SGS/_S_ S=minecraft:string G=minecraft:ghast_tear | wand core |
| wand_core_dragon_heartstring | magic | Dragon Heartstring | dragon rematch, Ollivander 4 G; craft | _B_/BMB/_B_ B=minecraft:blaze_powder M=minecraft:magma_cream | wand core |
| wand_core_phoenix_feather | magic | Phoenix Tail Feather | headmaster's phoenix (gift), Ollivander 4 G; craft | _G_/GFG/_G_ G=minecraft:gold_nugget F=minecraft:feather | wand core |
| broom_twigs | magic | Broom Twigs | craft; forest | TTT/TST T=minecraft:stick S=minecraft:string | broom repair and recipes |
| broom_kit | magic | Broom Servicing Kit | craft; Mirabel 1 G | _H_/LTL H=minecraft:honeycomb L=minecraft:leather T=hogwarts_saga:broom_twigs | +10% boost length for 10 minutes |
| house_scarf | magic | House Scarf | c1_sorting; craft | WWW/W_W W=#minecraft:wool | head-slot scarf in your house colours, rank glow |
| school_robe | magic | School Robe | Gladrags 1 G; craft | B_B/BWB/BBB B=minecraft:black_wool W=#minecraft:wool | chest slot, house lining, trim shows Masteries |
| invisibility_cloak | magic | Cloak of Invisibility | secret mirror_room | - | hold use: creatures and players cannot see you; drains a 30 s meter |
| marauders_map | magic | The Marauder's Map | c3_map | - | section 12.5 |
| chocolate_frog | magic | Chocolate Frog | Honeydukes 5 S; c3_truth | - | hops away once, then food and a card; ends dementor chill |
| frog_card | magic | Famous Wizard Card | chocolate frogs | - | 24 cards, album page in the journal, no duplicates until complete |
| butterbeer | magic | Butterbeer | Three Broomsticks 3 S | - | 4 food, warmth 60 s: slower dementor drain |
| pumpkin_juice | magic | Pumpkin Juice | Great Hall tables; craft | shapeless minecraft:pumpkin minecraft:sugar minecraft:glass_bottle | 5 food |
| every_flavour_beans | magic | Every-Flavour Beans | Honeydukes 2 S | - | random tiny effect with a comment |
| gillyweed | mastery | Gillyweed | greenhouse; c4_lake | - | water breathing and swim speed 4 min |
| mandrake | mastery | Mandrake | greenhouse pot, Herbology 2 | - | thrown: stuns 2 s in 4 blocks |
| snare_seed | mastery | Snare Seed | Herbology rank 4 | - | roots enemies 4 s |
| earmuffs | mastery | Earmuffs | greenhouse; craft | WIW/W_W W=minecraft:pink_wool I=minecraft:iron_ingot | protects from mandrake cry and banshee |
| star_chart | mastery | Star Chart | Astronomy 1 | - | shows the next secret's direction, 60 s cooldown |
| remembrall | magic | Remembrall | Hogsmeade 2 G | - | glows red when a finished lesson, note or reward is waiting |
| time_turner | story | Time-Turner | c3_truth (lent); broken after c3_shore | - | used once in c3_shore; the broken one replays any chapter's boss or scene as a memory after the ending |
| deluminator | magic | Deluminator | c6_bequest parcel | - | takes the light of lamps within 12 and gives it back |
| quaffle | magic | Quaffle | Quidditch shed | - | match ball |
| golden_snitch | magic | Golden Snitch | first match win | - | trophy; shows your best flying time |
| quidditch_crate | magic | Quidditch Crate | pitch; craft | LLL/LQL/LLL L=minecraft:oak_log Q=minecraft:leather | block: starts a match anywhere on the pitch |
| owl_post_box | magic | Owl Post Box | craft; owlery | _F_/PCP/PPP F=minecraft:feather P=#minecraft:planks C=minecraft:chest | block: send letters and up to 9 stacks to a friend; holds undelivered rewards |
| enchanted_letter | magic | Letter | craft | shapeless minecraft:paper minecraft:feather minecraft:ink_sac | write, address, give to an owl |
| howler | magic | Howler | Zonko's 1 S | - | a letter that shouts |
| extendable_ears | magic | Extendable Ears | Zonko's 5 S | - | hear talk behind a door, marks people through walls 10 s |
| dungbomb | magic | Dungbomb | Zonko's 2 S | - | cloud that lures and distracts, NPCs complain |
| decoy_detonator | magic | Decoy Detonator | Zonko's 5 S | - | runs off making noise, draws guards |
| polyjuice_potion | magic | Polyjuice Potion | c6_relics (cup); brew | cauldron | look like a chosen saga person for 5 min |
| felix_felicis | magic | Felix Felicis | Potions Master | cauldron | 3 min: windows in lessons and fights are wider, one deadly blow misses |
| amortentia | magic | Amortentia | brew | cauldron | creatures follow you 60 s; the smell line is personal |
| veritaserum | magic | Veritaserum | brew | cauldron | one extra honest line from a saga person |
| draught_of_peace | magic | Draught of Peace | brew | cauldron | clears dementor chill and calms creatures 60 s |
| dragonhide_coat | magic | Dragonhide Coat | craft | SLS S=hogwarts_saga:dragon_scale L=minecraft:leather_chestplate | armour; dragon, fire and spell damage -20%, in boss fights too |
| pensieve | castle | Pensieve | headmaster office; after the ending | - | block: watch seen scenes again |
| floating_candle | castle | Floating Candle | craft 8 | _C_/_G_ C=minecraft:candle G=minecraft:glowstone_dust | block, hangs in the air |
| house_banner_gryffindor | castle | Gryffindor Banner | craft | WWW/WGW/_S_ W=minecraft:red_wool G=minecraft:gold_nugget S=minecraft:stick | block |
| house_banner_hufflepuff | castle | Hufflepuff Banner | craft | WWW/WGW/_S_ W=minecraft:yellow_wool G=minecraft:gold_nugget S=minecraft:stick | block |
| house_banner_ravenclaw | castle | Ravenclaw Banner | craft | WWW/WGW/_S_ W=minecraft:blue_wool G=minecraft:gold_nugget S=minecraft:stick | block |
| house_banner_slytherin | castle | Slytherin Banner | craft | WWW/WGW/_S_ W=minecraft:green_wool G=minecraft:gold_nugget S=minecraft:stick | block |
| niffler_treat | creatures | Shiny Button | craft 4 | shapeless minecraft:gold_nugget minecraft:iron_nugget | lures nifflers without a coin |
| creature_whistle | creatures | Silver Whistle | Creatures rank 2 | - | calls your hippogriff |
| sketchbook | creatures | Creature Sketchbook | Creatures 1 | - | watch a creature 5 s to sketch it; opens FH's bestiary page |
| goblet_slip | story | Burnt Signature | c4_graveyard | - | the strip from your own letter; journal page |
| mandrake_restorative | story | Mandrake Restorative | c2_remedy | - | wakes Ottilie; then used up |
| sealed_snitch | story | Sealed Snitch | c6_bequest | - | will not open; warm in the hand near the forest edge; opens in c7_forest |
| resurrection_stone | story | The Stone | c7_forest; afterwards in the leaves of the clearing | - | hold: a pale figure stands beside you for 10 s, once a day |
| dress_robe | magic | Dress Robe | c4_ball; Gladrags 1 G | - | chest slot, cosmetic, house lining |
| treacle_tart | magic | Treacle Tart | Great Hall plates | - | 6 food |
| shepherds_pie | magic | Shepherd's Pie | Great Hall plates | - | 8 food |
| sunday_roast | magic | Sunday Roast | Great Hall plates | - | 10 food |
| sherry_trifle | magic | Trifle | Great Hall plates | - | 6 food |
| porridge | magic | Porridge | Great Hall plates | - | 5 food |
| pumpkin_pasty | magic | Pumpkin Pasty | Honeydukes 2 S; trolley | - | 6 food |
| enchanted_ceiling | castle | Enchanted Ceiling | craft 8 | GGG/GEG/GGG G=minecraft:glass E=minecraft:ender_eye | block: a roof from outside, open sky from inside |
| portrait | castle | Moving Portrait | Zonko's 10 S | - | block, three sizes; heads follow you, sleep at night |
| school_trunk | castle | School Trunk | dormitory; craft | LLL/LCL/III L=minecraft:leather C=minecraft:chest I=minecraft:iron_ingot | block, 27 slots of your own, the same content in every trunk you own |
<!-- /gen:items -->
Recipe notation: rows divided by `/`, `_` empty. guide's generator writes `design/recipes.json` into data for all modules and one unlock advancement per recipe under `recipes/`, with one has-item criterion for each main ingredient. The two-mod items (FH's 13 spells' scrolls, wands, brooms, relics, potions, coins; HPWW's letter, guide, table, 3 cores, 27 wands) are added to the tab by core at runtime, HPWW's from its own loot tables.

Potions we add to the cauldron (ingredients, stirring as in FH: H clockwise, A anticlockwise):
| Id | Ingredients | Stir | Needs |
|---|---|---|---|
| draught_of_peace | 2 allium, 1 honeycomb, 1 glow berries | HHAA | Potions Student |
| polyjuice_potion | 2 fern, 1 slime ball, 1 string, 1 leather | AAHAA | Adept, or the chapter 6 scene |
| amortentia | 2 poppy, 1 sweet berries, 1 pink petals, 1 sugar | HAHAH | Adept |
| veritaserum | 1 ghast tear, 1 glow ink sac, 1 white tulip | HHHHH | Expert |
| felix_felicis | 1 golden apple, 2 glowstone dust, 1 rabbit foot, 1 honey bottle | HAAHHAAH | Master |

### 12.2 Money
1 galleon = 17 sickles = 493 knuts. All amounts below in galleons (G) and sickles (S).

| Income | Amount |
|---|---|
| Story | 2 at the station, then 3, 5, 6, 8, 10, 12, 25 with the chapter bundles: 71; three relics: 6 |
| Side quests | 33 |
| Quidditch | 2 for each of the first three wins, then 5 S |
| Creatures | FH drops |
| Repeatable income in Hogwarts | at most 3 per player and Minecraft day, then small change |

| Spending | Price |
|---|---|
| Brooms | Shooting Star 4 (given in ch 2), Nimbus 2000 15 (given in ch 4), Nimbus 2001 30, Firebolt 80 (or the cup) |
| FH scrolls, all taught by the story in the end | Flipendo 3, Expelliarmus 5, Protego 6, Diffindo 6, Incendio 7, Stupefy 8, Petrificus 10, Patronus 15, Confringo 20. Price refunded when taught; brooms are taken back at full price when the story gives the same one |
| Our scrolls | Flagrate 5, Aguamenti 6, Evanesco 8, Impedimenta 9, Engorgio 12, Reducio 12 |
| Taught by the story, for explorers | Revelio 5, Sonorus 5, Rennervate 6; with a rank: Point Me 7, Ascendio 8, Episkey 8, Accio 12, Incarcerous 12, Protego Maxima 30, Piertotum Locomotor 30, Apparate 40 |
| Small things | butterbeer 3 S, frog 5 S, beans 2 S, pasty 2 S, Howler 1 S, dungbomb 2 S, detonator 5 S, ears 5 S, portrait 10 S, Remembrall 2 G, robe 1 G, dress robe 1 G, kit 1 G, cores 4 G, bench 2 G |

A player who does everything earns about 116 G before creature drops and repeats. The two best brooms and the scrolls the story does not give (52) cost 162 G, so money matters to the end. No story step costs money. Our shops need more than FH's shop screen can do (rank, stock, refund): magic has its own, a ledger with real coins, in our look.

Chapter bundles (per player, in `Rewards`, id `bundle:<name>`): `chapter_1` 3 G, 3 chocolate frogs · `chapter_2` 5 G, 2 Wiggenweld, earmuffs · `chapter_3` 6 G, 4 butterbeer, card · `chapter_4` 8 G, broom kit, dragon scale · `chapter_5` 10 G, 2 Wiggenweld, card · `chapter_6` 12 G, Felix Felicis · `chapter_7` 25 G, Remembrall · `relic` 2 G, card.
**Looks** (`look:<id>`, registered by magic, shown in the album): `trim_*` robe trims, `trail_*` colours for the bolt, `twigs_*` broom twigs, `trophy_*` for the trophy room. Secrets pay with these, not with small change.

### 12.3 Relic powers
Sword: +1 damage for each of the first 5 boss kinds beaten, and it kills relics. Locket (mended): once a minute the first hit is halved. Cup: a drink heals 10, once a day. Diadem: cooldowns -10%, within the shared floor of x0.45. Cloak: hold use; creatures and players cannot see you; a 30 s meter; it never hides you from bosses. **The three Hallows** are Cloak, Stone and Wand; whatever you do with the wand after the final duel counts.

### 12.4 House points
Lesson 5 (Outstanding +5), exam 15, Master trial 40, secret 3, side quest 10, boss 30, match 5 or 20. Losing points: caught by Filch 5, a scripted scene. The other houses gain on their own so that the player's house leads in chapter 7 if it has at least 250; the feast always happens, and the cup goes to whoever leads.

### 12.5 The Marauder's Map
Owner magic. Not a minimap.
- A blank parchment. Use it with your wand in the other hand: ink grows from the point you touch, 1.5 s. The words are ours, not the books'.
- Pairs of footprints walk, each with a name on a ribbon: teachers, students, Filch, his cat, Peeves, your friend. The map never lies about names: "Corvin Thale" is one entry in its name lookup, for Professor Crane, from c3_map to c3_truth.
- Flaps fold to change the storey. Passages are inked only after you have used them. Blank for the Chamber and the hidden room.
- Sneak + use wipes it. Left open near Filch, or opened by the wrong hand, it insults the reader in four voices. Once you have read the shack's wallpaper, the four nicknames stand on the cover.
- The server sends names only for the storey shown, inside the castle and grounds, twice a second. In c3_shack it can be opened during the choice.

## 13. Secrets and cards (generated)
<!-- gen:secrets -->
| Id | Owner | Place | Found by | Reward |
|---|---|---|---|---|
| kitchen_pear | castle | under the Great Hall | tickle the pear in the painting | food table, look:trim_kitchen |
| trophy_room | castle | third floor | Alohomora 2 | card, a cup with your name after the first Quidditch win |
| prefects_bath | castle | Odd Stair, fifth floor | password heard from a portrait | gillyweed*2 |
| vanishing_cabinet | castle | seventh floor | put things in: joke answers come back, less funny each chapter; the last one is in a stranger's hand | after c5_tower: shortcut to its twin in Diagon Alley |
| one_eyed_witch | castle | third floor | Point Me or the map; say the word in the hump | passage |
| fourth_mirror | castle | Odd Stair, fourth floor | your reflection arrives half a second late | passage, cloak trail |
| gregory | castle | east wing | the statue's shadow falls the wrong way | passage |
| fluffy_corridor | castle | third floor | play the harp, a horn or a whistle | trapdoor room with three mini traps, card |
| snape_cupboard | castle | dungeon | Alohomora 2 while nobody looks | ingredients |
| half_blood_page | castle | dungeon | Revelio on the oldest desk | starts side quest hidden_page |
| giant_chess | castle | below the fluffy corridor | play a real 3-move puzzle | look:trophy_chess, card |
| mirror_room | castle | Odd Stair, fifth floor | stand 10 s before the tall mirror | shows you with your house's cup, the Cloak behind it |
| moody_trunk | castle | Defence office | seven locks: Alohomora 3 or seven clicks in rhythm | spell:disillusionment |
| headmaster_shelf | castle | headmaster's office | Revelio | book on the four treasures |
| owl_nest | castle | owlery | climb to the top beam | a lost letter for side quest shy_letters |
| clock_face | castle | clock tower | Arresto Momentum on the pendulum, jump through | look:twigs_gold |
| statue_alive | castle | Odd Stair, second floor | Finite on the statue that blinks | card, Transfiguration note |
| hourglass_room | castle | entrance hall | Reducio through the vent behind the hourglasses | look:trim_gems |
| restricted_section | castle | library | Alohomora 3 or by night with the Cloak | dark vault; the cursed scroll in it asks for a Defence Expert or the ending |
| star_dome | castle | Astronomy Tower | set the brass dial to your birth month | star chart ink, card |
| lake_grotto | grounds | under the lake | swim through the weed gap | gillyweed*3, look:trail_lake |
| boathouse_boat | grounds | boathouse | Reparo the broken boat | own lantern boat |
| hagrid_garden | grounds | pumpkin patch | Engorgio a pumpkin | pumpkin seat, card |
| pitch_locker | grounds | Quidditch changing room | Alohomora 1 | old Quidditch jersey trim |
| shack_wallpaper | grounds | Shrieking Shack | Revelio upstairs | four nicknames, which then stand on the cover of the map; card |
| hogs_head_portrait | grounds | Hog's Head | buy the barman a butterbeer | girl in the portrait waves, passage in chapter 7 |
| honeydukes_cellar | grounds | Honeydukes | through the passage | chocolate_frog*2 |
| graveyard_crypt | grounds | graveyard | Lumos on the darkest name | after the ending: cursed scroll |
| station_platform | grounds | station | walk into the fourth pillar | the empty night train and its lost-property box: look:trail_steam |
| dragon_eggshell | grounds | dragon arena | after the fight, under the third rock | dragon_scale |
| flying_car | forest | -215 64 60 | feed it: the headlights follow you | it rescues you once from spiders |
| centaur_circle | forest | -230 64 -90 | set three stones by the stars | prophecy, card |
| unicorn_glade | forest | -280 64 90 | come without sprinting | wand_core_unicorn_hair |
| thestral_clearing | forest | -240 64 -40 | after c5_tower, or with Creatures Adept: they are simply there; Luna feeds them | second mount |
| bowtruckle_tree | forest | -200 64 -30 | offer woodlice (a stick) | bowtruckle friend |
| webbed_hollow | forest | -330 64 -60 | follow the spiders. Aragog answers two questions about the Chamber, then lets his children come; the flying car fetches you out once | look:trail_web, card |
| still_pool | forest | -300 64 40 | the reflection shows a bridge that is not there: walk on it | card; the place matters again in c6_doe |
| hermit_camp | forest | -350 64 120 | follow burnt runes. The notes change: up to c3_truth a drawing of two halves and "do not answer it"; from chapter 4 who he was: the friend with the other half; after c6_mirror the last page | journal pages |
| giant_nest | forest | -360 64 -140 | climb the torn trees | giant's marble collection, card |
| hollow_oak | forest | -190 64 130 | Reducio and crawl in | mandrake*2, card |
<!-- /gen:secrets -->
The place's builder makes the spot; magic owns the common secret code (find, save, reward, sound) driven by `design/secrets.json`, and creatures the inhabitants. At most three of one puzzle kind. The hermit's notes change with the story so that they never tell the secret early. The three cursed scrolls let a Defence Expert take them, or anybody once the story is over.

Cards, each with an original two-line text:
<!-- gen:cards -->
Merlin, Morgan le Fay, Godric Gryffindor, Helga Hufflepuff, Rowena Ravenclaw, Salazar Slytherin, Albus Dumbledore, Nicolas Flamel, Circe, Paracelsus, Cliodna, Agrippa, Ptolemy, Hengist of Woodcroft, Bowman Wright, Newt Scamander, Bertie Bott, Wendelin the Weird, Uric the Oddball, Gunhilda of Gorsemoor, Bridget Wenlock, Ignatia Wildsmith, Glanmore Peakes, Mirabella Plunkett.
<!-- /gen:cards -->

## 14. Look and sound

- **Models:** vanilla pixel size, 16 to a block. Strong outline, 3-tone shading with a cool shadow and warm light, hue shifts instead of plain darkening, no noise. Props 3D, not flat, when held.
- **Colour of magic:** the spell's own colour, always (section 8). Three layers: core, colour, faint halo; halo halves when Iris reports a shader pack. Particles shrink, never pop.
- **The mirror is the brand.** A palm-sized half disc, tarnished silver, broken hinge, violet-black glass, held as a 3D model. In use the glass clouds and a point in your friend's house colour drifts their way. When Voldemort listens, your reflection blinks a moment late. The crack drawing also marks the chapter number on title cards, the background of the menu, and `mirror_break`: nine shards with nine earlier moments, 40 ticks; a calm version without motion.
- **UI, one kit** (`client/Ui`, sprites `ui/*` by guide; magic and mastery must use it). Parchment `#E9DBB8`, its shade `#CDB98C`, ink `#2E2118`, faded ink `#6B5540`, wax red `#8E2F2A` for errors. Gold `#B98B3E` only as ornament or at double size: contrast on parchment is 2.2. Titles in **IM Fell English** (OFL), body text in the vanilla font. 150 to 250 ms movement, ease-out. Works at 320 x 240 and up, with keyboard, with narrator text; colour is never the only sign.

| Screen | It is | Owner |
|---|---|---|
| dialogue | a torn strip in the lower third, live portrait in an oval | guide |
| journal | an open book with ribbons | guide |
| menu | the mirror's back, engraved | guide |
| skills | an astrolabe chart with nine seals | mastery |
| spell book | ink drawn in the air, 4 large and 8 small seals | magic |
| shop | a ledger, real coins | magic |
| map | unfolding parchment | magic |
| letters | the paper itself | magic |

| FH screen | Decision |
|---|---|
| dialog, spell wheel, quest log, shop | replaced (guide, magic, guide, magic) |
| wand ceremony, sorting, cauldron, duel | restyled by overriding their sprites (magic) |
| editors for operators | left alone |

A drawing of each screen at 320 x 240 comes before its code.
- **Title card:** black bars slide in, chapter number small beside its crack, name large, one thin gold line, 70 ticks.
- **Sound:** made with ffmpeg or CC0 packs, mono, three variants. Music: our own simple pieces or vanilla tracks by id. **No film or game music.** Six places with their own ambience: castle, dungeon, forest, lake, Chamber, village.
- **Comfort settings:** camera roll, shake, field of view, flashes, blur, particle amount, struggle input, subtitle size, HUD size. All in guide's settings page, saved by vanilla-like options file `config/hogwarts_saga.json`.

**Moods** (generated), used by `Fx.sky` and `Stage.mood`. Drawn per client. Each chapter has its colour; only the last sunrise is fully saturated.
<!-- gen:moods -->
| Mood | Sky | Fog | Stars | In the air | Sound | Used for |
|---|---|---|---|---|---|---|
| clear | 78A7FF | C0D8FF | 1.0 | - | birds, bell every hour | chapter 1 by day, free play |
| lamplight | 141A3C | 1E2446 | 1.0 | fireflies near lamps | water, far owls | chapter 1 nights: indigo with amber |
| damp | 5C6B62 | 7C897C | 0.3 | mist over grass | drips, pipes | chapter 2: green-grey |
| cold | 8FA3B5 | B4C4D2 | 0.5 | snow in the village, breath | wind, no birds | chapter 3: desaturated ice |
| festival | 6FA0F0 | F0DCA8 | 1.0 | paper streamers | crowd far away | chapter 4 and the first flight: gold |
| grave | 24352B | 3A5140 | 0.1 | low green mist | one crow, silence | the graveyard and the morning after |
| decree | A9B4C0 | C9D0D6 | 0.4 | dust in light shafts | clock ticking | chapter 5: cold white and candles |
| storm | 2A3040 | 3C4454 | 0.0 | rain on glass, silent lightning | thunder | the feast, the breach |
| dark_mark | 16241C | 20382A | 0.0 | the mark (section 14) | low choir of wind | the tower |
| rust | 7A4A34 | A06A4C | 0.2 | ash | empty street, a loose shutter | chapter 6 |
| battle | 2B1712 | 5C2A1A | 0.0 | embers, smoke columns | far impacts | chapter 7 fights |
| truce | 1A1C24 | 2A2D36 | 0.6 | ash that falls slowly | footsteps only | after the gates, the walk |
| white | FFFFFF | FFFFFF | 0.0 | nothing | one held note | the station between |
| dawn | F2A27C | FFD9B0 | 0.2 | dust in the sun | first birds | the last morning; the only fully saturated sky |
<!-- /gen:moods -->
**The dark mark:** a skull shape of our own from 40 to 60 drifting smoke quads, 60 wide, 100 above the tower; the serpent uncoils in 6 s; green rim light on the parapet from temporary light blocks. Scaled towards the camera so that it stays inside the render distance. Each wand raised in c5_tower takes a piece of it away.

Effect names for `Fx` (generated). vfx must support all; others may be added by asking.
<!-- gen:effects -->
- `burst`: impact, sparkle, shockring, explosion, frost, water, petals, bubbles, smoke_apparate, dust, runes, heal, revelio_wave, sun, confetti, web_burn, feather_light, rank_up, points, relic_scream, mirror_crack, cut_strokes, hex_flash, stone_creep, shock_web, mist_ring, green_flash, key_click, dial, note_sparks, glass_ripple, pulse, bubble_pop, rubble, cube_turn, hole_grid, chevrons, glyph_line, rope_wrap, firework, clang
- `beam`: spell, struggle, rope, thread, lightning, patronus_link, look_trace
- `attach`: lumos, patronus_glow, shield, frozen, bleeding, shimmer, levitate, dance, silence, dark_carrier, companion_heart, boss_stagger, ward, birds, seams, pale, breath
- `screen`: cold, petrify, vision, dream, hurt_magic, victory, fade, low_light, shock, felix, frost_edge, mirror_break, memory
<!-- /gen:effects -->
Screen effects are vanilla post effects with our ids; remove them on death, travel, logout **and** join. Nothing the player must know may depend on one.

## 15. Advancements (generated)

guide generates the JSON from `design/advancements.json`: title `advancement.hogwarts_saga.<id with dots>`, description with `.desc`, criteria all `minecraft:impossible`, awarded in code through `Saga.advance`. Nothing depends on a vanilla trigger, so none can be dead by accident; the last column says who awards it and when, and reviewers check that moment against the limits in this document. Counts in the texts are computed.

`lint.py` checks that every id is awarded somewhere in the Java of the module named. The `wandlore` branch is only given when HPWW is installed; guide gives it a Fabric load condition so that it does not exist otherwise.
<!-- gen:advancements -->
| Id | Parent | Title | Icon | Frame | Criteria | Description | Awarded by, when |
|---|---|---|---|---|---|---|---|
| story/root | (root) | Hogwarts Saga | hogwarts_saga:acceptance_letter | task | done | Read the letter the owl dropped (right-click it) | core: joining the world |
| story/c1_letter | story/root | An Owl at the Window | hogwarts_saga:acceptance_letter | task | done | Next: Go through the brick wall and let Ollivander find your wand | story: stage completed |
| story/c1_wand | story/c1_letter | The Wand Chooses | four_houses:phoenix_feather_wand | task | done | Next: Catch the night train, then talk to Hagrid on the platform | story: stage completed |
| story/c1_station | story/c1_wand | Mind the Gap | minecraft:rail | task | done | Next: Take a lantern boat across the lake | story: stage completed |
| story/c1_crossing | story/c1_station | First Sight | minecraft:lantern | task | done | Next: Walk up to the Sorting Hat in the Great Hall | story: stage completed |
| story/c1_sorting | story/c1_crossing | Better Be... | four_houses:sorting_hat | task | done | Next: Go to Charms: ground floor, west corridor, feathers on the carpet | story: stage completed |
| story/c1_charms | story/c1_sorting | Swish and Flick | minecraft:feather | task | done | Next: Visit Professor Crane, then find your house's common room and your bed | story: stage completed |
| story/c1_mirror | story/c1_charms | A Gift for Two | hogwarts_saga:mirror_shard | task | done | Sleep well. Tomorrow evening: the pumpkin feast in the Great Hall | story: stage completed |
| story/c1_troll | story/c1_mirror | Pumpkins and Thunder | minecraft:carved_pumpkin | goal | done | Next: Something happened outside the library, first floor. Look closely | story: stage completed |
| story/c2_writing | story/c1_troll | Written in the Damp | minecraft:ink_sac | task | done | Next: Take your first Defence lesson with Professor Crane, first floor | story: stage completed |
| story/c2_defence | story/c2_writing | Tell and Answer | minecraft:shield | task | done | Next: Find three clues: library, Hagrid's hut and the ruined bathroom | story: stage completed |
| story/c2_clues | story/c2_defence | Follow the Spiders | minecraft:spider_eye | task | done | Next: Help make a cure: Potions with Snape, or Herbology with Sprout | story: stage completed |
| story/c2_remedy | story/c2_clues | A Bitter Remedy | hogwarts_saga:mandrake | task | done | Next: Go to the ruined bathroom and repeat the tune of the taps | story: stage completed |
| story/c2_entrance | story/c2_remedy | The Tune in the Pipes | minecraft:copper_trapdoor | task | done | Next: Cross the hall of snakes. Do not look into the eyes | story: stage completed |
| story/c2_descent | story/c2_entrance | Eyes Down | minecraft:snow_block | task | done | Next: Defeat the basilisk. Watch its reflection in the dark pools | story: stage completed |
| story/c2_basilisk | story/c2_descent | The King of Serpents | hogwarts_saga:basilisk_fang | goal | done | Next: Bring the cure to Ottilie in the hospital wing, first floor | story: stage completed |
| story/c2_waking | story/c2_basilisk | Warm Hands | minecraft:golden_carrot | task | done | Next: Meet Madam Hooch at the Quidditch pitch before the sun is down | story: stage completed |
| story/c2_flight | story/c2_waking | Up! | four_houses:shooting_star | task | done | Next: Play your first match against Caspian's team | story: stage completed |
| story/c3_match | story/c2_flight | First to Thirty | hogwarts_saga:quaffle | task | done | Next: Light the braziers and bring four villagers into the Three Broomsticks | story: stage completed |
| story/c3_lights | story/c3_match | Lights Out | hogwarts_saga:butterbeer | task | done | Next: Learn the Patronus from Professor Crane, first floor | story: stage completed |
| story/c3_patronus | story/c3_lights | Something Happy | minecraft:end_rod | task | done | Next: Take the blank parchment from Filch's office, ground floor, unseen | story: stage completed |
| story/c3_map | story/c3_patronus | Up to No Good | hogwarts_saga:marauders_map | task | done | Next: Meet Hagrid and win Buckbeak's trust, then follow the name on the map | story: stage completed |
| story/c3_forest | story/c3_map | The Dead Man's Name | minecraft:lead | task | done | Next: Freeze the Whomping Willow: press the knot at its foot | story: stage completed |
| story/c3_willow | story/c3_forest | It Hits Back | minecraft:pale_oak_sapling | task | done | Go through the tunnel. Somebody is upstairs | story: stage completed |
| story/c3_shack | story/c3_willow | A Voice in the Shack | minecraft:lantern | task | done | Next: Protect everyone at the lake shore. Your Patronus is the only thing that works | story: stage completed |
| story/c3_lake | story/c3_shack | Expecto | minecraft:white_dye | goal | done | Sleep first. Then go to the hospital wing, first floor | story: stage completed |
| story/c3_truth | story/c3_lake | Morning in the Hospital Wing | minecraft:white_bed | task | done | Turn it once, at the lake | story: stage completed |
| story/c3_shore | story/c3_truth | One More Turn | hogwarts_saga:time_turner | task | done | Next: Go to the Great Hall for the choosing of the champions | story: stage completed |
| story/c4_names | story/c3_shore | We Did Not Put Them In | minecraft:soul_campfire | task | done | Next: Train with Madam Hooch at the pitch, then race Bram | story: stage completed |
| story/c4_flying | story/c4_names | Off the Ground | four_houses:nimbus_2000 | task | done | Next: Enter the arena and take the golden egg from the dragon | story: stage completed |
| story/c4_dragon | story/c4_flying | The Egg | hogwarts_saga:golden_egg | goal | done | Next: Go to the winter ball in the Great Hall, or wish everybody good night | story: stage completed |
| story/c4_ball | story/c4_dragon | One Dance | minecraft:snowball | task | done | Next: Open the egg under water, then free the two hostages in the lake | story: stage completed |
| story/c4_lake | story/c4_ball | An Hour Underwater | hogwarts_saga:gillyweed | task | done | Next: Find the cup at the centre of the maze | story: stage completed |
| story/c4_maze | story/c4_lake | Every Hedge Moves | minecraft:oak_leaves | task | done | Take the cup, all of you | story: stage completed |
| story/c4_graveyard | story/c4_maze | The Third Task | minecraft:gold_block | goal | done | Next: Tell Dumbledore. The stair is behind the gargoyle, seventh floor | story: stage completed |
| story/c4_return | story/c4_graveyard | Believed by One | minecraft:amethyst_cluster | task | done | Next: Read the decree on the Great Hall door, then warn one teacher | story: stage completed |
| story/c5_decree | story/c4_return | By Order | minecraft:paper | task | done | Next: Go to Transfiguration, ground floor, east side. Professor McGonagall teaches all the same | story: stage completed |
| story/c5_lesson | story/c5_decree | Behind a Locked Door | minecraft:goat_horn | task | done | Next: On the seventh floor, walk past the blank wall three times | story: stage completed |
| story/c5_room | story/c5_lesson | A Door That Was Not There | minecraft:dark_oak_door | task | done | Next: Recruit four students for the club | story: stage completed |
| story/c5_recruit | story/c5_room | Four of Us Is an Army | hogwarts_saga:da_coin | task | done | Next: Teach the club in the hidden room, seventh floor (one of you needs any subject at Adept) | story: stage completed |
| story/c5_club | story/c5_recruit | Lesson Plan | minecraft:target | task | done | Next: Follow the vision to the dungeon and get Lupin out | story: stage completed |
| story/c5_vision | story/c5_club | Someone Else's Eyes | minecraft:ender_eye | task | done | Next: Win the club final in the hidden room, seventh floor | story: stage completed |
| story/c5_tournament | story/c5_vision | En Garde | hogwarts_saga:duelling_medal | task | done | Celebrate. Something is knocking in the wall | story: stage completed |
| story/c5_breach | story/c5_tournament | After the Final | minecraft:cake | task | done | There is a green light over the Astronomy Tower. Climb | story: stage completed |
| story/c5_tower | story/c5_breach | Up the Astronomy Tower | minecraft:spyglass | task | done | Next: Go up to the headmaster's office: behind the gargoyle, seventh floor | story: stage completed |
| story/c6_bequest | story/c5_tower | What He Left | hogwarts_saga:deluminator | task | done | Something silver is waiting at the forest edge, at night | story: stage completed |
| story/c6_doe | story/c6_bequest | A Light Between the Trees | minecraft:white_dye | task | done | Next: Find and destroy the locket, the cup and the diadem, in any order | story: stage completed |
| story/c6_relics | story/c6_doe | Three Bad Heirlooms | four_houses:slytherin_locket | task | done | Next: Pour the silver memory into the pensieve in the headmaster's office | story: stage completed |
| story/c6_memory | story/c6_relics | The Boy with the Glass | minecraft:light_blue_dye | task | done | Somebody is calling from the Shrieking Shack | story: stage completed |
| story/c6_nagini | story/c6_memory | A Voice You Know | minecraft:goat_horn | goal | done | Come back to the courtyard. Look at the windows | story: stage completed |
| story/c6_mirror | story/c6_nagini | One Line Crossed Out | minecraft:paper | task | done | Next: Answer the bell: gather in the Great Hall | story: stage completed |
| story/c7_bell | story/c6_mirror | All Who Came | minecraft:bell | task | done | Next: Set up three defences, then ring the courtyard bell | story: stage completed |
| story/c7_prepare | story/c7_bell | Every Lesson Counts | minecraft:iron_block | task | done | Next: Hold the bridge gate and the west gate | story: stage completed |
| story/c7_gates | story/c7_prepare | Not One Step | minecraft:iron_door | task | done | An hour of quiet. There is a light in the boathouse | story: stage completed |
| story/c7_truce | story/c7_gates | A Light in the Boathouse | minecraft:soul_lantern | task | done | He has sent a message. You know whom he wants | story: stage completed |
| story/c7_goodbye | story/c7_truce | Nobody Asks | minecraft:lantern | task | done | Go to the edge of the forest | story: stage completed |
| story/c7_forest | story/c7_goodbye | The Quiet Walk | minecraft:dark_oak_sapling | task | done | Wait | story: stage completed |
| story/c7_station | story/c7_forest | Between Trains | minecraft:white_stained_glass | task | done | Next: Finish it, in the courtyard | story: stage completed |
| story/c7_final | story/c7_station | Only a Man | four_houses:elder_wand | challenge | done | Next: Go in to breakfast | story: stage completed |
| story/c7_dawn | story/c7_final | Morning | hogwarts_saga:order_medal | challenge | done | Next: The castle is yours. Open the menu to see what is left to find | story: stage completed |
| classes/root | story/root | Nine Subjects | minecraft:lectern | task | done | Learn it in class, use it outside, prove it in the exam. Open the menu (H), then Skills | mastery: first RANK_UP |
| classes/charms/open | classes/root | Charms | minecraft:feather | task | done | Visit Professor Flitwick (Charms classroom, ground floor) and take Lesson 1 | mastery: the subject opens for the player |
| classes/charms/student | classes/charms/open | Charms: Student | minecraft:feather | task | done | Lumos and Wingardium Leviosa are yours. Next: Lesson 2 with Professor Flitwick, then the Adept exam | mastery: RANK_UP to 1 |
| classes/charms/adept | classes/charms/student | Charms: Adept | minecraft:feather | task | done | Lumos now shows secrets. Next: Lesson 3 with Professor Flitwick, then the Expert exam | mastery: RANK_UP to 2 |
| classes/charms/expert | classes/charms/adept | Charms: Expert | minecraft:feather | goal | done | Choose Lightbringer or Conductor. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/charms/master | classes/charms/expert | Charms: Master | minecraft:feather | challenge | done | Charms reach more targets. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/charms/notes | classes/charms/student | Charms: Field Notes | minecraft:writable_book | goal | lumos_chamber, float_troll, push_ledge, candles, hidden_sign, lift_friend, push_two, old_locks | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/defence/open | classes/root | Defence Against the Dark Arts | minecraft:shield | task | done | Visit the Defence teacher (Defence classroom, first floor) and take Lesson 1 | mastery: the subject opens for the player |
| classes/defence/student | classes/defence/open | Defence Against the Dark Arts: Student | minecraft:shield | task | done | Spells hit a little harder. Next: Lesson 2 with the Defence teacher, then the Adept exam | mastery: RANK_UP to 1 |
| classes/defence/adept | classes/defence/student | Defence Against the Dark Arts: Adept | minecraft:shield | task | done | Your Patronus is stronger. Next: Lesson 3 with the Defence teacher, then the Expert exam | mastery: RANK_UP to 2 |
| classes/defence/expert | classes/defence/adept | Defence Against the Dark Arts: Expert | minecraft:shield | goal | done | Choose Guardian or Hunter. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/defence/master | classes/defence/expert | Defence Against the Dark Arts: Master | minecraft:shield | challenge | done | Protego covers your friend. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/defence/notes | classes/defence/student | Defence Against the Dark Arts: Field Notes | minecraft:writable_book | goal | drive_dementor, reflect, clean_duel, sidestep_slam, patronus_save, into_water, block_curse, shack_night | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/flying/open | classes/root | Flying | four_houses:shooting_star | task | done | Visit Madam Hooch (Quidditch pitch) and take Lesson 1 | mastery: the subject opens for the player |
| classes/flying/student | classes/flying/open | Flying: Student | four_houses:shooting_star | task | done | Tighter turns and a quicker boost. Next: Lesson 2 with Madam Hooch, then the Adept exam | mastery: RANK_UP to 1 |
| classes/flying/adept | classes/flying/student | Flying: Adept | four_houses:shooting_star | task | done | A second boost. Next: Lesson 3 with Madam Hooch, then the Expert exam | mastery: RANK_UP to 2 |
| classes/flying/expert | classes/flying/adept | Flying: Expert | four_houses:shooting_star | goal | done | Barrel roll (Left Alt). Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/flying/master | classes/flying/expert | Flying: Master | four_houses:shooting_star | challenge | done | A longer boost, and your broom comes at once. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/flying/notes | classes/flying/student | Flying: Field Notes | minecraft:writable_book | goal | under_bridge, tower_landing, big_dive, win_match, snitch, shack_flight, lake_skim, wingman | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/potions/open | classes/root | Potions | four_houses:cauldron | task | done | Visit Professor Snape (Potions dungeon) and take Lesson 1 | mastery: the subject opens for the player |
| classes/potions/student | classes/potions/open | Potions: Student | four_houses:cauldron | task | done | The spoon shows the next turn. Next: Lesson 2 with Professor Snape, then the Adept exam | mastery: RANK_UP to 1 |
| classes/potions/adept | classes/potions/student | Potions: Adept | four_houses:cauldron | task | done | Your potions are Fine. Next: Lesson 3 with Professor Snape, then the Expert exam | mastery: RANK_UP to 2 |
| classes/potions/expert | classes/potions/adept | Potions: Expert | four_houses:cauldron | goal | done | Four bottles from a clean brew. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/potions/master | classes/potions/expert | Potions: Master | four_houses:cauldron | challenge | done | Your potions are Perfect. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/potions/notes | classes/potions/student | Potions: Field Notes | minecraft:writable_book | goal | brew_4, brew_8, brew_all, heal_friend, cure_fight, double_blast, own_herbs, hidden_page | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/herbology/open | classes/root | Herbology | hogwarts_saga:mandrake | task | done | Visit Professor Sprout (greenhouse on the west lawn, ground level) and take Lesson 1 | mastery: the subject opens for the player |
| classes/herbology/student | classes/herbology/open | Herbology: Student | hogwarts_saga:mandrake | task | done | Sprout keeps a bed for you. Next: Lesson 2 with Professor Sprout, then the Adept exam | mastery: RANK_UP to 1 |
| classes/herbology/adept | classes/herbology/student | Herbology: Adept | hogwarts_saga:mandrake | task | done | Mandrakes to throw. Next: Lesson 3 with Professor Sprout, then the Expert exam | mastery: RANK_UP to 2 |
| classes/herbology/expert | classes/herbology/adept | Herbology: Expert | hogwarts_saga:mandrake | goal | done | Vines and webs hold you less. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/herbology/master | classes/herbology/expert | Herbology: Master | hogwarts_saga:mandrake | challenge | done | Snare seeds. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/herbology/notes | classes/herbology/student | Herbology: Field Notes | minecraft:writable_book | goal | harvest, three_herbs, free_creature, willow, mandrake_stun, bowtruckle, share_herb, save_web | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/creatures/open | classes/root | Care of Magical Creatures | hogwarts_saga:sketchbook | task | done | Visit Hagrid (paddock at Hagrid's hut) and take Lesson 1 | mastery: the subject opens for the player |
| classes/creatures/student | classes/creatures/open | Care of Magical Creatures: Student | hogwarts_saga:sketchbook | task | done | Hippogriffs bow sooner. Next: Lesson 2 with Hagrid, then the Adept exam | mastery: RANK_UP to 1 |
| classes/creatures/adept | classes/creatures/student | Care of Magical Creatures: Adept | hogwarts_saga:sketchbook | task | done | A whistle for your hippogriff. Next: Lesson 3 with Hagrid, then the Expert exam | mastery: RANK_UP to 2 |
| classes/creatures/expert | classes/creatures/adept | Care of Magical Creatures: Expert | hogwarts_saga:sketchbook | goal | done | Stronger mounts. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/creatures/master | classes/creatures/expert | Care of Magical Creatures: Master | hogwarts_saga:sketchbook | challenge | done | A companion joins fights. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/creatures/notes | classes/creatures/student | Care of Magical Creatures: Field Notes | minecraft:writable_book | goal | wild_trust, niffler_back, feed_three, thestral, unicorn, sketch_six, ride_together, spare_spider | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/astronomy/open | classes/root | Astronomy | hogwarts_saga:star_chart | task | done | Visit Professor Sinistra (Astronomy Tower) and take Lesson 1 | mastery: the subject opens for the player |
| classes/astronomy/student | classes/astronomy/open | Astronomy: Student | hogwarts_saga:star_chart | task | done | The star compass. Next: Lesson 2 with Professor Sinistra, then the Adept exam | mastery: RANK_UP to 1 |
| classes/astronomy/adept | classes/astronomy/student | Astronomy: Adept | hogwarts_saga:star_chart | task | done | You see better at night. Next: Lesson 3 with Professor Sinistra, then the Expert exam | mastery: RANK_UP to 2 |
| classes/astronomy/expert | classes/astronomy/adept | Astronomy: Expert | hogwarts_saga:star_chart | goal | done | Aligned: a quick next spell. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/astronomy/master | classes/astronomy/expert | Astronomy: Master | hogwarts_saga:star_chart | challenge | done | Clear sight in boss fights. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/astronomy/notes | classes/astronomy/student | Astronomy: Field Notes | minecraft:writable_book | goal | full_night, star_marks, shack_by_stars, dark_mark, prophecy, cache, chart, stargaze | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/transfiguration/open | classes/root | Transfiguration | minecraft:goat_horn | task | done | Visit Professor McGonagall (Transfiguration classroom, ground floor, east side) and take Lesson 1 | mastery: the subject opens for the player |
| classes/transfiguration/student | classes/transfiguration/open | Transfiguration: Student | minecraft:goat_horn | task | done | Reparo is yours. Next: Lesson 2 with Professor McGonagall, then the Adept exam | mastery: RANK_UP to 1 |
| classes/transfiguration/adept | classes/transfiguration/student | Transfiguration: Adept | minecraft:goat_horn | task | done | Wider Diffindo. Next: Lesson 3 with Professor McGonagall, then the Expert exam | mastery: RANK_UP to 2 |
| classes/transfiguration/expert | classes/transfiguration/adept | Transfiguration: Expert | minecraft:goat_horn | goal | done | Choose Mender or Shaper. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/transfiguration/master | classes/transfiguration/expert | Transfiguration: Master | minecraft:goat_horn | challenge | done | You can become an animal (empty hand, hold sneak and use). With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/transfiguration/notes | classes/transfiguration/student | Transfiguration: Field Notes | minecraft:writable_book | goal | bridge, cut_rope, five_creatures, stone_cover, fix_gear, living_statue, gallery, passage | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| classes/duelling/open | classes/root | Duelling | hogwarts_saga:duelling_medal | task | done | Visit Professor Flitwick (Great Hall stage, later the hidden room) and take Lesson 1 | mastery: the subject opens for the player |
| classes/duelling/student | classes/duelling/open | Duelling: Student | hogwarts_saga:duelling_medal | task | done | Sidestep (Left Alt). Next: Lesson 2 with Professor Flitwick, then the Adept exam | mastery: RANK_UP to 1 |
| classes/duelling/adept | classes/duelling/student | Duelling: Adept | hogwarts_saga:duelling_medal | task | done | Your disarm brings you the weapon. Next: Lesson 3 with Professor Flitwick, then the Expert exam | mastery: RANK_UP to 2 |
| classes/duelling/expert | classes/duelling/adept | Duelling: Expert | hogwarts_saga:duelling_medal | goal | done | Choose Duellist or Tactician. Next: the Master trial. You can hold three Masteries | mastery: RANK_UP to 3 |
| classes/duelling/master | classes/duelling/expert | Duelling: Master | hogwarts_saga:duelling_medal | challenge | done | You hold a disarmed weapon. With Expert in all nine, or after the story, every subject can be mastered | mastery: RANK_UP to 4 |
| classes/duelling/notes | classes/duelling/student | Duelling: Field Notes | minecraft:writable_book | goal | disarm_eater, return_spell, beam, only_disarm, friend_duel, comeback, petrify_cast, untouched | Eight things to try outside class. The list is on the subject's page in Skills | mastery: Skills.note, criterion = note id; triggers in design/notes.json |
| houses/root | story/root | House Colours | hogwarts_saga:house_scarf | task | done | You have a house. Earn it points: lessons, quests and kindness count. See the hourglasses in the entrance hall | core: HOUSE_CHOSEN, and on join if a house is set |
| houses/first_100 | houses/root | A Good Term | minecraft:gold_nugget | task | done | Your house has 100 points. Next: 300 | core: POINTS_CHANGED, own house at 100 |
| houses/first_300 | houses/first_100 | The Hourglass Fills | minecraft:gold_ingot | goal | done | 300 points. Off the story, and after its ending, every 500 points win the cup | core: POINTS_CHANGED, own house at 300 |
| houses/cup | houses/first_300 | House Cup | hogwarts_saga:house_cup | challenge | done | Your house won the cup. Put it where everybody can see it | magic: house_cup given |
| houses/common_rooms | houses/root | A Knock at Every Door | minecraft:oak_door | goal | gryffindor, hufflepuff, ravenclaw, slytherin | Enter all four common rooms: a password, a riddle, a rhythm and a wall | castle: HAPPENED common_room.<house>, criterion = house |
| spells/root | story/root | A Spellbook of Your Own | four_houses:spell_scroll | task | done | Hold Z for the spell book. Learn 5 spells from lessons, scrolls and people | magic: SPELL_LEARNED, 5 known |
| spells/ten | spells/root | Ten Incantations | minecraft:book | task | done | Next: 20 spells. Barnaby sells some, side quests give the odd ones | magic: SPELL_LEARNED, 10 known |
| spells/twenty | spells/ten | Well Read | minecraft:writable_book | goal | done | Next: 35 spells. Ask the portraits | magic: SPELL_LEARNED, 20 known |
| spells/thirty_five | spells/twenty | Walking Library | minecraft:enchanted_book | goal | done | Next: all 57 spells that Hogwarts will teach | magic: SPELL_LEARNED, 35 known |
| spells/all | spells/thirty_five | Every Word There Is | hogwarts_saga:time_turner | challenge | done | You know every spell except the ones nobody should | magic: SPELL_LEARNED, every spell except the dark four |
| spells/bench | spells/root | Wandmaker | hogwarts_saga:wandmakers_bench | task | done | Make a wand at the Wandmaker's Bench: any wood, one core, three strokes | magic: HAPPENED wand.made |
| spells/combo | spells/root | Two Wands, One Idea | minecraft:fire_charge | goal | done | Land a pair spell within 3 s: the spell book marks which spells fit together | magic: HAPPENED combo |
| spells/beam | spells/combo | Priori | minecraft:blaze_rod | goal | done | Win a beam struggle | magic: HAPPENED beam.won |
| spells/dark | spells/all | The Ones Nobody Should | minecraft:wither_rose | challenge | done | You found a cursed scroll. You may put it back | magic: cursed scroll picked up |
| brooms/root | story/root | A Broom of Your Own | four_houses:shooting_star | task | done | You own a broom. Press B to call it, W to fly, look down to dive, sprint to boost. Hooch has more to teach at the pitch | magic: first ride |
| brooms/dive | brooms/root | Out of the Sun | minecraft:feather | task | done | Dive to 1.6 times your broom's cruising speed for a second. Next: a full match at the pitch | magic: 1.6 times the broom's cruising speed for 20 ticks, measured on the server |
| brooms/nimbus | brooms/root | A Better Broom | four_houses:nimbus_2001 | task | done | Fly a Nimbus 2000 or better. Mirabel in Hogsmeade sells them | magic: first ride on a Nimbus 2000 or better |
| brooms/firebolt | brooms/nimbus | The Fastest There Is | four_houses:firebolt | challenge | done | Fly a Firebolt. Save 80 galleons, or win the Quidditch cup: it is the prize | magic: first ride on a Firebolt |
| brooms/match | brooms/dive | Quidditch Player | hogwarts_saga:quaffle | task | done | Finish a full match. Start one at the crate on the pitch. Next: win | magic: HAPPENED quidditch.finish |
| brooms/win | brooms/match | Ten Points at a Time | hogwarts_saga:quidditch_crate | goal | done | Win a match. Next: catch the Snitch yourself | magic: HAPPENED quidditch.win.<house> |
| brooms/snitch | brooms/match | Seeker | hogwarts_saga:golden_snitch | goal | done | Catch the Golden Snitch | magic: HAPPENED quidditch.snitch |
| brooms/cup | brooms/win | The Quidditch Cup | four_houses:hogwarts_badge | challenge | done | Beat all three other houses in full matches. The prize is a Firebolt | magic: third different house beaten in full matches |
| potions/root | story/root | Bubble | four_houses:cauldron | task | done | Brew any potion in a cauldron: water, fire, ingredients, then stir as the screen shows | magic: POTION_BREWED |
| potions/five | potions/root | Shelf Space | four_houses:essence_of_dittany | task | done | Brew 5 kinds. The Wizard's Book lists the recipes | magic: POTION_BREWED, 5 kinds |
| potions/fine | potions/five | Clear to the Bottom | four_houses:wit_sharpening_potion | goal | done | Brew a Fine potion (Potions Adept) | magic: HAPPENED potion.fine |
| potions/polyjuice | potions/five | Not Yourself Today | hogwarts_saga:polyjuice_potion | goal | done | Brew or drink Polyjuice | magic: polyjuice_potion drunk or brewed |
| potions/felix | potions/fine | Liquid Luck | hogwarts_saga:felix_felicis | challenge | done | Brew Felix Felicis (Potions Master) | magic: POTION_BREWED felix_felicis |
| creatures/root | story/root | Something in the Water | hogwarts_saga:sketchbook | task | done | You have seen a magical creature. Look at more: the Wizard's Book keeps a page for each | creatures: HAPPENED creature.seen.<id> |
| creatures/hippogriff | creatures/root | Manners | minecraft:lead | task | done | Bow to a hippogriff (sneak and look) and ride it. Next: find the forest's shy ones | creatures: HAPPENED creature.hippogriff.friend, then first ride |
| creatures/niffler | creatures/root | Light Fingers | hogwarts_saga:niffler_treat | task | done | Get your gold back from a niffler | creatures: HAPPENED niffler.returned |
| creatures/unicorn | creatures/hippogriff | Slowly, Slowly | minecraft:white_dye | goal | done | Walk, never run, up to the unicorn in its glade | creatures: HAPPENED creature.unicorn.friend |
| creatures/thestral | creatures/hippogriff | Now You See Them | minecraft:bone | goal | done | Something pulls the carriages. Look at the harness between the gate and the station | creatures: HAPPENED creature.seen.thestral |
| creatures/centaur | creatures/unicorn | Mars Is Bright | minecraft:bow | goal | done | Hear the centaurs out at their circle | creatures: HAPPENED secret.centaur_circle |
| creatures/fluffy | creatures/niffler | Three Heads, One Lullaby | minecraft:note_block | challenge | done | Put the third-floor guard to sleep with music | creatures: HAPPENED secret.fluffy_corridor |
| creatures/bestiary | creatures/centaur | Fantastic, All of Them | minecraft:spyglass | challenge | done | Sketch 20 kinds of creature | creatures: 20 different HAPPENED sketch.<id> |
| relics/root | story/c6_doe | Founders' Things | four_houses:godric_gryffindor_sword | task | done | The Sword is yours for good. Four founders left four treasures. The headmaster's office has a book about them | magic: item godric_gryffindor_sword in the inventory for the first time |
| relics/sword | relics/root | Worthy | four_houses:godric_gryffindor_sword | goal | done | Carry the Sword: it takes in what makes it stronger | magic: first boss kind counted by the Sword |
| relics/locket | relics/root | A Quiet Locket | four_houses:slytherin_locket | goal | done | Destroy the locket, then mend it with Reparo to wear it safely | magic: HAPPENED relic.locket.mended |
| relics/cup | relics/root | A Clean Cup | four_houses:helga_hufflepuff_cup | goal | done | Destroy the cup, then mend it: a drink from it heals once a day | magic: HAPPENED relic.cup.mended |
| relics/diadem | relics/root | A Clear Head | four_houses:ravenclaw_diadem | goal | done | Destroy the diadem, then mend it: spells recover faster | magic: HAPPENED relic.diadem.mended |
| relics/all | relics/diadem | Four Founders | minecraft:nether_star | challenge | sword, locket, cup, diadem | Hold all four treasures, clean | magic: criterion when each treasure is first owned clean |
| relics/hallows | story/c7_dawn | Master of Nothing Much | four_houses:elder_wand | challenge | cloak, stone, wand | Three things people die for: the Cloak, the Stone and the Wand. Having held them is enough | magic: cloak: picked up. stone: c7_forest, or found in the leaves later. wand: the choice after the final duel, whatever the player chooses |
| explore/root | story/root | Wander | minecraft:map | task | done | Visit 5 places. Each place you reach can be travelled to from the menu (H) | core: 5 anchors unlocked |
| relics/cloak | explore/root | Hidden in Plain Sight | hogwarts_saga:invisibility_cloak | goal | done | Find the Cloak. The tall mirror on the fifth floor of the Odd Stair knows | magic: cloak picked up |
| explore/fifteen | explore/root | Knows the Way | minecraft:compass | task | done | Visit 15 places | core: 15 anchors unlocked |
| explore/all | explore/fifteen | Every Stone | minecraft:recovery_compass | goal | done | Visit every place, the Chamber too | core: every anchor unlocked |
| explore/hogsmeade | explore/root | Butterbeer Weather | hogwarts_saga:butterbeer | task | done | Have a butterbeer in the Three Broomsticks. Next: Honeydukes, and its cellar | magic: HAPPENED drink.butterbeer in Hogsmeade |
| explore/passages | explore/hogsmeade | Mischief Managed | hogwarts_saga:marauders_map | goal | witch, mirror, willow, gregory | Use four secret passages: behind the witch, behind the mirror, under the willow, behind Gregory | magic: HAPPENED passage.<id>, criterion = id |
| explore/kitchens | explore/root | Tickle the Pear | minecraft:bowl | task | done | Find the kitchens under the Great Hall | magic: HAPPENED secret.kitchen_pear |
| explore/forest | explore/root | Off the Path | minecraft:dark_oak_sapling | goal | car, circle, glade, thestrals, hollow, pool | Find six places in the Forbidden Forest: car, circle, glade, thestrals, hollow, still pool | magic: HAPPENED secret.<id> of the six places |
| secrets/root | explore/root | Something Behind It | minecraft:lantern | task | done | You found a secret. There are 40 in all. Revelio and Lumos help | magic: 1 secret |
| secrets/twenty | secrets/root | Curious | minecraft:clock | goal | done | 20 secrets. Astronomy's star compass points to the next | magic: 20 secrets |
| secrets/forty | secrets/twenty | Nothing Left to Hide | minecraft:end_crystal | challenge | done | All 40 secrets | magic: all secrets |
| secrets/cards | secrets/root | Collector | hogwarts_saga:frog_card | goal | done | Fill the album: 24 famous wizard cards from chocolate frogs | magic: HAPPENED card.<n>, all cards |
| secrets/post | secrets/root | Owl Post | hogwarts_saga:enchanted_letter | task | done | Send a letter. The owlery is up the west tower | magic: HAPPENED post.sent |
| side/root | story/root | People Have Lives | minecraft:feather | task | done | Help somebody. A quill over a head means they need something | story: HAPPENED sidequest.<id> |
| side/five | side/root | Good Neighbour | minecraft:cookie | task | done | Finish 5 side quests | story: 5 side quests |
| side/all | side/five | Everybody Knows You | minecraft:cake | challenge | done | Finish all 15 side quests | story: all side quests |
| bosses/rematch | story/c7_dawn | Once More | minecraft:iron_sword | goal | done | Beat any boss again from the menu. Next: all seven | bosses: BOSS_DEFEATED in stage c8_after |
| bosses/all | bosses/rematch | Undefeated | minecraft:netherite_sword | challenge | troll, basilisk, dementors, dragon, voldemort_return, nagini, voldemort_final | Beat all seven bosses again after the ending | bosses: the same, criterion = boss id |
| wandlore/root | spells/bench | The Other Wandmakers | minecraft:amethyst_shard | task | done | Only with the Wizarding World mod: craft its Wand Crafting Table (diamond, amethyst, book, planks) | magic: HPWW's Wand Crafting Table in the inventory |
<!-- /gen:advancements -->

## 16. Work per module

Everybody also delivers `NOTES.md`, `docs-data.json`, `lang/en_us.json`, and unit-testable logic without Minecraft classes where possible.

**core** (first)
- `SagaCore`, `client/SagaCoreClient`; `StateImpl` (SavedData), `PlayerData` (attachment), `Sync` (snapshot payload), `Catchup` (rewards by id), `RewardCheck` at server start.
- `compat/` the HPWW fixes and wheel guard; `compat/Letter`.
- `world/MapPlacer`, `world/MapIndex` (templates and markers), `world/Biomes`, `world/Protection` with its self-test, `world/DeathRule` (`Lethal`), `world/Clock` (`SchoolTime`), `world/AnchorWatch`.
- `TravelImpl`, `command/HogwartsCommand`, `command/SagaCommand` (`objective`, `letter`, `admin setstage|setchapter|reset|start <boss>|rank|unlock|give|place|perf|selftest`), `CreativeTab`, `PostBox` storage.
- Items: letter, portkey. Data: dimension, clock, timelines, biomes, damage types.

**castle, grounds, forest**
- `modules/<m>/gen/*.py`, deterministic, using `tools/nbt.py`; output chunk columns and `saga_map/<m>.json`. For review the generator makes in `docs/`: outlines from three sides, a top view per storey.
- castle: also blocks pensieve, candle, banners, ceiling, portraits, trunk; the common rooms' doors; the Odd Stair. grounds: also land, hills, Diagon Alley, the train and the other hidden sets, carriages. forest: also the willow (entity, model, knot).
- Order: outline, then walkable shells with all markers so others can test, then rooms, then the hero shots.

**magic**
- First the hook table 4.4 in one test jar. Then `mixin/`, `input/` (bolt, ward, loadouts), `spell/` one class per spell, core tier first; `spell/TempBlocks`, `spell/Combos`; `client/SpellBookScreen`, `client/SpellHud`.
- `broom/Flight` (pure maths, tested), `broom/BroomMixin`, `broom/Stamina`; `quidditch/Match, Bots, Balls, Commentary`.
- `beam/BeamStruggleImpl`; `patronus/*`; `animagus/*`; `item/*`; `potion/*`; `shop/*`; `post/*`; `map/*`; `secret/Secrets`; `looks/*`; `Rewards` registrations; `Houses` (points, cup).

**mastery**: `SkillsImpl`, `Xp` (pure, tested), `lesson/RoundMachine` and the six shared pieces, `lesson/<subject>/*`, second forms of 7.2, `exam/*`, `client/SkillTreeScreen`, lesson data in `data/hogwarts_saga/lessons/*.json`. Order of work and cuts: classes-mastery.md 11.5.

**creatures**: entity, model, animation, sound per row of section 10; students and timetables; `Ambient` spawner near players, Peeves; the hippogriff hook; wizard_book pages.
**bosses**: `fight/FightBase` (phases, downed, arena, scaling, cleanup, damage limits, tells), one package per boss, `client` models and music, rematch modifiers.
**story**: `StoryEngine`, `chapter/Chapter1..7`, `npc/SagaNpc` with rig, skins and renderer, `side/*`, `Lines` (all text by key), relics, the album's moments, the hat and Ollivander as people.
**guide**: generators for advancements, recipes and unlocks; `ObjectivesImpl`, `client/ObjectiveHud`, UI sprites, `DialogueScreen`, `TitleCard`, `MenuScreen`, `JournalScreen` with album, `SettingsScreen`, `Ping`, wizard_book chapters.
**vfx**: `FxImpl`, `client/Ribbons`, `Trails`, `Bursts`, `SkyMood` (dark mark), `Reflections`, `Impostor`, late mirrors, `Shake`, `Cinematics`, post effects, all sound events and ambience.
**shared tool**: `tools/lint.py` (core): markers, icons, models, textures, lang keys, spells, rewards, notes and awarded advancements, `HAPPENED` names, biome ids, personal data, forbidden colour.

**Proofs before building on them**, each small and early: the hook jar (magic), one dense column on the small server (core, castle), ceiling sample (castle), reflection in a basin (vfx), fog and time under Iris (vfx, core), the FH hat and ceremony with `SagaNpc` (story).

**Order of delight**, if time runs short: enchanted ceiling, name on the map, wands raised for Dumbledore, McGonagall's cat, your Patronus, Snitch and the walk, train, Peeves, Snape's thread and doe, far shore, winter ball, then Animagus and Diagon Alley's extra shops.

## 17. How we know it is done
1. `build.py`, `lint.py`, `--templates`, `design_data.py --check` pass.
2. Dedicated server and client start with FH, with and without HPWW; no error lines of ours. Tests run with `-Dsaga.strict=true`.
3. A scripted run with `/saga admin` goes through all stages, one player and two, with a disconnect in the middle of every boss and lesson, a player who joins in chapter 4, and one who was sorted before. The same without the game: `modules/story/test/run.sh` plays every stage with players who follow, who roam first, who wander off or change their mind in the middle, who go the other way where there are two, one who follows beside one who roams, and two who never begin.
4. A person plays the story from the letter without help. Time per stage is written down and replaces the plan.
5. Death, logout, restart and full inventory are tested in every scene that lends or takes something.
6. The checklist at the end of world-story.md section 8 is answered for every stage.
7. Tick time with two, four and eight players is measured against section 3.4, per module.
8. **Hero shots** (generated, `design/shots.json`): each camera taken with vanilla and with Complementary, at render distance 10. A reviewer gives 1 to 5 for outline, focal point, colour, light and life; anything below 4 goes back. Also one sheet of all spell impacts, one line-up of all creatures beside FH's, and every screen at 320 x 240, 854 x 480 and 1920 x 1080. Positions are starting values.
<!-- gen:shots -->
| Shot | Position | Yaw | Pitch | FOV | Time | Mood | Stage | The eye lands on |
|---|---|---|---|---|---|---|---|---|
| headland | 84 66 150 | 157 | -14 | 60 | NIGHT | lamplight | c1_crossing | the whole castle above the cliff, windows doubled in the lake |
| bridge | 0 84 128 | 180 | -14 | 65 | DUSK | festival | c1_sorting | gate, clock tower behind it, two depth planes at each side |
| entrance_hall | 0 83 34 | 180 | -8 | 75 | NIGHT | lamplight | c1_sorting | hourglasses, both stairs and the dungeon door in one view |
| great_hall_door | 40 83 8 | 180 | -10 | 70 | NIGHT | lamplight | c1_sorting | candles in depth, the dais window, real sky above |
| great_hall_dais | 40 84 -26 | 0 | -5 | 75 | DAWN | dawn | c7_dawn | long tables and the doors, sun through the ceiling |
| common_room | 70 113 -52 | 180 | 5 | 75 | NIGHT | storm | c1_mirror | the fire |
| library | 45 99 50 | 180 | 25 | 75 | DUSK | damp | c2_writing | three storeys of shelves with one bright desk |
| potions | -40 73 -22 | 180 | 0 | 75 | NOON | damp | c2_remedy | coloured bottle light on wet stone |
| chamber | 0 33 14 | 180 | -8 | 70 | - | damp | c2_basilisk | the face at the end, one shaft of green light |
| hogsmeade | -48 69 300 | 270 | 0 | 65 | DUSK | cold | c3_lights | crooked roofs in snow, the inn sign |
| forest_deep | -300 66 20 | 90 | -8 | 70 | NIGHT | rust | c6_doe | one silver light between trunks |
| willow | -128 66 -88 | 135 | -18 | 65 | DUSK | cold | c3_willow | the tree against the sky |
| pitch | 230 100 60 | 180 | 20 | 75 | NOON | festival | c3_match | hoops and house stands, castle behind |
| tower_mark | 94 143 6 | 210 | -40 | 70 | MIDNIGHT | dark_mark | c5_tower | the mark, green light on the parapet |
| clearing | -246 66 10 | 120 | -5 | 60 | MIDNIGHT | truce | c7_forest | four figures and the dark between them |
| courtyard_dawn | 0 84 86 | 180 | -12 | 65 | DAWN | dawn | c7_dawn | the bell arch, scaffolding, first sun on the roofs |
<!-- /gen:shots -->

## 18. Known risks
| Risk | Plan |
|---|---|
| No mixin has run yet, ours or the HPWW fixes | core and magic start with a server and client launch test before building on them |
| Scope: see the counts at the top | core tier and the order of delight first; list cuts as gaps; remove cut things from data and advancements |
| Map size limit 8 MB (hills, land, castle) and placing time on a small server | measure with the first castle shell and the first piece of hills |
| Ceiling, reflections, impostor and fog with shader packs | small samples first, each has a fallback |
| Broom feel for the second viewer | test with two clients early |
| Gaze, stealth and rhythm depend on latency | windows include 4 ticks; judge on the server |
| Nine bots with the full flight function | measured share; fallback to four a side |
| Balance and minutes | tuned only on paper |

## 19. Sources
Reviews, canon layout and co-op references with links: research/world-story.md section 9. Licences of anything reused: research/craft.md section 11 and `CREDITS.md`. Canon names are facts; every line of text, riddle and note in the mod is to be written new.
