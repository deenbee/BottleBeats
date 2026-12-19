from src.i18n import tr
class Buttons:
         
    def __init__(self, pygame, Samples, VISUAL_SCALE, VISUAL_POS_X, WINDOW_WIDTH, WINDOW_HEIGHT):

        self.slider_selected = 0
        self.mouse_pressed = False

        self.play_song = True

        #self.confirm_close = False      # Confirma si quiere salir de la aplicacion 
        self.largo = len(Samples.wav_files)
        self.color_text = (255, 255, 255) # Color de texto de los botones
        self.color_actual = (255, 225, 255)
        self.on_color = (255, 0, 0)   # Color por defecto de los botones activos
        self.off_color = (60, 20, 20) # Color por defecto de los botones inactivos
        self.color_bank = [self.on_color, self.off_color, self.off_color, self.off_color] # Color por default de los bancos
                        
        self.color_bank_numbers = [self.on_color, self.off_color, self.off_color, self.off_color, self.off_color, self.off_color, self.off_color, self.off_color]
        
        self.bank_number = 0           # Nuero del digitos 1-8 del banco seleccionado
        self.number_state = [0] * 8
        self.number_state[0] = 1       # Inicia por defecto un valor en la primera posicion

        self.bank = 0                  # Numero del banco seleccionado A-B-C-D        
        self.state = [0] * 4
        self.state[0] = 1              # Inicia por defecto un valor en la primera posicion
        
        self.gupo = 0
        self.numero = 0

        self.color_write = self.off_color
        self.write_mode = False

        self.pulsador = False              # Control de botones de las flechas del song position
        self.pulsador_patt_num = False     # Control de pulsador de 1-8
        self.pulsador_bank_num = False     # Control de pulsador de banco A-B-C-D
        
        SEQ1_CHANNELS = 24
        SEQ2_CHANNELS = 4
        self.clipboard = [[0] * 16 for _ in range(SEQ1_CHANNELS)]                  # Copied temp memory of active pattern
        self.clipboard_2 = [[0] * 16 for _ in range(SEQ2_CHANNELS)]                 # Copied temp memory of active pattern
        self.clipboard_notes = [[0] * 16 for _ in range(SEQ2_CHANNELS)]             # Copied temp values notes of sequencer2
        self.clipboard_txt_notes = [[""] * 16 for _ in range(SEQ2_CHANNELS)]        # Copied temp note text of sequencer 2

        self.clipb_sy_step = [[0] * 16 for _ in range(2)] 
        self.clipb_sy_cut = [[0] * 16 for _ in range(2)] 
        self.clipb_sy_res = [[0] * 16 for _ in range(2)]
        self.clipb_sy_notes = [[0] * 16 for _ in range(2)]
        self.clipb_sy_att = [0.1] * 2
        self.clipb_sy_dec = [0.1] * 2
        self.clipb_sy_sus = [0.1] * 2
        self.clipb_sy_maxsteps = [0] * 2
                  
        self.patterns_numeros = [[0] * 8 for _ in range(4)]

        self.color_copy = (self.off_color)
        self.color_paste = (self.off_color)
        
        COPY_PASTE_Y = - 70
        self.COPY_BTN = pygame.Rect(int(VISUAL_POS_X + 700 * VISUAL_SCALE), int(COPY_PASTE_Y + 250 * VISUAL_SCALE), int(50 * VISUAL_SCALE), int(30 * VISUAL_SCALE))
        self.PASTE_BTN = pygame.Rect(int(VISUAL_POS_X + 760 * VISUAL_SCALE), int(COPY_PASTE_Y + 250 * VISUAL_SCALE), int(50 * VISUAL_SCALE), int(30 * VISUAL_SCALE))

        self.color_flechas_izq = (self.on_color)
        self.color_flechas_der = (self.on_color)

        self.skin_color = [self.off_color] * 9

        w = int(WINDOW_WIDTH * VISUAL_SCALE)
        h = int(WINDOW_HEIGHT * VISUAL_SCALE)

        self.BTN_CLOSE_NO = pygame.Rect(int(w / 2 - 50 * VISUAL_SCALE),int(h / 3 + 50 * VISUAL_SCALE),int(100 * VISUAL_SCALE),int(40 * VISUAL_SCALE))
        self.BTN_CLOSE_YES = pygame.Rect(int(w / 2 + 70 * VISUAL_SCALE), int(h / 3 + 50 * VISUAL_SCALE), int(100 * VISUAL_SCALE),int(40 * VISUAL_SCALE))
        self.BOX_CLOSE = pygame.Rect(int(w / 2 - 140 * VISUAL_SCALE), int(h / 3 - 5 * VISUAL_SCALE),int(400 * VISUAL_SCALE), int(130 * VISUAL_SCALE))
           
        
        scale = VISUAL_SCALE
        position_x = VISUAL_POS_X
        POSITION_X2 = VISUAL_POS_X + 5
        POSITION_Y2 = -113
        # Triángulos Flechas de Song Position
        self.T1V1 = (int((POSITION_X2 + 700 + 1) * scale), int((POSITION_Y2 + 190 - 19) * scale))
        self.T1V2 = (int((POSITION_X2 + 730 + 1) * scale), int((POSITION_Y2 + 200 - 19) * scale))
        self.T1V3 = (int((POSITION_X2 + 730 + 1) * scale), int((POSITION_Y2 + 180 - 19) * scale))
        self.TRI_BL = [self.T1V1, self.T1V2, self.T1V3]

        self.T2V1 = (int((POSITION_X2 + 790 + 10) * scale), int((POSITION_Y2 + 190 - 19) * scale))
        self.T2V2 = (int((POSITION_X2 + 760 + 10) * scale), int((POSITION_Y2 + 200 - 19) * scale))
        self.T2V3 = (int((POSITION_X2 + 760 + 10) * scale), int((POSITION_Y2 + 180 - 19) * scale))
        self.TRI_BR = [self.T2V1, self.T2V2, self.T2V3]

        # Referencia flechas Song Position
        self.RF_T1 = pygame.Rect(int(position_x + 5 + 688 * scale), int(POSITION_Y2 + 190 * scale), int(45 * scale), int(30 * scale))
        self.RF_T2 = pygame.Rect(int(position_x + 5 + 760 * scale), int(POSITION_Y2 + 190 * scale), int(45 * scale), int(30 * scale))

        POSITION_Y3 = POSITION_Y2 + 40
        # Pattern BOX diseño cuadrado
        self.PTN_BOX_D = pygame.Rect(int(position_x + 690 * scale), int(POSITION_Y3 + 290 * scale), int(130 * scale), int(170 * scale))

        # Pattern BOX 1–8
        self.PTN_1 = pygame.Rect(int(position_x + 700 * scale), int(POSITION_Y3 + 300 * scale), int(20 * scale), int(25 * scale))
        self.PTN_2 = pygame.Rect(int(position_x + 730 * scale), int(POSITION_Y3 + 300 * scale), int(20 * scale), int(25 * scale))
        self.PTN_3 = pygame.Rect(int(position_x + 760 * scale), int(POSITION_Y3 + 300 * scale), int(20 * scale), int(25 * scale))
        self.PTN_4 = pygame.Rect(int(position_x + 790 * scale), int(POSITION_Y3 + 300 * scale), int(20 * scale), int(25 * scale))
        self.PTN_5 = pygame.Rect(int(position_x + 700 * scale), int(POSITION_Y3 + 330 * scale), int(20 * scale), int(25 * scale))
        self.PTN_6 = pygame.Rect(int(position_x + 730 * scale), int(POSITION_Y3 + 330 * scale), int(20 * scale), int(25 * scale))
        self.PTN_7 = pygame.Rect(int(position_x + 760 * scale), int(POSITION_Y3 + 330 * scale), int(20 * scale), int(25 * scale))
        self.PTN_8 = pygame.Rect(int(position_x + 790 * scale), int(POSITION_Y3 + 330 * scale), int(20 * scale), int(25 * scale))

        # Pattern BOX A–D
        self.PTN_A = pygame.Rect(int(position_x + 700 * scale), int(POSITION_Y3 + 380 * scale), int(20 * scale), int(25 * scale))
        self.PTN_B = pygame.Rect(int(position_x + 730 * scale), int(POSITION_Y3 + 380 * scale), int(20 * scale), int(25 * scale))
        self.PTN_C = pygame.Rect(int(position_x + 760 * scale), int(POSITION_Y3 + 380 * scale), int(20 * scale), int(25 * scale))
        self.PTN_D = pygame.Rect(int(position_x + 790 * scale), int(POSITION_Y3 + 380 * scale), int(20 * scale), int(25 * scale))

        # Pattern BOX Write Mode
        self.PIN_WRITE = pygame.Rect(int(position_x + 718 * scale), int(POSITION_Y3 + 430 * scale), int(80 * scale), int(22 * scale))

        self.BANK_EVENT = pygame.USEREVENT
        self.STOP_EVENT = pygame.USEREVENT
      
        self.active_stop = False
        self.active_bank = False

        self.STOP_DELAY_EVENT = pygame.USEREVENT + 1  # definí un evento nuevo
        self.ev_ready_to_play = True
        


        
    def skin_btn_check(self, skin_num):
                              
        for i in range(len(self.skin_color)):
            if i != skin_num:
                self.skin_color[i] = (100, 100, 100)
            else:
                self.skin_color[skin_num] = (255, 0, 0)
            
            #print("Skin selected ", Color.skin_selected, " skin_color de ", i ," valor ", self.skin_color[i])
    
     
    def draw(self, STOP_BTN, Pestania, pygame, screen, DRAW_REF_TRI, Color):
        
        if Pestania.confirm_close == True:
            color = "red" if Pestania.active_close_ else (100, 0, 0)
            pygame.draw.rect(screen, (20, 20, 20), self.BOX_CLOSE)
            pygame.draw.rect(screen, color, self.BTN_CLOSE_NO)
            pygame.draw.rect(screen, (100, 0, 0), self.BTN_CLOSE_YES)
            pygame.draw.rect(screen, (255, 255, 255), self.BOX_CLOSE, 2)

        pygame.draw.polygon(screen, self.color_flechas_izq, self.TRI_BL) # Triangle
        pygame.draw.polygon(screen, self.color_flechas_der, self.TRI_BR) # Triangle

        if DRAW_REF_TRI == True:
            pygame.draw.rect(screen, Color.r, self.RF_T1)
            pygame.draw.rect(screen, Color.r, self.RF_T2)
            print("Botones de referencia para los triangulos")
        
        pygame.draw.rect(screen, Color.w, self.PTN_BOX_D, 1)
        pygame.draw.rect(screen, self.color_copy, self.COPY_BTN)
        pygame.draw.rect(screen, self.color_paste, self.PASTE_BTN)
        
        pygame.draw.rect(screen, self.color_bank_numbers[0], self.PTN_1)
        pygame.draw.rect(screen, self.color_bank_numbers[1], self.PTN_2)
        pygame.draw.rect(screen, self.color_bank_numbers[2], self.PTN_3)
        pygame.draw.rect(screen, self.color_bank_numbers[3], self.PTN_4)
        pygame.draw.rect(screen, self.color_bank_numbers[4], self.PTN_5)
        pygame.draw.rect(screen, self.color_bank_numbers[5], self.PTN_6)
        pygame.draw.rect(screen, self.color_bank_numbers[6], self.PTN_7)
        pygame.draw.rect(screen, self.color_bank_numbers[7], self.PTN_8)
            
        pygame.draw.rect(screen, self.color_bank[0], self.PTN_A)
        pygame.draw.rect(screen, self.color_bank[1], self.PTN_B)
        pygame.draw.rect(screen, self.color_bank[2], self.PTN_C)
        pygame.draw.rect(screen, self.color_bank[3], self.PTN_D)

        pygame.draw.rect(screen, self.color_write, self.PIN_WRITE)

        color = "red" if self.active_stop == True else Color.stop_bk
        pygame.draw.rect(screen, color, STOP_BTN)
        
        
    def text(self, font, font_bold, font_bold2, Color, Seq):
        
        self.stop_text = font.render("Stop", True, Color.stop_txt)
        
        self.confirm_close_txt = font_bold2.render(tr("Confirm close?"), True, "white")
        self.conf_close_yes = font_bold.render(tr("Yes"), True, (255, 255, 255))
        self.conf_close_no = font_bold.render(tr("No"), True, (255, 255, 255))

       
        self.patt_text = font.render(f"{tr('Pattern')}: {Seq.patt}", True, Color.w)
       
        self.song_pos_txt = font.render(tr("Song position"), True, Color.w)
        self.copy_text = font.render(tr("Copy"), True, "white")
        self.paste_text = font.render(tr("Paste"), True, "white")
        
        self.p1_text = font.render("1", True, self.color_actual)
        self.p2_text = font.render("2", True, self.color_actual)
        self.p3_text = font.render("3", True, self.color_actual)
        self.p4_text = font.render("4", True, self.color_actual)
        self.p5_text = font.render("5", True, self.color_actual)
        self.p6_text = font.render("6", True, self.color_actual)
        self.p7_text = font.render("7", True, self.color_actual)
        self.p8_text = font.render("8", True, self.color_actual)
        
        self.a_text = font.render("A", True, self.color_actual)
        self.b_text = font.render("B", True, self.color_actual)
        self.c_text = font.render("C", True, self.color_actual)
        self.d_text = font.render("D", True, self.color_actual)

        if self.write_mode == True:
            self.write_mode_text = font.render(tr("Write"), True, self.color_actual)
        else:
            self.write_mode_text = font.render(tr("Read"), True, self.color_actual)    
                        
    
    def show(self, STOP_BTN, Pestania, ver, screen, WINDOW_WIDTH, VISUAL_SCALE, WINDOW_HEIGHT, PATTERN_BOX):
        if Pestania.confirm_close == True:
            ver.exit_image(self.BOX_CLOSE.x + 155, self.BOX_CLOSE.y + 210, 307, 200)
            screen.blit(self.confirm_close_txt, (WINDOW_WIDTH / 2.1 * VISUAL_SCALE, WINDOW_HEIGHT / 3 * VISUAL_SCALE + 10))
            screen.blit(self.conf_close_no, (self.BTN_CLOSE_NO.x + 35, self.BTN_CLOSE_NO.y + 10))
            screen.blit(self.conf_close_yes, (self.BTN_CLOSE_YES.x + 35, self.BTN_CLOSE_YES.y + 10))
            
                   
        
        screen.blit(self.patt_text, (PATTERN_BOX.x * 1.06, self.COPY_BTN.y - 20))
        
        screen.blit(self.song_pos_txt, (PATTERN_BOX.x * 1.03, 10))
        screen.blit(self.copy_text, (self.COPY_BTN.x + 5, self.COPY_BTN.y + 5))
        screen.blit(self.paste_text, (self.PASTE_BTN.x + 5, self.PASTE_BTN.y + 5))
        
        screen.blit(self.p1_text, (self.PTN_1.x + 6, self.PTN_1.y +5 ))
        screen.blit(self.p2_text, (self.PTN_2.x + 6, self.PTN_2.y +5 ))
        screen.blit(self.p3_text, (self.PTN_3.x + 6, self.PTN_3.y +5 ))
        screen.blit(self.p4_text, (self.PTN_4.x + 6, self.PTN_4.y +5 ))
        screen.blit(self.p5_text, (self.PTN_5.x + 6, self.PTN_5.y +5 ))
        screen.blit(self.p6_text, (self.PTN_6.x + 6, self.PTN_6.y +5 ))
        screen.blit(self.p7_text, (self.PTN_7.x + 6, self.PTN_7.y +5 ))
        screen.blit(self.p8_text, (self.PTN_8.x + 6, self.PTN_8.y +5 ))
        
        screen.blit(self.a_text, (self.PTN_A.x + 5, self.PTN_A.y +5 ))
        screen.blit(self.b_text, (self.PTN_B.x + 5, self.PTN_B.y +5 ))
        screen.blit(self.c_text, (self.PTN_C.x + 5, self.PTN_C.y +5 ))
        screen.blit(self.d_text, (self.PTN_D.x + 5, self.PTN_D.y +5 ))

        screen.blit(self.write_mode_text, (self.PIN_WRITE.x + 20, self.PIN_WRITE.y + 2))

        screen.blit(self.stop_text, (STOP_BTN.x + 10, STOP_BTN.y + 10))

    
    def stop_now(self, Seq, pygame):
        pygame.time.set_timer(self.STOP_DELAY_EVENT, 8000)  # 8000 ms = 8 s  controla el tiempo antes de parar para que sea un stop suave
        self.ev_ready_to_play = False
        Seq.playing = False
        Seq.pulsador_stop = True
        self.write_mode = False               # Quita el modo de escritura
        self.color_write = self.off_color     # Quita el color de escritura
        #Seq.reset_all_steps()
           

   
    def stop_song_from_button(self, BUTTON_OF_STOP, pos, pygame, Seq):  # Bucle del handle para probar si se apreto el boton con el mouse
        if BUTTON_OF_STOP.collidepoint(pos):
            self.active_stop = True
            self.stop_now(Seq, pygame)
            pygame.time.set_timer(self.STOP_EVENT, 100)
           


    def write_mode_button(self, pos, Seq):
        if self.PIN_WRITE.collidepoint(pos) and Seq.playing == False:  # Si se pulsa el botón de escritura o lectura
            self.write_mode = not self.write_mode                      # Cambiar el modo de escritura
            Seq.patt_state[Seq.apt - 1] = Seq.pattern_num              # Graba en el momento de presionar write mode

        if Seq.playing == True:
            self.write_mode = False

        if self.write_mode == True:
            self.color_write = self.on_color
        else:  
            self.color_write = self.off_color  
               
           
    def copy_paste(self, pos, Synth, Synth_2, Patt, Seq, Bottle_SQ2):
            #from config.variables import Synth, Synth_2, Patt, Seq, Bottle_SQ2

            if self.COPY_BTN.collidepoint(pos):
                #print("Pattern Copied ", "POS ", pos)
                self.color_copy = self.on_color

                # Sequencer 1
                for channel_idx in range(Seq.SQ1_CHANNELS):
                    for step_idx in range(16):
                        self.clipboard[channel_idx][step_idx] = Patt.mtx_p[Seq.patt - 1][channel_idx][step_idx]
                # Sequencer 2
                for channel_idx in range(Bottle_SQ2.SQ2_CHANNELS):
                    for step_idx in range(16):
                        self.clipboard_2[channel_idx][step_idx] = Patt.mtx_p_2[Seq.patt - 1][channel_idx][step_idx]
                        self.clipboard_notes[channel_idx][step_idx] = Bottle_SQ2.sq2_note[Seq.patt-1][channel_idx][step_idx]
                        self.clipboard_txt_notes[channel_idx][step_idx] = Bottle_SQ2.txt2_note[Seq.patt-1][channel_idx][step_idx]

                                      
                for step_idx in range(16): 
                    # Para el BottleSynth 1
                    self.clipb_sy_notes[0][step_idx] = Synth.patt_notes_fq[Seq.patt -1][step_idx]                       
                    self.clipb_sy_cut[0][step_idx] = Synth.value_cut[Seq.patt -1][step_idx]
                    self.clipb_sy_res[0][step_idx] = Synth.value_res[Seq.patt -1][step_idx]
                    self.clipb_sy_step[0][step_idx] = Patt.mtx_synth[Seq.patt -1][0][step_idx]
                    # Para el BottleSynth 2
                    self.clipb_sy_notes[1][step_idx] = Synth_2.patt_notes_fq[Seq.patt -1][step_idx]          
                    self.clipb_sy_cut[1][step_idx] = Synth_2.value_cut[Seq.patt -1][step_idx]
                    self.clipb_sy_res[1][step_idx] = Synth_2.value_res[Seq.patt -1][step_idx]
                    self.clipb_sy_step[1][step_idx] = Patt.mtx_synth[Seq.patt -1][1][step_idx]
                        
                # Para el BottleSynth 1  
                self.clipb_sy_att[0] = Synth.slider_att[Seq.patt -1]
                self.clipb_sy_dec[0] = Synth.slider_dec[Seq.patt -1]
                self.clipb_sy_sus[0] = Synth.slider_sus[Seq.patt -1]
                self.clipb_sy_maxsteps[0] = Synth.max_steps[Seq.patt -1]
                # Para el BottleSynth 2
                self.clipb_sy_att[1] = Synth_2.slider_att[Seq.patt -1]
                self.clipb_sy_dec[1] = Synth_2.slider_dec[Seq.patt -1]
                self.clipb_sy_sus[1] = Synth_2.slider_sus[Seq.patt -1]
                self.clipb_sy_maxsteps[1] = Synth_2.max_steps[Seq.patt -1]
                    
              
                    
            
            if self.PASTE_BTN.collidepoint(pos):
                #print("Pattern Copied ", "POS ", pos)
                self.color_paste = self.on_color

                # Sequencer 1
                for channel_idx in range(Seq.SQ1_CHANNELS):
                    for step_idx in range(16):
                        Patt.mtx_p[Seq.patt - 1][channel_idx][step_idx] = self.clipboard[channel_idx][step_idx]

                # Sequencer 2
                for channel_idx in range(Bottle_SQ2.SQ2_CHANNELS):
                    for step_idx in range(16):
                        Patt.mtx_p_2[Seq.patt - 1][channel_idx][step_idx] = self.clipboard_2[channel_idx][step_idx]
                        Bottle_SQ2.sq2_note[Seq.patt-1][channel_idx][step_idx] = self.clipboard_notes[channel_idx][step_idx]
                        Bottle_SQ2.txt2_note[Seq.patt-1][channel_idx][step_idx] = self.clipboard_txt_notes[channel_idx][step_idx]

              
                for step_idx in range(16):
                    # Para el BottleSynth 1
                    Synth.patt_notes_fq[Seq.patt -1][step_idx] = self.clipb_sy_notes[0][step_idx]       
                    Synth.value_cut[Seq.patt -1][step_idx] = self.clipb_sy_cut[0][step_idx]
                    Synth.value_res[Seq.patt -1][step_idx] = self.clipb_sy_res[0][step_idx]
                    Patt.mtx_synth[Seq.patt -1][0][step_idx] = self.clipb_sy_step[0][step_idx]
                    # Para el BottleSynth 2
                    Synth_2.patt_notes_fq[Seq.patt -1][step_idx] = self.clipb_sy_notes[1][step_idx]       
                    Synth_2.value_cut[Seq.patt -1][step_idx] = self.clipb_sy_cut[1][step_idx]
                    Synth_2.value_res[Seq.patt -1][step_idx] = self.clipb_sy_res[1][step_idx]
                    Patt.mtx_synth[Seq.patt -1][1][step_idx] = self.clipb_sy_step[1][step_idx]
                
                # Para el BottleSynth 1
                Synth.slider_att[Seq.patt -1] = self.clipb_sy_att[0]
                Synth.slider_dec[Seq.patt -1] = self.clipb_sy_dec[0]
                Synth.slider_sus[Seq.patt -1] = self.clipb_sy_sus[0]
                Synth.max_steps[Seq.patt -1] = self.clipb_sy_maxsteps[0]
                # Para el BottleSynth 2
                Synth_2.slider_att[Seq.patt -1] = self.clipb_sy_att[1]
                Synth_2.slider_dec[Seq.patt -1] = self.clipb_sy_dec[1]
                Synth_2.slider_sus[Seq.patt -1] = self.clipb_sy_sus[1]
                Synth_2.max_steps[Seq.patt -1] = self.clipb_sy_maxsteps[1]
                                    
              

    
    def reset_colors_copy_paste(self, pygame):
        if not hasattr(self, '_last_reset_time'):
            self._last_reset_time = pygame.time.get_ticks()
        
        current_time = pygame.time.get_ticks()
        if current_time - self._last_reset_time > 200:  # 500 ms delay
            self.color_copy = self.off_color
            self.color_paste = self.off_color
            self._last_reset_time = current_time
        
 
    def reset_colors_flechas_song_position(self, pygame):
        if not hasattr(self, '_last_reset_time_'):
            self._last_reset_time_ = pygame.time.get_ticks()
        
        current_time_ = pygame.time.get_ticks()
        if current_time_ - self._last_reset_time_ > 200:
            self.color_flechas_izq = self.off_color
            self.color_flechas_der = self.off_color
            self._last_reset_time_ = current_time_

    def pattern_sel(self, Seq):
        # Obtener el índice del botón activo (A=0, B=1, C=2, D=3)
        self.grupo = self.state.index(1)  
        # Obtener el índice del botón numérico activo (1 al 8)
        self.numero = self.number_state.index(1) + 1  
        # Calcular el valor total
        valor = self.grupo * 8 + self.numero
        print("VALOR PATTERNS ", valor)
        Seq.pattern_num = valor
        
         
        
     
    def toggle_bank(self, bank, button, pos, Seq):
        if (not Seq.playing) or (Seq.playing and not self.play_song):       
            if button.collidepoint(pos):
                Seq.reset_all_steps()

                self.pulsador_bank_num = True
                # Si el banco ya está activo, no hace nada
                if self.state[bank] == 1:
                    print("Bank already active, no changes made.")
                    return
                
                # Desactiva todos los demás bancos y resetea sus patrones
                for i in range(4):
                    if i != bank:
                        self.state[i] = 0
                        self.color_bank[i] = self.off_color
                        for nums in range(8):
                            #print("Nums ---------------------------------", nums)
                            self.patterns_numeros[i][nums] = 0

                # Activa el banco seleccionado
                self.state[bank] = 1
                self.color_bank[bank] = self.on_color
                # Marca el patrón actual en ese banco
                self.patterns_numeros[bank][self.bank_number] = 1
                
                self.pattern_sel(Seq)

                print(f"Activando bank {bank}, bank_number: {self.bank_number}")
                print("Estado de bancos: ", self.state)
                            

    def handle_patterns(self, pos, Seq):
        self.toggle_bank(0, self.PTN_A, pos, Seq)
        self.toggle_bank(1, self.PTN_B, pos, Seq)
        self.toggle_bank(2, self.PTN_C, pos, Seq)
        self.toggle_bank(3, self.PTN_D, pos, Seq)


    def handle_pattern_numbers(self, pos, Seq):
        if (not Seq.playing) or (Seq.playing and not self.play_song):
            for num, button in enumerate([self.PTN_1, self.PTN_2, self.PTN_3, self.PTN_4, 
                                          self.PTN_5, self.PTN_6, self.PTN_7, self.PTN_8]):
                if button.collidepoint(pos):
                    Seq.reset_all_steps()
                    self.number_state = [1 if i == num else 0 for i in range(8)]
                    self.color_bank_numbers = [self.on_color if i == num else self.off_color for i in range(8)]
                    self.pulsador_patt_num = True
                    self.pattern_sel(Seq)
                    print(f"Botón {num + 1}")
                    
                    break
            

    def handle_botones_triangulo(self, pos, Pestania, Seq, pygame, S_LONG):
        if Pestania.sequencer_1 == True or Pestania.sequencer_2 == True or Pestania.song or Pestania.synth:
          
            if self.RF_T1.collidepoint(pos) and Seq.apt > 1 : # Triangulo izquierdo
                if pygame.mouse.get_pressed()[0]:
                    Seq.reset_all_steps()
                    self.color_flechas_izq = self.on_color
                    Seq.apt -= 1
                    self.pulsador = True        # Controla si se pulso
                    print("Valor de la pattern en la funcion botones del trianguos", Seq.patt, "La posicion de la cancion es ", Seq.apt)  
                    
            if self.RF_T2.collidepoint(pos) and Seq.apt < S_LONG and Seq.apt < Seq.tpt: # Triangulo derecho
                if pygame.mouse.get_pressed()[0]:
                    Seq.reset_all_steps()
                    self.color_flechas_der = self.on_color
                    Seq.apt += 1
                    self.pulsador = True        # Controla si se pulso
                    print("Valor de la pattern en la funcion botones del trianguos", Seq.patt, "La posicion de la cancion es ", Seq.apt)  




           
