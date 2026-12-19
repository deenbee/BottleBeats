"""Fast DSP kernels for the audio engine.

Uses the optional native Rust module `bb_dsp` (native/bb_dsp) when it is
installed, and falls back to vectorized numpy/scipy otherwise. Both backends
compute the same math as the original per-sample Python loops.
"""
import numpy as np
from scipy.signal import lfilter

try:  # Optional native backend
    import bb_dsp as _native
except Exception:  # pragma: no cover - depends on the build
    _native = None

BACKEND = "rust" if _native is not None else "numpy"
_use_native = _native is not None


def set_backend(name):
    """Force 'rust' or 'numpy' (used by the benchmark)."""
    global _use_native
    _use_native = (name == "rust" and _native is not None)
    return "rust" if _use_native else "numpy"


# ── Synth 303 filter ────────────────────────────────────────────────
def svf_lowpass(signal, fs, cutoff, resonance):
    """Chamberlin state-variable low-pass, output = low band.

    The per-sample recursion is linear, so it equals the IIR
    H(z) = f^2 / (1 + (f^2 + q f - 2) z^-1 + (1 - q f) z^-2).
    """
    signal = np.ascontiguousarray(signal, dtype=np.float64)
    if _use_native:
        return _native.svf_lowpass(signal, float(fs), float(cutoff), float(resonance))
    f = 2.0 * np.sin(np.pi * cutoff / fs)
    q = 1.0 - resonance
    return lfilter([f * f], [1.0, f * f + q * f - 2.0, 1.0 - q * f], signal)


# ── Lo-fi tape ──────────────────────────────────────────────────────
def _one_pole(x, a):
    """lp[0] = x[0]; lp[i] = a*x[i] + (1-a)*lp[i-1]"""
    if len(x) == 0:
        return x.copy()
    y, _ = lfilter([a], [1.0, -(1.0 - a)], x, zi=[(1.0 - a) * x[0]])
    return y


def lofi_tape(audio, drive=0.4, tape_noise=0.002, lowpass_coeff=0.08, bit_depth=8, mix=1.0, tone=0.5):
    """Drive -> tape noise -> tone (LP/HP blend) -> bitcrush -> clip -> dry/wet."""
    audio = np.asarray(audio, dtype=np.float64)
    mono = audio.ndim == 1
    a2 = audio[:, None] if mono else audio
    noise = np.random.normal(0, tape_noise, a2.shape)
    if _use_native:
        out = _native.lofi_tape(np.ascontiguousarray(a2), np.ascontiguousarray(noise), float(drive),
                                float(lowpass_coeff), None if bit_depth is None else int(bit_depth),
                                float(mix), float(tone))
    else:
        chan = np.tanh(a2 * (1 + drive * 5)) + noise
        lp = np.empty_like(chan)
        for c in range(chan.shape[1]):
            lp[:, c] = _one_pole(chan[:, c], lowpass_coeff)
        wet = (1 - tone) * lp + tone * (chan - lp)
        if bit_depth is not None:
            max_val = 2 ** bit_depth - 1
            wet = np.round(wet * max_val) / max_val
        wet = np.clip(wet, -1.0, 1.0)
        out = (1 - mix) * a2 + mix * wet
    return out[:, 0] if mono else out
