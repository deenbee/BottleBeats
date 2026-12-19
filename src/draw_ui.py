from src.i18n import tr
import pygame
from config.variables import Synth, Botones, Pestania, Seq, Samples, Synth_2, screen, ver, font, font_bold, font_bold2, font_small, Bottle_SQ1, Bottle_SQ2, lfos, Samples_msq2, Samples_trk
from config.variables import VISUAL_SCALE, CHANNEL_HEIGHT_2, STP_IDX_Y, DRAW_X2, Seq, Sound, Color, Patt, Samples, DRAW_X, STEP_WIDTH, STEP_MARGIN, STEP_HEIGHT, PLAY_BUTTON, TEMPO_BOX, MASTER_VOL_BOX, PATTERN_BOX, PATTERN_TOTAL
from config.variables import DRAW_REF_TRI, STOP_BUTTON
from config.variables import WINDOW_HEIGHT, WINDOW_WIDTH, PLAY_S
from src.effects_ import draw_effects, draw_sliders_lofi
from src.mixer import draw_mixer
from src.lfo_ import draw_lfos_knobs
from src.tabs import draw_lfo_envelope_btn
from src.game import draw_game
from config.variables import LFO_env, LFO_env2, LFO_env3, LFO_env4, Player, Botellas, Tracks
from src.tracker import draw_tracker
from src.samples_banks_ import draw_samples_manager
from src.settings import draw_settings
from src.ver_info_ import draw_about
from src.song import draw_song
from src.drum_synth import draw_drum_synth

largo = len(Samples.wav_files)
device_rects = {}  # Rectángulos para dispositivos
buffer_rects = {}  # Rectángulos para buffers

test_pos = False
tmx = 0
tmy = 0


def test_mouse_position(pos, screen):
    global test_pos, tmx, tmy
    tmx, tmy = pygame.mouse.get_pos()
  
    
def draw_ui_mouse_testpos():
    global tmx, tmy, test_pos
    if test_pos == True:
        pygame.draw.rect(screen, "red", (tmx - 2, tmy - 2, 12, 12))


def actualizar_colores_botones(local_pt):
        
        # Calcular banco y número en base a local_pt
        grupo = (local_pt - 1) // 8   # de 0 a 3
        numero = (local_pt - 1) % 8   # de 0 a 7

        # Actualizar colores de los bancos
        for i in range(4):
            if i == grupo:
                Botones.color_bank[i] = Botones.on_color
            else:
                Botones.color_bank[i] = Botones.off_color

        # Actualizar colores de los números
        for i in range(8):
            if i == numero:
                Botones.color_bank_numbers[i] = Botones.on_color
            else:
                Botones.color_bank_numbers[i] = Botones.off_color 

def control_de_pulsadores():
    # Si se esta reproduciendo
    if Seq.playing == True and Botones.play_song == True:
        Seq.patt = Seq.patt_state[Seq.apt - 1]   # Si se reproduce solo se actualiza segun la posicion
        Seq.pattern_num = Seq.patt               # Cuando se esta reproduciendo se iguala la variable del numeros de patterns
        actualizar_colores_botones(Seq.patt)
    elif Seq.playing == True and Botones.play_song == False:
        Seq.patt = Seq.pattern_num
        actualizar_colores_botones(Seq.patt)

    elif not Seq.playing and Botones.play_song == False:
        Seq.patt = Seq.pattern_num
        actualizar_colores_botones(Seq.patt)

    elif not Seq.playing and Botones.play_song == True: # Si NO se esta reproducciondo:

       # Si esta en modo escritura y no se esta reproduciendo se graba
        if Botones.write_mode == True and Seq.pulsador_stop == False:
            Seq.patt_state[Seq.apt - 1] = Seq.pattern_num  # Write selected pattern in the song position
            Seq.patt = Seq.patt_state[Seq.apt - 1]
            actualizar_colores_botones(Seq.patt)
     
        if Botones.pulsador_patt_num == True  and Botones.pulsador == False and Seq.pulsador_stop == False:
            Seq.patt = Seq.pattern_num       # Como no se esta escribiendo solo se muestra la pattern segun la posicion
            actualizar_colores_botones(Seq.patt)
            Botones.color_write = Botones.off_color
            Botones.pulsador_patt_num = False   # Se restablece
            Botones.write_mode = False          # Se restablece

        if Botones.pulsador_bank_num == True  and Botones.pulsador == False and Seq.pulsador_stop == False:
            Seq.patt = Seq.pattern_num       # Como no se esta escribiendo solo se muestra la pattern segun la posicion
            actualizar_colores_botones(Seq.patt)
            Botones.color_write = Botones.off_color
            Botones.pulsador_bank_num = False   # Se restablece
            Botones.write_mode = False          # Se restablece    
            

        if Botones.pulsador == True and Seq.pulsador_stop == False:
            Seq.patt = Seq.patt_state[Seq.apt - 1]   # Si se presiona las flechas de la posicion se actualiza el estado sin grabar
            Seq.pattern_num = Seq.patt               # Cuando se esta reproduciendo se iguala la variable del numeros de patterns
            actualizar_colores_botones(Seq.patt)
            Botones.pulsador = False     # Se restablece el estado a false

        if Seq.pulsador_stop == True:                # Cuando se presiona stop actualiza el estado segun la posicion 
            Seq.patt = Seq.patt_state[Seq.apt - 1]
            actualizar_colores_botones(Seq.patt)
            Seq.pulsador_stop = False    # Se restablece el estado a false





def step_synth_place(i, step_idx):
    x = DRAW_X + step_idx * (STEP_WIDTH + STEP_MARGIN)
    y = 180 + i * (CHANNEL_HEIGHT_2)
    return x , y

 
            
   
          

def draw_ui(contador):

    control_de_pulsadores() # Controla la logica de los pulsadores  (play, stop, patterns numbers)
          
    play_color = Color.play_bk
    if Seq.playing and Botones.play_song:
        play_color = (0, 255, 0)
        contador += 1
    elif Seq.playing and not Botones.play_song:
        play_color = "red"
        contador += 1
    else:
        play_color = Color.play_bk
        contador = 0

    if contador > 14:
        contador = 0

    #print("Time ", contador)    
    pygame.draw.rect(screen, play_color, PLAY_BUTTON)    
       
    if contador < 10:
        pygame.draw.rect(screen, Color.play_bk, PLAY_S)
    else:
        pygame.draw.rect(screen, play_color, PLAY_S)
    
    pygame.draw.rect(screen, "black", PLAY_S, 1)
        
    text = font.render(tr("Song mode") if Botones.play_song else "Pattern mode", True, "black")
    screen.blit(text, (PLAY_S.x + 5, PLAY_S.y))
           
    pygame.draw.rect(screen, Color.w, TEMPO_BOX, 1)
    pygame.draw.rect(screen, Color.w, MASTER_VOL_BOX, 1)
    
   

    #pygame.draw.rect(screen, Color.memory_menu_bk if not Seq.m_opn else "red", MENU_BUTTON)
    
    pygame.draw.rect(screen, Color.w, PATTERN_BOX, 1)
    pygame.draw.rect(screen, Color.w, PATTERN_TOTAL, 1)
   
    # Dibuja todos los elementos y botones de la pestaña    
    Pestania.draw(screen, Botones, Color)
    Pestania.text(font, font_bold, Sound, Color)
    Pestania.show(screen)   
    Pestania.tab_selection()  # Dibuja el estado del led de la pestaña
                           
    pattern_text = font.render(f"{Seq.apt}", True, Color.w)
    total_text = font.render(f"{tr('Total')}: {Seq.tpt}", True, Color.w)
    play_text = font.render("Play", True, Color.play_txt)
    
    tempo_label = font.render(f"Tempo: {Seq.tpo_txt}", True, Color.w)
    master_vol_text = font.render(f"{tr('Master')}: {int(Seq.m_vol * 100)}%", True, Color.w)
       
    screen.blit(pattern_text, (PATTERN_BOX.x + 45, PATTERN_BOX.y + 10))
    screen.blit(total_text, (PATTERN_TOTAL.x + 10, PATTERN_TOTAL.y + 10))
    screen.blit(play_text, (PLAY_BUTTON.x + 10, PLAY_BUTTON.y + 10))    
    screen.blit(tempo_label, (TEMPO_BOX.x + 10, TEMPO_BOX.y + 10))
    screen.blit(master_vol_text, (MASTER_VOL_BOX.x + 10, MASTER_VOL_BOX.y + 10))

               
         
    draw_settings(Pestania, screen, pygame, Botones, Color, font, font_bold, Sound, Seq)
    #draw_ui_mouse_testpos()
    draw_mixer(Pestania, screen, font, font_bold, Color, Seq, Botones, Bottle_SQ2)
    draw_effects(Pestania, screen, font, font_bold, Seq, Color)
    draw_lfos_knobs(Pestania, Color, pygame, screen, font, lfos)
    draw_lfo_envelope_btn(Pestania, screen, font_bold)
    LFO_env.draw_with_progress(Pestania)
    LFO_env2.draw_with_progress(Pestania)
    LFO_env3.draw_with_progress(Pestania)
    LFO_env4.draw_with_progress(Pestania)
    draw_sliders_lofi(font_bold, Color, screen, Pestania, Seq)
    Bottle_SQ1.draw_global_sq1(pygame, Pestania, Seq, Patt, Color, STEP_WIDTH, STEP_HEIGHT)
    Bottle_SQ2.draw_global_sq2(Pestania, Seq, Patt)
    Synth.draw_synth(Pestania, screen, Seq, Color, Patt, STEP_WIDTH, STEP_HEIGHT, font_bold, font, font_bold2, font_small, DRAW_X2, STEP_MARGIN, STP_IDX_Y, DRAW_X, CHANNEL_HEIGHT_2)
    Synth_2.draw_synth(Pestania, screen, Seq, Color, Patt, STEP_WIDTH, STEP_HEIGHT, font_bold, font, font_bold2, font_small, DRAW_X2, STEP_MARGIN, STP_IDX_Y, DRAW_X, CHANNEL_HEIGHT_2)
    draw_tracker(Pestania, font_bold, font, screen, Seq, Tracks, Color)
    draw_samples_manager(Pestania, Samples_msq2, Samples_trk)
    draw_drum_synth(Pestania, screen, pygame, font, font_bold, Color)
    draw_song(Pestania, Seq, font, font_bold, screen, pygame)
    draw_game(Pestania, screen, Color, Player, Seq, Botellas)
    
    # Dibuja todos los elementos hasta la mayoria de los botones y textos
    Botones.draw(STOP_BUTTON, Pestania, pygame, screen, DRAW_REF_TRI, Color)
    Botones.text(font, font_bold, font_bold2, Color, Seq)    
    Botones.show(STOP_BUTTON, Pestania, ver, screen, WINDOW_WIDTH, VISUAL_SCALE, WINDOW_HEIGHT, PATTERN_BOX)
    #draw_mem_menu()
    draw_about(Pestania, pygame, screen, ver, font_bold)
    from src.mixer import draw_solo_tooltip
    draw_solo_tooltip(Pestania, screen, font_bold)       # always on top

    return contador