# Full guide — Fran Bow on Nintendo 3DS

> Requires **your own** copy of Fran Bow. No game files are provided here.

## 0. Background

Fran Bow (before the 2023 Unity remake) is a **GameMaker: Studio** game. GameMaker games ship as
**bytecode** in a `data.win` file, which any compatible runner can execute. **Cinnamon** is an
open-source reimplementation of the GameMaker runner for the Nintendo 3DS / Wii / Wii U
(Project Sunshine). This guide runs Fran Bow on the 3DS through Cinnamon.

**Use the legacy GameMaker build** (the current Unity build will not work):
- **GOG:** *Fran Bow GameMaker Legacy* in the **Extras** section (or the offline legacy installer).
- **Steam:** choose the *"Game Maker Legacy"* launch option.

Fran Bow's data is bytecode version **15**.

## 1. Prep the game data

Find `data.win` in your legacy install (next to `Fran Bow.exe`).

## 2. Build the Cinnamon preprocessor

Plain CMake + a C compiler. No devkitPro required.

```sh
git clone --depth 1 https://github.com/Project-Sunshine-Native/cinnamon-preprocessor
cmake -S cinnamon-preprocessor -B build/pp -DCMAKE_BUILD_TYPE=Release
cmake --build build/pp --parallel
```

## 3. Preprocess for the 3DS

```sh
./build/pp/cinnamon-preprocessor "/path/to/Fran Bow/data.win" \
    --target 3ds \
    --output "/path/to/SD/3ds/cinnamon/franbow"
```

`--output` is the final game folder; the launcher scans `/3ds/cinnamon/<game>/data.win`.
Textures/audio are externalised into `gfx/atlas.bin`, `audio/sound_bank.bin`, `audio/streamed.bin`.

## 4. Copy the included files

The game also loads loose `.png` files (book pages, notes, ads). The preprocessor copies the
`.ogg` music but **not** the PNGs — copy them yourself:

```sh
cp "/path/to/Fran Bow/"*.png "/path/to/SD/3ds/cinnamon/franbow/"
```

Resulting layout:

```
/3ds/cinnamon/franbow/
  data.win
  gfx/atlas.bin
  audio/sound_bank.bin
  audio/streamed.bin
  *.ogg   (music)
  *.png   (included files)
  icon.ico
  Saves_Location.txt
```

## 5. Build the patched runner

```sh
./build.sh          # clones Cinnamon, applies patches/, builds the .cia/.3dsx
```

Or build Cinnamon manually with devkitPro and apply `patches/cinnamon_franbow.patch`:

```sh
sudo dkp-pacman -Syu --needed 3ds-dev 3ds-libvorbisidec 3ds-libogg
git clone --depth 1 https://github.com/Project-Sunshine-Native/cinnamon-runner
cd cinnamon-runner
git apply ../patches/cinnamon_franbow.patch
cmake --preset 3ds && cmake --build --preset 3ds
# -> build/3dsx/cinnamon.cia
```

## 6. Install & play

1. Copy the game folder to the SD card.
2. Install `cinnamon.cia` with **FBI**.
3. Launch **Cinnamon Launcher**, select **Fran Bow**, press **A**.
4. Saves go to `/3ds/cinnamon/saves/Fran_Bow/`.

**Controls:** circle pad moves the cursor, **A = left click**, **B = right click**, touch screen
also acts as the mouse.

## Tuning / troubleshooting

| Problem | Fix |
|---|---|
| Out of memory (Old 3DS) | Re-run preprocessor with `--texture-format etc1a4` and/or `--atlas-page-mode 512` |
| Slowdowns | Expected on Old 3DS (interpreter, no native scripts yet); use New 3DS |
| Missing images (notes/ads) | You forgot step 4 (copy the `.png` files) |
| Black screen on boot | Wrong game version (Unity instead of GameMaker) or bad data path |
| Item in inventory won't select | Make sure you built with `patches/cinnamon_franbow.patch` (bug #3) |

Enable **Debug logging** in the launcher settings for `/3ds/cinnamon/runner_log.txt`.

## Credits

- **Cinnamon / Butterscotch** — Project Sunshine (engine).
- Fran Bow © **Killmonday Games**. Buy the game; no files are redistributed here.