# magic: spells, brooms, Quidditch, items, post, shops, rewards

Nobody has played this yet. "Tested" below means tests outside the game.

## What exists
- **Spells** (`spell/`): 48 of our own in The Four Houses' (FH) registry, ranks and new effects for FH's 13, five combinations (`Combos`), wards (`Guards`), timed blocks that always come back (`TempBlocks`). Four slots, three loadouts, quick bolt, ward, sidestep (`input/Wands`).
- **Brooms** (`broom/`): flight like an elytra on FH's brooms (`Flight` is free of Minecraft's world), boost, roll, crash.
- **Quidditch** (`quidditch/`): `Game` holds the rules without Minecraft classes; `Match` connects it. One to ten players, bots fill up; `Lobby` asks everybody at the pitch. 4 minutes; goal 10; the Snitch comes after 75 s, needs 1.2 s within 2 blocks and is worth 150.
- **Patronus** (16 animals), **Animagus**, **beam struggle** (`duel/Struggle`).
- **Items**: 41, among them the Marauder's Map (7 sheets drawn from the real castle blocks), cloak, 24 frog cards, owl post box, letters and howlers, wandmaker's bench, robes, food, joke goods, five potions for FH's cauldron.
- **Shops** (`shop/`): eight shops and Gringotts. **Secrets** (`secret/`): 40 hidden places. **House points, House Cup** and every reward name (`reward/`).
- **Bodies**: all items and blocks are box models sculpted by `gen/itemkit.py` (`items3d.py`, `things3d.py`). Everything that moves is a mesh on bones (`gen/rig.py`, `gen/meshes.py` -> `assets/hogwarts_saga/magic_mesh`), loaded by `client/Mesh` and posed in `client/Renderers` (Patronus, riders, balls, knight, serpent, decoy, thrown things, frog, howler), `client/Worn` (robes, coat, scarf: cloth follows limbs, lags and blows), `client/Quidditch` (crowd; three boxes each beyond 60 blocks) and `client/MapHands` (the map opens in both hands before the sheet fills the screen; others see the reader).
- **Chocolate frog and Howler** are the entity `lively` (`item/Lively`): the frog hops off and is caught by hand, attack or, when tired, by walking into it; the Howler rises, shouts as long as its text and burns.
- **The Four Houses' potions and brooms** have our models (`gen/fh3d.py`) and its 13 spells our icons (`gen/glyphs.py`). Only files in `assets/four_houses` point to them; they win because Fabric sorts mod packs by id.
- HUD and 8 screens (`client/ui`): each is a `View` that draws on a `Canvas`, so tests can draw it without the game.

## For other modules
- Reward names: `item:<ns:id>`, `spell:<id>`, `bundle:<name>`, `look:<id>`, `knuts`, `points`, `card`, each with `*n`. A bought spell or broom that the story gives again pays its price back.
- `BeamStruggle.start` from the api works; false means the player is not free.
- Entities with the tag `saga_boss` count as bosses for FH's curses.
- Events sent: see `design/happened.json`, "by": "magic". Markers read: `secret.*`, `passage.*`, `scroll.<spell>`, `hogsmeade.*`, `quidditch.*`.
- Settings read: `saga.opt.struggle` and those named in `client/BroomView`.

## Tests (`test/run.sh`, all pass)
- `GameSim`: 800 bot matches and 60 with a simple player.
- `PreviewCanvas`: screens and HUD at 320x240, 427x240, 640x360; no missing text or picture, nothing outside its page, no overlapping buttons.
- `MeshView`: poses every mesh with the code of the game and fails on a missing mesh, a missing texture or a corner far away. `python test/meshview.py FACES OUT.png [words]` draws the result; `test/sheet.py` does the same for item and block models.
- `view.py` (not in run.sh): opens the real game and photographs all of it.
- `gen/docs.py`: fails if an item or spell has no source in survival. It looks for the code or data that gives it; it does not play.
- `load.py`: starts Fabric's class loader without the game. All 29 mixins apply, both entry points run (ours before FH's), every item has name, model and texture, loot tables parse.

## Known gaps
- Food is not placed on tables and has no bite stages; drinks do not sink or steam while drunk; a card does not turn over in the hand. None of the showpiece ideas of the art review were built.
- The pictures of `view.py` come from a flat world with `core` and `magic` only: no castle behind them, no measured frame rate, and the shop has no panel sprite (it belongs to `guide`).
- With a shader pack the Patronus has a lit body and a glowing shell (`Renderers.Patronus`): a glowing body becomes one white glare.
- Looked at in a real single-player world (`view.py`: bodies, clothes, map, screens, crowd as still pictures). How flight, a whole match, packets, two players and a dedicated server behave is still unknown. Tick cost was measured only for the Quidditch rules (6 to 18 microseconds).
- Our HUD replaces FH's layer `four_houses:spell_hud`, now or, if FH starts later, once every mod has started. `load.py` tests the late case with a stand-in layer; FH's own client part does not run there.
- The Marauder's Map is drawn from the castle, grounds and forest templates. After any change to them run `gen/plans.py` again (last run: 1 January, late).
- A borrowed face (Polyjuice) is lost when the player leaves the game; the effect's time runs on without it.
- The field note `block_curse` comes only from another player's curse. See the request to bosses.
- English only.

## Requests
- **grounds**: the block `butterbeer` (added 1 January) has the id of our drink; both write `items/butterbeer.json` and the full build stops. Please rename the block, for example `butterbeer_mugs`.
- vfx: the spell effects still show flat items; they belong to that module.
- **bosses**: in `FinalFight`, where Protego stops the Killing Curse (`shielded` with Resistance), add `Skills.note(p, Subject.DEFENCE, "block_curse")`. Without it a single player cannot get that note.
- **castle**: block loot tables use the format from before 26.3 (`conditions`, `"condition": "minecraft:..."`). 26.3 ignores that part silently, so `survives_explosion` has no effect. New form: `"condition": {"type": ...}`.
- **mastery**: the sidestep base is now 80 ticks, as designed; the remark in its notes is out of date.
- **vfx**: `magic.whistle` and `magic.secret` exist now; the remark in its notes is out of date.

Files in `assets`, `data` and `docs-data.json` are generated: `python gen/{lang,art,plans,sounds,data,docs}.py`; `art.py` calls the other art scripts and takes some minutes. Nothing is borrowed; art and sounds are made by these scripts.

Open world: no shop looks at the chapter. Barnaby also sells what otherwise only the story teaches, dearer or for a rank. Cursed scrolls: Defence Expert, or after the story.
