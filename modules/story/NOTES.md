# story

Chapters, people, dialogs, side quests, Voldemort's appearances and the ending. A bot has followed the line on the HUD through every stage on a real server (core plan `story`, 2 January); **no person has played it.** What was checked is listed below.

## What exists
| Part | Where |
|---|---|
| Building blocks of scenes (walk, talk, find, cast, fight, sneak, rescue, carry, dance, match ..), written without Minecraft classes against `World` and `Hero` | `script/` |
| All stages from `c1_wand` to `c7_dawn`, free time after it, the last scene | `chapter/` |
| 15 side quests, open from the first day, shared by those of a company who took them | `side/Quests` |
| The real world behind the scripts: people, props, foes, camera, map changes, hedges, keepsakes | `server/` |
| Entities `person`, `story_foe`, `story_prop`; 10 keepsakes and the mirror frame; three sounds | `Things`, `Keepsake`, `FrameBlock` |
| Figures, props and lights on screen | `client/` |
| All texts, people and their places | `gen/text/*.txt`, `gen/people.py` |
| Bodies and skins of the people | `gen/cast.py` (who looks how), `gen/figure.py` (the kit), `gen/sculpt.py`, `gen/geo.py` (skins, files), `gen/body.py` (builds all) |
| Things in scenes, keepsakes, the frame | `gen/props3d.py`, `gen/items3d.py` (the sculptures), `gen/itemkit.py` (their kit: `spun` turned shells, `globe` balls, `polish` paint that follows the whole shape, `pose(left=)` for wide things in the first person), `gen/art.py` (builds all and writes the item definitions). The cracks of the mirror come from CRACKS in the guide's `gen/sprites.py`, so that shard and screen match |
| Sounds, wiki facts | `gen/sounds.py`, `gen/docs.py` |
| Pictures without the game | people: `gen/look.py` (quick), `gen/show.py` (as posed by the game's classes, from `faces.bin` of `test/run.sh`; SHOW_PITCH=55 looks from above); things: `gen/itemview.py OUT.png --mode prop story/story/<name>` |

After a change of texts or people run `body.py` (needs numba; it measures everybody, writes `gen/boxes.json` and runs `people.py`), `text.py`, `docs.py` in this order. `body.py snape` builds one person. All art, sounds and lines are our own; nothing is borrowed.

## The people's bodies
- Every person has a shape, `story/figures/<id>.geo.json`, and a skin. `story/body.json` says who uses which file, what swings (`soft`), what glows (`shine`) and how the arms are held. `client/Bodies` reads it, `client/FigureModel` poses it, `client/Sway` moves the cloth.
- Hitbox, eye height and name label come from `box` in `data/.../story/people.json`, measured by `body.py`.
- Borrowed at runtime from bosses and creatures: voldemort, tansy, orivane. If a file is missing, a student stands in. A borrowed file may have more than one root bone; the first is the body.
- `eater` is four people: the client picks a mask by the UUID. Ghosts and the shade fade out below the knee (`misty` in cast.py: alpha in the skin).
- Lying (pose 3): the height over the floor is measured from the posed boxes once per figure; cloth is laid flat strip by strip; Snape and Crane have poses of their own.
- Petrified (pose 6): `<id>_stone_0..5.png`, made by `body.py` for the names in STONE. When the pose ends, the colour comes back from the heart in 50 ticks.

## Things in scenes
- `server/Props` says for every name how the thing stands: LIGHT (quads, the only kind that turns to the camera), REST (on the floor or table below), WALL (on the nearest wall), FREE, TURN (finds), ALIVE (a real creature's body, looks where it goes or at the nearest player). `test/PropCheck` guards it. A new name goes there and into `gen/props3d.py`.
- The server sets place and yaw once (`Stagehand.settle`); things that are moved later keep the distance to their floor or wall.
- Living things borrow the renderer of a creature (`PropRenderer.BODIES`); without the creatures or bosses module they are not drawn. The toad is ours: body, legs and throat.
- In `Inspect`, `Cast` and `Find` the model may be "a|b|c": one for every spot, in their order.
- Medals are worn without a slot: `Medals` keeps the names on the player (synced attachment), `client/MedalLayer` draws them.

## How it behaves
- One to eight players. Each company (`core.api.Company`) has a `Cast` of its own in `Director`: story, stagehand, people and props that only it sees; `SharedBlocks` decides about the blocks of the world. Whoever joins late lands in the running scene. A fall restarts a fight only when nobody of the company still stands. A scene waits if nobody is in Hogwarts and starts again at its current step after a restart. Finished steps, choices and side quests are saved in core's story state.
- No dead ends: every step has a time after which the party is asked whether to skip it. If a lesson or boss is not registered, the story goes on without it.
- `c1_letter` has no scene here. Core ends it when a player enrols.
- Stage rewards and the advancements `story/<stage>` are paid by core (`Catchup`), also to players who were away. Story pays side quests.
- A thing whose marker lies inside a block (tap, loose brick, shelf) comes out on the side of the nearest player.
- Where a marker has fewer points than a scene wants, the others are free places around it (`World.beside`).

## For other modules
- Events used: `lesson.<subject>.<n>`, `boss.<id>`, `willow.frozen`, `menu.last_scene`, wand and house chosen. Events fired: `sidequest.<id>`, `relic.<id>.destroyed`, `glass.whisper`.
- Player flags for the album: `picture_given` and `picture_given.<stage>`.
- There is no public java API. Other modules talk to story through the api of core.

## Tests
`sh modules/story/test/run.sh 20` (JAVA_HOME = a JDK 25, SAGA_MC = the game folder). Bots who know only what the HUD says play the whole story, alone and with two, four and eight, one of them idle in some runs, with leaving players, restarts, lost bosses and missing modules. It also compares places with the blocks of the built map, builds and poses every figure with the game's model classes, and reads all assets with the game's readers.
The bots stand in for real dialogs, real spells, collision and pathfinding. Those are untested.
If the castle is being exported at that moment, places are compared with the last copy of the map, and the script says so. `EngineCheck` covers what bots do not do: nobody free when a skip is offered, players who leave during a ride, private lines, the defences of chapter 7.
Lines with PLACE are not failures. The remaining ones are props that the game moves out of the block, people in the air on brooms, and two arrivals that core or `hopTo` puts on firm ground.

## Known gaps
- Never seen in the game: figures, props, name tags, camera flights, boats, the map changes and timing of lines.
- People walk with the game's pathfinding. Nobody has tested whether they get through the real doors and stairs.
- The Quidditch match and flying stages were only tested with bots that fly straight lines. In c4_flying, Bram flies in straight lines between the rings, so his way still touches rock near his start.
- Peeves does not drop snares on whoever is losing at the gates (DESIGN 6.7). Herbology and Transfiguration both mean fewer enemies there, not snares and barricades one can see.
- A player who stays away for a whole chapter keeps his half of the mirror; Ottilie only holds it before a second player has ever joined.
- The story needs about 90 minutes for bots. Real players will take longer; how much is unknown.
- `reflection` is a generic pale figure, not the player's own skin.
- English only.

## Open world
- `Track` has a place and pauses while no follower is near it (`present`, `away`, `back`). A beat says whether it needs somebody only to begin (`waits`) or all the time (`stays`).
- `Doors`: the lights into and out of the sealed places. A task inside one leads anybody outside to its light. New sealed place = new line there.
- `Acts.Or`: several ways to one end. Side quests keep a crew (`on.side.<id>`, `paid.side.<id>` per player); `opens` is null for every quest that does not continue the story.
- `Encounters`: small things beside the way, for everybody, away from scenes.
- The clock and the sky are held only while a scene is attended (`Story.attended`).
- `StoryBots` plans: STORY, ROAMFIRST, WANDER, FRIEND, and two who never begin. A new way needs its text id in `OTHER`, so that some bots take it.
