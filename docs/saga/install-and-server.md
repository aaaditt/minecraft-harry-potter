# Install and server

## Windows + TLauncher

1. Download **Hogwarts-Saga-Setup.zip** from the [latest release](https://github.com/aaaditt/minecraft-harry-potter/releases/latest) and unzip it.
2. In TLauncher, choose the version **Fabric 26.3**, press **Install** and let the game open once. Then close the game and TLauncher.
3. Double-click **SETUP.bat** and wait for DONE. It downloads about 75 MB and checks every file.
4. Open TLauncher, choose the new version **Hogwarts Saga** and press Play.

Your other versions, mods and worlds are not changed. Windows may warn about an unknown file: choose **More info**, then **Run anyway**. The installer is plain text, so you can read it first.

**To update**, close the game and run the newest SETUP.bat again. Your worlds stay.

## Other launchers, Mac and Linux

Make a **Fabric 26.3** profile (Fabric Loader 0.20.1 or newer, Java 25) and put these in its `mods` folder:

| Mod | Needed? | Get it |
|---|---|---|
| Hogwarts Saga | yes | [latest release](https://github.com/aaaditt/minecraft-harry-potter/releases/latest) |
| The Four Houses | yes | [latest release](https://github.com/aaaditt/minecraft-harry-potter/releases/latest) |
| Fabric API | yes | [Modrinth](https://modrinth.com/mod/fabric-api) |
| GeckoLib 5.5.7 or newer | yes | [Modrinth](https://modrinth.com/mod/geckolib) |
| Harry Potter: Wizarding World 0.4 | recommended | [Modrinth](https://modrinth.com/datapack/harry-potter-wizarding-world) |
| Sodium, Iris, Lithium, FerriteCore, Entity Culling, ImmediatelyFast | recommended, for speed and shaders | Modrinth |

The exact versions are listed in [`pack.json`](../../editions/26.3/setup-files/pack.json). Mac and Linux have not been tried.

## Shaders

The installer sets up **Complementary Reimagined**. **K** turns it on or off, **O** opens its settings.

On a GTX 1650 it held about 30 frames a second in most places during an automatic test. On a laptop with two graphics chips, make sure the game uses the fast one: open Windows **Settings > System > Display > Graphics**, add the game's `javaw.exe` and choose **High performance**.

## Memory

4 GB is enough for the game. Do not give it more than about half of your PC's memory.

## Your own server

Any **Fabric 26.3** server works. Give it 4 GB of memory.

1. Put these in the server's `mods` folder: Hogwarts Saga, The Four Houses, Fabric API and GeckoLib. Add Harry Potter: Wizarding World if the players use it.
2. Lithium and FerriteCore are optional and make the server faster.
3. Do **not** add Sodium, Iris, Entity Culling or ImmediatelyFast. They are for players only.
4. Start it. Hogwarts builds itself the first time somebody goes there, which takes a minute or two.

Every player needs the **same version** of Hogwarts Saga as the server. Update both together, and back up the world first.

If your server allows accounts without a Minecraft licence, keep the **whitelist on**. Otherwise anybody who knows the address can join under any name, yours included.
