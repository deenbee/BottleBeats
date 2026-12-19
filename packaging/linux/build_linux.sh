#!/usr/bin/env bash
# Builds the Linux packages of Bottle Beats mini into ./release:
#   BottleBeats-mini-<tag>-x86_64.AppImage
#   bottlebeats_<version>_amd64.deb
#   BottleBeats-mini-<tag>-linux-x86_64.tar.gz   (portable folder)
#
# Needs (Ubuntu/Debian):
#   sudo apt install python3 python3-venv python3-tk libportaudio2 binutils dpkg-dev wget file
# Optional: Rust (cargo) to build the faster bb_dsp module.
# Usage:  bash packaging/linux/build_linux.sh            (all)
#         bash packaging/linux/build_linux.sh appimage   (or: deb, tar)
# The snap is built separately with `snapcraft` (see snap/snapcraft.yaml).
set -euo pipefail

cd "$(dirname "$0")/../.."
ROOT="$PWD"
WHAT="${1:-all}"
PY="${PYTHON:-python3}"

VERSION="$(sed -n 's/.*self\.ver_ *= *"\([^"]*\)".*/\1/p' src/ver_info_.py | head -1)"   # e.g. "1.9 Beta"
TAG="v$(echo "$VERSION" | tr ' ' '-' | tr '[:upper:]' '[:lower:]')"                      # v1.9-beta
DEB_VERSION="$(echo "$VERSION" | tr '[:upper:]' '[:lower:]' | sed 's/ /~/g')"           # 1.9~beta (sorts before 1.9)
ARCH="$(uname -m)"
echo "== Bottle Beats mini $VERSION ($TAG) for $ARCH"

# ---- 1. PyInstaller one-folder build -------------------------------------------------
if [ ! -d .venv-linux ]; then "$PY" -m venv .venv-linux; fi
VPY="$ROOT/.venv-linux/bin/python"
"$VPY" -m pip install --upgrade pip >/dev/null
"$VPY" -m pip install -r requirements.txt -r requirements-dev.txt
if command -v cargo >/dev/null 2>&1; then
    "$VPY" -m pip install ./native/bb_dsp || echo "WARNING: bb_dsp (Rust) failed - numpy engine will be used"
else
    echo "Rust not found - building without bb_dsp (numpy engine)"
fi
"$VPY" -c "import tkinter" || { echo "tkinter missing: sudo apt install python3-tk"; exit 1; }

rm -rf build/BottleBeats-linux dist/BottleBeats
"$VPY" -m PyInstaller --noconfirm --clean --workpath build/BottleBeats-linux packaging/linux/BottleBeats-linux.spec

APP="dist/BottleBeats"                       # executable + _internal/
cp -r assets "$APP/"
mkdir -p "$APP/config" "$APP/presets"
cp config/readme.md "$APP/config/"
cp presets/readme.md "$APP/presets/"
cp -r presets/demos "$APP/presets/"
cp README.md LICENSE "$APP/"

mkdir -p release

# ---- 2. Portable tar.gz --------------------------------------------------------------
if [ "$WHAT" = all ] || [ "$WHAT" = tar ]; then
    TAR="release/BottleBeats-mini-$TAG-linux-$ARCH.tar.gz"
    tar -C dist -czf "$TAR" --transform "s,^BottleBeats,BottleBeats-mini-$TAG," BottleBeats
    echo "-> $TAR"
fi

# ---- 3. AppImage ---------------------------------------------------------------------
if [ "$WHAT" = all ] || [ "$WHAT" = appimage ]; then
    APPDIR="build/AppDir"
    rm -rf "$APPDIR"
    mkdir -p "$APPDIR/usr/lib" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/256x256/apps"
    cp -r "$APP" "$APPDIR/usr/lib/bottlebeats"
    cp packaging/linux/bottlebeats.desktop "$APPDIR/bottlebeats.desktop"
    cp packaging/linux/bottlebeats.desktop "$APPDIR/usr/share/applications/"
    cp packaging/linux/bottlebeats.png "$APPDIR/bottlebeats.png"
    cp packaging/linux/bottlebeats.png "$APPDIR/usr/share/icons/hicolor/256x256/apps/"
    cat > "$APPDIR/AppRun" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/lib/bottlebeats/BottleBeats" "$@"
EOF
    chmod +x "$APPDIR/AppRun"

    TOOL="build/appimagetool-$ARCH.AppImage"
    if [ ! -x "$TOOL" ]; then
        wget -q -O "$TOOL" "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-$ARCH.AppImage"
        chmod +x "$TOOL"
    fi
    OUT="release/BottleBeats-mini-$TAG-$ARCH.AppImage"
    # APPIMAGE_EXTRACT_AND_RUN: works without FUSE (containers, CI)
    APPIMAGE_EXTRACT_AND_RUN=1 ARCH="$ARCH" "$TOOL" --no-appstream "$APPDIR" "$OUT"
    echo "-> $OUT"
fi

# ---- 4. .deb -------------------------------------------------------------------------
if [ "$WHAT" = all ] || [ "$WHAT" = deb ]; then
    case "$ARCH" in x86_64) DARCH=amd64 ;; aarch64) DARCH=arm64 ;; *) DARCH="$ARCH" ;; esac
    PKG="build/deb/bottlebeats_${DEB_VERSION}_${DARCH}"
    rm -rf "$PKG"
    mkdir -p "$PKG/DEBIAN" "$PKG/opt" "$PKG/usr/bin" "$PKG/usr/share/applications" \
             "$PKG/usr/share/icons/hicolor/256x256/apps" "$PKG/usr/share/doc/bottlebeats"
    cp -r "$APP" "$PKG/opt/bottlebeats"
    ln -s /opt/bottlebeats/BottleBeats "$PKG/usr/bin/bottlebeats"
    cp packaging/linux/bottlebeats.desktop "$PKG/usr/share/applications/"
    cp packaging/linux/bottlebeats.png "$PKG/usr/share/icons/hicolor/256x256/apps/"
    cp LICENSE "$PKG/usr/share/doc/bottlebeats/copyright"
    SIZE="$(du -sk "$PKG" | cut -f1)"
    cat > "$PKG/DEBIAN/control" <<EOF
Package: bottlebeats
Version: $DEB_VERSION
Section: sound
Priority: optional
Architecture: $DARCH
Installed-Size: $SIZE
Depends: libasound2 | libasound2t64
Maintainer: Danubio Rodriguez <https://github.com/deenbee>
Homepage: https://github.com/deenbee/BottleBeats
Description: Bottle Beats mini - drum machine, synths and sequencers
 A small music workstation: two step sequencers, two synths, a synthetic
 drum editor, tracker, mixer, effects, LFOs and a bottle mini-game.
EOF
    cat > "$PKG/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q /usr/share/icons/hicolor || true
EOF
    chmod 755 "$PKG/DEBIAN/postinst"
    OUT="release/bottlebeats_${DEB_VERSION}_${DARCH}.deb"
    dpkg-deb --root-owner-group --build "$PKG" "$OUT"
    echo "-> $OUT"
fi

echo "== Done. Files in ./release"
