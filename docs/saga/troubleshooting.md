# Problems and fixes

| Problem | What to do |
|---|---|
| **No letter** | Type `/saga letter` |
| **I do not know what to do** | Press **H** and look at **Next**, or type `/saga objective` |
| **A scene is stuck** | Leave the place and come back: the scene starts again. An operator can move the story with `/saga admin setstage <stage>` |
| **It stutters** | Turn shaders off with **K**. Then lower the render distance to 10 |
| **Low frame rate on a gaming laptop** | Press **F3**. If the right side says Intel, see [shaders](install-and-server.md#shaders) |
| **The whole PC is slow** | Minecraft has too much memory. Set it to 4 to 6 GB in the launcher |
| **The server refuses me** | You and the server need the same version of Hogwarts Saga. Run the newest SETUP.bat |
| **The castle is missing pieces right after arriving** | It is still being built. Give it two minutes |
| **SETUP.bat says to install Fabric 26.3** | Install that version in TLauncher, open it once, then run SETUP.bat again |
| **A key does nothing** | Another mod may use it. Look under Options, Controls: shared keys are marked |
| **Too scary** | The menu (**H**) has settings for jump scares, whispers and the dark screen effects |

## Tell us about a bug

Open an [issue](https://github.com/aaaditt/minecraft-harry-potter/issues) and say where you were, what you did and what happened. Add the file `logs/latest.log` if the game crashed. Look through it first: it can contain your player name and your server's address.

## Known limits

- Real people have played only a little of this version. The tests were done by scripted players.
- Nobody has judged the sound mix by ear yet.
- If an operator sets the story back to an earlier step, that step may skip itself.
