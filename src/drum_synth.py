"""Drum Synth: kick, snare and hats made only from oscillators and noise (no samples).

The rendered sound can be previewed and sent to a Sequencer 1 channel; the
assignment is re-applied after bank changes and saved inside the song preset.
"""
import copy
import numpy as np
from src import faders
from src.i18n import tr
from scipy.signal import butter, lfilter

FS = 44100

# ── Parameters: key, label, min, max ────────────────────────────────
PARAMS = {
    "kick": [("f_start", "Pitch", 50.0, 400.0), ("f_end", "End", 25.0, 120.0), ("p_decay", "Sweep", 0.005, 0.2),
             ("a_decay", "Decay", 0.04, 1.2), ("click", "Click", 0.0, 1.0), ("drive", "Drive", 0.0, 1.0),
             ("level", "Level", 0.0, 1.0)],
    "snare": [("tone", "Tone", 100.0, 400.0), ("t_decay", "Body", 0.02, 0.4), ("n_cut", "Color", 800.0, 9000.0),
              ("n_decay", "Snap", 0.03, 0.5), ("snappy", "Noise", 0.0, 1.0), ("drive", "Drive", 0.0, 1.0),
              ("level", "Level", 0.0, 1.0)],
    "hats": [("tune", "Tune", 0.5, 2.0), ("decay", "Decay", 0.01, 0.8), ("cut", "Bright", 3000.0, 12000.0),
             ("metal", "Metal", 0.0, 1.0), ("drive", "Drive", 0.0, 1.0), ("level", "Level", 0.0, 1.0)],
}

PRESETS = {
    "kick": [
        ("808 Long",  dict(f_start=120, f_end=45, p_decay=0.06, a_decay=0.60, click=0.10, drive=0.10, level=0.9)),
        ("909 Punch", dict(f_start=300, f_end=55, p_decay=0.03, a_decay=0.25, click=0.60, drive=0.35, level=0.9)),
        ("Tight",     dict(f_start=200, f_end=60, p_decay=0.015, a_decay=0.12, click=0.40, drive=0.20, level=0.9)),
        ("Boom",      dict(f_start=90, f_end=38, p_decay=0.10, a_decay=1.00, click=0.00, drive=0.50, level=0.9)),
        ("Techno",    dict(f_start=220, f_end=50, p_decay=0.04, a_decay=0.35, click=0.30, drive=0.65, level=0.85)),
    ],
    "snare": [
        ("808",   dict(tone=180, t_decay=0.12, n_cut=3000, n_decay=0.15, snappy=0.55, drive=0.10, level=0.85)),
        ("909",   dict(tone=220, t_decay=0.08, n_cut=5000, n_decay=0.20, snappy=0.70, drive=0.20, level=0.85)),
        ("Tight", dict(tone=260, t_decay=0.05, n_cut=6000, n_decay=0.08, snappy=0.60, drive=0.15, level=0.85)),
        ("Noise", dict(tone=200, t_decay=0.03, n_cut=4000, n_decay=0.30, snappy=0.95, drive=0.00, level=0.8)),
        ("Lo-fi", dict(tone=160, t_decay=0.15, n_cut=1800, n_decay=0.20, snappy=0.50, drive=0.60, level=0.8)),
    ],
    "hats": [
        ("Closed", dict(tune=1.0, decay=0.05, cut=8000, metal=0.6, drive=0.0, level=0.7)),
        ("Open",   dict(tune=1.0, decay=0.45, cut=7500, metal=0.6, drive=0.0, level=0.65)),
        ("Tick",   dict(tune=1.3, decay=0.02, cut=11000, metal=0.2, drive=0.0, level=0.7)),
        ("Metal",  dict(tune=0.8, decay=0.25, cut=6000, metal=1.0, drive=0.3, level=0.6)),
        ("Noise",  dict(tune=1.0, decay=0.12, cut=9000, metal=0.0, drive=0.0, level=0.7)),
    ],
}

VOICES = ("kick", "snare", "hats")
HAT_RATIOS = (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)   # osciladores cuadrados estilo 808


# ── Synthesis ───────────────────────────────────────────────────────
def _drive(x, amount):
    if amount <= 0:
        return x
    g = 1.0 + amount * 8.0
    return np.tanh(x * g) / np.tanh(g)


def _env(n, decay):
    return np.exp(-np.arange(n) / (FS * max(decay, 1e-4)))


def _highpass(x, cutoff, order=2):
    b, a = butter(order, min(cutoff, FS * 0.45) / (FS / 2), btype="high")
    return lfilter(b, a, x)


def _fade_out(x, ms=3):
    n = min(len(x), int(FS * ms / 1000))
    if n:
        x[-n:] *= np.linspace(1, 0, n)
    return x


def render_kick(p, rng):
    n = int(FS * min(2.0, p["a_decay"] * 7 + 0.02))
    t = np.arange(n) / FS
    freq = p["f_end"] + (p["f_start"] - p["f_end"]) * np.exp(-t / p["p_decay"])
    body = np.sin(2 * np.pi * np.cumsum(freq) / FS) * _env(n, p["a_decay"])
    click = _highpass(rng.standard_normal(n), 2000) * _env(n, 0.004) * p["click"] * 0.6
    return _drive(body + click, p["drive"])


def render_snare(p, rng):
    n = int(FS * min(1.5, max(p["t_decay"], p["n_decay"]) * 7 + 0.02))
    t = np.arange(n) / FS
    tone = (np.sin(2 * np.pi * p["tone"] * t) + 0.5 * np.sin(2 * np.pi * p["tone"] * 1.62 * t)) / 1.5
    tone *= _env(n, p["t_decay"])
    noise = _highpass(rng.standard_normal(n), p["n_cut"]) * _env(n, p["n_decay"])
    noise /= max(np.abs(noise).max(), 1e-9)
    mix = (1 - p["snappy"]) * tone + p["snappy"] * noise
    return _drive(mix, p["drive"])


def render_hats(p, rng):
    n = int(FS * min(2.0, p["decay"] * 8 + 0.02))
    t = np.arange(n) / FS
    metal = sum(np.sign(np.sin(2 * np.pi * f * p["tune"] * t + k)) for k, f in enumerate(HAT_RATIOS)) / len(HAT_RATIOS)
    src = p["metal"] * metal + (1 - p["metal"]) * rng.standard_normal(n) * 0.5
    out = _highpass(src, p["cut"], order=4) * _env(n, p["decay"])
    out /= max(np.abs(out).max(), 1e-9)
    return _drive(out, p["drive"])


RENDER = {"kick": render_kick, "snare": render_snare, "hats": render_hats}


def render(voice, params, seed=7):
    """Mono float64 buffer, peak = level. Same params + seed -> same sound."""
    rng = np.random.default_rng(seed)
    out = RENDER[voice](params, rng)
    peak = np.abs(out).max()
    if peak > 0:
        out = out / peak * params.get("level", 0.8)
    return _fade_out(out)


# ── State ──────────────────────────────────────────────────────────
class DrumSynth:
    def __init__(self):
        self.voice = "kick"
        self.preset_idx = {v: 0 for v in VOICES}
        self.params = {v: dict(PRESETS[v][0][1]) for v in VOICES}
        self.channel = 0                 # canal del Sequencer 1 al que se envía
        self.assignments = {}            # {canal: {"voice": v, "params": {...}}}
        self.dragging = None             # índice del slider arrastrado
        self.cache = None                # (voice, params tuple, buffer)

    def current(self):
        key = (self.voice, tuple(sorted(self.params[self.voice].items())))
        if not self.cache or self.cache[0] != key:
            self.cache = (key, render(self.voice, self.params[self.voice]))
        return self.cache[1]

    def load_preset(self, voice, idx):
        idx %= len(PRESETS[voice])
        self.preset_idx[voice] = idx
        self.params[voice] = dict(PRESETS[voice][idx][1])

    # Asignación a canales del secuenciador
    def apply_assignments(self, Sound):
        for ch, a in self.assignments.items():
            if 0 <= ch < len(Sound.audio):
                Sound.audio[ch] = render(a["voice"], a["params"])
        Sound.clear_render_cache()

    def assign(self, Sound):
        self.assignments[self.channel] = {"voice": self.voice, "params": dict(self.params[self.voice])}
        self.apply_assignments(Sound)

    def unassign(self, Sound):
        if self.channel in self.assignments:
            del self.assignments[self.channel]
            Sound.load_samples_banks(Sound.bank)     # vuelve el sample original (y re-aplica el resto)

    # Presets de canción
    def to_data(self):
        return {"voice": self.voice, "params": copy.deepcopy(self.params), "preset_idx": dict(self.preset_idx),
                "channel": self.channel, "assign": {str(k): v for k, v in self.assignments.items()}}

    def from_data(self, data, Sound):
        old = set(self.assignments)
        self.assignments = {}
        if isinstance(data, dict):
            if data.get("voice") in VOICES:
                self.voice = data["voice"]
            for v in VOICES:
                saved = (data.get("params") or {}).get(v)
                if isinstance(saved, dict):
                    self.params[v].update({k: float(x) for k, x in saved.items() if k in self.params[v]})
                if isinstance((data.get("preset_idx") or {}).get(v), int):
                    self.preset_idx[v] = data["preset_idx"][v] % len(PRESETS[v])
            self.channel = int(data.get("channel", 0)) % 24
            for k, a in (data.get("assign") or {}).items():
                if isinstance(a, dict) and a.get("voice") in VOICES and isinstance(a.get("params"), dict):
                    params = dict(PRESETS[a["voice"]][0][1]); params.update(a["params"])
                    self.assignments[int(k)] = {"voice": a["voice"], "params": params}
        if old - set(self.assignments):
            Sound.load_samples_banks(Sound.bank)      # restaura samples de canales que ya no son sintéticos
        else:
            self.apply_assignments(Sound)


DRUMS = DrumSynth()


# ── UI ─────────────────────────────────────────────────────────────
X0, Y0 = 135, 8
VOICE_BTNS = [(v, (X0 + i * 78, Y0 + 26, 72, 22)) for i, v in enumerate(VOICES)]
PRESET_PREV = (X0, Y0 + 58, 20, 20)
PRESET_NEXT = (X0 + 150, Y0 + 58, 20, 20)
SLIDER_Y, SLIDER_H, SLIDER_W, SLIDER_DX = Y0 + 112, 140, 16, 52
WAVE_RECT = (X0, Y0 + 300, 372, 70)
BTN_PREVIEW = (X0, Y0 + 384, 80, 24)
CH_PREV = (X0 + 150, Y0 + 386, 20, 20)
CH_NEXT = (X0 + 205, Y0 + 386, 20, 20)
BTN_ASSIGN = (X0 + 235, Y0 + 384, 64, 24)
BTN_UNASSIGN = (X0 + 305, Y0 + 384, 67, 24)
VOICE_COLORS = {"kick": (255, 80, 60), "snare": (80, 170, 255), "hats": (255, 210, 0)}


def _slider_rect(i):
    return (X0 + 10 + i * SLIDER_DX, SLIDER_Y, SLIDER_W, SLIDER_H)


def _in(rect, pos):
    x, y, w, h = rect
    return x <= pos[0] < x + w and y <= pos[1] < y + h


def _fmt(v, lo, hi):
    if hi >= 100:
        return f"{v:.0f}"
    if hi <= 0.5:
        return f"{v * 1000:.0f}ms"
    return f"{v:.2f}"


def draw_drum_synth(Pestania, screen, pygame, font, font_bold, Color):
    if not getattr(Pestania, "drums", False) or Pestania.confirm_close:
        return
    d = DRUMS
    col = VOICE_COLORS[d.voice]
    pygame.draw.rect(screen, (20, 20, 20), (X0 - 8, 2, 388, 470))
    screen.blit(font_bold.render(tr("Drum Synth - no samples"), True, (255, 255, 255)), (X0, Y0))

    for v, r in VOICE_BTNS:
        on = v == d.voice
        pygame.draw.rect(screen, VOICE_COLORS[v] if on else (55, 55, 55), r)
        screen.blit(font_bold.render(tr(v.capitalize()), True, (0, 0, 0) if on else (220, 220, 220)), (r[0] + 10, r[1] + 5))

    # Preset
    for r, txt in ((PRESET_PREV, "<"), (PRESET_NEXT, ">")):
        pygame.draw.rect(screen, (200, 0, 0), r)
        screen.blit(font_bold.render(txt, True, (255, 255, 255)), (r[0] + 6, r[1] + 4))
    name = PRESETS[d.voice][d.preset_idx[d.voice]][0]
    modified = d.params[d.voice] != PRESETS[d.voice][d.preset_idx[d.voice]][1]
    screen.blit(font.render(f"Preset: {name}{' *' if modified else ''}", True, (255, 255, 255)), (X0 + 28, Y0 + 62))

    # Sliders
    for i, (key, label, lo, hi) in enumerate(PARAMS[d.voice]):
        x, y, w, h = _slider_rect(i)
        val = d.params[d.voice][key]
        frac = (val - lo) / (hi - lo)
        # Same fader style as the rest of the app (Settings: Classic / Slim / Pill)
        _trk = faders.fader_track(screen, Color.g, (x + w // 2 - 2, y, 4, h))
        cap_y = y + h - int(frac * h)
        cap_col = (255, 255, 255) if faders.STYLE == 0 else col
        faders.fader_cap(screen, cap_col, (x - 3, cap_y - 4, w + 6, 8), _trk)
        if d.dragging == i:
            pygame.draw.rect(screen, (90, 90, 90), (x - 5, y - 5, w + 10, h + 10), 1)
        screen.blit(font.render(_fmt(val, lo, hi), True, (230, 230, 230)), (x - 6, y - 16))
        screen.blit(font.render(tr(label), True, (200, 200, 200)), (x - 6, y + h + 6))

    # Forma de onda
    buf = d.current()
    wx, wy, ww, wh = WAVE_RECT
    pygame.draw.rect(screen, (8, 8, 8), WAVE_RECT)
    mid = wy + wh // 2
    step = max(1, len(buf) // ww)
    for i in range(min(ww, len(buf) // step)):
        seg = buf[i * step:(i + 1) * step]
        top, bot = mid - seg.max() * (wh / 2 - 2), mid - seg.min() * (wh / 2 - 2)
        pygame.draw.line(screen, col, (wx + i, top), (wx + i, bot))
    pygame.draw.rect(screen, (70, 70, 70), WAVE_RECT, 1)
    screen.blit(font.render(f"{len(buf) / FS * 1000:.0f} ms", True, (150, 150, 150)), (wx + ww - 50, wy + 4))

    # Botones
    pygame.draw.rect(screen, (0, 150, 60), BTN_PREVIEW)
    screen.blit(font_bold.render("Preview", True, (255, 255, 255)), (BTN_PREVIEW[0] + 12, BTN_PREVIEW[1] + 6))
    screen.blit(font.render(tr("Channel"), True, (255, 255, 255)), (X0 + 98, Y0 + 391))
    for r, txt in ((CH_PREV, "<"), (CH_NEXT, ">")):
        pygame.draw.rect(screen, (200, 0, 0), r)
        screen.blit(font_bold.render(txt, True, (255, 255, 255)), (r[0] + 6, r[1] + 4))
    screen.blit(font_bold.render(f"{d.channel + 1:2d}", True, (255, 255, 255)), (X0 + 180, Y0 + 390))
    pygame.draw.rect(screen, (200, 120, 0), BTN_ASSIGN)
    screen.blit(font_bold.render(tr("Send"), True, (0, 0, 0)), (BTN_ASSIGN[0] + 10, BTN_ASSIGN[1] + 6))
    pygame.draw.rect(screen, (70, 70, 70), BTN_UNASSIGN)
    screen.blit(font_bold.render(tr("Remove"), True, (255, 255, 255)), (BTN_UNASSIGN[0] + 10, BTN_UNASSIGN[1] + 6))

    a = d.assignments.get(d.channel)
    info = (f"{tr('Channel')} {d.channel + 1}: {a['voice']} {tr('synthetic')}" if a
            else f"{tr('Channel')} {d.channel + 1}: {tr('bank sample')}")
    screen.blit(font.render(info, True, (200, 200, 200)), (X0, Y0 + 418))
    used = ", ".join(str(c + 1) for c in sorted(d.assignments)) or tr("none")
    screen.blit(font.render(f"{tr('Synth channels')}: {used}", True, (150, 150, 150)), (X0, Y0 + 436))


def _set_from_y(i, y):
    key, _label, lo, hi = PARAMS[DRUMS.voice][i]
    _x, sy, _w, sh = _slider_rect(i)
    frac = min(1.0, max(0.0, (sy + sh - y) / sh))
    DRUMS.params[DRUMS.voice][key] = lo + frac * (hi - lo)


def preview():
    from config.variables import Sound, Seq
    if not Seq.playing and (Sound.stream is None or not Sound.stream.active):
        from src.handle import restart_audio_stream
        restart_audio_stream()
    buf = DRUMS.current()
    with Sound.active_sounds_lock:
        Sound.active_sounds.append((np.column_stack((buf, buf)), FS, 0))


def handle_drum_synth(event, Pestania, pygame):
    if not getattr(Pestania, "drums", False) or Pestania.confirm_close:
        return
    from config.variables import Sound
    d = DRUMS
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        pos = event.pos
        for v, r in VOICE_BTNS:
            if _in(r, pos):
                d.voice = v
                preview()
        if _in(PRESET_PREV, pos) or _in(PRESET_NEXT, pos):
            d.load_preset(d.voice, d.preset_idx[d.voice] + (1 if _in(PRESET_NEXT, pos) else -1))
            preview()
        for i in range(len(PARAMS[d.voice])):
            x, y, w, h = _slider_rect(i)
            if _in((x - 6, y - 4, w + 12, h + 8), pos):
                d.dragging = i
                _set_from_y(i, pos[1])
        if _in(BTN_PREVIEW, pos) or _in(WAVE_RECT, pos):
            preview()
        if _in(CH_PREV, pos):
            d.channel = (d.channel - 1) % 24
        if _in(CH_NEXT, pos):
            d.channel = (d.channel + 1) % 24
        if _in(BTN_ASSIGN, pos):
            d.assign(Sound)
            preview()
        if _in(BTN_UNASSIGN, pos):
            d.unassign(Sound)
    elif event.type == pygame.MOUSEMOTION and d.dragging is not None:
        _set_from_y(d.dragging, event.pos[1])
    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and d.dragging is not None:
        d.dragging = None
        preview()
