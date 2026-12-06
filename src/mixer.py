import pygame
 

def draw_mix_value(Botones, Seq, Bottle_SQ2, screen, font_bold):
    if Botones.mouse_pressed == True:
        pos = pygame.mouse.get_pos()
        # Mostrar el valor encima del mouse
        rect = pygame.Rect(pos[0] + 2, pos[1] - 16, 35, 14)
        pygame.draw.rect(screen, "black", rect)
        if Botones.slider_selected != 100 and Botones.slider_selected < 24:
            text = font_bold.render(f"{Seq.sq1_ch_vols[Botones.slider_selected]:.2f}", True, "white")
        elif Botones.slider_selected >= 24 and Botones.slider_selected < 50:
            text = font_bold.render(f"{Bottle_SQ2.sq2_ch_vols[Botones.slider_selected - 24]:.2f}", True, "white")
        else:
            text = font_bold.render(f"{Seq.m_vol:.2f}", True, "white")

        text_rect = text.get_rect(center=(pos[0] + 20, pos[1] - 10))  # 20 píxeles arriba del mouse
        screen.blit(text, text_rect)
        #print("Dibujando el valor en el mixer --------- ---------- ", Seq.channel_volumes[Botones.slider_selected])

def volumen_a_y(volumen: float, y_base: float, altura: float) -> float:
    volumen = 0.0 if volumen == None else volumen
    return y_base + (1.0 - volumen) * altura


def y_a_volumen(pos_y: float, y_base: float, altura: float) -> float:
    volumen = 1.0 - ((pos_y - y_base) / altura)
    return max(0.0, min(1.0, volumen))  # clamp entre 0 y 1


def volumen_master_a_x(volumen: float, x_base: float, ancho: float) -> float:
    return x_base + (0.0 + volumen) * ancho


def x_a_volumen_master(pos_x: float, x_base: float, ancho: float) -> float:
    volumen = ((pos_x - x_base) / ancho)
    return max(0.0, min(1.0, volumen))


def mixer_a(channel):
    from config.variables import VISUAL_SCALE, MX_LINE_W, MX_SPACE, MX_LINE_H
    DX = 195 * VISUAL_SCALE
    x = DX + channel * (MX_LINE_W + MX_SPACE * VISUAL_SCALE)
    y = 30 + (MX_LINE_H * 1.05 * VISUAL_SCALE)
    return x, y

def mixer_b(channel):
    from config.variables import VISUAL_SCALE, MX_LINE_W, MX_SPACE, DISTANCIA, MX_LINE_H
    ch = channel + 14
    DX = 195 * VISUAL_SCALE
    x = DX + channel * (MX_LINE_W + MX_SPACE * VISUAL_SCALE)
    y = 30 + (MX_LINE_H * 1.05 * VISUAL_SCALE) * DISTANCIA
    return x, y, ch

def draw_solo_mixer(screen, x, y, channel, Seq):
    from config.variables import MX_LINE_H, FADER_RECORRIDO
    color = "green" if Seq.solo[channel] == True else "gray"
    pygame.draw.circle(screen, color, (x + 1, y + MX_LINE_H * FADER_RECORRIDO + 6), 3)

def draw_master_slider(screen, font, Color, Seq):
    from config.variables import MASTER_LX, MASTER_LY, MASTER_LW, MASTER_LH, MASTER_SEL_W, MASTER_SEL_H, FADER_RECORRIDO
    pygame.draw.rect(screen, Color.w, (MASTER_LX, MASTER_LY, MASTER_LW * FADER_RECORRIDO, MASTER_LH))

    level = volumen_master_a_x(Seq.m_vol, MASTER_LX, MASTER_LW * FADER_RECORRIDO)
    pygame.draw.rect(screen, Color.w, (level - (MASTER_SEL_W / 2), MASTER_LY - (MASTER_SEL_H / 2), MASTER_SEL_W, MASTER_SEL_H))
    pygame.draw.rect(screen, "black", (level - (MASTER_SEL_W / 2) + 7, MASTER_LY - (MASTER_SEL_H / 2), 2, MASTER_SEL_H))
    text = font.render("Master volume", True, Color.w)
    screen.blit(text, (MASTER_LX, MASTER_LY - 25))

    _, channel_y = mixer_a(0) # Calcula la posicion del mixer superior
    chtext = font.render("Channels levels", True, Color.w)
    screen.blit(chtext, (MASTER_LX, channel_y - 35))

def draw_sup_sliders(screen, font, Color, Seq):
    from config.variables import MX_LINE_W, MX_LSEL_H, MX_LSEL_W, MX_LINE_H, FADER_RECORRIDO
    for channel in range(14):
        x, y = mixer_a(channel) # Calcula la posicion del mixer superior
        text = font.render(f"{channel+1}", True, Color.w)
        screen.blit(text, (x - 5, y - 15))      
        pygame.draw.rect(screen, Color.g, (x, y, MX_LINE_W, MX_LINE_H * FADER_RECORRIDO))
            
        draw_solo_mixer(screen, x, y, channel, Seq)
            
        level = volumen_a_y(Seq.sq1_ch_vols[channel], y, MX_LINE_H * FADER_RECORRIDO)

        color = "green" if Seq.active_ch[channel] == True and Seq.playing else Color.w
        pygame.draw.rect(screen, color, (x - (MX_LSEL_W / 2) + 1, level, MX_LSEL_W, MX_LSEL_H))
        pygame.draw.rect(screen, "black", (x - (MX_LSEL_W / 2) + 1, level + 3, MX_LSEL_W, 2))
        #print("Volumes de ", channel, " valor", Seq.channel_volumes[channel])

def draw_inf_sliders(screen, font, Color, Seq, Bottle_SQ2):
    from config.variables import MX_LINE_W, MX_LSEL_W, MX_LSEL_H, MX_LINE_H, FADER_RECORRIDO
    for channel in range(10):
        x, y, ch = mixer_b(channel) # Calcula la posicion del mixer inferior
        text = font.render(f"{ch+1}", True, Color.w)
        screen.blit(text, (x - 5, y - 15))  
        pygame.draw.rect(screen, Color.g, (x, y, MX_LINE_W, MX_LINE_H * FADER_RECORRIDO))
            
        draw_solo_mixer(screen, x, y, ch, Seq)
        level = volumen_a_y(Seq.sq1_ch_vols[ch], y, MX_LINE_H * FADER_RECORRIDO)
        color = "green" if Seq.active_ch[ch] == True and Seq.playing else Color.w
        pygame.draw.rect(screen, color, (x - (MX_LSEL_W / 2) + 1, level, MX_LSEL_W, MX_LSEL_H))
        pygame.draw.rect(screen, "black", (x - (MX_LSEL_W / 2) + 1, level + 3, MX_LSEL_W, 2))
        #print("Volumes de ", ch, " valor", Seq.channel_volumes[ch])

    for ch_sq2 in range(4):
        x, y, ch = mixer_b(ch_sq2 + 10) # Calcula la posicion del mixer inferior
        text = font.render(f"{ch+1}", True, Color.w)
        screen.blit(text, (x - 5, y - 15))  
        pygame.draw.rect(screen, Color.g, (x, y, MX_LINE_W, MX_LINE_H * FADER_RECORRIDO))
        draw_solo_mixer(screen, x, y, ch, Seq)
        level = volumen_a_y(Bottle_SQ2.sq2_ch_vols[ch_sq2], y, MX_LINE_H * FADER_RECORRIDO)
        color = "green" if Seq.active_ch[ch] == True and Seq.playing else Color.w
        pygame.draw.rect(screen, color, (x - (MX_LSEL_W / 2) + 1, level, MX_LSEL_W, MX_LSEL_H))
        pygame.draw.rect(screen, "black", (x - (MX_LSEL_W / 2) + 1, level + 3, MX_LSEL_W, 2))
       

def handle_check_allchannels(Seq, Sound):
    for channels in range(Sound.largo):
        if Seq.solo[channels] == True:
            Seq.ply_all = False  # Hay al menos un canal en solo
            break
    else:
        Seq.ply_all = True  # Ningún canal está en solo, reproducir todos




def handle_mixer_solo(pos, Seq, Sound):
    from config.variables import MX_LINE_H, FADER_RECORRIDO
    for ch in range(14): # Mixer superior
        x, y = mixer_a(ch)
        s_rect = pygame.Rect(x - 1, y + MX_LINE_H * FADER_RECORRIDO + 4, 5, 6)
        if s_rect.collidepoint(pos):
            Seq.solo[ch] = not Seq.solo[ch]
            handle_check_allchannels(Seq, Sound)
            print("Handle mixer_A solo on/off ", Seq.solo[ch])
    
    for ch_b in range(14): # Mixer inferior
        x, y, channel = mixer_b(ch_b)
        s_rect = pygame.Rect(x - 1, y + MX_LINE_H * FADER_RECORRIDO + 4, 5, 6)
        if s_rect.collidepoint(pos):
            Seq.solo[channel] = not Seq.solo[channel]
            handle_check_allchannels(Seq, Sound)
            print("Handle mixer_B solo on/off ", Seq.solo[channel])
    
   
def handle_mixer_click(pos, Botones, Seq, Bottle_SQ2):        
    from config.variables import MASTER_LX, MASTER_LW, MASTER_SEL_W, MASTER_LY, MASTER_SEL_H, MX_LSEL_W, MX_LSEL_H, FADER_RECORRIDO  

    level_x = volumen_master_a_x(Seq.m_vol, MASTER_LX, MASTER_LW * FADER_RECORRIDO)
    rect = pygame.Rect((level_x - (MASTER_SEL_W / 2), MASTER_LY - (MASTER_SEL_H / 2), MASTER_SEL_W, MASTER_SEL_H))
    if rect.collidepoint(pos):
        Botones.slider_selected = 100
        Botones.mouse_pressed = True
        return


    for channel in range(14):
        from config.variables import MX_LINE_H
        x, y = mixer_a(channel)
        level_y = volumen_a_y(Seq.sq1_ch_vols[channel], y, MX_LINE_H * FADER_RECORRIDO)
        rect = pygame.Rect(x - (MX_LSEL_W / 2) + 1, level_y, MX_LSEL_W, MX_LSEL_H)
        if rect.collidepoint(pos):
            Botones.slider_selected = channel
            Botones.mouse_pressed = True
            return

    for channel in range(10):
        x, y, ch = mixer_b(channel)
        level_y = volumen_a_y(Seq.sq1_ch_vols[ch], y, MX_LINE_H * FADER_RECORRIDO)
        rect = pygame.Rect(x - (MX_LSEL_W / 2) + 1, level_y, MX_LSEL_W, MX_LSEL_H)
        if rect.collidepoint(pos):
            Botones.slider_selected = ch
            Botones.mouse_pressed = True
            return
            
    for channel in range(4):
        x, y, ch = mixer_b(channel + 10)
        level_y = volumen_a_y(Bottle_SQ2.sq2_ch_vols[channel], y, MX_LINE_H * FADER_RECORRIDO)
        rect = pygame.Rect(x - (MX_LSEL_W / 2) + 1, level_y, MX_LSEL_W, MX_LSEL_H)
        if rect.collidepoint(pos):
            Botones.slider_selected = ch
            Botones.mouse_pressed = True
            return


def handle_mixer_drag(Botones, Bottle_SQ2, Seq):        
    if Botones.mouse_pressed == True: 
        from config.variables import MASTER_LX, MASTER_LW, MX_LINE_H, FADER_RECORRIDO

        pos = pygame.mouse.get_pos()  
        pos_x = pos[0]      
        pos_y = pos[1] # 1 porque es cordenada vertical y
        if Botones.slider_selected < 14:
            x, y = mixer_a(Botones.slider_selected)
        else:
            x, y, _ = mixer_b(Botones.slider_selected - 14)

        if Botones.slider_selected < 24:    
            nuevo_vol = y_a_volumen(pos_y, y, MX_LINE_H * FADER_RECORRIDO)
            Seq.sq1_ch_vols[Botones.slider_selected] = nuevo_vol
        elif Botones.slider_selected >= 24 and Botones.slider_selected < 50:
            nuevo_vol = y_a_volumen(pos_y, y, MX_LINE_H * FADER_RECORRIDO)
            Bottle_SQ2.sq2_ch_vols[Botones.slider_selected - 24] = nuevo_vol
        elif Botones.slider_selected == 100:
            nuevo_vol = x_a_volumen_master(pos_x, MASTER_LX, MASTER_LW * FADER_RECORRIDO)
            Seq.m_vol = nuevo_vol
            print("Nuevo vol master ", nuevo_vol)


def handle_mixer_mouse_up(Botones):
    Botones.mouse_pressed = False
    Botones.slider_selected = None     




def handle_mixer(event, Pestania, Botones, Bottle_SQ2, Seq, Sound):
    if not Pestania.mixer or Pestania.confirm_close:
        return
    

    if event.type == pygame.MOUSEBUTTONDOWN:
        handle_mixer_click(event.pos, Botones, Seq, Bottle_SQ2)
        handle_mixer_solo(event.pos, Seq, Sound)
    elif event.type == pygame.MOUSEMOTION:
        handle_mixer_drag(Botones, Bottle_SQ2, Seq)    
    elif event.type == pygame.MOUSEBUTTONUP:
        handle_mixer_mouse_up(Botones)
        


def draw_mixer(Pestania, screen, font, font_bold, Color, Seq, Botones, Bottle_SQ2):
    if not Pestania.mixer or Pestania.confirm_close:
        return

    draw_master_slider(screen, font, Color, Seq)
    draw_sup_sliders(screen, font, Color, Seq)
    draw_inf_sliders(screen, font, Color, Seq, Bottle_SQ2)
    draw_mix_value(Botones, Seq, Bottle_SQ2, screen, font_bold)