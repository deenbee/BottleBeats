# -*- mode: python ; coding: utf-8 -*-
# Build: py -m PyInstaller BottleBeats.spec   (or run build.ps1)
# The exe reads assets/, config/ and presets/ from the folder it lives in (dist/BottleBeats/).

from PyInstaller.utils.hooks import collect_submodules

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    # scipy's compiled modules import importlib.resources at runtime (invisible to PyInstaller)
    hiddenimports=collect_submodules("importlib.resources"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'IPython', 'pandas', 'PyQt5', 'PySide6'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

# One-folder build: BottleBeats.exe + _internal/. Starts fast (nothing is unpacked to %TEMP%
# on every launch, which antivirus scanning made slow and could fail with
# "Failed to start embedded python interpreter").
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='BottleBeats',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/icon/bottlebeats.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='BottleBeats',
)
