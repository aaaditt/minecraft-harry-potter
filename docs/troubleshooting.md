# Problems and fixes

| Problem | Cause and fix |
|---|---|
| **Black screen when the game opens** | The wizarding mod's text shader needs a file 1.21.11 doesn't have. Run `SETUP.bat` and choose the version **Harry Potter**, not plain Fabric. |
| **No letter, no recipes, spells do nothing** | The mod's startup script failed. In singleplayer you need `hpww-1.21.11-data-fix-1.0.0.jar`; on a server, the **server** needs it. Restart after adding it. |
| **Items missing from the creative menu** | Normal. The mod's items are built from vanilla ones, so they never appear there. Use the commands below. |
| **"No Action" when I left click** | No spell is active. Open the wheel with right click and cast one first. |
| **My hotbar disappeared** | The spell wheel is open. Go to slot 9 and left click to get your items back. |
| **SETUP.bat says to install Fabric 1.21.11** | Install that version in TLauncher and open it once, then run it again. |

## Get items with commands
You need operator rights or cheats enabled.

```
/loot give @s loot hpww:wand_crafting_table
/loot give @s loot hpww:items/field_guide
/loot give @s loot hpww:cores/phoenix_feather
/loot give @s loot hpww:cores/dragon_heart_string
/loot give @s loot hpww:cores/unicorn_hair
```
