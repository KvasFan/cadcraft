#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential ca-certificates curl git file \
  libxkbcommon-dev libwayland-dev libx11-dev libxrandr-dev libxi-dev libgl1-mesa-dev libxcursor-dev \
  libxcb1-dev libfontconfig1-dev libfreetype-dev libasound2-dev libdbus-1-dev pkg-config \
  desktop-file-utils appstream python3-yaml zsync >/dev/null
curl -fsSL -o /tmp/nfpm.deb https://github.com/goreleaser/nfpm/releases/download/v2.47.0/nfpm_2.47.0_amd64.deb
dpkg -i /tmp/nfpm.deb >/dev/null
export PATH=/cargo/bin:$PATH
git config --global --add safe.directory "*"
packaging/linux/package.sh
