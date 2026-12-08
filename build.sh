#!/usr/bin/env bash
# One-shot build for the dedicated Fran Bow 3DS application.
#
# Preprocesses your own legacy GameMaker data.win, stages the assets into the
# runner's RomFS and builds the CIA/3DSX.  No game data is stored in this repo.
#
# Usage:
#   ./build.sh "/path/to/Fran Bow/data.win"
#   DATA_WIN="/path/to/data.win" ./build.sh
#
# Requirements: git, cmake, a C compiler, python3 + Pillow, devkitPro
# (3ds-dev, 3ds-libvorbisidec, 3ds-libogg).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
DATA_WIN="${1:-${DATA_WIN:-}}"
WORK="${WORK:-$ROOT/work}"
GAME_OUT="$WORK/franbow"

PP_SRC="$ROOT/cinnamon-preprocessor"
PP_BUILD="$ROOT/build/pp"
PP_BIN="$PP_BUILD/cinnamon-preprocessor"

if [[ -z "$DATA_WIN" ]]; then
  echo "Usage: $0 \"/path/to/Fran Bow/data.win\"" >&2
  exit 1
fi
if [[ ! -f "$DATA_WIN" ]]; then
  echo "data.win not found: $DATA_WIN" >&2
  exit 1
fi

GAME_DIR="$(cd "$(dirname "$DATA_WIN")" && pwd)"

for tool in git cmake python3; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "Missing required tool: $tool" >&2
    exit 1
  }
done
python3 -c 'import PIL' 2>/dev/null || {
  echo "Python Pillow is required (pip install pillow)." >&2
  exit 1
}

# 1. Build the Cinnamon preprocessor (plain CMake, no devkitPro needed).
if [[ ! -x "$PP_BIN" ]]; then
  if [[ ! -d "$PP_SRC/.git" ]]; then
    git clone --depth 1 https://github.com/Project-Sunshine-Native/cinnamon-preprocessor "$PP_SRC"
  fi
  cmake -S "$PP_SRC" -B "$PP_BUILD" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$PP_BUILD" --parallel
fi

# 2. Preprocess the game for the 3DS.
echo "Preprocessing: $DATA_WIN"
rm -rf "$GAME_OUT"
mkdir -p "$GAME_OUT"
"$PP_BIN" "$DATA_WIN" --target 3ds --output "$GAME_OUT"

# 3. Copy the loose included-file PNGs (book pages, notes, ads...).
shopt -s nullglob
pngs=("$GAME_DIR"/*.png)
if (( ${#pngs[@]} )); then
  cp "${pngs[@]}" "$GAME_OUT/"
fi
shopt -u nullglob

# 4. Stage assets + build the standalone app.
"$ROOT/build_standalone.sh" "$GAME_OUT"
