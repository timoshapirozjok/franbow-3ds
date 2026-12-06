#!/usr/bin/env bash
# Build a patched Cinnamon runner for the Nintendo 3DS.
# Requirements: devkitPro (3ds-dev, 3ds-libvorbisidec, 3ds-libogg), CMake, git.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
PATCH="$REPO_DIR/patches/cinnamon_franbow.patch"
SRC="$REPO_DIR/cinnamon-runner"

if [[ ! -f "$PATCH" ]]; then
  echo "Patch not found: $PATCH" >&2
  exit 1
fi

if [[ ! -d "$SRC/.git" ]]; then
  git clone --depth 1 https://github.com/Project-Sunshine-Native/cinnamon-runner "$SRC"
fi

cd "$SRC"
# Apply the port patches (idempotent: skip if already applied)
if git apply --check "$PATCH" 2>/dev/null; then
  git apply "$PATCH"
  echo "Applied $PATCH"
else
  echo "Patch already applied or does not apply cleanly; continuing."
fi

# devkitPro environment
if [[ -f /opt/devkitpro/cmake/3DS.cmake ]]; then
  export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
fi

cmake --preset 3ds
cmake --build --preset 3ds

echo "Done: $SRC/build/3dsx/cinnamon.cia and cinnamon.3dsx"