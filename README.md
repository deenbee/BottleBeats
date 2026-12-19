<p align="center">
  <img src="assets/images/bottlebeats.png" alt="Bottle Beats mini" width="160">
</p>

<h1 align="center">Bottle Beats mini</h1>

<p align="center">
  A small, retro-styled, open-source DAW / groovebox written in Python with <b>pygame</b> and <b>sounddevice</b>.<br>
  <b>Version 2.0</b> · last update 19 Dec 2026
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats/releases"><b>⬇ Download (Windows · Linux AppImage / .deb / snap)</b></a> ·
  <a href="https://youtu.be/nzzMgx3Zxr0">Video demo</a> ·
  <a href="https://www.youtube.com/watch?v=1f0ve1DYgCw&t=635s">Video demo 2</a>
</p>

<p align="center">
  <img src="docs/screenshots/sequencer.png" alt="Sequencer 1 with the techno demo" width="640">
</p>

---

## What's new in 2.0

**Sound**
- **Drum Synth** tab: kick, snare and hats made only from oscillators and noise (no samples), with presets.
  Send a sound to any Sequencer 1 channel; it is saved with the song.
- Faster audio engine: cached reverb renders, sample-accurate echoes, vectorised lo-fi and filter.
  Optional native **Rust** module (`native/bb_dsp`), built automatically when Rust is installed.
- **Solo** buttons for Synth 1 and Synth 2 in the mixer (with a "Solo" tooltip on every solo button).
- Stereo **VU meter** on the master fader: green / yellow / orange segments, peak hold, and a red **CLIP** led
  when the mix goes over 0 dB.

**Look & feel**
- 9 color skins, 3 knob styles (Classic / Arc / Line) and 3 fader styles (Classic / Slim / Pill),
  used everywhere — synths, effects, mixer and Drum Synth.
- **English / Español** interface.
- Sharp **window zoom** (1x / 1.25x / 1.5x) and full screen; buttons stay in place at every size.
- Redesigned LFO graphs and LFO envelopes (right-click to add / remove points, smooth curves, loop).
- All of it is chosen in **Options** and saved.

**Songs**
- Two **demo songs** in `presets/demos/`: **Demo - Techno** (130 BPM) and **Demo - Drum n Bass** (174 BPM),
  32 bars each. Open them with **Load**.
- Safer presets: atomic saves, every effect / synth / drum-synth setting is stored, presets from older
  versions load and play (old note grids and short song lists are repaired), a failed load keeps the current song.

**Game**
- New bottle game: bottles fall to the beat, 7 bottle types (wine, potion, ice, jug, gold, bomb…),
  combos up to x8, levels, lives and a saved best score.

**Builds**
- Windows build starts in about 2 seconds (folder build instead of a single self-extracting exe).
- Linux packages: **AppImage**, **.deb**, **snap** and tar.gz, built by GitHub Actions for every release.
- **Donate** button in the **About** tab.

## Screenshots

| | |
| :---: | :---: |
| <img src="docs/screenshots/synth.png" width="400"><br>**Synth** — filter steps, ADSR, chorus / delay / lo-fi | <img src="docs/screenshots/drum_synth.png" width="400"><br>**Drum Synth** — sounds made from noise and oscillators |
| <img src="docs/screenshots/mixer.png" width="400"><br>**Mixer** — 28 channels + synths, solo buttons | <img src="docs/screenshots/lfo.png" width="400"><br>**LFOs** — 8 LFOs with live waveform graphs |
| <img src="docs/screenshots/lfo_envelope.png" width="400"><br>**LFO envelopes** — draw your own modulation | <img src="docs/screenshots/settings.png" width="400"><br>**Options** — skins, knob / fader style, language, zoom |
| <img src="docs/screenshots/game.png" width="400"><br>**Game** — shoot the bottles that fall to the beat | <img src="docs/screenshots/sequencer.png" width="400"><br>**Sequencer 1** — 24 channels, per-step volume / pan / tone |

## Features

| Tab | What it does |
| --- | --- |
| **Sequencer 1** | Step drum sequencer, 24 channels, with per-step volume, pan and tone. |
| **Sequencer 2** | Second sequencer ("bottle" style) with notes, random steps and its own LFOs. |
| **Synth / Synth 2** | Two synthesizers (square, saw, noise…) with ADSR, cutoff / resonance per step, HPF, delay, chorus and lo-fi. |
| **Drum Synth** | Kick, snare and hats made only from oscillators and noise (no samples), with presets. |
| **Tracker** | Tracker-style editor with its own sample set (8-bit sounds). |
| **Mixer** | Volume and solo for the 28 sample channels, gain and solo for both synths, master volume with a stereo VU meter. |
| **FXs** | Reverb, lo-fi tape and filter per channel; tempo-synced echoes. |
| **LFOs** | 8 LFOs with live waveform graphs, and 4 drawable LFO envelopes. |
| **Song** | Chain patterns into a full song (up to 132 positions). |
| **Samples** | Sample manager: pick which samples go into each lane. |
| **Options** | Audio device, latency and buffer, skins, knob and fader style, window zoom, language. |
| **Game** | Shoot the bottles that fall to the beat 🍾 |

- Three built-in drum banks: **TR-808**, **TR-909** and **C64**, plus custom and tracker samples.
- Copy / paste of patterns, write mode, 32 patterns per song.
- Songs are saved as compressed `.btb` files (also loads older `.json` presets).
- **Space** starts / stops playback.

## Download & run (Windows)

1. Download `BottleBeats-mini-<version>-windows.zip` from the [Releases](https://github.com/deenbee/BottleBeats/releases) page.
2. Unzip it anywhere.
3. Run `BottleBeats.exe`.

> Keep `BottleBeats.exe` next to the `_internal`, `assets`, `config` and `presets` folders — the app loads its runtime, samples and images from there.
> Windows SmartScreen may warn because the exe is not signed: click *More info → Run anyway*.

If you hear nothing, open **Options** and pick another output device / bigger buffer. The choice is saved in `config/audio.json` when you close the app.

## Download & run (Linux)

From the [Releases](https://github.com/deenbee/BottleBeats/releases) page:

- **AppImage** (any distro): `chmod +x BottleBeats-mini-*.AppImage` and run it.
- **.deb** (Ubuntu / Debian / Mint): `sudo apt install ./bottlebeats_*.deb`, then start *Bottle Beats mini* from the menu or run `bottlebeats`.
- **snap**: `sudo snap install --dangerous bottlebeats_*.snap` (`--dangerous` because it is not from the Snap Store yet).
- **tar.gz**: unpack and run `./BottleBeats`.

Installed builds keep your settings and songs in `~/.local/share/bottlebeats` (snap: `~/snap/bottlebeats/current`).

## Run from source

Requires **Python 3.10+** (developed on Python 3.13).

```bash
git clone https://github.com/deenbee/BottleBeats.git
cd BottleBeats
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

On Linux you may need PortAudio and Tk: `sudo apt install libportaudio2 python3-tk`.
To force a specific ALSA device:

```bash
SDL_AUDIODRIVER=alsa AUDIODEV=hw:1,0 python main.py
```

## Build

**Windows** (exe + portable zip in `release/`):

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

**Linux** (AppImage, .deb and tar.gz in `release/`), on Ubuntu 22.04 or newer:

```bash
sudo apt install python3 python3-venv python3-tk libportaudio2 binutils dpkg-dev wget file
bash packaging/linux/build_linux.sh          # or: ... appimage | deb | tar
```

**Snap**:

```bash
sudo snap install snapcraft --classic
sudo snap install lxd && sudo lxd init --auto && sudo usermod -aG lxd "$USER"   # once, then log out/in
snapcraft                                     # builds bottlebeats_<version>_amd64.snap
sudo snap install --dangerous bottlebeats_*.snap
```

**Rust engine (optional)**: with [Rust](https://rustup.rs) installed the build scripts also compile
`native/bb_dsp` (`pip install ./native/bb_dsp`). Without it the app uses numpy/scipy and sounds the same.

**GitHub Actions**: pushing a tag like `v2.0` builds Windows, Linux and snap packages and publishes
a release (pre-release for beta tags). See `.github/workflows/release.yml`.

## Project layout

```
main.py              Entry point / main loop
config/              Global objects (variables.py), fonts, saved settings
src/                 Engine, synths, sequencers, tracker, mixer, UI, file I/O
assets/              Font, icon, images and sample banks (808 / 909 / C64 / custom / tracker)
presets/             Your saved songs (.btb); presets/demos/ has the demo songs
docs/screenshots/    README screenshots (python testing/readme_shots.py)
native/bb_dsp/       Optional Rust DSP module (PyO3 + maturin)
packaging/linux/     Linux spec, build script (AppImage / .deb), desktop file, icon
snap/                snapcraft.yaml and launcher
testing/             Tests and benchmarks (test_engine, test_presets, bench_engine)
build.ps1            Windows build script
BottleBeats.spec     PyInstaller spec (Windows)
```

## History

Bottle Beats started from a base framework generated with Grok 3 and has been refined by hand since March 2025.
The older pygame-only version (0.2.x) is still available in the git history and in the `v1.0` tag.

## Support

If you enjoy Bottle Beats, you can support its development with a donation:
[paypal.me/dnbstartrek](https://www.paypal.com/paypalme/dnbstartrek) (also linked in the app's **About** tab).

## License

Released under the [MIT License](LICENSE).

---

### Español

**Bottle Beats mini** es un DAW / groovebox retro de código abierto hecho en Python con pygame y sounddevice:
secuenciadores de batería (808, 909, C64), dos sintetizadores, Drum Synth sin samples, tracker, mixer, efectos, LFOs,
modo canción y un mini juego. La interfaz está en inglés y español (se elige en **Options**).
En [Releases](https://github.com/deenbee/BottleBeats/releases) están el `.zip` para Windows (descomprimilo y ejecutá
`BottleBeats.exe`) y para Linux el AppImage, el `.deb` y el snap. Para correrlo desde el código:
`pip install -r requirements.txt` y `python main.py`.
Trae dos canciones demo en `presets/demos/` (techno y drum and bass, 32 compases cada una): abrilas con **Load**.

**Novedades de la 2.0:** pestaña Drum Synth (kick, snare y hats sintéticos, sin samples), motor de audio
más rápido (reverb y ecos, módulo opcional en Rust), solo para los synths en el mixer, vúmetro estéreo en el fader master (rojo = clip), 9 skins, 3 estilos de knobs
y 3 de faders, interfaz en inglés y español, zoom nítido de 1x / 1.25x / 1.5x, LFOs y envolventes rediseñados,
nuevo juego de botellas, presets más seguros (los viejos cargan y suenan), arranque de 2 s en Windows y paquetes
para Linux (AppImage, .deb y snap). Todo se configura en **Options** y se guarda.
Si querés apoyar el proyecto: [paypal.me/dnbstartrek](https://www.paypal.com/paypalme/dnbstartrek).

Licencia MIT · © Danubio Rodriguez
