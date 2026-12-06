<p align="center">
  <img src="assets/images/bottlebeats.png" alt="Bottle Beats mini" width="160">
</p>

<h1 align="center">Bottle Beats mini</h1>

<p align="center">
  A small, retro-styled, open-source DAW / groovebox written in Python with <b>pygame</b> and <b>sounddevice</b>.<br>
  <b>Version 0.6.5 Beta</b> · last update 15 Nov 2025
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats/releases"><b>⬇ Download for Windows</b></a> ·
  <a href="https://youtu.be/nzzMgx3Zxr0">Video demo</a> ·
  <a href="https://www.youtube.com/watch?v=1f0ve1DYgCw&t=635s">Video demo 2</a>
</p>

---

## Features

| Tab | What it does |
| --- | --- |
| **Sequencer 1** | Step drum sequencer with per-step volume, pan and tone. |
| **Sequencer 2** | Second sequencer ("bottle" style) for extra patterns and sample lanes. |
| **Synth / Synth 2** | Two synthesizers (square, saw, noise…) with ADSR envelope, cutoff filter, delay and chorus. |
| **Tracker** | Tracker-style editor with its own sample set (8-bit sounds). |
| **Mixer** | Per-channel volume / pan mixing. |
| **FXs** | Master effects: filter, reverb and bitcrusher. |
| **LFOs** | LFOs and LFO envelopes that can modulate synth parameters. |
| **Song** | Chain patterns into a full song arrangement. |
| **Samples** | Sample manager: pick which samples go into each lane. |
| **Options** | Audio output device, buffer size / latency and color skins. |
| **Game** | A tiny hidden mini-game 🍾 |

- Three built-in drum banks: **TR-808**, **TR-909** and **C64**, plus custom and tracker samples.
- Copy / paste of patterns, write mode, multiple patterns per song.
- Songs are saved as compressed `.btb` files (also loads older `.json` presets).
- **Space** starts / stops playback.

## Download & run (Windows)

1. Download `BottleBeats-mini-<version>-windows.zip` from the [Releases](https://github.com/deenbee/BottleBeats/releases) page.
2. Unzip it anywhere.
3. Run `BottleBeats.exe`.

> Keep `BottleBeats.exe` next to the `assets`, `config` and `presets` folders — the app loads samples and images from there.
> Windows SmartScreen may warn because the exe is not signed: click *More info → Run anyway*.

If you hear nothing, open **Options** and pick another output device / bigger buffer. The choice is saved in `config/audio.json` when you close the app.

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

## Build the Windows executable

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

The script creates a `.venv`, installs the dependencies and PyInstaller, builds `dist/BottleBeats.exe` from `BottleBeats.spec` and packs a portable zip in `release/`.

## Project layout

```
main.py              Entry point / main loop
config/              Global objects (variables.py), fonts, saved settings
src/                 Engine, synths, sequencers, tracker, mixer, UI, file I/O
assets/              Font, icon, images and sample banks (808 / 909 / C64 / custom / tracker)
presets/             Your saved songs (.btb)
testing/             Benchmarks
build.ps1            Windows build script
BottleBeats.spec     PyInstaller spec
```

## History

Bottle Beats started from a base framework generated with Grok 3 and has been refined by hand since March 2025.
The older pygame-only version (0.2.x) is still available in the git history and in the `v1.0` tag.

## License

Released under the [MIT License](LICENSE).

---

### Español

**Bottle Beats mini** es un DAW / groovebox retro de código abierto hecho en Python con pygame y sounddevice:
secuenciadores de batería (808, 909, C64), dos sintetizadores, tracker, mixer, efectos, LFOs y modo canción.
Descargá el `.zip` desde [Releases](https://github.com/deenbee/BottleBeats/releases), descomprimilo y ejecutá `BottleBeats.exe`
(dejalo junto a las carpetas `assets`, `config` y `presets`). Para correrlo desde el código: `pip install -r requirements.txt` y `python main.py`.

Licencia MIT · © Danubio Rodriguez
