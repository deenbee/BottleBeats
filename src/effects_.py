import glob
from platform import python_branch
import numpy as np
import pygame
import math

drive = [0.8] * 28
tape_noise = [0.005] * 28
lofi_mix = [0.5] * 28
lofi_tone = [0.5] * 28
bit_depth = 8
drive_pressed = [False] * 28
tape_n_press = [False] * 28
lf_mix_pressed = [False] * 28
lf_tone_pressed = [False] * 28
last_lofi_y = 0

MIN_DRIVE = 0.001
MAX_DRIVE = 1.0
MIN_TAPE_N = 0.001
MAX_TAPE_N = 0.02
MAX_LF_TONE = 1.0
MIN_LF_TONE = 0.0
MAX_LF_MIX = 1.0
MIN_LF_MIX = 0.0

NEW_X_DIF = 220
SLIDER_DRIVE_X=40 + NEW_X_DIF
SLIDER_TAPE_N_X=80 + NEW_X_DIF
SLIDER_LF_TONE_X=120 + NEW_X_DIF
SLIDER_LF_MIX_X=160 + NEW_X_DIF
SLIDER_DRIVE_Y=300
SLIDER_TAPE_N_Y=300
SLIDER_LF_TONE_Y=300
SLIDER_LF_MIX_Y=300
LF_EN_X = SLIDER_DRIVE_X + 30
LF_EN_Y = SLIDER_DRIVE_Y - 30


def handle_mouse_lofi_up(): # Cuando se suelta el boton del raton
    global drive_pressed, tape_n_press, lf_mix_pressed, lf_tone_pressed, last_lofi_y

    for i in range(28):
        drive_pressed[i] = False
        tape_n_press[i] = False
        lf_mix_pressed[i] = False
        lf_tone_pressed[i] = False
        last_lofi_y = -1

def handle_one_slider_click(print_label: str, sl_value, SL_MAX, SL_X, SL_Y, sl_last_y):
        from config.variables import Synth
        pos = pygame.mouse.get_pos()
        # Normalizar valor para posición gráfica
        normalized_val = sl_value / SL_MAX
        level = SL_Y + (1.0 - normalized_val) * Synth.SLIDER_LH * Synth.FADER_RECORRIDO
        rect = pygame.Rect(SL_X - (Synth.SLIDER_SEL_W * 0.5) + 1, level - 6, Synth.SLIDER_SEL_W, (Synth.SLIDER_SEL_H * 1.5))
        if rect.collidepoint(pos):
            new_last_y = pos[1]
            print(f"{print_label}")
            return new_last_y, True
        
        return sl_last_y, False

def draw_lofi_enabled(screen, Seq):       
    from config.variables import Sound
    color = (0, 255, 0) if Sound.lofi_fx[Seq.selected_rvb] else (40, 40, 40)
    pygame.draw.circle(screen, color, (LF_EN_X, LF_EN_Y), 4)

def handle_lofi_enabled(Pestania, Seq, Sound):
        if not Pestania.confirm_close and Pestania.fx:              
            rect = pygame.Rect(LF_EN_X-6, LF_EN_Y-4, 18, 11)
            pos = pygame.mouse.get_pos()
            if rect.collidepoint(pos):
                Sound.lofi_fx[Seq.selected_rvb] = not Sound.lofi_fx[Seq.selected_rvb]

def handle_sliders_lofi_drag(Pestania):
        if not Pestania.confirm_close and Pestania.fx:
            from config.variables import Seq

            global drive, drive_pressed, tape_noise, tape_n_press, lofi_mix, lofi_tone, lf_mix_pressed, lf_tone_pressed, last_lofi_y, ch
            ch = Seq.selected_rvb
            drive[ch], last_lofi_y = handle_drag_one_slider(drive[ch], MIN_DRIVE, MAX_DRIVE, drive_pressed[ch], last_lofi_y, "Drive value ")
            tape_noise[ch], last_lofi_y = handle_drag_one_slider(tape_noise[ch], MIN_TAPE_N, MAX_TAPE_N, tape_n_press[ch], last_lofi_y, "Tape noise value ")
            lofi_tone[ch], last_lofi_y = handle_drag_one_slider(lofi_tone[ch], MIN_LF_TONE, MAX_LF_TONE, lf_tone_pressed[ch], last_lofi_y, "Lofi Tone value ")
            lofi_mix[ch], last_lofi_y = handle_drag_one_slider(lofi_mix[ch], MIN_LF_MIX, MAX_LF_MIX, lf_mix_pressed[ch], last_lofi_y, "Lofi Mix value ")
            
def handle_drag_one_slider(sl_value, MIN, MAX, mouse_pressed, last_y, print_text: str, type=None):
        if mouse_pressed:
            pos_y = pygame.mouse.get_pos()[1]
            dy = last_y - pos_y   # arriba = positivo
            last_y = pos_y        # actualizar para la próxima vez
            factor_base = 0.002 / 0.24
            # Movimiento proporcional al rango
            new_value = max(MIN, min(MAX, sl_value + dy * factor_base * (MAX - MIN)))
            display_value = int(new_value) if type is not None else new_value
            print(f"{print_text}", display_value)
            return new_value, last_y
        
        return sl_value, last_y

def handle_sliders_lofi_click(Pestania, Seq):
        if not Pestania.confirm_close and Pestania.fx:
            global drive, drive_pressed, tape_noise, tape_n_press, lofi_mix, lofi_tone, lf_mix_pressed, lf_tone_pressed, last_lofi_y
            ch = Seq.selected_rvb
            last_lofi_y, drive_pressed[ch] = handle_one_slider_click("Click Lofi Drive", drive[ch], MAX_DRIVE, SLIDER_DRIVE_X, SLIDER_DRIVE_Y, last_lofi_y)
            last_lofi_y, tape_n_press[ch] = handle_one_slider_click("Click Lofi Tape noise", tape_noise[ch], MAX_TAPE_N, SLIDER_TAPE_N_X, SLIDER_TAPE_N_Y, last_lofi_y)
            last_lofi_y, lf_tone_pressed[ch] = handle_one_slider_click("Click Lofi Tone", lofi_tone[ch], MAX_LF_TONE, SLIDER_LF_TONE_X, SLIDER_LF_TONE_Y, last_lofi_y)
            last_lofi_y, lf_mix_pressed[ch] = handle_one_slider_click("Click Lofi Mix", lofi_mix[ch], MAX_LF_MIX, SLIDER_LF_MIX_X, SLIDER_LF_MIX_Y, last_lofi_y)
 
def draw_fx_title(screen, font_bold, title: str, Color, SL_X, SL_Y):
        text = font_bold.render(f"{title}", True, Color.w)
        screen.blit(text, (SL_X - 6, SL_Y - 35))   

def draw_one_slider(POT_W, SEL_W, parm_text: str, slider_x, slider_y, sl_value, sl_max, font_bold, screen, Color):
        from config.variables import Synth

        text = font_bold.render(f"{parm_text}", True, Color.w)
        screen.blit(text, (slider_x - 6, slider_y - 20))
        pygame.draw.rect(screen, Color.g, (slider_x, slider_y, Synth.SLIDER_LW, Synth.SLIDER_LH * Synth.FADER_RECORRIDO))
        y_base = slider_y - (Synth.SLIDER_SEL_H * 0.5)
        normalized_val = sl_value / sl_max if sl_max != 0 else 0.0
        level = y_base + (1.0 - normalized_val) * Synth.SLIDER_LH * Synth.FADER_RECORRIDO
        color = Color.y if parm_text == "Gain" else "white"
        pygame.draw.rect(screen, color, (slider_x - (Synth.SLIDER_SEL_W * POT_W) + 1, level, Synth.SLIDER_SEL_W * SEL_W, Synth.SLIDER_SEL_H))
        pygame.draw.rect(screen, "black", (slider_x - (Synth.SLIDER_SEL_W * POT_W) + 1, level + 3, Synth.SLIDER_SEL_W * SEL_W, 2))

def draw_slider_mouse_text_value(mouse_pressed, value, screen, font_bold):
        if not mouse_pressed:
            return
        
        pos = pygame.mouse.get_pos()
        rect = pygame.Rect(pos[0] + 2, pos[1] - 16, 35, 14)
        pygame.draw.rect(screen, "black", rect)
        text = font_bold.render(f"{value:.2f}", True, "white")
        text_rect = text.get_rect(center=(pos[0] + 20, pos[1] - 10))
        screen.blit(text, text_rect)

def draw_sliders_lofi(font_bold, Color, screen, Pestania, Seq):
    if not Pestania.fx or Pestania.confirm_close:
        return
    
    global drive, drive_pressed, tape_noise, tape_n_press, lofi_mix, lofi_tone, lf_mix_pressed, lf_tone_pressed
    ch = Seq.selected_rvb

    DRIVE_X = SLIDER_DRIVE_X
    NOISE_X = SLIDER_TAPE_N_X
    TONE_X = SLIDER_LF_TONE_X
    MIX_X = SLIDER_LF_MIX_X
    POS_Y = SLIDER_LF_MIX_Y

    draw_fx_title(screen, font_bold, "Lofi", Color, DRIVE_X, POS_Y)
    draw_one_slider(0.3, 0.7, "Drive", DRIVE_X, POS_Y, drive[ch], MAX_DRIVE, font_bold, screen, Color)
    draw_one_slider(0.3, 0.7, "Noise", NOISE_X, POS_Y, tape_noise[ch], MAX_TAPE_N, font_bold, screen, Color)
    draw_one_slider(0.3, 0.7, "Tone", TONE_X, POS_Y, lofi_tone[ch], MAX_LF_TONE, font_bold, screen, Color)
    draw_one_slider(0.3, 0.7, "Mix", MIX_X, POS_Y, lofi_mix[ch], 1.0, font_bold, screen, Color)
    draw_slider_mouse_text_value(drive_pressed[ch], drive[ch], screen, font_bold)
    draw_slider_mouse_text_value(tape_n_press[ch], tape_noise[ch], screen, font_bold)
    draw_slider_mouse_text_value(lf_tone_pressed[ch], lofi_tone[ch], screen, font_bold)
    draw_slider_mouse_text_value(lf_mix_pressed[ch], lofi_mix[ch], screen, font_bold)
    draw_lofi_enabled(screen, Seq)



def apply_lofi_tape(fx_on, channel_index, audio, drive=0.4, tape_noise=0.002, lowpass_coeff=0.08, bit_depth=8, mix=1.0, tone=0.5):
    if not fx_on[channel_index]:
        return audio

    # Copia de señal limpia para mezcla
    dry = np.copy(audio)
    wet = np.zeros_like(audio)

    n_channels = 1 if audio.ndim == 1 else audio.shape[1]

    for ch in range(n_channels):
        chan = audio if n_channels == 1 else audio[:, ch]

        # 1️⃣ Drive / saturación suave
        chan = np.tanh(chan * (1 + drive * 5))

        # 2️⃣ Ruido de cinta
        chan += np.random.normal(0, tape_noise, chan.shape)

        # 3️⃣ Low-pass / High-pass simple según "tone"
        # si tone = 0 → más oscuro, si tone = 1 → más brillante
        # lo implementamos mezclando un filtro paso bajo y paso alto
        lp = np.zeros_like(chan)
        lp[0] = chan[0]
        for i in range(1, len(chan)):
            lp[i] = lowpass_coeff * chan[i] + (1 - lowpass_coeff) * lp[i-1]

        # high-pass = señal original - low-pass
        hp = chan - lp
        chan = (1 - tone) * lp + tone * hp

        # 4️⃣ Bitcrusher / Lo-fi
        if bit_depth is not None:
            max_val = 2**bit_depth - 1
            chan = np.round(chan * max_val) / max_val

        # Clip final
        chan = np.clip(chan, -1.0, 1.0)

        # Guardar en buffer "wet"
        if n_channels == 1:
            wet = chan
        else:
            wet[:, ch] = chan

    # 🔀 Mix: mezcla entre señal limpia y procesada
    audio_out = (1 - mix) * dry + mix * wet

    return audio_out



def draw_pot_fxvalue(screen, font_bold, x, y, radius, activo, value):
    if activo == True:
        rect = pygame.Rect(x + radius, y - radius * 1.5, 35, 14)
        pygame.draw.rect(screen, "black", rect)
        text = font_bold.render(f"{value:.2f}", True, "white")
        text_rect = text.get_rect(center=(x + radius * 1.9, y - radius * 1.3))  # 20 píxeles arriba del mouse
        screen.blit(text, text_rect)

def draw_fx_pot(screen, Color, font_bold, tx_x, tx_y, center, radius, angle, e_text: str):
    largo_text = len(e_text)
    # Dibujar el círculo base
    pygame.draw.circle(screen, (0, 0, 0), center, radius)
    # Calcular la posición del punto en el borde, pero más adentro
    inner_radius = radius - 6  # acercar el punto al centro
    rad = math.radians(angle)
    x = center[0] + inner_radius * math.cos(rad)
    y = center[1] + inner_radius * math.sin(rad)

    # Dibujar el punto indicador
    pygame.draw.circle(screen, (255, 0, 0), (int(x), int(y)), 3)
            
    text = font_bold.render(e_text, True, Color.fx_color_text)
    screen.blit(text, (tx_x - largo_text * 2.5, tx_y + radius * 1.2))



def draw_reverb_input_potes(screen, font_bold, Color, Seq, RB_INPUT_X, RB_INPUT_Y):
    intensidad = 270
    i = Seq.selected_rvb
    center = (RB_INPUT_X, RB_INPUT_Y)
    radius = 20

    vol_input = Seq.rvb_input[i]
    vol_input = max(0.01, min(1.0, vol_input))
    angle = Seq.rvb_input[i] * intensidad     
    angle -= 225   # centrar el ángulo de -135° a +135°

    draw_fx_pot(screen, Color, font_bold, RB_INPUT_X, RB_INPUT_Y, center, radius, angle, "Input")
    draw_pot_fxvalue(screen, font_bold, RB_INPUT_X, RB_INPUT_Y, radius, Seq.drag_rvb_input[i], vol_input)


def draw_reverb_decay_potes(screen, font_bold, Color, Seq, RB_DECAY_X, RB_DECAY_Y):
    intensidad = 68    # Intensidad de giro, segun el rango en este caso 0.0 a 2.0
    i = Seq.selected_rvb
    center = (RB_DECAY_X, RB_DECAY_Y)
    radius = 20

    decay = Seq.rvb_decay[i]           
    decay = max(0.0, min(4.0, decay))  
    angle = Seq.rvb_decay[i] * intensidad     
    angle -= 225   # centrar el ángulo de -135° a +135°

    draw_fx_pot(screen, Color, font_bold, RB_DECAY_X, RB_DECAY_Y, center, radius, angle, "Decay")             # Dibuja el pote
    draw_pot_fxvalue(screen, font_bold, RB_DECAY_X, RB_DECAY_Y, radius, Seq.drag_rvb_decay[i], decay)  # Dibujar el valor que se esta accionando
         


def draw_reverb_mix_potes(screen, font_bold, Color, Seq, RB_MIX_Y, RB_MIX_X):
    intensidad = 270    # Intensidad de giro, segun el rango en este caso 0.0 a 1.0
    i = Seq.selected_rvb
    center = (RB_MIX_X, RB_MIX_Y)
    radius = 20

    mix = Seq.rvb_mix[i]                 # debe estar entre 0.0 y 1.0
    mix = max(0.0, min(1.0, mix))        # por si acaso
    angle = Seq.rvb_mix[i] * intensidad  # convertir mix a ángulo (0° a 270°)
    angle -= 225                         # centrar el ángulo de -135° a +135°
         
    draw_fx_pot(screen, Color, font_bold, RB_MIX_X, RB_MIX_Y, center, radius, angle, "Mix")        # Dibuja el pote
    draw_pot_fxvalue(screen, font_bold, RB_MIX_X, RB_MIX_Y, radius, Seq.drag_rvb_mix[i], mix) # Dibujar el valor que se esta accionando

def draw_reverb_filter_potes(screen, font_bold, Color, Seq, RB_FILTER_X, RB_FILTER_Y):
    intensidad = 0.07
    i = Seq.selected_rvb
    center = (RB_FILTER_X, RB_FILTER_Y)
    radius = 20

    filter = Seq.rvb_filter[i]
    filter = max(250, min(4000, filter))
    angle = Seq.rvb_filter[i] * intensidad     
    angle -= 240   # centrar el ángulo de -135° a +135°

    draw_fx_pot(screen, Color, font_bold, RB_FILTER_X, RB_FILTER_Y, center, radius, angle, "Cutoff")
    draw_pot_fxvalue(screen, font_bold, RB_FILTER_X, RB_FILTER_Y, radius, Seq.drag_rvb_filter[i], filter)


def draw_effects(Pestania, screen, font, font_bold, Seq, Color):
    if not Pestania.fx or Pestania.confirm_close:
        return   

    from config.variables import FX_BOX_H, FX_BOX_W, FX_BOX_X, FX_BOX_Y, RB_CH_DER_X, RB_CH_DER_Y, RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_DECAY_X, RB_DECAY_Y
    from config.variables import RB_CH_IZQ_X, RB_CH_DER_X, RB_CH_IZQ_Y, RB_X, RB_Y, RB_CH_H, RB_CH_W, RB_FILTER_X, RB_FILTER_Y, RB_MIX_X, RB_MIX_Y, RB_INPUT_X, RB_INPUT_Y
    
    rect_surface = pygame.Surface((FX_BOX_W, FX_BOX_H), pygame.SRCALPHA) # Crear Surface con canal alfa
    color = (255, 255, 255, 150)      
    pygame.draw.rect(rect_surface, color, (0, 0, FX_BOX_W, FX_BOX_H), width=0)
    screen.blit(rect_surface, (FX_BOX_X, FX_BOX_Y))
    pygame.draw.rect(screen, Color.w, (FX_BOX_X, FX_BOX_Y, FX_BOX_W, FX_BOX_H), width=1)
       
    txt = font.render(f"Reverb fx: ", True, Color.fx_color_text)
    screen.blit(txt, (RB_X, RB_Y))
    pygame.draw.rect(screen, Color.w, (RB_CH_IZQ_X, RB_CH_IZQ_Y, RB_CH_W, RB_CH_H))
    pygame.draw.rect(screen, Color.w, (RB_CH_DER_X, RB_CH_DER_Y, RB_CH_W, RB_CH_H))
    txt = font.render(f"Channel: {Seq.selected_rvb + 1}", True, Color.fx_color_text)
    screen.blit(txt, (RB_CH_IZQ_X + 40, RB_CH_IZQ_Y))
        
    color = "red" if Seq.reverb[Seq.selected_rvb] == True else Color.w
    pygame.draw.rect(screen, color, (RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_CH_W, RB_CH_H))
    txt = font.render(f"On/off ", True, Color.fx_color_text)
    screen.blit(txt, (RB_CH_ONOFF_X - 40, RB_CH_ONOFF_Y))
        
    draw_reverb_filter_potes(screen, font_bold, Color, Seq, RB_FILTER_X, RB_FILTER_Y)
    draw_reverb_input_potes(screen, font_bold, Color, Seq, RB_INPUT_X, RB_INPUT_Y)
    draw_reverb_mix_potes(screen, font_bold, Color, Seq, RB_MIX_Y, RB_MIX_X)
    draw_reverb_decay_potes(screen, font_bold, Color, Seq, RB_DECAY_X, RB_DECAY_Y)



def handle_effects(event, Pestania, Seq, Sound):
    if not Pestania.fx or Pestania.confirm_close:
        return

    from config.variables import FX_BOX_H, FX_BOX_W, FX_BOX_X, FX_BOX_Y, RB_CH_DER_X, RB_CH_DER_Y, RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_DECAY_X, RB_DECAY_Y
    from config.variables import RB_CH_IZQ_X, RB_CH_DER_X, RB_CH_IZQ_Y, RB_X, RB_Y, RB_CH_H, RB_CH_W, RB_FILTER_X, RB_FILTER_Y, RB_MIX_X, RB_MIX_Y, RB_INPUT_X, RB_INPUT_Y   

    handle_reverb_filter(event, Seq, RB_FILTER_X, RB_FILTER_Y)
    handle_reverb_input(event, Seq, RB_INPUT_X, RB_INPUT_Y)
    handle_reverb_mix(event, Seq, RB_MIX_X, RB_MIX_Y)
    handle_reverb_decay(event, Seq, RB_DECAY_X, RB_DECAY_Y)
     
    
    if event.type == pygame.MOUSEBUTTONDOWN:    
        handle_sliders_lofi_click(Pestania, Seq)
        handle_lofi_enabled(Pestania, Seq, Sound)
        handle_reverb_btn(event.pos, Seq, RB_CH_IZQ_X, RB_CH_IZQ_Y, RB_CH_W, RB_CH_H, RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_CH_DER_X, RB_CH_DER_Y)   
    elif event.type == pygame.MOUSEMOTION:
        handle_sliders_lofi_drag(Pestania)    
    elif event.type == pygame.MOUSEBUTTONUP:
        handle_mouse_lofi_up()



def handle_reverb_filter(event, Seq, RB_FILTER_X, RB_FILTER_Y):
    index = Seq.selected_rvb  # para abreviar

    if event.type == pygame.MOUSEBUTTONDOWN:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - RB_FILTER_X
        dy = mouse_y - RB_FILTER_Y
        if math.hypot(dx, dy) <= 20:  # Dentro del radio del pote
            Seq.drag_rvb_filter[index] = True
            Seq.last_mouse_y = mouse_y
    elif event.type == pygame.MOUSEBUTTONUP:
        Seq.drag_rvb_filter[index] = False
    
    elif event.type == pygame.MOUSEMOTION and Seq.drag_rvb_filter[index]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dy = Seq.last_mouse_y - mouse_y  # Movimiento hacia arriba = positivo
        Seq.last_mouse_y = mouse_y
            
        # Sensibilidad basada en el rango
        sensitivity = 15
        Seq.rvb_filter[index] += dy * sensitivity
        Seq.rvb_filter[index] = max(250, min(4000, Seq.rvb_filter[index]))



def handle_reverb_input(event, Seq, RB_INPUT_X, RB_INPUT_Y):
    index = Seq.selected_rvb  # para abreviar

    if event.type == pygame.MOUSEBUTTONDOWN:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - RB_INPUT_X
        dy = mouse_y - RB_INPUT_Y
        if math.hypot(dx, dy) <= 20:  # Dentro del radio del pote
            Seq.drag_rvb_input[index] = True
            Seq.last_mouse_y = mouse_y
    elif event.type == pygame.MOUSEBUTTONUP:
        Seq.drag_rvb_input[index] = False
    
    elif event.type == pygame.MOUSEMOTION and Seq.drag_rvb_input[index]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dy = Seq.last_mouse_y - mouse_y  # Movimiento hacia arriba = positivo
        Seq.last_mouse_y = mouse_y
            
        # Sensibilidad basada en el rango
        sensitivity = 0.005
        Seq.rvb_input[index] += dy * sensitivity
        Seq.rvb_input[index] = max(0.01, min(1.0, Seq.rvb_input[index]))




def handle_reverb_decay(event, Seq, RB_DECAY_X, RB_DECAY_Y):
    index = Seq.selected_rvb  # para abreviar

    if event.type == pygame.MOUSEBUTTONDOWN:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - RB_DECAY_X
        dy = mouse_y - RB_DECAY_Y
        if math.hypot(dx, dy) <= 20:  # Dentro del radio del pote
            Seq.drag_rvb_decay[index] = True
            Seq.last_mouse_y = mouse_y
    elif event.type == pygame.MOUSEBUTTONUP:
        Seq.drag_rvb_decay[index] = False
    
    elif event.type == pygame.MOUSEMOTION and Seq.drag_rvb_decay[index]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dy = Seq.last_mouse_y - mouse_y  # Movimiento hacia arriba = positivo
        Seq.last_mouse_y = mouse_y
            
        # Sensibilidad basada en el rango
        sensitivity = 0.020
        Seq.rvb_decay[index] += dy * sensitivity
        Seq.rvb_decay[index] = max(0.0, min(4.0, Seq.rvb_decay[index]))

        #print(f"Channel {index} - Reverb decay: {Seq.rvb_decay[index]:.2f}")


    
def handle_reverb_mix(event, Seq, RB_MIX_X, RB_MIX_Y):
    index = Seq.selected_rvb  # para abreviar

    if event.type == pygame.MOUSEBUTTONDOWN:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - RB_MIX_X
        dy = mouse_y - RB_MIX_Y
        if math.hypot(dx, dy) <= 20:  # Dentro del radio del pote
            Seq.drag_rvb_mix[index] = True
            Seq.last_mouse_y = mouse_y

    elif event.type == pygame.MOUSEBUTTONUP:
        Seq.drag_rvb_mix[index] = False

    elif event.type == pygame.MOUSEMOTION and Seq.drag_rvb_mix[index]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dy = Seq.last_mouse_y - mouse_y  # Movimiento hacia arriba = positivo
        Seq.last_mouse_y = mouse_y

        # Ajusta la sensibilidad aquí
        sensitivity = 0.005  # cuanto menor, más lento el cambio
        Seq.rvb_mix[index] += dy * sensitivity
        Seq.rvb_mix[index] = max(0.0, min(1.0, Seq.rvb_mix[index]))  # Clamp
        print(f"Channel {index} - Reverb mix: {Seq.rvb_mix[index]:.2f}")


    

def handle_reverb_btn(pos, Seq, RB_CH_IZQ_X, RB_CH_IZQ_Y, RB_CH_W, RB_CH_H, RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_CH_DER_X, RB_CH_DER_Y):
    from config.variables import Samples

    res_ch = pygame.Rect(RB_CH_IZQ_X, RB_CH_IZQ_Y, RB_CH_W, RB_CH_H)
    sum_ch = pygame.Rect(RB_CH_DER_X, RB_CH_DER_Y, RB_CH_W, RB_CH_H)
    on_off = pygame.Rect(RB_CH_ONOFF_X, RB_CH_ONOFF_Y, RB_CH_W, RB_CH_H)
        
    if res_ch.collidepoint(pos) and Seq.selected_rvb > 0:
        Seq.selected_rvb -= 1

    if sum_ch.collidepoint(pos) and Seq.selected_rvb < Samples.largo - 1:
        Seq.selected_rvb += 1

    if on_off.collidepoint(pos):
        Seq.reverb[Seq.selected_rvb] = not Seq.reverb[Seq.selected_rvb]