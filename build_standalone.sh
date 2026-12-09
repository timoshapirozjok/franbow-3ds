#!/usr/bin/env bash
# Build the dedicated Fran Bow 3DS application from an already preprocessed
# game folder (the output of cinnamon-preprocessor + the loose PNG files).
#
# Usage:
#   ./build_standalone.sh [path-to-preprocessed-franbow-folder]
#
# Default folder: ./work/franbow (created by ./build.sh).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
GAME="${1:-$ROOT/work/franbow}"
RUNNER="$ROOT/cinnamon-runner"
PATCHES=(
  "$ROOT/patches/cinnamon_franbow_standalone.patch"
  "$ROOT/patches/cinnamon_franbow_autodetect.patch"
)
ROMFS="$RUNNER/resources/3ds/romfs/franbow"
OUT="$ROOT/dist"
BASE_COMMIT="${CINNAMON_COMMIT:-51567a7}"

if [[ ! -f "$GAME/data.win" ]]; then
  echo "No data.win in: $GAME" >&2
  echo "Run ./build.sh \"/path/to/data.win\" first, or pass a preprocessed folder." >&2
  exit 1
fi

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

# 1. Get Cinnamon and apply the port patch.
if [[ ! -d "$RUNNER/.git" ]]; then
  echo "Cloning Cinnamon..."
  git clone https://github.com/Project-Sunshine-Native/cinnamon-runner "$RUNNER"
  git -C "$RUNNER" checkout "$BASE_COMMIT"
fi

for PATCH in "${PATCHES[@]}"; do
  if git -C "$RUNNER" apply --check "$PATCH" 2>/dev/null; then
    git -C "$RUNNER" apply "$PATCH"
    echo "Applied $(basename "$PATCH")"
  elif git -C "$RUNNER" apply --reverse --check "$PATCH" 2>/dev/null; then
    echo "Already applied: $(basename "$PATCH")"
  else
    echo "ERROR: $PATCH does not apply to the current cinnamon-runner tree." >&2
    echo "Use a clean checkout of commit $BASE_COMMIT (delete cinnamon-runner/ and rerun)." >&2
    exit 1
  fi
done

# 2. Stage every preprocessed asset except data.win into the RomFS.
#    Hard links keep the source tree untouched and avoid a second 250 MB copy.
echo "Staging assets from: $GAME"
rm -rf "$ROMFS"
mkdir -p "$ROMFS"
staged=0
while IFS= read -r -d '' f; do
  rel="${f#"$GAME"/}"
  [[ "$rel" == "data.win" ]] && continue
  mkdir -p "$ROMFS/$(dirname "$rel")"
  if ln -f "$f" "$ROMFS/$rel" 2>/dev/null; then
    :
  else
    cp -f "$f" "$ROMFS/$rel"
  fi
  staged=$((staged + 1))
done < <(find "$GAME" -type f -print0)
echo "Staged $staged files."

# 3. Generate the original themed lower screen, icon and banner.
python3 "$ROOT/tools/make_franbow_ui.py"

# 4. devkitPro environment.
export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
if [[ -f /etc/profile.d/devkit-env.sh ]]; then
  # shellcheck disable=SC1091
  source /etc/profile.d/devkit-env.sh
fi

# 5. Build.
cd "$RUNNER"
cmake --preset 3ds-franbow
cmake --build --preset 3ds-franbow

mkdir -p "$OUT"
cp -f "$RUNNER/build/3ds-franbow/franbow3ds.cia" "$OUT/"
cp -f "$RUNNER/build/3ds-franbow/franbow3ds.3dsx" "$OUT/"
echo
echo "Built: $OUT/franbow3ds.cia"
echo "Built: $OUT/franbow3ds.3dsx"
echo "Install the CIA with FBI and copy YOUR data.win to /3ds/franbow3ds/."
echo "Do not redistribute the CIA: it contains assets derived from the game."
