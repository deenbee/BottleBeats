from tkinter import NO
import pygame
import sounddevice as sd
import numpy as np
import soundfile as sf
import scipy
import threading
from scipy.signal import butter, filtfilt
from src.audio import load_audio_settings, load_audio_lattency, load_audio_buffer
from src.effects_ import apply_lofi_tape, drive, tape_noise, lofi_mix, lofi_tone

class Sonido:
    def __init__(self, Samples, MENU_ITEMS, Pestania):
        self.Samples = Samples
        self.largo = len(self.Samples.wav_files)
        self.volumenes = [1.0] * self.largo
        self.pan = [0.0] * self.largo
        self.audio = [None] * self.largo
        self.samplerate = 44100
        self.factor_tono = [1.0] * self.largo
        self.audio_pitch = [None] * self.largo
        self.audio_stereo = [None] * self.largo
        self.stream = None

        self.lofi_fx = [False] * self.largo
                
        # limits / audio config
        self.default_device = load_audio_settings()
        self.devices = sd.query_devices()  # Guardar lista de dispositivos
        sd.default.device = [None, self.default_device]  # [entrada, salida], solo salida en 19
        self.latency = load_audio_lattency()
        self.blocksize = 512

        self.MAX_S = 248
        self.max_sounds = 128
        self.active_sounds = [] * self.max_sounds  # Lista de sonidos activos: (audio, samplerate, frame_pos)
      
        self.bank = 0
        
        self.load_samples_banks(self.bank)  # usa self.Samples internamente

        # lock para operaciones entre hilos (UI/engine/callback)
        self.active_sounds_lock = threading.Lock()

        self.start_stream(Pestania)
        
        self.toggle_revb_fx(Samples)

        self.STOP_DELAY_EVENT = pygame.USEREVENT + 1  # definí un evento nuevo

        self.tracker_channels = {}  # Dict: {channel_id: index_en_active_sounds}

    
    def load_samples_banks(self, b_selected):
        Samples = self.Samples
        # Cargar y preprocesar sonidos
        if b_selected == 0:
            samples_files = Samples.wav_files       # Elije la lista de wavs
            self.bank = 0                           # Asigna el numero actual de banco seleccionado
        elif b_selected == 1:
            samples_files = Samples.T909
            self.bank = 1
        elif b_selected == 2:
            samples_files = Samples.C64
            self.bank = 2
        else: # Valores por default sino encuentra ningun numero
            samples_files = Samples.wav_files
            self.bank = 0    

        for i in range(self.largo):
            try:
                self.audio[i], self.samplerate = sf.read(samples_files[i])

                if len(self.audio[i].shape) > 1 and self.audio[i].shape[1] == 2:
                    # Procesar cada canal por separado para preservar estéreo
                    left_channel = self.cambiar_tono(self.audio[i][:, 0], self.factor_tono[i])
                    right_channel = self.cambiar_tono(self.audio[i][:, 1], self.factor_tono[i])
                    self.audio_pitch[i] = np.column_stack((left_channel, right_channel))
                else:
                    # Si es mono, procesar normalmente
                    self.audio_pitch[i] = self.cambiar_tono(self.audio[i], self.factor_tono[i])

                self.audio_pitch[i] *= self.volumenes[i]
                left_gain = np.clip(1.0 - self.pan[i], 0, 1)
                right_gain = np.clip(1.0 + self.pan[i], 0, 1)
                self.audio_stereo[i] = np.column_stack((self.audio_pitch[i][:, 0] * left_gain, self.audio_pitch[i][:, 1] * right_gain)) if len(self.audio_pitch[i].shape) > 1 else np.column_stack((self.audio_pitch[i] * left_gain, self.audio_pitch[i] * right_gain))
            except Exception as e:
                print(f"Error cargando {Samples.wav_files[i]}: {e}")


    def remove_finished_sounds(self):
        """Eliminar sonidos que terminaron (no loop)."""
        with self.active_sounds_lock:
            new_list = []
            for v in self.active_sounds:
                if v.loop:
                    new_list.append(v)
                else:
                    if v.pos < len(v.buffer):
                        new_list.append(v)
            self.active_sounds = new_list

    def clear_all_sounds(self):
        with self.active_sounds_lock:
            self.active_sounds.clear()


    def clean_sound_memory(self, Synth):
        self.active_sounds.clear()   # Limpia el residuo de la memoria almacenada
        Synth.active_echoes.clear()  # Limpia el residuo de la memoria almacenada

    def stop(self, Synth):
        if self.stream:
            self.stream.stop()  # Esto detiene el callback
            self.stop_all_tracker_channels()
        
        self.clean_sound_memory(Synth)
        print("Reproducción de Stream detenida completamente ::::  Complete Stream stop and Active sounds Clear")
    
    def start_stream(self, Pestania):
        try:
            self.stream = sd.OutputStream(
                samplerate=44100,
                channels=2,
                callback=self.callback,   # el callback lo vamos a actualizar
                blocksize=self.blocksize,
                latency=self.latency
            )
            self.stream.start()
            print("Stream de audio iniciado con latencia mínima.")
        except Exception as e:
            print(f"Error iniciando tarjeta de sonido: {e}")
            Pestania.all_to_false()
            Pestania.settings = True  # Abrir pestaña de configuración
            self.stream = None  # Marcar que no hay stream activo

  
    def toggle_revb_fx(self, Samples):
        for i in range(self.largo):
            if self.bank == 0:
                Samples.ir[i], Samples.ir_samplerate[i] = sf.read(Samples.wav_files[i])
            elif self.bank == 1:
                Samples.ir[i], Samples.ir_samplerate[i] = sf.read(Samples.T909[i])
            elif self.bank == 2:
                Samples.ir[i], Samples.ir_samplerate[i] = sf.read(Samples.C64[i])

            # Verificar que los datos estén en el formato correcto
            if Samples.ir[i].ndim == 1:
                # Si es mono, duplicamos para convertirlo en estéreo
                Samples.ir[i] = np.column_stack([Samples.ir[i], Samples.ir[i]])

            #print(f"[DEBUG] ir_{i}.shape: {Samples.ir[i].shape}, tipo: {type(Samples.ir[i])}")

            


    def update_audio_device(self, buffer):
        
        try:
            self.stream = sd.OutputStream(
                samplerate=44100,
                channels=2,
                callback=self.callback,
                blocksize = buffer,
                latency=self.latency
            )
            self.stream.start()
            print(f"Stream actualizado:  Blocksize {buffer}")
            return True
        except Exception as e:
            print(f"Error actualizando tarjeta de sonido: {e}")
            self.stream = None
            return False

    def change_audio_latency(self, option):
        if hasattr(self, 'stream') and self.stream is not None:
            self.stream.stop()
            self.stream.close()
        
        if option == 1:
            if self.latency < 0.25:
                self.latency += 0.010
        
        else:
            if self.latency > 0.010:
                self.latency -= 0.010
        
        self.update_audio_device(self.blocksize)
        

    def change_audio_buffer(self, option):
        if hasattr(self, 'stream') and self.stream is not None:
            self.stream.stop()
            self.stream.close()

        if option == 1:
            if self.blocksize <= 2048 - 128:
                self.blocksize += 128
               
        else:
            if self.blocksize > 128:
                self.blocksize -= 128
        
                    
        sd.default.blocksize = self.blocksize
        self.update_audio_device(self.blocksize)
                    

    def change_audio_driver(self, option):
        num_dvs = len(self.devices) # Obtenemos el numero maximo de dispositivos de audio
        
        if hasattr(self, 'stream') and self.stream is not None:
            self.stream.stop()
            self.stream.close()
     
        if option == 1:
            if self.default_device < num_dvs - 1:
                self.default_device += 1
                sd.default.device = [None, self.default_device]
        else:
            if self.default_device > 0:
                self.default_device -= 1
                sd.default.device = [None, self.default_device]

        print("Numero de dispositivo de salida es ", self.default_device, " de ", num_dvs)
        self.update_audio_device(self.blocksize)    

    
    def cambiar_tono(self, data, factor):
        indices = np.arange(0, len(data), 1 / factor)
        indices = np.clip(indices, 0, len(data) - 1)
        if len(data.shape) > 1 and data.shape[1] == 2:  # Si es estéreo
            left_channel = np.interp(indices, np.arange(len(data)), data[:, 0])
            right_channel = np.interp(indices, np.arange(len(data)), data[:, 1])
            return np.column_stack((left_channel, right_channel))
        else:  # Si es mono
            return np.interp(indices, np.arange(len(data)), data)
    
    
    def highpass_filter(self, signal, cutoff_hz, fs, order=4):
      
        signal = np.asarray(signal)
        if signal.ndim != 1:
            raise ValueError("La señal debe ser un array 1D.")

        try:
            nyq = 0.5 * fs
            normal_cutoff = cutoff_hz / nyq
            if normal_cutoff <= 0 or normal_cutoff >= 1:
                print(f"[WARNING] Filtro saltado: cutoff={cutoff_hz}, fs={fs}")
                return signal
            b, a = butter(order, normal_cutoff, btype='high', analog=False)
            return filtfilt(b, a, signal)
        except Exception as e:
            print(f"[ERROR] No se pudo aplicar el filtro: {e}")
            return signal

    def ply_song(self, channel_index, tono=1.0, vol=1.0, pan=0.0, Seq=None, Samples=None):       
        if Seq.solo[channel_index] == True:     # Solo se reproducen los canales que estan con el solo activo
            self.ply(channel_index, tono=tono, vol=vol, pan=pan, Seq=Seq, Samples=Samples)
            Seq.active_ch[channel_index] = True
            pygame.time.set_timer(Seq.MIS_EVENTOS[channel_index], 200)  # Apagar después de 50ms
        
        elif Seq.ply_all == True:               # Si estan todos desactivados se reproducen todos los canales
            self.ply(channel_index, tono=tono, vol=vol, pan=pan, Seq=Seq, Samples=Samples)
            Seq.active_ch[channel_index] = True
            pygame.time.set_timer(Seq.MIS_EVENTOS[channel_index], 200)  # Apagar después de 50ms

    def play_on_pattern(self, channel_idx, pattern, step, pattern_values, Seq=None, Samples=None):
        if pattern == 1 and step < len(pattern_values) and pattern_values[step] == 1:
            self.ply(channel_idx, tono=1.0, vol=1.0, pan=0.0, Seq=Seq, Samples=Samples)  # Usar tono por defecto, ajustable si querés
        else:
            print(f"Pattern {pattern}, step {step}, valor {pattern_values[step] if step < len(pattern_values) else 'N/A'}, no se reproduce el canal {channel_idx}.")

    
    def test_step(self, contador, channel_idx, pattern, tono=1.0, vol=1.0, pan = 0.0, Seq=None, Samples=None):
        if pattern == 1 and contador == 0:
            self.ply(channel_idx, tono=tono, vol=vol, pan=pan, Seq=Seq, Samples=Samples)
            contador += 1
        if pattern == 0 and contador >= 1:
            contador = 0
        
        return False, contador

    def mix_reverb(self, channel_index, audio, Seq, Samples):
        if not Seq.reverb[channel_index]:
            return audio

        audio = audio * Seq.rvb_input[channel_index]
        mix = Seq.rvb_mix[channel_index]
        decay = Seq.rvb_decay[channel_index]

        # Ajustar decay (positivo hacia más largo)
        decay = max(0.01, decay)  # evitar 0 o negativos
        print("Real reverb decay value:", decay)

        fs = Samples.ir_samplerate[channel_index]
        cutoff = Seq.rvb_filter[channel_index]   # Hz

        # Copiar la IR original
        ir = np.copy(Samples.ir[channel_index])

        # ───── EXTENDER IR SI DECAY ES BAJO ─────
        if decay < 1.5:
            repeats = int((2.0 - decay) * 2)
            if repeats > 0:
                if ir.ndim == 1:
                    ir_long = ir.copy()
                    for i in range(1, repeats):
                        faded = ir * (0.5 ** i)
                        ir_long = np.concatenate((ir_long, faded), axis=0)
                    ir = ir_long
                else:
                    ir_long = ir.copy()
                    for i in range(1, repeats):
                        faded = ir * (0.5 ** i)
                        ir_long = np.vstack((ir_long, faded))
                    ir = ir_long

        # Normalizar IR antes de procesar
        ir = ir / (np.max(np.abs(ir)) + 1e-12)

        # ───── Fade-in y Fade-out para evitar pops ─────
        fade_samples = min(2048, ir.shape[0])
        fade_in = np.linspace(0, 1, fade_samples)
        fade_out = np.linspace(1, 0, fade_samples)

        if ir.ndim == 1:
            ir[:fade_samples] *= fade_in
            ir[-fade_samples:] *= fade_out
        else:
            ir[:fade_samples, 0] *= fade_in
            ir[:fade_samples, 1] *= fade_in
            ir[-fade_samples:, 0] *= fade_out
            ir[-fade_samples:, 1] *= fade_out

        # ───── Envelope de decaimiento ─────
        ir_len = len(ir) if ir.ndim == 1 else ir.shape[0]
        t = np.linspace(0, 1, ir_len)
        decay = max(0.01, decay)
        decay_inverse = 1.0 / decay
        decay_envelope = np.exp(-t * decay_inverse * 5)


        # ───── Filtro pasa altos y aplicar envelope ─────
        if ir.ndim == 1:
            ir = self.highpass_filter(ir, cutoff, fs)
            ir_modificada = ir * decay_envelope
        else:
            ir[:, 0] = self.highpass_filter(ir[:, 0], cutoff, fs)
            ir[:, 1] = self.highpass_filter(ir[:, 1], cutoff, fs)
            decay_envelope = decay_envelope[:, np.newaxis]
            ir_modificada = ir * decay_envelope

        # ───── Convolución y mezcla ─────
        if audio.ndim == 1:
            wet = scipy.signal.fftconvolve(audio, ir_modificada, mode='full')
            audio_padded = np.pad(audio, (0, len(wet) - len(audio)), mode='constant')
            final = (1 - mix) * audio_padded + mix * wet
            return final[:len(audio)]
        else:
            if ir_modificada.ndim == 1:
                wet_l = scipy.signal.fftconvolve(audio[:, 0], ir_modificada, mode='full')
                wet_r = scipy.signal.fftconvolve(audio[:, 1], ir_modificada, mode='full')
            else:
                wet_l = scipy.signal.fftconvolve(audio[:, 0], ir_modificada[:, 0], mode='full')
                wet_r = scipy.signal.fftconvolve(audio[:, 1], ir_modificada[:, 1], mode='full')

            pad_len = max(len(wet_l), len(audio))
            audio_l = np.pad(audio[:, 0], (0, pad_len - len(audio)), mode='constant')
            audio_r = np.pad(audio[:, 1], (0, pad_len - len(audio)), mode='constant')
            wet_l = np.pad(wet_l, (0, pad_len - len(wet_l)), mode='constant')
            wet_r = np.pad(wet_r, (0, pad_len - len(wet_r)), mode='constant')

            mix_l = (1 - mix) * audio_l + mix * wet_l
            mix_r = (1 - mix) * audio_r + mix * wet_r

            return np.column_stack([mix_l, mix_r])[:len(audio)]
        


    
    # ───────────────────────────────
    # CALLBACK AUDIO Viejito y querido
    # ───────────────────────────────
    def old_callback(self, outdata, frames, time, status):
        if status:
            print(status)
        outdata[:] = 0
        sounds_to_remove = []

        # Reproducir WAVs y otros sonidos activos
        for i, (audio, samplerate, frame_pos) in enumerate(self.active_sounds):
            remaining_frames = len(audio) - frame_pos
            if remaining_frames <= 0:
                sounds_to_remove.append(i)
                continue
            chunk = audio[frame_pos:frame_pos + frames]

            # Asegurarnos que chunk sea estéreo
            if chunk.ndim == 1:
                chunk = np.column_stack((chunk, chunk))

            # Rellenar si es más corto que frames
            if len(chunk) < frames:
                chunk = np.pad(chunk, ((0, frames - len(chunk)), (0, 0)), mode='constant')
            
            #print("Chunk shape:", chunk.shape)
            #print("Chunk preview L:", chunk[:10, 0])  # primeras 10 muestras canal izquierdo
            #print("Chunk preview R:", chunk[:10, 1])  # primeras 10 muestras canal derecho

            outdata[:] += chunk
            self.active_sounds[i] = (audio, samplerate, frame_pos + frames)

        # Eliminar sonidos terminados
        for i in sorted(sounds_to_remove, reverse=True):
            self.active_sounds.pop(i)

        # Normalizar para evitar clipping
        max_val = np.max(np.abs(outdata))
        if max_val > 1.0:
            outdata[:] = outdata / max_val 

    
  
    # El viejito y querido 
    def ply(self, channel_index, tono=1.0, vol=1.0, pan=0.0, Seq=None, Samples=None):
        if len(self.active_sounds) <= self.max_sounds:
            if self.audio[channel_index] is not None:
                # Aplicar tono en tiempo real
                audio_tono = self.cambiar_tono(self.audio[channel_index], tono)
                # Aplicar volumen
                audio_tono *= vol
                # Calcular ganancias para paneo
                left_gain = np.clip(1.0 - pan, 0, 1)
                right_gain = np.clip(1.0 + pan, 0, 1)
            
                if len(audio_tono.shape) > 1 and audio_tono.shape[1] == 2:
                    audio_stereo = np.column_stack((audio_tono[:, 0] * left_gain, audio_tono[:, 1] * right_gain))
                else:
                    audio_stereo = np.column_stack((audio_tono * left_gain, audio_tono * right_gain))

                audio_stereo = self.mix_reverb(channel_index, audio_stereo, Seq, Samples)
                
                # 🔥 Aplicar efectos lo-fi / tape / drive antes de agregarlo a active_sounds
                audio_stereo = apply_lofi_tape(self.lofi_fx, channel_index, audio_stereo, drive[Seq.selected_rvb], tape_noise[Seq.selected_rvb], lowpass_coeff=0.08, bit_depth=8, mix=lofi_mix[Seq.selected_rvb], tone=lofi_tone[Seq.selected_rvb])

                # Agregar a lista de sonidos activos
                self.active_sounds.append((audio_stereo, self.samplerate, 0))
               
            else:
                print(f"Error: No hay audio en el canal {channel_index}. de largo es {self.largo}")
           
        else:
            print("Limite maximo de sonidos superado " , self.max_sounds)




    def stop_channel(self, tracker_channel):
        """
        Detiene el sonido que está corriendo en un canal tracker específico.
        
        Args:
            tracker_channel: ID del canal tracker (0-15 típicamente)
        """
        with self.active_sounds_lock:
            if tracker_channel in self.tracker_channels:
                sound_index = self.tracker_channels[tracker_channel]
                
                # Verificar que el índice sea válido
                if 0 <= sound_index < len(self.active_sounds):
                    # Remover el sonido de active_sounds
                    self.active_sounds.pop(sound_index)
                    
                    # Actualizar los índices de otros canales que estaban después
                    for ch, idx in list(self.tracker_channels.items()):
                        if idx > sound_index:
                            self.tracker_channels[ch] = idx - 1
                
                # Limpiar el registro del canal
                del self.tracker_channels[tracker_channel]

    def ply_tracker(self, channel_index, tracker_channel, tono=1.0, vol=1.0, pan=0.0, Seq=None, Samples=None):
        """
        Reproduce un sample en un canal tracker específico.
        Si ya hay un sonido en ese canal, lo detiene primero.
        
        Args:
            channel_index: Índice del sample a reproducir
            tracker_channel: ID del canal tracker (0-15 típicamente)
            tono: Factor de pitch
            vol: Volumen (0.0-1.0)
            pan: Paneo (-1.0 a 1.0)
            Seq: Objeto secuenciador
            Samples: Objeto de samples
        """
        # Detener sonido anterior en este canal tracker
        self.stop_channel(tracker_channel)
        
        # Verificar límite de sonidos totales
        if len(self.active_sounds) >= self.max_sounds:
            print(f"Límite máximo de sonidos superado: {self.max_sounds}")
            return
        
        if self.audio[channel_index] is None:
            print(f"Error: No hay audio en el canal {channel_index}.")
            return
        
        with self.active_sounds_lock:
            # Aplicar tono en tiempo real
            audio_tono = self.cambiar_tono(self.audio[channel_index], tono)
            
            # Aplicar volumen
            audio_tono *= vol
            
            # Calcular ganancias para paneo
            left_gain = np.clip(1.0 - pan, 0, 1)
            right_gain = np.clip(1.0 + pan, 0, 1)
            
            # Crear estéreo con paneo
            if len(audio_tono.shape) > 1 and audio_tono.shape[1] == 2:
                audio_stereo = np.column_stack((
                    audio_tono[:, 0] * left_gain, 
                    audio_tono[:, 1] * right_gain
                ))
            else:
                audio_stereo = np.column_stack((
                    audio_tono * left_gain, 
                    audio_tono * right_gain
                ))
            
            # Aplicar reverb si está configurado
            audio_stereo = self.mix_reverb(channel_index, audio_stereo, Seq, Samples)
            
            # Aplicar efectos lo-fi
            audio_stereo = apply_lofi_tape(
                self.lofi_fx, 
                channel_index, 
                audio_stereo, 
                drive[Seq.selected_rvb], 
                tape_noise[Seq.selected_rvb], 
                lowpass_coeff=0.08, 
                bit_depth=8, 
                mix=lofi_mix[Seq.selected_rvb], 
                tone=lofi_tone[Seq.selected_rvb]
            )
            
            # Agregar a lista de sonidos activos
            self.active_sounds.append((audio_stereo, self.samplerate, 0))
            
            # Registrar qué índice de active_sounds corresponde a este canal tracker
            new_index = len(self.active_sounds) - 1
            self.tracker_channels[tracker_channel] = new_index

    def ply_song_tracker(self, channel_index, tracker_channel, tono=1.0, vol=1.0, pan=0.0, Seq=None, Samples=None):
        """
        Versión tracker de ply_song - respeta solo/mute y usa canales tracker.
        
        Args:
            channel_index: Índice del sample
            tracker_channel: Canal tracker donde reproducir
            tono, vol, pan: Parámetros de audio
            Seq: Secuenciador
            Samples: Samples
        """
        if Seq.solo[channel_index]:
            self.ply_tracker(channel_index, tracker_channel, tono, vol, pan, Seq, Samples)
            Seq.active_ch[channel_index] = True
            pygame.time.set_timer(Seq.MIS_EVENTOS[channel_index], 200)
        elif Seq.ply_all:
            self.ply_tracker(channel_index, tracker_channel, tono, vol, pan, Seq, Samples)
            Seq.active_ch[channel_index] = True
            pygame.time.set_timer(Seq.MIS_EVENTOS[channel_index], 200)

    def stop_all_tracker_channels(self):
        """Detiene todos los canales tracker activos."""
        with self.active_sounds_lock:
            for tracker_channel in list(self.tracker_channels.keys()):
                self.stop_channel(tracker_channel)


    # MODIFICACIÓN AL CALLBACK para limpiar registros de canales que terminaron
    def callback(self, outdata, frames, time, status):
        if status:
            print(status)
        outdata[:] = 0
        sounds_to_remove = []

        # Reproducir WAVs y otros sonidos activos
        for i, (audio, samplerate, frame_pos) in enumerate(self.active_sounds):
            remaining_frames = len(audio) - frame_pos
            if remaining_frames <= 0:
                sounds_to_remove.append(i)
                continue
            chunk = audio[frame_pos:frame_pos + frames]

            # Asegurarnos que chunk sea estéreo
            if chunk.ndim == 1:
                chunk = np.column_stack((chunk, chunk))

            # Rellenar si es más corto que frames
            if len(chunk) < frames:
                chunk = np.pad(chunk, ((0, frames - len(chunk)), (0, 0)), mode='constant')

            outdata[:] += chunk
            self.active_sounds[i] = (audio, samplerate, frame_pos + frames)

        # Eliminar sonidos terminados y actualizar registros de canales tracker
        for i in sorted(sounds_to_remove, reverse=True):
            self.active_sounds.pop(i)
            
            # Limpiar del registro de tracker_channels
            for ch, idx in list(self.tracker_channels.items()):
                if idx == i:
                    del self.tracker_channels[ch]
                elif idx > i:
                    self.tracker_channels[ch] = idx - 1

        # Normalizar para evitar clipping
        max_val = np.max(np.abs(outdata))
        if max_val > 1.0:
            outdata[:] = outdata / max_val