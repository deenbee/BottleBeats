"""Loads every preset in a folder headless, then checks a save -> load round trip.
Run: python testing/test_presets.py [folder]   (default: presets/)"""
import os, sys, io, contextlib, traceback, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
with contextlib.redirect_stdout(io.StringIO()):
    import config.variables as V
    from src import jsncodes as J
    J.capture_preset_defaults()


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def roundtrip_fx():
    """Values that were not saved before (reverb, lo-fi, synth delay) must survive save/load."""
    from src import effects_ as fx
    V.Seq.reverb[3] = True; V.Seq.rvb_decay[3] = 0.7; V.Sound.lofi_fx[5] = True; fx.drive[5] = 0.33
    V.Synth.delay_mix = 0.21; V.Synth_2.chorus_mix = 0.77
    path = os.path.join(tempfile.mkdtemp(), "rt.btb")
    quiet(J.write_preset_file, path, quiet(J.preset_data_, "rt"))
    V.Seq.reverb[3] = False; V.Seq.rvb_decay[3] = 0.0; V.Sound.lofi_fx[5] = False; fx.drive[5] = 0.8
    V.Synth.delay_mix = 0.5; V.Synth_2.chorus_mix = 0.5
    quiet(J.load_preset, path)
    assert V.Seq.reverb[3] is True and V.Seq.rvb_decay[3] == 0.7
    assert V.Sound.lofi_fx[5] is True and fx.drive[5] == 0.33
    assert V.Synth.delay_mix == 0.21 and V.Synth_2.chorus_mix == 0.77
    assert not os.path.exists(path + ".tmp")


def roundtrip_drum_synth():
    """A synthetic channel must survive save/load and bank changes; old presets clear it."""
    import numpy as np
    from src.drum_synth import DRUMS, render
    quiet(V.Sound.load_samples_banks, 0)       # start from the 808 bank (the last preset may use another)
    original = V.Sound.audio[2].copy()
    DRUMS.voice = "snare"; DRUMS.load_preset("snare", 1); DRUMS.channel = 2
    quiet(DRUMS.assign, V.Sound)
    expected = render("snare", DRUMS.params["snare"])
    assert np.array_equal(V.Sound.audio[2], expected)
    quiet(V.Sound.load_samples_banks, 1)                      # cambio de banco
    assert np.array_equal(V.Sound.audio[2], expected)
    quiet(V.Sound.load_samples_banks, 0)
    path = os.path.join(tempfile.mkdtemp(), "ds.btb")
    quiet(J.write_preset_file, path, quiet(J.preset_data_, "ds"))
    quiet(DRUMS.unassign, V.Sound)
    assert np.array_equal(V.Sound.audio[2], original)
    quiet(J.load_preset, path)
    assert np.array_equal(V.Sound.audio[2], expected) and 2 in DRUMS.assignments
    quiet(J.load_preset, "presets/x1.json")                   # preset viejo: sin canales sintéticos
    assert not DRUMS.assignments
    assert len(V.Sound.audio[2]) != len(expected) or not np.array_equal(V.Sound.audio[2], expected)


def check_playable():
    """What the sequencer reads while playing must be valid for every pattern and step
    (old presets stored the synth notes as [[...]] per pattern and crashed playback)."""
    from config.variables import S_LONG
    assert len(V.Seq.patt_state) == S_LONG, f"patt_state {len(V.Seq.patt_state)} != {S_LONG}"
    assert 1 <= V.Seq.apt <= S_LONG and 1 <= V.Seq.tpt <= S_LONG
    assert all(1 <= p <= 32 for p in V.Seq.patt_state)
    for syn in (V.Synth, V.Synth_2):
        for grid, name in ((syn.patt_notes_fq, "notes"), (syn.value_cut, "cut"), (syn.value_res, "res")):
            assert len(grid) == 32 and all(len(r) == 16 for r in grid), f"{name}: forma {len(grid)}x?"
        for p in range(32):
            for st in range(16):
                syn.NOTES[syn.patt_notes_fq[p][st]]
                float(syn.value_cut[p][st]); float(syn.value_res[p][st])
    old = V.Seq.patt
    try:
        for p in (1, 2):
            V.Seq.patt = p
            for st in range(16):
                for syn in (V.Synth, V.Synth_2):
                    quiet(syn.play_synth, st, V.Seq, V.Sound, 0.0, 0.125)
    finally:
        V.Seq.patt = old
        V.Sound.clean_sound_memory(V.Synth)


def draw_all_tabs():
    """Every tab must draw with the loaded song (the Song tab crashed with old presets)."""
    from src.draw_ui import draw_ui
    P = V.Pestania
    tabs = ["about", "settings", "mixer", "fx", "lfo", "drums", "sequencer_1", "sequencer_2",
            "tracker", "samples", "song", "game"]
    try:
        for t in tabs + ["synth0", "synth1"]:
            P.all_to_false()
            if t.startswith("synth"):
                P.synth[int(t[-1])] = True
            else:
                setattr(P, t, True)
            quiet(draw_ui, 0)
    finally:
        P.all_to_false(); P.sequencer_1 = True


folder = sys.argv[1] if len(sys.argv) > 1 else "presets"
ok = fail = 0
tmpdir = tempfile.mkdtemp()
for name in sorted(os.listdir(folder)):
    if not name.endswith((".btb", ".json")):
        continue
    try:
        quiet(J.load_preset, os.path.join(folder, name))
        check_playable()
        draw_all_tabs()
        out = os.path.join(tmpdir, "x.btb")
        quiet(J.write_preset_file, out, quiet(J.preset_data_, name))
        quiet(J.load_preset, out)
        ok += 1
        print(f"OK    {name}")
    except Exception as e:
        fail += 1
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print(f"FAIL  {name}: {type(e).__name__}: {e}  ({os.path.basename(tb.filename)}:{tb.lineno})")

for check, label in ((roundtrip_fx, "ida y vuelta de reverb / lo-fi / delay"),
                     (roundtrip_drum_synth, "Drum Synth: canal asignado, bancos y presets")):
    try:
        check(); print("OK   ", label)
    except Exception:
        fail += 1; traceback.print_exc()
print(f"\n{ok} presets ok, {fail} con error")
sys.exit(1 if fail else 0)
