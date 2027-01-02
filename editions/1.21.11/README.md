# Wizarding World edition (1.21.11)

The older edition: wands, spells and duels in your own world, without the castle and the story.

## Install (Windows + TLauncher)

1. Press **Code > Download ZIP** on the [project page](https://github.com/aaaditt/minecraft-harry-potter) and unzip it.
2. In TLauncher, choose **Fabric 1.21.11**, press **Install**, and let the game open once. Close the game and TLauncher.
3. Open `editions/1.21.11` and double-click **`SETUP.bat`**. It downloads about 35 MB and checks every file.
4. Open TLauncher, choose the new version **Harry Potter** and press **Play**.

Your other versions, mods and worlds are not changed. Using another launcher, or Mac or Linux? See [manual install](../../docs/install.md#manual-install).

## Guide

**[Guidebook as a PDF](../../docs/Guidebook.pdf)**, or page by page: [getting started](../../docs/getting-started.md), [spells](../../docs/spells.md), [wands and recipes](../../docs/wands-and-recipes.md), [install and server](../../docs/install.md), [problems and fixes](../../docs/troubleshooting.md).

## Why a fix is needed

The wizarding mod's 1.21.11 file refers to things that only exist in newer Minecraft versions. Without a fix the game can stay on a black screen, and the mod's startup script never runs, so letters, recipes and spells don't work. `SETUP.bat` repairs both. The mod's licence doesn't allow sharing edited copies, so the installer builds the corrected files on your PC from the original download.

| File | What it does |
|---|---|
| `SETUP.bat` | Starts the installer |
| `setup-files/setup.ps1` | Downloads and checks the mods, builds the fix, and adds the version "Harry Potter" to TLauncher |
| `setup-files/pack.json` | The list of mods with their official links and SHA-512 checksums |
