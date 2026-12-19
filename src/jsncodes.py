import json
import os
import copy
import tkinter as tk
from tkinter import filedialog
from functools import partial
import time



def make_serializable_lfo_envelope(lfo_env, index):
    """Serializa un LFOEnvelope"""
    from config.variables import Synth, Synth_2, Bottle_SQ2, Seq, Samples
    
    # Mapeo de objetos a IDs
    OBJ_MAP = {
        id(Synth): 'Synth',
        id(Synth_2): 'Synth_2',
        id(Bottle_SQ2): 'Bottle_SQ2',
        id(Seq): 'Seq',
        id(Samples): 'Samples'
    }
    
    serialized_targets = []
    for target_tuple in lfo_env.targets:
        if len(target_tuple) >= 4:
            target_obj, channel_idx, min_val, max_val = target_tuple
            
            # Identificar el objeto
            obj_id = OBJ_MAP.get(id(target_obj))
            
            if obj_id:
                serialized_targets.append({
                    "object_id": obj_id,
                    "channel_idx": channel_idx,
                    "min_val": min_val,
                    "max_val": max_val
                })
            else:
                print(f"⚠️ LFOEnvelope: Objeto no reconocido en target")
    
    return {
        "index": index,
        "points": lfo_env.points,  # ✅ Guardar los puntos de la curva
        "active": lfo_env.active,
        "loop": lfo_env.loop,
        "step_reset": lfo_env.step_reset,
        "speed": lfo_env.speed,
        "progress": lfo_env.progress,
        "smooth": getattr(lfo_env, "smooth", False),
        "targets": serialized_targets
    }

def reconstruct_lfo_envelope_target(target_data):
    """Reconstruye un target de LFOEnvelope"""
    from config.variables import Synth, Synth_2, Bottle_SQ2, Seq, Samples
    
    if not isinstance(target_data, dict):
        return None
    
    OBJ_MAP = {
        'Synth': Synth,
        'Synth_2': Synth_2,
        'Bottle_SQ2': Bottle_SQ2,
        'Seq': Seq,
        'Samples': Samples
    }
    
    obj_id = target_data.get("object_id")
    channel_idx = target_data.get("channel_idx")
    min_val = target_data.get("min_val", 0.0)
    max_val = target_data.get("max_val", 1.0)
    
    if obj_id in OBJ_MAP:
        target_obj = OBJ_MAP[obj_id]
        return (target_obj, channel_idx, min_val, max_val)
    
    print(f"⚠️ LFOEnvelope: Objeto no encontrado: {obj_id}")
    return None


def make_serializable(lfo, index):
    from config.variables import Synth, Synth_2, Bottle_SQ2
    
    # Crear mapeo de objetos a IDs
    SYNTH_MAP = {
        id(Synth): 'Synth',
        id(Synth_2): 'Synth_2',
        id(Bottle_SQ2): 'Bottle_SQ2'
    }
    
    def target_to_id(target_item):
        # ... código de extracción de target, min_val, max_val igual ...
        
        if isinstance(target_item, (tuple, list)):
            if len(target_item) >= 1:
                target = target_item[0]
                min_val = target_item[1] if len(target_item) > 1 else 0.0
                max_val = target_item[2] if len(target_item) > 2 else 1.0
            else:
                return None
        else:
            target = target_item
            min_val = 0.0
            max_val = 1.0
        
        # Manejar functools.partial
        if isinstance(target, partial):
            func = target.func
            args = target.args
            kwargs = target.keywords
            
            if hasattr(func, '__self__') and hasattr(func, '__func__'):
                obj = func.__self__
                base_func = func.__func__
                
                obj_class = obj.__class__.__name__
                func_name = base_func.__name__
                
                # ✅ Usar mapeo por ID
                obj_id = SYNTH_MAP.get(id(obj))
                
                if not obj_id:
                    print(f"⚠️ Objeto no reconocido: {obj_class}")
                    return None
                
                return {
                    "type": "partial_method",
                    "class": obj_class,
                    "method": func_name,
                    "instance_id": obj_id,
                    "args": list(args),
                    "kwargs": kwargs,
                    "min": min_val,
                    "max": max_val
                }
        
        # Método normal bound
        if callable(target) and hasattr(target, '__self__') and hasattr(target, '__func__'):
            obj = target.__self__
            func = target.__func__
            
            obj_class = obj.__class__.__name__
            func_name = func.__name__
            
            # ✅ Usar mapeo por ID
            obj_id = SYNTH_MAP.get(id(obj))
            
            if not obj_id:
                print(f"⚠️ Objeto no reconocido: {obj_class}")
                return None
            
            return {
                "type": "method",
                "class": obj_class,
                "method": func_name,
                "instance_id": obj_id,
                "min": min_val,
                "max": max_val
            }
        
        print(f"⚠️ No se puede serializar: {target}")
        return None
    
    # Serializar targets
    serialized_targets = []
    for t in lfo.targets:
        serialized = target_to_id(t)
        if serialized:
            serialized_targets.append(serialized)
    
    # Serializar pattern_targets
    pattern_targets_list = []
    for i in range(32):
        targets = lfo.pattern_targets.get(i, [])
        serialized = []
        for t in targets:
            s = target_to_id(t)
            if s:
                serialized.append(s)
        pattern_targets_list.append(serialized)
    
    return {
        "index": index,
        "waveform": lfo.waveform,
        "depth": lfo.depth,
        "rate": lfo.rate,
        "center_depth": lfo.center_depth,
        "enabled": lfo.enabled,
        "targets": serialized_targets,
        "targets_ranges": lfo.targets_ranges,
        "pattern_targets": pattern_targets_list
    }

def reconstruct_target(target_data):
    if isinstance(target_data, str):
        print(f"⚠️ Target es string (preset viejo)")
        return None
    
    if not isinstance(target_data, dict):
        return target_data
    
    target_type = target_data.get("type")
    
    if target_type in ("method", "partial_method"):
        try:
            from config.variables import Synth, Synth_2, Samples, Seq, Bottle_SQ2
            
            instance_map = {
                'Synth': Synth,
                'Synth_2': Synth_2,
                'Samples': Samples,
                'Seq': Seq,
                'Bottle_SQ2': Bottle_SQ2
            }
            
            instance_id = target_data.get("instance_id")
            method_name = target_data.get("method")
            min_val = target_data.get("min", 0.0)
            max_val = target_data.get("max", 1.0)
            
            if not instance_id or not method_name:
                print(f"⚠️ Faltan datos: instance_id={instance_id}, method={method_name}")
                return None
            
            if instance_id in instance_map:
                obj = instance_map[instance_id]
                if hasattr(obj, method_name):
                    method = getattr(obj, method_name)
                    
                    # Si era un partial, reconstruirlo
                    if target_type == "partial_method":
                        args = target_data.get("args", [])
                        kwargs = target_data.get("kwargs", {})
                        method = partial(method, *args, **kwargs)
                        print(f"✅ Partial reconstruido: {instance_id}.{method_name}{args}")
                    else:
                        print(f"✅ Método reconstruido: {instance_id}.{method_name}")
                    
                    # Retornar en formato tupla si tu add_target espera eso
                    return (method, min_val, max_val)
                else:
                    print(f"⚠️ Método no existe: {instance_id}.{method_name}")
            else:
                print(f"⚠️ Instancia no encontrada: {instance_id}")
            
            return None
            
        except Exception as e:
            print(f"❌ Error reconstruyendo: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    return None

def serialize_synth_targets(targets_storage):
    """Convierte los targets del synth a formato serializable"""
    result = {}
    
    # ✅ Funciona con listas o diccionarios
    if isinstance(targets_storage, list):
        # Es una lista
        for pattern_id in range(len(targets_storage)):
            steps = targets_storage[pattern_id]
            result[pattern_id] = []
            for step_idx, target in enumerate(steps):
                if target is not None:
                    result[pattern_id].append({
                        "step_idx": step_idx,
                        "enabled": True
                    })
                else:
                    result[pattern_id].append(None)
    else:
        # Es un diccionario
        for pattern_id, steps in targets_storage.items():
            result[pattern_id] = []
            for step_idx, target in enumerate(steps):
                if target is not None:
                    result[pattern_id].append({
                        "step_idx": step_idx,
                        "enabled": True
                    })
                else:
                    result[pattern_id].append(None)
    
    return result

def deserialize_all_synth_targets(saved_targets, set_value_func):
    """Reconstruye los targets del synth para TODOS los patterns - VERSIÓN LISTAS"""
    from functools import partial
    
    result = [[None] * 16 for _ in range(32)]
    
    for pattern_id_str, steps in saved_targets.items():
        pattern_id = int(pattern_id_str)
        
        if 0 <= pattern_id < 32:
            for step_data in steps:
                if step_data is not None and isinstance(step_data, dict) and step_data.get("enabled"):
                    step_idx = step_data["step_idx"]
                    if 0 <= step_idx < 16:
                        # ✅ SOLO crear partial con pattern_id
                        # El step_idx se infiere de la posición en el array
                        target_func = partial(set_value_func, step_idx)  # ✅ Ambos args
                        result[pattern_id][step_idx] = target_func
    
    return result

PRESET_VERSION = 2
_PRESET_DEFAULTS = None   # Estado inicial de la app (capture_preset_defaults)

SYNTH_EXTRA_FIELDS = ("delay_mix", "delay_time", "delay_feed_rp", "delay_pan", "chorus_mix",
                      "slider_rel", "drive", "tape_noise", "lofi_mix", "lofi_tone")


def _to_builtin(obj):
    """json default: numpy values/arrays -> python numbers/lists (antes se guardaban como texto)."""
    try:
        import numpy as np
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.generic):
            return obj.item()
    except Exception:
        pass
    if isinstance(obj, (set, tuple)):
        return list(obj)
    return str(obj)


def fx_data(Seq, Sound):
    from src import effects_ as fx
    return {
        "reverb": Seq.reverb, "rvb_input": Seq.rvb_input, "rvb_mix": Seq.rvb_mix,
        "rvb_decay": Seq.rvb_decay, "rvb_filter": Seq.rvb_filter,
        "lofi_on": Sound.lofi_fx, "lofi_drive": fx.drive, "lofi_tape": fx.tape_noise,
        "lofi_mix": fx.lofi_mix, "lofi_tone": fx.lofi_tone,
    }


def _fill_list(target, values):
    """Copia values sobre target (mismo objeto lista), sin cambiar su largo."""
    if not isinstance(values, list):
        return
    for i in range(min(len(target), len(values))):
        target[i] = values[i]


def apply_fx_data(data, Seq, Sound):
    from src import effects_ as fx
    if not isinstance(data, dict):
        return
    for key, target in (("reverb", Seq.reverb), ("rvb_input", Seq.rvb_input), ("rvb_mix", Seq.rvb_mix),
                        ("rvb_decay", Seq.rvb_decay), ("rvb_filter", Seq.rvb_filter),
                        ("lofi_on", Sound.lofi_fx), ("lofi_drive", fx.drive), ("lofi_tape", fx.tape_noise),
                        ("lofi_mix", fx.lofi_mix), ("lofi_tone", fx.lofi_tone)):
        _fill_list(target, data.get(key))


def synth_extra_data(S):
    return {name: getattr(S, name) for name in SYNTH_EXTRA_FIELDS if hasattr(S, name)}


def apply_synth_extra(S, data):
    if not isinstance(data, dict):
        return
    for name in SYNTH_EXTRA_FIELDS:
        if name in data and isinstance(data[name], (int, float)):
            setattr(S, name, data[name])


def DRUMS_data():
    from src.drum_synth import DRUMS
    return DRUMS.to_data()


def capture_preset_defaults():
    """Guarda el estado inicial: los presets viejos sin alguna clave usan estos valores."""
    global _PRESET_DEFAULTS
    from config.variables import Pestania
    title = getattr(Pestania, "title", "")
    _PRESET_DEFAULTS = json.loads(json.dumps(preset_data_(title), default=_to_builtin))
    Pestania.title = title


def fix_wav_files(saved, default):
    """Lista de samples del preset, del largo actual y con rutas existentes."""
    result = list(default)
    if not isinstance(saved, list):
        return result
    by_name = {}
    for root, _dirs, files in os.walk(os.path.join("assets", "samples")):
        for f in files:
            by_name.setdefault(f.lower(), os.path.join(root, f).replace(os.sep, "/"))
    for i, path in enumerate(saved[:len(result)]):
        if isinstance(path, str):
            if os.path.isfile(path):
                result[i] = path
            elif os.path.basename(path).lower() in by_name:      # p.ej. rutas de versiones viejas
                result[i] = by_name[os.path.basename(path).lower()]
    return result


def fix_step_grid(saved, default, as_int=False, lo=None, hi=None):
    """Per-pattern step values -> [patterns][16] like the default.

    Old presets (2025) stored an extra list per pattern ([[v, v, ...]]); missing patterns or
    steps take the default value; values are clamped to lo..hi."""
    result = copy.deepcopy(default)
    if not isinstance(saved, list):
        return result
    for p, row in enumerate(saved[:len(result)]):
        while isinstance(row, list) and len(row) == 1 and isinstance(row[0], list):
            row = row[0]
        if not isinstance(row, list):
            continue
        for st, v in enumerate(row[:len(result[p])]):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                continue
            if lo is not None:
                v = max(lo, v)
            if hi is not None:
                v = min(hi, v)
            result[p][st] = int(round(v)) if as_int else v
    return result


def read_preset_file(file_path):
    """Lee .btb (BTB1 + zlib) o .json. Lanza ValueError si el archivo no es válido."""
    import zlib
    with open(file_path, "rb") as f:
        raw = f.read()
    try:
        if raw[:4] == b"BTB1":
            data = json.loads(zlib.decompress(raw[4:]).decode("utf-8"))
        else:
            data = json.loads(raw.decode("utf-8"))
    except (zlib.error, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ValueError(f"archivo no valido o corrupto: {e}") from e
    if not isinstance(data, dict) or "Patt.mtx_p" not in data:
        raise ValueError("no es un preset de BottleBeats")
    return data


def write_preset_file(file_path, preset_data):
    """Escritura atómica: si algo falla, el archivo anterior queda intacto."""
    import zlib
    json_data = json.dumps(preset_data, default=_to_builtin).encode("utf-8")
    tmp = file_path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(b"BTB1")
        f.write(zlib.compress(json_data))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, file_path)


def preset_data_(title):
        from config.variables import Color, Seq, Patt, Synth, Synth_2, Samples, Sound, Pestania, Bottle_SQ2
        from config.variables import Track_0, Track_1, Track_2, Track_3, lfo_envs, lfos
        from src.tracker import Tracker
       

        Pestania.title = title
        
        preset_data = {
            "Patt.mtx_p": Patt.mtx_p,
            "Patt.mtx_p2": Patt.mtx_p_2,
            "Patt.mtx_synth": Patt.mtx_synth,
            "Synth_notes": Synth.patt_notes_fq,
            "Synth_cut": Synth.value_cut,
            "Synth_res": Synth.value_res,
            "Synth_wave": Synth.waveform,
            "hpf_val": Synth.hpf_val,
            "Synth_max_steps": Synth.max_steps,
            "attack": Synth.slider_att,
            "decay": Synth.slider_dec,
            "sustain": Synth.slider_sus,
            "chorus_depth": Synth.chorus_depth,
            "chorus_rate": Synth.chorus_rate,
            "synth_gain": Synth.gain,
            "sy_lfo_dl_mix_en": Synth.lfo_dl_mix_enabled,
            "sy_lfo_dl_tim_en": Synth.lfo_dl_time_enabled,
            "sy_lfo_dl_fed_en": Synth.lfo_dl_feed_enabled,
            "sy_lfo_dl_pan_en": Synth.lfo_dl_pan_enabled,
            "sy_lfo_dl_mix_num": Synth.lfo_dl_mix_num,
            "sy_lfo_dl_tim_num": Synth.lfo_dl_time_num,
            "sy_lfo_dl_fed_num": Synth.lfo_dl_feed_num,
            "sy_lfo_dl_pan_num": Synth.lfo_dl_pan_num,
            "sy_lfo_att_num": Synth.lfo_attack_num,
            "sy_lfo_dec_num": Synth.lfo_decay_num,
            "sy_lfo_sus_num": Synth.lfo_sustain_num,
            "sy_lfo_att_en": Synth.lfo_att_enabled,
            "sy_lfo_dec_en": Synth.lfo_dec_enabled,
            "sy_lfo_sus_en": Synth.lfo_sus_enabled,
            "sy_lfo_rate_en": Synth.lfo_ch_rate_enabled,
            "sy_lfo_depth_en": Synth.lfo_ch_depth_enabled,
            "sy_lfo_ch_mix_en": Synth.lfo_ch_mix_enabled,
            "sy_lfo_ch_depth_num": Synth.lfo_ch_depth_num,
            "sy_lfo_ch_rate_num": Synth.lfo_ch_rate_num,
            "sy_lfo_ch_mix_num": Synth.lfo_ch_mix_num,
            "sy_lfo_cut_num": Synth.lfo_cut_num,
            "sy_lfo_res_num": Synth.lfo_res_num,
            "sy_lfo_cut_en": Synth.lfo_cut_enabled,
            "sy_lfo_res_en": Synth.lfo_res_enabled,
            "sy_lfo_lf_drv_en": Synth.lfo_lf_drv_enabled,
            "sy_lfo_lf_tpe_en": Synth.lfo_lf_tpe_enabled,
            "sy_lfo_lf_tone_en": Synth.lfo_lf_tone_enabled,
            "sy_lfo_lf_mix_en": Synth.lfo_lf_mix_enabled,
            "sy_lfo_lf_drive": Synth.lfo_lf_drive,
            "sy_lfo_lf_tape": Synth.lfo_lf_tape,
            "sy_lfo_lf_tone": Synth.lfo_lf_tone,
            "sy_lfo_lf_mix": Synth.lfo_lf_mix,
            "Synth_rand_en": Synth.rand_enabled,
            "Synth_chorus_en": Synth.chorus_enabled,
            "Synth_delay_en": Synth.delay_enabled,
            "Synth_lofi_fx_en": Synth.lofi_fx_enabled,
            "Synth_notes2": Synth_2.patt_notes_fq,
            "Synth_cut2": Synth_2.value_cut,
            "Synth_res2": Synth_2.value_res,
            "Synth_wave2": Synth_2.waveform,
            "hpf_val2": Synth_2.hpf_val,
            "Synth_max_steps2": Synth_2.max_steps,
            "attack2": Synth_2.slider_att,
            "decay2": Synth_2.slider_dec,
            "sustain2": Synth_2.slider_sus,
            "chorus_depth2": Synth_2.chorus_depth,
            "chorus_rate2": Synth_2.chorus_rate,
            "synth_gain2": Synth_2.gain,
            "sy_lfo_dl_mix_en2": Synth_2.lfo_dl_mix_enabled,
            "sy_lfo_dl_tim_en2": Synth_2.lfo_dl_time_enabled,
            "sy_lfo_dl_fed_en2": Synth_2.lfo_dl_feed_enabled,
            "sy_lfo_dl_pan_en2": Synth_2.lfo_dl_pan_enabled,
            "sy_lfo_dl_mix_num2": Synth_2.lfo_dl_mix_num,
            "sy_lfo_dl_tim_num2": Synth_2.lfo_dl_time_num,
            "sy_lfo_dl_fed_num2": Synth_2.lfo_dl_feed_num,
            "sy_lfo_dl_pan_num2": Synth_2.lfo_dl_pan_num,
            "sy_lfo_att_num2": Synth_2.lfo_attack_num,
            "sy_lfo_dec_num2": Synth_2.lfo_decay_num,
            "sy_lfo_sus_num2": Synth_2.lfo_sustain_num,
            "sy_lfo_att_en2": Synth_2.lfo_att_enabled,
            "sy_lfo_dec_en2": Synth_2.lfo_dec_enabled,
            "sy_lfo_sus_en2": Synth_2.lfo_sus_enabled,
            "sy_lfo_rate_en2": Synth_2.lfo_ch_rate_enabled,
            "sy_lfo_depth_en2": Synth_2.lfo_ch_depth_enabled,
            "sy_lfo_ch_mix_en2": Synth_2.lfo_ch_mix_enabled,
            "sy_lfo_ch_depth_num2": Synth_2.lfo_ch_depth_num,
            "sy_lfo_ch_rate_num2": Synth_2.lfo_ch_rate_num,
            "sy_lfo_ch_mix_num2": Synth_2.lfo_ch_mix_num,
            "sy_lfo_cut_num2": Synth_2.lfo_cut_num,
            "sy_lfo_res_num2": Synth_2.lfo_res_num,
            "sy_lfo_cut_en2": Synth_2.lfo_cut_enabled,
            "sy_lfo_res_en2": Synth_2.lfo_res_enabled,
            "sy_lfo_lf_drv_en2": Synth_2.lfo_lf_drv_enabled,
            "sy_lfo_lf_tpe_en2": Synth_2.lfo_lf_tpe_enabled,
            "sy_lfo_lf_tone_en2": Synth_2.lfo_lf_tone_enabled,
            "sy_lfo_lf_mix_en2": Synth_2.lfo_lf_mix_enabled,
            "sy_lfo_lf_drive2": Synth_2.lfo_lf_drive,
            "sy_lfo_lf_tape2": Synth_2.lfo_lf_tape,
            "sy_lfo_lf_tone2": Synth_2.lfo_lf_tone,
            "sy_lfo_lf_mix2": Synth_2.lfo_lf_mix,
            "Synth_2_rand_en": Synth_2.rand_enabled,
            "Synth_2_chorus_en": Synth_2.chorus_enabled,
            "Synth_2_delay_en": Synth_2.delay_enabled,
            "Synth_2_lofi_fx_en": Synth_2.lofi_fx_enabled,
            "Seq.apt": Seq.apt,
            "Seq.tpt": Seq.tpt,
            "SQ2.sq2_note": Bottle_SQ2.sq2_note,
            "SQ2.txt2_note": Bottle_SQ2.txt2_note,
            "Seq.patt_state": Seq.patt_state,
            "Samples.wav_files": Samples.wav_files,
            "Seq.sq1_ch_vols": Seq.sq1_ch_vols,
            "SQ2.sq2_ch_vols": Bottle_SQ2.sq2_ch_vols,
            "Seq.sq1_tones": Seq.sq1_tones,
            "Seq.sq1_pan": Seq.sq1_pan,
            "SQ2.sq2_pan": Bottle_SQ2.sq2_pan,
            "SQ2_rand_enabled": Bottle_SQ2.rand_enabled,
            "SQ2_rand_n": Bottle_SQ2.rand_n,
            "SQ2_rand_2": Bottle_SQ2.rand_n2,
            "SQ2_rand_n3": Bottle_SQ2.rand_n3,
            "SQ2_rand_n4": Bottle_SQ2.rand_n4,
            "SQ2_max_steps": Bottle_SQ2.max_steps,
            "SQ2_lfo_vol_num": Bottle_SQ2.lfo_vol_num,
            "SQ2_lfo_pan_num": Bottle_SQ2.lfo_pan_num,
            "SQ2_lfo_vol_en": Bottle_SQ2.lfo_vol_enabled,
            "SQ2_lfo_pan_en": Bottle_SQ2.lfo_pan_enabled,
            "SQ2_env_vol_num": Bottle_SQ2.env_vol_num,
            "SQ2_env_pan_num": Bottle_SQ2.env_pan_num,
            "SQ2_env_vol_en": Bottle_SQ2.env_vol_enabled,
            "SQ2_env_pan_en": Bottle_SQ2.env_pan_enabled,
            "Seq.m_vol": Seq.m_vol,
            "Seq.tempo": Seq.tempo,
            "Color.g": Color.g,
            "Color.r": Color.r,
            "Color.w": Color.w,
            "Color.gn": Color.gn,
            "Color.bg": Color.bg,
            "cm": Color.inactive_steps,
            "cr": Color.vol_pan_ton_rect,
            "cton": Color.ton_txt,
            "cvol": Color.vol_txt,
            "cpan": Color.pan_txt,
            "skin": Color.skin_selected,
            "select_bank": Sound.bank,
            "Title": Pestania.title,
            "Tracker_max_steps": Tracker.max_steps,
            "t0_solo": Track_0.solo,
            "t0_sample": Track_0.sample,
            "t0_active": Track_0.active,
            "t0_vol": Track_0.vol,
            "t0_pan": Track_0.pan,
            "t0_note_index": Track_0.note_index,
            "t0_txtnt": Track_0.txtnt,
            "t0_note": Track_0.note,
            "t1_solo": Track_1.solo,
            "t1_sample": Track_1.sample,
            "t1_active": Track_1.active,
            "t1_vol": Track_1.vol,
            "t1_pan": Track_1.pan,
            "t1_note_index": Track_1.note_index,
            "t1_txtnt": Track_1.txtnt,
            "t1_note": Track_1.note,
            "t2_solo": Track_2.solo,
            "t2_sample": Track_2.sample,
            "t2_active": Track_2.active,
            "t2_vol": Track_2.vol,
            "t2_pan": Track_2.pan,
            "t2_note_index": Track_2.note_index,
            "t2_txtnt": Track_2.txtnt,
            "t2_note": Track_2.note,
            "t3_solo": Track_3.solo,
            "t3_sample": Track_3.sample,
            "t3_active": Track_3.active,
            "t3_vol": Track_3.vol,
            "t3_pan": Track_3.pan,
            "t3_note_index": Track_3.note_index,
            "t3_txtnt": Track_3.txtnt,
            "t3_note": Track_3.note,
            "synth_lfo_cut_targets": serialize_synth_targets(Synth.lfo_cut_targets),
            "synth_lfo_res_targets": serialize_synth_targets(Synth.lfo_res_targets),            
            "synth2_lfo_cut_targets": serialize_synth_targets(Synth_2.lfo_cut_targets),
            "synth2_lfo_res_targets": serialize_synth_targets(Synth_2.lfo_res_targets),
            "lfo_list": [make_serializable(lfos[i], i) for i in range(len(lfos))],
            "lfo_envelope_list": [make_serializable_lfo_envelope(lfo_envs[i], i) for i in range(len(lfo_envs))],
            "Color.gn_": Color.gn,
            "preset_version": PRESET_VERSION,
            "fx": fx_data(Seq, Sound),
            "synth_extra": synth_extra_data(Synth),
            "synth2_extra": synth_extra_data(Synth_2),
            "drum_synth": DRUMS_data(),
        }

        #debug_prints(Synth, 1, "Guardar fichero")
        #debug_prints(Synth_2, 2, "Guardar fichero")

        return preset_data


def debug_prints(obj, syid, accion: str):
    from src.lfo_ import LFO
    from config.variables import lfos

    print(accion)
    print(f"debugs synths {syid} & lfos iniciado")
    for pt in range(32):
        for st in range(16):
            cut = obj.lfo_cut_targets[pt][st]
            res = obj.lfo_res_targets[pt][st]
            if cut != None:
                print(f"Synth{syid} Cut targets ", cut)
            if res != None:
                print(f"Synth{syid} Res targets ", res)

   
    print(f"\n🔍 ===== DEBUG AL {accion} =====")
    print(f"LFO.active_lfos: {len(LFO.active_lfos)} activos")
    for idx, lfo_obj in enumerate(LFO.active_lfos):
        lfo_num = lfos.index(lfo_obj) if lfo_obj in lfos else -1
        print(f"  Active[{idx}] = LFO#{lfo_num} | id={hex(id(lfo_obj))} | enabled={lfo_obj.enabled} | targets={len(lfo_obj.targets)} | pattern_targets={sum(len(v) for v in lfo_obj.pattern_targets.values())}")
    
    print(f"\nTodos los LFOs (lfos list):")
    for i, lfo_obj in enumerate(lfos):
        in_active = "✅" if lfo_obj in LFO.active_lfos else "❌"
        print(f"  LFO#{i} {in_active} | id={hex(id(lfo_obj))} | enabled={lfo_obj.enabled} | targets={len(lfo_obj.targets)} | pattern_targets={sum(len(v) for v in lfo_obj.pattern_targets.values())}")
    print("🔍 ===============================\n")

def guardar_btb_preset():
    import tkinter as tk
    from tkinter import filedialog
    from config.variables import Seq, Botones, pygame
    
    # --- Pausa si está reproduciendo
    if Seq.playing:
        Botones.stop_now(Seq, pygame)
        time.sleep(0.3)

    # --- Ventana para guardar el archivo
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.asksaveasfilename(
        defaultextension=".btb",
        filetypes=[("BottleBeats Preset", "*.btb")],
        title="Guardar preset BottleBeats"
    )
    root.destroy()

    if not file_path:
        print("❌ Guardado cancelado")
        return None

    # --- Obtener nombre sin extensión
    title_without_ext = os.path.splitext(os.path.basename(file_path))[0]

    try:
        write_preset_file(file_path, preset_data_(title_without_ext))
    except Exception as e:
        import traceback
        print(f"❌ Error al guardar el preset: {e}")
        traceback.print_exc()
        return None

    print(f"✅ Preset guardado en: {file_path}")
    return file_path


def cargar_btb_preset():
    from config.variables import Seq, Botones, Pestania, pygame

    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        filetypes=[("BottleBeats Preset", "*.btb *.json"), ("Todos los archivos", "*.*")],
        title="Cargar preset BottleBeats"
    )
    root.destroy()

    if not file_path:
        print("❌ Carga cancelada")
        return None

    try:
        data = read_preset_file(file_path)
    except (OSError, ValueError) as e:
        print(f"⚠️ No se pudo leer {file_path}: {e}")
        return None

    # Parar antes de tocar los datos que usa el hilo del secuenciador
    if Seq.playing:
        Botones.stop_now(Seq, pygame)
        time.sleep(0.3)

    # Copia del estado actual por si la carga falla a mitad de camino
    backup = json.loads(json.dumps(preset_data_(Pestania.title), default=_to_builtin))
    try:
        load_preset(data)
    except Exception as e:
        import traceback
        print("❌ Error al cargar el preset, se restaura el estado anterior:", e)
        traceback.print_exc()
        try:
            load_preset(backup)
        except Exception as e2:
            print("❌ No se pudo restaurar el estado anterior:", e2)
        return None

    print(f"✅ Preset cargado desde: {file_path}")
    return data


def _reapply_skin(Color):
    """The skin defines every UI color: re-apply it so a stale color stored in an
    old preset or settings file (e.g. a black step led) can't override it."""
    from src.colores_ import apply_skin, SKINS
    try:
        idx = int(Color.skin_selected)
    except (TypeError, ValueError):
        idx = 0
    apply_skin(Color, idx if 0 <= idx < len(SKINS) else 0)


def load_settings(Color):
    
    def default_colors():
        Color.g = (150, 150, 150)
        Color.r = (255, 0, 0)
        Color.w = (255, 255, 255)
        Color.gn = (0, 255, 0)
        Color.bg = (0, 0, 0)
        Color.inactive_steps = (150, 150, 150)
        Color.vol_pan_ton_rect = "gray"
        Color.vol_txt = "black"
        Color.ton_txt = "black"
        Color.pan_txt = "black"

    m_file = f"config/settings.json"
    try:
        with open(m_file, "r") as f:
            settings_data = json.load(f)
            Color.g = settings_data["Color.g"]
            Color.r = settings_data["Color.r"]
            Color.w = settings_data["Color.w"]
            Color.gn = settings_data["Color.gn"]
            Color.bg = settings_data["Color.bg"]
            Color.inactive_steps = settings_data["cm"]
            Color.pan_txt = settings_data["cpan"]
            Color.vol_txt = settings_data["cvol"]
            Color.ton_txt = settings_data["cton"]
            Color.vol_pan_ton_rect = settings_data["cr"]
            Color.skin_selected = settings_data["skin"]
            _reapply_skin(Color)
            from src import i18n
            i18n.set_lang(settings_data.get("lang", "en"))
            from src import knobs
            knobs.set_style(int(settings_data.get("knob", 0)))
            from src import faders
            faders.set_style(int(settings_data.get("fader", 0)))
            from src import display_
            import pygame as _pg
            display_.set_zoom(_pg, int(settings_data.get("zoom", 0)))
            print(f"Load settings ok")
    except FileNotFoundError:
        print(f"No find settings file")
        default_colors()
        
    except Exception as e:
        print(f"Error load settings file: {e}")
        default_colors()

    

def save_settings(Color):
   
    settings_data = {
        #"default_device": device_data,
        #"default_buffer": Sound.blocksize,
        "Color.g": Color.g,
        "Color.r": Color.r,
        "Color.w": Color.w,
        "Color.gn": Color.gn,
        "Color.bg": Color.bg,
        "cm": Color.inactive_steps,
        "cpan": Color.pan_txt,
        "cvol": Color.vol_txt,
        "cton": Color.ton_txt,
        "cr": Color.vol_pan_ton_rect,
        "skin": Color.skin_selected,
        "lang": __import__("src.i18n", fromlist=["LANG"]).LANG,
        "knob": __import__("src.knobs", fromlist=["STYLE"]).STYLE,
        "fader": __import__("src.faders", fromlist=["STYLE"]).STYLE,
        "zoom": __import__("src.display_", fromlist=["ZOOM"]).ZOOM,
    }
    m_file = f"config/settings.json"
    with open(m_file, "w") as f:
        json.dump(settings_data, f)
    print("Settings saved")

def load_skin():
    m_file = f"config/settings.json"
    try:
        with open(m_file, "r") as f:
            settings_data = json.load(f)
            skin = settings_data["skin"]
        return skin
    except FileNotFoundError:
        print(f"No find settings skin file")
        return 0
    except Exception as e:
        print(f"Error load settings skin file: {e}")
        return 0
     

# Anteriormente no era una lista por eso nos aseguramos para no tirar error, creamos de un valor a 32 iguales
def ensure_list(value, length=32):
    if isinstance(value, (int, float)):
        return [value] * length
    return value


def reset_all_lfos(LFO, lfos):
    print("🧹 Reiniciando todos los LFOs...")
    for lfo_obj in lfos:
        try:
            # 🔴 Detener el hilo si existe
            if hasattr(lfo_obj, "stop"):
                lfo_obj.stop()
            if hasattr(lfo_obj, "running"):
                lfo_obj.running = False
            if hasattr(lfo_obj, "enabled"):
                lfo_obj.enabled = False

            # 🔹 Limpiar targets y patrones
            lfo_obj.targets.clear()
            for pattern_id in list(lfo_obj.pattern_targets.keys()):
                lfo_obj.pattern_targets[pattern_id].clear()
            lfo_obj.pattern_targets.clear()

        except Exception as e:
            print(f"⚠️ Error al limpiar LFO: {e}")

    # 🔹 Vaciar la lista global de activos
    LFO.active_lfos.clear()
    print("✅ LFOs completamente reseteados")

def reconnect_synth_targets_to_lfos(targets_storage, lfo_num_storage, lfos):
    """Reconecta los targets deserializados a sus LFOs correspondientes"""
    from src.lfo_ import LFO
    
    for pattern_id in range(32):
        for step_idx in range(16):
            target_func = targets_storage[pattern_id][step_idx]
            
            if target_func is not None:
                lfo_number = lfo_num_storage[pattern_id][step_idx]
                
                if 0 <= lfo_number < len(lfos):
                    lfo_obj = lfos[lfo_number]
                    
                    # ✅ Usar add_target normalmente, ya extrae el pattern_id
                    lfo_obj.add_target(target_func)
                    
                    if lfo_obj.enabled and lfo_obj not in LFO.active_lfos:
                        LFO.active_lfos.append(lfo_obj)
    
    print(f"✅ Targets reconectados a LFOs. Active LFOs: {len(LFO.active_lfos)}")

def load_preset(memory_file=None):
    from config.variables import Color, Seq, Patt, Synth, Synth_2, Botones, Samples, Sound, Pestania, Bottle_SQ2, lfo_envs
    from config.variables import Track_0, Track_1, Track_2, Track_3, lfos
    from src.draw_ui import actualizar_colores_botones
    from src.lfo_ import LFO
    from src.tracker import Tracker
   
    if isinstance(memory_file, dict):
        loaded = memory_file
    else:
        loaded = read_preset_file(memory_file)

    # Presets de versiones anteriores: las claves que faltan toman el valor inicial de la app
    if _PRESET_DEFAULTS is not None:
        preset_data = copy.deepcopy(_PRESET_DEFAULTS)
        preset_data.update(loaded)
        missing = [k for k in _PRESET_DEFAULTS if k not in loaded]
        if missing:
            print(f"ℹ️ Preset de una version anterior: {len(missing)} valores por defecto")
    else:
        preset_data = loaded

    default_wavs = _PRESET_DEFAULTS["Samples.wav_files"] if _PRESET_DEFAULTS else Samples.wav_files
    preset_data["Samples.wav_files"] = fix_wav_files(preset_data.get("Samples.wav_files"), default_wavs)

    # Ahora sí, cargar los datos      
    Patt.mtx_p = preset_data["Patt.mtx_p"]
    Patt.mtx_p_2 = preset_data["Patt.mtx_p2"]
    Patt.mtx_synth = preset_data["Patt.mtx_synth"]
    Synth.patt_notes_fq = fix_step_grid(preset_data["Synth_notes"], _PRESET_DEFAULTS["Synth_notes"] if _PRESET_DEFAULTS else Synth.patt_notes_fq, as_int=True, lo=0, hi=len(Synth.NOTES) - 1)
    Synth.value_cut = fix_step_grid(preset_data["Synth_cut"], _PRESET_DEFAULTS["Synth_cut"] if _PRESET_DEFAULTS else Synth.value_cut, lo=Synth.CUT_MIN, hi=Synth.CUT_MAX)
    Synth.value_res = fix_step_grid(preset_data["Synth_res"], _PRESET_DEFAULTS["Synth_res"] if _PRESET_DEFAULTS else Synth.value_res, lo=Synth.RES_MIN, hi=Synth.RES_MAX)
    Synth.waveform = preset_data["Synth_wave"]
    Synth.hpf_val = preset_data["hpf_val"]
    Synth.max_steps = preset_data["Synth_max_steps"]
    Synth.slider_att = ensure_list(preset_data["attack"])
    Synth.slider_dec = ensure_list(preset_data["decay"])
    Synth.slider_sus = ensure_list(preset_data["sustain"])
    Synth.chorus_depth = preset_data["chorus_depth"]
    Synth.chorus_rate = preset_data["chorus_rate"]
    Synth.gain = preset_data["synth_gain"]
    Synth.lfo_dl_mix_enabled = preset_data["sy_lfo_dl_mix_en"] 
    Synth.lfo_dl_time_enabled = preset_data["sy_lfo_dl_tim_en"] 
    Synth.lfo_dl_feed_enabled = preset_data["sy_lfo_dl_fed_en"] 
    Synth.lfo_dl_pan_enabled = preset_data["sy_lfo_dl_pan_en"] 
    Synth.lfo_dl_mix_num = preset_data["sy_lfo_dl_mix_num"] 
    Synth.lfo_dl_time_num = preset_data["sy_lfo_dl_tim_num"] 
    Synth.lfo_dl_feed_num = preset_data["sy_lfo_dl_fed_num"] 
    Synth.lfo_dl_pan_num = preset_data["sy_lfo_dl_pan_num"] 
    Synth.lfo_attack_num = preset_data["sy_lfo_att_num"]
    Synth.lfo_decay_num = preset_data["sy_lfo_dec_num"] 
    Synth.lfo_sustain_num = preset_data["sy_lfo_sus_num"] 
    Synth.lfo_att_enabled = preset_data["sy_lfo_att_en"] 
    Synth.lfo_dec_enabled = preset_data["sy_lfo_dec_en"] 
    Synth.lfo_sus_enabled = preset_data["sy_lfo_sus_en"] 
    Synth.lfo_ch_rate_enabled = preset_data["sy_lfo_rate_en"] 
    Synth.lfo_ch_depth_enabled = preset_data["sy_lfo_depth_en"] 
    Synth.lfo_ch_mix_enabled = preset_data["sy_lfo_ch_mix_en"]
    Synth.lfo_ch_depth_num = preset_data["sy_lfo_ch_depth_num"]
    Synth.lfo_ch_rate_num = preset_data["sy_lfo_ch_rate_num"] 
    Synth.lfo_ch_mix_num = preset_data["sy_lfo_ch_mix_num"] 
    Synth.lfo_cut_num = preset_data["sy_lfo_cut_num"] 
    Synth.lfo_res_num = preset_data["sy_lfo_res_num"] 
    Synth.lfo_cut_enabled = preset_data["sy_lfo_cut_en"] 
    Synth.lfo_res_enabled = preset_data["sy_lfo_res_en"]
    Synth.lfo_lf_drv_enabled = preset_data["sy_lfo_lf_drv_en"]
    Synth.lfo_lf_tpe_enabled = preset_data["sy_lfo_lf_tpe_en"]
    Synth.lfo_lf_tone_enabled = preset_data["sy_lfo_lf_tone_en"]
    Synth.lfo_lf_mix_enabled = preset_data["sy_lfo_lf_mix_en"]
    Synth.lfo_lf_drive = preset_data["sy_lfo_lf_drive"]
    Synth.lfo_lf_tape = preset_data["sy_lfo_lf_tape"]     
    Synth.lfo_lf_tone = preset_data["sy_lfo_lf_tone"]
    Synth.lfo_lf_mix = preset_data["sy_lfo_lf_mix"]
    Synth.rand_enabled = preset_data["Synth_rand_en"]
    Synth.chorus_enabled = preset_data["Synth_chorus_en"]
    Synth.delay_enabled = preset_data["Synth_delay_en"]
    Synth.lofi_fx_enabled = preset_data["Synth_lofi_fx_en"]
    Synth_2.patt_notes_fq = fix_step_grid(preset_data["Synth_notes2"], _PRESET_DEFAULTS["Synth_notes2"] if _PRESET_DEFAULTS else Synth_2.patt_notes_fq, as_int=True, lo=0, hi=len(Synth_2.NOTES) - 1)
    Synth_2.value_cut = fix_step_grid(preset_data["Synth_cut2"], _PRESET_DEFAULTS["Synth_cut2"] if _PRESET_DEFAULTS else Synth_2.value_cut, lo=Synth_2.CUT_MIN, hi=Synth_2.CUT_MAX)
    Synth_2.value_res = fix_step_grid(preset_data["Synth_res2"], _PRESET_DEFAULTS["Synth_res2"] if _PRESET_DEFAULTS else Synth_2.value_res, lo=Synth_2.RES_MIN, hi=Synth_2.RES_MAX)
    Synth_2.waveform = preset_data["Synth_wave2"]
    Synth_2.hpf_val = preset_data["hpf_val2"]
    Synth_2.max_steps = preset_data["Synth_max_steps2"]
    Synth_2.slider_att = ensure_list(preset_data["attack2"])
    Synth_2.slider_dec = ensure_list(preset_data["decay2"])
    Synth_2.slider_sus = ensure_list(preset_data["sustain2"])
    Synth_2.chorus_depth = preset_data["chorus_depth2"]
    Synth_2.chorus_rate = preset_data["chorus_rate2"]
    Synth_2.gain = preset_data["synth_gain2"]
    Synth_2.lfo_dl_mix_enabled = preset_data["sy_lfo_dl_mix_en2"] 
    Synth_2.lfo_dl_time_enabled = preset_data["sy_lfo_dl_tim_en2"] 
    Synth_2.lfo_dl_feed_enabled = preset_data["sy_lfo_dl_fed_en2"] 
    Synth_2.lfo_dl_pan_enabled = preset_data["sy_lfo_dl_pan_en2"] 
    Synth_2.lfo_dl_mix_num = preset_data["sy_lfo_dl_mix_num2"] 
    Synth_2.lfo_dl_time_num = preset_data["sy_lfo_dl_tim_num2"] 
    Synth_2.lfo_dl_feed_num = preset_data["sy_lfo_dl_fed_num2"] 
    Synth_2.lfo_dl_pan_num = preset_data["sy_lfo_dl_pan_num2"] 
    Synth_2.lfo_attack_num = preset_data["sy_lfo_att_num2"]
    Synth_2.lfo_decay_num = preset_data["sy_lfo_dec_num2"] 
    Synth_2.lfo_sustain_num = preset_data["sy_lfo_sus_num2"] 
    Synth_2.lfo_att_enabled = preset_data["sy_lfo_att_en2"] 
    Synth_2.lfo_dec_enabled = preset_data["sy_lfo_dec_en2"] 
    Synth_2.lfo_sus_enabled = preset_data["sy_lfo_sus_en2"] 
    Synth_2.lfo_ch_rate_enabled = preset_data["sy_lfo_rate_en2"] 
    Synth_2.lfo_ch_depth_enabled = preset_data["sy_lfo_depth_en2"] 
    Synth_2.lfo_ch_mix_enabled = preset_data["sy_lfo_ch_mix_en2"]
    Synth_2.lfo_ch_depth_num = preset_data["sy_lfo_ch_depth_num2"]
    Synth_2.lfo_ch_rate_num = preset_data["sy_lfo_ch_rate_num2"] 
    Synth_2.lfo_ch_mix_num = preset_data["sy_lfo_ch_mix_num2"] 
    Synth_2.lfo_cut_num = preset_data["sy_lfo_cut_num2"] 
    Synth_2.lfo_res_num = preset_data["sy_lfo_res_num2"] 
    Synth_2.lfo_cut_enabled = preset_data["sy_lfo_cut_en2"] 
    Synth_2.lfo_res_enabled = preset_data["sy_lfo_res_en2"]
    Synth_2.lfo_lf_drv_enabled = preset_data["sy_lfo_lf_drv_en2"]
    Synth_2.lfo_lf_tpe_enabled = preset_data["sy_lfo_lf_tpe_en2"]
    Synth_2.lfo_lf_tone_enabled = preset_data["sy_lfo_lf_tone_en2"]
    Synth_2.lfo_lf_mix_enabled = preset_data["sy_lfo_lf_mix_en2"]
    Synth_2.lfo_lf_drive = preset_data["sy_lfo_lf_drive2"]
    Synth_2.lfo_lf_tape = preset_data["sy_lfo_lf_tape2"]     
    Synth_2.lfo_lf_tone = preset_data["sy_lfo_lf_tone2"]
    Synth_2.lfo_lf_mix = preset_data["sy_lfo_lf_mix2"]
    Synth_2.rand_enabled = preset_data["Synth_2_rand_en"]
    Synth_2.chorus_enabled = preset_data["Synth_2_chorus_en"]
    Synth_2.delay_enabled = preset_data["Synth_2_delay_en"]
    Synth_2.lofi_fx_enabled = preset_data["Synth_2_lofi_fx_en"]
    # Song positions: older presets saved 64, the app has S_LONG (132) -> pad with pattern 1;
    # pattern numbers 1..32, position / total inside the song.
    n_pos = len(_PRESET_DEFAULTS["Seq.patt_state"]) if _PRESET_DEFAULTS else len(Seq.patt_state)
    saved_state = preset_data.get("Seq.patt_state") if isinstance(preset_data.get("Seq.patt_state"), list) else []
    Seq.patt_state = [1] * n_pos
    for i, v in enumerate(saved_state[:n_pos]):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            Seq.patt_state[i] = max(1, min(32, int(v)))
    preset_data["Seq.apt"] = max(1, min(n_pos, int(preset_data.get("Seq.apt") or 1)))
    preset_data["Seq.tpt"] = max(1, min(n_pos, int(preset_data.get("Seq.tpt") or 1)))
    Seq.apt = 1
    Seq.patt = Seq.patt_state[Seq.apt - 1]
    Seq.reset_all_steps()
    Seq.pattern_num = Seq.patt
    Botones.play_song = True
    Seq.tpt = preset_data["Seq.tpt"]
    Bottle_SQ2.sq2_note = preset_data["SQ2.sq2_note"]
    Bottle_SQ2.txt2_note = preset_data["SQ2.txt2_note"]
    Samples.wav_files = preset_data["Samples.wav_files"]
    Seq.sq1_ch_vols = preset_data.get("Seq.sq1_ch_vols", [1.0] * 24)
    Bottle_SQ2.sq2_ch_vols = preset_data.get("SQ2.sq2_ch_vols", [1.0] * 4)
    Seq.sq1_tones = preset_data["Seq.sq1_tones"]
    Seq.sq1_pan = preset_data.get("Seq.sq1_pan", [0.0] * 24)
    Bottle_SQ2.sq2_pan = preset_data.get("SQ2.sq2_pan", [0.0] * 4)
    Bottle_SQ2.rand_enabled = preset_data.get("SQ2_rand_enabled", [False] * 32)
    Bottle_SQ2.rand_n = preset_data["SQ2_rand_n"]
    Bottle_SQ2.rand_n2 = preset_data["SQ2_rand_2"]
    Bottle_SQ2.rand_n3 = preset_data["SQ2_rand_n3"]
    Bottle_SQ2.rand_n4 = preset_data["SQ2_rand_n4"]
    Bottle_SQ2.max_steps = preset_data["SQ2_max_steps"]
    Bottle_SQ2.lfo_vol_num = preset_data["SQ2_lfo_vol_num"]
    Bottle_SQ2.lfo_pan_num = preset_data["SQ2_lfo_pan_num"]
    Bottle_SQ2.lfo_vol_enabled = preset_data["SQ2_lfo_vol_en"]
    Bottle_SQ2.lfo_pan_enabled = preset_data["SQ2_lfo_pan_en"]
    Bottle_SQ2.env_vol_num = preset_data["SQ2_env_vol_num"]
    Bottle_SQ2.env_pan_num = preset_data["SQ2_env_pan_num"]
    Bottle_SQ2.env_vol_enabled = preset_data["SQ2_env_vol_en"]
    Bottle_SQ2.env_pan_enabled = preset_data["SQ2_env_pan_en"]
    Seq.m_vol = preset_data.get("Seq.m_vol", 0.7)
    Seq.tempo = preset_data["Seq.tempo"]
    Seq.tpo_txt = str(Seq.tempo)
    Color.g = preset_data["Color.g"]
    Color.r = preset_data["Color.r"]
    Color.w = preset_data["Color.w"]
    Color.bg = preset_data["Color.bg"]
    Color.inactive_steps = preset_data["cm"]
    Color.vol_pan_ton_rect = preset_data["cr"]
    Color.ton_txt = preset_data["cton"]
    Color.vol_txt = preset_data["cvol"]
    Color.pan_txt = preset_data["cpan"]
    Color.gn = preset_data.get("Color.gn_", Color.gn)
    Color.skin_selected = preset_data["skin"]
    _reapply_skin(Color)
    select_bank = preset_data["select_bank"]
    Sound.load_samples_banks(select_bank)
    Sound.toggle_revb_fx(Samples)          # la reverb usa los samples del preset
    apply_fx_data(preset_data.get("fx"), Seq, Sound)
    apply_synth_extra(Synth, preset_data.get("synth_extra"))
    apply_synth_extra(Synth_2, preset_data.get("synth2_extra"))
    from src.drum_synth import DRUMS
    DRUMS.from_data(preset_data.get("drum_synth"), Sound)
    Pestania.title = preset_data["Title"]
    Tracker.max_steps = preset_data["Tracker_max_steps"]
    Track_0.solo = preset_data["t0_solo"]
    Track_0.sample = preset_data["t0_sample"]
    Track_0.active = preset_data["t0_active"]
    Track_0.vol = preset_data["t0_vol"]
    Track_0.pan = preset_data["t0_pan"]
    Track_0.note_index = preset_data["t0_note_index"]
    Track_0.txtnt = preset_data["t0_txtnt"]
    Track_0.note = preset_data["t0_note"]
    Track_1.solo = preset_data["t1_solo"]
    Track_1.sample = preset_data["t1_sample"]
    Track_1.active = preset_data["t1_active"]
    Track_1.vol = preset_data["t1_vol"]
    Track_1.pan = preset_data["t1_pan"]
    Track_1.note_index = preset_data["t1_note_index"]
    Track_1.txtnt = preset_data["t1_txtnt"]
    Track_1.note = preset_data["t1_note"]
    Track_2.solo = preset_data["t2_solo"]
    Track_2.sample = preset_data["t2_sample"]
    Track_2.active = preset_data["t2_active"]
    Track_2.vol = preset_data["t2_vol"]
    Track_2.pan = preset_data["t2_pan"]
    Track_2.note_index = preset_data["t2_note_index"]
    Track_2.txtnt = preset_data["t2_txtnt"]
    Track_2.note = preset_data["t2_note"]
    Track_3.solo = preset_data["t3_solo"]
    Track_3.sample = preset_data["t3_sample"]
    Track_3.active = preset_data["t3_active"]
    Track_3.vol = preset_data["t3_vol"]
    Track_3.pan = preset_data["t3_pan"]
    Track_3.note_index = preset_data["t3_note_index"]
    Track_3.txtnt = preset_data["t3_txtnt"]
    Track_3.note = preset_data["t3_note"]    
    """   
    # ✅ PRIMERO: Limpiar y configurar los LFOs
    LFO.active_lfos.clear()
    for i, lfo_data in enumerate(preset_data.get("lfo_list", [])):
        if i >= len(lfos):
            break
        lfo_obj = lfos[i]
        lfo_obj.waveform = lfo_data.get("waveform", "sine")
        lfo_obj.depth = lfo_data.get("depth", 1.0)
        lfo_obj.rate = lfo_data.get("rate", 1.0)
        lfo_obj.center_depth = lfo_data.get("center_depth", 0.5)
        lfo_obj.targets_ranges = lfo_data.get("targets_ranges", [])
        lfo_obj.targets = []
        lfo_obj.pattern_targets = {}
        lfo_obj.enabled = lfo_data.get("enabled", True)

    print("✅ LFOs configurados")"""
    
    # ✅ PASO 1: Limpia TODOS los patterns antes de cargar
    for pattern in range(32):
        Synth.clear_all_lfo_targets_for_pattern(pattern, lfos)
        Synth_2.clear_all_lfo_targets_for_pattern(pattern, lfos)
    
    # ✅ PASO 3: Reconstruye TODOS los targets de TODOS los patterns
    if "synth_lfo_cut_targets" in preset_data:
        saved_data = preset_data["synth_lfo_cut_targets"]
        if isinstance(saved_data, dict):
            Synth.lfo_cut_targets = deserialize_all_synth_targets(saved_data, Synth.set_lfo_cut_step)
            
            # ✅ NUEVO: Agregar los targets reconstruidos a los LFOs
            reconnect_synth_targets_to_lfos(Synth.lfo_cut_targets, Synth.lfo_cut_num, lfos)

    if "synth_lfo_res_targets" in preset_data:
        saved_data = preset_data["synth_lfo_res_targets"]
        if isinstance(saved_data, dict):
            Synth.lfo_res_targets = deserialize_all_synth_targets(saved_data, Synth.set_lfo_res_step)
            
            # ✅ NUEVO: Agregar los targets reconstruidos a los LFOs
            reconnect_synth_targets_to_lfos(Synth.lfo_res_targets, Synth.lfo_res_num, lfos)

    if "synth2_lfo_cut_targets" in preset_data:
        saved_data = preset_data["synth2_lfo_cut_targets"]
        if isinstance(saved_data, dict):
            Synth_2.lfo_cut_targets = deserialize_all_synth_targets(saved_data, Synth_2.set_lfo_cut_step)
            
            # ✅ NUEVO: Agregar los targets reconstruidos a los LFOs
            reconnect_synth_targets_to_lfos(Synth_2.lfo_cut_targets, Synth_2.lfo_cut_num, lfos)

    if "synth2_lfo_res_targets" in preset_data:
        saved_data = preset_data["synth2_lfo_res_targets"]
        if isinstance(saved_data, dict):
            Synth_2.lfo_res_targets = deserialize_all_synth_targets(saved_data, Synth_2.set_lfo_res_step)
            
            # ✅ NUEVO: Agregar los targets reconstruidos a los LFOs
            reconnect_synth_targets_to_lfos(Synth_2.lfo_res_targets, Synth_2.lfo_res_num, lfos)

    LFO.active_lfos.clear()
    for i, lfo_data in enumerate(preset_data.get("lfo_list", [])):
        if i >= len(lfos):
            break
            
        lfo_obj = lfos[i]
        lfo_obj.waveform = lfo_data.get("waveform", "sine")
        lfo_obj.depth = lfo_data.get("depth", 1.0)
        lfo_obj.rate = lfo_data.get("rate", 1.0)
        lfo_obj.center_depth = lfo_data.get("center_depth", 0.5)
        lfo_obj.targets_ranges = lfo_data.get("targets_ranges", [])
        
        # Reconstruir targets
        lfo_obj.targets = []
        for td in lfo_data.get("targets", []):
            target = reconstruct_target(td)
            if target is not None:
                if isinstance(target, tuple):
                    if len(target) > 0 and callable(target[0]):
                        lfo_obj.targets.append(target)
                elif callable(target):
                    lfo_obj.targets.append(target)
        
        # Reconstruir pattern_targets
        pattern_targets_list = lfo_data.get("pattern_targets", [])
        lfo_obj.pattern_targets = {}
        
        for idx in range(32):
            reconstructed = []
            if idx < len(pattern_targets_list):
                for td in pattern_targets_list[idx]:
                    target = reconstruct_target(td)
                    if target is not None:
                        if isinstance(target, tuple):
                            if len(target) > 0 and callable(target[0]):
                                reconstructed.append(target)
                        elif callable(target):
                            reconstructed.append(target)
            lfo_obj.pattern_targets[idx] = reconstructed
        
        lfo_obj.enabled = lfo_data.get("enabled", True)
        
        if lfo_obj.enabled:
            has_targets = bool(lfo_obj.targets or any(lfo_obj.pattern_targets.values()))
            if has_targets and lfo_obj not in LFO.active_lfos:
                LFO.active_lfos.append(lfo_obj)

    print(f"✅ LFOs cargados. Active LFOs: {len(LFO.active_lfos)}")
    
    # ✅ Cargar LFOEnvelopes (dentro de load_preset)
    for i, lfo_env_data in enumerate(preset_data.get("lfo_envelope_list", [])):
        if i >= len(lfo_envs):
            break
        
        lfo_env = lfo_envs[i]
        
        # Cargar puntos de la curva
        lfo_env.points = lfo_env_data.get("points", lfo_env.points)
        lfo_env.active = lfo_env_data.get("active", False)
        lfo_env.loop = lfo_env_data.get("loop", False)
        lfo_env.step_reset = lfo_env_data.get("step_reset", 16)
        lfo_env.speed = lfo_env_data.get("speed", lfo_env.BASE_SPEED)
        lfo_env.progress = lfo_env_data.get("progress", 0.0)
        lfo_env.smooth = bool(lfo_env_data.get("smooth", False))
        
        # Reconstruir targets
        lfo_env.targets = []
        for target_data in lfo_env_data.get("targets", []):
            target = reconstruct_lfo_envelope_target(target_data)
            if target is not None:
                lfo_env.targets.append(target)

        for ch_idx in range(4):
            # Volumen
            if Bottle_SQ2.env_vol_enabled[ch_idx]:
                env_num = Bottle_SQ2.env_vol_num[ch_idx]
                if 0 <= env_num < len(lfo_envs):
                    lfo_env = lfo_envs[env_num]
                    lfo_env.add_target(Bottle_SQ2.sq2_ch_vols, ch_idx, 0.0, 1.0)
                    print(f"✅ Reconectado: ENV{env_num} → SQ2 Vol CH{ch_idx}")
            
            # Pan
            if Bottle_SQ2.env_pan_enabled[ch_idx]:
                env_num = Bottle_SQ2.env_pan_num[ch_idx]
                if 0 <= env_num < len(lfo_envs):
                    lfo_env = lfo_envs[env_num]
                    lfo_env.add_target(Bottle_SQ2.sq2_pan, ch_idx, -1.0, 1.0)
                    print(f"✅ Reconectado: ENV{env_num} → SQ2 Pan CH{ch_idx}")
        
        print(f"✅ LFOEnvelope {i} cargado con {len(lfo_env.targets)} targets")
            
    
    
    
    
    
    
    
    actualizar_colores_botones(Seq.patt)            
    #debug_prints(Synth, 1, "Cargando fichero")
    #debug_prints(Synth_2, 2, "Cargando fichero")    
    print(f"Preset cargado exitosamente")
 