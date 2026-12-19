import time
import random
from config.variables import Seq, Patt, Sound, Botones, Synth, Synth_2, Samples, Bottle_SQ1, Bottle_SQ2, Tracks, lfo_envs
from src.lfo_ import LFO
from src.tracker import Tracker

def obtener_nombre_nota(BSQ2, valor):
        for nota, indice in BSQ2.NOTAS.items():
            if valor == indice:
                return nota
        return ".."

def rand_notes_step(BSQ2, Seq, channel_idx, step, octavas=(-1, 0)):
    """
    Devuelve una nota aleatoria dentro del rango de octavas indicado.
    octavas: tupla (min_octava, max_octava)
        Ej: (-1, 0) -> solo octava -1 y 0
             (0, 1)  -> solo octava 0 y +1       (esta inverso) numero mas chico tono mas alto
    """
    patt_idx = max(Seq.patt - 1, 0)
    min_oct, max_oct = octavas

    # Filtrar notas según octava
    notas_filtradas = {}
    for k, v in BSQ2.NOTAS.items():
        if "-1" in k:
            oct_idx = -1
        elif "+1" in k:
            oct_idx = 1
        else:
            oct_idx = 0
        if min_oct <= oct_idx <= max_oct:
            notas_filtradas[k] = v

    # Elegir nota aleatoria si corresponde
    if channel_idx == 0 and BSQ2.rand_n[patt_idx][step]:
        note = random.choice(list(notas_filtradas.values()))
        BSQ2.txt2_note[patt_idx][channel_idx][step] = obtener_nombre_nota(BSQ2, note)
        return note
    elif channel_idx == 1 and BSQ2.rand_n2[patt_idx][step]:
        note = random.choice(list(notas_filtradas.values()))
        BSQ2.txt2_note[patt_idx][channel_idx][step] = obtener_nombre_nota(BSQ2, note)
        return note
    elif channel_idx == 2 and BSQ2.rand_n3[patt_idx][step]:
        note = random.choice(list(notas_filtradas.values()))
        BSQ2.txt2_note[patt_idx][channel_idx][step] = obtener_nombre_nota(BSQ2, note)
        return note
    elif channel_idx == 3 and BSQ2.rand_n4[patt_idx][step]:
        note = random.choice(list(notas_filtradas.values()))
        BSQ2.txt2_note[patt_idx][channel_idx][step] = obtener_nombre_nota(BSQ2, note)
        return note
    
    else:
        return BSQ2.sq2_note[patt_idx][channel_idx][step]



def next_step(local_step, OBJ, Seq):
    
    max_steps = OBJ.max_steps[Seq.patt -1]

    if not OBJ.rand_enabled[Seq.patt-1]:
        step = local_step % max_steps        
        return step, step
    else:
        # random step entre 0 y el máximo de steps - 1
        step = random.randint(0, max_steps - 1)       
        return step, step
        


def lfo_engine_update(current_time, last_time):
    if not Seq.playing or Botones.active_save: # active save para protejer cambios antes de guardar
        #print("Proteccion lfo detenidos!")
        return last_time
    
    dt = current_time - last_time

    # Tick de todos los LFOs activos, usando solo los targets del pattern actual
    for lfo in LFO.active_lfos:
        # pattern_id = Seq.patt - 1 porque tus arrays están indexados desde 0
        lfo.tick(dt, pattern_id=Seq.patt - 1)
    
    # ------------------------
    # Actualizar LFO envelopes
    # ------------------------
    for env in lfo_envs:
        if env.active:
            env.update()

    return current_time


def lfo_env_reset_all(lfo_envs):
    #id = -1        
    for env in lfo_envs:
        #id +=1
        if env.step_index % env.step_reset == 0 and env.active:
            env.reset()
            #print("reset -> id ", id, "step_reset")
        if not env.active:
            env.reset()


# =========================
# MOTOR DE AUDIO
# =========================
def audio_engine_thread():
    """ Bucle continuo para los LFO. Los ecos del delay se programan al disparar
    la nota (Synthesizers.save_delay) y los reproduce el callback de audio. """
    last_time = time.perf_counter()

    while True:
        current_time = time.perf_counter()
        last_time = lfo_engine_update(current_time, last_time)

        time.sleep(0.003)  # pequeño sleep para no saturar CPU


def advance_lfo_env_steps(lfo_envs):
     for env in lfo_envs:
            if env.active:
                env.step_index += 1
            else:
                env.reset()

_step_errors = {}


def _report_step_error():
    """Print each distinct error once (with its traceback), then just count repeats."""
    import traceback
    key = traceback.format_exc().strip().splitlines()[-1]
    _step_errors[key] = _step_errors.get(key, 0) + 1
    if _step_errors[key] == 1:
        print("Error en el secuenciador (la reproduccion continua):")
        traceback.print_exc()


def sequencer(lock, update_fn):
    """ Motor de reloj independiente para disparar steps del secuenciador.
        lock: threading.Lock para proteger datos compartidos.
        update_fn: callback que actualiza la lógica (ej: update_sequencer) """
    while True:
       
        if not Seq.playing:
            time.sleep(0.01)   # dormimos un poquito para no quemar CPU
            continue

        # duración de un step en segundos
        step_duration = 60.0 / Seq.tempo / 4

        start = time.perf_counter()
        with lock:
            try:
                update_fn(start, step_duration)
            except Exception:
                # A bad value in one step must not kill the sequencer thread (playback would stop).
                _report_step_error()

        elapsed = time.perf_counter() - start
        sleep_time = step_duration - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)
        
def steps_maxrange(step, max):
    if 0 <= step < max:
        return step
    else:
        return 0         

def reset_active_channels():
    for ch in range (30):
        #print("Canales activos ", ch,": ", Seq.act_channs[ch])
        Seq.act_channs[ch] = False


def update_sequencer(current_time, step_duration):
    
    if not Seq.playing:
        return
    
    expired_channels = [ch for ch, off_time in Seq.act_chs.items() if current_time >= off_time]
    for channel_idx in expired_channels:
        del Seq.act_chs[channel_idx]

    # chequeamos si toca avanzar
    if current_time >= Seq.lstime + step_duration:
        pattern_offset = (Seq.apt - 1) * 16
        local_step = Seq.s_idx - pattern_offset

        Seq.sq1_idx = steps_maxrange(Seq.sq1_idx, 16)
        Seq.sq2_idx = steps_maxrange(Seq.sq2_idx, 16)
        Seq.sy1_idx = steps_maxrange(Seq.sy1_idx, 16)
        Seq.sy2_idx = steps_maxrange(Seq.sy2_idx, 16)
        Seq.trk_idx = steps_maxrange(Seq.trk_idx, 32)
        reset_active_channels()
        lfo_env_reset_all(lfo_envs)
       
        if 0 <= local_step < 16:
            #print("localidx ", local_step , " sq1 ", Seq.sq1_idx, " sq2 ", Seq.sq2_idx, " sy1 ", Seq.sy1_idx, " sy2 ", Seq.sy2_idx)            
            # Sequencer 1
            Seq.sq1_idx, Seq.disp_sq1_idx = next_step(Seq.sq1_idx, Bottle_SQ1, Seq)            
            for channel_idx, pattern in enumerate(Patt.mtx_p[Seq.patt - 1]):
                if pattern[Seq.sq1_idx] == 1 and channel_idx not in Seq.act_chs:
                    if 0 <= channel_idx < Patt.seq1_channels:
                        Sound.ply_song(channel_idx, Seq.sq1_tones[channel_idx], Seq.sq1_ch_vols[channel_idx] * Seq.m_vol,
                                        Seq.sq1_pan[channel_idx], Seq, Samples)
                        Seq.act_channs[channel_idx] = True
            
            # Sequencer 2
            Seq.sq2_idx, Seq.disp_sq2_idx = next_step(Seq.sq2_idx, Bottle_SQ2, Seq)            
            for channel_idx, pattern in enumerate(Patt.mtx_p_2[Seq.patt - 1]):               
                if pattern[Seq.sq2_idx] == 1 and channel_idx not in Seq.act_chs:
                    if 0 <= channel_idx < Patt.seq2_channels:
                        tone = rand_notes_step(Bottle_SQ2, Seq, channel_idx, Seq.sq2_idx)
                        #print("Vemos el test de nota ", test)
                        #tone = Bottle_SQ2.sq2_note[Seq.patt - 1][channel_idx][sq2_step]
                        Sound.ply_song(channel_idx + Patt.seq1_channels, tone, Bottle_SQ2.sq2_ch_vols[channel_idx] * Seq.m_vol,
                            Bottle_SQ2.sq2_pan[channel_idx], Seq, Samples)
                        Seq.act_channs[channel_idx+24] = True                         
         
            # Synth 1
            Seq.sy1_idx, Seq.disp_sy1_idx = next_step(Seq.sy1_idx, Synth, Seq)           # Limitamos el rango maximo y calculamos el random si esta activo
            if Patt.mtx_synth[Seq.patt - 1][0][Seq.sy1_idx] == 1 and (Synth.solo or Seq.ply_all):     # step activo (y no silenciado por un solo)
                Synth.play_synth(Seq.sy1_idx, Seq, Sound, current_time, step_duration)
                Seq.act_channs[28] = True
                        
            # Synth 2
            Seq.sy2_idx, Seq.disp_sy2_idx = next_step(Seq.sy2_idx, Synth_2, Seq)                    
            if Patt.mtx_synth[Seq.patt - 1][1][Seq.sy2_idx] == 1 and (Synth_2.solo or Seq.ply_all):
                Synth_2.play_synth(Seq.sy2_idx, Seq, Sound, current_time, step_duration)
                Seq.act_channs[29] = True


            # Tracker
            Seq.trk_idx, Seq.disp_trk_idx = next_step(Seq.trk_idx, Tracker, Seq)                  
            for ch in range(len(Tracks)):
                track = Tracks[ch]                                   
               
                if (track.active[Seq.patt-1][Seq.trk_idx] and Tracker.play_all) or (track.active[Seq.patt-1][Seq.trk_idx] and track.solo):
                    ch_smp = track.sample[Seq.patt-1][Seq.trk_idx] + track.SMP_IDX
                    tone = track.note[Seq.patt-1][Seq.trk_idx]
                    pan = track.pan[Seq.patt-1][Seq.trk_idx]
                    vol = track.vol[Seq.patt-1][Seq.trk_idx] * Seq.m_vol
                    Sound.ply_tracker(ch_smp, ch, tone, vol, pan, Seq, Samples)
                    
                    
               
                    

        else:
            Seq.s_idx = pattern_offset
            
        Seq.advance_to_nextstep(current_time)
        advance_lfo_env_steps(lfo_envs)                 
        pattern_control()
    
      

def pattern_control():
    if not Botones.play_song:
        # Limitar el paso SOLO si ya terminó el pattern
        pattern_start = (Seq.apt - 1) * 16
        pattern_end = pattern_start + 16
        if Seq.s_idx >= pattern_end:
            Seq.s_idx = pattern_start


    # Si llegamos al final de la secuencia completa, reseteamos
    if Seq.s_idx >= 16 * Seq.tpt and Botones.play_song == True:
        Seq.s_idx = 0       
        Seq.apt = 1
 
    # Calcular el índice de pattern actual según s_idx
    current_pattern_idx = (Seq.s_idx // 16) % Seq.tpt
    if 0 <= current_pattern_idx < Seq.tpt and Botones.play_song == True:
        nuevo_apt = current_pattern_idx + 1

        # Si el pattern activo cambia
        if nuevo_apt != Seq.apt:
            Seq.apt = nuevo_apt
            Seq.s_idx = (Seq.apt - 1) * 16  # Ajustar el paso al inicio del nuevo pattern

            #Botones.update_pattern_state()
            #print("Active PATT:", Seq.apt, "Patterns: ", patterns)
    
        
    #print("Seq.s_idx", Seq.s_idx, " Song mode? ", Botones.play_song, " estado ", Seq.playing)