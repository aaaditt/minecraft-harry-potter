# core

Everything the other modules stand on: the public api, saved story state, travel, the map builder, protection, time, and the fixes that make the Wizarding World mod (HPWW) run on 26.3.

## What exists
| Part | Where |
|---|---|
| Public api for all modules | `java/dev/saga/core/api` |
| Saved story and player data, sync to clients, rewards for those who were away | `StateImpl`, `PlayerData`, `Sync`, `Catchup` |
| Travel with return to the exact place | `TravelImpl`, `/hogwarts`, letter, portkey |
| Map builder: resumes after a restart, 25 ms per tick at most (`-Dsaga.map.millis`) | `world/MapPlacer`, `MapIndex`, `Piece`, `MapData` |
| Biomes, protection, free plot at Hagrid's, death rule, school clock, visited places | `world/*` |
| HPWW: old data upgraded in memory, text shader fix, letter swap, wheel closed before anything touches the inventory | `compat/*`, `mixin/*` |
| Creative tab with the items of all three mods, post box for rewards without room | `CreativeTab`, `PostData` |
| `/saga objective`, `/saga letter`, `/saga admin ...` | `command/SagaCommand` |
| Plain task line and menu, only if the guide module is not in the jar | `client/PlainGuide` |
| Build, name checks, facts for the wiki | `tools/build.py`, `tools/lint.py`, `gen/docs.py` |

HPWW is never copied or changed on disk. Its files are read from the installed jar while the game loads. What 26.3 changed: loot conditions and functions, `predicate {condition:` in commands, and the item component `swing_animation`, now `attack_animation`.

## For other modules
- Anything that puts items into a player's bag goes through `Rewards.deliver`. It closes an open spell wheel first; otherwise HPWW would overwrite the hotbar.
- Change blocks in Hogwarts only inside `Protection.bypass(..)`.
- Markers and biome boxes come from `data/hogwarts_saga/saga_map/<module>.json`. The marker `grounds.plot` (two corners) is the free building plot. If it moves, change the fallback corners in `Protect` too: clients of a server do not know markers.
- Two map modules may share a chunk column at their border. Files are placed in alphabetical order, so grounds wins over forest where both have a block.
- `lamp.<n>` markers may exist in several map modules; core joins them into one list. Every other marker name must be unique.
- The build packs map templates (`tools/java/Pack.java`, cache in `build/pack`): they lie in the jar as `data/hogwarts_saga/saga_map/<module>/*.nbt`, not under `structure/`. The limit of 8 MB counts the packed size.
- When a later version changes a piece, its whole chunk columns are built again. Chests with something in them and the free plot stay.
- Client code: no `new ItemStack(..)` in fields or constructors of entity renderers. They are created before item components exist, and the whole resource load fails (black screen). Create stacks at first use.
- Run `python tools/lint.py` before you finish, `-v` for open points, `--strict` before a release.

## Tests
`python modules/core/test/run.py server|client|net` starts a real game in `build/coretest`. Results of 31 December, all eleven modules:
| Test | Result |
|---|---|
| Server with HPWW, `--plan all` | 111 of 111 |
| Server without HPWW, `--plan all` | 63 of 63 |
| `net`: a server and two real clients over TCP on one computer | 11 of 11 and 4 of 4 per client, six runs in a row |
| `--plan cut`, then `--plan resume --keep` | finished after the restart; 2,705,301 blocks compared, 0 differ |
| `--plan update`: a later version of the map | 7 of 7; 0 blocks differ |
| `--plan speed --cpus 3 --mem 2500M -D sagatest.real=true` | first arrival after 1 to 3 s, whole map after 74 to 192 s, longest tick 0.4 to 0.8 s at the first arrival |
| Client with HPWW, and again with Sodium, Iris and Lithium (no shader pack) | 8 of 8 each, pictures looked at |

The client runs used a copy of the tree in which the renderer fault named under "Known gaps" was repaired. Fake players of the `server` plans are not real connections; those of `net` are. MapCheck compares with the templates in `modules/`, so do not change them during a run.

## Known gaps
- **Blocks every client (module magic):** `client/Renderers.java`, class `Ball`, creates item stacks in its fields. The game shows a black screen and crashes in a world. Create `looks` and `wing` at the first `extractRenderState` instead; tried, works.
- Not tried: the real dedicated server program, two computers, a shader pack, a rented server (`speed` only imitates one).
- HPWW: Depulso and Lumos were cast by calling their functions, not through a spell bound in the wheel. Levioso, Expelliarmus, Protego, Revelio, the Field Guide pages and its duels were only loaded, not played. Slots of a new wheel are empty until spells are bound in the Field Guide; that is how HPWW works.
- HPWW's own model warnings (missing textures on some Field Guide buttons) remain. They are in its files.
- The free plot has no pistons, dispensers or explosives, and plants do not grow there. A bed or door may stick out by one block.
- English only.

## Follow or explore (DESIGN.md 1.1)
`StoryMode` keeps the choice of each player (flags `explore`, `mode_chosen`) and fires `MODE_CHANGED`. Use `StoryMode.followers(server)` for anything the story does or gives, `Saga.party` for anything that belongs to everybody. `Catchup` pays stage rewards to followers at once, and to others when they choose to follow. Never ask for a stage before something that is not a story scene; `Skills.strength` keeps fights fair instead.
