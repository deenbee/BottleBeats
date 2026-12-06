import json


def _default_output_device():
    try:
        import sounddevice as sd
        idx = sd.default.device[1]
        if idx is None or idx < 0:
            idx = sd.query_devices(kind="output")["index"]
        return int(idx)
    except Exception:
        return 0

def load_audio_settings():
    m_file = f"config/audio.json"
    try:
        with open(m_file, "r") as f:
            audio_data = json.load(f)
            value = audio_data["Output"]

            return value
    
    except FileNotFoundError:
        print("Audio device file not found, using system default output")
        return _default_output_device()
    
    except Exception as e:
        print("Error audio")

        return 0

def load_audio_lattency():
    m_file = f"config/audio.json"
    try:
        with open(m_file, "r") as f:
            audio_data = json.load(f)
            value = audio_data["Latency"]
            print("Latencia cargado con exito ", value)
            return value
    
    except FileNotFoundError:
        print("Audio latency file not found")
        return 0.05
    
    except Exception as e:
        print("Error audio latency")

        return 0.05

def load_audio_buffer():
    m_file = f"config/audio.json"
    try:
        with open(m_file, "r") as f:
            audio_data = json.load(f)
            value = audio_data["Buffer"]
            print("Buffer cargado con exito ", value)
            return value
    
    except FileNotFoundError:
        print("Audio buffer file not found")
        return 512
    
    except Exception as e:
        print("Error audio buffer")

        return 512


def save_audio(default_value, buffer, latency):
    audio_data = {
        "Output": default_value,
        "Buffer": buffer,
        "Latency": latency
    }
    m_file = f"config/audio.json"
    with open(m_file, "w") as f:
        json.dump(audio_data, f)
        print("Default audio device saved")
