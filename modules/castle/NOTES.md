# castle: notes
Hogwarts Castle on the contract's anchors: grey-brown weathered stone, slate roofs, a dark cliff with water at its foot, canon names. The building is generated; nothing is copied from another map, book or film, and all pictures and texts are our own.

## How it is made
Run in `gen/`: `art.py [sheet.png]` (portraits, doors, banners) - `props.py` (115 furniture models, `props.json`, `PropTable.java`) - `castle.py snap.npz --export` (map; runs inside, hall, classes, classes2, inside2, houses, outside, approach, marks, routes, dressing, wings, finishing) - `data.py` (lang, loot, docs-data) - `check.py snap.npz` (walks from the arrival anchor to every anchor and marker) - `names.py snap.npz` (every block name exists in the game or the mod) - `sealed.py snap.npz` (rooms nobody can enter) - `views.py snap.npz dir [view]` (rooms) - `around.py dir [view]` (the exported castle with grounds and forest around it). Pictures read textures from your own game jar.
534 chunk columns, 3.12 MB, 142 markers. Air above y 63 is not written, so the map must be placed in an empty world, not over an older castle.

## Moving parts (Java)
| What | How |
|---|---|
| `house_door` | Fat Lady: password per chapter, refuses once after midnight. Eagle: 12 riddles. Barrels: two quick, two slow knocks, vinegar if wrong, pity after three tries. Bare wall: word per chapter. Opens from inside at once; known until the next chapter; in stage C1_MIRROR the own door just opens because story asks there. Answers live in `HouseDoors.java` and `data.py`, which compares them. |
| Odd Stair | one of four doorways open, 12 s each; never shuts on or locks in a player. Without our code all four stay open. |
| Room of Requirement | at any time three passes at `story.blank_wall` (from one side to the other, more than four blocks from the middle, at most 30 seconds between two) open a doorway for 20 seconds, each player counted alone; it is put back when nobody stands within five blocks, and at server stop. Whoever comes near reads a hint, every ten minutes at the most. While a company plays C5_ROOM beside it the story does it instead, and afterwards the same doorway stays for good (story `Changes`, `room_door`). The stair behind the tapestry is the lasting way in. |
| Hourglasses | markers `castle.hourglass.<house>`, six blocks high, scaled to the best house (at least 300 points). |
| Pensieve | replays finished chapters, three lines each, with the "memory" screen. |
| Portraits | 16 pictures, 3 sizes, 4 poses; turn to players within 7 blocks, sleep at night. |
| Enchanted ceiling | slates with only an up and an outward face; from below you see the sky. |
| Furniture | `PropBlock`, looks in the property `variant`; sneak and use changes the look. Names come from `props.json`. |
| Things that move | `Movers`: block displays at `castle.mover.<kind>` (great_orrery, orrery, instrument, cushion, book, wardrobe, lion, gargoyle, flight), only while a player is near, at most 90 pieces at once, never saved. |
| School trunk | 27 slots per player, the same in every trunk. |

Events: `HAPPENED common_room.<house>`, advancement `houses/common_rooms`.

## Decisions
- Great Hall roof is about 45 degrees: the "2:1" in the massing table does not fit its own tip height.
- A main tower (tip 180) stands over the grand staircase; it is not in the massing table. The brief asks for one dominant tower.
- Tower tips count to the cone; finials are 3 to 5 blocks more.
- The contract calls y 101 the seventh floor; so do we.

## Not checked, known gaps
- Run in the game on 1 January: the wall (three passes, two players, story, restart: `core/test` plan `doors`), rooms and courtyard by pictures (client plans `look`, `look2`). Odd Stair, pensieve and the smaller movers were not watched.
- The viaduct is at least 40 blocks shorter than the design asks. Lengthening it moves the arrival anchor and the road of grounds, so it was left.
- The ceiling's one-way look and the see-through leaded panes are proven only in our renderer, not in the game and not with shader packs.
- The Odd Stair's doorways open and shut; its stair flight does not travel. One flight in the great staircase swings (`castle.mover.flight`), it is for the eye only and cannot be walked on.
- The chess room is 12 x 7 blocks, not 12 x 12: the north range is not wider.
- Banners and candles do not sway. Waterfalls are written as flowing water; the game may spread them a little over the ledges.
- The Chamber and the cellar passages are deliberately dim in places (check.py lists every spot below 8). All anchors have light 8 or more.
- `sealed.py` still lists closed hollows: the lake tank behind the Slytherin window and the gaps inside the stone serpents. Both are meant to be closed.
- Wishes to grounds: join the castle pool to the lake by the boathouse, and carry the paving of the two lower terraces (x +-46..54, z 106..120) on into their path.
