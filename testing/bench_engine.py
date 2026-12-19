"""Benchmark + equivalence check of the audio engine DSP.

Compares the original implementations (taken from git HEAD~N, see ORIG_REV)
with the new ones in src/: numpy/scipy backend and the optional Rust backend.
Run: python testing/bench_engine.py
"""
import ast, os, sys, time, types, subprocess, io, contextlib
import numpy as np, scipy, scipy.signal, soundfile as sf
from scipy.signal import butter, lfilter, filtfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
ORIG_REV = os.environ.get("ORIG_REV", "67aa130")  # last commit with the per-sample Python loops

def load_funcs(source, names, cls=None):
    tree = ast.parse(source)
    nodes = tree.body
    if cls:
        nodes = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls).body
    ns = {"np": np, "scipy": scipy, "butter": butter, "lfilter": lfilter, "filtfilt": filtfilt}
    for n in nodes:
        if isinstance(n, ast.FunctionDef) and n.name in names:
            exec(compile(ast.Module([n], []), "<orig>", "exec"), ns)
    return ns

def git_show(path):
    return subprocess.run(["git", "show", f"{ORIG_REV}:{path}"], capture_output=True, text=True, encoding="utf-8", check=True).stdout

orig_fx = load_funcs(git_show("src/effects_.py"), {"apply_lofi_tape"})
orig_sy = load_funcs(git_show("src/synth.py"), {"apply_svf"}, "Synthesizers")
orig_so = load_funcs(git_show("src/sonido_.py"), {"mix_reverb", "highpass_filter", "cambiar_tono"}, "Sonido")

from src import dsp

def bench(fn, n=20):
    fn()
    t = time.perf_counter()
    for _ in range(n):
        fn()
    return (time.perf_counter() - t) / n * 1000

def row(label, orig, numpy_ms, rust_ms, err=None):
    r = f"{rust_ms:9.3f}" if rust_ms is not None else "      n/a"
    e = f"   max diff {err:.1e}" if err is not None else ""
    print(f"  {label:<30} {orig:9.3f} {numpy_ms:9.3f} {r}   x{orig / min(numpy_ms, rust_ms or 1e9):6.0f}{e}")

fs = 44100
rng = np.random.default_rng(1)
note = rng.uniform(-1, 1, int(fs * 0.25))
kick, _ = sf.read("assets/samples/808/Kick Long.wav")
kick_st = np.column_stack([kick, kick]) if kick.ndim == 1 else kick
has_rust = dsp._native is not None
print(f"Backend nativo Rust: {'si' if has_rust else 'no (pip install ./native/bb_dsp)'}")
print(f"\n  {'(ms por llamada)':<30} {'original':>9} {'numpy':>9} {'rust':>9}   mejora")

def both(fn):
    dsp.set_backend("numpy"); a = bench(fn); out_np = fn()
    b = out_rs = None
    if has_rust:
        dsp.set_backend("rust"); b = bench(fn); out_rs = fn()
    dsp.set_backend("rust" if has_rust else "numpy")
    return a, b, out_np, out_rs

# Synth filter
o = bench(lambda: orig_sy["apply_svf"](None, note, fs, 1200.0, 0.5))
ref = orig_sy["apply_svf"](None, note, fs, 1200.0, 0.5)
a, b, x, y = both(lambda: dsp.svf_lowpass(note, fs, 1200.0, 0.5))
row("filtro 303 (nota 0.25 s)", o, a, b, max(abs(ref - x).max(), abs(ref - y).max() if y is not None else 0))

# Lo-fi (noise=0 so outputs are comparable)
for label, sig in (("lo-fi synth (0.25 s)", np.column_stack([note, note])), ("lo-fi golpe bateria (2.6 s)", kick_st)):
    o = bench(lambda: orig_fx["apply_lofi_tape"]([True], 0, sig, 0.4, 0.0, 0.08, 8, 0.7, 0.5))
    ref = orig_fx["apply_lofi_tape"]([True], 0, sig, 0.4, 0.0, 0.08, 8, 0.7, 0.5)
    a, b, x, y = both(lambda: dsp.lofi_tape(sig, 0.4, 0.0, 0.08, 8, 0.7, 0.5))
    row(label, o, a, b, max(abs(ref - x).max(), abs(ref - y).max() if y is not None else 0))

# Reverb hit: original chain vs cached render_hit
self_o = types.SimpleNamespace()
self_o.highpass_filter = types.MethodType(orig_so["highpass_filter"], self_o)
Seq = types.SimpleNamespace(reverb=[True], rvb_input=[0.25], rvb_mix=[0.3], rvb_decay=[0.5], rvb_filter=[250], selected_rvb=0)
Samples = types.SimpleNamespace(ir=[kick_st], ir_samplerate=[fs])
tono, vol, pan = 1.2, 0.8, 0.3

def orig_hit():
    # same steps as the original Sonido.ply()
    a = orig_so["cambiar_tono"](None, kick, tono) * vol
    lg, rg = np.clip(1.0 - pan, 0, 1), np.clip(1.0 + pan, 0, 1)
    if a.ndim > 1 and a.shape[1] == 2:
        st = np.column_stack((a[:, 0] * lg, a[:, 1] * rg))
    else:
        st = np.column_stack((a * lg, a * rg))
    with contextlib.redirect_stdout(io.StringIO()):
        return orig_so["mix_reverb"](self_o, 0, st, Seq, Samples)

from src.sonido_ import Sonido
snd = Sonido.__new__(Sonido)
snd.audio = [kick]; snd.lofi_fx = [False]
snd._pitch_cache, snd._ir_cache, snd._wet_cache = {}, {}, {}
from collections import OrderedDict
snd._pitch_cache, snd._wet_cache = OrderedDict(), OrderedDict()
o = bench(orig_hit, n=8)
ref = orig_hit()
def cold():
    snd.clear_render_cache()
    return snd.render_hit(0, tono, vol, pan, Seq, Samples)
c = bench(cold, n=8)
w = bench(lambda: snd.render_hit(0, tono, vol, pan, Seq, Samples), n=50)
out = snd.render_hit(0, tono, vol, pan, Seq, Samples)
print(f"  {'reverb golpe, 1a vez':<30} {o:9.3f} {c:9.3f}       -    x{o / c:6.0f}")
print(f"  {'reverb golpe, repetido':<30} {o:9.3f} {w:9.3f}       -    x{o / w:6.0f}   max diff {abs(ref - out).max():.1e}")

print(f"\nPresupuesto: 1 step a 140 BPM = {60 / 140 / 4 * 1000:.1f} ms; buffer 512 = {512 / fs * 1000:.1f} ms")
