# -*- coding: utf-8 -*-
"""Interface language (English / Español).

English is the base text in the code; tr("Text") returns the translation for
the current language. The DOS font draws glyphs by their cp437 code, so tr()
also converts accented letters for it; use tr_u() for system fonts (Arial).
The choice is stored in config/settings.json ("lang").
"""

LANGS = ("en", "es")
LANG = "en"

ES = {
    # Pestañas y botones generales
    "About": "Acerca de", "Options": "Opciones", "Mixer": "Mezclador", "FXs": "Efectos",
    "Samples": "Muestras", "Song": "Canción", "Game": "Juego", "Sequencer 1": "Secuenciador 1",
    "Sequencer 2": "Secuenciador 2", "Load": "Cargar", "Save": "Guardar", "Bank": "Banco",
    "Song position": "Posición", "Total": "Total", "Pattern": "Patrón", "Copy": "Copiar",
    "Paste": "Pegar", "Read": "Leer", "Write": "Grabar", "Song mode": "Modo canción",
    "Confirm close?": "¿Cerrar la app?", "Yes": "Sí", "No": "No",
    # Settings
    "Audio Settings - Select Sound Card and Buffer": "Audio - Placa de sonido y buffer",
    "Select output audio card": "Salida de audio", "Output": "Salida", "Latency": "Latencia",
    "Full screen": "Pantalla completa", "Max active sounds": "Sonidos activos máx",
    "Skin color": "Color de skin", "Language": "Idioma", "Knob style": "Estilo de knobs", "Fader style": "Estilo de faders", "Window zoom": "Zoom de ventana", "No audio device": "Sin dispositivo de audio",
    # Mezclador / efectos
    "Channels levels": "Niveles de canales", "Master volume": "Volumen master", "Channel": "Canal",
    "Reverb fx": "Reverb",
    # Synth
    "Waveform": "Forma de onda", "Notes": "Notas", "Random": "Aleatorio",
    # LFO / envelope
    "LFO Envelope": "Envelope LFO", "Smooth": "Suave", "Value": "Valor", "Targets": "Destinos",
    # About
    "Version": "Versión", "Last update": "Última actualización", "Developer": "Desarrollador",
    "Special thanks to": "Agradecimientos", "Donate with PayPal": "Donar con PayPal", "Support the project": "Apoyá el proyecto",
    # Drum Synth
    "Drum Synth - no samples": "Drum Synth - sin samples", "Send": "Enviar", "Remove": "Quitar",
    "synthetic": "sintético", "bank sample": "sample del banco", "Synth channels": "Canales sintéticos",
    "none": "ninguno", "Pitch": "Tono", "End": "Final", "Sweep": "Barrido", "Decay": "Caída",
    "Level": "Nivel", "Tone": "Tono", "Body": "Cuerpo", "Noise": "Ruido", "Tune": "Afinar",
    "Bright": "Brillo", "Kick": "Kick", "Snare": "Snare", "Hats": "Hats",
    # Juego
    "Score": "Puntos", "Best": "Récord", "Lives": "Vidas", "Level ": "Nivel ",
    "Game over - click to restart": "Fin del juego - clic para reiniciar",
    "Press Play: bottles fall to the beat": "Dale Play: las botellas caen al ritmo",
    "Drag or A/D to move - hold click or W to shoot": "Arrastrá o A/D para mover - mantené clic o W para disparar",
}

TABLES = {"es": ES}


def set_lang(lang):
    global LANG
    LANG = lang if lang in LANGS else "en"
    return LANG


def tr_u(text):
    """Translation as normal unicode (for system fonts). Keeps surrounding spaces and a final ':'."""
    table = TABLES.get(LANG)
    if not table:
        return text
    if text in table:
        return table[text]
    core = text.strip()
    colon = core.endswith(":")
    key = core.rstrip(":").strip()
    if key not in table:
        return text
    start = text.index(core)
    return text[:start] + table[key] + (":" if colon else "") + text[start + len(core):]


def dos(text):
    """Unicode -> glyph positions of the cp437 DOS font."""
    if text.isascii():
        return text
    out = []
    for b in text.encode("cp437", "replace"):
        # The font keeps cp437 glyphs 0x80-0x9F at their cp1252 code points (é = 0x82 -> U+201A)
        if 0x80 <= b <= 0x9F and b not in _CP1252_HOLES:
            out.append(bytes([b]).decode("cp1252"))
        else:
            out.append(chr(b))
    return "".join(out)


_CP1252_HOLES = (0x81, 0x8D, 0x8F, 0x90, 0x9D)


def tr(text):
    """Translation ready for the DOS font."""
    return dos(tr_u(text))
