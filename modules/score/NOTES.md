# score: music, the sound of places, and what used to be silent

Everything is synthesised by the code in `gen/` (numpy, ffmpeg for the ogg files). Nothing is sampled and nothing is borrowed; no melody comes from a film, a game or another work. Nobody has listened to it: it was measured and looked at as spectrograms.

## What it does
- **Music** (17 pieces, 64 to 118 s, stereo, streamed): `score.music.*`. `Conductor` decides once a second, `client/Orchestra` plays. In the main menu and in the Hogwarts dimension the game's own music stays silent; in every other dimension this module does nothing.
  - A piece is heard to its end, then 60 to 170 s are quiet. The option "Music Frequency" shortens that (x 0.5, x 0.1). Twelve seconds in another place change the piece, a walk through a door does not.
  - Danger (something hostile within 15 blocks that is after somebody, or that has just hurt you) and brooms change it at once.
  - Any other MUSIC sound of our namespace (bosses, the waltz) or a record within 56 blocks: ours fades out and waits 20 s afterwards. In talk and camera scenes it goes down to about half.
  - `c7_goodbye`, `c7_forest` and the moods `truce` and `white` have no music at all.
- **Places** (`client/Ears`): looks at the blocks around the player (27 sections, one every other tick, palette first) and gives fires, cauldrons, clocks, shores, windows in the rain, greenhouse plants and the train a voice where they stand. Nothing depends on a new map: old worlds and a player's own fireplace sound too. Fixed spots: tower clock, courtyard fountains, Great Hall at meal times, the two inns. vfx `Ambience` still plays the bed of each place; this adds the near things.
- **Single sounds**, about one every half minute: pupils, a far door, a portrait that mutters or snores, a staircase, owls, jackdaws, a fish, shop signs, pipes.
- **Silent things** (`Touch`, `client/Pages`): cloak, Remembrall, letters, cards, frog box, butterbeer, star chart, bench, crate, post box, changing a picture or a prop, feeding a Fire Crab, boarding a carriage, screens of the saga, house points. Nifflers and Hippogriffs of The Four Houses have their own voices (two small mixins), Dementors breathe.
- Sounds made for other modules wait for the edits in `REQUESTS.md`.

## Use from other modules
`Fx.sound(level, "score.castle.stone_door", pos, 1, 1)` works for every event. To keep music away, play your own on `SoundSource.MUSIC`.

## Change something
- `python gen/foley.py [name]`, `python gen/music.py [piece]`, then `python gen/data.py` (sounds.json, subtitles, `ScoreSounds.java`).
- `gen/pieces.py` holds the scores, `gen/orchestra.py` the instruments, `gen/clash.py` checks the scores for wrong notes, `gen/look.py` draws spectrograms.
- Levels: music -19 to -24 LUFS, loops -27 to -33 LUFS, single sounds by their loudest 200 ms (-15 to -28). Levels in the world are in `Ears.LOOPS` and `Orchestra.LEVEL`.

## Tests
- `python test/audio.py`: loudness, peak, silence, loop joins, clicks at the ends of all files.
- `python test/conductor.py`: days of music without a game, and the place table against all anchors.
- `python test/client.py --work <folder> --jar <jar>`: the real game, which sounds the engine plays where. Needs 4 GB of free memory.

## Checked on 1 January 2027
- `audio.py`: all files pass; 16.9 MiB. `conductor.py`: all pass; music sounds 37 to 51 % of the time (Chamber 75 %).
- `client.py`, third run, with the edits of REQUESTS.md applied: 35 of 36 checks. The 36th had a fault of its own (it took a single bird call for a stuck caption) and was corrected, but not run again. `Ears` costs 0.03 ms a tick.
- Not tried: a dedicated server with two players, a real boss fight, a shader pack, hours of play, and any human ear.

## Good to know
- Since 26.3 the engine reports a looping sound to its listeners (and to the subtitles) twice a second. `Voice.getSoundEvent` therefore goes quiet after the beginning.
- New sound events are registered on both sides: server and all players need the same jar. Worlds are not touched.
