# Local release builds for the KvasFan fork

GitHub Actions is not available on the fork, so the `vX.Y.Z-docfa.N` prereleases are built on a
Linux machine with these scripts. They reuse `packaging/linux/package.sh`; Windows packages are
cross-compiled.

Needs: podman (Linux packages), `cargo-xwin`, the `x86_64-pc-windows-msvc` and
`i686-pc-windows-msvc` Rust targets, `wixl` (msitools), `zip`, python3, and a checkout of
storytold/craft-fonts at the `craft-fonts-ref` in `.github/workflows/release.yml`.

    cargo xtask version set 0.21.0-docfa.3     # commit it: the binaries print the commit
    export CRAFT_FONTS_DIR=/path/to/craft-fonts
    packaging/fork-local/linux.sh     # AppImage (+ .zsync), deb, rpm, tar.gz for x86_64
    packaging/fork-local/windows.sh   # x64 and x86: portable zip and MSI
    (cd dist/release && sha256sum cadcraft-* > SHA256SUMS.txt)

Output goes to `dist/release`; build directories go under `target/`. `SRC=<worktree>` builds
another checkout.

- `linux.sh` builds in an Ubuntu 22.04 container (glibc 2.35), so the binaries run on older
  distributions than the host. It uses host networking, because rootless podman's default network
  needs `/dev/net/tun`, which is missing after a kernel update until a reboot. The worktree and
  the repository's common `.git` are mounted at their host paths so `git` works in a worktree.
- `windows.sh` builds with the MSVC target and a static CRT. `gen-wxs.py` writes a WiX 3 source for
  `wixl`: per-machine install in `Program Files\ArtCraft\CADCraft`, Start menu and desktop
  shortcuts, `.dxf`/`.dwg` Open with entries, the upstream UpgradeCode and same-version upgrades,
  no wizard. The binaries are not signed.
