#!/usr/bin/env bash
# Linux x86_64 packages built in Ubuntu 22.04 (glibc 2.35) so they run on older distros.
# Host networking: rootless podman's pasta needs /dev/net/tun, missing after a kernel update.
# The worktree and the repository's common .git are mounted at their host paths so git works.
set -euo pipefail
HERE=$(dirname "$(realpath "$0")")
SRC=$(realpath "${SRC:-$HERE/../..}")
FONTS=$(realpath "${CRAFT_FONTS_DIR:?set CRAFT_FONTS_DIR to a craft-fonts checkout}")
GITDIR=$(realpath "$(git -C "$SRC" rev-parse --git-common-dir)")
# CARGO_BUILD_JOBS, when set, limits the build's parallel jobs (a lighter load on the machine).
jobs=()
[ -n "${CARGO_BUILD_JOBS:-}" ] && jobs=(-e CARGO_BUILD_JOBS="$CARGO_BUILD_JOBS")
podman run --rm --network=host "${jobs[@]}" \
  -v "$SRC":"$SRC" -v "$GITDIR":"$GITDIR" -v "$FONTS":/fonts:ro -v "$HERE":/scripts:ro \
  -v "$HOME/.cargo":/cargo -v "$HOME/.rustup":/rustup \
  -e CARGO_HOME=/cargo -e RUSTUP_HOME=/rustup -e CRAFT_FONTS_DIR=/fonts -e CRAFT_FONTS_REQUIRED=1 \
  -e CARGO_TARGET_DIR="$SRC/target/ubuntu-pkg" -e CARGO_INCREMENTAL=0 \
  -w "$SRC" docker.io/library/ubuntu:22.04 bash /scripts/in-container.sh
