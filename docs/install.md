# Install and server setup (1.21.11 edition)

For the newer story edition see [Hogwarts Saga: install and server](saga/install-and-server.md).

## Windows + TLauncher
Follow the four steps in the [1.21.11 edition](../editions/1.21.11/README.md). To update later, download the project again and run `SETUP.bat` with the game closed. Replaced mods are moved to an `old-mods` folder, not deleted.

Windows may warn about an unknown file. The installer is plain text, so you can open `SETUP.bat` and `setup.ps1` in Notepad and read them first.

## Manual install
For other launchers:

1. Create a **Fabric 1.21.11** profile with its own game folder.
2. Download each file in [`pack.json`](../editions/1.21.11/setup-files/pack.json) into the folder named in its `path`.
3. The fix is built by the Windows installer. On Windows, run `SETUP.bat` once and copy the two files starting with `hpww-1.21.11-` from `%APPDATA%\.minecraft\instances\HarryPotter\mods`. There is no Mac or Linux script yet.

## Play with friends
Any Fabric 1.21.11 server works, including hosts such as Exaroton.

1. Create a server with **Fabric 1.21.11**.
2. After running `SETUP.bat`, copy these from `%APPDATA%\.minecraft\instances\HarryPotter\mods` to the server's `mods` folder:
   - `harry-potter-wizarding-world-0.4-1.21.11.jar`
   - `hpww-1.21.11-data-fix-1.0.0.jar`
   - `fabric-api-...jar`
   - `lithium-...jar` and `ferritecore-...jar` (optional, faster)
3. Do **not** copy Sodium, Iris, Entity Culling, ImmediatelyFast or Replay Mod. They are for players only.
4. Start the server. Each friend runs `SETUP.bat` and joins your address.

Keep the **whitelist on** if your server allows cracked accounts, otherwise anyone with the address can join under any name.

## Shader and recording
- **Shader:** press `K` to turn it on or off, or `O` to choose settings.
- **Replay Mod:** it can record when you join a server. Watch recordings from **Replay Viewer** on the title screen.
