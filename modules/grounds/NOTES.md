# grounds

Everything outside the castle and the forest: land, lake, hills, Hogsmeade, station and train, Hagrid's hut, Quidditch pitch, shack, graveyard, dragon arena, and the sealed sets below the ground (Diagon Alley, pillar, train, white station, memory stage). Plus code: 133 modelled props, the train's windows, the horseless carriages and the wind at the map's edge.

**Never seen in the running game.** Everything below was checked with the module's own Python tools, with javac, and with the game's classes outside the game. See "Checked" and "Not checked".

## What exists
Order to run, in `gen/`: `props.py`, `carriage_art.py`, `build_grounds.py`.
- `props.py` with `props_*.py` draws textures and models of all props (984 models) and writes block states, items, loot tables, names, `PropTable.java` and `props.json`. Large models are cut into block cells. `kit.put` places a prop with all its cells.
- `GroundsProp`, `MovingProp`, `WetProp`: the blocks. Shop signs swing, flags wave, the station clock follows the school's own clock, chimney pots smoke. The moving parts rest when the camera is far away.
- `build_grounds.py` builds the map and writes `data/hogwarts_saga/structure/grounds/*.nbt` and `saga_map/grounds.json`. `--no-write` only checks, `--dump FILE.npy` keeps the world for the pictures. Same input, same output. Needs the Four Houses jar (SAGA_DEPS or build/local.json).
- `check.py`: walking, light, markers, the snake's holes, and things that would fall, flow or hang in the air. It must end with "no problems" and only zeros. `sight.py DUMP` lists which castle towers each point of the boat ride sees.
- `view.py` and `sheet.py` draw the places named in `views.json` with the real models. `docs/*.jpg` come from there: drawn pictures, not screenshots.
- `hogwarts_saga:train_window[phase,upper,south]`: 16 tiles per side, 128 frames, one frame every 2 ticks, so a loop of 12.8 s.
- `hogwarts_saga:carriage`: 4 seats, from the first day, closed from c7_bell until c7_dawn. One waits near the station and one before the gate while a player is within 72 blocks. It leaves 3 s after somebody sat down, rides `path.carriage` in about 40 s and turns round. Never saved. The box table in `carriage_art.py` must match `client/CarriageShape.java`.
- Wind at the edge (`Edge`, `client/EdgeWind`): starts 18 blocks outside x -380..380, z -200..400 and pushes walkers, brooms and gliders back. Client side. Not in creative or spectator mode, not in camera scenes. The server does not enforce it.

## For other modules
- Markers: all names design/markers.json and design/secrets.json ask of grounds, plus `hogsmeade.*`, `diagon.*`, `quidditch.*`, `grounds.*`, `lamp.1` to `lamp.176`. Hoop centres are `quidditch.hoops_north` and `_south`; their opening is six blocks.
- bosses: the second hole of the snake moved from (153 64 263), which lay behind the stairs, to (143 64 266). The fallback list in `NaginiFight.java` still has the old place; it is used only when the marker is missing.
- core: the lake would profit from a biome of its own with darker blue-green water and fog. It now shares `hogwarts_saga:grounds`, which core owns.
- vfx: low mist over the graveyard belongs there; the land is ready for it, no mist is made here.
- creatures: a thestral belongs 3.1 blocks ahead of a `hogwarts_saga:carriage` along its yaw.
- forest: it lays out the willow's clearing also east of its border; x -150..-123, z -140..-88 (`WILLOW` in `gen/land.py`) is left empty here.
- castle: its edge is flat at y 63 all round and no block of ours is inside its footprint. Shops, inn and shack also use castle props (sconces, armchairs, scales and so on).
- Sealed sets have no way out on foot, on purpose; the story moves players in and out.
- Chests use `chests/grounds_cupboard`; the bank vault, the lake grotto and the mirror nook use `chests/grounds_secret` (coins).

## Checked (1 January, after the rework)
- 9 of 10 anchors standable, light 8 or more, reachable on foot from 0 64 125 (own walking simulation). The tenth is Diagon Alley, see above.
- 7 of 2487 path points (0.3%) have light below 8.
- All 2253 templates load with the game's own code; that tool does not check our own blocks. Every state of our blocks used in the map has a model.
- `build.py --check grounds` and `lint.py --only grounds` pass.
- Boat ride against blocks in the sizes of design/massing.json: nearly all towers show on the open water, the crag hides most of them for three points, and from point 9 to the headland all nine show.
- No block above the road within 1.3 blocks of `path.carriage`.

## Not checked, known gaps
- No test in the game: placing time, frame rate with this many modelled props, swinging signs, flags and clock hands, animated windows with Sodium or Iris, the carriage ride, light as the game makes it. No screenshots, neither vanilla nor with Complementary.
- The seam with castle and forest was last looked at on 31 December; look again after they are rebuilt.
- The pitch board is a fixed model; house points, score and time are written on it by magic (`client/Board.java` looks for the block `stadium_board` at x 233, z -61).
- Most of the small landmarks have no interaction or secret of their own.
- The village street is flat; the contract fixes the anchors there at y 64.
- The crag's ledges repeat themselves when seen from close by.
- The hills end sharply behind their crest. Visible only from high up on a broom; the wind keeps players in front of it.
- Map size: 3.59 MB as templates.
