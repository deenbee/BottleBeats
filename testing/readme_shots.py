"""Screenshots for the README (docs/screenshots/), drawn headless with a demo song loaded.
Run:  python testing/readme_shots.py
Uses a temporary BOTTLEBEATS_HOME, so your config/ and presets/ are not touched."""
import contextlib
import io
import math
import os
import random
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["BB_SHARP_SCALE"] = "0"
DEMO = os.path.join(ROOT, "presets", "demos", "Demo - Techno.btb")
OUT = os.path.join(ROOT, "docs", "screenshots")
os.environ["BOTTLEBEATS_HOME"] = tempfile.mkdtemp(prefix="bb_shots_")

with contextlib.redirect_stdout(io.StringIO()):
    from src.app_paths import setup_working_dir
    setup_working_dir()
    import pygame
    import config.variables as V
    from config.variables import Pestania, Color, screen, font, Seq, Player
    from src.draw_ui import draw_ui
    from src.title_artist import draw_info
    from src import jsncodes as J, knobs, faders, game
    from src.colores_ import apply_skin
    J.capture_preset_defaults()
    J.load_preset(DEMO)

os.makedirs(OUT, exist_ok=True)
pygame.mouse.get_pos = lambda: (-100, -100)          # no hover effects


def shot(name, tab, skin=0, knob=0, fader=0, setup=None, frames=3):
    apply_skin(Color, skin)
    knobs.set_style(knob)
    faders.set_style(fader)
    Pestania.all_to_false()
    if tab == "synth":
        Pestania.synth[0] = True
    elif tab == "lfo_env":
        Pestania.lfo = True
        Pestania.lfo_envelope_btn = True
    else:
        setattr(Pestania, tab, True)
    if setup:
        setup()
    with contextlib.redirect_stdout(io.StringIO()):
        for f in range(frames):
            screen.fill(Color.bg)
            draw_info(pygame, screen, font, Pestania)
            draw_ui(f)
    path = os.path.join(OUT, name)
    pygame.image.save(screen, path)
    print(path)


def game_frames():
    random.seed(3)
    Seq.playing = True
    Player.clicked = True
    for frame in range(520):
        if frame % 8 == 0:
            Seq.s_idx = (Seq.s_idx + 1) % 16
            for ch in random.sample(range(30), 3):
                Seq.act_channs[ch] = True
        Player.x = 300 + 120 * math.sin(frame / 40)
        with contextlib.redirect_stdout(io.StringIO()):
            screen.fill(Color.bg)
            draw_ui(0)


shot("sequencer.png", "sequencer_1")
shot("synth.png", "synth", knob=1, fader=2)
shot("drum_synth.png", "drums", skin=6, fader=2)
def vu_level():
    from config.variables import Sound
    from src.vu_meter import MASTER_METER
    MASTER_METER.__init__()
    Sound.meter_peak[:] = [0.71, 0.56]              # about -3 / -5 dB


shot("mixer.png", "mixer", skin=6, fader=2, setup=vu_level, frames=1)
shot("lfo.png", "lfo", knob=2)
shot("lfo_envelope.png", "lfo_env", skin=7)
shot("settings.png", "settings", skin=0, knob=1, fader=2)
shot("game.png", "game", setup=game_frames, frames=1)
os._exit(0)
