# -*- mode: python ; coding: utf-8 -*-
# Linux build (one folder). Used by packaging/linux/build_linux.sh and snap/snapcraft.yaml.
#   python -m PyInstaller --noconfirm packaging/linux/BottleBeats-linux.spec
# Output: dist/BottleBeats/ (BottleBeats executable + _internal/). assets/ is copied next to it
# by the packaging scripts.
import os
import re
import subprocess

from PyInstaller.utils.hooks import collect_submodules

ROOT = os.path.abspath(os.path.join(SPECPATH, "..", ".."))


def find_portaudio():
    """sounddevice has no bundled PortAudio on Linux: ship the system one."""
    out = ""
    for ldconfig in ("ldconfig", "/sbin/ldconfig", "/usr/sbin/ldconfig"):
        try:
            out = subprocess.run([ldconfig, "-p"], capture_output=True, text=True).stdout
            break
        except OSError:
            continue
    paths = re.findall(r"libportaudio\.so\.2 .*=> (\S+)", out)
    path = next((p for p in paths if os.path.exists(p)), None)
    if not path:
        raise SystemExit("libportaudio2 not found: sudo apt install libportaudio2")
    return [(path, ".")]


a = Analysis(
    [os.path.join(ROOT, "main.py")],
    pathex=[ROOT],
    binaries=find_portaudio(),
    datas=[],
    # scipy's compiled modules (e.g. stats._sobol) import importlib.resources at runtime,
    # which PyInstaller can't see: without it the app crashes on start.
    hiddenimports=collect_submodules("importlib.resources"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["matplotlib", "IPython", "pandas", "PyQt5", "PySide6"],
    noarchive=False,
    optimize=0,
)

# Use the host's ALSA library: a bundled libasound can't load the host's
# PulseAudio / PipeWire ALSA plugins.
a.binaries = [b for b in a.binaries if not os.path.basename(b[0]).startswith("libasound.so")]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BottleBeats",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="BottleBeats",
)
