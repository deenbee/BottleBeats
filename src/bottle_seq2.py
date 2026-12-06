import math
from src.lfo_ import draw_lfo_buton, handle_lfo_click


class Sequencer_SQ2:

    def __init__(self, Samples, pygame, screen, font_small, font, font_bold2, Color, VISUAL_SCALE, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT_2, DRAW_X, STEP_HEIGHT, WINDOW_WIDTH, lfos):

        S_LONG = 32
        # Diccionario de notas musicales con octavas
        # Factores relativos a C (1.0 = C de la octava base)
        self.NOTAS = {
            # Octava -1 (una octava abajo)
            "C-1": 0.5,         # Do
            "C#-1": 0.529732,   # Do sostenido
            "D-1": 0.561231,    # Re
            "D#-1": 0.594604,   # Re sostenido
            "E-1": 0.629961,    # Mi
            "F-1": 0.667420,    # Fa
            "F#-1": 0.707107,   # Fa sostenido
            "G-1": 0.749154,    # Sol
            "G#-1": 0.793701,   # Sol sostenido
            "A-1": 0.840896,    # La
            "A#-1": 0.890899,   # La sostenido
            "B-1": 0.943874,    # Si
            
            # Octava 0 (base)
            "C": 1.0,           # Do
            "C#": 1.059463,     # Do sostenido
            "D": 1.122462,      # Re
            "D#": 1.189207,     # Re sostenido
            "E": 1.259921,      # Mi
            "F": 1.334840,      # Fa
            "F#": 1.414214,     # Fa sostenido
            "G": 1.498307,      # Sol
            "G#": 1.587401,     # Sol sostenido
            "A": 1.681793,      # La
            "A#": 1.781797,     # La sostenido
            "B": 1.887749,      # Si
            
            # Octava +1 (una octava arriba)
            "C+1": 2.0,         # Do
            "C#+1": 2.118926,   # Do sostenido
            "D+1": 2.244924,    # Re
            "D#+1": 2.378414,   # Re sostenido
            "E+1": 2.519842,    # Mi
            "F+1": 2.669680,    # Fa
            "F#+1": 2.828428,   # Fa sostenido
            "G+1": 2.996614,    # Sol
            "G#+1": 3.174802,   # Sol sostenido
            "A+1": 3.363586,    # La
            "A#+1": 3.563594,   # La sostenido
            "B+1": 3.775498    # Si
        }
       
        #print("Notas leng ", len(self.NOTAS))

        self.pic = pygame.image.load("assets/images/bottle_seq2.png")
        self.count = [[0] * 16 for _ in range(Samples.largo)]
        self.lfos = lfos
        self.SQ2_CHANNELS = 4
        self.Samples = Samples
        self.pygame = pygame
        self.screen = screen
        self.font_small = font_small
        self.font = font
        self.font_bold2 = font_bold2
        self.Color = Color

        self.DRAW_X = DRAW_X
        self.VISUAL_SCALE = VISUAL_SCALE
        self.STEP_WIDTH = STEP_WIDTH
        self.STEP_MARGIN = STEP_MARGIN
        self.CHANNEL_HEIGHT_2 = CHANNEL_HEIGHT_2
        self.STEP_HEIGHT = STEP_HEIGHT
        self.WINDOW_WIDTH = WINDOW_WIDTH

        self.TRANSPARENT = 32
        self.RADIUS = 14

        self.sq2_ch_vols = [0.9] * self.SQ2_CHANNELS
        self.sq2_pan = [0.0] * self.SQ2_CHANNELS

        self.current_note = ["C"] * self.SQ2_CHANNELS  # Nota inicial (octava base)
        self.note_index = [12] * self.SQ2_CHANNELS     # Índice inicial (C en octava 0)
        self.notes_list = list(self.NOTAS.keys())      # Lista ordenada de notas (Comun a las 4)
        
        # Le agregamos 6 porque tiene 2 sonidos adicionales en total 30 len(Samples.wav_files)
        self.sq2_note = [[[1] * 16 for _ in range(self.SQ2_CHANNELS)] for _ in range(S_LONG)] # Almacena las notas de los (4 canales Secuenciador 2)
        self.txt2_note = [[["C"] * 16 for _ in range(self.SQ2_CHANNELS)] for _ in range(S_LONG)] # Almacena las notas de los (4 canales Secuenciador 2)

        self.VOL1_X = int(595 * self.VISUAL_SCALE)
        self.VOL1_Y = int(210 * self.VISUAL_SCALE)
        self.PAN1_X = int(200 * self.VISUAL_SCALE)
        self.PAN1_Y = self.VOL1_Y

        self.VOL2_X = self.VOL1_X
        self.VOL2_Y = int(304 * self.VISUAL_SCALE)
        self.PAN2_X = self.PAN1_X
        self.PAN2_Y = self.VOL2_Y

        self.VOL3_X = self.VOL1_X
        self.VOL3_Y = int(400 * self.VISUAL_SCALE)
        self.PAN3_X = self.PAN1_X
        self.PAN3_Y = self.VOL3_Y

        self.VOL4_X = self.VOL1_X
        self.VOL4_Y = int(496 * self.VISUAL_SCALE)
        self.PAN4_X = self.PAN1_X
        self.PAN4_Y = self.VOL4_Y

        self.vol1_pressed = False
        self.vol2_pressed = False
        self.vol3_pressed = False
        self.vol4_pressed = False
        self.pan1_pressed = False
        self.pan2_pressed = False
        self.pan3_pressed = False
        self.pan4_pressed = False
        self.last_y = 0

        # Boton lfo enabled
        self.LFO_B = pygame.Rect(self.PAN1_X-20, int(81 * VISUAL_SCALE), 36, 18)
        self.lfo_btn_enabled = False
        self.EV_LFO_B = self.pygame.USEREVENT + 60
        self.act_evlfo = False
        # Diferencias entre los botones del lfos pequeños y el knob
        self.LFO_BDIF_X = 2
        self.LFO_BDIF_Y = 51
        # Lfo buttons
        self.lfo_id = 0
        self.lfo_vol_num = [0] * self.SQ2_CHANNELS
        self.lfo_pan_num = [0] * self.SQ2_CHANNELS
        self.lfo_vol_enabled = [False] * self.SQ2_CHANNELS
        self.lfo_pan_enabled = [False] * self.SQ2_CHANNELS
        # L-envelope buttons
        self.env_vol_num = [0] * self.SQ2_CHANNELS
        self.env_pan_num = [0] * self.SQ2_CHANNELS
        self.env_vol_enabled = [False] * self.SQ2_CHANNELS
        self.env_pan_enabled = [False] * self.SQ2_CHANNELS

        # Max steps
        MAXS_X = int(165 * VISUAL_SCALE)
        self.max_steps = [16] * 32
        self.MAX_STP_B_RES_X = MAXS_X
        self.MAX_STP_B_SUM_X = MAXS_X + 38
        self.MAX_STP_W = int(22 * VISUAL_SCALE)
        self.MAX_STP_H = int(35 * VISUAL_SCALE)
        self.MAX_STP_B_Y = 435
        # Events
        self.EV_STEP_RES = pygame.USEREVENT + 1
        self.EV_STEP_SUM = pygame.USEREVENT + 2
        self.act_stp_res = False
        self.act_stp_sum = False
        
        # Rand Steps      
        self.rand_enabled = [False] * 32
        self.RAND_B = pygame.Rect(int(self.VOL4_X-32), self.MAX_STP_B_Y, 48, 21)

        # Rand note button
        self.RAND_GB = pygame.Rect(self.PAN1_X-20, int(120 * VISUAL_SCALE), 36, 18)
        self.rnd_notes_enabled = False
        self.EV_RND_GB = self.pygame.USEREVENT + 61
        self.act_evrand_gb = False

        # Rand L-ENV button
        self.LENV_GB = pygame.Rect(self.PAN1_X-20, int(40 * VISUAL_SCALE), 36, 18)
        self.lenv_enabled = False
        self.EV_LENV_GB = self.pygame.USEREVENT + 62
        self.act_ev_lenv = False
        
        # Rand notes step buttons channel 1
        self.rand_n = [[False] * 16 for _ in range(32)]
        self.RND_NB_X = int(self.DRAW_X)
        self.RND_NB_Y = int(256 * VISUAL_SCALE)
        self.RND_N_W = int(15 * VISUAL_SCALE)
        self.RND_N_H = int(12 * VISUAL_SCALE)
        self.RND_N_B = [None] * 16                        # Inicializar lista vacía antes del bucle
        for step in range(16):
            self.RND_N_B[step] = pygame.Rect(self.RND_NB_X + step * (self.RND_N_W + 2), self.RND_NB_Y, self.RND_N_W, self.RND_N_H)
        
        # Rand notes step buttons channel 2
        self.rand_n2 = [[False] * 16 for _ in range(32)]
        self.RND_NB_X2 = self.RND_NB_X
        self.RND_NB_Y2 = int(350 * VISUAL_SCALE)
        self.RND_N_B_2 = [None] * 16                       
        for step in range(16):
            self.RND_N_B_2[step] = pygame.Rect(self.RND_NB_X2 + step * (self.RND_N_W + 2), self.RND_NB_Y2, self.RND_N_W, self.RND_N_H)
        
        # Rand notes step buttons channel 3
        self.rand_n3 = [[False] * 16 for _ in range(32)]
        self.RND_NB_X3 = self.RND_NB_X
        self.RND_NB_Y3 = int(446 * VISUAL_SCALE)
        self.RND_N_B_3 = [None] * 16                       
        for step in range(16):
            self.RND_N_B_3[step] = pygame.Rect(self.RND_NB_X3 + step * (self.RND_N_W + 2), self.RND_NB_Y3, self.RND_N_W, self.RND_N_H)
        
        # Rand notes step buttons channel 4
        self.rand_n4 = [[False] * 16 for _ in range(32)]
        self.RND_NB_X4 = self.RND_NB_X
        self.RND_NB_Y4 = int(542 * VISUAL_SCALE)
        self.RND_N_B_4 = [None] * 16                       
        for step in range(16):
            self.RND_N_B_4[step] = pygame.Rect(self.RND_NB_X4 + step * (self.RND_N_W + 2), self.RND_NB_Y4, self.RND_N_W, self.RND_N_H)

        # Center de los botones
        self.SOLO_BTN_1 = self.VOL1_X - 25, self.VOL1_Y
        self.SOLO_BTN_2 = self.VOL2_X - 25, self.VOL2_Y
        self.SOLO_BTN_3 = self.VOL3_X - 25, self.VOL3_Y
        self.SOLO_BTN_4 = self.VOL4_X - 25, self.VOL4_Y
        self.SOLO_RAD = 4


    def handle_rand_step_button(self, Seq):
        pos = self.pygame.mouse.get_pos()
        if self.RAND_B.collidepoint(pos):
            self.rand_enabled[Seq.patt-1] = not self.rand_enabled[Seq.patt-1]
            print("Rand step enabled click: ", self.rand_enabled[Seq.patt-1])

    def draw_rand_step_button(self, screen, font, Color, Seq):
        color = Color.rand if self.rand_enabled[Seq.patt-1] else (40, 40 ,40)
        self.pygame.draw.rect(screen, color, self.RAND_B)
        text = font.render(f"Random", True, "black" if self.rand_enabled[Seq.patt-1] else "white")
        screen.blit(text, (self.RAND_B.x + 6, self.RAND_B.y + 5))

      
    def draw_rand_notes(self, Seq):
        limit = self.max_steps[Seq.patt -1]
        if self.rnd_notes_enabled:
            for step in range(limit):
                color = self.Color.rand if self.rand_n[Seq.patt -1][step] else (84, 30, 0)
                self.pygame.draw.rect(self.screen, color, (self.RND_N_B[step]))

                color = self.Color.rand if self.rand_n2[Seq.patt -1][step] else (84, 30, 0)
                self.pygame.draw.rect(self.screen, color, (self.RND_N_B_2[step]))

                color = self.Color.rand if self.rand_n3[Seq.patt -1][step] else (84, 30, 0)
                self.pygame.draw.rect(self.screen, color, (self.RND_N_B_3[step]))

                color = self.Color.rand if self.rand_n4[Seq.patt -1][step] else (84, 30, 0)
                self.pygame.draw.rect(self.screen, color, (self.RND_N_B_4[step]))
        else:
            for step in range(limit):
                if self.rand_n[Seq.patt - 1][step]:
                    self.pygame.draw.rect(self.screen, self.Color.rand, (self.RND_N_B[step]))
                
                if self.rand_n2[Seq.patt -1][step]:
                    self.pygame.draw.rect(self.screen, self.Color.rand, (self.RND_N_B_2[step]))
                
                if self.rand_n3[Seq.patt -1][step]:
                    self.pygame.draw.rect(self.screen, self.Color.rand, (self.RND_N_B_3[step]))
                
                if self.rand_n4[Seq.patt -1][step]:
                    self.pygame.draw.rect(self.screen, self.Color.rand, (self.RND_N_B_4[step]))




    def handle_rand_notes_steps(self, Seq):
        if self.rnd_notes_enabled:
            pos = self.pygame.mouse.get_pos()
            for step in range(16):
                if self.RND_N_B[step].collidepoint(pos):
                    self.rand_n[Seq.patt -1][step] = not self.rand_n[Seq.patt -1][step]
                
                if self.RND_N_B_2[step].collidepoint(pos):
                    self.rand_n2[Seq.patt -1][step] = not self.rand_n2[Seq.patt -1][step]
                
                if self.RND_N_B_3[step].collidepoint(pos):
                    self.rand_n3[Seq.patt -1][step] = not self.rand_n3[Seq.patt -1][step]
                
                if self.RND_N_B_4[step].collidepoint(pos):
                    self.rand_n4[Seq.patt -1][step] = not self.rand_n4[Seq.patt -1][step]

    
    def draw_rect_alpha(self, color, rect):
        # Crear una Surface temporal con soporte de alpha (SRCALPHA)
        shape_surf = self.pygame.Surface((rect[2], rect[3]), self.pygame.SRCALPHA)
        shape_surf.fill(color)  # El color debe incluir canal alpha
        self.screen.blit(shape_surf, rect)

    def draw_limit_steps_buttons(self, Seq, font, font_bold2, Color, screen):
        display = self.max_steps[Seq.patt -1]
        text = font_bold2.render(f"{display}", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_SUM_X - (self.MAX_STP_W + 2) ,self.MAX_STP_B_Y + 5))
        
        color_res = (255, 40, 40) if self.act_stp_res else (40, 40, 40)
        color_sum = (255, 40, 40) if self.act_stp_sum else (40, 40, 40)
        
        self.pygame.draw.rect(screen, color_res, (self.MAX_STP_B_RES_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H))
        self.pygame.draw.rect(screen, color_sum, (self.MAX_STP_B_SUM_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H))
        text = font.render(f"-", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_RES_X + 5 ,self.MAX_STP_B_Y + 5))
        text = font.render(f"+", True, Color.w)
        screen.blit(text, (self.MAX_STP_B_SUM_X + 5 ,self.MAX_STP_B_Y + 5))

    def handle_limit_step_buttons(self, Seq):
            pos = self.pygame.mouse.get_pos()
            step_res = self.pygame.Rect(self.MAX_STP_B_RES_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H)
            step_sum = self.pygame.Rect(self.MAX_STP_B_SUM_X, self.MAX_STP_B_Y, self.MAX_STP_W, self.MAX_STP_H)
            if step_res.collidepoint(pos) and self.max_steps[Seq.patt -1] > 1:
                self.act_stp_res = True
                self.pygame.time.set_timer(self.EV_STEP_RES, 200)  # Apagar después de --ms
                self.max_steps[Seq.patt -1] -= 1
            if step_sum.collidepoint(pos) and self.max_steps[Seq.patt -1] < 16:
                self.act_stp_sum = True
                self.pygame.time.set_timer(self.EV_STEP_SUM, 200) 
                self.max_steps[Seq.patt -1] += 1
    
    def event_reset(self, event): # Eventos de color de botones 
        # En tu loop de eventos
        if event.type == self.EV_LFO_B and self.lfo_btn_enabled:
            # Alterna la luz cada 500 ms
            self.act_evlfo = not self.act_evlfo
               
        if event.type == self.EV_RND_GB and self.rnd_notes_enabled:
            # Alterna la luz cada 500 ms
            self.act_evrand_gb = not self.act_evrand_gb
        
        if event.type == self.EV_LENV_GB and self.lenv_enabled:
            # Alterna la luz cada 500 ms
            self.act_ev_lenv = not self.act_ev_lenv
        
        if event.type == self.EV_STEP_RES:
            self.act_stp_res = False
            self.pygame.time.set_timer(self.EV_STEP_RES, 0)
            
        if event.type == self.EV_STEP_SUM:
            self.act_stp_sum = False
            self.pygame.time.set_timer(self.EV_STEP_SUM, 0)

    def draw_lfoenvelope_button(self, screen, font):
        txt_color = "black" if self.lenv_enabled else "white"
        text = font.render("LENV", True, txt_color)
        color = "red" if self.act_ev_lenv else (40, 40, 40)
        self.pygame.draw.rect(screen, color, self.LENV_GB)
        screen.blit(text, (self.LENV_GB.x + 5, self.LENV_GB.y + 4))

    def handle_lfoenvelope_button(self):
        pos = self.pygame.mouse.get_pos()
        if self.LENV_GB.collidepoint(pos):
            self.lenv_enabled = not self.lenv_enabled

            if self.lenv_enabled and self.lfo_btn_enabled:
                self.lfo_btn_enabled = False
                self.pygame.time.set_timer(self.EV_LFO_B, 0)  # 0 desactiva el timer
                self.act_evlfo = False  # apaga la luz

                self.pygame.time.set_timer(self.EV_LENV_GB, 500)  # cada 200 ms
                self.act_ev_lenv = True
                return


            if self.lenv_enabled:
                self.pygame.time.set_timer(self.EV_LENV_GB, 500)  # cada 200 ms
                self.act_ev_lenv = True        
            else:
                self.pygame.time.set_timer(self.EV_LENV_GB, 0)  # 0 desactiva el timer
                self.act_ev_lenv = False  # apaga la luz
               
    

    def draw_randnotes_button(self, screen, font):
        txt_color = "black" if self.rnd_notes_enabled else "white"
        text = font.render("RAND", True, txt_color)
        color = self.Color.rand if self.act_evrand_gb else (64, 30, 40)
        self.pygame.draw.rect(screen, color, self.RAND_GB)
        screen.blit(text, (self.RAND_GB.x + 5, self.RAND_GB.y + 4))

    def handle_randnotes_button(self):
        pos = self.pygame.mouse.get_pos()
        if self.RAND_GB.collidepoint(pos):
            self.rnd_notes_enabled = not self.rnd_notes_enabled
                
            if self.rnd_notes_enabled:
                self.pygame.time.set_timer(self.EV_RND_GB, 500)  # cada 200 ms
                self.act_evrand_gb = True        
            else:
                self.pygame.time.set_timer(self.EV_RND_GB, 0)  # 0 desactiva el timer
                self.act_evrand_gb = False  # apaga la luz
               

    def draw_lfo_button(self, screen, font):
        txt_color = "black" if self.lfo_btn_enabled else "white"
        text = font.render("LFOs", True, txt_color)
        color = "red" if self.act_evlfo else (40, 40, 40)
        self.pygame.draw.rect(screen, color, self.LFO_B)
        screen.blit(text, (self.LFO_B.x + 5, self.LFO_B.y + 4))

    def handle_lfo_button(self):
        pos = self.pygame.mouse.get_pos()
        if self.LFO_B.collidepoint(pos):
            self.lfo_btn_enabled = not self.lfo_btn_enabled

            if self.lfo_btn_enabled and self.lenv_enabled:
                self.lenv_enabled = False
                self.pygame.time.set_timer(self.EV_LENV_GB, 0)  # 0 desactiva el timer
                self.act_ev_lenv = False  # apaga la luz
                
                self.pygame.time.set_timer(self.EV_LFO_B, 500)  # cada 200 ms
                self.act_evlfo = True
                return
                        
            if self.lfo_btn_enabled and not self.act_ev_lenv:    
                self.pygame.time.set_timer(self.EV_LFO_B, 500)  # cada 200 ms
                self.act_evlfo = True
                print("Señalero activado")
            else:
                self.pygame.time.set_timer(self.EV_LFO_B, 0)  # 0 desactiva el timer
                self.act_evlfo = False  # apaga la luz
                print("Señalero desactivado")
    
    
    def bajar_semitono(self, channel):
        # Subir un semitono
        if self.note_index[channel] < len(self.notes_list) - 1:
            self.note_index[channel] += 1
            self.current_note[channel] = self.notes_list[self.note_index[channel]]
        
        return self.current_note[channel]

    def subir_semitono(self, channel):
        # Bajar un semitono
        if self.note_index[channel] > 0:
            self.note_index[channel] -= 1
            self.current_note[channel] = self.notes_list[self.note_index[channel]]

        return self.current_note[channel]
    
   

    def get_factor(self, channel):
        # Obtener el factor de tono actual
        return self.NOTAS[self.current_note[channel]]    



    def handle_patterns(self, Seq, Patt, Sound, Samples):     
        from src.handle import restart_audio_stream
        pygame = self.pygame
        seq1_channels = 24
        pos = pygame.mouse.get_pos()
        for channel_idx in range(4): # Recorre la matrix de las patterns
            for step_idx in range(16):
                test_play = False
                x, y = self.step_sq2_place(channel_idx, step_idx) # Ubicacion predeterminada de los steps
                rect = pygame.Rect(x, y, self.STEP_WIDTH, self.STEP_HEIGHT)
                if rect.collidepoint(pos):
                    test_play = True
                    restart_audio_stream()
                            
                    Patt.mtx_p_2[Seq.patt - 1][channel_idx][step_idx] = 1 - Patt.mtx_p_2[Seq.patt - 1][channel_idx][step_idx]
                            
                    if test_play and not Seq.playing:
                        vol = self.sq2_ch_vols[channel_idx] * Seq.m_vol
                        pan = self.sq2_pan[channel_idx]
                        tone = self.sq2_note[Seq.patt - 1][channel_idx][step_idx]
                        test_play, self.count[channel_idx + seq1_channels][step_idx] = Sound.test_step(self.count[channel_idx + seq1_channels][step_idx], channel_idx + seq1_channels, Patt.mtx_p_2[Seq.patt - 1][channel_idx][step_idx], tone, vol, pan, Seq, Samples)

                        
                notes_sum = pygame.Rect(x, y - 34, self.STEP_WIDTH, self.STEP_HEIGHT / 2)
                if notes_sum.collidepoint(pos): # Si toca en la suma                
                    note = self.subir_semitono(channel_idx)

                    self.txt2_note[Seq.patt - 1][channel_idx][step_idx] = note   # Almacena el indice de la nota
                    self.sq2_note[Seq.patt - 1][channel_idx][step_idx] = self.get_factor(channel_idx)    # Almacena el valor del tono

                note_rest = pygame.Rect(x, y - 10, self.STEP_WIDTH, self.STEP_HEIGHT / 2)
                if note_rest.collidepoint(pos): # Si toca en la resta                           
                    note = self.bajar_semitono(channel_idx)       
                    self.txt2_note[Seq.patt - 1][channel_idx][step_idx] = note   # Almacena el indice de la nota
                    self.sq2_note[Seq.patt - 1][channel_idx][step_idx] = self.get_factor(channel_idx)    # Almacena el valor del tono

    def seq2_logo_image(self, pos_x, pos_y, size_x, size_y, screen, picture):
            pygame = self.pygame       
            pic_scale = pygame.transform.scale(picture, (size_x, size_y))  # Se pasa como tupla
            pic_rec = pic_scale.get_rect(center=(pos_x, pos_y))  # Se usa pic_scale en lugar de pic
            screen.blit(pic_scale, pic_rec)

    def step_sq2_place(self, channel, step_idx):
        x = self.DRAW_X + step_idx * (self.STEP_WIDTH + self.STEP_MARGIN)
        y = int(180 + channel * (self.CHANNEL_HEIGHT_2))
        return x , y


    def handle_channel_solo(self, Seq, Sound):
        from src.mixer import handle_check_allchannels
        pos = self.pygame.mouse.get_pos()
       
        for i in range(4):
            channel = 24 + i
            radius = self.SOLO_RAD
            center =  getattr(self, f"SOLO_BTN_{i+1}")  # obtiene el atributo dinámicamente
            dx = pos[0] - center[0]
            dy = pos[1] - center[1]
            dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana
            if dist <= radius:
                Seq.solo[channel] = not Seq.solo[channel]
                handle_check_allchannels(Seq, Sound)
            


    def draw_channel_solo(self, Seq):
        for i in range(4):
            channel = 24 + i
            colortxt = (0, 255, 0) if Seq.solo[channel] else self.Color.w
            text = self.font.render("S", True, colortxt)
            color = (0, 255, 0) if Seq.solo[channel] else (20, 94, 20)
            pos = getattr(self, f"SOLO_BTN_{i+1}")  # obtiene el atributo dinámicamente
            self.screen.blit(text, (pos[0] - 2, pos[1] + 10))
            self.pygame.draw.circle(self.screen, color, pos, self.SOLO_RAD)

        
    def draw_aclctstp_actidx(self, patt_active, step, x, y, Seq):
        if patt_active == 1 and Seq.disp_sq2_idx == step and Seq.playing:
            self.pygame.draw.rect(self.screen, self.Color.actstp_actindex, (x, y, self.STEP_WIDTH, self.STEP_HEIGHT))  


    def draw_step_matrix(self, Pestania, Patt, Seq):
       
        font_small = self.font_small
        font = self.font
        pygame = self.pygame
        screen = self.screen
        Color = self.Color
        VISUAL_SCALE = self.VISUAL_SCALE
        sum_text = font.render("+", True, Color.w)
        rest_txt = font.render("-", True, Color.w)
        limit = self.max_steps[Seq.patt -1]
        for channel in range(4):         
            for step_idx in range(16):
                                     
                x, y = self.step_sq2_place(channel, step_idx) # Ubicacion predeterminada de los steps sq2
                    
                if step_idx < limit:
                    if not self.rand_enabled[Seq.patt-1] and Seq.solo[channel + 24]:
                        color = "green" if Patt.mtx_p_2[Seq.patt - 1][channel][step_idx] == 1 else Color.inactive_steps
                    elif not self.rand_enabled[Seq.patt-1]:
                        color = Color.r if Patt.mtx_p_2[Seq.patt - 1][channel][step_idx] == 1 else Color.inactive_steps
                    else:
                        color = Color.rand if Patt.mtx_p_2[Seq.patt - 1][channel][step_idx] == 1 else Color.inactive_steps
                    
                    pygame.draw.rect(screen, color, (x, y, self.STEP_WIDTH, self.STEP_HEIGHT))
                    self.draw_aclctstp_actidx(Patt.mtx_p_2[Seq.patt-1][channel][step_idx], step_idx, x, y, Seq)
                else:
                    color = (*Color.inactive_steps, self.TRANSPARENT)
                    self.draw_rect_alpha(color, (x, y, self.STEP_WIDTH, self.STEP_HEIGHT))

                text = self.txt2_note[Seq.patt - 1][channel][step_idx]
                note_txt = font_small.render(f"{text}", True, (0, 0, 0))                  
                    
                pygame.draw.rect(screen, Pestania.btn_color, (x, (y - 34), self.STEP_WIDTH, self.STEP_HEIGHT / 2)) # Suma
                pygame.draw.rect(screen, Color.w, (x, (y - 25), self.STEP_WIDTH, self.STEP_HEIGHT))
                pygame.draw.rect(screen, Pestania.btn_color, (x, y - 10, self.STEP_WIDTH, self.STEP_HEIGHT / 2)) # Resta
                screen.blit(sum_text, (x + 6 * VISUAL_SCALE, y - 38))
                screen.blit(rest_txt, (x + 6 * VISUAL_SCALE, y - 15))
                screen.blit(note_txt, (x + 1 * VISUAL_SCALE, y - 30 * VISUAL_SCALE))
            
    
    def draw_step_index_position(self, Seq, sum_h=120): # sum_h cambia la altura del indice superior
        from config.variables import DRAW_X2, STP_IDX_Y
    
        limit = self.max_steps[Seq.patt -1]
        tcolor = (*self.Color.inactive_steps, self.TRANSPARENT)         
        for i in range(16): 
            num_text = self.font_small.render(str(i + 1), True, self.Color.w)
            self.screen.blit(num_text, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 9, 5 + (sum_h)))  
            self.screen.blit(num_text, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 9, STP_IDX_Y + 10))
            
            if i < limit:
                if  Seq.disp_sq2_idx == i:
                    self.pygame.draw.rect(self.screen, self.Color.gn, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, 20 + (sum_h), self.STEP_WIDTH, self.STEP_HEIGHT / 4))
                    self.pygame.draw.rect(self.screen, self.Color.gn, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, STP_IDX_Y, self.STEP_WIDTH, self.STEP_HEIGHT / 4))
                else:              
                    self.pygame.draw.rect(self.screen, self.Color.inactive_steps, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, 20 + (sum_h), self.STEP_WIDTH, self.STEP_HEIGHT / 4))
                    self.pygame.draw.rect(self.screen, self.Color.inactive_steps, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, STP_IDX_Y, self.STEP_WIDTH, self.STEP_HEIGHT / 4))
            else:
                self.draw_rect_alpha(tcolor, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, 20 + (sum_h), self.STEP_WIDTH, self.STEP_HEIGHT / 4))
                self.draw_rect_alpha(tcolor, (DRAW_X2 + i * (self.STEP_WIDTH + self.STEP_MARGIN) + self.STEP_WIDTH // 2 - 10, STP_IDX_Y, self.STEP_WIDTH, self.STEP_HEIGHT / 4))
           

            

    def reset_clicks_mouse_up(self, Pestania):
        if Pestania.sequencer_2:  
            print("Reset clicks sq2")
            self.vol1_pressed = False
            self.vol2_pressed = False
            self.vol3_pressed = False
            self.vol4_pressed = False
            self.pan1_pressed = False
            self.pan2_pressed = False
            self.pan3_pressed = False
            self.pan4_pressed = False
            self.last_y = 0


    def handle_all_envelopes_vol_buttons(self, channel_idx, x, y, w=15, h=15, dif_x=-7, dif_y=19):
        pygame = self.pygame
        lfo_num = self.env_vol_num[channel_idx]
        enabled = self.env_vol_enabled[channel_idx]
        
        if not self.lenv_enabled or self.lfo_vol_enabled[channel_idx]:
            return lfo_num, enabled
        
        from config.variables import lfo_envs
        lfo_env = lfo_envs[lfo_num]

        pos = pygame.mouse.get_pos()
        rect = pygame.Rect(x + dif_x, y + dif_y, w, h)
        
        if rect.collidepoint(pos) and pygame.mouse.get_pressed()[0]:
            if not enabled:
                lfo_env.active = True
                # Activar LFO para este canal
                lfo_env.add_target(self.sq2_ch_vols, channel_idx, min_val=0.0, max_val=1.0)
                enabled = True
            else:
                # Desactivar LFO
                lfo_env.remove_target(self.sq2_ch_vols, channel_idx)
                enabled = False
            return lfo_num, enabled

        elif rect.collidepoint(pos) and pygame.mouse.get_pressed()[2]:
            # Clic derecho: cambiar LFO asignado
            lfo_env.remove_target(self.sq2_ch_vols, channel_idx)
            enabled = False
            lfo_num = (lfo_num + 1) % 4
            return lfo_num, enabled

        return lfo_num, enabled


    
    def handle_all_envelopes_pan_buttons(self, channel_idx, x, y, w=15, h=15, dif_x=-7, dif_y=19):
        pygame = self.pygame
        enabled = self.env_pan_enabled[channel_idx]
        lfo_num = self.env_pan_num[channel_idx]

        if not self.lenv_enabled or self.lfo_pan_enabled[channel_idx]:
            return lfo_num, enabled
        
        from config.variables import lfo_envs
        lfo_env = lfo_envs[lfo_num]

        pos = pygame.mouse.get_pos()
        rect = pygame.Rect(x + dif_x, y + dif_y, w, h)
        
        if rect.collidepoint(pos) and pygame.mouse.get_pressed()[0]:
            if not enabled:
                lfo_env.active = True
                # Activar LFO para este canal
                lfo_env.add_target(self.sq2_pan, channel_idx, min_val=-1.0, max_val=1.0)
                enabled = True
            else:
                # Desactivar LFO
                lfo_env.remove_target(self.sq2_pan, channel_idx)
                enabled = False
            return lfo_num, enabled

        elif rect.collidepoint(pos) and pygame.mouse.get_pressed()[2]:
            # Clic derecho: cambiar LFO asignado
            lfo_env.remove_target(self.sq2_pan, channel_idx)
            enabled = False
            lfo_num = (lfo_num + 1) % 4
            return lfo_num, enabled

        return lfo_num, enabled

    
    def draw_all_envelopes_butons(self, pos_x, pos_y, enabled:bool, lfo_num, w=15, h=15, dif_x=-7, dif_y=19):
        pygame = self.pygame
        font = self.font
        screen = self.screen    
        color = (0, 255, 0) if enabled else (90, 90, 0)

        if self.lenv_enabled or enabled:
            pygame.draw.rect(screen, color, (pos_x + dif_x, pos_y + dif_y, w, h))        
            textcolor = (40, 0, 0) if enabled else (0, 0, 0)
            text = font.render(f"{lfo_num + 1}", True, textcolor)
            screen.blit(text, (pos_x -2, pos_y + dif_y))

    def draw_sq2_pan_knob(self, id, PX, PY, pot_val, pressed, txt="Pan", intensidad=132):
        font = self.font
        pygame = self.pygame
        screen = self.screen
        Color = self.Color
        radius = self.RADIUS
        text = font.render(f"{txt}", True, Color.w)
        screen.blit(text, (PX - 9, PY - 26))
        value = max(-1.0, min(1.0, pot_val))
        angle = value * intensidad  # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
        angle -= 90
        center = PX, PY
        color_ = Color.bk_knob if Color.skin_selected != 0 else Color.semi_bk_knob
        pygame.draw.circle(screen, color_, center, radius)
        # Calcular la posición del punto rojo
        inner_radius = radius - 6
        rad = math.radians(angle)
        x = center[0] + inner_radius * math.cos(rad)
        y = center[1] + inner_radius * math.sin(rad)
        pygame.draw.circle(screen, "red", (int(x), int(y)), 2)

        if self.lfo_btn_enabled or self.lfo_pan_enabled[id]:
            draw_lfo_buton(self.pygame, self.font, self.screen, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_pan_enabled[id], self.lfo_pan_num[id], True)
        
        self.draw_slider_mouse_text_value(pressed, value, screen, font)    


    def draw_sq2_vol_knob(self, id, PX, PY, pot_val, pressed, txt="Vol", intensidad=264):
        font = self.font
        pygame = self.pygame
        screen = self.screen
        Color = self.Color
        radius = self.RADIUS
        text = font.render(f"{txt}", True, Color.w)
        screen.blit(text, (PX - 9, PY - 26))
        value = 0.0 if pot_val == None else pot_val
        value = max(0.0, min(1.0, value))
        angle = value * intensidad  # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
        angle -= 230
        center = PX, PY
        color_ = Color.bk_knob if Color.skin_selected != 0 else Color.semi_bk_knob
        pygame.draw.circle(screen, color_, center, radius)
        # Calcular la posición del punto rojo
        inner_radius = radius - 6
        rad = math.radians(angle)
        x = center[0] + inner_radius * math.cos(rad)
        y = center[1] + inner_radius * math.sin(rad)
        pygame.draw.circle(screen, "red", (int(x), int(y)), 2)

        
        if self.env_vol_enabled[id]:
            pass#    print("Value del vol pote id", id, "current value", value)

        
        if self.lfo_btn_enabled or self.lfo_vol_enabled[id]:
            draw_lfo_buton(self.pygame, self.font, self.screen, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_vol_enabled[id], self.lfo_vol_num[id], True)
        
        self.draw_slider_mouse_text_value(pressed, pot_val, screen, font)

    
    def set_vol1(self, value):
        min_val = 0.0
        max_val = 1.0
        self.sq2_ch_vols[0] = min_val + value * (max_val - min_val) 
    
    def set_vol2(self, value):
        min_val = 0.0
        max_val = 1.0
        self.sq2_ch_vols[1] = min_val + value * (max_val - min_val) 
    
    def set_vol3(self, value):
        min_val = 0.0
        max_val = 1.0
        self.sq2_ch_vols[2] = min_val + value * (max_val - min_val) 

    def set_vol4(self, value):
        min_val = 0.0
        max_val = 1.0
        self.sq2_ch_vols[3] = min_val + value * (max_val - min_val) 


    def set_pan1(self, value):
        min_val = -1.0
        max_val = 1.0
        self.sq2_pan[0] = min_val + value * (max_val - min_val)

    def set_pan2(self, value):
        min_val = -1.0
        max_val = 1.0
        self.sq2_pan[1] = min_val + value * (max_val - min_val)      
    
    def set_pan3(self, value):
        min_val = -1.0
        max_val = 1.0
        self.sq2_pan[2] = min_val + value * (max_val - min_val)      

    def set_pan4(self, value):
        min_val = -1.0
        max_val = 1.0
        self.sq2_pan[3] = min_val + value * (max_val - min_val)      

      
    def handle_vol_knob_click(self, id, PX, PY, Seq, lfo_w=15, lfo_h=15, w=5, h=70):

        pygame = self.pygame
        pos = pygame.mouse.get_pos()
        center = PX, PY
        dx = pos[0] - center[0]
        dy = pos[1] - center[1]
        dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana
        lfobtn = pygame.Rect(PX - self.LFO_BDIF_X - w, PY - self.LFO_BDIF_Y + h, lfo_w, lfo_h)

        if lfobtn.collidepoint(pos) and self.lfo_btn_enabled:    # Calcular si se toco el boton del lfo calculamos cual fue
            if id == 0:
                  self.lfo_vol_num[id], self.lfo_vol_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_vol_num[id], self.set_vol1, self.lfo_vol_enabled[id])
            elif id == 1:
                  self.lfo_vol_num[id], self.lfo_vol_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_vol_num[id], self.set_vol2, self.lfo_vol_enabled[id])
            elif id == 2:
                  self.lfo_vol_num[id], self.lfo_vol_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_vol_num[id], self.set_vol3, self.lfo_vol_enabled[id])
            elif id == 3:
                  self.lfo_vol_num[id], self.lfo_vol_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_vol_num[id], self.set_vol4, self.lfo_vol_enabled[id])

        #print("Lfo id ", self.lfo_id)

        if self.lfo_vol_enabled[id] or self.env_vol_enabled[id]:
            return False
    
        if dist <= self.RADIUS:   # dentro del círculo
            _, mouse_y = pygame.mouse.get_pos()
            self.last_y = mouse_y        
            print("Click ", PX, " ", PY)
            return True
        
    
    def handle_pan_knob_click(self, id, PX, PY, Seq, lfo_w=15, lfo_h=15, w=5, h=70):

        pygame = self.pygame
        pos = pygame.mouse.get_pos()
        center = PX, PY
        dx = pos[0] - center[0]
        dy = pos[1] - center[1]
        dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana
        lfobtn = pygame.Rect(PX - self.LFO_BDIF_X - w, PY - self.LFO_BDIF_Y + h, lfo_w, lfo_h)

        if lfobtn.collidepoint(pos) and self.lfo_btn_enabled: # Calcular si se toco el boton del lfo calculamos cual fue
            if id == 0:
                  self.lfo_pan_num[id], self.lfo_pan_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_pan_num[id], self.set_pan1, self.lfo_pan_enabled[id])
            elif id == 1:
                  self.lfo_pan_num[id], self.lfo_pan_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_pan_num[id], self.set_pan2, self.lfo_pan_enabled[id])
            elif id == 2:
                  self.lfo_pan_num[id], self.lfo_pan_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_pan_num[id], self.set_pan3, self.lfo_pan_enabled[id])
            elif id == 3:
                  self.lfo_pan_num[id], self.lfo_pan_enabled[id] = handle_lfo_click(self.lfos, self.pygame, Seq, PX - self.LFO_BDIF_X, PY - self.LFO_BDIF_Y, self.lfo_pan_num[id], self.set_pan4, self.lfo_pan_enabled[id])

        #print("Lfo id ", self.lfo_id)

        if self.env_pan_enabled[id] or self.lfo_pan_enabled[id]:
            return False
    
        if dist <= self.RADIUS:   # dentro del círculo
            _, mouse_y = pygame.mouse.get_pos()
            self.last_y = mouse_y        
            print("Click ", PX, " ", PY)
            return True


    def draw_slider_mouse_text_value(self, pressed, value, screen, font_bold):
        if not pressed:
            return
        
        pygame = self.pygame
        pos = pygame.mouse.get_pos()
        rect = pygame.Rect(pos[0] + 2, pos[1] - 16, 35, 14)
        pygame.draw.rect(screen, "black", rect)
        text = font_bold.render(f"{value:.2f}", True, "white")
        text_rect = text.get_rect(center=(pos[0] + 20, pos[1] - 10))
        screen.blit(text, text_rect)

    def handle_vol_knob_drag(self, pressed, pot_val, sensitivity=0.01):
        if not pressed:
            return pot_val
        
        pygame = self.pygame
        mouse_y = pygame.mouse.get_pos()[1]
        dy = self.last_y - mouse_y 
        self.last_y = mouse_y    
        pot_val = 0.0 if pot_val == None else pot_val
        pot_val += dy * sensitivity # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
        pot_val = max(0.0, min(1.0, pot_val))
        print("Vol val ", pot_val)
        return pot_val

    def handle_pan_knob_drag(self, pressed, pot_val, sensitivity=0.02):
        if not pressed:
            return pot_val
        
        pygame = self.pygame
        mouse_y = pygame.mouse.get_pos()[1]
        dy = self.last_y - mouse_y 
        self.last_y = mouse_y      
        pot_val = 0.0 if pot_val == None else pot_val
        pot_val += dy * sensitivity                  # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
        pot_val = max(-1.0, min(1.0, pot_val))
        print("Pan val ", pot_val)
        return pot_val

    def handle_global_sq2_click(self, Pestania, Seq, Patt, Sound): # Mouse Down
        if Pestania.confirm_close or not Pestania.sequencer_2:
            return
              
        self.vol1_pressed = self.handle_vol_knob_click(0, self.VOL1_X, self.VOL1_Y, Seq)
        self.vol2_pressed = self.handle_vol_knob_click(1, self.VOL2_X, self.VOL2_Y, Seq)
        self.vol3_pressed = self.handle_vol_knob_click(2, self.VOL3_X, self.VOL3_Y, Seq)
        self.vol4_pressed = self.handle_vol_knob_click(3, self.VOL4_X, self.VOL4_Y, Seq)
        self.pan1_pressed = self.handle_pan_knob_click(0, self.PAN1_X, self.PAN1_Y, Seq)
        self.pan2_pressed = self.handle_pan_knob_click(1, self.PAN2_X, self.PAN2_Y, Seq)
        self.pan3_pressed = self.handle_pan_knob_click(2, self.PAN3_X, self.PAN3_Y, Seq)
        self.pan4_pressed = self.handle_pan_knob_click(3, self.PAN4_X, self.PAN4_Y, Seq) 
        self.handle_patterns(Seq, Patt, Sound, self.Samples)
        self.handle_lfo_button()
        self.handle_lfoenvelope_button()
        self.handle_limit_step_buttons(Seq)
        self.handle_randnotes_button()
        self.handle_rand_notes_steps(Seq)
        self.handle_rand_step_button(Seq)
        self.handle_channel_solo(Seq, Sound)
        self.env_vol_num[0], self.env_vol_enabled[0] = self.handle_all_envelopes_vol_buttons(0, self.VOL1_X, self.VOL1_Y)
        self.env_vol_num[1], self.env_vol_enabled[1] = self.handle_all_envelopes_vol_buttons(1, self.VOL2_X, self.VOL2_Y)
        self.env_vol_num[2], self.env_vol_enabled[2] = self.handle_all_envelopes_vol_buttons(2, self.VOL3_X, self.VOL3_Y)
        self.env_vol_num[3], self.env_vol_enabled[3] = self.handle_all_envelopes_vol_buttons(3, self.VOL4_X, self.VOL4_Y)
        self.env_pan_num[0], self.env_pan_enabled[0] = self.handle_all_envelopes_pan_buttons(0, self.PAN1_X, self.PAN1_Y)
        self.env_pan_num[1], self.env_pan_enabled[1] = self.handle_all_envelopes_pan_buttons(1, self.PAN2_X, self.PAN2_Y)
        self.env_pan_num[2], self.env_pan_enabled[2] = self.handle_all_envelopes_pan_buttons(2, self.PAN3_X, self.PAN3_Y)
        self.env_pan_num[3], self.env_pan_enabled[3] = self.handle_all_envelopes_pan_buttons(3, self.PAN4_X, self.PAN4_Y)

    def handle_global_sq2_drag(self, Pestania, Seq): # Mouse Motion
        if Pestania.confirm_close or not Pestania.sequencer_2:
            return
        
        self.sq2_ch_vols[0] = self.handle_vol_knob_drag(self.vol1_pressed, self.sq2_ch_vols[0])
        self.sq2_ch_vols[1] = self.handle_vol_knob_drag(self.vol2_pressed, self.sq2_ch_vols[1])
        self.sq2_ch_vols[2] = self.handle_vol_knob_drag(self.vol3_pressed, self.sq2_ch_vols[2])
        self.sq2_ch_vols[3] = self.handle_vol_knob_drag(self.vol4_pressed, self.sq2_ch_vols[3])
        self.sq2_pan[0] = self.handle_pan_knob_drag(self.pan1_pressed, self.sq2_pan[0])
        self.sq2_pan[1] = self.handle_pan_knob_drag(self.pan2_pressed, self.sq2_pan[1])
        self.sq2_pan[2] = self.handle_pan_knob_drag(self.pan3_pressed, self.sq2_pan[2])
        self.sq2_pan[3] = self.handle_pan_knob_drag(self.pan4_pressed, self.sq2_pan[3])
            

    def draw_global_sq2(self, Pestania, Seq, Patt): # Global Draw
        if Pestania.confirm_close or not Pestania.sequencer_2:
            return
        
        self.seq2_logo_image(self.WINDOW_WIDTH * 0.48, 62, 245, 140, self.screen, self.pic)  
        self.draw_sq2_vol_knob(0, self.VOL1_X, self.VOL1_Y, self.sq2_ch_vols[0], self.vol1_pressed)
        self.draw_sq2_vol_knob(1, self.VOL2_X, self.VOL2_Y, self.sq2_ch_vols[1], self.vol2_pressed)
        self.draw_sq2_vol_knob(2, self.VOL3_X, self.VOL3_Y, self.sq2_ch_vols[2], self.vol3_pressed)
        self.draw_sq2_vol_knob(3, self.VOL4_X, self.VOL4_Y, self.sq2_ch_vols[3], self.vol4_pressed)
        self.draw_sq2_pan_knob(0, self.PAN1_X, self.PAN1_Y, self.sq2_pan[0], self.pan1_pressed)
        self.draw_sq2_pan_knob(1, self.PAN2_X, self.PAN2_Y, self.sq2_pan[1], self.pan2_pressed)
        self.draw_sq2_pan_knob(2, self.PAN3_X, self.PAN3_Y, self.sq2_pan[2], self.pan3_pressed)
        self.draw_sq2_pan_knob(3, self.PAN4_X, self.PAN4_Y, self.sq2_pan[3], self.pan4_pressed)
        self.draw_step_matrix(Pestania, Patt, Seq)
        self.draw_step_index_position(Seq)
        self.draw_lfo_button(self.screen, self.font)
        self.draw_randnotes_button(self.screen, self.font)
        self.draw_limit_steps_buttons(Seq, self.font, self.font_bold2, self.Color, self.screen)
        self.draw_rand_notes(Seq)
        self.draw_rand_step_button(self.screen, self.font, self.Color, Seq)
        self.draw_channel_solo(Seq)
        self.draw_lfoenvelope_button(self.screen, self.font)
        self.draw_all_envelopes_butons(self.VOL1_X, self.VOL1_Y, self.env_vol_enabled[0], self.env_vol_num[0])
        self.draw_all_envelopes_butons(self.VOL2_X, self.VOL2_Y, self.env_vol_enabled[1], self.env_vol_num[1])
        self.draw_all_envelopes_butons(self.VOL3_X, self.VOL3_Y, self.env_vol_enabled[2], self.env_vol_num[2])
        self.draw_all_envelopes_butons(self.VOL4_X, self.VOL4_Y, self.env_vol_enabled[3], self.env_vol_num[3])
        self.draw_all_envelopes_butons(self.PAN1_X, self.PAN1_Y, self.env_pan_enabled[0], self.env_pan_num[0])
        self.draw_all_envelopes_butons(self.PAN2_X, self.PAN2_Y, self.env_pan_enabled[1], self.env_pan_num[1])
        self.draw_all_envelopes_butons(self.PAN3_X, self.PAN3_Y, self.env_pan_enabled[2], self.env_pan_num[2])
        self.draw_all_envelopes_butons(self.PAN4_X, self.PAN4_Y, self.env_pan_enabled[3], self.env_pan_num[3])