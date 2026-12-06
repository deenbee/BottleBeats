import sounddevice as sd


def draw_settings(Pestania, screen, pygame, Botones, Color, font, font_bold, Sound, Seq):
       
        if not Pestania.settings or Pestania.confirm_close == True:
            return

        from config.variables import VISUAL_SCALE, COLOR_BTN1, COLOR_BTN2, COLOR_BTN3, COLOR_BTN4, COLOR_BTN5, COLOR_BTN6, FULL_SCR, MAX_LIM, SC_BUFF1, SC_BUFF2, SC_LATT1, SC_LATT2, SC1, SC2

        Botones.stop_now(Seq, pygame)       # Se detiene enseguida
        # Fondo de la pestaña (escalado)
        pygame.draw.rect(screen, (20, 20, 20), (180 * VISUAL_SCALE, 65 * VISUAL_SCALE + 40, 380 * VISUAL_SCALE, 480 * VISUAL_SCALE - 80))
        pygame.draw.rect(screen, (50, 50, 50), (180 * VISUAL_SCALE, 65 * VISUAL_SCALE + 20, 380 * VISUAL_SCALE, 35 * VISUAL_SCALE))        
        pygame.draw.rect(screen, (255, 0, 0), SC1)
        pygame.draw.rect(screen, (255, 0, 0), SC2)
        pygame.draw.rect(screen, (255, 0, 0), SC_LATT1)
        pygame.draw.rect(screen, (255, 0, 0), SC_LATT2)
        pygame.draw.rect(screen, (255, 0, 0), SC_BUFF1)
        pygame.draw.rect(screen, (255, 0, 0), SC_BUFF2)
        
        Botones.skin_btn_check(Color.skin_selected)
        pygame.draw.rect(screen, Botones.skin_color[0], COLOR_BTN1)
        pygame.draw.rect(screen, Botones.skin_color[1], COLOR_BTN2)
        pygame.draw.rect(screen, Botones.skin_color[2], COLOR_BTN3)
        pygame.draw.rect(screen, Botones.skin_color[3], COLOR_BTN4)
        pygame.draw.rect(screen, Botones.skin_color[4], COLOR_BTN5)
        pygame.draw.rect(screen, Botones.skin_color[5], COLOR_BTN6)

        fsc_txt = font.render("Full screen: ", True, (255, 255, 255))
        if Pestania.is_full_screen == True:
            pygame.draw.rect(screen, "red", FULL_SCR)
        else:
            pygame.draw.rect(screen, Color.g, FULL_SCR)
        
        screen.blit(fsc_txt, (FULL_SCR.x - 5, FULL_SCR.y - 22))

        pygame.draw.rect(screen, "red", MAX_LIM)
        max_txt = font.render(f"Max active sounds: {Sound.max_sounds}", True, (255, 255, 255))
        screen.blit(max_txt, (MAX_LIM.x - 5, MAX_LIM.y - 22))

        # Obtener los índices de los dispositivos predeterminados
        _, output_device = sd.default.device
        output_info = sd.query_devices(output_device)

        # Título
        title = font_bold.render("Audio Settings - Select Sound Card and Buffer", True, (255, 255, 255))
        screen.blit(title, (140, 74))

        select_txt = font.render("Select output audio card: ", True, (255, 255, 255))
        sum_txt = font_bold.render(">", True, (255, 255, 255))
        rest_txt = font_bold.render("<", True, (255, 255, 255))

        # Mostrar información del dispositivo de entrada y salida
        #device_input = font.render(f"Input: {input_info['name']}", True, (255, 255, 255))
        device_output = font.render(f"Output: {output_info['name']}: {sd.default.samplerate}", True, (255, 255, 255))
        device_latency = font.render(f"Latency: {Sound.latency * 1000:.2f} ms", True, (255, 255, 255))
        device_buffer = font.render(f"Buffer: {Sound.blocksize}", True, (255, 255, 255))

        skin_txt = font.render("Skin color" , True, "white")
        screen.blit(skin_txt, (COLOR_BTN1.x + 5, COLOR_BTN1.y - 22))
        screen.blit(select_txt, (190 * VISUAL_SCALE, 130 * VISUAL_SCALE))
        screen.blit(rest_txt, (SC1.x + 2, SC1.y + 2))
        screen.blit(sum_txt, (SC2.x + 2, SC2.y + 2))        
        screen.blit(rest_txt, (SC_BUFF1.x + 2, SC_BUFF1.y + 2))
        screen.blit(sum_txt, (SC_BUFF2.x + 2, SC_BUFF2.y + 2))
        screen.blit(rest_txt, (SC_LATT1.x + 2, SC_LATT1.y + 2))
        screen.blit(sum_txt, (SC_LATT2.x + 2, SC_LATT2.y + 2))
        screen.blit(device_output, (190 * VISUAL_SCALE, 150 * VISUAL_SCALE))
        screen.blit(device_latency, (190 * VISUAL_SCALE, SC_LATT1.y - 17))
        screen.blit(device_buffer, (190 * VISUAL_SCALE, SC_BUFF1.y - 20 * VISUAL_SCALE))


def handle_settings_click(pos, pygame, Pestania, Botones, Sound, Color, Seq):
    if not Pestania.settings or Pestania.confirm_close:
        return

    from config.variables import SC1, SC2, SC_LATT1, SC_BUFF1, SC_BUFF2, SC_LATT2, COLOR_BTN1, COLOR_BTN2, COLOR_BTN3, COLOR_BTN4, COLOR_BTN5, COLOR_BTN6
       
    screen = full_scr(pos, pygame, Pestania)
    limit_sounds(pos, pygame, Sound)
    # Manejo de clics en la pestaña de configuración
    if Seq.playing == False:
        
        if SC1.collidepoint(pos):
            print("Cambio audio -")
            Sound.change_audio_driver(0) # 0 para restar
        if SC2.collidepoint(pos):  
            print("Cambio audio +")
            Sound.change_audio_driver(1) # 1 para sumar

        if SC_LATT1.collidepoint(pos):
            Sound.change_audio_latency(0)
        if SC_LATT2.collidepoint(pos):
            Sound.change_audio_latency(1)
        

        if SC_BUFF1.collidepoint(pos):
            Sound.change_audio_buffer(0) # 0 para restar

        if SC_BUFF2.collidepoint(pos):        
            Sound.change_audio_buffer(1) # 1 para sumar
       
                        
        if COLOR_BTN1.collidepoint(pos):
            Color.inactive_steps = (150, 150, 150)  # ref Color of steps inactive matrix
            Color.bg = (0, 0, 0)                    # ref Background
            Color.w = (255, 255, 255)               # ref Lines
            Color.g = (150, 150, 150)               # ref color of steps matrix
            Color.gn = (0, 255, 0)                  # ref Step index led color
            Color.r = (210, 0, 0)                   # ref Text btn colors

            # Vol, Pan and Tones colors of Sequencer1
            Color.vol_pan_ton_rect = "gray"
            Color.vol_txt = "black"
            Color.ton_txt = "black"
            Color.pan_txt = "black"
            Color.skin_selected = 0
            Botones.skin_btn_check(0)
            
        if COLOR_BTN2.collidepoint(pos):
            Color.inactive_steps = (40, 40, 40)
            Color.bg = (255, 170, 85)    
            Color.w = (255, 255, 255)         
            Color.g = (80, 80, 80)
            Color.gn = (0, 255, 0)
            Color.r = (210, 0, 0)
            Color.vol_pan_ton_rect = "black"
            Color.vol_txt = "white"
            Color.ton_txt = "white"
            Color.pan_txt = "white"
            Color.skin_selected = 1
            Botones.skin_btn_check(1)
            
        if COLOR_BTN3.collidepoint(pos):
            Color.inactive_steps = (50, 50, 50)
            Color.bg = (100, 175, 0)
            Color.w = (255, 255, 255)
            Color.g = (110, 110, 110)
            Color.gn = (255, 0, 0)
            Color.r = (210, 0, 0)
            Color.vol_pan_ton_rect = "gray"
            Color.vol_txt = "black"
            Color.ton_txt = "black"
            Color.pan_txt = "black"
            Color.skin_selected = 2
            Botones.skin_btn_check(2)

        if COLOR_BTN4.collidepoint(pos):
            Color.inactive_steps = (150, 150, 150)
            Color.bg = (60, 60, 60)
            Color.w = (255, 255, 255)
            Color.g = (150, 150, 150)
            Color.gn = (0, 255, 0)
            Color.r = (210, 0, 0)
            Color.vol_pan_ton_rect = "gray"
            Color.vol_txt = "black"
            Color.ton_txt = "black"
            Color.pan_txt = "black"
            Color.skin_selected = 3
            Botones.skin_btn_check(3)

        if COLOR_BTN5.collidepoint(pos):
            Color.inactive_steps = (150, 150, 150)
            Color.bg = (76, 0, 153)
            Color.w = (255, 255, 255)
            Color.g = (150, 150, 150)
            Color.gn = (255, 0, 0)
            Color.r = (210, 255, 0)
            Color.vol_pan_ton_rect = "gray"
            Color.vol_txt = "black"
            Color.ton_txt = "black"
            Color.pan_txt = "black"
            Color.skin_selected = 4
            Botones.skin_btn_check(4)

        if COLOR_BTN6.collidepoint(pos):
            Color.inactive_steps = (30, 30, 30)
            Color.bg = (255, 229, 75)
            Color.w = (0, 0, 0)
            Color.g = (100, 100, 100)
            Color.gn = (0, 255, 0)
            Color.r = (210, 0, 0)
            Color.vol_pan_ton_rect = "black"
            Color.vol_txt = "white"
            Color.ton_txt = "white"
            Color.pan_txt = "white"
            Color.skin_selected = 5
            Botones.skin_btn_check(5)

         
   

def full_scr(pos, pygame, Pestania):
    from config.variables import WINDOW_HEIGHT, WINDOW_WIDTH, FULL_SCR

    if FULL_SCR.collidepoint(pos) and not Pestania.is_full_screen:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        Pestania.is_full_screen = True
        return screen
    elif FULL_SCR.collidepoint(pos) and Pestania.is_full_screen:
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        Pestania.is_full_screen = False
        return screen
    
    #print("La pantalla esta completa", Pestania.is_full_screen)

   
def limit_sounds(pos, pygame, Sound):
    from config.variables import MAX_LIM
    if MAX_LIM.collidepoint(pos) and pygame.mouse.get_pressed()[0]:
        if Sound.max_sounds <= Sound.MAX_S:
            Sound.max_sounds += 8
    
    if MAX_LIM.collidepoint and pygame.mouse.get_pressed()[2]:
        if Sound.max_sounds >= 18:
            Sound.max_sounds -= 8
    
    #print("Max active sounds ", Sound.max_sounds)