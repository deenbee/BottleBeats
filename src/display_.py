"""Window zoom (1x / 1.25x / 1.5x) and full screen, kept sharp.

The UI is always drawn on the same 640x480 surface (`screen`), so no button moves.
present() copies it 2x with nearest-neighbour pixels onto a 1280x960 display
surface, and the window (pygame.SCALED) shows that at the zoom size with linear
filtering: "sharp bilinear". Pixels stay crisp and even at 1.25x / 1.5x; only
their edges are smoothed (plain linear scaling of 640x480 looked blurry).
SDL maps window mouse positions to 1280x960; this module converts them back to
640x480 for the whole app (pygame.mouse.get_pos and event .pos / .rel).
Set BB_SHARP_SCALE=0 to draw straight to the window (no oversampling).
The zoom is stored in config/settings.json ("zoom").
"""
import os

ZOOMS = (1.0, 1.25, 1.5)
ZOOM = 0                       # index into ZOOMS
FULLSCREEN = False
_BASE = (640, 480)             # what the app draws
_K = 2                         # oversampling of the display surface
_SCREEN = None                 # 640x480 surface the app draws on
_REAL = None                   # display surface (640*_K x 480*_K)

# Linear filtering for the final (GPU) scale step; the 2x nearest copy keeps it sharp
os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "1")


def open_window(pygame, size):
    """Create the window; returns the 640x480 surface to draw on."""
    global _BASE, _K, _SCREEN, _REAL
    _BASE = tuple(size)
    _K = 1 if os.environ.get("BB_SHARP_SCALE", "1") == "0" else 2
    try:
        _REAL = pygame.display.set_mode((_BASE[0] * _K, _BASE[1] * _K), pygame.SCALED)
    except pygame.error:
        _K = 1
        _REAL = pygame.display.set_mode(_BASE)
    if _K == 1:
        _SCREEN = _REAL
    else:
        _SCREEN = pygame.Surface(_BASE).convert()
        _install_mouse_mapping(pygame)
    _resize_window(pygame, 1.0)
    return _SCREEN


def present(pygame):
    """Copy the 640x480 UI to the display surface (call right before display.flip())."""
    if _K != 1 and _SCREEN is not None:
        pygame.transform.scale(_SCREEN, _REAL.get_size(), _REAL)


def _install_mouse_mapping(pygame):
    if getattr(pygame.mouse.get_pos, "_bb_mapped", False):
        return
    k = _K
    raw_get_pos = pygame.mouse.get_pos
    raw_event_get = pygame.event.get

    def get_pos():
        x, y = raw_get_pos()
        return (x // k, y // k)

    def fix(e):
        if not hasattr(e, "pos"):
            return e
        d = dict(e.__dict__)
        d["pos"] = (int(e.pos[0]) // k, int(e.pos[1]) // k)
        if "rel" in d:
            d["rel"] = (int(d["rel"][0]) // k, int(d["rel"][1]) // k)
        return pygame.event.Event(e.type, d)

    def event_get(*a, **kw):
        return [fix(e) for e in raw_event_get(*a, **kw)]

    get_pos._bb_mapped = True
    pygame.mouse.get_pos = get_pos
    pygame.event.get = event_get


_SDL = None


def _sdl_lib(pygame):
    """The SDL2 library pygame already loaded (to reach calls pygame does not expose)."""
    global _SDL
    if _SDL is not None:
        return _SDL or None
    import ctypes, glob, sys
    here = os.path.dirname(pygame.__file__)
    names = [os.path.join(here, "SDL2.dll"), "SDL2.dll", "libSDL2-2.0.so.0",
             *glob.glob(os.path.join(here + ".libs", "libSDL2*")), *glob.glob(os.path.join(here, ".dylibs", "libSDL2*")),
             "libSDL2-2.0.0.dylib"]
    for name in names:
        try:
            lib = ctypes.CDLL(name)
            lib.SDL_GetWindowFromID.restype = ctypes.c_void_p
            lib.SDL_GetRenderer.restype = ctypes.c_void_p
            lib.SDL_GetRenderer.argtypes = [ctypes.c_void_p]
            lib.SDL_RenderSetIntegerScale.argtypes = [ctypes.c_void_p, ctypes.c_int]
            lib.SDL_SetWindowMinimumSize.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
            _SDL = lib
            return lib
        except (OSError, AttributeError):
            continue
    _SDL = False
    return None


def _allow_fractional_scale(pygame):
    """pygame.SCALED only scales by whole numbers (1.25x would draw at 1x with black borders).
    Turn integer scaling off on its renderer; mouse positions follow the same mapping."""
    win, sdl = _window(pygame), _sdl_lib(pygame)
    if win is None or sdl is None:
        return False
    try:
        ren = sdl.SDL_GetRenderer(sdl.SDL_GetWindowFromID(win.id))
        return bool(ren) and sdl.SDL_RenderSetIntegerScale(ren, 0) == 0
    except Exception:
        return False


_WIN = None


def _allow_small_window(pygame):
    """pygame.SCALED sets the window's minimum size to the logical size (1280x960 here);
    lower it so the window can be 640x480 * zoom."""
    win, sdl = _window(pygame), _sdl_lib(pygame)
    if win is None or sdl is None:
        return
    try:
        sdl.SDL_SetWindowMinimumSize(sdl.SDL_GetWindowFromID(win.id), 320, 240)
    except Exception:
        pass


def _window(pygame):
    """One Window wrapper for the whole run: letting a from_display_module() wrapper be
    garbage-collected after resizing made the next event.get() crash (access violation)."""
    global _WIN
    if _WIN is None:
        try:
            from pygame._sdl2.video import Window
            _WIN = Window.from_display_module()
        except Exception:
            return None
    return _WIN


def _resize_window(pygame, factor):
    win = _window(pygame)
    if win is None:
        return False
    w, h = int(round(_BASE[0] * factor)), int(round(_BASE[1] * factor))   # window = 640x480 * zoom
    try:
        _allow_small_window(pygame)
        win.size = (w, h)
        _allow_fractional_scale(pygame)
        # keep the whole window on screen
        desk = pygame.display.get_desktop_sizes()[0] if hasattr(pygame.display, "get_desktop_sizes") else None
        if desk:
            x, y = win.position
            x = max(0, min(x, desk[0] - w))
            y = max(30, min(y, desk[1] - h))
            win.position = (x, y)
        return True
    except Exception:
        return False


def max_zoom_index(pygame):
    """Largest zoom that still fits the desktop."""
    try:
        dw, dh = pygame.display.get_desktop_sizes()[0]
    except Exception:
        return len(ZOOMS) - 1
    best = 0
    for i, z in enumerate(ZOOMS):
        if _BASE[0] * z <= dw and _BASE[1] * z + 60 <= dh:
            best = i
    return best


def set_zoom(pygame, index):
    global ZOOM
    ZOOM = index if 0 <= index < len(ZOOMS) else 0
    if not FULLSCREEN:
        _resize_window(pygame, ZOOMS[min(ZOOM, max_zoom_index(pygame))])
    return ZOOM


def set_fullscreen(pygame, on):
    """Toggle full screen; returns the (same) 640x480 surface the app draws on."""
    global FULLSCREEN
    if bool(on) != FULLSCREEN:
        try:
            pygame.display.toggle_fullscreen()
            FULLSCREEN = bool(on)
            _allow_fractional_scale(pygame)
        except pygame.error:
            pass
    if not FULLSCREEN:
        set_zoom(pygame, ZOOM)
    return _SCREEN if _SCREEN is not None else pygame.display.get_surface()
