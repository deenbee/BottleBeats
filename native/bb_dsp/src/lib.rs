//! Native DSP kernels for Bottle Beats mini.
//! Each function mirrors a Python reference in src/dsp.py (same math, same results).
use numpy::{PyArray1, PyArray2, PyArrayMethods, PyReadonlyArray1, PyReadonlyArray2};
use pyo3::prelude::*;

/// Chamberlin state-variable low-pass (synth 303 filter). Mirrors Synthesizers.apply_svf.
#[pyfunction]
fn svf_lowpass<'py>(py: Python<'py>, signal: PyReadonlyArray1<'py, f64>, fs: f64, cutoff: f64, resonance: f64) -> Bound<'py, PyArray1<f64>> {
    let x = signal.as_slice().expect("contiguous");
    let f = 2.0 * (std::f64::consts::PI * cutoff / fs).sin();
    let q = 1.0 - resonance;
    let (mut low, mut band) = (0.0f64, 0.0f64);
    let mut out = vec![0.0f64; x.len()];
    py.allow_threads(|| {
        for (o, &s) in out.iter_mut().zip(x) {
            let high = s - low - q * band;
            band += f * high;
            low += f * band;
            *o = low;
        }
    });
    PyArray1::from_vec(py, out)
}

/// Lo-fi tape chain for an (n, ch) array, after noise has been added by the caller:
/// tanh drive -> + noise -> one-pole tone (LP/HP blend) -> bitcrush -> clip -> dry/wet mix.
/// Mirrors effects_.apply_lofi_tape.
#[pyfunction]
#[pyo3(signature = (audio, noise, drive, lowpass_coeff, bit_depth, mix, tone))]
fn lofi_tape<'py>(
    py: Python<'py>,
    audio: PyReadonlyArray2<'py, f64>,
    noise: PyReadonlyArray2<'py, f64>,
    drive: f64,
    lowpass_coeff: f64,
    bit_depth: Option<i32>,
    mix: f64,
    tone: f64,
) -> Bound<'py, PyArray2<f64>> {
    let a = audio.as_array();
    let nz = noise.as_array();
    let (n, chans) = (a.shape()[0], a.shape()[1]);
    let gain = 1.0 + drive * 5.0;
    let max_val = bit_depth.map(|b| (2f64).powi(b) - 1.0);
    let mut out = vec![0.0f64; n * chans];
    py.allow_threads(|| {
        for c in 0..chans {
            let mut lp = 0.0f64;
            for i in 0..n {
                let dry = a[[i, c]];
                let s = (dry * gain).tanh() + nz[[i, c]];
                lp = if i == 0 { s } else { lowpass_coeff * s + (1.0 - lowpass_coeff) * lp };
                let hp = s - lp;
                let mut w = (1.0 - tone) * lp + tone * hp;
                if let Some(m) = max_val {
                    w = (w * m).round_ties_even() / m;
                }
                w = w.clamp(-1.0, 1.0);
                out[i * chans + c] = (1.0 - mix) * dry + mix * w;
            }
        }
    });
    PyArray1::from_vec(py, out).reshape([n, chans]).expect("reshape")
}

#[pymodule]
fn bb_dsp(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(svf_lowpass, m)?)?;
    m.add_function(wrap_pyfunction!(lofi_tape, m)?)?;
    Ok(())
}
