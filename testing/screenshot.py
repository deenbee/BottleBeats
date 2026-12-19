"""Draws a tab headless and saves it as PNG (for checking UI changes without a window).
Run: python testing/screenshot.py <tab> [out.png] [skin]
tabs: sequencer_1 sequencer_2 mixer fx lfo song tracker samples settings about synth synth2 drums lfo_env"""
import os, sys, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
with contextlib.redirect_stdout(io.StringIO()):
    import pygame
    from config.variables import Pestania, Color, screen, font
    from src.draw_ui import draw_ui
    from src.title_artist import draw_info

tab = sys.argv[1] if len(sys.argv) > 1 else "sequencer_1"
out = sys.argv[2] if len(sys.argv) > 2 else f"{tab}.png"
if len(sys.argv) > 3:
    from src.colores_ import apply_skin
    apply_skin(Color, int(sys.argv[3]))

Pestania.all_to_false()
if tab == "synth":
    Pestania.synth[0] = True
elif tab == "synth2":
    Pestania.synth[1] = True
elif tab == "lfo_env":
    Pestania.lfo = True
    Pestania.lfo_envelope_btn = True
else:
    setattr(Pestania, tab, True)

with contextlib.redirect_stdout(io.StringIO()):
    for frame in range(3):
        screen.fill(Color.bg)
        draw_info(pygame, screen, font, Pestania)
        draw_ui(frame)
pygame.image.save(screen, out)
print(out)
