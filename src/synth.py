from scipy.signal import butter, lfilter
import numpy as np
import math
import pygame
import random
from functools import partial
from src.effects_ import apply_lofi_tape
from src.jsncodes import debug_prints
from src.lfo_ import draw_lfo_buton, handle_lfo_click, LFO


class Synthesizers:
    _count = - 1

    def __init__(self, pygame, VISUAL_SCALE, STP_IDX_Y, Sound):

        self.pic_synth = pygame.image.load("assets/images/bottle_synth.png")
        
        Synthesizers._count += 1
        self.id = Synthesizers._count
        
        self.waveform = 0
        # Lofi variables
        self.lofi_fx_enabled = [False] * 1 
        self.drive = 0.8
        self.tape_noise = 0.005
        self.lowpass_coeff = 0.01
        self.lofi_mix = 0.5
        self.lofi_tone = 0.5
        self.bit_depth = 8
        self.drive_pressed = False
        self.tape_n_press = False
        self.lf_lp_pressed = False
        self.lf_mix_pressed = False
        self.lf_tone_pressed = False
        self.last_lofi_y = 0
        # Lofi - min/max
        self.MIN_DRIVE = 0.001
        self.MAX_DRIVE = 1.0
        self.MIN_TAPE_N = 0.001
        self.MAX_TAPE_N = 0.1
        self.MIN_LF_LPF = 0.01
        self.MAX_LF_LPF = 10
        self.MAX_LF_TONE = 1.0
        self.MIN_LF_TONE = 0.0
        self.MAX_LF_MIX = 1.0
        self.MIN_LF_MIX = 0.0

        self.TRANSPARENT = 32 # 0 to 255
        self.RADIUS = 10
        self.SY_CUT_X = int(200 * VISUAL_SCALE)
        self.SY_CUT_Y = int(145 * VISUAL_SCALE)
        self.CUT_MIN = 220                   # Minimo de cutoff
        self.CUT_MAX = 7000                  # Maximo de cutoff

        self.SY_RES_X = self.SY_CUT_X
        self.SY_RES_Y = int(205 * VISUAL_SCALE)
        self.RES_MIN = 0.0                   # Min de resonance
        self.RES_MAX = 0.95                  # Maximo de resonance

       

        self.ALT = 5
        self.FQ_MIN = 40
        self.FQ_MAX = 1000
        # Max/Min delay
        self.MAX_DL_FEED = 31
        self.MIN_DL_FEED = 0
        self.MAX_DL_TIME = 15
        self.MIN_DL_TIME = 0
        self.MAX_DL_PAN = 1.0
        self.MIN_DL_PAN = 0.001 # No puede ser 0
        self.MAX_DL_MIX = 1
        self.MIN_DL_MIX = 0

        # Max chorus
        self.MAX_CH_RATE = 2
        self.MAX_CH_DEPTH = 10

        self.gain = 0.5
        self.gain_x_dif = 55
        self.gain_last_y = 0
        self.gain_pressed = False
        self.chorus_rate = 0.2
        self.chorus_depth = 1
        self.chorus_mix = 0.5
        self.chorus_enabled = False
        self.delay_enabled = False
        self.ch_rate_press = False
        self.ch_depth_press = False
        self.ch_mix_press = False
        self.ch_ratelast_y = 0
        self.ch_depthlast_y = 0
        self.ch_mixlast_y = 0

        self.NOTE_SUP_X = self.SY_RES_X - 5
        self.NOTE_SUP_Y = int(250 * VISUAL_SCALE)
        self.NOTE_INF_X = self.NOTE_SUP_X
        self.NOTE_INF_Y = int(290 * VISUAL_SCALE)
        self.NOTE_W = int(15 * VISUAL_SCALE)
        self.NOTE_H = int(15 * VISUAL_SCALE)
        
        self.FADER_RECORRIDO = 0.7
        self.SENSITIVITY = 0.24
        self.MAX_RELEASE_SEC = 1.0
        
        self.ATT_MAX = 0.22
        self.DEC_MAX = 0.3
        self.SUS_MAX = 0.3
        self.REL_MAX = 0.0  # Anulado por ahora
        self.ATT_MIN = 0.01
        self.DEC_MIN = 0.01
        self.SUS_MIN = 0.01
        # Attack, Decay, Sustain
        self.SLIDER_SPACE = int(55 * VISUAL_SCALE)   # Espacio entre ellos
        self.SLIDER_LH = int(120 * VISUAL_SCALE)
        self.SLIDER_LW = int(3 * VISUAL_SCALE)
        self.SLIDER_SEL_H = int(12 * VISUAL_SCALE)
        self.SLIDER_SEL_W = int(32 * VISUAL_SCALE)
        self.SLIDER_ATT_X = int(200 * VISUAL_SCALE)
        self.SLIDER_ATT_Y = int(390 * VISUAL_SCALE)
        self.SLIDER_DEC_X = self.SLIDER_ATT_X + self.SLIDER_SPACE
        self.SLIDER_DEC_Y = int(390 * VISUAL_SCALE)
        self.SLIDER_SUS_X = self.SLIDER_DEC_X + self.SLIDER_SPACE
        self.SLIDER_SUS_Y = int(390 * VISUAL_SCALE)
        self.SLIDER_REL_X = self.SLIDER_SUS_X + self.SLIDER_SPACE
        self.SLIDER_REL_Y = int(390 * VISUAL_SCALE)

        self.FX_TAB_W = int(32 * VISUAL_SCALE)
        self.FX_TAB_H = int(29 * VISUAL_SCALE)
        self.FX_TAB_X = self.SLIDER_SUS_X + 58
        self.FX_TAB_Y = int(390 * VISUAL_SCALE)
        
        FX_X = int(460 * VISUAL_SCALE)
        FX_X2 = int(510 * VISUAL_SCALE)
        FX_X3 = int(560 * VISUAL_SCALE)
        FX_X4 = int(610 * VISUAL_SCALE)
        # Chorus
        self.SLIDER_CH_RATE_X = FX_X
        self.SLIDER_CH_DEPTH_X = FX_X2
        self.SLIDER_CH_Y = self.SLIDER_ATT_Y
        self.SLIDER_CH_MX_X = FX_X3
        # Delays
        self.SLIDER_DL_TIME_X = FX_X
        self.SLIDER_DL_TIME_Y = self.SLIDER_CH_Y
        self.SLIDER_DL_FEED_X = FX_X2
        self.SLIDER_DL_FEED_Y = self.SLIDER_CH_Y
        self.SLIDER_DL_PAN_X = FX_X3
        self.SLIDER_DL_PAN_Y = self.SLIDER_CH_Y
        self.SLIDER_DL_MIX_X = FX_X4
        self.SLIDER_DL_MIX_Y =  self.SLIDER_CH_Y
        # Gain
        self.SLIDER_GAIN_X = FX_X4
        self.SLIDER_GAIN_Y = self.SLIDER_ATT_Y
        self.SLIDER_PMIX_GAIN_X = self.SY_CUT_X + 10
        self.SLIDER_PMIX_GAIN_Y = self.SLIDER_ATT_Y + 64
        # Lofi
        self.SLIDER_DRIVE_X = FX_X
        self.SLIDER_DRIVE_Y = self.SLIDER_DL_MIX_Y
        self.SLIDER_TAPE_N_X = FX_X2 - 10
        self.SLIDER_TAPE_N_Y = self.SLIDER_DRIVE_Y
        self.SLIDER_LF_TONE_X = FX_X3 - 20
        self.SLIDER_LF_TONE_Y = self.SLIDER_DRIVE_Y 
        self.SLIDER_LF_MIX_X =  FX_X4 - 30
        self.SLIDER_LF_MIX_Y = self.SLIDER_DRIVE_Y 
        # Step limits        
        self.MAX_STP_B_RES_X = int(165 * VISUAL_SCALE)
        self.MAX_STP_B_SUM_X = self.MAX_STP_B_RES_X + 38
        self.MAX_STP_W = int(22 * VISUAL_SCALE)
        self.MAX_STP_H = int(35 * VISUAL_SCALE)
        self.MAX_STP_B_Y = STP_IDX_Y - (self.MAX_STP_H * 0.6)
        # Rand Steps
        self.RAND_B = pygame.Rect(int(550 * VISUAL_SCALE), self.MAX_STP_B_Y, 48, 21)
        
        self.rand_enabled = [False] * 32
        # Waveform button
        self.WF_B = pygame.Rect(self.SY_CUT_X-20, int(50 * VISUAL_SCALE), 90, 20)

        # LFO button
        self.LFO_B = pygame.Rect(self.NOTE_INF_X, int(321 * VISUAL_SCALE), 36, 18)
        self.lfo_btn_enabled = False

        self.test_step = False
        self.cutoff = 800.0
        self.resonance = 0.7
        self.env_decay = 0.3
        self.phase = 0

        self.DURATION = 0.25
        self.slider_att =  [0.05] * 32
        self.slider_dec = [0.25] * 32
        self.slider_sus = [0.1] * 32
        self.slider_rel = 0.01
        self.adsr_press_att = False
        self.adsr_press_dec = False
        self.adsr_press_sus = False
        self.adsr_id = None
        self.adsr_last_y = None

        self.value_cut = [[self.CUT_MAX / 2] * 16 for _ in range(32)]
        self.value_res = [[self.RES_MIN] * 16 for _ in range(32)]

        self.sl_sel_fq = 0
        self.sl_fq_press = False
        self.sl_fq_last_y = 0
        
        self.knobs_cut = 0
        self.knobs_cut_press = False
        self.knob_cut_last_y = 0

        self.knobs_res = 0
        self.knobs_res_press = False
        self.knob_res_last_y = 0

        self.max_steps = [16] * 32
        
        self.fs = 44100
        self.fx_in = np.zeros((Sound.blocksize, 2), dtype=np.float32)
        self.adsr_states = {}    # key: step o note_id, value: dict con fase y contador
        self.active_notes = {}

        self.dl_press_time = False
        self.dl_press_feed = False
        self.dl_press_mix = False
        self.dl_press_pan = False
        self.delay_last_y = 0
        
        self.active_echoes = []  # lista de ecos pendientes
        self.jitter_amt = 0.015  # ± ms >>> 0.0 – 0.005 segundos (0–5 ms)
        self.lfo_depth = 0.01    # 0.0 – 0.010 segundos (0–10 ms)
        self.lfo_rate = 0.1      # 0.05 – 5.0 Hz (súper lento hasta rápido tipo vibrato)
        self.delay_mix = 0.5
        self.delay_time = 3
        self.delay_feed_rp = 10
        self.delay_pan = 0.001   # No puede valer 0

        self.fx_tab = 0 # Controla que caja de efectos ver
        self.default_events()
        self.default_notes()
        
        # Variables para el LFO
        self.lfo_lf_drv_enabled = [False] * 32
        self.lfo_lf_tpe_enabled = [False] * 32
        self.lfo_lf_tone_enabled = [False] * 32
        self.lfo_lf_mix_enabled = [False] * 32
        self.lfo_lf_drive = [0] * 32
        self.lfo_lf_tape = [0] * 32       
        self.lfo_lf_tone = [0] * 32
        self.lfo_lf_mix = [0] * 32
    
        self.lfo_dl_mix_enabled = [False] * 32
        self.lfo_dl_time_enabled = [False] * 32
        self.lfo_dl_feed_enabled = [False] * 32
        self.lfo_dl_pan_enabled = [False] * 32
        self.lfo_dl_mix_num = [0] * 32
        self.lfo_dl_time_num = [0] * 32
        self.lfo_dl_feed_num = [0] * 32
        self.lfo_dl_pan_num = [0] * 32

        self.lfo_attack_num = [0] * 32
        self.lfo_decay_num = [0] * 32
        self.lfo_sustain_num = [0] * 32
        self.lfo_att_enabled = [False] * 32
        self.lfo_dec_enabled = [False] * 32
        self.lfo_sus_enabled = [False] * 32

        self.lfo_ch_rate_enabled = [False] * 32
        self.lfo_ch_depth_enabled = [False] * 32
        self.lfo_ch_mix_enabled = [False] * 32
        self.lfo_ch_depth_num = [0] * 32
        self.lfo_ch_rate_num = [0] * 32
        self.lfo_ch_mix_num = [0] * 32
                        
        self.HPF_X = self.FX_TAB_X + 12
        self.HPF_Y = self.FX_TAB_Y + 55
        self.HPF_MIN = 20
        self.HPF_MAX = 1000
        self.hpf_val = 20
        self.hpf_pressed = False
        self.hpf_last_y = 0

        self.init_lfo_data()
       
              
    def init_lfo_data(self):
        self.lfo_cut_num = [[0] * 16 for _ in range(32)]
        self.lfo_res_num = [[0] * 16 for _ in range(32)]
        self.lfo_cut_enabled = [[False] * 16 for _ in range(32)]
        self.lfo_res_enabled = [[False] * 16 for _ in range(32)]
        self.lfo_cut_targets = [[None]*16 for _ in range(32)]
        self.lfo_res_targets = [[None]*16 for _ in range(32)]

        self.lfo_bt_cut = [None] * 16
        self.lfo_bt_res = [None] * 16

        for step in range(16):
            self.lfo_bt_cut[step] = pygame.Rect(self.SY_CUT_X - 7 + step * (self.RADIUS * 2 + 1), self.SY_CUT_Y - 7, 15, 15)
            self.lfo_bt_res[step] = pygame.Rect(self.SY_RES_X - 7 + step * (self.RADIUS * 2 + 1), self.SY_RES_Y - 7, 15, 15)

    def reset_synth_lfo_targets(self):
        for patts in range(32):
            for step in range(16):
                self.lfo_cut_num[patts][step] = 0
                self.lfo_res_num[patts][step] = 0
                self.lfo_cut_enabled[patts][step] = False
                self.lfo_res_enabled[patts][step] = False
                self.lfo_cut_targets[patts][step] = None
                self.lfo_res_targets[patts][step] = None

        print("✅ Todos los targets LFO del synth fueron reseteados.")

   
    def clear_all_lfo_targets_for_pattern(self, pattern_id, lfos):
        """Limpia TODOS los targets LFO de un pattern antes de cargar un preset"""
        for lfo_obj in lfos:
            if pattern_id in lfo_obj.pattern_targets:
                lfo_obj.pattern_targets[pattern_id].clear()
                
                if not any(lfo_obj.pattern_targets.values()) and lfo_obj in LFO.active_lfos:
                    LFO.active_lfos.remove(lfo_obj)
        
        # ✅ Trabaja con listas (acceso por índice)
        storages = [
            self.lfo_cut_targets,
            self.lfo_res_targets,
        ]
        
        for storage in storages:
            if storage is not None and 0 <= pattern_id < len(storage):
                storage[pattern_id] = [None] * 16  # ✅ Acceso por índice


    def clean_lfo_targets(self, targets_storage, pattern_id, lfo_obj, step_idx):
        #print(f"🔍 clean_lfo_targets llamado: pattern={pattern_id}, step={step_idx}")
        target = targets_storage[pattern_id][step_idx]
        #print(f"🔍 Target obtenido: {target}")
        
        if target is not None:
            #print(f"🔍 Entrando a limpiar...")
            #print(f"🔍 pattern_targets antes: {len(lfo_obj.pattern_targets.get(pattern_id, []))}")
    
            # Llamar a remove_target
            lfo_obj.remove_target_synth_res_cut(target, pattern_id=pattern_id)
            
            #print(f"🔍 pattern_targets después: {len(lfo_obj.pattern_targets.get(pattern_id, []))}")
            
            targets_storage[pattern_id][step_idx] = None

            # Si el LFO ya no tiene ningún target en ese pattern, lo sacamos de la lista global
            if pattern_id not in lfo_obj.pattern_targets or not lfo_obj.pattern_targets[pattern_id]:
                if lfo_obj in LFO.active_lfos:
                    #print(f"🔍 Removiendo LFO de active_lfos")
                    LFO.active_lfos.remove(lfo_obj)
           #else:
           #    print(f"🔍 LFO aún tiene targets en pattern {pattern_id}: {len(lfo_obj.pattern_targets[pattern_id])}")
       #else:
       #    print(f"🔍 Target era None, no hay nada que limpiar")

        return False  
   
    def handle_lfo_knob_click(self, Seq, step_idx, number, set_value_func, lfo_enabled: bool, targets_storage, lfos):
        #from src.jsncodes import debug_prints
        #print(f"🔍 set_value_func type: {type(set_value_func)}")
        #print(f"🔍 set_value_func: {set_value_func}")        
        pattern_id = Seq.patt - 1
        lfo_obj = lfos[number]     
        
        if not lfo_enabled:
           # ✅ Solo step_idx
            target_func = partial(set_value_func, step_idx)
            
            targets_storage[pattern_id][step_idx] = target_func
            
            # ✅ IMPORTANTE: Pasar pattern_id explícitamente
            lfo_obj.add_target_synth_res_cut(target_func, pattern_id=pattern_id)
            
            if lfo_obj not in LFO.active_lfos:
                LFO.active_lfos.append(lfo_obj)
            lfo_enabled = True
        else:
            lfo_enabled = self.clean_lfo_targets(targets_storage, pattern_id, lfo_obj, step_idx)
        
        #debug_prints(self, self.id, f"Asignando valores desde el boton estado {lfo_enabled}")

        return number, lfo_enabled
    

    def handle_buttons_lfo_cut_res_knobs(self, Pestania, pygame, Seq, lfos):
        if not Pestania.confirm_close and Pestania.synth[self.id] and self.lfo_btn_enabled:
            pos = pygame.mouse.get_pos()
            
            for step in range(16):
                if self.lfo_bt_cut[step].collidepoint(pos) and pygame.mouse.get_pressed()[0]:  # Click izquierdo
                    self.lfo_cut_num[Seq.patt -1][step], self.lfo_cut_enabled[Seq.patt -1][step] = self.handle_lfo_knob_click(Seq, step, self.lfo_cut_num[Seq.patt -1][step], self.set_lfo_cut_step, self.lfo_cut_enabled[Seq.patt -1][step], self.lfo_cut_targets, lfos)
                
                elif self.lfo_bt_res[step].collidepoint(pos) and pygame.mouse.get_pressed()[0]:  
                    self.lfo_res_num[Seq.patt -1][step], self.lfo_res_enabled[Seq.patt -1][step] = self.handle_lfo_knob_click(Seq, step, self.lfo_res_num[Seq.patt -1][step], self.set_lfo_res_step, self.lfo_res_enabled[Seq.patt -1][step], self.lfo_res_targets, lfos)
                

                if self.lfo_bt_cut[step].collidepoint(pos) and pygame.mouse.get_pressed()[2]:  # Click derecho
                    self.lfo_cut_enabled[Seq.patt -1][step] = self.clean_lfo_targets(self.lfo_cut_targets, Seq.patt -1, lfos[self.lfo_cut_num[Seq.patt -1][step]], step)
                    self.lfo_cut_num[Seq.patt -1][step] = (self.lfo_cut_num[Seq.patt -1][step] + 1) % 8
                     
                elif self.lfo_bt_res[step].collidepoint(pos) and pygame.mouse.get_pressed()[2]: 
                    self.lfo_res_enabled[Seq.patt -1][step] = self.clean_lfo_targets(self.lfo_res_targets, Seq.patt -1, lfos[self.lfo_res_num[Seq.patt -1][step]], step)
                    self.lfo_res_num[Seq.patt -1][step] = (self.lfo_res_num[Seq.patt -1][step] + 1) % 8
                   
                 

                
        
    def default_events(self):
        self.NUM_EVENTOS = 16                 # Crear una lista de sefl.largo eventos únicos
        self.EVENT_N_SUP = [pygame.USEREVENT + i for i in range(1, self.NUM_EVENTOS + 1)]
        self.EVENT_N_INF = [pygame.USEREVENT + i for i in range(1, self.NUM_EVENTOS + 1)]
        self.active_n_sup = [False] * self.NUM_EVENTOS   # Para controlar los canales activos
        self.active_n_inf = [False] * self.NUM_EVENTOS   # Para controlar los canales activos
        self.EV_STEP_RES = pygame.USEREVENT
        self.EV_STEP_SUM = pygame.USEREVENT
        self.act_stp_res = False
        self.act_stp_sum = False

        self.EV_LFO_B = pygame.USEREVENT + 50
        self.act_evlfo = False

    def synth_logo_image(self, pos_x, pos_y, size_x, size_y, screen):       
        self.pic_scale = pygame.transform.scale(self.pic_synth, (size_x, size_y))  # Se pasa como tupla
        self.pic_rec = self.pic_scale.get_rect(center=(pos_x, pos_y))  # Se usa pic_scale en lugar de pic
        screen.blit(self.pic_scale, self.pic_rec)
       
    def default_notes(self):
        # Generamos todas las notas
        self.NOTE_FREQ = self.generate_note_frequencies()

        # Me quedo con el rango que quiero usar (C1..C5 en este caso)
        self.NOTES = [n for n in self.NOTE_FREQ.keys() if n[-1] in "12345"]

        # Ordenar bien las notas en escala
        order = ["c","c#","d","d#","e","f","f#","g","g#","a","a#","b"]
        self.NOTES = sorted(self.NOTES, key=lambda n: (int(n[-1]), order.index(n[:-1])))

        # Índice de nota actual (empezamos en C3 por ejemplo)
        self.current_index = self.NOTES.index("c3")
        self.patt_notes_fq = [[self.current_index] * 16 for _ in range(32)]
    
    # OSCILADOR TB-303 # ───────────────────────────────
    def osc_saw(self, freq, phase, samplerate, length):
        t = (np.arange(length) + phase) / samplerate
        wave = 2.0 * (t * freq - np.floor(0.5 + t * freq))
        new_phase = (phase + length) % samplerate
        return wave, new_phase
    
        
    def highpass_filter_mono(self, wave, cutoff_hz, sample_rate=44100, order=4):
        """
        wave       : numpy array mono
        cutoff_hz  : frecuencia de corte real (20 - 4000 Hz)
        sample_rate: frecuencia de muestreo
        order      : orden del filtro (default 4)
        """
        nyq = 0.5 * sample_rate
        normal_cutoff = cutoff_hz / nyq
        b, a = butter(order, normal_cutoff, btype='high', analog=False)
        y = lfilter(b, a, wave)
        return y

    def osc_square_analog(self, freq, phase, samplerate, length, detune=0.002):
        """  Onda cuadrada tipo TB-303 analógica con duty que varía suavemente dentro de cada step.  """
        #print("Sq Analog")
        t = (np.arange(length, dtype=np.float64) + phase) / samplerate

        # Creamos un pequeño LFO de duty que varía entre 0.5-detune y 0.5+detune
        lfo = np.linspace(-detune, detune, length)  # lineal a lo largo del bloque
        duty = 0.5 + lfo + np.random.uniform(-detune/4, detune/4)  # un poco de random encima

        # Limitamos duty entre 0.0 y 1.0
        duty = np.clip(duty, 0.0, 1.0)

        # Square base con duty variable
        square = np.where((np.mod(t * freq, 1.0)) < duty, 0.5, -0.5)

        # Bordes suavizados tipo slew-rate
        smooth_kernel = np.hanning(5)
        smooth_kernel /= smooth_kernel.sum()
        square = np.convolve(square, smooth_kernel, mode="same")

        new_phase = (phase + length) % samplerate
        return square, new_phase


    
    # OSCILADOR REBIRTH-303 (Square digital puro) ───────────────────────────────
    def osc_square_digital(self, freq, phase, samplerate, length):
        #print("Square Digital")
        t = (np.arange(length) + phase) / samplerate
        wave = np.sign(np.sin(2.0 * np.pi * freq * t))  # ±1 duro, estilo ReBirth
        new_phase = (phase + length) % samplerate
        return wave, new_phase

    def osc_waveform(self, freq, phase, samplerate, length):
        if self.waveform == 0:
            return self.osc_saw(freq, phase, samplerate, length)
        elif self.waveform == 1:
            return self.osc_square_analog(freq, phase, samplerate, length)
        else:
            return self.osc_square_digital(freq, phase, samplerate, length)


    def generate_note_frequencies(self):
        notes = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]
        NOTE_FREQ = {}
        A4_index = notes.index("a") + 4 * 12  # referencia A4
        for octave in range(0, 7):  # C0 hasta B6
            for i, note in enumerate(notes):
                n = i + octave * 12 - A4_index
                freq = 440 * (2 ** (n / 12))
                NOTE_FREQ[f"{note}{octave}"] = round(freq, 2)
        return NOTE_FREQ
    

    def draw_lfo_button(self, screen, font):
        txt_color = "black" if self.lfo_btn_enabled else "white"
        text = font.render("LFOs", True, txt_color)
        color = "red" if self.act_evlfo else (40, 40, 40)
        pygame.draw.rect(screen, color, self.LFO_B)
        screen.blit(text, (self.LFO_B.x + 5, self.LFO_B.y + 4))

    def handle_lfo_button(self, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            pos = pygame.mouse.get_pos()
            if self.LFO_B.collidepoint(pos):
                self.lfo_btn_enabled = not self.lfo_btn_enabled
                
                if self.lfo_btn_enabled:
                    pygame.time.set_timer(self.EV_LFO_B, 500)  # cada 200 ms
                    self.act_evlfo = True
                    #print("Señalero activado")
                else:
                    pygame.time.set_timer(self.EV_LFO_B, 0)  # 0 desactiva el timer
                    self.act_evlfo = False  # apaga la luz
                    #print("Señalero desactivado")


    def draw_waveform_button(self, screen, font, Color):
        text = font.render("Waveform", True, Color.w)
        screen.blit(text, (self.WF_B.x + 2, self.WF_B.y - 14))
        if self.waveform == 0:
            text = font.render("Digital SAW", True, "red")
        elif self.waveform == 1:
            text = font.render("Square Analog", True, "yellow")
        elif self.waveform == 2:
            text = font.render("Square Digital", True, (0, 255, 0))
        
        pygame.draw.rect(screen, (40, 40, 40), self.WF_B)
        screen.blit(text, (self.WF_B.x + 4, self.WF_B.y + 5))    

    # All functions of events of mousedown(click)    
    def handle_global_mousebutton_click(self, pygame, Pestania, Seq, Sound, Patt, pos, lfos):
        self.handle_steps(pos, Pestania, Patt, Seq, Sound)
        self.handle_note_buttons_click(pygame, pos, Pestania, Seq, Sound, Patt)
        self.handle_sliders_adsr_click(Pestania, Seq, pygame, lfos)
        self.handle_limit_step_buttons(pos, Pestania, Seq)
        self.handle_chorus_click(Pestania, Seq, lfos)
        self.handle_delay_click(Pestania, Seq, lfos)
        self.handle_chorus_enabled(Pestania)
        self.handle_delay_enabled(Pestania)
        self.handle_lofi_enabled(Pestania)
        self.handle_sliders_lofi_click(Pestania, Seq, lfos)
        self.handle_gain_click(Pestania)
        self.handle_fx_tab_button(Pestania)
        self.handle_rand_step_button(Pestania, Seq)
        self.handle_waveform_button(Pestania)
        self.handle_lfo_button(Pestania)
        self.handle_buttons_lfo_cut_res_knobs(Pestania, pygame, Seq, lfos)
        self.handle_hpf_knob_click(pygame, Pestania)

        if not self.lfo_btn_enabled:
            self.handle_cut_knobs_click(pygame, pos, Pestania)
            self.handle_res_knobs_click(pygame, pos, Pestania)

    # All functions of events of mousemotion(drag)
    def handle_global_mousebutton_drag(self, pygame, Pestania, Seq):    
        self.handle_sliders_adsr_drag(Pestania, Seq)
        self.handle_slider_chorus_drag(Pestania)
        self.handle_slider_delay_drag(Pestania)
        self.handle_sliders_lofi_drag(Pestania)
        self.handle_gain_drag(Pestania)
        self.handle_hpf_knob_drag(pygame, Pestania)

        if not self.lfo_btn_enabled:
            self.handle_cut_knobs_drag(Pestania, Seq)
            self.handle_res_knobs_drag(Pestania, Seq)

    def handle_waveform_button(self, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            pos = pygame.mouse.get_pos()
            if self.WF_B.collidepoint(pos):
                self.waveform = (self.waveform + 1) % 3
                print("Selected waveform ", self.waveform)

    def handle_rand_step_button(self, Pestania, Seq):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            pos = pygame.mouse.get_pos()
            if self.RAND_B.collidepoint(pos):
                self.rand_enabled[Seq.patt-1] = not self.rand_enabled[Seq.patt-1]
                print("Rand step enabled click: ", self.rand_enabled[Seq.patt-1])

    def draw_rand_step_button(self, screen, font, Color, Seq):
        color = Color.rand if self.rand_enabled[Seq.patt-1] else (40, 40 ,40)
        pygame.draw.rect(screen, color, self.RAND_B)
        text = font.render(f"Random", True, "black" if self.rand_enabled[Seq.patt-1] else "white")
        screen.blit(text, (self.RAND_B.x + 6, self.RAND_B.y + 5))

    def draw_limit_steps_buttons(self, Seq, font, font_bold2, Color, screen):
        display = self.max_steps[Seq.patt -1]
        text = font_bold2.render(f"{display}", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_SUM_X - (self.MAX_STP_W + 2) ,self.MAX_STP_B_Y + 5))
        
        color_res = (255, 40, 40) if self.act_stp_res else (40, 40, 40)
        color_sum = (255, 40, 40) if self.act_stp_sum else (40, 40, 40)
        
        pygame.draw.rect(screen, color_res, (self.MAX_STP_B_RES_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H))
        pygame.draw.rect(screen, color_sum, (self.MAX_STP_B_SUM_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H))
        text = font.render(f"-", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_RES_X + 5 ,self.MAX_STP_B_Y + 5))
        text = font.render(f"+", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_SUM_X + 5 ,self.MAX_STP_B_Y + 5))

    def handle_limit_step_buttons(self, pos, Pestania, Seq):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            step_res = pygame.Rect(self.MAX_STP_B_RES_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H)
            step_sum = pygame.Rect(self.MAX_STP_B_SUM_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H)
            if step_res.collidepoint(pos) and self.max_steps[Seq.patt -1] > 1:
                self.act_stp_res = True
                pygame.time.set_timer(self.EV_STEP_RES, 200)  # Apagar después de --ms
                self.max_steps[Seq.patt -1] -= 1
            if step_sum.collidepoint(pos) and self.max_steps[Seq.patt -1] < 16:
                self.act_stp_sum = True
                pygame.time.set_timer(self.EV_STEP_SUM, 200) 
                self.max_steps[Seq.patt -1] += 1

    def draw_notes_buttons(self, font, Color, screen, Seq, Patt):
        text = font.render(f"Notes", True, Color.w)
        screen.blit(text, (self.SY_CUT_X - 5 ,self.NOTE_SUP_Y - 15))
        limit = self.max_steps[Seq.patt -1]
        alpha_color = (*Color.inactive_steps, self.TRANSPARENT)
        
        for step in range(16):
            if step < limit:
                nota_txt = self.NOTES[self.patt_notes_fq[Seq.patt -1][step]] # Segun el numero de nota convierte al texto
                idx = self.check_step_synth_id(Seq)               
                if step == idx:
                    note_color = Color.r
                else:
                    note_color = "gray"

                if Patt.mtx_synth[Seq.patt - 1][self.id][step] == 1: 
                    text = font.render(f"{nota_txt}", True, note_color)
                    screen.blit(text, (self.NOTE_INF_X + step * (self.NOTE_W + 10),self.NOTE_INF_Y - 15))
                    
                    color_sup = (255, 40, 40) if self.active_n_sup[step] else (40, 40, 40)
                    color_inf = (245, 30, 30) if self.active_n_inf[step] else (30, 30, 30)
                    pygame.draw.rect(screen, color_sup, (self.NOTE_SUP_X + step * (self.NOTE_W + 10), self.NOTE_SUP_Y, self.NOTE_W, self.NOTE_H))
                    pygame.draw.rect(screen, color_inf, (self.NOTE_INF_X + step * (self.NOTE_W + 10), self.NOTE_INF_Y, self.NOTE_W, self.NOTE_H))
                else:
                    self.draw_rect_alpha(screen, alpha_color, (self.NOTE_SUP_X + step * (self.NOTE_W + 10), self.NOTE_SUP_Y, self.NOTE_W, self.NOTE_H))
                    self.draw_rect_alpha(screen, alpha_color, (self.NOTE_INF_X + step * (self.NOTE_W + 10), self.NOTE_INF_Y, self.NOTE_W, self.NOTE_H))                

            else:
               
                self.draw_rect_alpha(screen, alpha_color, (self.NOTE_SUP_X + step * (self.NOTE_W + 10), self.NOTE_SUP_Y, self.NOTE_W, self.NOTE_H))
                self.draw_rect_alpha(screen, alpha_color, (self.NOTE_INF_X + step * (self.NOTE_W + 10), self.NOTE_INF_Y, self.NOTE_W, self.NOTE_H))

            text = font.render(f"+", True, "white")
            screen.blit(text, (self.NOTE_INF_X + 3 + step * (self.NOTE_W + 10),self.NOTE_SUP_Y - 1))
            text = font.render(f"-", True, "white")
            screen.blit(text, (self.NOTE_INF_X + 3 + step * (self.NOTE_W + 10),self.NOTE_INF_Y - 1))

    def test_step_function(self, step_idx, Seq, Sound, Patt):
        from src.handle import restart_audio_stream

        if self.test_play and Patt.mtx_synth[Seq.patt - 1][self.id][step_idx] == 1 and not Seq.playing:
            restart_audio_stream()
            temp_delay = self.delay_enabled
            self.delay_enabled = False # Quitamos el delay antes de probar

            self.play_synth(step_idx, Seq, Sound, 0, 0)
            self.test_step = False

            if temp_delay == True: # Si antes estaba activo el delay lo volvemos activar
                self.delay_enabled = True
       

    def handle_note_buttons_click(self, pygame, pos, Pestania, Seq, Sound, Patt):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            for step in range(16):
                rec_sum = pygame.Rect(self.NOTE_SUP_X + step * (self.NOTE_W + 10), self.NOTE_SUP_Y, self.NOTE_W, self.NOTE_H)
                rec_res = pygame.Rect(self.NOTE_INF_X + step * (self.NOTE_W + 10), self.NOTE_INF_Y, self.NOTE_W, self.NOTE_H)

                if rec_sum.collidepoint(pos) and self.patt_notes_fq[Seq.patt -1][step] < len(self.NOTES) - 1:
                    self.patt_notes_fq[Seq.patt -1][step] += 1
                    self.active_n_sup[step] = True
                    pygame.time.set_timer(self.EVENT_N_SUP[step], 200)  # Apagar después de --ms
                    self.test_play = True
                    self.test_step_function(step, Seq, Sound, Patt)
                    print("Current note ", self.patt_notes_fq[Seq.patt -1][step], " step ", step)
                
                if rec_res.collidepoint(pos) and self.patt_notes_fq[Seq.patt -1][step] > 0:
                    self.patt_notes_fq[Seq.patt -1][step] -= 1
                    self.active_n_inf[step] = True
                    pygame.time.set_timer(self.EVENT_N_INF[step], 200)  # Apagar después de -ms
                    self.test_play = True
                    self.test_step_function(step, Seq, Sound, Patt)
                    print("Current note ", self.patt_notes_fq[Seq.patt -1][step], " step ", step)
    

    def event_reset(self, event): # Eventos de color de botones 
        # En tu loop de eventos
        if event.type == self.EV_LFO_B and self.lfo_btn_enabled:
            # Alterna la luz cada 500 ms
            self.act_evlfo = not self.act_evlfo
            #print("ON" if self.act_evlfo else "OFF")
         

        for step in range(16):
            if event.type == self.EVENT_N_SUP[step]:
                self.active_n_sup[step] = False
                pygame.time.set_timer(self.EVENT_N_SUP[step], 0)
            
            if event.type == self.EVENT_N_INF[step]:
                self.active_n_inf[step] = False
                pygame.time.set_timer(self.EVENT_N_INF[step], 0)

        if event.type == self.EV_STEP_RES:
            self.act_stp_res = False
            pygame.time.set_timer(self.EV_STEP_RES, 0)
            
        if event.type == self.EV_STEP_SUM:
            self.act_stp_sum = False
            pygame.time.set_timer(self.EV_STEP_SUM, 0)
            
          
                  
    def chorus(self, mono, fs, rate=0.25, depth=20, mix=0.5):
        if self.chorus_enabled:
            n = len(mono)
            t = np.arange(n) / fs
            delay = (np.sin(2 * np.pi * rate * t) * depth / 1000 * fs).astype(int)
            
            # Índices ajustados
            idx = np.clip(np.arange(n) - delay, 0, n-1)
            
            # Efecto chorus (wet)
            L = mono + 0.5 * mono[idx]
            R = mono + 0.5 * mono[idx[::-1]]  # desfase para canal R
            wet = np.stack((L, R), axis=1)

            # Señal dry duplicada en L y R
            dry = np.column_stack([mono, mono])

            # Mezcla final: (1 - mix) * dry + mix * wet
            stereo = (1 - mix) * dry + mix * wet
        else:
            stereo = np.column_stack([mono, mono])

        return stereo


    def apply_adsr(self, wave, attack, decay, sustain, release, fs, duration):
        n = len(wave)
        env = np.ones(n)

        attack = min(attack, decay, duration)
        decay  = min(decay, duration)
        release= min(release, duration)

        # ataque
        attack_samples = max(1, int(attack * fs))
        env[:attack_samples] = np.linspace(0, 1, attack_samples)

        # decay
        decay_samples = max(1, int(decay * fs))
        start = attack_samples
        end = min(attack_samples + decay_samples, n)
        env[start:end] = np.linspace(1, sustain, end-start)

        # sustain
        if end < n - 1:
            env[end:n-int(release*fs)] = sustain

        # release
        release_samples = min(int(release * fs), n)
        if release_samples > 0:
            env[-release_samples:] = np.linspace(sustain, 0, release_samples)

        return wave * env
    
    
    def apply_svf(self, signal, fs, cutoff, resonance):
        
        f = 2 * np.sin(np.pi * cutoff / fs)
        q = 1 - resonance
        low, band = 0.0, 0.0
        out = np.zeros_like(signal)
        
        for i, sample in enumerate(signal):
            high = sample - low - q * band
            band += f * high
            low += f * band
            out[i] = low
        return out

    
    def play_synth(self, step, Seq, Sound, current_time, step_duration):
        duration = self.DURATION
        volume = self.gain
        fs = self.fs
        length = int(fs * duration)
        if length <= 0:
            return

        # Nota y parámetros
        nota_actual = self.NOTES[self.patt_notes_fq[Seq.patt -1][step]]
        freq = self.NOTE_FREQ[nota_actual]
        cutoff = self.value_cut[Seq.patt -1][step]
        resonance = self.value_res[Seq.patt -1][step]

        # --- 1. Generar onda base (mono) ---
        wave, self.phase = self.osc_waveform(freq=freq, phase=self.phase, samplerate=fs, length=length)

        wave = self.highpass_filter_mono(wave, self.hpf_val, fs)

        # --- 2. Envelope ADSR (robusta) ---
        wave = self.apply_adsr(wave, self.slider_att[Seq.patt -1], self.slider_dec[Seq.patt -1], self.slider_sus[Seq.patt -1], self.slider_rel, fs, duration)

        # --- 3. Filtro estilo 303 ---
        wave = self.apply_svf(wave, fs, cutoff, resonance)

        # --- 4. Chorus (devuelve estéreo) ---
        stereo = self.chorus(wave, fs, self.chorus_rate, self.chorus_depth, self.chorus_mix)  # ahora debe devolver (N,2)

        stereo = apply_lofi_tape(self.lofi_fx_enabled, 0, stereo, self.drive, self.tape_noise, self.lowpass_coeff, self.bit_depth, self.lofi_mix, self.lofi_tone)

        # --- 5. Clipping y volumen ---
        stereo = np.clip(stereo * volume * Seq.m_vol, -1.0, 1.0).astype(np.float32)

        # Agregar a lista de sonidos activos
        Sound.active_sounds.append((stereo, fs, 0))

        # --- 8. Guardar ecos externos ---
        self.save_delay(stereo, fs, current_time, step_duration)
    
    
    def save_delay(self, stereo, fs, current_time, step_duration):
        if not self.delay_enabled:
            return
      
        mix = self.delay_mix                             # volumen del primer eco
        step_despues = int(self.delay_time) + 1          # cada cuántos steps, time sync + 1 no puede valer 0 por el slider
        feed_mix = mix * 0.15                            # Dar un poco mas de duracion segun el mix
        feedback = random.uniform(0.45 + feed_mix, 0.50 + feed_mix)      # cuánto baja el volumen en cada eco
        feedback_stp_left = int(self.delay_feed_rp) + 1  # cantidad de repeticiones + 1 no puede valer 0 por el slider

        self.active_echoes.append({
            "stereo": stereo.copy(),
            "fs": fs,
            "volume": mix,
            "feedback": feedback,
            "repeats_left": feedback_stp_left,
            "next_time": current_time + step_duration * step_despues,
            "step_interval": step_duration * step_despues,
            # Estado del LFO
            "lfo_phase": random.uniform(0, 2 * math.pi),
            })

    def apply_pan(self, mono_signal, pan):
        """ mono_signal: array 1D  pan: -1.0 (L) ... 0.0 (C) ... +1.0 (R)        """
        left = mono_signal * math.cos((pan + 1) * math.pi / 4)
        right = mono_signal * math.sin((pan + 1) * math.pi / 4)
        return np.stack([left, right], axis=1)   # (n, 2)

    def check_convert_to_mono(self, st_input):
        echo = st_input["stereo"] if isinstance(st_input, dict) else st_input

        if isinstance(echo, np.ndarray):
            if echo.ndim == 2:
                # Caso (2, n) → 2 filas (L, R)
                if echo.shape[0] == 2 and echo.shape[1] != 2:
                    mono = np.mean(echo, axis=0)
                # Caso (n, 2) → 2 columnas (L, R)
                elif echo.shape[1] == 2:
                    mono = np.mean(echo, axis=1)
                else:
                    raise ValueError(f"Formato de estéreo no reconocido: {echo.shape}")
            elif echo.ndim == 1:
                # Ya es mono
                mono = echo
            else:
                raise ValueError(f"Dimensión de señal no soportada: {echo.ndim}")
        else:
            raise TypeError("Entrada no es un np.ndarray válido")

        return mono

    
    def process_audio(self, current_time, Sound):
        if self.delay_enabled:
            for echo in list(self.active_echoes):
                if current_time >= echo["next_time"]:
                    
                    mono = self.check_convert_to_mono(echo)
                    pan = random.uniform(-1.0 * self.delay_pan, 1.0 * self.delay_pan) 
                    stereo = self.apply_pan(mono, pan)
                    #print("Señal mono ", mono, " señal stereo ", stereo)

                    self.play_echo(stereo, echo["fs"], echo["volume"], Sound)

                    # preparar siguiente eco
                    echo["volume"] *= echo["feedback"]
                    echo["repeats_left"] -= 1

                    # --- Variación humana ---
                    jitter = random.uniform(-self.jitter_amt, self.jitter_amt)

                    # Wow & flutter con LFO
                    lfo_offset = math.sin(echo["lfo_phase"]) * self.lfo_depth

                    # avanzar fase del LFO
                    echo["lfo_phase"] += 2 * math.pi * self.lfo_rate * echo["step_interval"]
                    if echo["lfo_phase"] > 2 * math.pi:
                        echo["lfo_phase"] -= 2 * math.pi

                    # siguiente tiempo del eco
                    echo["next_time"] += echo["step_interval"] + jitter + lfo_offset
                    
                    if echo["repeats_left"] <= 0:
                        self.active_echoes = [e for e in self.active_echoes if e is not echo]
                
        
     
        
    # Reproduce un eco ya preparado
    def play_echo(self, stereo, fs, volume, Sound):
        echo = np.clip(stereo * volume, -1.0, 1.0).astype(np.float32)
        Sound.active_sounds.append((echo, fs, 0))



    def draw_lofi_enabled(self, screen):
        if self.fx_tab == 2:
            color = (0, 255, 0) if self.lofi_fx_enabled[0] else (40, 40, 40)
            pygame.draw.circle(screen, color, (self.SLIDER_DRIVE_X + 37, self.SLIDER_DRIVE_Y - 29), 4)

    def handle_lofi_enabled(self, Pestania):
        if self.fx_tab == 2 and Pestania.synth[self.id] and not Pestania.confirm_close:            
            rect = pygame.Rect(self.SLIDER_DRIVE_X + 37, self.SLIDER_DRIVE_Y - 36, 18, 11)
            pos = pygame.mouse.get_pos()
            if rect.collidepoint(pos):
                self.lofi_fx_enabled[0] = not self.lofi_fx_enabled[0]
            

    def draw_delay_enabled(self, screen):
        if self.fx_tab == 1:
            color = (0, 255, 0) if self.delay_enabled else (40, 40, 40)
            pygame.draw.circle(screen, color, (self.SLIDER_DL_TIME_X + 37, self.SLIDER_DL_TIME_Y - 29), 4)

    def handle_delay_enabled(self, Pestania):
        if self.fx_tab == 1 and Pestania.synth[self.id] and not Pestania.confirm_close:            
            rect = pygame.Rect(self.SLIDER_DL_TIME_X + 37, self.SLIDER_DL_TIME_Y - 36, 18, 11)
            pos = pygame.mouse.get_pos()
            if rect.collidepoint(pos):
                self.delay_enabled = not self.delay_enabled
            

          
    def draw_chorus_enabled(self, screen):
        if self.fx_tab == 0: # 0 Para dibujar el chorus
            color = (0, 255, 0) if self.chorus_enabled else (40, 40, 40)
            pygame.draw.circle(screen, color, (self.SLIDER_CH_DEPTH_X + 7, self.SLIDER_CH_Y - 29), 4)
                   

    def handle_chorus_enabled(self, Pestania):
        if self.fx_tab == 0 and Pestania.synth[self.id] and not Pestania.confirm_close:        
            rect = pygame.Rect(self.SLIDER_CH_DEPTH_X + 4, self.SLIDER_CH_Y - 36, 18, 11)
            pos = pygame.mouse.get_pos()
            if rect.collidepoint(pos):
                self.chorus_enabled = not self.chorus_enabled
            

    def handle_sliders_lofi_drag(self, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            if self.fx_tab == 2:
                self.drive, self.last_lofi_y = self.handle_drag_one_slider(self.drive, self.MIN_DRIVE, self.MAX_DRIVE, self.drive_pressed, self.last_lofi_y, "Drive value ")
                self.tape_noise, self.last_lofi_y = self.handle_drag_one_slider(self.tape_noise, self.MIN_TAPE_N, self.MAX_TAPE_N, self.tape_n_press, self.last_lofi_y, "Tape noise value ")
                self.lofi_tone, self.last_lofi_y = self.handle_drag_one_slider(self.lofi_tone, self.MIN_LF_TONE, self.MAX_LF_TONE, self.lf_tone_pressed, self.last_lofi_y, "Lofi Tone value ")
                self.lofi_mix, self.last_lofi_y = self.handle_drag_one_slider(self.lofi_mix, self.MIN_LF_MIX, self.MAX_LF_MIX, self.lf_mix_pressed, self.last_lofi_y, "Lofi Mix value ")
            


    def handle_sliders_lofi_click(self, Pestania, Seq, lfos):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
           
            if self.fx_tab == 2:       
                self.last_lofi_y, self.drive_pressed = self.handle_one_slider_click("Click Lofi Drive", self.drive, self.MAX_DRIVE, self.SLIDER_DRIVE_X, self.SLIDER_DRIVE_Y, self.last_lofi_y)
                self.last_lofi_y, self.tape_n_press = self.handle_one_slider_click("Click Lofi Tape noise", self.tape_noise, self.MAX_TAPE_N, self.SLIDER_TAPE_N_X, self.SLIDER_TAPE_N_Y, self.last_lofi_y)
                self.last_lofi_y, self.lf_tone_pressed = self.handle_one_slider_click("Click Lofi Tone", self.lofi_tone, self.MAX_LF_TONE, self.SLIDER_LF_TONE_X, self.SLIDER_LF_TONE_Y, self.last_lofi_y)
                self.last_lofi_y, self.lf_mix_pressed = self.handle_one_slider_click("Click Lofi Mix", self.lofi_mix, self.MAX_LF_MIX, self.SLIDER_LF_MIX_X, self.SLIDER_LF_MIX_Y, self.last_lofi_y)

                if self.lfo_btn_enabled:
                    self.lfo_lf_mix[Seq.patt -1], self.lfo_lf_mix_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_LF_MIX_X, self.SLIDER_LF_MIX_Y, self.lfo_lf_mix[Seq.patt -1], self.set_lfo_lofi_mix, self.lfo_lf_mix_enabled[Seq.patt -1])
                    self.lfo_lf_drive[Seq.patt -1], self.lfo_lf_drv_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DRIVE_X, self.SLIDER_LF_MIX_Y, self.lfo_lf_drive[Seq.patt -1], self.set_lfo_lofi_drive, self.lfo_lf_drv_enabled[Seq.patt -1])
                    self.lfo_lf_tape[Seq.patt -1], self.lfo_lf_tpe_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_TAPE_N_X, self.SLIDER_LF_MIX_Y, self.lfo_lf_tape[Seq.patt -1], self.set_lfo_lofi_tape, self.lfo_lf_tpe_enabled[Seq.patt -1])
                    self.lfo_lf_tone[Seq.patt -1], self.lfo_lf_tone_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_LF_TONE_X, self.SLIDER_LF_MIX_Y, self.lfo_lf_tone[Seq.patt -1], self.set_lfo_lofi_tone, self.lfo_lf_tone_enabled[Seq.patt -1])
                 

    def draw_sliders_lofi(self, font_bold, Color, screen, Seq):
        if self.fx_tab == 2:
            self.draw_fx_title(screen, font_bold, "Lofi", Color, self.SLIDER_DRIVE_X, self.SLIDER_DRIVE_Y)
            self.draw_one_slider(0.3, 0.7, "Drive", self.SLIDER_DRIVE_X, self.SLIDER_DRIVE_Y, self.drive, self.MAX_DRIVE, font_bold, screen, Color, self.lfo_lf_drv_enabled[Seq.patt-1], self.lfo_lf_drive[Seq.patt-1])
            self.draw_one_slider(0.3, 0.7, "Noise", self.SLIDER_TAPE_N_X, self.SLIDER_TAPE_N_Y, self.tape_noise, self.MAX_TAPE_N, font_bold, screen, Color, self.lfo_lf_tpe_enabled[Seq.patt-1], self.lfo_lf_tape[Seq.patt-1])
            self.draw_one_slider(0.3, 0.7, "Tone", self.SLIDER_LF_TONE_X, self.SLIDER_LF_TONE_Y, self.lofi_tone, self.MAX_LF_TONE, font_bold, screen, Color, self.lfo_lf_tone_enabled[Seq.patt-1], self.lfo_lf_tone[Seq.patt-1])
            self.draw_one_slider(0.3, 0.7, "Mix", self.SLIDER_LF_MIX_X, self.SLIDER_LF_MIX_Y, self.lofi_mix, self.MAX_LF_MIX, font_bold, screen, Color, self.lfo_lf_mix_enabled[Seq.patt-1], self.lfo_lf_mix[Seq.patt-1])
     
            self.draw_slider_mouse_text_value(self.drive_pressed, self.drive, screen, font_bold)
            self.draw_slider_mouse_text_value(self.tape_n_press, self.tape_noise, screen, font_bold)
            self.draw_slider_mouse_text_value(self.lf_tone_pressed, self.lofi_tone, screen, font_bold)
            self.draw_slider_mouse_text_value(self.lf_mix_pressed, self.lofi_mix, screen, font_bold)
         

    def handle_sliders_adsr_drag(self, Pestania, Seq):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            self.slider_att[Seq.patt -1], self.adsr_last_y = self.handle_drag_one_slider(self.slider_att[Seq.patt -1], self.ATT_MIN, self.ATT_MAX, self.adsr_press_att, self.adsr_last_y, "Attack value ")
            self.slider_dec[Seq.patt -1], self.adsr_last_y = self.handle_drag_one_slider(self.slider_dec[Seq.patt -1], self.DEC_MIN, self.DEC_MAX, self.adsr_press_dec, self.adsr_last_y, "Decay value ")
            self.slider_sus[Seq.patt -1], self.adsr_last_y = self.handle_drag_one_slider(self.slider_sus[Seq.patt -1], self.SUS_MIN, self.SUS_MAX, self.adsr_press_sus, self.adsr_last_y, "Sustain value ")
   

    def handle_sliders_adsr_click(self, Pestania, Seq, pygame, lfos):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
         
            self.adsr_last_y, self.adsr_press_att = self.handle_one_slider_click("Click Attack", self.slider_att[Seq.patt -1], self.ATT_MAX, self.SLIDER_ATT_X, self.SLIDER_ATT_Y, self.adsr_last_y)
            self.adsr_last_y, self.adsr_press_dec = self.handle_one_slider_click("Click Decay", self.slider_dec[Seq.patt -1], self.DEC_MAX, self.SLIDER_DEC_X, self.SLIDER_DEC_Y, self.adsr_last_y)
            self.adsr_last_y, self.adsr_press_sus = self.handle_one_slider_click("Click Sustain", self.slider_sus[Seq.patt -1], self.SUS_MAX, self.SLIDER_SUS_X, self.SLIDER_SUS_Y, self.adsr_last_y)
            
            if self.lfo_btn_enabled:              
                self.lfo_attack_num[Seq.patt -1], self.lfo_att_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_ATT_X, self.SLIDER_ATT_Y, self.lfo_attack_num[Seq.patt -1], self.set_lfo_attack, self.lfo_att_enabled[Seq.patt -1])
                self.lfo_decay_num[Seq.patt -1], self.lfo_dec_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DEC_X, self.SLIDER_DEC_Y, self.lfo_decay_num[Seq.patt -1], self.set_lfo_decay, self.lfo_dec_enabled[Seq.patt -1])
                self.lfo_sustain_num[Seq.patt -1], self.lfo_sus_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_SUS_X, self.SLIDER_SUS_Y, self.lfo_sustain_num[Seq.patt -1], self.set_lfo_sustain, self.lfo_sus_enabled[Seq.patt -1])




  

    def handle_mouse_up(self): # Cuando se suelta el boton del raton
        #print("Se solto el boton")
        self.sl_fq_press = False
        self.sl_sel_fq = 0
        self.knobs_cut_press = False
        self.knobs_cut = 0
        self.knobs_res_press = False
        self.knobs_res = 0
        self.adsr_id = 99
        self.adsr_press_dec = False
        self.adsr_press_att = False
        self.adsr_press_sus = False
        self.ch_rate_press = False
        self.ch_depth_press = False
        self.ch_mix_press = False
        self.gain_pressed = False
        self.gain_last_y = 0
        self.test_step = False
        self.dl_press_time = False
        self.dl_press_feed = False
        self.dl_press_mix = False
        self.dl_press_pan = False
        self.delay_last_y = 0
        self.drive_pressed = False
        self.tape_n_press = False
        self.lf_lp_pressed = False
        self.lf_mix_pressed = False
        self.lf_tone_pressed = False
        self.hpf_pressed = False

    def draw_gain_slider(self, Pestania, font_bold, Color, screen):
        if not Pestania.confirm_close and Pestania.synth[self.id] and self.fx_tab == 0: # Solo si esta el chorus
            #self.draw_fx_title(screen, font_bold, "Synth", Color, self.SLIDER_GAIN_X, self.SLIDER_GAIN_Y)   
            self.draw_one_slider(0.3, 0.7, "Gain", self.SLIDER_GAIN_X, self.SLIDER_GAIN_Y, self.gain, 1.0, font_bold, screen, Color)
            self.draw_slider_mouse_text_value(self.gain_pressed, self.gain, screen, font_bold)
        elif not Pestania.confirm_close and Pestania.mixer and self.id == 0:
            self.draw_fx_title(screen, font_bold, f"Synth {self.id + 1}", Color, self.SLIDER_PMIX_GAIN_X, self.SLIDER_PMIX_GAIN_Y)   
            self.draw_one_slider(0.3, 0.7, "Gain", self.SLIDER_PMIX_GAIN_X, self.SLIDER_PMIX_GAIN_Y, self.gain, 1.0, font_bold, screen, Color)
            self.draw_slider_mouse_text_value(self.gain_pressed, self.gain, screen, font_bold)
        elif not Pestania.confirm_close and Pestania.mixer and self.id == 1:
            dif_x = self.gain_x_dif
            self.draw_fx_title(screen, font_bold, f"Synth {self.id + 1}", Color, self.SLIDER_PMIX_GAIN_X + dif_x, self.SLIDER_PMIX_GAIN_Y)   
            self.draw_one_slider(0.3, 0.7, "Gain", self.SLIDER_PMIX_GAIN_X + dif_x, self.SLIDER_PMIX_GAIN_Y, self.gain, 1.0, font_bold, screen, Color)
            self.draw_slider_mouse_text_value(self.gain_pressed, self.gain, screen, font_bold)
           
            

    def handle_gain_click(self, Pestania):            
        # Solo si esta el chorus se puede mover
        if not Pestania.confirm_close and self.fx_tab == 0 and Pestania.synth[self.id]: 
            pos_x = self.SLIDER_GAIN_X
            pos_y = self.SLIDER_GAIN_Y    
            self.gain_last_y, self.gain_pressed = self.handle_one_slider_click("Synth Gain pressed", self.gain, 1.0, pos_x, pos_y, self.gain_last_y)
        elif not Pestania.confirm_close and Pestania.mixer and self.id == 0:
            pos_x = self.SLIDER_PMIX_GAIN_X
            pos_y = self.SLIDER_PMIX_GAIN_Y
            self.gain_last_y, self.gain_pressed = self.handle_one_slider_click("Synth Gain pressed", self.gain, 1.0, pos_x, pos_y, self.gain_last_y)
        elif not Pestania.confirm_close and Pestania.mixer and self.id == 1:
            pos_x = self.SLIDER_PMIX_GAIN_X + self.gain_x_dif
            pos_y = self.SLIDER_PMIX_GAIN_Y
            self.gain_last_y, self.gain_pressed = self.handle_one_slider_click("Synth Gain pressed", self.gain, 1.0, pos_x, pos_y, self.gain_last_y)


   

    def handle_drag_one_slider(self, sl_value, MIN, MAX, mouse_pressed, last_y, print_text: str, type=None):
        if mouse_pressed:
            pos_y = pygame.mouse.get_pos()[1]
            dy = last_y - pos_y   # arriba = positivo
            last_y = pos_y        # actualizar para la próxima vez
            factor_base = 0.002 / self.SENSITIVITY
            # Movimiento proporcional al rango
            new_value = max(MIN, min(MAX, sl_value + dy * factor_base * (MAX - MIN)))
            display_value = int(new_value) if type is not None else new_value
            print(f"{print_text}", display_value)
            return new_value, last_y
        
        return sl_value, last_y


    def handle_gain_drag(self, Pestania):        
        if not Pestania.confirm_close and (Pestania.synth[self.id] or Pestania.mixer):
            self.gain, self.gain_last_y = self.handle_drag_one_slider(self.gain, 0.0, 1.0, self.gain_pressed, self.gain_last_y, "Gain value ")

    def draw_slider_mouse_text_value(self, mouse_pressed, value, screen, font_bold):
        if not mouse_pressed:
            return
        
        pos = pygame.mouse.get_pos()
        rect = pygame.Rect(pos[0] + 2, pos[1] - 16, 35, 14)
        pygame.draw.rect(screen, "black", rect)
        text = font_bold.render(f"{value:.2f}", True, "white")
        text_rect = text.get_rect(center=(pos[0] + 20, pos[1] - 10))
        screen.blit(text, text_rect)


    def draw_slider_delay(self, font_bold, Color, screen, Seq):
        if self.fx_tab == 1:
            self.draw_fx_title(screen, font_bold, "Delay", Color, self.SLIDER_DL_TIME_X, self.SLIDER_DL_TIME_Y)
            self.draw_one_slider(0.3, 0.7, "Time", self.SLIDER_DL_TIME_X, self.SLIDER_DL_TIME_Y, self.delay_time, self.MAX_DL_TIME, font_bold, screen, Color, self.lfo_dl_time_enabled[Seq.patt -1], self.lfo_dl_time_num[Seq.patt -1])
            self.draw_one_slider(0.3, 0.7, "Feed", self.SLIDER_DL_FEED_X, self.SLIDER_DL_FEED_Y, self.delay_feed_rp, self.MAX_DL_FEED, font_bold, screen, Color, self.lfo_dl_feed_enabled[Seq.patt -1], self.lfo_dl_feed_num[Seq.patt -1])
            self.draw_one_slider(0.3, 0.7, "Pan", self.SLIDER_DL_PAN_X, self.SLIDER_DL_PAN_Y, self.delay_pan, self.MAX_DL_PAN, font_bold, screen, Color, self.lfo_dl_pan_enabled[Seq.patt -1], self.lfo_dl_pan_num[Seq.patt -1])
            self.draw_one_slider(0.3, 0.7, "Mix", self.SLIDER_DL_MIX_X, self.SLIDER_DL_MIX_Y, self.delay_mix, self.MAX_DL_MIX, font_bold, screen, Color, self.lfo_dl_mix_enabled[Seq.patt -1], self.lfo_dl_mix_num[Seq.patt -1])
            self.draw_slider_mouse_text_value(self.dl_press_time, int(self.delay_time) + 1, screen, font_bold)
            self.draw_slider_mouse_text_value(self.dl_press_feed, int(self.delay_feed_rp) + 1, screen, font_bold)
            self.draw_slider_mouse_text_value(self.dl_press_pan, self.delay_pan, screen, font_bold)
            self.draw_slider_mouse_text_value(self.dl_press_mix, self.delay_mix, screen, font_bold)

    def handle_delay_click(self, Pestania, Seq, lfos):
          if not Pestania.confirm_close and Pestania.synth[self.id]:
           
            if self.fx_tab == 1: # FX TAB 1 para el delay
                self.delay_last_y, self.dl_press_time = self.handle_one_slider_click("Delay time pressed", self.delay_time, self.MAX_DL_TIME, self.SLIDER_DL_TIME_X, self.SLIDER_DL_TIME_Y, self.delay_last_y)
                self.delay_last_y, self.dl_press_feed = self.handle_one_slider_click("Delay feedback pressed", self.delay_feed_rp, self.MAX_DL_FEED, self.SLIDER_DL_FEED_X, self.SLIDER_DL_FEED_Y, self.delay_last_y)
                self.delay_last_y, self.dl_press_pan = self.handle_one_slider_click("Delay Pan pressed", self.delay_pan, self.MAX_DL_PAN, self.SLIDER_DL_PAN_X, self.SLIDER_DL_PAN_Y, self.delay_last_y)
                self.delay_last_y, self.dl_press_mix = self.handle_one_slider_click("Delay Mix pressed", self.delay_mix, self.MAX_DL_MIX, self.SLIDER_DL_MIX_X, self.SLIDER_DL_MIX_Y, self.delay_last_y)

                if self.lfo_btn_enabled:
                    self.lfo_dl_time_num[Seq.patt -1], self.lfo_dl_time_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DL_TIME_X, self.SLIDER_DL_TIME_Y, self.lfo_dl_time_num[Seq.patt -1], self.set_lfo_delay_time, self.lfo_dl_time_enabled[Seq.patt -1])
                    self.lfo_dl_feed_num[Seq.patt -1], self.lfo_dl_feed_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DL_FEED_X, self.SLIDER_DL_FEED_Y, self.lfo_dl_feed_num[Seq.patt -1], self.set_lfo_delay_feed, self.lfo_dl_feed_enabled[Seq.patt -1])
                    self.lfo_dl_pan_num[Seq.patt -1], self.lfo_dl_pan_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DL_PAN_X, self.SLIDER_DL_PAN_Y, self.lfo_dl_pan_num[Seq.patt -1], self.set_lfo_delay_pan, self.lfo_dl_pan_enabled[Seq.patt -1])
                    self.lfo_dl_mix_num[Seq.patt -1], self.lfo_dl_mix_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_DL_MIX_X, self.SLIDER_DL_MIX_Y, self.lfo_dl_mix_num[Seq.patt -1], self.set_lfo_delay_mix, self.lfo_dl_mix_enabled[Seq.patt -1])


    def handle_slider_delay_drag(self, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            if self.fx_tab == 1: 
                self.delay_time, self.delay_last_y = self.handle_drag_one_slider(self.delay_time, self.MIN_DL_TIME, self.MAX_DL_TIME, self.dl_press_time, self.delay_last_y, "Delay time value ", "int_")
                self.delay_feed_rp, self.delay_last_y = self.handle_drag_one_slider(self.delay_feed_rp, self.MIN_DL_FEED, self.MAX_DL_FEED, self.dl_press_feed, self.delay_last_y, "Delay feedback value ", "int_")
                self.delay_pan, self.delay_last_y = self.handle_drag_one_slider(self.delay_pan, self.MIN_DL_PAN, self.MAX_DL_PAN, self.dl_press_pan, self.delay_last_y, "Delay pan value ")
                self.delay_mix, self.delay_last_y = self.handle_drag_one_slider(self.delay_mix, self.MIN_DL_MIX, self.MAX_DL_MIX, self.dl_press_mix, self.delay_last_y, "Delay mix value ")

    def draw_one_slider(self, POT_W, SEL_W, parm_text: str, slider_x, slider_y, sl_value, sl_max, font_bold, screen, Color, lfo_en=False, lfo_num=0):
        text = font_bold.render(f"{parm_text}", True, Color.w)
        screen.blit(text, (slider_x - 6, slider_y - 20))
        pygame.draw.rect(screen, Color.g, (slider_x, slider_y, self.SLIDER_LW, self.SLIDER_LH * self.FADER_RECORRIDO))
        y_base = slider_y - (self.SLIDER_SEL_H * 0.5)
        normalized_val = sl_value / sl_max if sl_max != 0 else 0.0
        level = y_base + (1.0 - normalized_val) * self.SLIDER_LH * self.FADER_RECORRIDO
        color = Color.y if parm_text == "Gain" else "white"
        pygame.draw.rect(screen, color, (slider_x - (self.SLIDER_SEL_W * POT_W) + 1, level, self.SLIDER_SEL_W * SEL_W, self.SLIDER_SEL_H))
        pygame.draw.rect(screen, "black", (slider_x - (self.SLIDER_SEL_W * POT_W) + 1, level + 3, self.SLIDER_SEL_W * SEL_W, 2))

        draw_lfo_buton(pygame, font_bold, screen, slider_x, slider_y, lfo_en, lfo_num, self.lfo_btn_enabled)
       

    def draw_fx_title(self, screen, font_bold, title: str, Color, SL_X, SL_Y):
        text = font_bold.render(f"{title}", True, Color.w)
        screen.blit(text, (SL_X - 6, SL_Y - 35))   

    def draw_slider_chorus(self, font_bold, Color, screen, Seq):
        if self.fx_tab == 0:           
            self.draw_fx_title(screen, font_bold, "Chorus", Color, self.SLIDER_CH_RATE_X, self.SLIDER_CH_Y) # FX Title       
            self.draw_one_slider(0.3, 0.7, "Rate", self.SLIDER_CH_RATE_X, self.SLIDER_CH_Y, self.chorus_rate, self.MAX_CH_RATE, font_bold, screen, Color, self.lfo_ch_rate_enabled[Seq.patt -1], self.lfo_ch_rate_num[Seq.patt -1])
            self.draw_one_slider(0.3, 0.7, "Depth", self.SLIDER_CH_DEPTH_X, self.SLIDER_CH_Y, self.chorus_depth, self.MAX_CH_DEPTH, font_bold, screen, Color, self.lfo_ch_depth_enabled[Seq.patt -1], self.lfo_ch_depth_num[Seq.patt -1])
            self.draw_one_slider(0.3, 0.7, "Mix", self.SLIDER_CH_MX_X, self.SLIDER_CH_Y, self.chorus_mix, 1.0, font_bold, screen, Color, self.lfo_ch_mix_enabled[Seq.patt -1], self.lfo_ch_mix_num[Seq.patt -1])

            self.draw_slider_mouse_text_value(self.ch_rate_press, self.chorus_rate, screen, font_bold)    # Show slide in mouse value
            self.draw_slider_mouse_text_value(self.ch_depth_press, self.chorus_depth, screen, font_bold)  # Show slide in mouse value
            self.draw_slider_mouse_text_value(self.ch_mix_press, self.chorus_mix, screen, font_bold)

            #self.draw_debug_slider_test(screen, self.SLIDER_CH_RATE_X, self.SLIDER_CH_Y, self.chorus_rate, self.MAX_CH_RATE)

    # Only debug para ver la posicion exacta del pote
    def draw_debug_slider_test(self, screen, slider_x, slider_y, value, max_val): 
        POT_W = 0.3
        SEL_W = 0.7
        normalized_val = value / max_val
        level = slider_y + (1.0 - normalized_val) * self.SLIDER_LH * self.FADER_RECORRIDO
        pygame.draw.rect(screen, "red", (slider_x - (self.SLIDER_SEL_W * POT_W) + 1, level - 5, self.SLIDER_SEL_W * SEL_W, self.SLIDER_SEL_H * 1.3))
        

    def handle_one_slider_click(self, print_label: str, sl_value, SL_MAX, SL_X, SL_Y, sl_last_y):

        pos = pygame.mouse.get_pos()
        # Normalizar valor para posición gráfica
        normalized_val = sl_value / SL_MAX
        level = SL_Y + (1.0 - normalized_val) * self.SLIDER_LH * self.FADER_RECORRIDO
        rect = pygame.Rect(SL_X - (self.SLIDER_SEL_W * 0.5) + 1, level - 6, self.SLIDER_SEL_W, (self.SLIDER_SEL_H * 1.5))
        if rect.collidepoint(pos):
            new_last_y = pos[1]
            print(f"{print_label}")
            return new_last_y, True
        
        return sl_last_y, False

    
    def set_lfo_cut_step(self, step_idx, value):
        """Actualiza un knob de cutoff específico en el pattern actual"""
        from config.variables import Seq
        patt = Seq.patt - 1
        min_val, max_val = self.CUT_MIN, self.CUT_MAX
        # Escala el valor del LFO al rango del cutoff
        self.value_cut[patt][step_idx] = min_val + value * (max_val - min_val)

    def set_lfo_res_step(self, step_idx, value):
        """Actualiza un knob de resonance específico en el pattern actual"""
        from config.variables import Seq
        patt = Seq.patt - 1
        min_val, max_val = self.RES_MIN, self.RES_MAX
        # Escala el valor del LFO al rango del resonance
        self.value_res[patt][step_idx] = min_val + value * (max_val - min_val)



    def set_lfo_attack(self, value):
        from config.variables import Seq
        min_val = self.ATT_MIN
        max_val = self.ATT_MAX   
        self.slider_att[Seq.patt -1] = min_val + value * (max_val - min_val)

    def set_lfo_decay(self, value):
        from config.variables import Seq
        min_val = self.DEC_MIN
        max_val = self.DEC_MAX   
        self.slider_dec[Seq.patt -1] = min_val + value * (max_val - min_val)

    def set_lfo_sustain(self, value):
        from config.variables import Seq
        min_val = self.SUS_MIN
        max_val = self.SUS_MAX   
        self.slider_sus[Seq.patt -1] = min_val + value * (max_val - min_val)
        
  
    def set_lfo_chorus_rate(self, value):
        min_val = 0.0
        max_val = self.MAX_CH_RATE
        # depth y center ya están aplicados en 'value'
        # solo escalamos de -1..1 a min..max
        self.chorus_rate = min_val + value * (max_val - min_val)
        #print(f"Chorus rate LFO value: {self.chorus_rate:.2f}")  # debug

    def set_lfo_chorus_depth(self, value):
        min_val = 0.0
        max_val = self.MAX_CH_DEPTH   
        self.chorus_depth = min_val + value * (max_val - min_val)
        #print(f"Chorus Mix LFO value: {self.chorus_mix:.2f}")  # debug


    def set_lfo_chorus_mix(self, value):
        min_val = 0.0
        max_val = 1.0     
        self.chorus_mix = min_val + value * (max_val - min_val)
        #print(f"Chorus Mix LFO value: {self.chorus_mix:.2f}")  # debug

    def set_lfo_delay_time(self, value):
        min_val = self.MIN_DL_TIME
        max_val = self.MAX_DL_TIME    
        self.delay_time = min_val + value * (max_val - min_val)
       
    def set_lfo_delay_feed(self, value):
        min_val = self.MIN_DL_FEED
        max_val = self.MAX_DL_FEED    
        self.delay_feed_rp = min_val + value * (max_val - min_val)
       
    def set_lfo_delay_pan(self, value):
        min_val = self.MIN_DL_PAN
        max_val = self.MAX_DL_PAN    
        self.delay_pan = min_val + value * (max_val - min_val)
       
    def set_lfo_delay_mix(self, value):
        min_val = 0.0
        max_val = self.MAX_DL_MIX  
        self.delay_mix = min_val + value * (max_val - min_val)


    def set_lfo_lofi_mix(self, value):
        min_val = 0.0
        max_val = self.MAX_LF_MIX  
        self.lofi_mix = min_val + value * (max_val - min_val)

    def set_lfo_lofi_drive(self, value):
        min_val = self.MIN_DRIVE
        max_val = self.MAX_DRIVE
        self.drive = min_val + value * (max_val - min_val)

    def set_lfo_lofi_tone(self, value):
        min_val = self.MIN_LF_TONE
        max_val = self.MAX_LF_TONE
        self.lofi_tone = min_val + value * (max_val - min_val)

    def set_lfo_lofi_tape(self, value):
        min_val = self.MIN_TAPE_N
        max_val = self.MAX_TAPE_N
        self.tape_noise = min_val + value * (max_val - min_val)
       

    def handle_chorus_click(self, Pestania, Seq, lfos):
        if not Pestania.confirm_close and Pestania.synth[self.id]:       
            if self.fx_tab == 0: # FX TAB 0 para el chorus       
                self.ch_ratelast_y, self.ch_rate_press = self.handle_one_slider_click("Chorus rate pressed", self.chorus_rate, self.MAX_CH_RATE, self.SLIDER_CH_RATE_X, self.SLIDER_CH_Y, self.ch_ratelast_y)
                self.ch_depthlast_y, self.ch_depth_press = self.handle_one_slider_click("Chorus Depth pressed", self.chorus_depth, self.MAX_CH_DEPTH, self.SLIDER_CH_DEPTH_X, self.SLIDER_CH_Y, self.ch_depthlast_y)
                self.ch_mixlast_y, self.ch_mix_press = self.handle_one_slider_click("Chorus mix pressed", self.chorus_mix, 1.0, self.SLIDER_CH_MX_X, self.SLIDER_CH_Y, self.ch_mixlast_y)

                if self.lfo_btn_enabled:
                    self.lfo_ch_rate_num[Seq.patt -1], self.lfo_ch_rate_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_CH_RATE_X, self.SLIDER_CH_Y, self.lfo_ch_rate_num[Seq.patt -1], self.set_lfo_chorus_rate, self.lfo_ch_rate_enabled[Seq.patt -1])
                    self.lfo_ch_depth_num[Seq.patt -1], self.lfo_ch_depth_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_CH_DEPTH_X, self.SLIDER_CH_Y, self.lfo_ch_depth_num[Seq.patt -1], self.set_lfo_chorus_depth, self.lfo_ch_depth_enabled[Seq.patt -1])
                    self.lfo_ch_mix_num[Seq.patt -1], self.lfo_ch_mix_enabled[Seq.patt -1] = handle_lfo_click(lfos, pygame, Seq, self.SLIDER_CH_MX_X, self.SLIDER_CH_Y, self.lfo_ch_mix_num[Seq.patt -1], self.set_lfo_chorus_mix, self.lfo_ch_mix_enabled[Seq.patt -1])




    def handle_slider_chorus_drag(self, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            if self.fx_tab == 0: # FX TAB 0 para el chorus
                self.chorus_rate, self.ch_ratelast_y = self.handle_drag_one_slider(self.chorus_rate, 0.0, self.MAX_CH_RATE, self.ch_rate_press, self.ch_ratelast_y, "Chorus rate value ")
                self.chorus_depth, self.ch_depthlast_y = self.handle_drag_one_slider(self.chorus_depth, 0.0, self.MAX_CH_DEPTH, self.ch_depth_press, self.ch_depthlast_y, "Chorus depth value ")
                self.chorus_mix, self.ch_mixlast_y = self.handle_drag_one_slider(self.chorus_mix, 0.0, 1.0, self.ch_mix_press, self.ch_mixlast_y, "Chorus mix value ")
                
    def draw_slider_adsr(self, slider_value, max_val, slider_x, slider_y, pygame, screen, Color, font_bold, lfo_en: bool ,lfo_num):
        # Dibujar la barra de fondo
        pygame.draw.rect(screen, Color.g, (slider_x, slider_y, self.SLIDER_LW, self.SLIDER_LH * self.FADER_RECORRIDO))
        # Base para centrar el "pote"
        y_base = slider_y - (self.SLIDER_SEL_H / 2)
        # Normalizar valor respecto al máximo para posición del selector
        normalized_val = slider_value / max_val if max_val != 0 else 0.0
        level = y_base + (1.0 - normalized_val) * self.SLIDER_LH * self.FADER_RECORRIDO
        # Dibujar el "pote"
        pygame.draw.rect(screen, "white", (slider_x - (self.SLIDER_SEL_W / 2) + 1, level, self.SLIDER_SEL_W, self.SLIDER_SEL_H))
        pygame.draw.rect(screen, "black", (slider_x - (self.SLIDER_SEL_W / 2) + 1, level + 3, self.SLIDER_SEL_W, 2))

        draw_lfo_buton(pygame, font_bold, screen, slider_x, slider_y, lfo_en, lfo_num, self.lfo_btn_enabled)

    def draw_synth_sliders(self, Pestania, screen, font_bold, Color, Seq):
        self.draw_gain_slider(Pestania, font_bold, Color, screen) # Se dibuja en el mixer o en synth por eso no va dentro del if mixer

        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
            text = font_bold.render(f"Attack Decay Sustain", True, Color.w)
            screen.blit(text, (self.SLIDER_ATT_X - 6, self.SLIDER_ATT_Y - 20))  

            self.draw_slider_adsr(self.slider_att[Seq.patt -1], self.ATT_MAX, self.SLIDER_ATT_X, self.SLIDER_ATT_Y, pygame, screen, Color, font_bold, self.lfo_att_enabled[Seq.patt -1], self.lfo_attack_num[Seq.patt -1])
            self.draw_slider_adsr(self.slider_dec[Seq.patt -1], self.DEC_MAX, self.SLIDER_DEC_X, self.SLIDER_DEC_Y, pygame, screen, Color, font_bold, self.lfo_dec_enabled[Seq.patt -1], self.lfo_decay_num[Seq.patt -1])
            self.draw_slider_adsr(self.slider_sus[Seq.patt -1], self.SUS_MAX, self.SLIDER_SUS_X, self.SLIDER_SUS_Y, pygame, screen, Color, font_bold, self.lfo_sus_enabled[Seq.patt -1], self.lfo_sustain_num[Seq.patt -1])           
            self.draw_slider_chorus(font_bold, Color, screen, Seq)
            self.draw_slider_delay(font_bold, Color, screen, Seq)
            self.draw_sliders_lofi(font_bold, Color, screen, Seq)
        
        
        

    def draw_active_index_knobs(self, step, Pestania, Seq):
        idx = self.check_step_synth_id(Seq)
        if Pestania.synth[0]:
            return "green" if idx == step else "red"
        elif Pestania.synth[1]:
            return "yellow" if idx == step else "red"


    def draw_color_knobs(self, Color):
        if Color.skin_selected != 0:
            return Color.bk_knob
        else:
            return Color.semi_bk_knob

    def step_synth_place(self, i, step_idx, DRAW_X, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT_2):
        x = DRAW_X + step_idx * (STEP_WIDTH + STEP_MARGIN)
        y = 180 + i * (CHANNEL_HEIGHT_2)
        return x , y

    def draw_rect_alpha(self, surface, color, rect):
        # Crear una Surface temporal con soporte de alpha (SRCALPHA)
        shape_surf = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        shape_surf.fill(color)  # El color debe incluir canal alpha
        surface.blit(shape_surf, rect)

    def draw_circle_alpha(self, surface, color, center, radius):
        shape_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(shape_surf, color, (radius, radius), radius)
        rect = shape_surf.get_rect(center=center)
        surface.blit(shape_surf, rect)

    def draw_actstp(self, screen, step, x, y, Color, Seq, Patt, STEP_WIDTH, STEP_HEIGHT):
        idx = self.check_step_synth_id(Seq)
        if idx == step and Seq.playing and Patt.mtx_synth[Seq.patt - 1][self.id][step] == 1:
            pygame.draw.rect(screen, Color.actstp_actindex, (x, y, STEP_WIDTH, STEP_HEIGHT))  

    def draw_steps(self, Seq, Color, Patt, screen, STEP_WIDTH, STEP_HEIGHT, DRAW_X, STEP_MARGIN, CHANNEL_HEIGHT_2, font):
        limit = self.max_steps[Seq.patt - 1]
        for step_idx in range(16):
            x, y = self.step_synth_place(3, step_idx, DRAW_X, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT_2)
            if step_idx >= limit:  
                # fuera del rango permitido
                color = (*Color.inactive_steps, self.TRANSPARENT)  
            elif Patt.mtx_synth[Seq.patt - 1][self.id][step_idx] == 1 and not self.rand_enabled[Seq.patt-1]: # step activo y sin random
                color = (*Color.r, 255)               
            elif Patt.mtx_synth[Seq.patt - 1][self.id][step_idx] == 1 and self.rand_enabled[Seq.patt-1]:
                color = (*Color.rand, 255)
            else:  
                # step apagado pero dentro del rango
                color = (*Color.inactive_steps, 255)

            self.draw_rect_alpha(screen, color, (x, y, STEP_WIDTH, STEP_HEIGHT))
            self.draw_actstp(screen, step_idx, x, y, Color, Seq, Patt, STEP_WIDTH, STEP_HEIGHT)

        
        self.draw_notes_buttons(font, Color, screen, Seq, Patt)
    
    def handle_steps(self, pos, Pestania, Patt, Seq, Sound):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
            from config.variables import DRAW_X, STEP_HEIGHT, STEP_MARGIN, CHANNEL_HEIGHT_2, STEP_WIDTH
            #for channel_idx in range(1): # Recorre la matrix de las patterns
            for step_idx in range(16):
                x, y = self.step_synth_place(3, step_idx, DRAW_X, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT_2) # Ubicacion predeterminada de los steps
                rect = pygame.Rect(x, y, STEP_WIDTH, STEP_HEIGHT)
                if rect.collidepoint(pos):
                    self.test_play = True                                       
                    Patt.mtx_synth[Seq.patt - 1][self.id][step_idx] = 1 - Patt.mtx_synth[Seq.patt - 1][self.id][step_idx]                        
                    self.test_step_function(step_idx, Seq, Sound, Patt)

    def draw_fx_tab_button(self, Pestania, screen, font_bold, font_bold2, Color):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
            if self.fx_tab == 0:
                color = (40, 40, 40)
                text_color = (255, 255, 255)
            elif self.fx_tab == 1:
                color = (255, 255, 255)
                text_color = (0, 0, 0)
            elif self.fx_tab == 2:
                color = (255, 155, 0)
                text_color = (0, 0, 0)
            
            pygame.draw.rect(screen, color, (self.FX_TAB_X, self.FX_TAB_Y, self.FX_TAB_W, self.FX_TAB_H))
                        
            text = font_bold2.render(f"FX", True, Color.w)
            screen.blit(text, (self.FX_TAB_X + 4, self.FX_TAB_Y - 15))
            text = font_bold.render(f"<->", True, text_color)
            screen.blit(text, (self.FX_TAB_X + 2, self.FX_TAB_Y + 5))

    def handle_fx_tab_button(self, Pestania):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
            rect = pygame.Rect(self.FX_TAB_X, self.FX_TAB_Y, self.FX_TAB_W, self.FX_TAB_H)
            pos = pygame.mouse.get_pos()
            if rect.collidepoint(pos):
                self.fx_tab += 1
                if self.fx_tab > 2:
                    self.fx_tab = 0 # Resetea el estado

    def draw_synth(self, Pestania, screen, Seq, Color, Patt, STEP_WIDTH, STEP_HEIGHT, font_bold, font, font_bold2, font_small, DRAW_X2, STEP_MARGIN, STP_IDX_Y, DRAW_X, CHANNEL_HEIGHT_2):
        if Pestania.confirm_close == False and Pestania.synth[self.id] == True:
            self.synth_logo_image(330, 49, 220, 115, screen)
            self.draw_steps(Seq, Color, Patt, screen, STEP_WIDTH, STEP_HEIGHT, DRAW_X, STEP_MARGIN, CHANNEL_HEIGHT_2, font)
            self.draw_limit_steps_buttons(Seq, font, font_bold2, Color, screen)
            self.draw_synth_step_index(Pestania, Seq, font_small, Color, screen, DRAW_X2, STEP_WIDTH, STEP_MARGIN, STP_IDX_Y, STEP_HEIGHT)
            self.draw_chorus_enabled(screen)
            self.draw_delay_enabled(screen)
            self.draw_lofi_enabled(screen)
            self.draw_cut_knobs(Pestania, Seq, font, Color, screen, Patt)
            self.draw_res_knobs(Pestania, Seq, font, Color, screen, Patt)
            self.draw_lfo_cut_res_buttons(pygame, screen, font_bold, Seq)
            self.draw_fx_tab_button(Pestania, screen, font_bold, font_bold2, Color)
            self.draw_rand_step_button(screen, font, Color, Seq)
            self.draw_waveform_button(screen, font, Color)
            self.draw_lfo_button(screen, font)
            self.draw_hpf_knob(pygame, screen, Pestania, font_bold, Color)
           
        
        if Pestania.synth[self.id] or Pestania.mixer:
            self.draw_synth_sliders(Pestania, screen, font_bold, Color, Seq)

    
    def draw_hpf_knob(self, pygame, screen, Pestania, font, Color):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            intensidad = 0.3    # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
            text = font.render(f"HPF", True, Color.w)
            screen.blit(text, (self.HPF_X - 9, self.HPF_Y - 24))
            value = self.hpf_val
            value = max(self.HPF_MIN, min(self.HPF_MAX, value))
            angle = value * intensidad
            angle -= 240
            center = self.HPF_X, self.HPF_Y
            color_ = self.draw_color_knobs(Color)
            pygame.draw.circle(screen, color_, center, self.RADIUS)

            # Calcular la posición del punto rojo
            inner_radius = self.RADIUS - 6
            rad = math.radians(angle)
            x = center[0] + inner_radius * math.cos(rad)
            y = center[1] + inner_radius * math.sin(rad)
            pygame.draw.circle(screen, "red", (int(x), int(y)), 2)


            
    
    def handle_hpf_knob_click(self, pygame, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            pos = pygame.mouse.get_pos()
            center = self.HPF_X, self.HPF_Y
            dx = pos[0] - center[0]
            dy = pos[1] - center[1]
            dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana

            if dist <= self.RADIUS:   # dentro del círculo
                _, mouse_y = pygame.mouse.get_pos()
                self.hpf_pressed = True
                self.hpf_last_y = mouse_y
                return
        
    def handle_hpf_knob_drag(self, pygame, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:            
            if self.hpf_pressed:
                mouse_y = pygame.mouse.get_pos()[1]
                dy = self.hpf_last_y - mouse_y  # Movimiento hacia arriba = positivo
                self.hpf_last_y = mouse_y
                # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
                sensitivity = 10
                self.hpf_val += dy * sensitivity
                self.hpf_val = max(self.HPF_MIN, min(self.HPF_MAX, self.hpf_val))
                print("Distortion val ", self.hpf_val)

    def draw_active_knobs(self, step, limit, center, radius, Color, Patt, Seq, screen):
        alpha_color = (*Color.inactive_steps, self.TRANSPARENT)
        if step < limit:                    
            if Patt.mtx_synth[Seq.patt -1][self.id][step] == 1:
                color = self.draw_color_knobs(Color)               
                pygame.draw.circle(screen, color, center, radius) # Dibuja el pote (círculo negro)
            else: # Si el step no esta activo queda transparente el knob
                self.draw_circle_alpha(screen, alpha_color, center, radius)
        else: # Todos los step que estan pasado del limite asignado quedan transparentes
            self.draw_circle_alpha(screen, alpha_color, center, radius)

    def draw_res_knobs(self, Pestania, Seq, font, Color, screen, Patt):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            intensidad = 265.0    # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
            radius = self.RADIUS
            limit = self.max_steps[Seq.patt -1]
            text = font.render(f"Resonance:", True, Color.w)
            screen.blit(text, (self.SY_RES_X - 5, self.SY_RES_Y - 30))

            for step in range(16):
                value = self.value_res[Seq.patt - 1][step]
                value = max(self.RES_MIN, min(self.RES_MAX, value))
                angle = value * intensidad
                angle -= 210   # centrar el ángulo de -135° a +135° (DEPENDE DEL RANGO DE VALORES)

                # 👉 mover el centro según el step
                center = (self.SY_RES_X + step * (radius * 2 + 1), self.SY_RES_Y)
                self.draw_active_knobs(step, limit, center, radius, Color, Patt, Seq, screen) # Controla los colores de los knobs activos segun el estado del step
                
                # Calcular la posición del punto rojo
                inner_radius = radius - 6
                rad = math.radians(angle)
                x = center[0] + inner_radius * math.cos(rad)
                y = center[1] + inner_radius * math.sin(rad)
                            
                # Dibujar el punto indicador
                color = self.draw_active_index_knobs(step, Pestania, Seq)
                pygame.draw.circle(screen, color, (int(x), int(y)), 2)

    def handle_res_knobs_click(self, pygame, pos, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            for step in range(16):
                center = (self.SY_RES_X + step * (self.RADIUS * 2 + 1), self.SY_RES_Y)

                # calcular distancia del mouse al centro
                dx = pos[0] - center[0]
                dy = pos[1] - center[1]
                dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana

                if dist <= self.RADIUS:   # dentro del círculo
                    _, mouse_y = pygame.mouse.get_pos()
                    self.knobs_res = step
                    self.knobs_res_press = True
                    self.knob_res_last_y = mouse_y
                    print("Synth Resonance click", step, " altura", self.knob_res_last_y)
                    return

    def handle_res_knobs_drag(self, Pestania, Seq):
        if not Pestania.confirm_close and Pestania.synth[self.id]:            
            if self.knobs_res_press:
                mouse_y = pygame.mouse.get_pos()[1]
                dy = self.knob_res_last_y - mouse_y  # Movimiento hacia arriba = positivo
                self.knob_res_last_y = mouse_y
                    
                # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
                sensitivity = 0.01
                self.value_res[Seq.patt -1][self.knobs_res] += dy * sensitivity
                self.value_res[Seq.patt -1][self.knobs_res] = max(self.RES_MIN, min(self.RES_MAX, self.value_res[Seq.patt -1][self.knobs_res]))
                print("Synth Resonance drag value", self.value_res[Seq.patt -1][self.knobs_res], " knob id", self.knobs_res)

    def handle_cut_knobs_click(self, pygame, pos, Pestania):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            for step in range(16):
                center = (self.SY_CUT_X + step * (self.RADIUS * 2 + 1), self.SY_CUT_Y)

                # calcular distancia del mouse al centro
                dx = pos[0] - center[0]
                dy = pos[1] - center[1]
                dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana

                if dist <= self.RADIUS:   # dentro del círculo
                    _, mouse_y = pygame.mouse.get_pos()
                    self.knobs_cut = step
                    self.knobs_cut_press = True
                    self.knob_cut_last_y = mouse_y
                    print("Synth Cutoff click", step, " altura", self.knob_cut_last_y)
                    return

    def handle_cut_knobs_drag(self, Pestania, Seq):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            
            if self.knobs_cut_press:
                mouse_y = pygame.mouse.get_pos()[1]
                dy = self.knob_cut_last_y - mouse_y  # Movimiento hacia arriba = positivo
                self.knob_cut_last_y = mouse_y
                    
                # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
                sensitivity = 80
                self.value_cut[Seq.patt -1][self.knobs_cut] += dy * sensitivity
                self.value_cut[Seq.patt -1][self.knobs_cut] = max(self.CUT_MIN, min(self.CUT_MAX, self.value_cut[Seq.patt -1][self.knobs_cut]))
                print("Synth Cutoff drag value", self.value_cut[Seq.patt -1][self.knobs_cut], " knob id", self.knobs_cut)
    
    def draw_lfo_cut_res_buttons(self, pygame, screen, font, Seq):
        if self.lfo_btn_enabled:
        
            for step in range(16):
                color = (240, 0, 0) if self.lfo_cut_enabled[Seq.patt -1][step] else (40, 40, 40)
                pygame.draw.rect(screen, color, (self.lfo_bt_cut[step]))
                color = (240, 0, 0) if self.lfo_res_enabled[Seq.patt -1][step] else (40, 40, 40)
                pygame.draw.rect(screen, color, (self.lfo_bt_res[step]))

                textcolor = "white" if self.lfo_cut_enabled[Seq.patt -1][step] else (150, 150, 150)
                text = font.render(f"{self.lfo_cut_num[Seq.patt -1][step] + 1}", True, textcolor)
                screen.blit(text, (self.lfo_bt_cut[step].x + 5, self.lfo_bt_cut[step].y))

                textcolor = "white" if self.lfo_res_enabled[Seq.patt -1][step] else (150, 150, 150)
                text = font.render(f"{self.lfo_res_num[Seq.patt -1][step] + 1}", True, textcolor)
                screen.blit(text, (self.lfo_bt_res[step].x + 5, self.lfo_bt_res[step].y))


    def draw_cut_knobs(self, Pestania, Seq, font, Color, screen, Patt):
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            intensidad = 0.041    # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
            radius = self.RADIUS
            limit = self.max_steps[Seq.patt -1]
            text = font.render(f"Cutoff:", True, Color.w)
            screen.blit(text, (self.SY_CUT_X - 5, self.SY_CUT_Y - 30))

            for step in range(16):
                value = self.value_cut[Seq.patt - 1][step]
                value = max(self.CUT_MIN, min(self.CUT_MAX, value))
                angle = value * intensidad
                angle -= 230   # centrar el ángulo de -135° a +135° (DEPENDE DEL RANGO DE VALORES)

                # 👉 mover el centro según el step
                center = (self.SY_CUT_X + step * (radius * 2 + 1), self.SY_CUT_Y)
                self.draw_active_knobs(step, limit, center, radius, Color, Patt, Seq, screen) # Controla los colores de los knobs activos segun el estado del step
  
                # Calcular la posición del punto rojo
                inner_radius = radius - 6
                rad = math.radians(angle)
                x = center[0] + inner_radius * math.cos(rad)
                y = center[1] + inner_radius * math.sin(rad)
                
                # Dibujar el punto indicador
                color = self.draw_active_index_knobs(step, Pestania, Seq)
                pygame.draw.circle(screen, color, (int(x), int(y)), 2)
                
             
    def check_step_synth_id(self, Seq):
        if self.id == 0:
            return Seq.disp_sy1_idx
        elif self.id == 1:
            return Seq.disp_sy2_idx
        print("Out of range Error check step synth id")
        return None

   
    def draw_synth_step_index(self, Pestania, Seq, font_small, Color, screen, DRAW_X2, STEP_WIDTH, STEP_MARGIN, STP_IDX_Y, STEP_HEIGHT): # Draw Index steps of leds
        if not Pestania.confirm_close and Pestania.synth[self.id]:
            step_on = self.check_step_synth_id(Seq)
            limit = self.max_steps[Seq.patt -1]
            for i in range(16): 
                num_text = font_small.render(f"{i + 1}", True, Color.w)                
                screen.blit(num_text, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 9, STP_IDX_Y + 10))
                
                if i < limit:
                    if step_on == i:
                        pygame.draw.rect(screen, Color.gn, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, STP_IDX_Y, STEP_WIDTH, STEP_HEIGHT / 4))
                    else:   
                        pygame.draw.rect(screen, Color.inactive_steps, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, STP_IDX_Y, STEP_WIDTH, STEP_HEIGHT / 4))
                else:
                    color = (*Color.inactive_steps, self.TRANSPARENT) # Se dibuja el semi transparente si paso el limite de steps
                    self.draw_rect_alpha(screen, color, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, STP_IDX_Y, STEP_WIDTH, STEP_HEIGHT / 4))