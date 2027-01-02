# Module forest

The Forbidden Forest west of the castle, the Whomping Willow with the passage below it, and the Flying Car. The forest was built and checked by scripts; **none of this has run in a game yet** (see Known gaps).

## What exists
- **Map** (`gen/build_forest.py`): 717 templates, 54 markers and the three biomes of the forest. 671 hand-shaped trees in six classes, 16 root arches, 22 paths. The generator stops or prints FAULT if a path is blocked, a marker cannot be reached or a lit path is too dark.
- **21 blocks**, all sculpted from boxes (`gen/kit3d.py`, `gen/art.py`), with their own item displays. With items: Pale Mushroom, Moon Bloom, Gloom Fern, Lantern Moss, Burnt Rune, Webbed Lamp, Star Stone, Bracken, Root Tangle, Shelf Fungus, Broken Broom, Egg Sac, Cocoon, Old Bones, Giant's Marble, Hermit's Scraps, Forest Trace. Without: Willow Knot, Unseen Bridge, Star Inlay, Moonbeam. Light levels are in `ForestBlocks`, `gen/world.py` and `gen/resources.py`; the last one refuses to run if the code differs.
- **Willow looks** (`gen/willow.py`, `client/WillowRenderer`): the knoll is 2 blocks high, so the trunk marker is at y 66 and the knot at y 67. Leaf strands on the branches hang on their own `hang_*` bones, which the renderer keeps upright with a swing; on the ground they fold. The crown turns up to 11 degrees to the nearest player, the branches do not, because the server decides where they strike. Pressing the knot sends a light along the roots to the way down.
- **Car lights**: the cones exist only in the glow mask and show when it is awake. The light in front is two light blocks in each player's own copy of the world; the server never places them.
- **Whomping Willow** (`WhompingWillow`, `Willow`, numbers in `Reach`): slam, sweep, root tremble, and a swat for brooms. The server counts the blows, the animation only shows them. Pressing the knot freezes it for 400 ticks and opens the roots. A spell on the knot works from 10 blocks with Herbology or Charms at Adept. Relashio makes it flinch. After repeated hits it leaves longer gaps.
- **Passage** (`Passage`): `story.tunnel_a` to `story.tunnel_b` and back with `Travel.hop`. Whoever comes up from below is let out. Only walking into an end takes a player (`Ends`): somebody the story or a login puts there is not thrown back.
- **Flying Car** (`WildCar`, `Car`): feed it anything a furnace burns. It looks at you for two minutes. Once per player it comes to the spiders' hollow at 35 % health or on a deadly hit.
- **Centaur circle** (`Stars`): three stones to turn. They reset a minute after everybody has left. When they are already lit, a player who has not solved them can touch one to start over.
- **Ten hidden places** (`Places`) and five loot barrels. Eleven original sounds (`gen/sounds.py`).

## For other modules
Fired with `SagaEvents.happened`:
| name | when |
|---|---|
| `willow.frozen` | knot pressed or hit; everybody within 18 blocks gets it |
| `forest.tunnel` | came out of the other end of the passage, also when the story hopped them. magic answers with `passage.willow` |
| `forest.<id>` | once per player, a hidden place is solved. `<id>` is the id in design/secrets.json. magic answers with `secret.<id>` and the reward |
| `forest.hermit_page.<1-3>` | read that version of the notes |

Player flags (`SagaState.player`): `forest_<id>` (solved, to catch up later), `car_fed`, `car_rescued`. World flag: `willow_known`.

The inhabitants (centaurs, unicorn, thestrals, bowtruckle, spiders, Aragog, Luna) belong to creatures and story. Their standing spots are the `npc.*` markers.

`story.tunnel_a` is at -163 57 -90, the end of the 45-block tunnel, not at -150 60 -120 as in DESIGN.md. Use the marker, not the number.

## Requests to other modules
- **core**: fog of the deep ring about 1.5 times brighter and bluer (try `#161b20`), of the middle ring `#34423f`; lighter leaf and grass colour in both, so that trunks stand out; falling leaves as a biome particle in the edge ring.
- **tools**: a lint check that reports block items whose model is flat (`item/generated`).
- **grounds**: the forest gateway (two leaning trees, fence, pumpkins) stands at the lawn border, where the main path enters the forest; keep the lawn in front of it free. The willow lawn is clear to a radius of about 43 blocks.
- Marker `forest.star_lines` lists the inlaid lines of the centaur circle that light up when it is solved.

## Commands
```
python modules/forest/gen/build_forest.py [--dry] [--keep FILE] [--shots FOLDER [--only NAME ...]]   map (pictures need numba and Pillow)
python modules/forest/gen/art.py | willow.py | car.py | sounds.py | resources.py        textures, models, sounds (ffmpeg), texts and docs-data.json
python modules/forest/gen/review.py FOLDER [NAME ...]                                   pictures with willow and car; FOLDER holds canvas.pkl from --keep
python modules/forest/test/run.py                                                       checks in a bare JVM (JDK from SAGA_JDK, build/local.json or JAVA_HOME)
```
Run `resources.py` last: it reads the map and the Java code.

## Known gaps
- Never started in a client or on a server. Unseen so far: the willow and car in motion in the game, entity spawning and syncing, sounds in the mix, particles, the biome fog, and everything under Iris shaders.
- Damage, pauses and the time to reach the knot are balanced on paper only.
- The willow has 1528 boxes and the forest thousands of sculpted plants; the frame rate is not measured.
- All pictures come from our own preview renderer, not from the game. Brightness at 50 % and with shaders is unknown.
- The tick budget (0.1 ms) is not measured. `/saga admin perf` shows it as `forest`.
- `forest.tunnel`, `forest.<id>` and `forest.hermit_page.<n>` are not listed in design/happened.json, so tools/lint.py reports three open items.
- The sounds were measured, not listened to.
- The deep ring is very dark on purpose; the doe, nest, hermit, gate and back paths have stretches without light.
- Low branches do not collide with players; only the root mound is solid.
