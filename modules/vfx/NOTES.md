# vfx: notes

Effects, sounds, sky and camera of Hogwarts Saga, behind `dev.saga.core.api.Fx`. Everything is drawn from one 512 px sheet in three render types: matter (opaque, writes depth), soft cover, added light, in that fixed order. A frame costs at most three draw calls plus reflections. All pictures and sounds are made by the scripts in `gen/`; nothing is borrowed, so CREDITS.md needs no entry.

## For other modules

Unknown names draw a sparkle (burst), a plain beam, or nothing (attach, screen, sky) and are logged once.

- **burst**: all names of design/effects.json. Extra names:
  - `cast.<spellId>`: flash and voice at the wand. For spells that do not fly (protego, lumos, revelio, ascendio, ...) it also draws the spell itself on the ground below.
  - `hit.<spellId>`: the spell's own impact with its colour and what stays. **Magic should use these two**; `argb` is ignored for them, except for the basic bolt, which keeps the caller's colour. A plain impact name with exactly the spell's main colour gives the same picture.
  - `tell_step`, `tell_ward`, `tell_open`: the three signs of danger with their sounds (DESIGN 7.1). For `tell_step` the scale is the radius in blocks.
  - `dark_arrival`, `dark_step`, `dark_surge`, `dread_end`: Voldemort comes, moves, grows angry, is gone. `cast.nox` is played by itself when `lumos` is taken off.
  - `ward_return`: a perfect ward throws a spell back. `mark_piece`: tears a piece from the dark mark; scale is the share (0.25 = a quarter), the position does not matter.
- **trail**: follows a projectile until it is gone; may be called before or just after the entity is added. The subject's colour is a second thread from rank 1 on.
- **attach**: all design names, and `late_mirror`: put it on an invisible entity standing in a wall and facing out of the glass (2 wide, 3 high above its feet); the viewer appears in it half a second late.
- **dread**: `dread_1..3` on the boss: wisps, a shadow that is not quite his, cold light behind him, and for players near him silence, dimming and frost on the screen (setting `saga.opt.dread_screen`; figures `jump_scares`, breath `whispers`).
- **screen**: besides the design names `omen` (a figure at the edge of the view, gone at the second look), `hush` (silence) and `green_light` (a slow green tell before the killing curse). `hit.avada_kedavra` within 26 blocks brings its own fast green and hush.
- **struggle**: balance is 0 (losing) to 1 (winning), 0.5 is even. Seen by everybody within 72 blocks; send it at least every 2 to 3 s while it runs, it disappears after 60 ticks of silence.
- **sky**: `Stage.mood` is applied by itself on every stage change. A mood set with `Fx.sky` stays until the next stage or call.
- **cinematic**: the first key is held for its own ticks; every further key is reached in its ticks along a smooth curve. Any key skips after half a second. Players cannot be hurt (except by /kill and the void). `done` also runs when time is up plus 5 s, on death, dimension change and leaving. Keep the path inside loaded chunks near the player: the camera does not load any.
- **reflect**: pools are the water block in the middle; the surface height is read from the water.
- **sound**: any sound event path of our namespace, also of other modules.
- **Effects bring their own sounds.** Do not play a second one, or use a sound instead of an effect's. (`Fx.sound("vfx.burst.X")` within 8 blocks of a burst X sent earlier in the same tick is dropped; the other order still plays twice.)
- Player settings `saga.opt.*` (shake, roll, flashes, blur, particles, motion) are obeyed here, nobody else needs to check.

## How it looks by day
Added light vanishes on snow and in the sun. `Painter.shade` (0 dark .. 1 bright, set once a tick from the light around the viewer) puts a darker cover under every bright light shape. A new effect gets this for free; the danger signs have a dark ground of their own.

## Far castle, lake, mark
`engine/Impostor` draws the castle while its chunks are not loaded, from `assets/hogwarts_saga/fx/castle.bin`: the real blocks reduced to large faces, windows, trees and spires. **Run `castle/gen/castle.py snapshot.npz` and `vfx/gen/far.py snapshot.npz` again when the castle changes.** Its flat ground fades into a shore that is lost in the haze. `Impostor.glints` lays warm streaks on the lake under lit windows, for the real castle too. The dark mark is a relief of smoke with a real snake, turned towards the viewer.

## Sounds
`vfx.cast.*`, `vfx.burst.*`, `vfx.tell.*`, `vfx.struggle.*`, `vfx.screen.*`, `vfx.mark.*`, `vfx.dread.*`, `vfx.place.*` (loops: castle, dungeon, forest, lake, chamber, village), `vfx.mood.*`. Synthesised by gen/sounds.py; 285 files, several takes for what is heard often.

## Files
`engine/` draws and knows nothing of the game; `client/` connects it; `FxImpl` and `Net` are the server half. `gen/`: atlas.py (sheet and Sprites.java), looks.py (Looks.java from design/), far.py (the far castle), post.py (screen effects), sounds.py (needs numpy, ffmpeg), docs.py. Run looks.py and docs.py again when design/spells.json, massing.json or moods.json change (the mood colours themselves are written in `client/Mood.java`).

## Checks
- `python modules/vfx/test/sheet.py [out] [bursts spells grey other sky bright bench duel flat fp:<spell,..> orbit:<name,..>]`: contact sheets without the game, first-person views, turns round an effect, a warning for effects that are flat from the side, and a speed test.
- `python modules/vfx/test/load.py [--iris]`: mixins, packets, render types, mirror and camera maths. No window, no world.
- `python modules/vfx/test/client.py --work <abs> --plan flat|sky|boss|moods|all --only core,vfx[,castle|,bosses] [--mods all --pack shaderpack.zip]`: pictures from the real game. `boss` needs the bosses module: Voldemort at 3, 10 and 30 blocks, the duel, a shield from inside, the basilisk in a pool.
- `bash research/tools/check.sh modules/vfx`: the shader and post effects.

## Known gaps, honestly
- No person has heard the sounds. They were measured (length, level, loop joins).
- Seen with Complementary Reimagined r5.10.1 (Iris 1.12.3, Sodium 0.9.3) on 1 Jan: casts, hits, struggle, dread, mark, moods, far castle and the pool all draw. Other packs were not looked at; packs that draw their own sky take only part of the mood's colours, so with any pack the finished picture is graded as well (`Mood.grade`, `gen/post.py` MOOD; weaker under a roof).
- On the test machine (integrated graphics) the real game ran at 30 to 60 fps by day and about 30 at night, 16 to 24 with the pack, and about the same with no effect on screen.
- A mirrored entity may have up to 72,000 vertices (the basilisk has about 44,000 with its glow layer). Above that, or if recording fails, a glyph takes over until the next start and the log says why.
- Late mirrors drop faces that cross the frame instead of cutting them.
- The rim light of the dark mark is ordinary light tinted by the mood, not green by itself. Lights of the mark and of `lumos` are light blocks on the client only.
- FH's own particles are not switched off here (magic does that). HUD parts that FH or other mods draw outside the Fabric registry stay visible in camera scenes.
- Speed on weak hardware: only the drawing code was measured, not the GPU.

## Requests
- bosses (`FightBase`, lines 396 to 404): `Fx.struggle` gets the raw balance from -1 to 1. The contract is 0 to 1, so an even fight looks lost and a losing one sits at the end of the beam. Pass `.5f + balance / 2`.
- core: `Fx.struggle` has no colours, so the picture is always red against green. `CamKey` has no field of view and no roll; camera scenes cannot use them.
- story: play a burst before its extra sound, or leave the sound out.
- bosses, creatures: use the `tell_*` names, so that the signs look the same as in class. mastery has its own `tell` sounds; with `tell_*` bursts both would play.

## Conversations
`CameraFx.talking` turns the view to `ClientSaga.speaker()` (set by guide) in about ten ticks, steps back if the speaker is nearer than 2.3 blocks and returns afterwards. Off in third person and with reduced motion.
