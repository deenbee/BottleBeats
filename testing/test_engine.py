"""Engine checks: sample-accurate echo scheduling and the cached drum render.
Run: python testing/test_engine.py"""
import os, sys
from collections import OrderedDict, deque
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
from src.sonido_ import Sonido


def bare_sound():
    snd = Sonido.__new__(Sonido)          # no audio device needed
    snd.active_sounds, snd.tracker_channels = [], {}
    snd.echo_sounds, snd._echo_inbox, snd.MAX_ECHOES = [], deque(), 512
    return snd


def render(snd, blocks, frames=512):
    out = []
    for _ in range(blocks):
        buf = np.zeros((frames, 2))
        snd.callback(buf, frames, None, None)
        out.append(buf)
    return np.concatenate(out)


def test_echo_lands_on_exact_frame():
    snd = bare_sound()
    click = np.zeros((10, 2), np.float32); click[0] = 0.5
    for delay in (0, 1, 511, 512, 513, 1000, 4097):
        snd.schedule_echo(click.copy(), delay)
    out = render(snd, 10)
    hits = np.flatnonzero(out[:, 0])
    assert list(hits) == [0, 1, 511, 512, 513, 1000, 4097], hits
    assert not snd.echo_sounds, "finished echoes must be released"


def test_long_echo_spans_blocks():
    snd = bare_sound()
    ramp = np.tile(np.linspace(0.1, 0.9, 1500)[:, None], (1, 2)).astype(np.float32)
    snd.schedule_echo(ramp, 300)
    out = render(snd, 5)
    np.testing.assert_allclose(out[300:1800], ramp, atol=1e-7)
    assert not out[:300].any() and not out[1800:].any()


def test_synth_delay_schedules_repeats():
    import types, random
    from src.synth import Synthesizers
    random.seed(0)
    syn = types.SimpleNamespace(delay_enabled=True, delay_mix=0.5, delay_time=1, delay_feed_rp=3,
                                delay_pan=0.0, jitter_amt=0.0, lfo_depth=0.0, lfo_rate=0.1)
    for name in ("save_delay", "apply_pan", "check_convert_to_mono"):
        setattr(syn, name, types.MethodType(getattr(Synthesizers, name), syn))
    snd = bare_sound()
    note = np.ones((100, 2), np.float32) * 0.5
    syn.save_delay(note, 44100, 0.0, 0.1, snd)
    delays = [-e[1] for e in snd._echo_inbox]
    assert delays == [8820, 17640, 26460, 35280], delays      # every 2 steps of 0.1 s
    vols = [float(e[0][0].sum()) for e in snd._echo_inbox]
    assert all(a > b for a, b in zip(vols, vols[1:])), "each repeat must be quieter"


def test_drum_synth_presets_render():
    from src.drum_synth import PRESETS, render
    for voice, presets in PRESETS.items():
        for name, params in presets:
            buf = render(voice, params)
            assert np.isfinite(buf).all(), (voice, name)
            assert 0.02 * 44100 < len(buf) <= 2.1 * 44100, (voice, name, len(buf))
            assert abs(np.abs(buf).max() - params["level"]) < 1e-6, (voice, name)
            assert np.array_equal(buf, render(voice, params)), "same params must give the same sound"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK  ", name)
