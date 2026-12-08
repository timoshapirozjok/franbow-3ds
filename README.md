# Fran Bow on Nintendo 3DS

Running the original **Fran Bow** (GameMaker "Legacy" build) natively on the Nintendo 3DS via
**[Cinnamon](https://github.com/Project-Sunshine-Native/cinnamon-runner)**, an open-source
GameMaker runner by Project Sunshine.

![Fran Bow on 3DS](screenshots/screenshot_dialogue.png)

The 3DS build is a **dedicated application**: install the CIA, drop in your own `data.win`, play.
No Cinnamon Launcher entry is needed.

This repo contains **engine patches**, **build scripts**, a **guide** and **screenshots**.
It contains **no game files** — you must own Fran Bow.

> The prebuilt `.cia` is **not** distributed here. The standalone app bundles assets derived from
> the game, so build it yourself from your own copy.

## Features

- Dedicated **"Fran Bow"** icon on the HOME menu (standalone CIA, not a launcher entry).
- Preprocessed graphics, audio and music are bundled in the app's RomFS — only `data.win` goes
  on the SD card.
- Themed lower screen with an aiming area and an A/B button legend.
- Circle pad / C-stick / stylus cursor, **A = left click**, **B = right click**.
- Saves in `/3ds/franbow3ds/saves/`.

## Requirements

- Your own copy of **Fran Bow — the GameMaker Legacy build** (NOT the Unity version):
  - **GOG:** *Fran Bow GameMaker Legacy* in **Extras** (or the offline legacy installer).
  - **Steam:** the *"Game Maker Legacy"* launch option.
- A modded 3DS (Luma3DS). **New 3DS / New 2DS recommended** (RAM).
- For building: devkitPro (`3ds-dev`, `3ds-libvorbisidec`, `3ds-libogg`), CMake, a C compiler,
  `git`, Python 3 + Pillow.

## Quick start

```sh
git clone https://github.com/timoshapirozjok/franbow-3ds
cd franbow-3ds

# One command: preprocess your data.win, stage the assets, build the CIA.
./build.sh "/path/to/Fran Bow/data.win"
# -> dist/franbow3ds.cia
# -> dist/franbow3ds.3dsx
```

Then:

1. Install `dist/franbow3ds.cia` with **FBI**.
2. Create `/3ds/franbow3ds/` on the SD card and copy **only** your own `data.win` there:
   ```
   /3ds/franbow3ds/data.win
   ```
3. Launch **Fran Bow** from the HOME menu.

## Manual build

If you already have a preprocessed folder (`data.win`, `gfx/atlas.bin`, `audio/*.bin`, `*.ogg`,
loose `*.png`):

```sh
./build_standalone.sh /path/to/preprocessed/franbow
```

The script clones Cinnamon at the pinned commit, applies
`patches/cinnamon_franbow_standalone.patch`, stages every asset except `data.win` into the RomFS
(hard links, no extra 250 MB copy), generates the original UI artwork and builds the
`3ds-franbow` CMake preset.

Preprocessing itself is described in **[GUIDE.md](GUIDE.md)**.

## Engine patches

### `patches/cinnamon_franbow_standalone.patch` (main)

1. **`sprite_add` support** — Fran Bow loads notes/newspapers from external PNGs via `sprite_add`
   (stubbed in Cinnamon). Implemented with the PNG decoder + surface + `createSpriteFromSurface`;
   adds the missing `surfaceUploadPixels` for the 3DS renderer.
2. **Point-and-click mouse input** — circle-pad cursor + A/B mouse buttons on top of the
   touch-only mouse.
3. **Inventory fix** — item slots use a hitbox sprite (`spr_64debug`) with a degenerate bounding
   box; the engine never considered the cursor "over" it. Falls back to the full sprite rectangle
   when the bbox is degenerate.
4. **Standalone packaging** — `N3DS_FRANBOW_STANDALONE` CMake option, `3ds-franbow` preset,
   RomFS asset staging, themed lower-screen UI (`3ds_franbow_ui.c`), `data.win`-only SD layout.

### `patches/cinnamon_franbow.patch` (legacy)

The older launcher-based variant: the same three gameplay fixes without the standalone packaging.
Use it if you prefer to run Fran Bow as a game folder inside **Cinnamon Launcher**.

## Legal

- **Cinnamon / Butterscotch** are licensed under **AGPL-3.0**. The patches are derivative works
  and are distributed under the same license (see `LICENSE`). If you distribute a compiled
  binary, you must also make the corresponding source available.
- **Fran Bow** © **Killmonday Games**. No game data is included. Buy the game and build your own
  assets. Do not redistribute the resulting CIA — it contains assets derived from the game.
- This project is not affiliated with or endorsed by Killmonday Games.

## Credits

- **Cinnamon / Butterscotch / Project Sunshine** — the engine.
- **Fran Bow** © Killmonday Games.

See **[CREDITS.md](CREDITS.md)** for details.
