# Fran Bow on Nintendo 3DS — full guide (standalone app)

Expanded write-up for Reddit/GBAtemp. The 3DS build is a **dedicated application**
(not a Cinnamon Launcher entry): install the CIA, drop in `data.win`, play.

> Requires **your own** copy of Fran Bow. No game files are provided here.

---

## Quick install (no building)

The release `franbow3ds.cia` is **engine-only** — it contains no Fran Bow assets. You only need to
preprocess your own `data.win` once.

1. Download `franbow3ds.cia` from
   [Releases](https://github.com/timoshapirozjok/franbow-3ds/releases/latest) and install it with
   **FBI**.
2. Open the
   [Project Sunshine Preprocessor](https://project-sunshine-native.github.io/website/patcher.html)
   in a desktop browser. Choose **Other** + **3DS**, select the folder that contains your legacy
   `data.win`, and click **Preprocess**.
3. Extract the downloaded zip to the **root of your SD card**. It contains
   `3ds/cinnamon/<your folder>/` with `data.win`, `gfx/`, `audio/`, music and PNGs. The app
   auto-detects a single preprocessed game folder under `/3ds/cinnamon/`, so **no renaming is
   needed**. (You can also rename it to `franbow` or copy its contents into `/3ds/franbow3ds/`.)
4. Launch **Fran Bow** from the HOME menu.

Already have a preprocessed folder at `/3ds/cinnamon/franbow/` from the launcher version? Just
install the CIA — the app will use it.

The rest of this guide is for building from source (optional).

---

## 0. Background

Fran Bow (before the 2023 remake) is a **GameMaker: Studio** game. GameMaker games
ship as **bytecode** in a `data.win` file, which a compatible runner can execute.
**Cinnamon** is an open-source reimplementation of the GameMaker runner for the
Nintendo 3DS, Wii and Wii U (part of *Project Sunshine*).

**You must use the legacy GameMaker build** (the current Unity build will not work):

- **GOG:** *Fran Bow GameMaker Legacy* in the **Extras** section (or the offline
  legacy installer).
- **Steam:** choose the *"Game Maker Legacy"* launch option.

---

## 1. Prep the game data

Find `data.win` next to `Fran Bow.exe` in your legacy install. Fran Bow is
bytecode **15**.

The 3DS renderer cannot draw directly from the original archive, so the game
data must be **preprocessed** once into `gfx/atlas.bin`, `audio/*.bin`, `.ogg`
music and loose `.png` files. In this standalone build those preprocessed assets
are **bundled inside the app (RomFS)**, so the console only needs your own
`data.win`.

---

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
    --output "work/franbow"
```

The preprocessor writes:

```
work/franbow/
  data.win                 (unchanged, byte-identical)
  gfx/atlas.bin
  audio/sound_bank.bin
  audio/streamed.bin
  *.ogg                    (music)
```

Fran Bow also loads loose `.png` files (book pages, ads, etc.). The preprocessor
copies the `.ogg` music but **not** the PNGs — copy them yourself:

```sh
cp "/path/to/Fran Bow/"*.png work/franbow/
```

> Shortcut: `./build.sh "/path/to/Fran Bow/data.win"` does steps 2–4 for you.

---

## 4. Build the standalone 3DS app

> Skip this if you used the quick-install route above (prebuilt CIA + web preprocessor).

Install devkitPro (`3ds-dev`, `3ds-libvorbisidec`, `3ds-libogg`, plus `tex3ds`,
which ships with `3ds-dev`). Then, from this repository:

```sh
./build_standalone.sh work/franbow
# -> dist/franbow3ds.cia
# -> dist/franbow3ds.3dsx
```

The script:

1. clones Cinnamon at the pinned commit and applies
   `patches/cinnamon_franbow_standalone.patch`;
2. stages every preprocessed asset except `data.win` into
   `cinnamon-runner/resources/3ds/romfs/franbow` (hard links, so it does not
   duplicate 250 MB on disk);
3. generates the original lower-screen artwork, icon and banner;
4. builds the `3ds-franbow` CMake preset.

Manual equivalent:

```sh
source /etc/profile.d/devkit-env.sh
cd cinnamon-runner
cmake --preset 3ds-franbow
cmake --build --preset 3ds-franbow
```

> The `franbow3ds.cia` contains game assets derived from the legacy build; keep
> it for personal use and do not redistribute it.

---

## 5. Install & play

1. Install `dist/franbow3ds.cia` with **FBI**.
2. Create `/3ds/franbow3ds/` on the SD card and copy **only** your `data.win`:
   ```
   /3ds/franbow3ds/data.win
   ```
3. Launch **Fran Bow** from the 3DS HOME menu.

Saves go to `/3ds/franbow3ds/saves/`.

### Controls

| Input | Action |
|---|---|
| Stylus on the lower screen | moves the pointer (never clicks) |
| Circle pad / C-stick | moves the pointer (analog speed) |
| **A** | left click |
| **B** | right click |
| **START + SELECT** | quit |
| **SELECT** | diagnostics overlay |

The lower screen is a themed Fran Bow touch pad: the top 320×192 is the aiming
area, while the 48 px legend strip with the A/B decorations is ignored so a
resting thumb cannot move the cursor.

---

## Tuning / troubleshooting

| Problem | Fix |
|---|---|
| Out of memory (Old 3DS) | Re-run the preprocessor with `--texture-format etc1a4` and/or `--atlas-page-mode 512`, then rebuild the app |
| Slowdowns | Expected on Old 3DS (interpreter, no native scripts yet); try New 3DS |
| Some scene/feature broken | Cinnamon may have an unimplemented GameMaker builtin — report on the Cinnamon repo |
| Missing images (book/ads) | Re-run step 3 and make sure the `.png` files are inside the preprocessed folder before building |
| Black screen on boot | `data.win` is missing from `/3ds/franbow3ds/`, is the Unity build, or does not match the bundled assets |
| Assets out of sync after a game update | Re-run the preprocessor on the new `data.win` and rebuild the app |
| `tex3ds is required` at configure time | Install `3ds-dev` / `tex3ds` and re-run `build_standalone.sh` |

Enable **Debug logging** in the in-game settings to get
`/3ds/franbow3ds/runner_log.txt` for diagnostics.

---

## Credits

- **Cinnamon / Butterscotch** — Project Sunshine (engine, all the hard work).
- Fran Bow © **Killmonday Games**. Buy the game; no files are redistributed here.
- Please don't sell anything built with Cinnamon — the authors explicitly ask you not to.
