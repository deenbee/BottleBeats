class Sequencer_SQ1:
    def __init__(self, screen, font, font_small, Samples):
        self.Samples = Samples        
        self.count = [[0] * 16 for _ in range(Samples.largo)]
        self.screen = screen
        self.font = font
        self.font_small = font_small
              
        self.max_steps = [16] * 32
        self.rand_enabled= [False] * 32
        

    def draw_step_index(self, pygame, Seq, Color): # sum_h cambia la altura del indice superior
        from config.variables import DRAW_X2, STEP_HEIGHT, STEP_MARGIN, STEP_WIDTH, STP_IDX_Y
        step_on = Seq.sq1_idx % 16            
        for i in range(16): 
            num_text = self.font_small.render(str(i + 1), True, Color.w)
            self.screen.blit(num_text, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 9, 5 ))  
            self.screen.blit(num_text, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 9, STP_IDX_Y + 10))
            if step_on == i:
                pygame.draw.rect(self.screen, Color.gn, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, 20 , STEP_WIDTH, STEP_HEIGHT / 4))
                pygame.draw.rect(self.screen, Color.gn, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, STP_IDX_Y, STEP_WIDTH, STEP_HEIGHT / 4))
            else:              
                pygame.draw.rect(self.screen, Color.inactive_steps, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, 20 , STEP_WIDTH, STEP_HEIGHT / 4))
                pygame.draw.rect(self.screen, Color.inactive_steps, (DRAW_X2 + i * (STEP_WIDTH + STEP_MARGIN) + STEP_WIDTH // 2 - 10, STP_IDX_Y, STEP_WIDTH, STEP_HEIGHT / 4))


    def step_sq1_place(self, channel_idx, step_idx):
        from config.variables import DRAW_X, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT
        x = DRAW_X + step_idx * (STEP_WIDTH + STEP_MARGIN)
        y = 30 + channel_idx * CHANNEL_HEIGHT
        return x, y
        

    def draw_ch_names_sq1(self, pygame, Patt, Seq, Color):                 
            # Draw Samples Names (Sound Bank)
            for channel_idx, pattern in enumerate(Patt.mtx_p[Seq.patt - 1]):
                if channel_idx < 24:
                    color = "green" if Seq.solo[channel_idx] == True else Color.w
                    text = self.font.render(f"{channel_idx+1}", True, color)

                    x, y = self.step_sq1_place(channel_idx, 0) # Ubicacion predeterminada de los steps sq2
                    self.screen.blit(text, (x - 80, y))
                    
                    pygame.draw.circle(self.screen, "green", (x - 60, y + 5), 4) if Seq.solo[channel_idx] else None

    def draw_vol_sq1(self, pygame, channel_idx, Color, Seq):
        from config.variables import DRAW_X, STEP_MARGIN, STEP_HEIGHT, STEP_WIDTH, CHANNEL_HEIGHT, VOL_HEIGHT, VOL_WIDTH
        vol_x = DRAW_X + 16 * (STEP_WIDTH + STEP_MARGIN) + 10
        vol_y = 30 + channel_idx * CHANNEL_HEIGHT + (STEP_HEIGHT - VOL_HEIGHT) // 2
        pygame.draw.rect(self.screen, Color.vol_pan_ton_rect, (vol_x, vol_y, VOL_WIDTH + 6, VOL_HEIGHT))
        vol_text = self.font_small.render(f"{int(Seq.sq1_ch_vols[channel_idx] * 100)}%", True, Color.vol_txt)
        self.screen.blit(vol_text, (vol_x + 5, vol_y + 2))
        return vol_x, vol_y

    def draw_pan_sq1(self, pygame, channel_idx, vol_x, vol_y, Color, Seq):
        from config.variables import VOL_WIDTH, PAN_WIDTH, PAN_HEIGHT
        pan_x = vol_x + VOL_WIDTH + 10
        pan_y = vol_y
        pygame.draw.rect(self.screen, Color.vol_pan_ton_rect, (pan_x, pan_y, PAN_WIDTH, PAN_HEIGHT))
        pan_text = self.font_small.render(f"P: {int(Seq.sq1_pan[channel_idx] * 100)}", True, Color.pan_txt)
        self.screen.blit(pan_text, (pan_x + 5, pan_y + 2))

    def draw_tone_sq1(self, pygame, channel_idx, vol_y, Color, Seq):
        from config.variables import DRAW_X, TON_HEIGHT, TON_WIDTH
        ton_x = DRAW_X - 50
        ton_y = vol_y
        pygame.draw.rect(self.screen, Color.vol_pan_ton_rect, (ton_x, ton_y, TON_WIDTH, TON_HEIGHT))
        pitch_text = self.font_small.render(f"T: {int(Seq.sq1_tones[channel_idx] * 100)}", True, Color.ton_txt)
        self.screen.blit(pitch_text, (ton_x + 5, ton_y + 2))



    def draw_color_actstp_actidx(self, pygame, patt_active, step, x, y, Color, Seq, STEP_WIDTH, STEP_HEIGHT):      
        if patt_active == 1 and Seq.disp_sq1_idx == step and Seq.playing:
            pygame.draw.rect(self.screen, Color.actstp_actindex, (x, y, STEP_WIDTH, STEP_HEIGHT))
                
    def draw_step_matrix_sq1(self, pygame, Seq, Patt, Color, STEP_WIDTH, STEP_HEIGHT):
        for channel_idx, pattern in enumerate(Patt.mtx_p[Seq.patt - 1]): # Seq.apt - 1 
            for step_idx, value in enumerate(pattern):
                if 0 <= channel_idx < 24:
                    x, y = self.step_sq1_place(channel_idx, step_idx) # Ubicacion predeterminada de los steps sq1
                            
                    if Seq.solo[channel_idx] == False:
                        color = Color.r if value == 1 else Color.inactive_steps # Evalua el color del step
                    else:
                        color = "green" if value == 1 else Color.inactive_steps # Si el canal tiene el solo activado desde el mixer cambia a verde
                            
                    pygame.draw.rect(self.screen, color, (x, y, STEP_WIDTH, STEP_HEIGHT))

                    self.draw_color_actstp_actidx(pygame, Patt.mtx_p[Seq.patt-1][channel_idx][step_idx], step_idx, x, y, Color, Seq, STEP_WIDTH, STEP_HEIGHT)
                                            
                    vx, vy = self.draw_vol_sq1(pygame, channel_idx, Color, Seq)
                    self.draw_pan_sq1(pygame, channel_idx, vx, vy, Color, Seq)
                    self.draw_tone_sq1(pygame, channel_idx, vy, Color, Seq)
                           


    def handle_matrix(self, pos, pygame, Patt, Seq, Sound):
        from config.variables import STEP_HEIGHT, STEP_MARGIN, STEP_WIDTH, CHANNEL_HEIGHT, DRAW_X, VOL_HEIGHT, VOL_WIDTH, PAN_HEIGHT, PAN_WIDTH, TON_HEIGHT, TON_WIDTH
        from src.handle import restart_audio_stream
        for channel_idx in range(24): # Recorre la matrix de las patterns (((¡¡ SOLO 24 porque es el secuenciador 1 !!)))
            for step_idx in range(16):
                test_play = False
                x = DRAW_X + step_idx * (STEP_WIDTH + STEP_MARGIN)
                y = 30 + channel_idx * CHANNEL_HEIGHT
                rect = pygame.Rect(x, y, STEP_WIDTH, STEP_HEIGHT)
                if rect.collidepoint(pos):
                    test_play = True
                    restart_audio_stream()
                    
                    Patt.mtx_p[Seq.patt - 1][channel_idx][step_idx] = 1 - Patt.mtx_p[Seq.patt - 1][channel_idx][step_idx] # Guarda los cambios en Patt.mtx_p
                     
                    if test_play and not Seq.playing:
                        vol = Seq.sq1_ch_vols[channel_idx] * Seq.m_vol
                        pan = Seq.sq1_pan[channel_idx]
                        tone = Seq.sq1_tones[channel_idx]
                        test_play, self.count[channel_idx][step_idx] = Sound.test_step(self.count[channel_idx][step_idx], channel_idx, Patt.mtx_p[Seq.patt - 1][channel_idx][step_idx], tone, vol, pan, Seq, self.Samples)
                                 
                                        
            vol_x = DRAW_X + 16 * (STEP_WIDTH + STEP_MARGIN) + 10
            vol_y = 30 + channel_idx * CHANNEL_HEIGHT + (STEP_HEIGHT - VOL_HEIGHT) // 2
            vol_rect = pygame.Rect(vol_x, vol_y, VOL_WIDTH, VOL_HEIGHT)
            if vol_rect.collidepoint(pos):
                if pygame.mouse.get_pressed()[0]:
                    Seq.sq1_ch_vols[channel_idx] = min(1.0, Seq.sq1_ch_vols[channel_idx] + 0.05)
                elif pygame.mouse.get_pressed()[2]:
                    Seq.sq1_ch_vols[channel_idx] = max(0.0, Seq.sq1_ch_vols[channel_idx] - 0.05)
            
            pan_x = vol_x + VOL_WIDTH + 10
            pan_rect = pygame.Rect(pan_x, vol_y, PAN_WIDTH, PAN_HEIGHT)
            if pan_rect.collidepoint(pos):
                if pygame.mouse.get_pressed()[0]:
                    Seq.sq1_pan[channel_idx] = min(1.0, Seq.sq1_pan[channel_idx] + 0.05)
                elif pygame.mouse.get_pressed()[2]:
                    Seq.sq1_pan[channel_idx] = max(-1.0, Seq.sq1_pan[channel_idx] - 0.05)

            ton_x = DRAW_X - 50
            ton_y = vol_y
            ton_rect = pygame.Rect(ton_x, ton_y, TON_WIDTH, TON_HEIGHT)
            if ton_rect.collidepoint(pos):
                if pygame.mouse.get_pressed()[0]:
                    print("Subiendo tono canal ", channel_idx, " value ", Seq.sq1_tones[channel_idx])
                    Seq.sq1_tones[channel_idx] = min(2.0, Seq.sq1_tones[channel_idx] + 0.05)
                elif pygame.mouse.get_pressed()[2]:
                    print("Bajando tono canal ", channel_idx, " value ", Seq.sq1_tones[channel_idx])
                    Seq.sq1_tones[channel_idx] = max(-1.0, Seq.sq1_tones[channel_idx] - 0.05)
        

    def handle_sq1_solo(self, pos, pygame, Seq, Sound):
        from src.mixer import handle_check_allchannels    
        # Buscar qué botón fue clicado
        for ch_index in range(24):
            x, y = self.step_sq1_place(ch_index, 0)
            x -= 80
            solo = pygame.Rect(x, y - 2, 25, 20)
            if solo.collidepoint(pos):
                Seq.solo[ch_index] = not Seq.solo[ch_index]
                handle_check_allchannels(Seq, Sound)
                break


    def handle_global_clicks(self, event, pygame, Pestania, Seq, Sound, Patt):
        if not Pestania.sequencer_1 or Pestania.confirm_close:
            return

        self.handle_matrix(event.pos, pygame, Patt, Seq, Sound)
        self.handle_sq1_solo(event.pos, pygame, Seq, Sound)

    
    def draw_global_sq1(self, pygame, Pestania, Seq, Patt, Color, STEP_WIDTH, STEP_HEIGHT):
        if not Pestania.sequencer_1 or Pestania.confirm_close:
            return
        
        self.draw_ch_names_sq1(pygame, Patt, Seq, Color)
        self.draw_step_index(pygame, Seq, Color) 
        self.draw_step_matrix_sq1(pygame, Seq, Patt, Color, STEP_WIDTH, STEP_HEIGHT)
       