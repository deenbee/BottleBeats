"""Where the app reads its assets and writes its data.

Windows / source checkout: everything lives next to main.py or the exe
(portable, as before). Installed Linux builds (AppImage, .deb, snap) live in a
read-only folder, so the app works from a per-user data folder instead:

    $BOTTLEBEATS_HOME, or $SNAP_USER_DATA (snap), or
    $XDG_DATA_HOME/bottlebeats (default ~/.local/share/bottlebeats)

That folder gets config/ and presets/ (writable) and a link to the bundled
assets/, so all the relative paths in the code keep working.
"""
import ctypes.util
import os
import shutil
import sys


def install_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _writable(path):
    test = os.path.join(path, "config")
    target = test if os.path.isdir(test) else path
    return os.access(target, os.W_OK)


def user_data_dir():
    if os.environ.get("BOTTLEBEATS_HOME"):
        return os.environ["BOTTLEBEATS_HOME"]
    if os.environ.get("SNAP_USER_DATA"):
        return os.environ["SNAP_USER_DATA"]
    base = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "bottlebeats")


def _link_assets(src, dst):
    """dst/assets -> src/assets (re-linked when the install moves, e.g. AppImage mounts)."""
    if os.path.islink(dst):
        if os.path.realpath(dst) == os.path.realpath(src):
            return
        os.unlink(dst)
    elif os.path.isdir(dst):
        return                                     # a real copy made earlier: keep it
    try:
        os.symlink(src, dst)
    except OSError:
        shutil.copytree(src, dst)


def setup_working_dir():
    """chdir to the folder the relative paths (assets/, config/, presets/) resolve against."""
    base = install_dir()
    portable = not os.environ.get("BOTTLEBEATS_HOME") and _writable(base)
    if portable:
        os.makedirs(os.path.join(base, "config"), exist_ok=True)
        os.makedirs(os.path.join(base, "presets"), exist_ok=True)
        os.chdir(base)
        return base

    data = user_data_dir()
    for sub in ("config", "presets"):
        os.makedirs(os.path.join(data, sub), exist_ok=True)
    _link_assets(os.path.join(base, "assets"), os.path.join(data, "assets"))
    _copy_demos(os.path.join(base, "presets", "demos"), os.path.join(data, "presets", "demos"))
    os.chdir(data)
    return data


def _copy_demos(src, dst):
    """Copy the bundled demo songs to the user's presets once; never overwrite the user's files."""
    if not os.path.isdir(src):
        return
    try:
        os.makedirs(dst, exist_ok=True)
        for name in os.listdir(src):
            target = os.path.join(dst, name)
            if not os.path.exists(target):
                shutil.copy2(os.path.join(src, name), target)
    except OSError as e:
        print(f"No se pudieron copiar las demos: {e}")


def bundled_portaudio():
    """Path of a PortAudio library shipped with the app (Linux bundles), or None."""
    if not sys.platform.startswith("linux"):
        return None
    dirs = [getattr(sys, "_MEIPASS", ""), install_dir(), os.path.join(install_dir(), "_internal")]
    for env in ("APPDIR", "SNAP"):
        root = os.environ.get(env)
        if root:
            dirs += [os.path.join(root, "usr", "lib"), os.path.join(root, "usr", "lib", "x86_64-linux-gnu"),
                     os.path.join(root, "usr", "lib", "aarch64-linux-gnu")]
    for d in dirs:
        for name in ("libportaudio.so.2", "libportaudio.so"):
            p = os.path.join(d, name) if d else ""
            if p and os.path.exists(p):
                return p
    return None


def patch_portaudio_lookup():
    """sounddevice finds PortAudio with ctypes.util.find_library, which does not look inside
    the bundle; point it at the shipped copy when the system has none."""
    lib = bundled_portaudio()
    if not lib:
        return
    original = ctypes.util.find_library

    def find_library(name):
        found = original(name)
        if found is None and name == "portaudio":
            return lib
        return found

    ctypes.util.find_library = find_library
