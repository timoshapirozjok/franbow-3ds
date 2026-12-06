# Fran Bow on Nintendo 3DS

Running the original **Fran Bow** (GameMaker "Legacy" build) natively on the Nintendo 3DS via
**[Cinnamon](https://github.com/Project-Sunshine-Native/cinnamon-runner)**, an open-source
GameMaker runner by Project Sunshine.

![Fran Bow on 3DS](screenshots/screenshot_dialogue.png)

This repo contains **engine patches**, a **build script**, a **guide**, and **screenshots**.
It contains **no game files** — you must own Fran Bow.

## Requirements

- Your own copy of **Fran Bow — the GameMaker Legacy build** (NOT the Unity version):
  - **GOG:** *Fran Bow GameMaker Legacy* in **Extras** (or the offline legacy installer).
  - **Steam:** the *"Game Maker Legacy"* launch option.
- A modded 3DS (Luma3DS). **New 3DS/2DS recommended** (RAM).
- devkitPro (only if you rebuild the runner) — the preprocessor just needs a C compiler + CMake.

## Quick start

```sh
# 1. Build the preprocessor
git clone --depth 1 https://github.com/Project-Sunshine-Native/cinnamon-preprocessor
cmake -S cinnamon-preprocessor -B build/pp -DCMAKE_BUILD_TYPE=Release
cmake --build build/pp --parallel

# 2. Preprocess your legacy data.win for 3DS
./build/pp/cinnamon-preprocessor "/path/to/Fran Bow/data.win" \
    --target 3ds --output "/path/to/SD/3ds/cinnamon/franbow"

# 3. Copy the game's loose .png included-files too
cp "/path/to/Fran Bow/"*.png "/path/to/SD/3ds/cinnamon/franbow/"

# 4. Build the patched Cinnamon runner (or use a prebuilt .cia)
./build.sh
# -> cinnamon-runner/build/3dsx/cinnamon.cia

# 5. Install the .cia with FBI, launch Cinnamon Launcher -> Fran Bow
```

Point-and-click controls on 3DS: **circle pad = cursor, A = left click, B = right click**
(touch screen also works as mouse).

See **[GUIDE.md](GUIDE.md)** for the full walk-through and troubleshooting.

## Engine patches (`patches/cinnamon_franbow.patch`)

1. **`sprite_add` support** — Fran Bow loads notes/newspapers from external PNGs via `sprite_add`
   (stubbed in Cinnamon). Implemented using the PNG decoder + surface + `createSpriteFromSurface`;
   added the missing `surfaceUploadPixels` for the 3DS renderer.
2. **Point-and-click mouse input** — added circle-pad cursor + A/B mouse buttons on top of the
   touch-only mouse.
3. **Inventory fix** — item slots use a hitbox sprite (`spr_64debug`) with a degenerate bounding
   box; the engine never considered the cursor "over" it. Falls back to the full sprite rectangle
   when the bbox is degenerate.

## Credits

- **Cinnamon / Butterscotch / Project Sunshine** — the engine.
- **Fran Bow** © Killmonday Games.

## Disclaimer

No game files are distributed here. Fran Bow is commercial — buy it and build your own data.
Please don't sell anything built with Cinnamon. This project is not affiliated with Killmonday Games.