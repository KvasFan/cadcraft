#!/usr/bin/env bash
# Windows x64 and x86: cargo xwin (MSVC, static CRT), portable zip, MSI via wixl.
set -euo pipefail
HERE=$(dirname "$(realpath "$0")")
SRC=$(realpath "${SRC:-$HERE/../..}")
CRAFT_FONTS_DIR=$(realpath "${CRAFT_FONTS_DIR:?set CRAFT_FONTS_DIR to a craft-fonts checkout}")
export CRAFT_FONTS_DIR
cd "$SRC"
# shellcheck source=../env.sh
. packaging/env.sh   # VERSION, DIST, CADCRAFT_BUILD_SHA/DATE, copy_docs
export CRAFT_FONTS_REQUIRED=1 CADCRAFT_REQUIRE_WINRES=1 XWIN_ARCH=x86,x86_64 CARGO_INCREMENTAL=0
export CARGO_TARGET_DIR="$SRC/target/win-pkg"
for pair in "x64 x86_64-pc-windows-msvc" "x86 i686-pc-windows-msvc"; do
  read -r arch target <<<"$pair"
  echo "==> Windows $arch ($target)"
  RUSTFLAGS="-C target-feature=+crt-static" cargo xwin build --release --locked -p cadcraft -p cadcraft-cli --target "$target"
  name="cadcraft-$VERSION-windows-$arch-portable"
  stage="$CARGO_TARGET_DIR/stage-$arch/$name"
  rm -rf "$CARGO_TARGET_DIR/stage-$arch"; mkdir -p "$stage"
  cp "$CARGO_TARGET_DIR/$target/release/cadcraft.exe" "$CARGO_TARGET_DIR/$target/release/cadcraft-cli.exe" "$stage/"
  copy_docs "$stage"
  rm -f "$DIST/$name.zip"
  (cd "$(dirname "$stage")" && zip -qr9 "$DIST/$name.zip" "$name")
  python3 "$HERE/gen-wxs.py" "$stage" "$VERSION" "$arch" "$SRC/assets/app-icon/cadcraft.ico" > "$CARGO_TARGET_DIR/cadcraft-$arch.wxs"
  wixl -a "$arch" -o "$DIST/cadcraft-$VERSION-windows-$arch.msi" "$CARGO_TARGET_DIR/cadcraft-$arch.wxs"
done
ls -la "$DIST"
